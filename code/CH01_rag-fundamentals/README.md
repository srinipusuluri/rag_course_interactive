# Lab for Chapter 1: RAG Fundamentals

RAG: The Complete 20-Chapter Field Guide

Files: `CH01_rag-fundamentals_lab_starter.py` (fill in the TODOs) and `CH01_rag-fundamentals_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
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
```

## Exercise 1: Score each passage

Write overlap, which returns how many terms a question and a passage share. Print the score of every library passage for the question: how many books can students borrow?

**Starter code**

```python
def overlap(question, passage):
    # TODO: return the number of terms the two texts share (use terms())
    return 0

q = "How many books can students borrow?"
for sid, text in LIBRARY:
    print(f"{sid}: {overlap(q, text)}")
```

**Expected output**

```text
hours#1: 0
loans#2: 3
loans#3: 1
rooms#1: 0
```

## Exercise 2: Retrieve the top passages

Write retrieve, which returns the best k passages as pairs of score and source ID, best first, keeping only scores of at least min score. Test one question the library can answer and one it can't.

**Starter code**

```python
def retrieve(question, k=2, min_score=1):
    # TODO: score every passage, drop scores below min_score,
    # sort best first, and return the top k as (score, sid) pairs
    return []

print(retrieve("How long can students borrow books?"))
print(retrieve("Is there a swimming pool?"))
```

**Expected output**

```text
[(3, 'loans#2'), (1, 'loans#3')]
[]
```

## Exercise 3: A grounded answer

Write answer. It keeps only the best passage and returns its text followed by its source ID in square brackets. If nothing is retrieved, it returns: No evidence found in the library guide.

**Starter code**

```python
TEXT = dict(LIBRARY)  # source ID -> passage text

def answer(question):
    hits = retrieve(question, k=1)
    # TODO: no hits -> the no-evidence message;
    # otherwise the passage text, a space, and [source ID]
    return "TODO"

print(answer("How much do late books cost?"))
print(answer("Can I bring my dog?"))
```

**Expected output**

```text
Late books cost ten cents per day after the due date. [loans#3]
No evidence found in the library guide.
```

---

## Solutions

### Exercise 1: Score each passage

```python
def overlap(question, passage):
    return len(terms(question) & terms(passage))

q = "How many books can students borrow?"
for sid, text in LIBRARY:
    print(f"{sid}: {overlap(q, text)}")
```

### Exercise 2: Retrieve the top passages

```python
def retrieve(question, k=2, min_score=1):
    q = terms(question)
    scored = [(len(q & terms(text)), sid) for sid, text in LIBRARY]
    scored = [s for s in scored if s[0] >= min_score]
    return sorted(scored, key=lambda s: -s[0])[:k]

print(retrieve("How long can students borrow books?"))
print(retrieve("Is there a swimming pool?"))
```

### Exercise 3: A grounded answer

```python
TEXT = dict(LIBRARY)  # source ID -> passage text

def answer(question):
    hits = retrieve(question, k=1)
    if not hits:
        return "No evidence found in the library guide."
    sid = hits[0][1]
    return f"{TEXT[sid]} [{sid}]"

print(answer("How much do late books cost?"))
print(answer("Can I bring my dog?"))
```
