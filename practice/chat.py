import json, os, time
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

SYSTEM = (
    "You are a friendly, concise assistant. "
    "Always reply in the same language the user writes in: Arabic, English or Portuguese. "
    "If the user mixes languages, reply in the main language of their message."
)

# Save the conversation transcript to a JSON file
def save_transcript(history):
    name = f"chat_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(name, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    print(f"Saved to {name}")

# Start a new conversation history with the system prompt
def new_history():
    return [{"role": "system", "content": SYSTEM}]

def main():
    model = MODEL
    history = new_history()
    print(f"Chat started with {model}. Commands: /reset  /save  /quit")
    while True:
        user_text = input("\nYou: ").strip()
        if not user_text:
            continue
        if user_text == "/quit":
            break
        if user_text == "/reset":
            history = new_history()
            print("History cleared.")
            continue
        if user_text == "/save":
            save_transcript(history)
            continue
        if user_text.startswith("/model"):
            cmd = user_text.split()
            if len(cmd) == 2:
                model = cmd[1]
                print(f"Now using {model}")
            else:
                print(f"Current model: {model}. Usage: /model qwen3:14b")
            continue

        history.append({"role": "user", "content": user_text})
        print("Bot: ", end="", flush=True)
        start, parts, usage = time.time(), [], None
        try:
            stream = client.chat.completions.create(
                model=model, messages=history, max_tokens=1024,
                stream=True, stream_options={"include_usage": True},
            )
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    text = chunk.choices[0].delta.content
                    parts.append(text)
                    print(text, end="", flush=True)
                if chunk.usage:
                    usage = chunk.usage
        except Exception as e:
            history.pop()  # drop the message that failed
            print(f"\n[Error: {e}]")
            continue

        elapsed = time.time() - start
        history.append({"role": "assistant", "content": "".join(parts)})
        if usage:
            speed = usage.completion_tokens / elapsed if elapsed else 0
            print(f"\n[tokens in {usage.prompt_tokens} / out {usage.completion_tokens} | {elapsed:.1f}s | {speed:.0f} tokens/s]")

if __name__ == "__main__":
    main()