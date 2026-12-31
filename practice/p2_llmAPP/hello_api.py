import os
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]
app = FastAPI(title="Practice API")

class ChatIn(BaseModel):
    message: str

@app.get("/hello")
def hello(name: str = "friend"):
    return {"message": f"Hello, {name}!"}

class Echo(BaseModel):
    text: str
    times: int = 1

@app.post("/echo")
def echo(body: Echo):
    return {"echo": [body.text] * body.times}

@app.post("/chat")
def chat(body: ChatIn):
    response = client.chat.completions.create(
        model=MODEL, max_tokens=1000,
        messages=[{"role": "system", "content": "Reply briefly in the user's language: English or Portuguese."},
                  {"role": "user", "content": body.message}])
    return {"reply": response.choices[0].message.content}