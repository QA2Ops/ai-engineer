from db_clinic import connect

WINDOWS = {"morning": ("00:00", "12:00"), "afternoon": ("12:00", "17:00"), "evening": ("17:00", "23:59")}
SLOT_TIME = "to_char(s.start_time, 'YYYY-MM-DD HH24:MI') AS start_time"   # text, so it fits in JSON

def find_doctor(specialty=None, name=None):
    sql, args = "SELECT id, name, specialty FROM doctors WHERE TRUE", []
    if specialty:
        sql += " AND specialty ILIKE %s"; args.append(f"%{specialty}%")
    if name:
        sql += " AND name ILIKE %s"; args.append(f"%{name}%")
    with connect() as c:
        return c.execute(sql, args).fetchall() or {"message": "No matching doctor."}

def check_availability(doctor_id, date, time_window=None):
    lo, hi = WINDOWS.get(time_window, ("00:00", "23:59"))
    with connect() as c:
        rows = c.execute(f"""
            SELECT s.id AS slot_id, {SLOT_TIME}, d.name AS doctor
            FROM slots s JOIN doctors d ON d.id = s.doctor_id
            WHERE s.doctor_id = %s AND s.status = 'free'
              AND s.start_time::date = %s::date
              AND s.start_time::time >= %s::time AND s.start_time::time < %s::time
            ORDER BY s.start_time LIMIT 5""", (doctor_id, date, lo, hi)).fetchall()
    return rows or {"message": "No free slots for that day and time."}

def book_appointment(slot_id, patient_name, phone):
    with connect() as c:
        # Only succeeds if the slot is still free: this prevents double booking,
        # even when two patients try at the same moment.
        row = c.execute(f"""
            UPDATE slots s SET status = 'booked', patient_name = %s, patient_phone = %s
            FROM doctors d
            WHERE s.id = %s AND s.status = 'free' AND d.id = s.doctor_id
            RETURNING s.id AS slot_id, d.name AS doctor, {SLOT_TIME}""",
            (patient_name, phone, slot_id)).fetchone()
    if not row:
        return {"ok": False, "error": "That slot is no longer available."}
    return {"ok": True, **row}

def my_appointments(phone):
    with connect() as c:
        rows = c.execute(f"""
            SELECT s.id AS slot_id, {SLOT_TIME}, d.name AS doctor, s.patient_name
            FROM slots s JOIN doctors d ON d.id = s.doctor_id
            WHERE s.patient_phone = %s AND s.status = 'booked' AND s.start_time >= LOCALTIMESTAMP
            ORDER BY s.start_time""", (phone,)).fetchall()
    return rows or {"message": "No upcoming appointments."}

def cancel_appointment(slot_id, phone):
    with connect() as c:
        cur = c.execute("""UPDATE slots SET status = 'free', patient_name = NULL, patient_phone = NULL
                           WHERE id = %s AND patient_phone = %s AND status = 'booked'""", (slot_id, phone))
        ok = cur.rowcount == 1
    return {"ok": True} if ok else {"ok": False, "error": "Appointment not found."}

def reschedule_appointment(old_slot_id, new_slot_id, phone):
    with connect() as c:   # one transaction: both changes happen, or neither
        old = c.execute("""SELECT patient_name FROM slots
                           WHERE id = %s AND patient_phone = %s AND status = 'booked' FOR UPDATE""",
                        (old_slot_id, phone)).fetchone()
        if not old:
            return {"ok": False, "error": "Original appointment not found."}
        new = c.execute(f"""
            UPDATE slots s SET status = 'booked', patient_name = %s, patient_phone = %s
            FROM doctors d
            WHERE s.id = %s AND s.status = 'free' AND d.id = s.doctor_id
            RETURNING s.id AS slot_id, d.name AS doctor, {SLOT_TIME}""",
            (old["patient_name"], phone, new_slot_id)).fetchone()
        if not new:
            return {"ok": False, "error": "New slot is no longer available."}
        c.execute("UPDATE slots SET status = 'free', patient_name = NULL, patient_phone = NULL WHERE id = %s",
                  (old_slot_id,))
    return {"ok": True, **new}

def handoff_to_staff(reason, summary, phone):
    with connect() as c:
        c.execute("INSERT INTO handoffs (phone, reason, summary) VALUES (%s, %s, %s)", (phone, reason, summary))
    return {"ok": True, "message": "A receptionist has been notified and will reply shortly."}

TOOLS = [
    {"name": "find_doctor", "description": "Find doctors by specialty (dentistry, dermatology, pediatrics, general practice) and/or name.",
     "input_schema": {"type": "object", "properties": {"specialty": {"type": "string"}, "name": {"type": "string"}}}},
    {"name": "check_availability", "description": "List up to 5 free slots for a doctor on a date.",
     "input_schema": {"type": "object", "properties": {
         "doctor_id": {"type": "integer"}, "date": {"type": "string", "description": "YYYY-MM-DD"},
         "time_window": {"type": "string", "enum": ["morning", "afternoon", "evening"]}},
         "required": ["doctor_id", "date"]}},
    {"name": "book_appointment", "description": "Book a free slot. Only call after the patient explicitly said yes to this exact slot.",
     "input_schema": {"type": "object", "properties": {
         "slot_id": {"type": "integer"}, "patient_name": {"type": "string"}}, "required": ["slot_id", "patient_name"]}},
    {"name": "my_appointments", "description": "List this patient's upcoming appointments.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "cancel_appointment", "description": "Cancel one of this patient's appointments. Only after explicit confirmation.",
     "input_schema": {"type": "object", "properties": {"slot_id": {"type": "integer"}}, "required": ["slot_id"]}},
    {"name": "reschedule_appointment", "description": "Move an appointment to a new free slot. Only after explicit confirmation.",
     "input_schema": {"type": "object", "properties": {
         "old_slot_id": {"type": "integer"}, "new_slot_id": {"type": "integer"}}, "required": ["old_slot_id", "new_slot_id"]}},
    {"name": "handoff_to_staff", "description": "Pass the chat to a human receptionist.",
     "input_schema": {"type": "object", "properties": {
         "reason": {"type": "string"}, "summary": {"type": "string"}}, "required": ["reason", "summary"]}},
]

FUNCTIONS = {"find_doctor": find_doctor, "check_availability": check_availability,
             "book_appointment": book_appointment, "my_appointments": my_appointments,
             "cancel_appointment": cancel_appointment, "reschedule_appointment": reschedule_appointment,
             "handoff_to_staff": handoff_to_staff}
NEEDS_PHONE = {"book_appointment", "my_appointments", "cancel_appointment",
               "reschedule_appointment", "handoff_to_staff"}

def call_tool(name, args, phone):
    """Run a tool by name. Errors are returned to the model as text instead of crashing."""
    try:
        if name in NEEDS_PHONE:
            args = {**args, "phone": phone}
        return FUNCTIONS[name](**args)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}