# Lab for Chapter 10: Re-ranking

RAG: The Complete 20-Chapter Field Guide

Files: `CH10_re-ranking_lab_starter.py` (fill in the TODOs) and `CH10_re-ranking_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
import re

# Rail help desk passages (ID, text)
DOCS = [
    ("tickets#1", "Ticket prices, ticket types, ticket offices and ticket machines."),
    ("dates#2", "Date of travel, date format and date of birth on the booking."),
    ("change#1", "You can change the date on a ticket up to one day before travel."),
    ("refund#3", "Refunds take five days to arrive."),
    ("change#2", "A change fee of five dollars applies to every ticket."),
]
STOP = {"can", "i", "my", "the", "a", "you", "to", "of", "on", "and"}
Q = "Can I change my ticket date?"
TEXT = dict(DOCS)

def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def first_stage(query, depth):
    """Cheap first stage: counts every occurrence of a query word."""
    q = set(words(query))
    scored = [(sum(w in q for w in words(t)), i) for i, t in DOCS]
    return [i for s, i in sorted(scored, key=lambda s: -s[0]) if s > 0][:depth]
```

## Exercise 1: Score a pair

Write coverage: the share of the query's distinct words that appear in the passage, rounded to 2 places. Print it for change number 1, change number 2 and tickets number 1.

**Starter code**

```python
def coverage(query, passage):
    # TODO: distinct query words found in the passage / distinct query words
    return 0.0

for i in ["change#1", "change#2", "tickets#1"]:
    print(i, coverage(Q, TEXT[i]))
```

**Expected output**

```text
change#1 1.0
change#2 0.67
tickets#1 0.33
```

## Exercise 2: Re-rank the pool

Print the first-stage pool for depth 4. Then write rerank, which scores each pooled ID with coverage, sorts best first and keeps the top keep pairs of score and ID.

**Starter code**

```python
def rerank(query, pool, keep):
    # TODO: (coverage, ID) for each pooled ID, best first, top keep
    return []

print(first_stage(Q, 4))
print(rerank(Q, first_stage(Q, 4), 2))
```

**Expected output**

```text
['tickets#1', 'dates#2', 'change#1', 'change#2']
[(1.0, 'change#1'), (0.67, 'change#2')]
```

## Exercise 3: Diagnose a miss

Write found, which runs the first stage at a given depth, re-ranks, keeps 2, and says whether the target ID made the context. Try depths 2, 3 and 4 for change number 1.

**Starter code**

```python
def found(query, target, depth, keep=2):
    # TODO: True if target is among the IDs rerank keeps
    return None

for depth in (2, 3, 4):
    print(f"depth {depth}: {found(Q, 'change#1', depth)}")
```

**Expected output**

```text
depth 2: False
depth 3: True
depth 4: True
```

---

## Solutions

### Exercise 1: Score a pair

```python
def coverage(query, passage):
    q = set(words(query))
    return round(len(q & set(words(passage))) / len(q), 2)

for i in ["change#1", "change#2", "tickets#1"]:
    print(i, coverage(Q, TEXT[i]))
```

### Exercise 2: Re-rank the pool

```python
def rerank(query, pool, keep):
    scored = [(coverage(query, TEXT[i]), i) for i in pool]
    return sorted(scored, key=lambda s: -s[0])[:keep]

print(first_stage(Q, 4))
print(rerank(Q, first_stage(Q, 4), 2))
```

### Exercise 3: Diagnose a miss

```python
def found(query, target, depth, keep=2):
    kept = rerank(query, first_stage(query, depth), keep)
    return target in [i for _, i in kept]

for depth in (2, 3, 4):
    print(f"depth {depth}: {found(Q, 'change#1', depth)}")
```
