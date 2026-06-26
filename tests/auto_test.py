import time
from config import API_KEY, BASE_URL, MODEL_NAME
from core.registry import ToolRegistry
from core.agent import SimpleAgent
from tools.calculator import SCHEMA as calculator_schema
from tools.search import SCHEMA as search_schema
from tools.todo import SCHEMA as todo_schema


def setup_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(**calculator_schema)
    registry.register(**search_schema)
    registry.register(**todo_schema)
    return registry


if __name__ == "__main__":
    print(f"=== 开始运行自动化端到端测试 (模型: {MODEL_NAME}) ===\n")

    agent = SimpleAgent(API_KEY, BASE_URL, MODEL_NAME, setup_registry())
    session_id = agent.session_manager.create_session()

    # 这里就是你的“测试用例”，程序会自动按顺序执行
    test_cases = [
        "帮我查一下广州今天的天气，然后把'带伞'加到待办里。",
        "帮我算一下 123 乘以 456 的结果。",
        "我刚才让你在待办里记了什么？顺便帮我列出目前所有的待办。"
    ]

    for i, query in enumerate(test_cases, 1):
        print("=" * 60)
        print(f"▶ 正在执行测试用例 {i}/{len(test_cases)}")
        print(f"[自动化模拟输入]: {query}")
        print("-" * 60)

        # 将测试用例丢给 Agent 处理，全过程会自动打印
        agent.chat(session_id, query)

        print("\n✅ 测试用例执行完毕\n")
        time.sleep(2)  # 停顿 2 秒，方便观察输出

    print("🎉 所有自动化测试用例执行完成！")