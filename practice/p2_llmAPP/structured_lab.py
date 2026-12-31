import os
from dotenv import load_dotenv
from openai import BaseModel, OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

def ask(prompt, temperature=0.7, system=None):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    r = client.chat.completions.create(
        model=MODEL, 
        messages=msgs, 
        temperature=temperature, 
        max_tokens=1000, 
        response_format=response_format
        )
    return City.model_validate_json(r.choices[0].message.content), r.usage

class City(BaseModel):
    city: str
    country: str
    population_millions: float
response_format={"type": "json_schema", "json_schema": {"name": "city", "schema": City.model_json_schema()}}

print(ask("Tell me about the largest city in Brazil?", 0,
          system="You are a careful assistant. If you do not know a fact, say you don't know.")[0])
