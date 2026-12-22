"""Chapter 20 · Complete Summary: the whole course in one small pipeline.
Ingest -> index -> secure retrieval -> grounded answer -> evaluation.
Standard library only. Term overlap stands in for embeddings and a vector DB;
generate() stands in for an LLM call that must cite sources and abstain.
Run:  python ch20_complete_summary_and_key_takeaways_demo.py
"""
import re

# 1. Ingest: versioned sources with owners' ACLs, split into sentence chunks
SOURCES = [
    ("handbook-v3", {"staff", "hr"},
     "Staff get 20 vacation days. Unused days expire in March."),
    ("pay-v1", {"hr"},
     "Bonuses are paid in June. Pay bands are reviewed every year."),
    ("it-v2", {"staff", "hr"}, "Laptops are replaced every 3 years."),
]
STOP = {"are", "is", "the", "in", "on", "what", "when", "how", "do"}

def terms(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

INDEX = [{"id": f"{src}#{i}", "text": s, "acl": acl, "terms": terms(s)}
         for src, acl, text in SOURCES
         for i, s in enumerate(re.split(r"(?<=\.)\s+", text), 1)]

# 2. Secure retrieval: filter by the verified user's groups BEFORE ranking
def retrieve(question, user_groups, k=2):
    q = terms(question)
    allowed = [c for c in INDEX if c["acl"] & user_groups]
    scored = sorted(((len(q & c["terms"]), c["id"], c) for c in allowed),
                    key=lambda s: -s[0])
    return [c for score, _, c in scored[:k] if score > 0]

# 3. Grounded generation: cite the evidence, abstain when there is none
def answer(question, user_groups):
    chunks = retrieve(question, user_groups)
    if not chunks:
        return "Not found in sources you can access.", []
    best = chunks[0]  # stand-in for an LLM told to answer only from evidence
    return f"{best['text']} [{best['id']}]", [c["id"] for c in chunks]

# 4. Evaluate: golden questions with the expected chunk, None = must abstain
GOLDEN = [("How many vacation days do staff get?", "staff", "handbook-v3#1"),
          ("When are bonuses paid?", "hr", "pay-v1#1"),
          ("When are bonuses paid?", "staff", None),  # not authorized
          ("What is on the cafeteria menu?", "staff", None)]  # not in sources

if __name__ == "__main__":
    print(f"indexed {len(INDEX)} chunks from {len(SOURCES)} versioned sources")
    passed = 0
    for q, role, expected in GOLDEN:
        text, ids = answer(q, {role})
        ok = expected in ids if expected else not ids
        passed += ok
        print(f"[{role:5}] {q}\n   -> {text}  {'PASS' if ok else 'FAIL'}")
    print(f"golden set: {passed}/{len(GOLDEN)} passed (2 answer, 2 abstain)")
