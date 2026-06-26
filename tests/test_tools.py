import unittest
from core.registry import ToolRegistry
from tools.calculator import SCHEMA as calc_schema
from tools.todo import SCHEMA as todo_schema


class TestTools(unittest.TestCase):
    def setUp(self):
        self.registry = ToolRegistry()
        self.registry.register(**calc_schema)
        self.registry.register(**todo_schema)

    def test_calculator_tool(self):
        """测试计算器工具的正常计算与异常字符拦截"""
        # 测试正常逻辑
        result = self.registry.execute_tool("calculator", '{"expression": "2 * 3 + 4"}')
        self.assertEqual(result, "10")

        # 测试防御逻辑（输入非法字符）
        bad_result = self.registry.execute_tool("calculator", '{"expression": "import os"}')
        self.assertIn("Error", bad_result)

    def test_todo_tool(self):
        """测试待办事项的状态流转"""
        # 1. 初始列表应为空（或者由上一个状态继承，但此处测试基础功能）
        # 2. 添加待办
        add_res = self.registry.execute_tool("manage_todo", '{"action": "add", "item": "面试复习"}')
        self.assertIn("Successfully added", add_res)

        # 3. 验证是否真的加进去了
        list_res = self.registry.execute_tool("manage_todo", '{"action": "list"}')
        self.assertIn("面试复习", list_res)

    def test_registry_error_handling(self):
        """测试大模型吐出损坏的 JSON 时，Registry 能否顶住不崩溃"""
        # 故意传入少了一个引号的残缺 JSON
        broken_json = '{action: "list"'
        result = self.registry.execute_tool("manage_todo", broken_json)
        # 预期返回包含 JSON 错误提示的字符串，而不是抛出 Python Exception 导致程序闪退
        self.assertIn("Invalid JSON format", result)