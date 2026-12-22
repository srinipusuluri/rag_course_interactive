"""Chapter 8 · Similarity Search: metrics, ranking, top-k, thresholds, diversity.
Standard library only. The 3-number vectors are toy stand-ins for real
embeddings, which have hundreds of dimensions and come from an embedding model.
Run:  python ch08_similarity_search_demo.py
"""
import math

# 1. Toy vectors: (chunk ID, source document, vector)
QUERY = (1.0, 0.2, 0.0)  # think: "How do I get a refund?"
CHUNKS = [
    ("refund#1", "refund", (0.9, 0.3, 0.1)),
    ("refund#2", "refund", (0.88, 0.32, 0.12)),  # near-duplicate of refund#1
    ("billing#4", "billing", (2.0, 1.5, 0.4)),   # long vector, nearby direction
    ("shipping#2", "shipping", (0.3, 0.9, 0.2)),
    ("careers#1", "careers", (0.0, 0.1, 1.0)),
]

# 2. Three common metrics: two similarities (higher = closer), one distance
def dot(a, b):  # direction AND length both count
    return sum(x * y for x, y in zip(a, b))

def cosine(a, b):  # angle only: vector length is divided out
    return dot(a, b) / (math.sqrt(dot(a, a)) * math.sqrt(dot(b, b)))

def euclidean(a, b):  # straight-line distance: SMALLER means closer
    return math.dist(a, b)

def rank(metric, higher_is_closer=True):
    scored = [(metric(QUERY, vec), cid) for cid, _, vec in CHUNKS]
    return sorted(scored, reverse=higher_is_closer)

# 3. Top-k by cosine, with an optional threshold and one chunk per document
def top_k(k, threshold=None, one_per_doc=False):
    doc_of = {cid: doc for cid, doc, _ in CHUNKS}
    picked, seen = [], set()
    for score, cid in rank(cosine):
        if threshold is not None and score < threshold:
            break  # the list is sorted, so everything after is weaker
        if one_per_doc and doc_of[cid] in seen:
            continue  # near-duplicate from a document we already have
        picked.append(cid)
        seen.add(doc_of[cid])
    return picked[:k]

if __name__ == "__main__":
    print(f"{'chunk':11} {'cosine':>6} {'dot':>5} {'euclid':>6}")
    for cid, _, vec in CHUNKS:
        c, d, e = cosine(QUERY, vec), dot(QUERY, vec), euclidean(QUERY, vec)
        print(f"{cid:11} {c:6.2f} {d:5.2f} {e:6.2f}")
    for name, metric, high in [("cosine", cosine, True), ("dot", dot, True),
                               ("euclidean", euclidean, False)]:
        print(f"rank by {name + ':':10}", *[cid for _, cid in rank(metric, high)][:3])
    print("top 4, cosine >= 0.5: ", *top_k(4, threshold=0.5))
    print("top 3, one per doc:   ", *top_k(3, one_per_doc=True))
