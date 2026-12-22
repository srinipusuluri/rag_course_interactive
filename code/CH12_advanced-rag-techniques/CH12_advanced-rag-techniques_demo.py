"""Chapter 12 · Advanced RAG Techniques: targeted upgrades to basic RAG.
Classify -> decompose -> expand -> retrieve -> compress -> check coverage.
Standard library only, no API key: word overlap stands in for embeddings,
and simple rules stand in for the LLM that would plan and rewrite queries.
Run:  python ch12_advanced_rag_techniques_demo.py
"""
import re

# Contextual chunks: each passage keeps its section heading, so a short chunk
# still says which plan it is about. (source ID, heading, text)
DOCS = [
    ("billing#4", "Annual plans", "Annual plans can be cancelled within 30 days "
     "for a full refund. After 30 days, unused months are not refunded. "
     "Thank you for being a valued customer."),
    ("billing#5", "Monthly plans", "Monthly plans can be cancelled at any time. "
     "Cancellation takes effect at the end of the billing month."),
    ("billing#6", "Exceptions", "Exception: if an outage lasts over 72 hours, "
     "any plan can be cancelled with a prorated refund. We are happy to help."),
    ("billing#7", "Payment", "We accept credit cards and bank transfers."),
]
STOP = {"the", "a", "an", "for", "and", "of", "to", "can", "be", "is", "are",
        "what", "which", "rules", "including", "compare", "about", "any"}
SYNONYMS = {"cancellation": {"cancel", "cancelled"}, "exception": {"outage"}}

def terms(text):  # lowercase words, minus filler, with a crude plural fix
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w[:-1] if w.endswith("s") and len(w) > 4 else w
            for w in words if w not in STOP}

# 1. Classify: only multi-part questions get the expensive path
def plan(question):
    q = terms(question)
    parts = [f"{p} plan cancellation" for p in ("annual", "monthly") if p in q]
    if "exception" in q:
        parts.append("cancellation exception")
    return parts if len(parts) > 1 else [question]  # simple: one retrieval

# 2. Expansion adds related words but keeps every original term
def expand(query):
    words = terms(query)
    for w in list(words):
        words |= SYNONYMS.get(w, set())
    return words

def retrieve(query, k=1):
    scored = [(len(expand(query) & terms(h + " " + t)), sid, h, t)
              for sid, h, t in DOCS]
    return [s for s in sorted(scored, key=lambda s: -s[0])[:k] if s[0] >= 2]

# 3. Compression: drop sentences with no question terms, but always keep
# numbers and conditions, and never lose the source ID
def compress(question, text):
    keep = []
    for sent in re.split(r"(?<=\.) ", text):
        if expand(question) & terms(sent) or re.search(r"\d|if |unless", sent):
            keep.append(sent)
    return " ".join(keep)

def advanced_answer(question):
    subs = plan(question)
    print(f"plan: {len(subs)} sub-question(s)")
    evidence, covered = {}, 0
    for sub in subs:  # the original question travels with every sub-query
        hits = retrieve(sub)
        covered += bool(hits)
        for _, sid, head, text in hits:
            evidence.setdefault(sid, compress(question + " " + sub, text))
            print(f"  {sub} -> {sid} ({head})")
    if covered < len(subs):  # 4. Validate coverage before generation
        return "Ask a clarifying question: some parts have no evidence."
    before = sum(len(t) for sid, _, t in DOCS if sid in evidence)
    after = sum(len(t) for t in evidence.values())
    print(f"compressed {before} -> {after} chars, {len(evidence)} source(s)")
    return " ".join(f"[{sid}]" for sid in evidence) + " ready for generation"

if __name__ == "__main__":
    print(advanced_answer("Compare the cancellation rules for annual and "
                          "monthly plans, including exceptions."))
    print(advanced_answer("Which payment methods do you accept?"))
    print(advanced_answer("What about the fee for that?"))
