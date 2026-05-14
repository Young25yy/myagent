from backend.config import SUMMARY_INSTRUCTION
from backend.llm_client import LLMClient
from backend.memory import ConversationMemory
from backend.scraper import ScrapedContent


def generate_summary(
    scraped_content: ScrapedContent,
    llm_client: LLMClient,
    focus: str | None = None,
    temperature: float = 0.7,
) -> str:
    if not scraped_content.success:
        return f"无法生成摘要：{scraped_content.error}"

    content = scraped_content.text
    context = f"网页URL: {scraped_content.url}\n页面标题: {scraped_content.title}\n\n网页内容:\n{content}"

    if focus:
        context += f"\n\n用户特别关注的方向: {focus}\n请在摘要中重点分析这方面内容。"

    messages = [
        {"role": "user", "content": f"{context}\n\n{SUMMARY_INSTRUCTION}"},
    ]

    return llm_client.chat(messages, temperature=temperature)


def continue_conversation_stream(
    memory: ConversationMemory,
    user_message: str,
    llm_client: LLMClient,
    temperature: float = 0.7,
):
    memory.add_user_message(user_message)
    messages = memory.get_messages()
    full_response = ""
    for chunk in llm_client.chat_stream(messages, temperature=temperature):
        full_response += chunk
        yield chunk
    memory.add_assistant_message(full_response)
