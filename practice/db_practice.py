import psycopg
from psycopg.rows import dict_row

with psycopg.connect("postgresql://localhost/practice", row_factory=dict_row) as conn:
    name = input("Patient name to search: ")
    rows = conn.execute(
        """SELECT p.name, a.doctor, a.starts_at FROM appointments a
           JOIN patients p ON p.id = a.patient_id
           WHERE p.name ILIKE %s ORDER BY a.starts_at""",
        (f"%{name}%",),
    ).fetchall()
    for r in rows:
        print(f"{r['name']}: {r['doctor']} on {r['starts_at']:%Y-%m-%d %H:%M}")
    print(f"{len(rows)} appointment(s) found")