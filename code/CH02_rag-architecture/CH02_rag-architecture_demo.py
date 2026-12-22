"""Chapter 2 · RAG Architecture: two pipelines in plain Python.
Offline indexing: parse -> clean -> chunk -> embed -> index, with metadata.
Online answering: authenticate -> retrieve -> filter -> rank -> validate.
Standard library only: word counts stand in for a real embedding model.
Run:  python ch02_rag_architecture_demo.py
"""
import hashlib, math, re
from collections import Counter

# ---- OFFLINE: the indexing pipeline runs in batches, before anyone asks ----
SOURCES = [  # (doc ID, version, allowed group, raw text from a parser)
    ("leave-policy", "v3", "staff", "Leave Policy\n\n  Full-time employees"
     " are eligible for paid leave after 90 days.\n\nPart-time staff earn"
     " leave pro rata."),
    ("pay-guide", "v1", "hr", "Pay Guide\n\nSalary bands are reviewed"
     " every April."),
]
STOP = {"a", "an", "the", "is", "are", "for", "who", "when", "after", "every"}

def embed(text):  # stand-in vector: word counts (real: an embedding model)
    words = re.findall(r"[a-z0-9]+", text.lower())
    return Counter(w for w in words if w not in STOP)

INDEX = {}  # chunk ID -> record; a stable ID makes re-ingestion idempotent

def ingest(doc_id, version, acl, raw):
    title, *paras = [" ".join(p.split()) for p in raw.split("\n\n")]  # clean
    for n, chunk in enumerate(paras, 1):  # chunk: one paragraph per chunk
        INDEX[f"{doc_id}#{n}"] = {"text": chunk, "vec": embed(chunk),
            "title": title, "version": version, "acl": acl,
            "sha": hashlib.sha256(chunk.encode()).hexdigest()[:8]}

# ---- ONLINE: the answering pipeline runs per request and must be fast ----
USERS = {"tok-ana": ("ana", {"staff"}), "tok-raj": ("raj", {"staff", "hr"})}

def cosine(a, b):
    dot = sum(a[w] * b[w] for w in a)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

def retrieve(question, groups, k=2):
    q = embed(question)
    allowed = [cid for cid, r in INDEX.items() if r["acl"] in groups]  # filter
    scored = [(round(cosine(q, INDEX[cid]["vec"]), 2), cid) for cid in allowed]
    return sorted((s for s in scored if s[0] > 0), reverse=True)[:k]  # rank

def generate(hits):  # stand-in for the LLM call: quote the evidence, cite it
    return " ".join(f"{INDEX[cid]['text']} [{cid}]" for _, cid in hits)

def validate(answer, hits):  # every citation must be a chunk we retrieved
    cited = set(re.findall(r"\[([^\]]+)\]", answer))
    return bool(cited) and cited <= {cid for _, cid in hits}

def ask(token, question):
    if token not in USERS:  # authenticate BEFORE any retrieval happens
        return "rejected: unknown caller"
    user, groups = USERS[token]
    hits = retrieve(question, groups)[:1]  # keep the single best chunk
    if not hits:
        return "no permitted evidence found"
    answer = generate(hits)
    return answer if validate(answer, hits) else "blocked: bad citation"

if __name__ == "__main__":
    for _ in range(2):  # run ingestion twice: same IDs, so no duplicates
        for doc in SOURCES:
            ingest(*doc)
    print(f"offline: indexed {len(INDEX)} chunks")
    for cid, r in INDEX.items():
        print(f"  {cid:15} {r['version']}  acl={r['acl']:5} sha={r['sha']}")
    q1 = "Who is eligible for paid leave?"
    q2 = "When are salary bands reviewed?"
    print("online: ana asks:", q1)
    print("  candidates:", retrieve(q1, USERS["tok-ana"][1]))
    print("  answer:", ask("tok-ana", q1))
    print("ana asks:", q2)
    print("  answer:", ask("tok-ana", q2))
    print("raj asks:", q2)
    print("  answer:", ask("tok-raj", q2))
    print("unknown token:", ask("tok-xyz", q1))
