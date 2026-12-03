import glob
import os

from pypdf import PdfReader

CHUNK_SIZE = 400
OVERLAP = 75


def load_pages(path):
    reader = PdfReader(path)
    return [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]


def chunk_text(text, size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def build_chunks(path):
    all_chunks = []
    for page_num, text in load_pages(path):
        for chunk in chunk_text(text):
            all_chunks.append({"text": chunk, "page": page_num, "source": path})
    return all_chunks


def build_all_chunks(folder="data/corpus"):
    all_chunks = []
    for path in sorted(glob.glob(os.path.join(folder, "*.pdf"))):
        for c in build_chunks(path):
            if not c["text"].strip():
                continue  # skip empty chunks from blank or scanned pages
            c["source"] = os.path.basename(path)  # clean filename for citations
            all_chunks.append(c)
    return all_chunks


if __name__ == "__main__":
    chunks = build_all_chunks()
    print("Total chunks:", len(chunks))
    print("--- Chunk 5 (", chunks[5]["source"], "page", chunks[5]["page"], ") ---")
    print(chunks[5]["text"])