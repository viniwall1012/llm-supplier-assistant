import csv
from agent import run_agent
from judge import judge

with open("agent_evalset.csv", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

results = []
for c in cases:
    ans, trace = run_agent(c["question"])

    called = {t.split("(")[0] for t in trace}          # tool names actually used
    expected = set() if c["expected_tools"] == "NONE" else set(c["expected_tools"].split("|"))
    tools_ok = called == expected

    grade = judge(c["question"], c["expected_answer"], ans)
    answer_ok = grade["verdict"] == "PASS"

    status = "PASS" if tools_ok and answer_ok else "FAIL"
    print(f"{status} #{c['id']} ({c['category']}) | tools: {'OK' if tools_ok else 'WRONG'} {sorted(called)} | answer: {grade['verdict']}")
    if not tools_ok:
        print(f"   Expected tools: {sorted(expected)}")
    if not answer_ok:
        print(f"   Bot: {ans}\n   Judge: {grade['reason']}")

    results.append({"id": c["id"], "category": c["category"], "question": c["question"],
                    "expected_tools": " | ".join(sorted(expected)), "called_tools": " | ".join(sorted(called)),
                    "trace": " ; ".join(trace), "answer": ans,
                    "tools_ok": tools_ok, "answer_ok": answer_ok, "judge_reason": grade["reason"]})

n = len(results)
t = sum(r["tools_ok"] for r in results)
a = sum(r["answer_ok"] for r in results)
both = sum(r["tools_ok"] and r["answer_ok"] for r in results)
print(f"\nTool accuracy:   {t}/{n} = {t/n:.0%}")
print(f"Answer accuracy: {a}/{n} = {a/n:.0%}")
print(f"Both correct:    {both}/{n} = {both/n:.0%}")

with open("agent_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)
print("\nSaved agent_results.csv")