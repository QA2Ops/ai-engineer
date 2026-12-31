import json, os
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

def get_time():
    return datetime.now().strftime("%H:%M")

def add_numbers(a, b):
    return a + b

def convert_currency(amount, from_currency, to_currency):
    # For simplicity, let's assume a fixed conversion rate for demonstration purposes.
    conversion_rates = {
        ("USD", "EUR"): 0.85,
        ("EUR", "USD"): 1.18,
        ("USD", "JPY"): 110.0,
        ("JPY", "USD"): 0.0091,
        ("AED", "USD"): 0.27,
        ("USD", "AED"): 3.67,
        ("BRL", "USD"): 0.20,
        ("USD", "BRL"): 5.0,
        ("AED", "BRL"): 1.36,
        ("BRL", "AED"): 0.73,
        ("EUR", "BRL"): 5.5,
        ("BRL", "EUR"): 0.18,
        ("EUR", "AED"): 4.0,
        ("AED", "EUR"): 0.25,
        # Add more currency pairs as needed
    }
    rate = conversion_rates.get((from_currency, to_currency))
    if rate is None:
        raise ValueError(f"Conversion rate from {from_currency} to {to_currency} not found.")
    return round(amount * rate, 2)

FUNCTIONS = {"get_time": get_time, "add_numbers": add_numbers, "convert_currency": convert_currency}
TOOLS = [
    {"type": "function", "function": {"name": "get_time", "description": "Get the current local time.",
                                      "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "add_numbers", "description": "Add two numbers.",
                                      "parameters": {"type": "object",
                                                     "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                                                     "required": ["a", "b"]}}},
    {"type": "function", "function": {"name": "convert_currency", "description": "Convert currency from one to another.",
                                      "parameters": {"type": "object",
                                                     "properties": {"amount": {"type": "number"}, "from_currency": {"type": "string"}, "to_currency": {"type": "string"}},
                                                     "required": ["amount", "from_currency", "to_currency"]}}}
]

messages = [{"role": "user", "content": input("You: ")}]
for step in range(5):
    msg = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS,
                                         max_tokens=1000).choices[0].message
    if not msg.tool_calls:
        print("Agent:", msg.content)
        break
    messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": [
        {"id": tc.id, "type": "function",
         "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
        for tc in msg.tool_calls]})
    for tc in msg.tool_calls:
        args = json.loads(tc.function.arguments or "{}")
        try:
            result = FUNCTIONS[tc.function.name](**args)
        except Exception as e:
            result = {"error": str(e)}
        print(f"  [step {step}] {tc.function.name}({args}) -> {result}")
        messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})