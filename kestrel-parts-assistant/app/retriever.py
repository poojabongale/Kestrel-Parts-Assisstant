"""TF-IDF retriever over catalogue chunks. Standard library only."""
import math
import re
from collections import Counter

from app.chunker import load_chunks

CATALOGUE_DIR = "data/catalogue"


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


def build_index(chunks: list[dict]) -> dict:
    df = Counter()
    docs = []
    for c in chunks:
        tf = Counter(tokenize(c["text"]))
        docs.append(tf)
        df.update(tf.keys())
    n = len(chunks)
    idf = {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}
    vecs = []
    for tf in docs:
        v = {t: f * idf[t] for t, f in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({t: x / norm for t, x in v.items()})
    return {"chunks": chunks, "idf": idf, "vecs": vecs}


def search(query: str, k: int = 10) -> list[dict]:
    index = build_index(load_chunks(CATALOGUE_DIR))
    qtf = Counter(tokenize(query))
    q = {t: f * index["idf"].get(t, 0.0) for t, f in qtf.items()}
    qn = math.sqrt(sum(x * x for x in q.values())) or 1.0
    scored = []
    for chunk, vec in zip(index["chunks"], index["vecs"]):
        score = sum(w * vec.get(t, 0.0) for t, w in q.items()) / qn
        scored.append({**chunk, "score": score})
    scored.sort(key=lambda c: c["score"], reverse=True)
    return scored[:k]
