import json, os, time
from collections import Counter
from extractor import extract, MODEL

def matches(expected, got):
    if expected == "ANY":
        return got is not None
    if expected == "NONE":
        return got is None
    if isinstance(expected, str) and isinstance(got, str):
        return expected.lower() == got.lower()
    return expected == got

cases = json.load(open(os.path.expanduser("~/ai-engineer/practice/tests.json"), encoding="utf-8"))
passed, failed_fields, start = 0, Counter(), time.time()
print(f"Testing {MODEL} with {len(cases)} cases...")
for c in cases:
    got = extract(c["message"]).model_dump()
    wrong = {k: (v, got.get(k)) for k, v in c["expected"].items() if not matches(v, got.get(k))}
    if wrong:
        failed_fields.update(wrong.keys())
        print(f"FAIL  {c['message']}")
        for field, (exp, actual) in wrong.items():
            print(f"      {field}: expected {exp!r}, got {actual!r}")
    else:
        passed += 1
        print(f"PASS  {c['message']}")

print(f"\n{MODEL}: {passed}/{len(cases)} passed in {time.time() - start:.0f}s")
if failed_fields:
    print("Fields that failed most:", dict(failed_fields.most_common()))