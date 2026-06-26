import unittest
from core.memory import SessionManager


class TestMemory(unittest.TestCase):
    def setUp(self):
        # 初始化一个最大轮次设为很小（比如2）的记忆管理器，方便测试压缩逻辑
        self.manager = SessionManager(system_prompt="System rules", max_turns=2)

    def test_session_isolation(self):
        """测试核心要求：不同窗口（Session）的数据必须完全隔离"""
        session1 = self.manager.create_session()
        session2 = self.manager.create_session()

        # 向窗口 1 发送消息
        self.manager.add_message(session1, {"role": "user", "content": "窗口1的天气"})
        # 向窗口 2 发送消息
        self.manager.add_message(session2, {"role": "user", "content": "窗口2的周报"})

        # 断言（检查）窗口1的最后一条消息不是窗口2的内容
        msg1 = self.manager.get_messages(session1)
        msg2 = self.manager.get_messages(session2)

        self.assertEqual(msg1[-1]["content"], "窗口1的天气")
        self.assertEqual(msg2[-1]["content"], "窗口2的周报")
        self.assertNotEqual(msg1, msg2)

    def test_context_compression(self):
        """测试核心要求：长对话的上下文压缩是否生效，且没有切坏结构"""
        session_id = self.manager.create_session()

        # 故意塞入大量对话，触发 max_turns=2 的压缩限制
        for i in range(10):
            self.manager.add_message(session_id, {"role": "user", "content": f"User msg {i}"})
            self.manager.add_message(session_id, {"role": "assistant", "content": f"Bot msg {i}"})

        messages = self.manager.get_messages(session_id)

        # 验证 1：系统提示词 (System Prompt) 绝对不能被压缩掉，必须在第一位
        self.assertEqual(messages[0]["role"], "system")

        # 验证 2：总长度必须被成功控制在阈值附近，而不是无限增长
        self.assertLessEqual(len(messages), (self.manager.max_turns * 3) + 2)