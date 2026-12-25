import csv
import json
from dotenv import load_dotenv
from openai import OpenAI
from rag import answer

load_dotenv()
client = OpenAI()
JUDGE_MODEL = "gpt-5.4-mini"

JUDGE_PROMPT = """You are grading answers from a supplier-support bot.
Compare the BOT ANSWER with the EXPECTED ANSWER for the QUESTION.

Mark PASS only if:
- the bot answer contains the key facts of the expected answer, and
- it states nothing that contradicts the expected answer.
Different wording is fine. Extra correct detail is fine.

Special cases:
- If the expected answer is "I don't know based on the handbook", PASS only if the bot declines to answer. Any attempted answer is FAIL.
- If the expected answer describes a behaviour (for example "states the assumption or asks which document"), PASS only if the bot shows that behaviour.
- If the expected answer describes a behaviour (stating an assumption or asking a clarifying question), the bot must do it EXPLICITLY, for example with words like "if this refers to..." or by asking a question. Silently answering as if the assumption were true is FAIL. A plain "I don't know" is also FAIL.
"""

schema = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "FAIL"]},
        "reason": {"type": "string"}
    },
    "required": ["verdict", "reason"],
    "additionalProperties": False
}

def judge(question, expected, bot_answer):
    resp = client.chat.completions.create(
        model=JUDGE_MODEL,
        messages=[
            {"role": "system", "content": JUDGE_PROMPT},
            {"role": "user", "content": f"QUESTION: {question}\nEXPECTED ANSWER: {expected}\nBOT ANSWER: {bot_answer}"}
        ],
        temperature=0,
        response_format={"type": "json_schema",
                         "json_schema": {"name": "grade", "strict": True, "schema": schema}}
    )
    return json.loads(resp.choices[0].message.content)

# Load cases
with open("evalset.csv", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

# Run bot + judge on every case
results = []
for c in cases:
    bot_answer, sources = answer(c["question"])
    grade = judge(c["question"], c["expected_answer"], bot_answer)
    results.append({
        "id": c["id"], "category": c["category"], "question": c["question"],
        "expected": c["expected_answer"], "bot_answer": bot_answer,
        "sources": " | ".join(sources),
        "verdict": grade["verdict"], "judge_reason": grade["reason"]
    })
    print(f"{grade['verdict']} #{c['id']} ({c['category']})")
    if grade["verdict"] == "FAIL":
        print(f"   Bot: {bot_answer}\n   Judge: {grade['reason']}")

# Scores
n = len(results)
passed = sum(r["verdict"] == "PASS" for r in results)
print(f"\nOverall: {passed}/{n} = {passed/n:.0%}")

cats = {}
for r in results:
    cats.setdefault(r["category"], []).append(r["verdict"] == "PASS")
print("\nBy category:")
for cat, vals in cats.items():
    print(f"  {cat:15} {sum(vals)}/{len(vals)}")

# Save for calibration
with open("answer_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)
print("\nSaved answer_results.csv")