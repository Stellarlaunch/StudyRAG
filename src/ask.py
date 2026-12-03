import os
import time

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from sentence_transformers import SentenceTransformer

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]  # tried in order
RETRIES = 4

embed_model = SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_collection("interview_prep")


def retrieve(question, k=5):
    q_emb = embed_model.encode([question]).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=k)
    return list(zip(res["documents"][0], res["metadatas"][0]))


def generate(prompt):
    last_error = None
    for model in MODELS:
        for attempt in range(RETRIES):
            try:
                return client.models.generate_content(
                    model=model, contents=prompt
                ).text
            except errors.APIError as e:
                last_error = e
                if e.code == 503 or e.code == 429:
                    wait = 2 ** attempt  # 1s, 2s, 4s, 8s
                    print(f"[{model}] {e.code}, retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    print(f"[{model}] error {e.code}, trying next model")
                    break
    raise last_error


def answer(question):
    hits = retrieve(question)
    context = "\n\n".join(
        f"[{meta['source']}, page {meta['page']}]\n{doc}" for doc, meta in hits
    )
    prompt = (
        "Answer the question using ONLY the context below. "
        "Cite the source file and page number for each point you use. "
        "If the answer is not in the context, say you don't know.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    text = generate(prompt)
    sources = sorted({(meta["source"], meta["page"]) for _, meta in hits})
    return text, sources


if __name__ == "__main__":
    q = input("Ask a question: ")
    text, sources = answer(q)
    print("\nAnswer:\n", text)
    print("\nSources:")
    for source, page in sources:
        print(f"  {source}, page {page}")