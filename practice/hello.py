import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

response = client.chat.completions.create(
    model=MODEL,
    max_tokens=300,
    messages=[{"role": "user", "content": "Say hello in Arabic, English and Portuguese."}],
)
print(response.choices[0].message.content)
print(response.usage)