from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup

from backend.config import MAX_CONTENT_LENGTH


@dataclass
class ScrapedContent:
    url: str
    title: str
    text: str
    success: bool
    error: str | None = None


def scrape_url(url: str) -> ScrapedContent:
    try:
        response = requests.get(url, timeout=15, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        response.raise_for_status()
        html = response.text

        title = _extract_title(html)
        text = _extract_with_trafilatura(html, url)

        if not text or len(text.strip()) < 50:
            text = _extract_with_bs4(html)

        if not text or len(text.strip()) < 50:
            text = _extract_fallback(html)

        if len(text) > MAX_CONTENT_LENGTH:
            text = text[:MAX_CONTENT_LENGTH] + "\n\n[内容过长，已截断]"

        return ScrapedContent(
            url=url,
            title=title or "未知标题",
            text=text or "",
            success=bool(text and len(text.strip()) >= 20),
            error=None if text else "无法提取网页内容",
        )

    except requests.exceptions.Timeout:
        return ScrapedContent(url=url, title="", text="", success=False, error="请求超时，请检查URL是否可访问")
    except requests.exceptions.ConnectionError:
        return ScrapedContent(url=url, title="", text="", success=False, error="无法连接，请检查URL是否正确")
    except requests.exceptions.HTTPError as e:
        return ScrapedContent(url=url, title="", text="", success=False, error=f"HTTP错误: {e.response.status_code}")
    except Exception as e:
        return ScrapedContent(url=url, title="", text="", success=False, error=f"抓取失败: {str(e)}")


def _extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return ""


def _extract_with_trafilatura(html: str, url: str) -> str:
    try:
        import trafilatura
        text = trafilatura.extract(
            html,
            include_formatting=False,
            include_links=False,
            include_images=False,
            url=url,
        )
        return text.strip() if text else ""
    except Exception:
        return ""


def _extract_with_bs4(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    parts = []
    for selector in ["article", "main", '[role="main"]', ".content", ".post", ".article"]:
        container = soup.select_one(selector)
        if container:
            parts.append(container.get_text(separator="\n", strip=True))
            if len("\n".join(parts)) > 500:
                break

    if not parts:
        parts.append(soup.get_text(separator="\n", strip=True))

    return "\n\n".join(parts)


def _extract_fallback(html: str) -> str:
    import re
    text = re.sub(r"<[^>]+>", "", html)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
