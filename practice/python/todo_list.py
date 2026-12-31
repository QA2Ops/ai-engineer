from pathlib import Path

FILE = Path(__file__).with_name("todos.txt")


if __name__ == "__main__":
    todos = FILE.read_text(encoding="utf-8").splitlines() if FILE.exists() else []

    while True:
        command = input("Todo (add task / list / done number / quit): ").strip()
        if command.lower() == "quit":
            break
        if command.lower() == "list":
            print("\n".join(f"{i}. {task}" for i, task in enumerate(todos, 1)) or "No tasks")
        elif command.lower().startswith("add "):
            todos.append(command[4:].strip())
        elif command.lower().startswith("done "):
            try:
                todos.pop(int(command[5:]) - 1)
            except (ValueError, IndexError):
                print("Invalid task number")

    FILE.write_text("\n".join(todos), encoding="utf-8")
