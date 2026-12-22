"""Chapter 3 · RAG Workflow: one question through the online request lifecycle.
Receive -> rewrite -> retrieve -> filter + re-rank -> build context -> generate
+ validate, with every stage logged under one shared trace ID.
Standard library only: term overlap stands in for vector search, a phrase
bonus for a re-ranker, and quoting the evidence for the LLM call.
Run:  python ch03_rag_workflow_step_by_step_demo.py
"""
import hashlib, re

META = {  # chunk ID -> (region, status, text)
    "ret-us-v2#1": ("us", "current", "Unused items can be returned within 30 days."),
    "ret-us-v2#2": ("us", "current",
                    "Unused items returned after 30 days get store credit only."),
    "ret-us-v1#1": ("us", "retired", "Unused items can be returned within 14 days."),
    "ret-eu-v1#1": ("eu", "current", "Unused items get a refund within 30 days."),
    "ship-us#1": ("us", "current", "Standard shipping takes 3 to 5 business days."),
}
USERS = {"tok-mia": ("mia", "us")}  # token -> (user, region), set by the server
SYNONYMS = {"refund": "return", "returned": "return", "send": "return"}
STOP = {"a", "an", "the", "can", "i", "be", "within", "get", "do", "you", "is"}

def words(text):  # rewrite: lowercase, synonyms, plural s, drop filler words
    out = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [SYNONYMS.get(w, w[:-1] if w.endswith("s") and len(w) > 3 else w)
            for w in out]

def retrieve(q, k):  # 3. first-stage search: term overlap (real: vector index)
    scored = [(len(set(q) & set(words(m[2]))), cid) for cid, m in META.items()]
    return sorted([s for s in scored if s[0] > 0], key=lambda s: -s[0])[:k]

def filter_rerank(cands, q, region):  # 4. trusted metadata filter, then re-rank
    kept = [(score, cid) for score, cid in cands
            if META[cid][0] == region and META[cid][1] == "current"]
    pairs = lambda seq: set(zip(seq, seq[1:]))  # adjacent word pairs
    bonus = lambda cid: 2 * len(pairs(q) & pairs(words(META[cid][2])))
    return sorted(kept, key=lambda s: -(s[0] + bonus(s[1])))  # real: cross-encoder

def build_context(ranked, budget):  # 5. best evidence first, within a budget
    context, used = [], 0
    for _, cid in ranked:
        n = len(META[cid][2].split())
        if used + n <= budget:
            context.append(cid); used += n
    return context, used

def generate_and_validate(context):  # 6. stand-in LLM, then a citation check
    reply = " ".join(f"{META[c][2]} [{c}]" for c in context)
    cited = set(re.findall(r"\[(.+?)\]", reply))
    return reply if cited and cited <= set(context) else None

def answer(token, question, k=4, budget=15):
    trace = hashlib.sha256(question.encode()).hexdigest()[:6]  # real: a uuid
    log = lambda stage, info: print(f"[{trace}] {stage:8} {info}")
    if token not in USERS:  # 1. receive: authenticate before anything else
        return log("receive", "rejected: unknown caller")
    (user, region), q = USERS[token], words(question)  # 2. rewrite the query
    log("receive", f"user={user} region={region}"); log("rewrite", " ".join(q))
    cands = retrieve(q, k); log("retrieve", f"{len(cands)} candidates")
    ranked = filter_rerank(cands, q, region)
    log("filter", f"kept {len(ranked)} " + " > ".join(c for _, c in ranked))
    if not ranked:  # no-result path: abstain instead of guessing
        return log("respond", "no evidence, so the assistant abstains")
    context, used = build_context(ranked, budget)
    log("context", f"{' + '.join(context)} ({used}/{budget} words)")
    reply = generate_and_validate(context)  # a failed check returns None
    log("validate", "citations ok" if reply else "failed"); log("respond", reply)

if __name__ == "__main__":
    answer("tok-mia", "Can I return an unused item after 30 days?")
    answer("tok-mia", "Do you sell gift cards?")
