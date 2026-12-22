"""
RAG: The Complete 20-Chapter Field Guide
Chapter 16: Production RAG System Design | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH16_production-rag-system-design_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
import hashlib, statistics

# Sample latencies per pipeline stage, in milliseconds, and the p95 targets
LATENCY_MS = {
    "retrieve": [30, 32, 35, 31, 29, 33, 95, 34, 30, 32],
    "rerank": [60, 62, 58, 61, 64, 59, 63, 60, 62, 61],
    "generate": [700, 720, 690, 2100, 710, 730, 705, 715, 698, 725],
}
SLO_P95_MS = {"retrieve": 100, "rerank": 80, "generate": 1200}

def flaky(failures):
    """Stand-in model call that times out for its first few calls."""
    calls = {"n": 0}
    def call():
        calls["n"] += 1
        if calls["n"] <= failures:
            raise TimeoutError
        return "answer"
    return call


# ======================================================================
# Exercise 1: A safe cache key
# Write cache key. Hash the question, lowercased and trimmed, together
# with the sorted permission groups and the index version. Check that
# case doesn't matter, but groups and version do.
# Expected output:
#   True
#   False
#   False
# ======================================================================
print("--- Exercise 1 ---")
def cache_key(question, groups, version):
    raw = f"{question.strip().lower()}|{sorted(groups)}|{version}"
    return hashlib.sha256(raw.encode()).hexdigest()[:12]

a = cache_key("Refund policy?", ["sales"], "v4")
print(a == cache_key("  refund POLICY? ", ["sales"], "v4"))
print(a == cache_key("Refund policy?", ["support"], "v4"))
print(a == cache_key("Refund policy?", ["sales"], "v5"))


# ======================================================================
# Exercise 2: Retry, then degrade
# Write retry. Call the function up to three times. After each timeout,
# record a wait that doubles from half a second. Return the result and
# the waits. Fall back to sources only when every try fails.
# Expected output:
#   answer after waits [0.5, 1.0]
#   fallback: sources only after waits [0.5, 1.0, 2.0]
# ======================================================================
print("--- Exercise 2 ---")
def retry(fn, attempts=3, base=0.5):
    waits = []
    for i in range(attempts):
        try:
            return fn(), waits
        except TimeoutError:
            waits.append(base * 2 ** i)
    return None, waits

for failures in (2, 5):
    result, waits = retry(flaky(failures))
    print(f"{result or 'fallback: sources only'} after waits {waits}")


# ======================================================================
# Exercise 3: Check latency SLOs
# For each stage, compute the p50 with the median and the p95 with
# inclusive quantiles. Compare the p95 with its target, and print ok or
# SLO miss.
# Expected output:
#   retrieve: p50 32, p95 68, ok
#   rerank: p50 61, p95 64, ok
#   generate: p50 712, p95 1484, SLO miss
# ======================================================================
print("--- Exercise 3 ---")
def report(stage, ms):
    p50 = statistics.median(ms)
    p95 = statistics.quantiles(ms, n=20, method="inclusive")[18]
    status = "ok" if p95 <= SLO_P95_MS[stage] else "SLO miss"
    return f"{stage}: p50 {p50:.0f}, p95 {p95:.0f}, {status}"

for stage, ms in LATENCY_MS.items():
    print(report(stage, ms))
