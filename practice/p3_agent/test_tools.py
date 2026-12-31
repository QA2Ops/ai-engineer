from datetime import date, timedelta
from db_clinic import setup
from tools_clinic import (find_doctor, check_availability, book_appointment, my_appointments,
                   cancel_appointment, reschedule_appointment, handoff_to_staff)

results = []
def check(name, condition):
    results.append(condition)
    print(f"{'PASS' if condition else 'FAIL'}  {name}")

setup()   # fresh clinic
day = next(d for d in (date.today() + timedelta(days=i) for i in range(1, 8)) if d.weekday() != 6)
slots = check_availability(1, day.isoformat(), "morning")
slot, other = slots[0]["slot_id"], slots[1]["slot_id"]
A, B = "+971500000001", "+971500000002"   # two different patients

check("find_doctor finds the dentist", find_doctor(specialty="dent")[0]["name"] == "Dr. Sara Haddad")
check("A can book a free slot", book_appointment(slot, "Ana", A)["ok"])
check("B cannot book the same slot", not book_appointment(slot, "Bruno", B)["ok"])
check("A sees the booking", my_appointments(A)[0]["slot_id"] == slot)
check("B sees no bookings", "message" in my_appointments(B))
check("B cannot cancel A's booking", not cancel_appointment(slot, B)["ok"])
check("A can reschedule", reschedule_appointment(slot, other, A)["ok"])
check("the old slot is free again", book_appointment(slot, "Bruno", B)["ok"])
check("A can cancel", cancel_appointment(other, A)["ok"])
check("handoff is saved", handoff_to_staff("test", "testing handoff", A)["ok"])

setup()   # reset again for your chats
print(f"\n{sum(results)}/{len(results)} checks passed")