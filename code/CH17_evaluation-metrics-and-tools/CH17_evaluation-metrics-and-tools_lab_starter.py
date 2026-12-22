"""
RAG: The Complete 20-Chapter Field Guide
Chapter 17: Evaluation Metrics & Tools | Lab STARTER

Complete each exercise below, then run this file and compare with the expected output.
Run:  python CH17_evaluation-metrics-and-tools_lab_starter.py
Needs: Python 3.10+ (standard library only)
"""
# Golden set: query ID -> IDs of the chunks known to be relevant
GOLDEN = {
    "q1": {"c3", "c5", "c8"},
    "q2": {"c1"},
    "q3": {"c2", "c4"},
}
# Ranked results from two pipeline versions, best first
RUN_A = {
    "q1": ["c3", "c9", "c5", "c2"],
    "q2": ["c7", "c1", "c4", "c6"],
    "q3": ["c6", "c8", "c9", "c2"],
}
RUN_B = {
    "q1": ["c5", "c3", "c7", "c8"],
    "q2": ["c1", "c2", "c7", "c9"],
    "q3": ["c4", "c6", "c2", "c1"],
}


# ======================================================================
# Exercise 1: Precision and recall at k
# Write precision at k and recall at k. Print both for query q1 in run
# A, with k set to 4, rounded to two decimals.
# Expected output:
#   P@4 0.50  R@4 0.67
# ======================================================================
print("--- Exercise 1 ---")
def precision_at_k(ret, rel, k):
    # TODO: relevant items in the top k, divided by k
    return 0.0

def recall_at_k(ret, rel, k):
    # TODO: relevant items in the top k, divided by len(rel)
    return 0.0

ret, rel = RUN_A["q1"], GOLDEN["q1"]
print(f"P@4 {precision_at_k(ret, rel, 4):.2f}  R@4 {recall_at_k(ret, rel, 4):.2f}")


# ======================================================================
# Exercise 2: Mean reciprocal rank
# Write reciprocal rank: one over the position of the first relevant
# result, or zero if none. Print it for each query in run A, then the
# mean over all queries, which is the MRR.
# Expected output:
#   RR: [1.0, 0.5, 0.25]
#   MRR: 0.58
# ======================================================================
print("--- Exercise 2 ---")
def reciprocal_rank(ret, rel):
    # TODO: 1 / position of the first relevant ID (positions start at 1)
    return 0.0

rrs = [reciprocal_rank(RUN_A[q], GOLDEN[q]) for q in GOLDEN]
print("RR:", [round(x, 2) for x in rrs])
print(f"MRR: {sum(rrs) / len(rrs):.2f}")


# ======================================================================
# Exercise 3: Compare two pipelines
# Write mean recall, the average recall at k over every golden query for
# one run. Compare run A and run B with k set to 3, print both scores,
# and print which run wins.
# Expected output:
#   A recall@3: 0.56
#   B recall@3: 0.89
#   winner: B
# ======================================================================
print("--- Exercise 3 ---")
def mean_recall(run, k):
    # TODO: average recall_at_k(run[q], GOLDEN[q], k) over all queries
    return 0.0

a, b = mean_recall(RUN_A, 3), mean_recall(RUN_B, 3)
print(f"A recall@3: {a:.2f}")
print(f"B recall@3: {b:.2f}")
print("winner:", "A" if a > b else "B")
