import os
from datetime import date, datetime, timedelta
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
DB_URL = os.environ["DATABASE_URL"]

DOCTORS = [
    ("Dr. Sara Haddad", "dentistry"),
    ("Dr. Rafael Costa", "dermatology"),
    ("Dr. Omar Khalil", "pediatrics"),
    ("Dr. Lina Mansour", "general practice"),
]

SCHEMA = """
DROP TABLE IF EXISTS handoffs, slots, doctors;
CREATE TABLE doctors (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    specialty TEXT NOT NULL);
CREATE TABLE slots (
    id SERIAL PRIMARY KEY,
    doctor_id INT NOT NULL REFERENCES doctors(id),
    start_time TIMESTAMP NOT NULL,
    status TEXT NOT NULL DEFAULT 'free' CHECK (status IN ('free', 'booked')),
    patient_name TEXT,
    patient_phone TEXT,
    UNIQUE (doctor_id, start_time));
CREATE INDEX slots_free_idx ON slots (doctor_id, start_time) WHERE status = 'free';
CREATE TABLE handoffs (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    phone TEXT, reason TEXT, summary TEXT);
"""

def connect():
    """Open a connection whose rows come back as dictionaries."""
    return psycopg.connect(DB_URL, row_factory=dict_row)

def setup(days=14):
    """Delete everything and create a fresh clinic. Run it any time to reset."""
    rows = []
    for doctor_id in range(1, len(DOCTORS) + 1):
        for d in range(1, days + 1):
            day = date.today() + timedelta(days=d)
            if day.weekday() == 6:          # closed on Sunday
                continue
            t = datetime(day.year, day.month, day.day, 9, 0)
            while t.hour < 20:              # 09:00 to 19:30, every 30 minutes
                rows.append((doctor_id, t))
                t += timedelta(minutes=30)
    with connect() as conn:                 # commits automatically at the end of the block
        conn.execute(SCHEMA)
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO doctors (name, specialty) VALUES (%s, %s)", DOCTORS)
            cur.executemany("INSERT INTO slots (doctor_id, start_time) VALUES (%s, %s)", rows)
    print(f"Created {len(DOCTORS)} doctors and {len(rows)} slots.")

if __name__ == "__main__":
    setup()