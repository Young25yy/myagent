from backend.config import SYSTEM_PROMPT


class ConversationMemory:
    def __init__(self, system_prompt: str = SYSTEM_PROMPT, max_messages: int = 20):
        self.system_prompt = system_prompt
        self.max_messages = max_messages
        self._context = ""
        self._model_note = ""
        self._messages: list[dict] = []

    def add_context(self, content: str):
        self._context = content

    def set_model_note(self, note: str):
        self._model_note = note

    def add_user_message(self, message: str):
        self._messages.append({"role": "user", "content": message})
        self._trim()

    def add_assistant_message(self, message: str):
        self._messages.append({"role": "assistant", "content": message})
        self._trim()

    def get_messages(self) -> list[dict]:
        parts = [self.system_prompt]
        if self._model_note:
            parts.append(self._model_note)
        if self._context:
            parts.append(f"以下是用户提供的网页内容，请基于此内容回答用户问题：\n\n{self._context}")
        system_content = "\n\n".join(parts)
        return [{"role": "system", "content": system_content}] + self._messages

    def get_summary_context(self) -> str:
        return self._context

    def get_conversation_history(self) -> list[dict]:
        return list(self._messages)

    def clear(self):
        self._context = ""
        self._messages = []

    def _trim(self):
        if len(self._messages) > self.max_messages * 2:
            self._messages = self._messages[-(self.max_messages * 2):]
