import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
EMBED_MODEL = "text-embedding-3-small"

# 1. Load and chunk by section
with open("handbook.txt", encoding="utf-8") as f:
    text = f.read()
chunks = [s.strip() for s in text.split("## ") if s.strip()]

# 2. Embed all chunks once (this is our "vector database")
resp = client.embeddings.create(model=EMBED_MODEL, input=chunks)
chunk_vecs = [np.array(d.embedding) for d in resp.data]
print(f"Indexed {len(chunks)} chunks\n")

# 3. Search function
def search(question, k=3):
    q_vec = np.array(client.embeddings.create(model=EMBED_MODEL, input=[question]).data[0].embedding)
    scores = [np.dot(q_vec, c) for c in chunk_vecs]   # vectors are already length 1, so dot = cosine
    ranked = sorted(zip(scores, chunks), reverse=True)
    return ranked[:k]

# 4. Test questions, including the traps
questions = [
    "Who can approve a $30,000 chargeback reversal?",   # manager vs director trap
    "What discount does Early Pay give?",               # 2025 superseded-policy trap
    "What is an EIN?",                                  # acronym
    "Can I send invoices before my account is approved?",  # paraphrase: approved = Active
    "What is the return policy for damaged goods?",     # not in the handbook
]

for q in questions:
    print(f"Q: {q}")
    for score, chunk in search(q):
        title = chunk.split("\n")[0]          # first line = section title
        print(f"   {score:.3f} | {title}")
    print()