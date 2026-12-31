import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

# system prompt 1: formal hospital administrator, prompt 2: warm, friendly receptionist who keeps messages under 3 sentences
SYSTEM_1 = "You are a formal hospital administrator. Be concise and professional."
SYSTEM_2 = "You are a warm, friendly receptionist. Keep your responses under 3 sentences."



def ask(prompt, temperature=0.7, system=None):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    r = client.chat.completions.create(model=MODEL, messages=msgs, temperature=temperature, max_tokens=1000)
    return r.choices[0].message.content, r.usage

print(ask("What are the opening hours of Sunrise Family Clinic?", 0,
          system=SYSTEM_1)[0])
print(ask("What are the opening hours of Sunrise Family Clinic?", 0,
          system=SYSTEM_2)[0])
print(ask("gostaria de marcar uma consulta", 0,
          system=SYSTEM_1)[0])
print(ask("gostaria de marcar uma consulta", 0,
          system=SYSTEM_2)[0])
print(ask("want to raise a complaint", 0,
          system=SYSTEM_1)[0])
print(ask("want to raise a complaint", 0,
          system=SYSTEM_2)[0])