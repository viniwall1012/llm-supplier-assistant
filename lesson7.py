import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
EMBED_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-5.4-mini"

with open("handbook.txt", encoding="utf-8") as f:
    text = f.read()
sections = [s.strip() for s in text.split("## ") if s.strip()]

# 1. Build records with metadata
docs = []
for s in sections:
    title = s.split("\n")[0]
    status = "superseded" if "superseded" in title.lower() else "current"
    docs.append({"title": title, "text": s, "status": status})

# 2. Keep only current sections, then embed them
docs = [d for d in docs if d["status"] == "current"]
resp = client.embeddings.create(model=EMBED_MODEL, input=[d["text"] for d in docs])
for d, e in zip(docs, resp.data):
    d["vec"] = np.array(e.embedding)

print(f"Indexed {len(docs)} current sections (superseded excluded)\n")

# 3. Retrieve
def search(question, k=3):
    q_vec = np.array(client.embeddings.create(model=EMBED_MODEL, input=[question]).data[0].embedding)
    ranked = sorted(docs, key=lambda d: np.dot(q_vec, d["vec"]), reverse=True)
    return ranked[:k]

# 4. Generate
SYSTEM = """You answer supplier questions using the handbook excerpts provided.
You may reason from the excerpts, but never add facts that are not in them.
If the excerpts do not contain the answer, reply exactly: "I don't know based on the handbook."
Cite the section title(s) you used in brackets, like [5. Chargebacks]."""

def answer(question):
    hits = search(question)
    context = "\n\n".join(d["text"] for d in hits)
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Handbook excerpts:\n{context}\n\nQuestion: {question}"}
        ],
        temperature=0
    )
    return resp.choices[0].message.content, [d["title"] for d in hits]

# 5. Test
questions = [
    "Who can approve a $30,000 chargeback reversal?",
    "What discount does Early Pay give?",
    "What is an EIN?",
    "Can I send invoices before my account is approved?",
    "What is the return policy for damaged goods?",
]

for q in questions:
    ans, sources = answer(q)
    print(f"Q: {q}\nRetrieved: {sources}\nA: {ans}\n")