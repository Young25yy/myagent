import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from backend.config import PROVIDERS, SYSTEM_PROMPT, DEFAULT_PROVIDER, DEFAULT_MODEL, DEFAULT_TEMPERATURE
from backend.llm_client import LLMClient, LLMError
from backend.memory import ConversationMemory
from backend.scraper import scrape_url
from backend.summarizer import generate_summary
from frontend.components import sidebar, chat_area

st.set_page_config(
    page_title="网页内容摘要总结智能体",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_session_state():
    defaults = {
        "api_key": "",
        "provider": DEFAULT_PROVIDER,
        "model": DEFAULT_MODEL,
        "temperature": DEFAULT_TEMPERATURE,
        "messages": [],
        "memory": ConversationMemory(SYSTEM_PROMPT),
        "llm_client": None,
        "scraped_content": None,
        "url_processed": False,
        "fetch_triggered": False,
        "processing": False,
        "last_error": "",
        "_api_keys": {p: "" for p in PROVIDERS},
        "_llm_api_key": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def try_create_llm_client():
    api_key = st.session_state.get("api_key", "").strip()
    if not api_key:
        return
    provider = st.session_state.provider
    model = st.session_state.model
    current = st.session_state.llm_client
    if current and current.provider == provider and current.model == model and st.session_state.get("_llm_api_key") == api_key:
        return
    try:
        st.session_state.llm_client = LLMClient(provider, api_key, model)
        st.session_state.last_error = ""
        st.session_state._llm_api_key = api_key
    except LLMError as e:
        st.session_state.last_error = str(e)


def handle_fetch():
    url = st.session_state.get("url_input", "").strip()
    if not url:
        st.session_state.last_error = "请输入有效的URL"
        return

    try_create_llm_client()
    llm_client = st.session_state.llm_client
    if llm_client is None:
        st.session_state.last_error = "请先输入有效的API Key"
        return

    st.session_state.processing = True
    st.session_state.last_error = ""

    with st.spinner("正在抓取网页内容..."):
        scraped_content = scrape_url(url)

    if not scraped_content.success:
        st.session_state.last_error = f"网页抓取失败: {scraped_content.error}"
        st.session_state.processing = False
        return

    st.session_state.scraped_content = scraped_content
    st.session_state.memory.clear()
    st.session_state.memory.add_context(scraped_content.text)
    provider_name = PROVIDERS[llm_client.provider]["name"]
    st.session_state.memory.set_model_note(
        f"你当前是 {provider_name} 的 {llm_client.model} 模型。如果有人问你的身份，请据此回答。"
    )

    st.session_state.messages = [
        {"role": "system", "content": f"已抓取网页: **{scraped_content.title}**\n{scraped_content.url}"}
    ]

    focus = st.session_state.get("focus_input", "").strip() or None
    with st.spinner("正在生成摘要..."):
        try:
            summary = generate_summary(
                scraped_content,
                llm_client,
                focus=focus,
                temperature=st.session_state.temperature,
            )
        except LLMError as e:
            st.session_state.last_error = str(e)
            st.session_state.processing = False
            return

    st.session_state.memory.add_user_message("请对网页内容进行摘要总结")
    st.session_state.memory.add_assistant_message(summary)

    st.session_state.messages.append({
        "role": "assistant",
        "content": summary,
    })
    st.session_state.url_processed = True
    st.session_state.processing = False


def main():
    init_session_state()
    sidebar.render()
    try_create_llm_client()

    if st.session_state.get("fetch_triggered"):
        handle_fetch()
        st.session_state.fetch_triggered = False
        st.rerun()

    chat_area.render()


if __name__ == "__main__":
    main()