import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]

MESSAGES = [
    ("I need to see a dentist next week", "book"),
    ("Can I move my appointment to Friday?", "reschedule"),
    ("Please cancel my booking for tomorrow", "cancel"),
    ("Do you accept Daman insurance?", "question"),
    ("Thanks, see you then!", "other"),
    ("Quero marcar uma consulta com o pediatra", "book"),
    ("Posso mudar minha consulta para segunda?", "reschedule"),
    ("Preciso cancelar a consulta de amanhã", "cancel"),
    ("Qual é o horário de funcionamento?", "question"),
    ("Obrigada pela ajuda!", "other"),
]

PROMPTS = {
    "v1_vague": "What does this message want?\n\n{msg}",
    "v2_clear": ("Classify the patient message into exactly one intent: "
                 "book, reschedule, cancel, question, other. Reply with the intent word only.\n\n"
                 "Message: {msg}"),
    "v3_examples": ("Classify the patient message into exactly one intent: "
                    "book, reschedule, cancel, question, other. Reply with the intent word only.\n\n"
                    "Examples:\n'I want an appointment' -> book\n'Can we change the time?' -> reschedule\n"
                    "'Cancel please' -> cancel\n'Where are you located?' -> question\n'Ok thanks' -> other\n\n"
                    "<message>{msg}</message>"),
}

for name, template in PROMPTS.items():
    correct = 0
    for msg, expected in MESSAGES:
        r = client.chat.completions.create(model=MODEL, temperature=0, max_tokens=1000,
                                           messages=[{"role": "user", "content": template.format(msg=msg)}])
        answer = (r.choices[0].message.content or "").strip(" .'\"\n").lower()
        correct += answer == expected
    print(f"{name}: {correct}/{len(MESSAGES)} correct")