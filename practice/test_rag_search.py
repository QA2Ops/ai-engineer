from rag import search

TESTS = [
    ("When are you open?", "Opening hours"),
    ("Qual é o horário de funcionamento?", "Opening hours"),
    ("How much is a dermatology consultation?", "Consultation prices"),
    ("Quanto custa uma consulta com o pediatra?", "Consultation prices"),
    ("Do you accept AXA?", "Accepted insurance"),
    ("Vocês aceitam o seguro Bupa?", "Accepted insurance"),
    ("Which doctor treats children?", "Dr. Omar Khalil, pediatrics"),
    ("Onde fica a clínica?", "Location and parking"),
    ("What happens if I cancel late?", "Cancellation policy"),
    ("O que devo levar na consulta?", "What to bring"),
]

passed = 0
for question, expected in TESTS:
    hits = search(question, k=3)
    ok = hits[0]["section"] == expected
    passed += ok
    top3 = [f"{h['section']} ({h['score']:.2f})" for h in hits]
    print(f"{'PASS' if ok else 'FAIL'}  {question}\n      top 3: {top3}")
print(f"\n{passed}/{len(TESTS)} found the right section first")