# tools/todo.py
_todos_db = []

def manage_todo_func(action: str, item: str = ""):
    if action == "add":
        if not item:
            return "Error: You must provide an 'item' to add."
        _todos_db.append(item)
        return f"Successfully added '{item}' to TODO list."
    elif action == "list":
        return "TODOs: " + ", ".join(_todos_db) if _todos_db else "TODO list is empty."
    return "Invalid action."

SCHEMA = {
    "name": "manage_todo",
    "description": "Manage the user's TODO list. You can add new tasks or list existing tasks.",
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["add", "list"],
                "description": "The action to perform: use 'add' to insert a task, use 'list' to view all tasks."
            },
            "item": {
                "type": "string",
                "description": "The task content. MUST be provided if action is 'add'. Leave empty if action is 'list'."
            }
        },
        "required": ["action"]
    },
    "func": manage_todo_func
}