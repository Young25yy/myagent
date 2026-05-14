PROVIDERS = {
    "deepseek": {
        "name": "DeepSeek",
        "base_url": "https://api.deepseek.com",
        "models": {
            "deepseek-v4-flash": "DeepSeek V4 Flash (快速)",
            "deepseek-v4-pro": "DeepSeek V4 Pro (强大)",
        },
        "default_model": "deepseek-v4-flash",
    },
    "qwen": {
        "name": "通义千问 (Qwen)",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "models": {
            "qwen-plus": "Qwen Plus",
            "qwen-max": "Qwen Max",
            "qwen-turbo": "Qwen Turbo",
        },
        "default_model": "qwen-plus",
    },
}

DEFAULT_PROVIDER = "deepseek"
DEFAULT_MODEL = "deepseek-v4-flash"
DEFAULT_TEMPERATURE = 0.7
MAX_CONTENT_LENGTH = 12000

SYSTEM_PROMPT = """你是一个专业的网页内容摘要总结助手。
当用户提供网页内容后，你需要：
1. 提供一个结构化的摘要，包含关键要点
2. 识别主要内容主题和子主题
3. 提取重要的事实和结论
4. 根据用户后续的问题，基于已抓取的网页内容进行准确回答

请用中文回复，除非网页内容本身是其他语言。"""

SUMMARY_INSTRUCTION = "请对以上网页内容进行全面详细的摘要总结。"
