"""
RAG: The Complete 20-Chapter Field Guide
Chapter 19: Interview Questions & Best Practices | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH19_interview-questions-and-best-practices_lab_solution.py
Needs: Python 3.10+
"""
import re

STOP = {"are", "is", "the", "when", "what", "how", "do", "does", "a"}
def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

# Chunk ID -> (text, groups allowed to read it)
CHUNKS = {
    "k1": ("Refunds are issued within 10 business days.", {"all"}),
    "k2": ("Executive bonuses are paid each March.", {"hr"}),
    "k3": ("Refund requests need the original receipt.", {"all"}),
    "k4": ("Salary bands are reviewed every year.", {"hr"}),
}
# Traced requests: (relevant chunk, retrieved chunks, answer, key fact)
CASES = [
    ("k1", ["k3", "k1"], "Refunds take 10 business days.", "10 business days"),
    ("k3", ["k1"], "Refunds take 10 business days.", "receipt"),
    ("k3", ["k3", "k1"], "Refunds are usually quick.", "receipt"),
]


# ======================================================================
# Exercise 1: Debug a wrong answer
# Write diagnose. If the relevant chunk was not retrieved, it's a
# retrieval failure. If it was retrieved but the answer lacks the key
# fact, it's a generation failure. Otherwise it's ok. Print a verdict
# for each case.
# Expected output:
#   case 1: ok
#   case 2: retrieval failure
#   case 3: generation failure
# ======================================================================
print("--- Exercise 1 ---")
def diagnose(gold, retrieved, answer, fact):
    if gold not in retrieved:
        return "retrieval failure"
    if fact not in answer.lower():
        return "generation failure"
    return "ok"

for i, case in enumerate(CASES, 1):
    print(f"case {i}: {diagnose(*case)}")


# ======================================================================
# Exercise 2: Filter during retrieval
# Write search. It keeps only chunks the user may read, meaning their
# groups or all, and that share a word with the question. Try the bonus
# question as staff and as HR, and a refund question as staff.
# Expected output:
#   staff: []
#   hr: ['k2']
#   staff: ['k1']
# ======================================================================
print("--- Exercise 2 ---")
def search(question, user_groups):
    allowed = user_groups | {"all"}
    q = words(question)
    return [cid for cid, (text, groups) in CHUNKS.items()
            if groups & allowed and q & words(text)]

print("staff:", search("When are bonuses paid?", {"staff"}))
print("hr:", search("When are bonuses paid?", {"hr"}))
print("staff:", search("How do refunds work?", {"staff"}))


# ======================================================================
# Exercise 3: Reciprocal rank fusion
# Write fuse, which adds one over sixty plus the rank for each chunk in
# each list, then sorts best first. Fuse the dense and sparse lists and
# print each chunk with its score rounded to four decimals.
# Expected output:
#   [('k1', 0.0325), ('k3', 0.0323), ('k2', 0.0161), ('k4', 0.0159)]
# ======================================================================
print("--- Exercise 3 ---")
DENSE = ["k3", "k1", "k4"]
SPARSE = ["k1", "k2", "k3"]

def fuse(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for pos, cid in enumerate(ranking, 1):
            scores[cid] = scores.get(cid, 0) + 1 / (k + pos)
    return sorted(scores.items(), key=lambda s: -s[1])

print([(cid, round(s, 4)) for cid, s in fuse([DENSE, SPARSE])])
