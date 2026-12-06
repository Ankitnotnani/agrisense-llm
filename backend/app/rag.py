"""FAISS-backed retrieval over the agricultural knowledge base."""
import json
import os
from typing import List

import numpy as np

from .schemas import EvidenceItem

_INDEX = None
_META = None
_MODEL = None


def _load(index_dir: str):
    global _INDEX, _META, _MODEL
    if _INDEX is not None:
        return
    import faiss
    from fastembed import TextEmbedding

    index_path = os.path.join(index_dir, "kb.index")
    meta_path = os.path.join(index_dir, "kb_meta.json")
    if not (os.path.exists(index_path) and os.path.exists(meta_path)):
        raise FileNotFoundError(
            f"RAG index not found in {index_dir}. Run: python rag_kb/build_index.py"
        )
    _INDEX = faiss.read_index(index_path)
    with open(meta_path, "r", encoding="utf-8") as f:
        _META = json.load(f)
    # ONNX (fastembed) build of the same all-MiniLM-L6-v2 model - no torch,
    # small RAM footprint, vectors match the prebuilt index.
    _MODEL = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")


def retrieve(query: str, index_dir: str, top_k: int = 4) -> List[EvidenceItem]:
    _load(index_dir)
    q = list(_MODEL.embed([query]))[0]
    scores, idxs = _INDEX.search(np.asarray(q, dtype="float32").reshape(1, -1), top_k)
    items: List[EvidenceItem] = []
    for score, i in zip(scores[0], idxs[0]):
        if i < 0 or i >= len(_META):
            continue
        m = _META[i]
        items.append(
            EvidenceItem(
                title=m["title"],
                source_family=m["source_family"],
                source_url=m["source_url"],
                excerpt=m["text"][:500],
                score=float(score),
            )
        )
    return items
