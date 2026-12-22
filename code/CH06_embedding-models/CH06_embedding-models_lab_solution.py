"""
RAG: The Complete 20-Chapter Field Guide
Chapter 6: Embedding Models | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH06_embedding-models_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
import math

# Pretend outputs of an embedding model: chunk ID -> (model ID, vector)
VECS = {
    "pets#1": ("mini-embed@v2", [0.9, 0.1, 0.0, 0.2]),
    "travel#1": ("mini-embed@v2", [0.1, 0.8, 0.3, 0.0]),
    "food#1": ("mini-embed@v2", [0.0, 0.2, 0.9, 0.1]),
    "pets#2": ("mini-embed@v1", [0.2, 0.0, 0.1, 0.9]),
}
QUERY = ("mini-embed@v2", [0.8, 0.2, 0.1, 0.1])


# ======================================================================
# Exercise 1: Normalize a vector
# Write normalize, which divides every number in a vector by the
# vector's length, so the result has length 1. Normalize the vector 3, 4
# and print it rounded to two places, then print its new length.
# Expected output:
#   [0.6, 0.8]
#   1.0
# ======================================================================
print("--- Exercise 1 ---")
def normalize(vec):
    length = math.sqrt(sum(v * v for v in vec))
    return [v / length for v in vec]

unit = normalize([3, 4])
print([round(v, 2) for v in unit])
print(round(math.sqrt(sum(v * v for v in unit)), 2))


# ======================================================================
# Exercise 2: Cosine similarity
# Write cosine, which normalizes two vectors and returns their dot
# product. Print the similarity between the query and each of the three
# version 2 chunks, rounded to two places.
# Expected output:
#   pets#1 0.98
#   travel#1 0.38
#   food#1 0.18
# ======================================================================
print("--- Exercise 2 ---")
def cosine(a, b):
    return sum(x * y for x, y in zip(normalize(a), normalize(b)))

for cid in ["pets#1", "travel#1", "food#1"]:
    print(cid, round(cosine(QUERY[1], VECS[cid][1]), 2))


# ======================================================================
# Exercise 3: Search one model only
# Write search. Skip any chunk whose model ID differs from the query's,
# and collect those IDs. Score the rest with cosine and return the top k
# as score and ID pairs, best first, plus the skipped list.
# Expected output:
#   hits: [(0.98, 'pets#1'), (0.38, 'travel#1')]
#   skipped: ['pets#2']
# ======================================================================
print("--- Exercise 3 ---")
def search(query, vecs, k=2):
    model, qvec = query
    hits, skipped = [], []
    for cid, (m, vec) in vecs.items():
        if m != model:
            skipped.append(cid)
        else:
            hits.append((round(cosine(qvec, vec), 2), cid))
    return sorted(hits, reverse=True)[:k], skipped

hits, skipped = search(QUERY, VECS)
print("hits:", hits)
print("skipped:", skipped)
