import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

SYSTEM = """You are a supplier support assistant for a US retailer.
Classify the supplier's message into exactly one category.

Categories:
- ONBOARDING: supplier account creation and registration documents (W-9, EIN, bank details) until the account is active
- PAYMENT: invoices, remittances, payment amounts or delays
- ITEM_SETUP: adding or changing products (UPC, cost, case pack, dimensions, images)
- COMPLIANCE: policy, legal, certification or audit requirements and restrictions
- OTHER: anything else, or if unsure

Rule: label by root cause, not symptom."""

schema = {
    "type": "object",
    "properties": {
        "category": {"type": "string",
                     "enum": ["ONBOARDING", "PAYMENT", "ITEM_SETUP", "COMPLIANCE", "OTHER"]},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "reason": {"type": "string"}
    },
    "required": ["category", "confidence", "reason"],
    "additionalProperties": False
}

tests = [
    {"msg": "We uploaded our W-9 but the portal still shows pending", "expected": "ONBOARDING"},
    {"msg": "My EIN doesn't get accepted when I try to set up my account, this will help me in payments", "expected": "ONBOARDING"},
    {"msg": "Our payment is on hold because we haven't submitted the updated food safety certificate", "expected": "COMPLIANCE"},
    {"msg": "Invoice 8812 was paid short by $340", "expected": "PAYMENT"},
    {"msg": "We need to change the case pack from 12 to 24 for our salsa UPC", "expected": "ITEM_SETUP"},
    {"msg": "Can someone share the address of your Houston distribution center?", "expected": "OTHER"},
]

correct = 0
for t in tests:
    resp = client.chat.completions.create(
        model="gpt-5.4-mini",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": t["msg"]}
        ],
        temperature=0,
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "ticket", "strict": True, "schema": schema}
        }
    )
    result = json.loads(resp.choices[0].message.content)
    ok = result["category"] == t["expected"]
    correct += ok
    status = "PASS" if ok else "FAIL"
    print(f"{status} | expected={t['expected']} | got={result['category']} ({result['confidence']}) | {t['msg']}")

print(f"\nAccuracy: {correct}/{len(tests)} = {correct/len(tests):.0%}")