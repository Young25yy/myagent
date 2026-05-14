import streamlit as st
from backend.config import PROVIDERS, DEFAULT_PROVIDER, DEFAULT_MODEL


def _on_provider_change():
    provider = st.session_state.provider
    st.session_state.model = PROVIDERS[provider]["default_model"]
    st.session_state.llm_client = None
    st.session_state._llm_api_key = None
    st.session_state.api_key = st.session_state._api_keys.get(provider, "")


def _on_model_change():
    st.session_state.llm_client = None
    st.session_state._llm_api_key = None


def _on_api_key_change():
    st.session_state.llm_client = None
    st.session_state._llm_api_key = None
    provider = st.session_state.provider
    st.session_state._api_keys[provider] = st.session_state.api_key


def render():
    with st.sidebar:
        st.markdown(
            "<style>"
            "[data-testid='stSidebar'] > div:first-child {padding-top: 0.2rem;}"
            "[data-testid='stSidebar'] h2 {margin-top: -0.5rem;}"
            "</style>",
            unsafe_allow_html=True,
        )
        st.header("配置")

        st.text_input(
            "API Key",
            type="password",
            key="api_key",
            placeholder="请输入API Key",
            on_change=_on_api_key_change,
        )

        # Provider selection
        provider_keys = list(PROVIDERS.keys())
        st.selectbox(
            "供应商 (Provider)",
            options=provider_keys,
            format_func=lambda x: PROVIDERS[x]["name"],
            key="provider",
            on_change=_on_provider_change,
        )

        # Model selection
        provider = st.session_state.get("provider", DEFAULT_PROVIDER)
        models = PROVIDERS[provider]["models"]
        model_keys = list(models.keys())
        current_model = st.session_state.get("model", DEFAULT_MODEL)
        if current_model not in model_keys:
            current_model = PROVIDERS[provider]["default_model"]
            st.session_state.model = current_model

        st.selectbox(
            "模型 (Model)",
            options=model_keys,
            format_func=lambda x: models[x],
            key="model",
            on_change=_on_model_change,
        )

        st.divider()

        # Temperature slider
        st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            step=0.05,
            key="temperature",
            help="控制生成结果的随机性：0=确定性，2=最大随机性",
        )

        st.divider()
        st.header("网页抓取")

        st.text_input(
            "网页URL",
            key="url_input",
            placeholder="https://example.com/article",
        )

        st.text_area(
            "关注重点 (可选)",
            key="focus_input",
            placeholder="输入你特别关注的方向...",
            height=80,
        )

        if st.button("抓取并总结", type="primary", use_container_width=True, key="fetch_btn"):
            st.session_state.fetch_triggered = True

        if st.session_state.get("processing"):
            st.info("正在处理中...")

        if st.session_state.get("last_error"):
            st.error(st.session_state.last_error)
