"""Build the FAISS retrieval index from the knowledge-base markdown docs.

Chunks each doc into ~400-character overlapping passages, embeds with
all-MiniLM-L6-v2, and writes kb.index + kb_meta.json under rag_kb/index/.

Usage:
    python rag_kb/build_index.py
"""
import json
import os
import re

import numpy as np

DOCS_DIR = os.path.join(os.path.dirname(__file__), "docs")
OUT_DIR = os.path.join(os.path.dirname(__file__), "index")
CHUNK = 400
OVERLAP = 80


def parse_frontmatter(text: str):
    meta = {"title": "Untitled", "source_family": "Unknown", "source_url": ""}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    body = text
    if m:
        body = text[m.end():]
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, body.strip()


def chunk(text: str):
    chunks, i = [], 0
    while i < len(text):
        chunks.append(text[i:i + CHUNK].strip())
        i += CHUNK - OVERLAP
    return [c for c in chunks if len(c) > 60]


def main():
    from sentence_transformers import SentenceTransformer
    import faiss

    records = []
    for fn in sorted(os.listdir(DOCS_DIR)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(DOCS_DIR, fn), encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        for c in chunk(body):
            records.append({**meta, "file": fn, "text": c})
    print(f"{len(records)} chunks from {DOCS_DIR}")

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    emb = model.encode([r["text"] for r in records], normalize_embeddings=True,
                       show_progress_bar=True)
    emb = np.asarray(emb, dtype="float32")

    index = faiss.IndexFlatIP(emb.shape[1])  # cosine similarity on normalized vectors
    index.add(emb)

    os.makedirs(OUT_DIR, exist_ok=True)
    faiss.write_index(index, os.path.join(OUT_DIR, "kb.index"))
    with open(os.path.join(OUT_DIR, "kb_meta.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=1)
    print(f"Index written to {OUT_DIR}")


if __name__ == "__main__":
    main()
