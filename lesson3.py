from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

with open("policy.txt", encoding="utf-8") as f:
    policy = f.read()

SYSTEM = f"""You answer supplier questions using the policy below.
You may reason from the clauses to reach a conclusion, but never add facts not in the policy.
If the policy does not contain enough information to answer, reply exactly: "I don't know based on the policy."
Cite the clause number(s) you used, like (Clause 2).

Example of reasoning from a clause:
Q: Can I enroll in Early Pay without bank verification?
A: No. Early Pay requires a completed bank verification form. (Clause 3)

POLICY:
{policy}"""


questions = [
    "How fast can I get paid?",
    "My invoice got rejected, why might that be?",
    "What is the penalty for late delivery?",
    "Can I get Early Pay if my account is still pending?",
]

for q in questions:
    resp = client.chat.completions.create(
        model="gpt-5.4-mini",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": q}
        ],
        temperature=0
    )
    print(f"Q: {q}\nA: {resp.choices[0].message.content}\n")