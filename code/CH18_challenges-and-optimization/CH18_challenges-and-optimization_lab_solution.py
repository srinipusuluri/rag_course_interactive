"""
RAG: The Complete 20-Chapter Field Guide
Chapter 18: Challenges & Optimization | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH18_challenges-and-optimization_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
# Measured stage latencies for one traced request, in milliseconds
STAGES_MS = {"parse": 15, "embed": 60, "search": 45, "rerank": 280, "generate": 1100}

# Baseline configuration and four experiments, with golden-set recall and latency
BASELINE = {"chunk": 400, "top_k": 20, "model": "m1", "recall": 0.80, "ms": 1500}
EXPERIMENTS = {
    "exp1": {"chunk": 400, "top_k": 10, "model": "m1", "recall": 0.79, "ms": 1300},
    "exp2": {"chunk": 300, "top_k": 10, "model": "m2", "recall": 0.83, "ms": 1250},
    "exp3": {"chunk": 400, "top_k": 5, "model": "m1", "recall": 0.72, "ms": 1150},
    "exp4": {"chunk": 400, "top_k": 20, "model": "m2", "recall": 0.80, "ms": 1400},
}
SETTINGS = ("chunk", "top_k", "model")


# ======================================================================
# Exercise 1: Find the slowest stage
# Find the slowest stage in the traced request and its share of the
# total latency. Print its name, its milliseconds, and its percentage of
# the total.
# Expected output:
#   slowest: generate (1100 ms, 73% of 1500 ms)
# ======================================================================
print("--- Exercise 1 ---")
def slowest(stages):
    name = max(stages, key=stages.get)
    return name, stages[name], 100 * stages[name] / sum(stages.values())

name, ms, pct = slowest(STAGES_MS)
print(f"slowest: {name} ({ms} ms, {pct:.0f}% of {sum(STAGES_MS.values())} ms)")


# ======================================================================
# Exercise 2: One change at a time
# Write changed, which lists the settings an experiment changed compared
# with the baseline. Print each experiment with its changes, and flag
# any that changed more than one setting.
# Expected output:
#   exp1: ['top_k'] -> ok
#   exp2: ['chunk', 'model', 'top_k'] -> too many changes
#   exp3: ['top_k'] -> ok
#   exp4: ['model'] -> ok
# ======================================================================
print("--- Exercise 2 ---")
def changed(config):
    return sorted(s for s in SETTINGS if config[s] != BASELINE[s])

for name, cfg in EXPERIMENTS.items():
    diff = changed(cfg)
    print(f"{name}: {diff} ->", "ok" if len(diff) == 1 else "too many changes")


# ======================================================================
# Exercise 3: Pick a safe speed-up
# Keep only experiments that changed one setting and lost at most 0.02
# recall against the baseline. Print the candidates, then choose the
# fastest one.
# Expected output:
#   candidates: ['exp1', 'exp4']
#   choose exp1: 1300 ms, recall 0.79
# ======================================================================
print("--- Exercise 3 ---")
def safe(config, max_drop=0.02):
    drop = round(BASELINE["recall"] - config["recall"], 4)
    return len(changed(config)) == 1 and drop <= max_drop

cands = [n for n, c in EXPERIMENTS.items() if safe(c)]
print("candidates:", cands)
if cands:
    best = min(cands, key=lambda n: EXPERIMENTS[n]["ms"])
    e = EXPERIMENTS[best]
    print(f"choose {best}: {e['ms']} ms, recall {e['recall']:.2f}")
