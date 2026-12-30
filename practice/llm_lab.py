import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

def ask(prompt, temperature=0.7, system=None):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    r = client.chat.completions.create(model=MODEL, messages=msgs, temperature=temperature, max_tokens=1000)
    return r.choices[0].message.content, r.usage

print("--- 1. Temperature ---")
for t in (0, 1.2):
    for _ in range(3):
        print(f"temp {t}:", ask("Invent a name for a family clinic. Reply with the name only.", t)[0])

print("--- 2. Tokens per language ---")
for text in ("I would like to book an appointment with the dentist tomorrow morning.",
             "Gostaria de marcar uma consulta com o dentista amanhã de manhã."):
    print(ask(f"Repeat exactly: {text}", 0)[1].prompt_tokens, "prompt tokens:", text)

print("--- 3. Hallucination ---")
print(ask("What are the opening hours of Sunrise Family Clinic on Example Street, Dubai?", 0)[0])

print("--- 4. System prompt ---")
print(ask("What are the opening hours of Sunrise Family Clinic?", 0,
          system="You are a careful assistant. If you do not know a fact, say you don't know.")[0])