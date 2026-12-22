# Lab for Chapter 19: Interview Questions & Best Practices

RAG: The Complete 20-Chapter Field Guide

Files: `CH19_interview-questions-and-best-practices_lab_starter.py` (fill in the TODOs) and `CH19_interview-questions-and-best-practices_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+. No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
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
```

## Exercise 1: Debug a wrong answer

Write diagnose. If the relevant chunk was not retrieved, it's a retrieval failure. If it was retrieved but the answer lacks the key fact, it's a generation failure. Otherwise it's ok. Print a verdict for each case.

**Starter code**

```python
def diagnose(gold, retrieved, answer, fact):
    # TODO: retrieval failure, generation failure, or ok
    return "TODO"

for i, case in enumerate(CASES, 1):
    print(f"case {i}: {diagnose(*case)}")
```

**Expected output**

```text
case 1: ok
case 2: retrieval failure
case 3: generation failure
```

## Exercise 2: Filter during retrieval

Write search. It keeps only chunks the user may read, meaning their groups or all, and that share a word with the question. Try the bonus question as staff and as HR, and a refund question as staff.

**Starter code**

```python
def search(question, user_groups):
    # TODO: allowed = user_groups plus 'all'; keep chunk IDs whose
    # groups overlap allowed AND whose text shares a word with the question
    return []

print("staff:", search("When are bonuses paid?", {"staff"}))
print("hr:", search("When are bonuses paid?", {"hr"}))
print("staff:", search("How do refunds work?", {"staff"}))
```

**Expected output**

```text
staff: []
hr: ['k2']
staff: ['k1']
```

## Exercise 3: Reciprocal rank fusion

Write fuse, which adds one over sixty plus the rank for each chunk in each list, then sorts best first. Fuse the dense and sparse lists and print each chunk with its score rounded to four decimals.

**Starter code**

```python
DENSE = ["k3", "k1", "k4"]
SPARSE = ["k1", "k2", "k3"]

def fuse(rankings, k=60):
    # TODO: score[cid] += 1 / (k + rank), ranks start at 1;
    # return (cid, score) pairs sorted best first
    return []

print([(cid, round(s, 4)) for cid, s in fuse([DENSE, SPARSE])])
```

**Expected output**

```text
[('k1', 0.0325), ('k3', 0.0323), ('k2', 0.0161), ('k4', 0.0159)]
```

---

## Solutions

### Exercise 1: Debug a wrong answer

```python
def diagnose(gold, retrieved, answer, fact):
    if gold not in retrieved:
        return "retrieval failure"
    if fact not in answer.lower():
        return "generation failure"
    return "ok"

for i, case in enumerate(CASES, 1):
    print(f"case {i}: {diagnose(*case)}")
```

### Exercise 2: Filter during retrieval

```python
def search(question, user_groups):
    allowed = user_groups | {"all"}
    q = words(question)
    return [cid for cid, (text, groups) in CHUNKS.items()
            if groups & allowed and q & words(text)]

print("staff:", search("When are bonuses paid?", {"staff"}))
print("hr:", search("When are bonuses paid?", {"hr"}))
print("staff:", search("How do refunds work?", {"staff"}))
```

### Exercise 3: Reciprocal rank fusion

```python
DENSE = ["k3", "k1", "k4"]
SPARSE = ["k1", "k2", "k3"]

def fuse(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for pos, cid in enumerate(ranking, 1):
            scores[cid] = scores.get(cid, 0) + 1 / (k + pos)
    return sorted(scores.items(), key=lambda s: -s[1])

print([(cid, round(s, 4)) for cid, s in fuse([DENSE, SPARSE])])
```
