"""
RAG: The Complete 20-Chapter Field Guide
Chapter 3: RAG Workflow: Step by Step | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH03_rag-workflow-step-by-step_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
import re

# Library help-desk chunks: chunk ID -> (branch, status, text)
CHUNKS = {
    "fines-v3#1": ("north", "current", "Overdue books cost 25 cents per day."),
    "fines-v2#1": ("north", "retired", "Overdue books cost 10 cents per day."),
    "fines-s#1": ("south", "current", "Overdue books cost 20 cents per day."),
    "hours#1": ("north", "current", "The north branch opens at 9 am daily."),
}
SYNONYMS = {"late": "overdue", "fee": "cost", "fine": "cost"}
STOP = {"the", "a", "is", "what", "how", "much", "for", "i", "per", "my", "at"}


# ======================================================================
# Exercise 1: Rewrite the query
# Write rewrite, which lowercases a text, splits it into words, drops
# the stop words, and maps each word through SYNONYMS. Print the
# rewritten form of: what is the late fee for my books?
# Expected output:
#   ['overdue', 'cost', 'books']
# ======================================================================
print("--- Exercise 1 ---")
def rewrite(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [SYNONYMS.get(w, w) for w in words if w not in STOP]

print(rewrite("What is the late fee for my books?"))


# ======================================================================
# Exercise 2: Filter, then rank
# Write candidates. Keep only chunks for the caller's branch with a
# current status, score each by how many rewritten terms it shares, drop
# zero scores, and return score and ID pairs, best first. Try both
# branches.
# Expected output:
#   [(3, 'fines-v3#1')]
#   [(3, 'fines-s#1')]
# ======================================================================
print("--- Exercise 2 ---")
def candidates(terms, branch):
    out = []
    for cid, (br, status, text) in CHUNKS.items():
        if br == branch and status == "current":
            score = len(set(terms) & set(rewrite(text)))
            if score:
                out.append((score, cid))
    return sorted(out, key=lambda s: (-s[0], s[1]))

q = rewrite("What is the late fee for my books?")
print(candidates(q, "north"))
print(candidates(q, "south"))


# ======================================================================
# Exercise 3: A traced workflow
# Write respond. Log the rewrite and the number of hits, each line
# starting with the trace ID in square brackets. With no hits, return
# the no-evidence message. Otherwise return the best chunk's text and
# its ID in square brackets.
# Expected output:
#   [r1] rewrite overdue cost
#   [r1] retrieve 1 hits
#   Overdue books cost 20 cents per day. [fines-s#1]
#   [r2] rewrite can bring cat
#   [r2] retrieve 0 hits
#   No evidence found. Please ask the front desk.
# ======================================================================
print("--- Exercise 3 ---")
def respond(trace, question, branch):
    terms = rewrite(question)
    print(f"[{trace}] rewrite {' '.join(terms)}")
    hits = candidates(terms, branch)
    print(f"[{trace}] retrieve {len(hits)} hits")
    if not hits:
        return "No evidence found. Please ask the front desk."
    cid = hits[0][1]
    return f"{CHUNKS[cid][2]} [{cid}]"

print(respond("r1", "How much is the late fee?", "south"))
print(respond("r2", "Can I bring my cat?", "north"))
