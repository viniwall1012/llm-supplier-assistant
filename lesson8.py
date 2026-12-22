import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
EMBED_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-5.4-mini"

# 1. Connect to (or create) a database saved in the chroma_db folder
db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection(name="handbook", metadata={"hnsw:space": "cosine"})

def embed(texts):
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]

# 2. Index only if the collection is empty (first run)
if collection.count() == 0:
    with open("handbook.txt", encoding="utf-8") as f:
        sections = [s.strip() for s in f.read().split("## ") if s.strip()]

    ids, texts, metas = [], [], []
    for i, s in enumerate(sections):
        title = s.split("\n")[0]
        status = "superseded" if "superseded" in title.lower() else "current"
        ids.append(f"sec-{i + 1}")
        texts.append(s)
        metas.append({"title": title, "status": status})

    collection.add(ids=ids, documents=texts, metadatas=metas, embeddings=embed(texts))
    print(f"Indexed {collection.count()} sections (first run)\n")
else:
    print(f"Loaded existing index: {collection.count()} sections (no re-embedding)\n")

# 3. Search with a metadata filter
def search(question, k=3):
    res = collection.query(
        query_embeddings=embed([question]),
        n_results=k,
        where={"status": "current"}
    )
    return [{"title": m["title"], "text": d}
            for d, m in zip(res["documents"][0], res["metadatas"][0])]

# 4. Generate (same as before)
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