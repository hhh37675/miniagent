import json

class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, name: str, description: str, parameters: dict, func: callable):
        """注册工具"""
        self.tools[name] = {
            "schema": {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": parameters
                }
            },
            "func": func
        }

    def get_tools_schema(self) -> list:
        """获取供 LLM 消费的 Schema 列表"""
        return [tool["schema"] for tool in self.tools.values()]

    def execute_tool(self, tool_name: str, kwargs_str: str) -> str:
        """安全地执行工具并返回字符串结果"""
        try:
            kwargs = json.loads(kwargs_str)
            if tool_name in self.tools:
                result = self.tools[tool_name]["func"](**kwargs)
                return str(result)
            else:
                return f"Error: Tool {tool_name} not found."
        except json.JSONDecodeError:
            return "Error: Invalid JSON format for tool arguments."
        except Exception as e:
            return f"Error executing tool {tool_name}: {str(e)}"