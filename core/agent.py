from openai import OpenAI
from core.memory import SessionManager
from core.registry import ToolRegistry

class SimpleAgent:
    def __init__(self, api_key: str, base_url: str, model: str, registry: ToolRegistry):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.registry = registry

        system_prompt = """You are a helpful AI assistant. 
        You have access to tools. Always think step-by-step. 
        If you need to use a tool, use it. If you have the final answer, provide it."""

        self.session_manager = SessionManager(system_prompt=system_prompt)

    def chat(self, session_id: str, user_input: str) -> str:
        print(f"\n[User (Session {session_id[:4]}...)]: {user_input}")
        self.session_manager.add_message(session_id, {"role": "user", "content": user_input})

        loop_count = 0
        max_loops = 5

        while loop_count < max_loops:
            loop_count += 1
            messages = self.session_manager.get_messages(session_id)
            tools = self.registry.get_tools_schema()

            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto"
                )
            except Exception as e:
                error_msg = f"Error: API Request failed: {str(e)}"
                print(f"[Agent API Error]: {error_msg}")
                return error_msg

            response_message = response.choices[0].message
            message_dict = response_message.model_dump(exclude_unset=True)
            self.session_manager.add_message(session_id, message_dict)

            # --- 改进 2：提取并展示模型的思考过程 (Thought) ---
            if response_message.content:
                print(f"  [Agent Thinking] -> {response_message.content.strip()}")

            if response_message.tool_calls:
                for tool_call in response_message.tool_calls:
                    func_name = tool_call.function.name
                    func_args = tool_call.function.arguments

                    print(f"  [Agent Action] -> Calling Tool: {func_name}({func_args})")
                    tool_result = self.registry.execute_tool(func_name, func_args)
                    print(f"  [Agent Observation] -> Tool Result: {tool_result}")

                    self.session_manager.add_message(session_id, {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                        "content": tool_result
                    })
                continue
            else:
                final_answer = response_message.content
                print(f"[Agent]: {final_answer}")
                return final_answer

        error_msg = "Error: Agent reached maximum loop iterations."
        print(f"[Agent Error]: {error_msg}")
        return error_msg