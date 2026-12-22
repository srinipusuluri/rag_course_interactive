# Lab for Chapter 20: Complete Summary & Key Takeaways

RAG: The Complete 20-Chapter Field Guide

Files: `CH20_complete-summary-and-key-takeaways_lab_starter.py` (fill in the TODOs) and `CH20_complete-summary-and-key-takeaways_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+. No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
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
```

## Exercise 1: Ingest into chunks

Write chunk, which splits each document into sentences and returns triples of chunk ID, groups, and sentence. A chunk ID is the source ID, a hash sign, and the sentence number from 1. Print each chunk.

**Starter code**

```python
def chunk(docs):
    # TODO: split each text with re.split(r'(?<=\.)\s+', text) and
    # return a list of (f'{src}#{i}', groups, sentence), i starting at 1
    return []

CHUNKS = chunk(DOCS)
for cid, _, s in CHUNKS:
    print(cid, "->", s)
```

**Expected output**

```text
gym-rules-v2#1 -> The gym opens at 6 am.
gym-rules-v2#2 -> Towels are free for members.
staff-notes-v1#1 -> The alarm code changes every Monday.
```

## Exercise 2: Secure retrieval

Write retrieve. Keep only chunks the user's role may read, score them by shared terms, drop zero scores, and return the best k chunk IDs. Ask about the alarm code as a member and as staff.

**Starter code**

```python
def retrieve(question, role, k=1):
    # TODO: filter CHUNKS by role first, then rank by shared terms
    return []

print(retrieve("When does the gym open?", "member"))
print(retrieve("When does the alarm code change?", "member"))
print(retrieve("When does the alarm code change?", "staff"))
```

**Expected output**

```text
['gym-rules-v2#1']
[]
['staff-notes-v1#1']
```

## Exercise 3: Evaluate with a golden set

Run the golden set. A question passes if its expected chunk is retrieved, or, when nothing is expected, if nothing is retrieved. Print pass or fail per question and the total. One fails: think about why.

**Starter code**

```python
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
```

**Expected output**

```text
PASS: Are towels free?
PASS: Is there a pool?
PASS: What is the alarm code?
FAIL: Who cleans the gym?
passed 3/4
```

---

## Solutions

### Exercise 1: Ingest into chunks

```python
def chunk(docs):
    out = []
    for src, groups, text in docs:
        for i, s in enumerate(re.split(r"(?<=\.)\s+", text), 1):
            out.append((f"{src}#{i}", groups, s))
    return out

CHUNKS = chunk(DOCS)
for cid, _, s in CHUNKS:
    print(cid, "->", s)
```

### Exercise 2: Secure retrieval

```python
def retrieve(question, role, k=1):
    q = terms(question)
    scored = [(len(q & terms(s)), cid) for cid, groups, s in CHUNKS
              if role in groups]
    scored = sorted([x for x in scored if x[0] > 0], key=lambda x: -x[0])
    return [cid for _, cid in scored[:k]]

print(retrieve("When does the gym open?", "member"))
print(retrieve("When does the alarm code change?", "member"))
print(retrieve("When does the alarm code change?", "staff"))
```

### Exercise 3: Evaluate with a golden set

```python
GOLDEN = [  # (question, role, expected chunk ID or None)
    ("Are towels free?", "member", "gym-rules-v2#2"),
    ("Is there a pool?", "member", None),
    ("What is the alarm code?", "member", None),
    ("Who cleans the gym?", "member", None),
]
passed = 0
for q, role, expected in GOLDEN:
    ids = retrieve(q, role)
    ok = expected in ids if expected else not ids
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}: {q}")
print(f"passed {passed}/{len(GOLDEN)}")
```
