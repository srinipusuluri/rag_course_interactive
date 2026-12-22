"""Chapter 18 · Challenges & Optimization: diagnose first, then change one thing.
Locates the stage that lost a fact, compares one change against a baseline on
quality and latency together, and builds a permission-aware cache key.
Standard library only. Stage timings are fixed stand-in numbers; real ones come
from tracing (for example OpenTelemetry spans) and golden-set regression runs.
"""
import hashlib

# 1. A trace keeps what every stage saw, so a failure can be located
def diagnose(trace, fact):
    stages = [("source", "source coverage"), ("parsed", "parsing or chunking"),
              ("retrieved", "retrieval"), ("answer", "context or prompt")]
    for stage, fix in stages:  # the first stage missing the fact is the root
        if fact not in trace[stage].lower():
            return f"lost at {stage}: inspect {fix}"
    return "fact present everywhere: check the evaluation"

SRC = "Opened items can be returned within 14 days, except software."
CUT = SRC.split(",")[0] + "."  # the parser dropped the exception clause
ANS = "Yes, opened items can be returned within 14 days."
TRACE_A = {"source": SRC, "parsed": CUT, "retrieved": CUT, "answer": ANS}
TRACE_B = {"source": SRC, "parsed": SRC, "retrieved": SRC, "answer": ANS}

# 2. Change ONE variable (re-rank depth) and compare against the baseline.
# Recall values are recorded golden-set results; stage costs are stand-ins.
RECALL5 = {20: 0.86, 10: 0.85, 5: 0.71}

def stage_ms(depth):
    return {"embed": 40, "search": 30, "rerank": 20 * depth, "llm": 900}

def compare(baseline=20, candidates=(10, 5), max_drop=0.02):
    base = RECALL5[baseline]
    for d in candidates:
        drop = base - RECALL5[d]
        verdict = "keep" if drop <= max_drop else "reject"
        yield d, RECALL5[d], sum(stage_ms(d).values()), verdict

# 3. Cache safely: the key includes who asks and which index answered
def cache_key(question, tenant, roles, index):
    parts = [question.lower().strip(), tenant, "+".join(sorted(roles)), index]
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:12]

if __name__ == "__main__":
    print("trace A:", diagnose(TRACE_A, "software"))
    print("trace B:", diagnose(TRACE_B, "software"))
    ms = stage_ms(20)
    print("stages:", ", ".join(f"{k} {v} ms" for k, v in ms.items()))
    print(f"base depth 20: recall@5 {RECALL5[20]:.2f}, {sum(ms.values())} ms")
    for d, rec, total, verdict in compare():
        print(f"try depth {d:2}: recall@5 {rec:.2f}, {total} ms -> {verdict}")
    for who, idx in [("staff", "v7"), ("staff+manager", "v7"), ("staff", "v8")]:
        key = cache_key("What is our Q3 bonus policy?", "acme", who.split("+"), idx)
        print(f"key {who:13} index {idx}: {key}")
