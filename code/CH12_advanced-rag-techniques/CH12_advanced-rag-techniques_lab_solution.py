"""
RAG: The Complete 20-Chapter Field Guide
Chapter 12: Advanced RAG Techniques | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH12_advanced-rag-techniques_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
import re

# A small hotel policy knowledge base (source ID, passage)
HOTEL = [
    ("stay#1", "Check-in starts at 3 pm. Early check-in is possible if a room is "
               "ready. We look forward to welcoming you."),
    ("pets#1", "A dog under 15 kg is welcome for 25 dollars per night. "
               "Our staff love animals."),
    ("park#1", "Parking costs 12 dollars per day. Electric cars charge for free."),
]
STOP = {"the", "a", "an", "is", "are", "can", "i", "my", "there", "what",
        "when", "where", "to", "for", "of", "it", "do", "you"}
SYNONYMS = {"dog": {"pet"}, "car": {"parking"}, "park": {"parking"}}

def terms(text):
    """Lowercase words, minus common filler words."""
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

def best_source(query):
    """Source ID of the passage sharing most terms, or None."""
    score, sid = max((len(terms(query) & terms(t)), s) for s, t in HOTEL)
    return sid if score else None


# ======================================================================
# Exercise 1: Expand a query
# Write expand, which returns a question's terms plus any synonyms from
# the SYNONYMS table, keeping every original term. Print the sorted
# terms for two questions.
# Expected output:
#   ['bring', 'dog', 'pet']
#   ['car', 'park', 'parking']
# ======================================================================
print("--- Exercise 1 ---")
def expand(question):
    words = terms(question)
    for w in list(words):
        words |= SYNONYMS.get(w, set())
    return words

print(sorted(expand("Can I bring my dog?")))
print(sorted(expand("Where do I park my car?")))


# ======================================================================
# Exercise 2: Decompose and cover
# Write decompose, which splits a question into sub-questions at commas
# and the word and. Retrieve a source for each part with best source,
# and print no evidence for a part that finds nothing.
# Expected output:
#   Is parking free -> park#1
#   can I bring my dog -> pets#1
#   is there a pool -> no evidence
# ======================================================================
print("--- Exercise 2 ---")
def decompose(question):
    return re.split(r",? and |, ", question.rstrip("?"))

q = "Is parking free, can I bring my dog, and is there a pool?"
for sub in decompose(q):
    print(f"{sub} -> {best_source(sub) or 'no evidence'}")


# ======================================================================
# Exercise 3: Compress safely
# Write compress. Keep a sentence if it shares a term with the question,
# or holds a number or the word if. Print the compressed text and the
# character counts before and after.
# Expected output:
#   Check-in starts at 3 pm. Early check-in is possible if a room is ready.
#   chars: 105 -> 71
# ======================================================================
print("--- Exercise 3 ---")
TEXT = dict(HOTEL)

def compress(question, passage):
    keep = []
    for sent in re.split(r"(?<=\.) ", passage):
        if terms(question) & terms(sent) or re.search(r"\d|\bif\b", sent):
            keep.append(sent)
    return " ".join(keep)

short = compress("When can I check in?", TEXT["stay#1"])
print(short)
print(f"chars: {len(TEXT['stay#1'])} -> {len(short)}")
