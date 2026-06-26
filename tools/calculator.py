def calculator_func(expression: str):
    allowed = set("0123456789+-*/(). ")
    if not all(c in allowed for c in expression):
        return "Error: Invalid characters in expression."
    try:
        return eval(expression)
    except Exception as e:
        return f"Error: {e}"

SCHEMA = {
    "name": "calculator",
    "description": "Evaluate a mathematical expression. Useful for math calculations.",
    "parameters": {
        "type": "object",
        "properties": {
            "expression": {"type": "string", "description": "The math expression, e.g., '15 * 20'"}
        },
        "required": ["expression"]
    },
    "func": calculator_func
}