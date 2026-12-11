import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

chunks = [
    "Suppliers enrolled in Early Pay receive payment in Net 10 with a 2% discount.",
    "Invoices must include PO number, UPC, quantity and unit cost.",
    "Payments are placed on hold if the food safety certificate has expired.",
    "New items require UPC, case pack, dimensions and product images.",
    "Directors can approve chargeback reversals up to $50,000.",
]

question = "Who can reverse a chargeback?"

# 1. Embed all chunks + the question in one call
resp = client.embeddings.create(
    model="text-embedding-3-small",
    input=chunks + [question]
)
vectors = [np.array(d.embedding) for d in resp.data]
chunk_vecs, q_vec = vectors[:-1], vectors[-1]

print(f"Each embedding has {len(q_vec)} numbers. First 5: {q_vec[:5]}\n")

# 2. Score each chunk by similarity to the question
def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

scores = [cosine(q_vec, c) for c in chunk_vecs]

# 3. Rank highest first
for score, chunk in sorted(zip(scores, chunks), reverse=True):
    print(f"{score:.3f} | {chunk}")