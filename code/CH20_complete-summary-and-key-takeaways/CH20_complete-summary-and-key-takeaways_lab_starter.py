"""
RAG: The Complete 20-Chapter Field Guide
Chapter 20: Complete Summary & Key Takeaways | Lab STARTER

Complete each exercise below, then run this file and compare with the expected output.
Run:  python CH20_complete-summary-and-key-takeaways_lab_starter.py
Needs: Python 3.10+
"""
import re

STOP = {"the", "is", "are", "what", "when", "how", "do", "a", "on", "at", "there"}
def terms(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

# (versioned source ID, groups allowed to read it, text)
DOCS = [
    ("gym-rules-v2", {"member", "staff"},
     "The gym opens at 6 am. Towels are free for members."),
    ("staff-notes-v1", {"staff"}, "The alarm code changes every Monday."),
]


# ======================================================================
# Exercise 1: Ingest into chunks
# Write chunk, which splits each document into sentences and returns
# triples of chunk ID, groups, and sentence. A chunk ID is the source
# ID, a hash sign, and the sentence number from 1. Print each chunk.
# Expected output:
#   gym-rules-v2#1 -> The gym opens at 6 am.
#   gym-rules-v2#2 -> Towels are free for members.
#   staff-notes-v1#1 -> The alarm code changes every Monday.
# ======================================================================
print("--- Exercise 1 ---")
def chunk(docs):
    # TODO: split each text with re.split(r'(?<=\.)\s+', text) and
    # return a list of (f'{src}#{i}', groups, sentence), i starting at 1
    return []

CHUNKS = chunk(DOCS)
for cid, _, s in CHUNKS:
    print(cid, "->", s)


# ======================================================================
# Exercise 2: Secure retrieval
# Write retrieve. Keep only chunks the user's role may read, score them
# by shared terms, drop zero scores, and return the best k chunk IDs.
# Ask about the alarm code as a member and as staff.
# Expected output:
#   ['gym-rules-v2#1']
#   []
#   ['staff-notes-v1#1']
# ======================================================================
print("--- Exercise 2 ---")
def retrieve(question, role, k=1):
    # TODO: filter CHUNKS by role first, then rank by shared terms
    return []

print(retrieve("When does the gym open?", "member"))
print(retrieve("When does the alarm code change?", "member"))
print(retrieve("When does the alarm code change?", "staff"))


# ======================================================================
# Exercise 3: Evaluate with a golden set
# Run the golden set. A question passes if its expected chunk is
# retrieved, or, when nothing is expected, if nothing is retrieved.
# Print pass or fail per question and the total. One fails: think about
# why.
# Expected output:
#   PASS: Are towels free?
#   PASS: Is there a pool?
#   PASS: What is the alarm code?
#   FAIL: Who cleans the gym?
#   passed 3/4
# ======================================================================
print("--- Exercise 3 ---")
GOLDEN = [  # (question, role, expected chunk ID or None)
    ("Are towels free?", "member", "gym-rules-v2#2"),
    ("Is there a pool?", "member", None),
    ("What is the alarm code?", "member", None),
    ("Who cleans the gym?", "member", None),
]
passed = 0
for q, role, expected in GOLDEN:
    ok = False  # TODO: check retrieve(q, role) against expected
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}: {q}")
print(f"passed {passed}/{len(GOLDEN)}")
