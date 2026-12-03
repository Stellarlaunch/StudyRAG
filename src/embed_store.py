import logging

import chromadb
from sentence_transformers import SentenceTransformer

from chunk_pdf import build_all_chunks

logging.getLogger("pypdf").setLevel(logging.ERROR)

COLLECTION = "interview_prep"
BATCH = 500

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(COLLECTION)

if collection.count() == 0:
    chunks = build_all_chunks()
    print("Total chunks:", len(chunks))
    for start in range(0, len(chunks), BATCH):
        batch = chunks[start:start + BATCH]
        texts = [c["text"] for c in batch]
        collection.add(
            ids=[f"chunk_{start + i}" for i in range(len(batch))],
            documents=texts,
            embeddings=model.encode(texts).tolist(),
            metadatas=[{"page": c["page"], "source": c["source"]} for c in batch],
        )
        print("Stored", min(start + BATCH, len(chunks)), "/", len(chunks))
else:
    print("Database already has", collection.count(), "chunks")

question = "What is the difference between a process and a thread?"
q_embedding = model.encode([question]).tolist()
results = collection.query(query_embeddings=q_embedding, n_results=3)

print("\nQuestion:", question)
for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
    print("\n---", meta["source"], "| page", meta["page"], "---")
    print(doc)