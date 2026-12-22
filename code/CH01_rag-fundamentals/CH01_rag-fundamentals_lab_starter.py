"""
RAG: The Complete 20-Chapter Field Guide
Chapter 1: RAG Fundamentals | Lab STARTER

Complete each exercise below, then run this file and compare with the expected output.
Run:  python CH01_rag-fundamentals_lab_starter.py
Needs: Python 3.10+ (standard library only)
"""
import re

# A small knowledge base for a school library assistant (source ID, passage)
LIBRARY = [
    ("hours#1", "The school library is open from 8 am to 5 pm on weekdays."),
    ("loans#2", "Students can borrow up to five books for two weeks."),
    ("loans#3", "Late books cost ten cents per day after the due date."),
    ("rooms#1", "Study rooms can be booked online for two hours at a time."),
]
STOP = {"the", "a", "an", "is", "are", "what", "how", "can", "i", "for", "of", "to",
        "on", "at", "do", "does", "many", "much", "when", "there"}

def terms(text):
    """Lowercase words, minus common filler words."""
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


# ======================================================================
# Exercise 1: Score each passage
# Write overlap, which returns how many terms a question and a passage
# share. Print the score of every library passage for the question: how
# many books can students borrow?
# Expected output:
#   hours#1: 0
#   loans#2: 3
#   loans#3: 1
#   rooms#1: 0
# ======================================================================
print("--- Exercise 1 ---")
def overlap(question, passage):
    # TODO: return the number of terms the two texts share (use terms())
    return 0

q = "How many books can students borrow?"
for sid, text in LIBRARY:
    print(f"{sid}: {overlap(q, text)}")


# ======================================================================
# Exercise 2: Retrieve the top passages
# Write retrieve, which returns the best k passages as pairs of score
# and source ID, best first, keeping only scores of at least min score.
# Test one question the library can answer and one it can't.
# Expected output:
#   [(3, 'loans#2'), (1, 'loans#3')]
#   []
# ======================================================================
print("--- Exercise 2 ---")
def retrieve(question, k=2, min_score=1):
    # TODO: score every passage, drop scores below min_score,
    # sort best first, and return the top k as (score, sid) pairs
    return []

print(retrieve("How long can students borrow books?"))
print(retrieve("Is there a swimming pool?"))


# ======================================================================
# Exercise 3: A grounded answer
# Write answer. It keeps only the best passage and returns its text
# followed by its source ID in square brackets. If nothing is retrieved,
# it returns: No evidence found in the library guide.
# Expected output:
#   Late books cost ten cents per day after the due date. [loans#3]
#   No evidence found in the library guide.
# ======================================================================
print("--- Exercise 3 ---")
TEXT = dict(LIBRARY)  # source ID -> passage text

def answer(question):
    hits = retrieve(question, k=1)
    # TODO: no hits -> the no-evidence message;
    # otherwise the passage text, a space, and [source ID]
    return "TODO"

print(answer("How much do late books cost?"))
print(answer("Can I bring my dog?"))
