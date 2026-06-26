# main.py
from config import API_KEY, BASE_URL, MODEL_NAME
from core.registry import ToolRegistry
from core.agent import SimpleAgent

# 导入具体的工具模块
from tools.calculator import SCHEMA as calculator_schema
from tools.search import SCHEMA as search_schema
from tools.todo import SCHEMA as todo_schema


def setup_registry() -> ToolRegistry:
    """初始化并注册所有工具"""
    registry = ToolRegistry()
    registry.register(**calculator_schema)
    registry.register(**search_schema)
    registry.register(**todo_schema)
    return registry


if __name__ == "__main__":
    print(f"=== Starting Agent with Model: {MODEL_NAME} ===")

    # 1. 初始化注册中心
    registry = setup_registry()

    # 2. 初始化 Agent
    agent = SimpleAgent(
        api_key=API_KEY,
        base_url=BASE_URL,
        model=MODEL_NAME,
        registry=registry
    )

    # 3. 维护一个用户好记的“窗口别名”映射表表：{"1": "uuid-xxx-1", "2": "uuid-xxx-2"}
    session_map = {}

    # 默认自动开启第一个窗口
    initial_id = agent.session_manager.create_session()
    session_map["1"] = initial_id
    active_alias = "1"

    print("\n" + "=" * 50)
    print("=== 进入多窗口终端交互模式 ===")
    print("【控制指令说明】:")
    print("  /new <名称>    -> 开启一个新窗口 (例如: /new 2)")
    print("  /switch <名称> -> 切换到指定窗口 (例如: /switch 1)")
    print("  /list          -> 查看当前开了哪些窗口")
    print("  exit           -> 退出程序")
    print(f"\n[系统]: 默认已为您开启并进入【窗口 1】")
    print("=" * 50 + "\n")

    # 4. 开启输入循环
    while True:
        try:
            # 动态显示当前的窗口状态，提示用户当前在哪个 Session 聊天
            user_input = input(f"\n[You (窗口 {active_alias})]: ").strip()

            if not user_input:
                continue

            # 退出检查
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n[System]: 退出 Agent。拜拜！")
                break

            # --- 自主管理 Session 的控制指令 ---

            # 指令 1：新建窗口
            if user_input.startswith("/new "):
                alias = user_input.split(" ", 1)[1].strip()
                if alias in session_map:
                    print(f"[系统提示]: 窗口【{alias}】已经存在了，换个名字或者用 /switch 切换吧。")
                else:
                    new_id = agent.session_manager.create_session()
                    session_map[alias] = new_id
                    active_alias = alias
                    print(f"[系统提示]: 成功新建并切换到【窗口 {active_alias}】！")
                continue

            # 指令 2：切换窗口
            elif user_input.startswith("/switch "):
                alias = user_input.split(" ", 1)[1].strip()
                if alias in session_map:
                    active_alias = alias
                    print(f"[系统提示]: 已成功切换。当前正位于【窗口 {active_alias}】")
                else:
                    print(f"[系统提示]: 找不到名为【{alias}】的窗口。输入 /list 查看已有窗口。")
                continue

            # 指令 3：列出所有窗口
            elif user_input == "/list":
                print("\n--- 当前已有窗口列表 ---")
                for alias in session_map.keys():
                    marker = " -> (当前激活)" if alias == active_alias else ""
                    print(f" * 窗口 {alias}{marker}")
                print("------------------------")
                continue

            # 5. 正常的聊天流程：动态获取当前激活的内部 UUID
            current_session_id = session_map[active_alias]
            agent.chat(current_session_id, user_input)

        except KeyboardInterrupt:
            print("\n[System]: 收到中断信号，退出 Agent。拜拜！")
            break
        except Exception as e:
            print(f"\n[System Error]: 程序发生异常 - {e}")