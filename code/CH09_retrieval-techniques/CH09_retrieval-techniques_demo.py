"""Chapter 9 · Retrieval Techniques: dense, sparse (BM25) and hybrid retrieval.
Reciprocal Rank Fusion merges the two ranked lists and records who found what.
Standard library only. dense() is a stand-in for an embedding model + vector DB.
Run:  python ch09_retrieval_techniques_demo.py
"""
import math, re
from collections import Counter

DOCS = [
    ("d1", "Error E-1042 means the sync token has expired."),
    ("d2", "If data cannot sync because your login session is old, sign in again."),
    ("d3", "Error E-2001 means the disk is full."),
    ("d4", "Sync runs every fifteen minutes in the background."),
    ("d5", "Change your password in account settings."),
]
def tokens(text):  # keeps IDs like e-1042 together
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())

# 1. Dense stand-in: map words to concepts so paraphrases land close together.
# It knows meanings but not exact IDs, just like many real embedding models.
CONCEPT = {"sync": "SYNC", "synchronize": "SYNC", "error": "FAIL", "fails": "FAIL",
           "cannot": "FAIL", "expired": "OLD", "old": "OLD", "long": "OLD",
           "token": "AUTH", "login": "AUTH", "logged": "AUTH", "session": "AUTH",
           "password": "AUTH", "disk": "STORAGE", "mean": "DEFINE", "means": "DEFINE"}
def dense(query, k=3):
    def vec(t): return Counter(CONCEPT[w] for w in tokens(t) if w in CONCEPT)
    def cos(a, b):
        dot = sum(a[c] * b[c] for c in a)
        n = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))
        return dot / n if n else 0.0
    q = vec(query)
    scored = sorted(((cos(q, vec(t)), i) for i, t in DOCS), key=lambda s: -s[0])
    return [i for s, i in scored if s > 0][:k]

# 2. Sparse retrieval: BM25 rewards rare, exact terms (k1 and b are the usual)
def sparse(query, k=3, k1=1.5, b=0.75):
    docs = {i: tokens(t) for i, t in DOCS}
    avg = sum(map(len, docs.values())) / len(docs)
    scores = Counter()
    for term in set(tokens(query)):
        df = sum(term in d for d in docs.values())
        idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, d in docs.items():
            tf = d.count(term)
            if tf:  # term frequency, damped and normalized by document length
                norm = tf + k1 * (1 - b + b * len(d) / avg)
                scores[i] += idf * tf * (k1 + 1) / norm
    return [i for i, _ in scores.most_common(k)]

# 3. Hybrid: Reciprocal Rank Fusion uses ranks only, so score scales don't matter.
# Fusing by ID also deduplicates; we keep which path found each candidate.
def hybrid(query, k=3, c=60):
    fused, found_by = Counter(), {}
    for name, ranked in (("dense", dense(query)), ("sparse", sparse(query))):
        for rank, i in enumerate(ranked, start=1):
            fused[i] += 1 / (c + rank)
            found_by.setdefault(i, []).append(name)
    return [(i, "+".join(found_by[i])) for i, _ in fused.most_common(k)]

if __name__ == "__main__":
    for q in ["What does E-1042 mean?",
              "My app fails to synchronize after a long time logged out"]:
        print(f"Q: {q}")
        print("  dense: ", *dense(q) or ["(none)"])
        print("  sparse:", *sparse(q) or ["(none)"])
        print("  hybrid:", *(f"{i}({how})" for i, how in hybrid(q)))
