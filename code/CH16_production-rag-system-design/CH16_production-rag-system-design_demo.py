"""Chapter 16 · Production RAG System Design: operating a RAG service safely.
Versioned index rollout, permission-aware caching, retries with backoff,
graceful degradation, and per-stage latency percentiles.
Standard library only: dicts stand in for the index and cache, and a stub
that times out on purpose stands in for a real model provider.
Run:  python ch16_production_rag_system_design_demo.py
"""
import hashlib, statistics

STATE = {"live": "v1", "indexes": {"v1": {"pol#1": "Refunds take 14 days."}}}

# 1. Versioning: build a NEW index version, validate it, then switch traffic
def promote(version, docs, min_docs, probe):
    STATE["indexes"][version] = dict(docs)  # old version stays for rollback
    texts = STATE["indexes"][version].values()
    if len(docs) >= min_docs and any(probe in t.lower() for t in texts):
        STATE["live"] = version
        return f"promoted {version}"
    return f"kept {STATE['live']}: {version} failed validation"

# 2. Cache keys include the user's permissions and the live index version
CACHE = {}
def cache_key(question, user):
    raw = f"{question.lower()}|{sorted(user['groups'])}|{STATE['live']}"
    return hashlib.sha256(raw.encode()).hexdigest()[:12]

def cached(question, user, compute):
    key = cache_key(question, user)
    if key in CACHE:
        return "hit"
    CACHE[key] = compute()
    return "miss"

# 3. Reliability: retry with exponential backoff, then degrade gracefully
def call_with_retry(fn, attempts=3, base=0.2):
    delays = []
    for i in range(attempts):
        try:
            return fn(), delays
        except TimeoutError:
            delays.append(round(base * 2 ** i, 1))  # real code: time.sleep()
    return None, delays

def flaky_model(failures):  # stand-in for a provider that times out
    calls = {"n": 0}
    def generate():
        calls["n"] += 1
        if calls["n"] <= failures:
            raise TimeoutError
        return "Refunds take 10 days."
    return generate

if __name__ == "__main__":
    v2 = {"pol#1": "Refunds take 10 days.", "pol#2": "Returns need a receipt."}
    print(promote("v2", v2, min_docs=2, probe="refund"))
    print(promote("v3", {"pol#9": "Draft"}, min_docs=2, probe="refund"))
    alice, bob = {"groups": ["finance"]}, {"groups": ["support"]}
    ask = lambda: "Refunds take 10 days. [pol#1@v2]"
    for name, user in (("alice", alice), ("alice", alice), ("bob", bob)):
        print(f"cache {cached('Refund time?', user, ask)} for {name}")
    for failures in (2, 3):
        answer, delays = call_with_retry(flaky_model(failures))
        shown = answer or "degraded: sources only [pol#1@v2]"
        print(f"{len(delays)} timeouts, waits {delays} s -> {shown}")
    # 4. Telemetry: p50 and p95 per stage (fixed sample numbers, in ms)
    samples = {"retrieve": [38, 41, 40, 44, 39, 120, 42, 40, 43, 41],
               "generate": [800, 760, 900, 2400, 820, 790, 850, 810, 780, 830]}
    for stage, ms in samples.items():
        p95 = statistics.quantiles(ms, n=20, method="inclusive")[18]
        print(f"{stage}: p50 {statistics.median(ms):.0f} ms, p95 {p95:.0f} ms")
