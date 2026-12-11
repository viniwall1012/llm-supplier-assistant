with open("handbook.txt", encoding="utf-8") as f:
    text = f.read()

# Strategy 1: fixed size by words, with overlap
def chunk_fixed(text, size=60, overlap=15):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        chunk = " ".join(words[start:start + size])
        chunks.append(chunk)
        start += size - overlap
    return chunks

# Strategy 2: by section heading
def chunk_by_section(text):
    sections = text.split("## ")
    return [s.strip() for s in sections if s.strip()]

fixed = chunk_fixed(text)
sections = chunk_by_section(text)

print(f"FIXED-SIZE: {len(fixed)} chunks")
for i, c in enumerate(fixed[:3]):
    print(f"\n--- Chunk {i} ---\n{c}")

print(f"\n\nBY SECTION: {len(sections)} chunks")
for i, c in enumerate(sections[:3]):
    print(f"\n--- Chunk {i} ---\n{c}")