from pathlib import Path
import sys


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(input("Text file: "))

    try:
        text = path.read_text(encoding="utf-8")
        print(f"Words: {len(text.split())}")
    except (OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}")
