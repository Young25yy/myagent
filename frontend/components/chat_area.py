from datetime import datetime

import streamlit as st
from backend.config import PROVIDERS
from backend.exporter import export_to_docx
from backend.llm_client import LLMError
from backend.summarizer import continue_conversation_stream

AVATAR_MAP = {
    "user": "🧑",
    "assistant": "🤖",
    "system": "ℹ️",
}


def render():
    st.title("网页内容摘要总结智能体")

    scraped_content = st.session_state.get("scraped_content")
    if scraped_content and scraped_content.success:
        st.caption(f"当前来源: [{scraped_content.title}]({scraped_content.url})")

    llm_client = st.session_state.get("llm_client")
    if llm_client:
        provider_name = PROVIDERS[llm_client.provider]["name"]
        st.caption(f"当前模型: {provider_name} - {llm_client.model}")

    # Chat history
    messages = st.session_state.get("messages", [])
    for msg in messages:
        with st.chat_message(msg["role"], avatar=AVATAR_MAP.get(msg["role"])):
            st.write(msg["content"])

    # Chat input
    chat_disabled = not st.session_state.get("url_processed", False)
    placeholder = "请先输入URL并抓取内容" if chat_disabled else "基于网页内容提出你的问题..."

    if prompt := st.chat_input(placeholder=placeholder, disabled=chat_disabled):
        llm_client = st.session_state.llm_client
        if llm_client is None:
            st.session_state.last_error = "请先输入API Key"
        else:
            provider_name = PROVIDERS[llm_client.provider]["name"]
            st.session_state.memory.set_model_note(
                f"你当前是 {provider_name} 的 {llm_client.model} 模型。如果有人问你的身份，请据此回答。"
            )
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user", avatar="🧑"):
                st.write(prompt)
            response = ""
            try:
                with st.chat_message("assistant", avatar="🤖"):
                    stream = continue_conversation_stream(
                        st.session_state.memory,
                        prompt,
                        llm_client,
                        temperature=st.session_state.temperature,
                    )
                    response = st.write_stream(stream)
            except LLMError as e:
                response = f"错误: {e}"
                st.session_state.last_error = str(e)

            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()

    # Export button
    memory = st.session_state.get("memory")
    has_conversation = memory and memory.get_conversation_history()

    if has_conversation:
        col1, col2, col3 = st.columns([3, 1, 3])
        with col2:
            docx_bytes = export_to_docx(
                memory,
                st.session_state.get("scraped_content"),
            )
            st.download_button(
                label="导出为Word文档",
                data=docx_bytes,
                file_name=f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
