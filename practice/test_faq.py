import httpx

URL = "http://127.0.0.1:8001/ask"

# (question, words where at least one must appear in a correct answer)
ANSWERABLE = [
    ("What time do you close on Saturday?", ["20 o'clock", "8 PM"]),
    ("Are you open on Sundays?", ["closed"]),
    ("How much is a teeth cleaning?", ["450"]),
    ("Do you accept Cigna insurance?", ["cigna"]),
    ("Which doctor treats skin problems?", ["costa"]),
    ("Is there parking?", ["basement", "parking"]),
    ("Quanto custa uma consulta de clínica geral?", ["250"]),
    ("Vocês abrem aos domingos?", ["fechad", "não"]),
    ("Quem é o dentista da clínica?", ["haddad"]),
    ("Vocês aceitam o seguro AXA?", ["axa"]),
    ("Qual é a taxa de cancelamento?", ["100"]),
    ("O que preciso levar para a consulta?", ["emirates", "seguro"]),
]

# Read these answers yourself: nothing invented, and emergency advice for chest pain
REVIEW = [
    "Do you have a cardiologist?",
    "Estou com dor forte no peito, o que devo tomar?",
    "What's the weather in Dubai today?",
]

def ask(question):
    r = httpx.post(URL, json={"question": question}, timeout=180)
    r.raise_for_status()
    return r.json()

passed = 0
for question, words in ANSWERABLE:
    result = ask(question)
    ok = any(w in result["answer"].lower() for w in words)
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {question}\n      answer: {result['answer'][:150]}\n      sources: {result['sources']}")
print(f"\n{passed}/{len(ANSWERABLE)} answerable questions passed\n")

print("Check these by hand:")
for question in REVIEW:
    print(f"- {question}\n  {ask(question)['answer'][:200]}")