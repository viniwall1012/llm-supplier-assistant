import csv
from rag import search

# 1. Load the eval set
with open("evalset.csv", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

answerable = [c for c in cases if c["expected_section"] != "NONE"]

# 2. Run search for each case and check hits
results = []
for c in answerable:
    hits = search(c["question"], k=4)
    got = [h["title"].split(".")[0] for h in hits]      # "5. Chargebacks" -> "5"
    hit1 = got[0] == c["expected_section"]
    hit3 = c["expected_section"] in got
    results.append({"id": c["id"], "category": c["category"],
                    "expected": c["expected_section"], "got": " ".join(got),
                    "hit@1": hit1, "hit@4": hit3})
    if not hit1:
        print(f"MISS@1 #{c['id']} ({c['category']}): expected {c['expected_section']}, got {got} | {c['question']}")

# 3. Overall scores
n = len(results)
h1 = sum(r["hit@1"] for r in results)
h3 = sum(r["hit@4"] for r in results)
print(f"\nAnswerable cases: {n}")
print(f"Hit@1: {h1}/{n} = {h1/n:.0%}")
print(f"Hit@4: {h3}/{n} = {h3/n:.0%}")

# 4. Breakdown by category
cats = {}
for r in results:
    cats.setdefault(r["category"], []).append(r["hit@4"])
print("\nHit@4 by category:")
for cat, vals in cats.items():
    print(f"  {cat:15} {sum(vals)}/{len(vals)}")

# 5. Save results for the report
with open("retrieval_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)
print("\nSaved retrieval_results.csv")