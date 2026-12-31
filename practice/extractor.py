import os, json
from datetime import datetime
from typing import Literal, Optional
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
MODEL = os.environ["LLM_MODEL"]
CLINIC_TZ = ZoneInfo("Asia/Dubai")

# The only values the model is allowed to produce for these fields
Intent = Literal["book", "reschedule", "cancel", "question", "other"]
Specialty = Literal["dentistry", "dermatology", "pediatrics", "general practice"]
TimeWindow = Literal["morning", "afternoon", "evening"]

class AppointmentRequest(BaseModel):
    #reasoning: str = Field(description="One short sentence: what the patient wants, and which words show the intent and specialty")
    reasoning: str = Field(description="One sentence: decide the intent (book/reschedule/cancel? if not, asking for information -> question; only greetings or thanks -> other); then list every detail found in the message: specialty (with the rule that matched), day, time of day, patient name.")
    intent: Intent = Field(description="What the patient mainly wants")
    language: Literal["en", "pt"] = Field(description="Main language of the message: en or pt")
    patient_name: Optional[str] = Field(None, description="Only if the patient states their own name")
    specialty: Optional[Specialty] = Field(None, description=(
        "dentist/dentista/teeth -> dentistry; skin/pele/acne -> dermatology; "
        "child/son/daughter/criança/filho -> pediatrics; GP/check-up/clínico geral -> general practice"))
    doctor_name: Optional[str] = Field(None, description="Only if the patient names a doctor")
    date: Optional[str] = Field(None, description="YYYY-MM-DD, resolved from words like tomorrow/amanhã or Monday/segunda")
    time_window: Optional[TimeWindow] = Field(None, description=(
        "morning = before 12:00 (manhã), afternoon = 12:00-17:00 (tarde), evening = after 17:00 (noite)"))
    missing_fields: list[str] = Field(description=(
        "For book or reschedule only: which of patient_name, specialty, date, time_window are still unknown. "
        "Empty list for other intents."))

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {"name": "appointment_request", "schema": AppointmentRequest.model_json_schema()},
}

def extract(message: str, retries: int = 2) -> AppointmentRequest:
    """Turn one patient message into a validated AppointmentRequest."""
    now = datetime.now(CLINIC_TZ)
    system = f"""Today is {now:%A %Y-%m-%d}. You extract details from messages sent to a clinic and reply with JSON only.
        Messages may be in English, Portuguese or a mix of both, with or without accents.

        Fields and allowed values:
        - intent: "book" (wants an appointment), "reschedule" (move one), "cancel",
            "question" (asks for information: prices, insurance, hours, doctors, location), "other" (thanks, greetings).
            If a message asks two things, use the booking-related one.
        - language: "en" or "pt", the main language of the message.
        - specialty: decide in this order:
            1. The patient is a child (son, daughter, baby, kid, criança, filho, filha, bebê) -> ALWAYS "pediatrics",
                whatever the symptom.
            2. dentist / dentista / teeth / dentes -> "dentistry"
            3. dermatologist / dermatologista / skin / pele / acne -> "dermatology"
            4. GP / general check-up / clínico geral / fever, cough or cold in an adult -> "general practice"
            If a mapping word appears, never leave specialty null. If two seem possible, the first matching rule wins.
        - date: YYYY-MM-DD. Resolve tomorrow/amanhã, today/hoje, and weekday names
            (Monday/segunda ... Saturday/sábado) to the NEXT such day after today.
        - time_window: morning/manhã/de manhã -> "morning"; afternoon/tarde/à tarde -> "afternoon";
            evening/tonight/noite -> "evening".
        - patient_name, doctor_name: only if stated.
        - missing_fields: for book or reschedule only, which of patient_name, specialty, date, time_window are still null.
            Use null only when the message really does not say it.

        Example: "Preciso de um dentista na sexta à tarde"
        -> {{"intent": "book", "language": "pt", "patient_name": null, "specialty": "dentistry", "doctor_name": null,
        "date": "<next Friday>", "time_window": "afternoon", "missing_fields": ["patient_name"]}}
        Example: "How much is a skin consultation?"
        -> {{"intent": "question", "language": "en", "patient_name": null, "specialty": "dermatology", "doctor_name": null,
        "date": null, "time_window": null, "missing_fields": []}}
        Example: "Thanks so much, see you soon!"
        -> {{"reasoning": "The patient is only saying thanks, no request.", "intent": "other", "language": "en", "patient_name": null, "specialty": null, "doctor_name": null, "date": null, "time_window": null, "missing_fields": []}}
        Example: "Do you see babies on Sundays?"
        -> {{"reasoning": "Asks for information about babies on Sundays, not booking; babies means pediatrics.", "intent": "question", "language": "en", "patient_name": null, "specialty": "pediatrics", "doctor_name": null, "date": null, "time_window": null, "missing_fields": []}}
        Example: "Minha filha está com tosse, pode vir amanhã à tarde?"
        -> {{"reasoning": "Wants an appointment for a daughter (child -> pediatrics) tomorrow afternoon.", "intent": "book", "language": "pt", "patient_name": null, "specialty": "pediatrics", "doctor_name": null, "date": "<tomorrow>", "time_window": "afternoon", "missing_fields": ["patient_name"]}}
        Example: "preciso dentista sexta"
        -> {{"reasoning": "Wants a dentist on Friday, written without accents or full grammar.", "intent": "book", "language": "pt", "patient_name": null, "specialty": "dentistry", "doctor_name": null, "date": "<next Friday>", "time_window": null, "missing_fields": ["patient_name", "time_window"]}}

        JSON schema:
        {json.dumps(AppointmentRequest.model_json_schema())}"""
    last_error = None
    for _ in range(retries + 1):
        content = message if last_error is None else f"{message}\n\n(Your previous output was invalid: {last_error}. Fix it.)"
        resp = llm.chat.completions.create(
            model=MODEL, max_tokens=1000, temperature=0,
            response_format=RESPONSE_FORMAT,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": content}],
        )
        try:
            return AppointmentRequest.model_validate_json(resp.choices[0].message.content)
        except ValidationError as e:
            last_error = str(e)
    raise ValueError(f"Could not extract valid JSON: {last_error}")

if __name__ == "__main__":
    print(f"Extractor using {MODEL}. Type a patient message, or /quit.")
    while True:
        text = input("\nPatient message: ").strip()
        if text == "/quit":
            break
        if text:
            print(extract(text).model_dump_json(indent=2))