from openai import OpenAI
from backend.config import PROVIDERS


class LLMError(Exception):
    pass


def _map_error(e: Exception) -> LLMError:
    msg = str(e)
    if "401" in msg or "Unauthorized" in msg:
        return LLMError("API Key无效，请检查后重新输入")
    if "429" in msg or "rate" in msg.lower():
        return LLMError("API调用频率超限，请稍后重试")
    if "timeout" in msg.lower():
        return LLMError("API调用超时，请检查网络连接")
    return LLMError(f"LLM调用失败: {msg}")


class LLMClient:
    def __init__(self, provider: str, api_key: str, model: str):
        if provider not in PROVIDERS:
            raise LLMError(f"不支持的供应商: {provider}")
        if model not in PROVIDERS[provider]["models"]:
            raise LLMError(f"不支持的模型: {model}")

        self.provider = provider
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=PROVIDERS[provider]["base_url"])

    def chat(self, messages: list[dict], temperature: float = 0.7) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            raise _map_error(e)

    def chat_stream(self, messages: list[dict], temperature: float = 0.7):
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=True,
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise _map_error(e)
