"""Chapter 7 · Vector Databases: a tiny in-memory vector store in plain Python.
Upsert with stable IDs, metadata filters, top-k search, delete, original text.
Standard library only: a stand-in for Chroma, pgvector, Qdrant and friends.
Run:  python ch07_vector_databases_demo.py
"""
import math, re
from collections import Counter

# 1. Stand-in embedding: word counts (a real system calls an embedding model)
def embed(text):
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))

def cosine(a, b):
    dot = sum(a[w] * b[w] for w in a if w in b)
    norm = math.sqrt(sum(v * v for v in a.values()))
    norm *= math.sqrt(sum(v * v for v in b.values()))
    return dot / norm if norm else 0.0

# 2. One row per stable chunk ID: vector + original text + metadata together
class VectorStore:
    def __init__(self):
        self.rows = {}  # chunk ID -> (vector, text, metadata)

    def upsert(self, cid, text, **meta):  # same ID again replaces, never duplicates
        self.rows[cid] = (embed(text), text, meta)

    def delete(self, cid):  # edits and deletions must reach the store too
        self.rows.pop(cid, None)

    # 3. Search: apply filters, rank by similarity, keep the top k.
    # This scans every row; a real database uses an ANN index such as HNSW.
    def search(self, query, k=2, **filters):
        q = embed(query)
        hits = [(cosine(q, vec), cid, text)
                for cid, (vec, text, meta) in self.rows.items()
                if all(meta.get(f) == v for f, v in filters.items())]
        return sorted(hits, key=lambda h: (-h[0], h[1]))[:k]

def show(hits):
    for score, cid, text in hits:
        print(f"  {score:.2f} {cid:9} {text}")

if __name__ == "__main__":
    db = VectorStore()
    db.upsert("rt-v1#4", "Hold reset for five seconds to reset the router.",
              product="router", version=1)
    db.upsert("rt-v2#4", "Hold reset for ten seconds to reset the router.",
              product="router", version=2)
    db.upsert("cam-v2#2", "Press the pin for ten seconds to reset the camera.",
              product="camera", version=2)
    db.upsert("rt-v2#7", "The router light blinks orange during updates.",
              product="router", version=2)
    db.upsert("rt-v2#4", "Hold reset for ten seconds to reset the router.",
              product="router", version=2)  # the same chunk ingested again
    print(f"stored {len(db.rows)} chunks after 5 upserts (no duplicate)")
    q = "How do I reset the router?"
    print("--- no filter, top 3 ---")
    show(db.search(q, k=3))
    print("--- filter: product router, version 2 ---")
    show(db.search(q, k=2, product="router", version=2))
    db.delete("rt-v2#4")
    print("--- after deleting rt-v2#4 ---")
    show(db.search(q, k=2, product="router", version=2))
