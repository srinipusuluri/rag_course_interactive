"""Chapter 17 · Evaluation Metrics & Tools: score retrieval and answers separately.
Precision@k, Recall@k, MRR and nDCG@k on a tiny golden set, plus faithfulness.
Standard library only. faithfulness() is a stand-in for an LLM judge or NLI model.
Run:  python ch17_evaluation_metrics_and_tools_demo.py
"""
import math, re

# 1. Golden set v1: question ID -> relevant chunks, graded 3 (key) or 1 (useful)
GOLDEN_V1 = {
    "warranty": {"w1": 3, "w2": 1},
    "returns": {"r1": 3, "r3": 3, "r4": 1},
    "reset": {"s1": 3},
}
# Recorded output of pipeline v1 for each golden question, best first
RUN_V1 = {
    "warranty": ["w1", "r1", "w2", "s1", "r2"],
    "returns": ["r2", "r1", "w1", "r3", "w2"],
    "reset": ["s2", "w1", "r1", "r2", "w2"],
}

# 2. Retrieval metrics: each answers a different question about the ranking
def precision_at_k(ret, rel, k):  # how much of the top k is relevant?
    return len(rel.keys() & ret[:k]) / k

def recall_at_k(ret, rel, k):  # how much of the relevant set did we find?
    return len(rel.keys() & ret[:k]) / len(rel)

def reciprocal_rank(ret, rel):  # how early is the first relevant hit?
    return next((1 / i for i, c in enumerate(ret, 1) if c in rel), 0.0)

def ndcg_at_k(ret, rel, k):  # graded gains, discounted by position
    dcg = sum(rel.get(c, 0) / math.log2(i + 1) for i, c in enumerate(ret[:k], 1))
    best = sorted(rel.values(), reverse=True)[:k]
    ideal = sum(g / math.log2(i + 1) for i, g in enumerate(best, 1))
    return dcg / ideal

# 3. Faithfulness: share of answer claims supported by the retrieved evidence.
# Stand-in judge: a claim is supported if 75% of its terms are in the evidence.
# Real tools use an LLM judge, calibrated against expert-reviewed samples.
STOP = {"the", "a", "an", "is", "are", "not", "has", "by", "for", "of", "to"}

def terms(text):
    return {w for w in re.findall(r"[a-z0-9-]+", text.lower()) if w not in STOP}

def faithfulness(answer, evidence):
    ev = terms(evidence)
    claims = [c for c in re.split(r"(?<=\.)\s+", answer) if c]
    bad = [c for c in claims if len(terms(c) & ev) < 0.75 * len(terms(c))]
    return 1 - len(bad) / len(claims), bad

if __name__ == "__main__":
    K = 5
    print(f"{'question':10} P@5   R@5   RR    nDCG@5")
    rows = []
    for qid, rel in GOLDEN_V1.items():
        ret = RUN_V1[qid]
        row = (precision_at_k(ret, rel, K), recall_at_k(ret, rel, K),
               reciprocal_rank(ret, rel), ndcg_at_k(ret, rel, K))
        rows.append(row)
        print(f"{qid:10} " + "  ".join(f"{x:.2f}" for x in row))
    means = [sum(col) / len(rows) for col in zip(*rows)]
    print(f"{'mean':10} " + "  ".join(f"{x:.2f}" for x in means), "<- MRR is mean RR")
    evidence = ("The router has a two-year limited warranty. "
                "Water damage is not covered by the warranty.")
    answer = ("The router has a two-year warranty. Water damage is not covered. "
              "Extended plans add a third year.")
    score, bad = faithfulness(answer, evidence)
    print(f"faithfulness: {score:.2f}")
    print("unsupported claim:", bad[0])
