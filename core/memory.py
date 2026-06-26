import uuid

class SessionManager:
    def __init__(self, system_prompt: str, max_turns: int = 10):
        self.sessions = {}
        self.system_prompt = {"role": "system", "content": system_prompt}
        self.max_turns = max_turns

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = [self.system_prompt]
        return session_id

    def add_message(self, session_id: str, message: dict):
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        self.sessions[session_id].append(message)
        self._compress_context(session_id)

    def get_messages(self, session_id: str) -> list:
        return self.sessions.get(session_id, [])

    def _compress_context(self, session_id: str):
        """
        安全的滑动窗口压缩：
        保留 System Prompt，并确保截断时不会破坏 tool_calls 和 tool 响应的成对关系。
        """
        messages = self.sessions[session_id]
        # max_messages 大致代表保留的消息条数（不算 system prompt）
        max_messages = self.max_turns * 3

        if len(messages) <= max_messages + 1:
            return

        system_prompt = messages[0]
        chat_history = messages[1:]

        # 当历史记录超出限制时，从最老的消息开始丢弃
        while len(chat_history) > max_messages:
            # 至少弹出一项
            chat_history.pop(0)
            # --- 改进：安全截断边界 ---
            # 持续丢弃，直到遇到下一个完整的 User 发言边界
            # 这样保证绝不会把一连串的 assistant/tool 调用截断一半
            while chat_history and chat_history[0].get("role") != "user":
                chat_history.pop(0)

        self.sessions[session_id] = [system_prompt] + chat_history