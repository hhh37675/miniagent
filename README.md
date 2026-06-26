# 最小可用 Agent 

本项目从零实现了一个基于 ReAct 架构的最小可用 Agent Runtime，不依赖 LangChain/LangGraph 等重量级框架，实现了完整的工具调用逻辑和多轮对话状态管理。

## 1. 运行方式
1. **环境准备**：
   - Python 3.9+
   - 安装依赖包：`pip install openai requests` 
2. **配置 API**：
   - 打开 `config.py`，配置你自己的 `API_KEY`、`BASE_URL` 和 `MODEL_NAME`（推荐使用 DeepSeek-chat 或 Qwen-plus）。
3. **运行测试**：
   - 交互式聊天（支持多窗口切换）：运行 `python main.py`
   - 端到端自动化测试：运行 `python auto_test.py`
   - 自动化单元测试：运行 `python -m unittest discover -s tests`

## 2. 系统设计
本系统采用轻量级的模块化设计，核心分为三大组件：
- **ToolRegistry (工具注册中心)**：负责工具的 Schema 注册与安全执行，通过 `try-except` 兜底防止工具崩溃导致主程序退出。包含计算器、待办管理、联网搜索三个工具。
- **SessionManager (记忆管理器)**：负责多窗口对话的沙箱隔离。采用全网唯一的 UUID 作为 Session ID，确保不同用户的对话绝对互不干扰。
- **SimpleAgent (核心引擎)**：实现了标准的 `Thought -> Action -> Observation -> Final Answer` 的 ReAct 循环。包含死循环保护机制（最大轮次拦截）。

## 3. Memory 的召回时机与放置方式说明
- **放置方式**：
  Memory 以 Python 字典结构持久化在内存中。每次对话产生的记录，严格按照 OpenAI API 规范封装。用户的输入被定义为 `{"role": "user"}`；Agent 的思考与工具调用参数被放置在 `{"role": "assistant", "tool_calls": [...]}`；工具执行结果被放置在 `{"role": "tool", "content": ...}` 中。
- **召回时机**：
  在主循环中，每次调用 LLM API 之前，Agent 都会向 SessionManager 实时拉取当前 Session 的完整上下文数组进行召回（Context Fetching）。
- **滑动窗口安全压缩机制**：
  当对话轮次超过 `max_turns` 限制时，系统会触发滑动窗口压缩。为了防止硬截断破坏 `assistant (tool_calls)` 与 `tool (result)` 之间的成对绑定关系（这会导致 API 报 400 错误），压缩算法被设计为“基于角色边界的截断”：强制保留 `System Prompt` 处于首位，且每次丢弃历史消息时，必定停留在下一个完整的 `role: "user"` 边界，确保召回的上下文永远是合法的闭环结构。


# AI Prompt 与问题解决记录

## 核心初始 Prompt
我准备使用 Python 从零手写一个基于 ReAct 架构的 Agent。我的设计思路是将其拆分为三个解耦的模块：1. 负责网络请求和 ReAct 循环的 SimpleAgent；2. 负责沙箱隔离和多窗口的 SessionManager；3. 负责 Schema 暴露和安全调用的 ToolRegistry。请基于我的思路，帮我生成初始的项目目录结构，并为这三个类写出基础的 __init__ 接口骨架。
## 开发过程中遇到的关键问题与解决思路记录

1. **问题：工具调用发生异常或返回非 JSON 格式导致 Agent 崩溃闪退。**
   - **解决思路**：在 `ToolRegistry` 的 `execute_tool` 方法中加入异常捕获屏障。捕获 `json.JSONDecodeError` 和通用 `Exception`，并将报错信息作为普通字符串返回给大模型（Observation）。这使得大模型能够“意识到”自己给错了参数，从而在下一次 Loop 中自我修正，而不是让整个 Python 进程崩溃。

2. **问题：简单的 Context 列表切片压缩导致 OpenAI 接口报错 (HTTP 400)。**
   - **排查过程**：最初采用 `messages[-max_messages:]` 截断历史，发现如果切片恰好将模型的 `tool_calls` 消息保留，却切丢了前面的 user 消息，或者切散了 `tool` 消息对，会严重破坏 API 的校验规范。
   - **解决思路**：重写了 `_compress_context` 算法。在丢弃冗余消息时，引入了“角色边界校验”，采用 `while` 循环将出队操作延续到下一个 `role: "user"` 出现为止，确保送入 API 的上下文永远是语义完整的块。

3. **问题：Agent 的思考过程 (Thought) 变成了黑盒。**
   - **解决思路**：修改 `Agent` 主循环的响应解析逻辑。在进入 `tool_calls` 执行分支前，先检查并提取 `response_message.content`。大模型在调用工具前生成的计划和推理都被记录在此，将其单独作为 `[Agent Thinking]` 日志打印在终端，实现了可视化的 Trace 追踪。

4. **问题：终端交互只能支持单线程，无法展示多 Session 切换的优势。**
   - **解决思路**：在 `main.py` 中增加了对用户输入指令的解析（`/new`、`/switch`、`/list`），将内部复杂的 UUID 映射为用户友好的"窗口名称"，使得用户可以在命令行中手动切换不同的话题上下文，完美验证了记忆隔离的设计。