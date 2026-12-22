"""Chapter 19 · Interview Questions & Best Practices: answer with a measurement.
Scenario: "answers are relevant but miss exact policy codes". Benchmark dense,
lexical and hybrid retrieval and measure Recall@1 on golden questions.
Standard library only. dense_terms() stands in for an embedding model and
lexical_terms() for a BM25 index; real systems would use those tools.
"""
import math, re
from collections import Counter

DOCS = {
    "c1": "Policy POL-7714 covers conference fees.",
    "c2": "Policy POL-4417 covers travel meal allowances.",
    "c3": "Policy POL-4471 covers remote work equipment.",
    "c4": "Remote employees can claim home office equipment costs.",
}
STOP = {"what", "does", "is", "can", "which", "get"}
SYN = {"teleworking": "remote", "staff": "employees", "furniture": "equipment"}

# 1. Dense stand-in: catches paraphrases, but blurs codes (digits are lost)
def dense_terms(text):
    words = re.findall(r"[a-z]+", text.lower())
    return Counter(SYN.get(w, w) for w in words if w not in STOP)

def sq(vec):
    return sum(v * v for v in vec.values())

def cosine(a, b):
    norm = math.sqrt(sq(a) * sq(b))
    return sum(a[t] * b[t] for t in a) / norm if norm else 0.0

def dense(q):
    qv = dense_terms(q)
    return ranked({d: cosine(qv, dense_terms(t)) for d, t in DOCS.items()})

# 2. Lexical stand-in: exact terms, with identifiers like pol-4471 kept whole
def lexical_terms(text):
    words = re.findall(r"[a-z]+-\d+|[a-z0-9]+", text.lower())
    return {w for w in words if w not in STOP}

def lexical(q):
    qt = lexical_terms(q)
    return ranked({d: len(qt & lexical_terms(t)) for d, t in DOCS.items()})

def ranked(scores):  # matching docs only, best first; ties keep corpus order
    return [d for d in sorted(scores, key=lambda d: -scores[d]) if scores[d] > 0]

# 3. Hybrid: Reciprocal Rank Fusion adds 1 / (60 + rank) from each list
def hybrid(q, k=60):
    fused = Counter()
    for ranking in (dense(q), lexical(q)):
        for pos, d in enumerate(ranking, 1):
            fused[d] += 1 / (k + pos)
    return ranked(fused)

GOLDEN = [("What does POL-4471 cover?", "c3"),  # (question, relevant chunk)
          ("Which rule is POL-4417?", "c2"),
          ("Can teleworking staff get furniture paid?", "c4")]

if __name__ == "__main__":
    print("POL-4471 -> dense terms", sorted(dense_terms("POL-4471")),
          "| lexical terms", sorted(lexical_terms("POL-4471")))
    print(f"{'golden question':42}dense    lexical  hybrid")
    for q, gold in GOLDEN:
        tops = [(fn(q) or ["--"])[0] for fn in (dense, lexical, hybrid)]
        marks = [f"{t} {'ok' if t == gold else 'MISS'}" for t in tops]
        print(f"{q:42}" + "".join(f"{m:9}" for m in marks).rstrip())
    for fn in (dense, lexical, hybrid):
        hits = sum((fn(q) or ["--"])[0] == gold for q, gold in GOLDEN)
        print(f"{fn.__name__:8} Recall@1 = {hits}/3 = {hits / len(GOLDEN):.2f}")
