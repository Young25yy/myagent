import io
from datetime import datetime

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from backend.memory import ConversationMemory
from backend.scraper import ScrapedContent


def export_to_docx(
    memory: ConversationMemory,
    scraped_content: ScrapedContent | None = None,
) -> bytes:
    doc = Document()

    style = doc.styles["Normal"]
    style.font.size = Pt(11)
    style.font.name = "Microsoft YaHei"

    title = doc.add_heading("网页内容摘要报告", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    timestamp = doc.add_paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    timestamp.alignment = WD_ALIGN_PARAGRAPH.CENTER

    if scraped_content and scraped_content.success:
        doc.add_heading("来源信息", level=1)
        _add_field(doc, "URL", scraped_content.url)
        _add_field(doc, "页面标题", scraped_content.title)

    conversation = memory.get_conversation_history()
    if conversation:
        doc.add_heading("对话内容", level=1)
        for msg in conversation:
            role_label = "Q" if msg["role"] == "user" else "A"
            p = doc.add_paragraph()
            run_label = p.add_run(f"{role_label}: ")
            run_label.bold = True
            if msg["role"] == "user":
                run_label.font.color.rgb = RGBColor(0, 0, 180)
            p.add_run(msg["content"])

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def _add_field(doc, label: str, value: str):
    p = doc.add_paragraph()
    run = p.add_run(f"{label}: ")
    run.bold = True
    p.add_run(value)
