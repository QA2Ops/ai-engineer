import os
from fastapi import FastAPI
from pydantic import BaseModel
from rag import llm, search      # rag.py already loaded .env and connects to PostgreSQL

# run this with `uvicorn practice.faq_api:app --reload --port 8001` and then visit http://localhost:8001/docs

MODEL = os.environ["LLM_MODEL"]

SYSTEM = """You are the front-desk assistant of Sunrise Family Clinic.
Rules:
- Answer ONLY using the information inside <context>. Never invent prices, doctors, hours or policies.
- If the answer is not in <context>, say you don't have that information and offer to connect the patient with reception.
- Reply must be in the same language as the question: English or Portuguese.
- Never give medical advice or a diagnosis. For urgent symptoms such as chest pain, tell the patient to call 998 (ambulance) immediately.
- Keep answers short and warm, like a helpful receptionist.
- 20:00 and 8 PM are the same time. 08:00 and 8 AM are the same time."""

app = FastAPI(title="Clinic FAQ")

class Question(BaseModel):
    question: str

class Answer(BaseModel):
    answer: str
    sources: list[str]

@app.post("/ask", response_model=Answer)
def ask(q: Question):
    # retrieval from PostgreSQL
    hits = search(q.question, k=4)
    # format the retrieved chunks as a single context string for the LLM
    context = "\n\n".join(
        f"<doc source='{h['file']} / {h['section']}'>\n{h['content']}\n</doc>" for h in hits)
    # generation with the chat model
    resp = llm.chat.completions.create(
        model=MODEL,
        max_tokens=1000,
        temperature=0.2,   # low = sticks closer to the documents
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"<context>\n{context}\n</context>\n\nQuestion: {q.question}"},
        ],
    )
    # extract the answer and sources from the response
    sources = sorted({f"{h['file']} / {h['section']}" for h in hits})
    # return the answer and sources as a JSON response
    return Answer(answer=resp.choices[0].message.content, sources=sources)