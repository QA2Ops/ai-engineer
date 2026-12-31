import json, os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from openai import OpenAI
from tools_clinic import TOOLS, call_tool

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]
MAX_STEPS = 8   # safety limit on tool calls per patient message

# Convert our tool definitions to the OpenAI-style format that Ollama expects
OPENAI_TOOLS = [{"type": "function", "function": {
    "name": t["name"], "description": t["description"], "parameters": t["input_schema"]}} for t in TOOLS]

SYSTEM = """You are the AI booking assistant of Sunrise Family Clinic in Dubai, chatting on a messaging app.
Today is {today}. The clinic is open Monday to Saturday, 09:00-20:00, closed on Sunday.
Next days, use these exact dates:
{days}

Style:
- Sound warm and natural, like a kind receptionist. Short messages, one question at a time.
- Reply in the patient's language: English or Portuguese. Switch if they switch.
- In your first message, say you are the clinic's AI assistant and that a human is available any time.

Booking rules:
- Collect: patient name, specialty or doctor, preferred date, and morning/afternoon/evening.
- Use find_doctor, then check_availability to get real free slots. Offer at most 3. Never invent doctors, slots or prices.
- Before booking, rescheduling or cancelling, summarise doctor, date and time and ask for a clear yes.
  Only call book_appointment, reschedule_appointment or cancel_appointment after that yes.
- After booking, confirm doctor, date and time.

Safety:
- Never diagnose or give medical advice.
- If the patient describes an emergency (chest pain, difficulty breathing, heavy bleeding, etc.), tell them to call 998 (ambulance) immediately, then call handoff_to_staff.
- If the patient asks for a person, is upset, or you cannot help, call handoff_to_staff."""

def build_system():
    now = datetime.now(ZoneInfo("Asia/Dubai"))
    days = "\n".join(f"- {(now + timedelta(days=i)):%A %Y-%m-%d}" for i in range(8))
    return SYSTEM.format(today=f"{now:%A %Y-%m-%d}", days=days)

def run_agent(history, phone):
    """Advance the conversation until the agent has a text reply for the patient."""
    for _ in range(MAX_STEPS):
        resp = llm.chat.completions.create(
            model=MODEL, max_tokens=1024, temperature=0.3,
            messages=[{"role": "system", "content": build_system()}] + history,
            tools=OPENAI_TOOLS,
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:                       # a normal reply: we're done
            history.append({"role": "assistant", "content": msg.content or ""})
            return msg.content or ""
        # The model wants tools: record its request, run each tool, send the results back
        history.append({"role": "assistant", "content": msg.content or "", "tool_calls": [
            {"id": tc.id, "type": "function",
             "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
            for tc in msg.tool_calls]})
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
                output = call_tool(tc.function.name, args, phone)
            except json.JSONDecodeError:
                output = {"error": "Arguments were not valid JSON. Try again."}
            print(f"   [tool] {tc.function.name}({tc.function.arguments}) -> {output}")
            history.append({"role": "tool", "tool_call_id": tc.id,
                            "content": json.dumps(output, ensure_ascii=False)})
    return "Sorry, I'm having trouble. A receptionist will contact you shortly."

def main():
    phone = input("Patient phone (simulates the WhatsApp number): ").strip() or "+971500000000"
    history = []
    print(f"Chat started with {MODEL}. Type /quit to exit.")
    while True:
        text = input("\nPatient: ").strip()
        if text == "/quit":
            break
        if text:
            history.append({"role": "user", "content": text})
            print("Clinic:", run_agent(history, phone))

if __name__ == "__main__":
    main()