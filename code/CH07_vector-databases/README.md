# Lab for Chapter 7: Vector Databases

RAG: The Complete 20-Chapter Field Guide

Files: `CH07_vector-databases_lab_starter.py` (fill in the TODOs) and `CH07_vector-databases_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
import math, re
from collections import Counter

def embed(text):
    """Stand-in embedding: word counts."""
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))

def cosine(a, b):
    dot = sum(a[w] * b[w] for w in a if w in b)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

# Help-desk chunks for two schools: (chunk ID, text, metadata)
CHUNKS = [
    ("north#1", "Buses leave the north campus at 3 pm.", {"school": "north"}),
    ("north#2", "Lunch at the north campus costs three dollars.", {"school": "north"}),
    ("south#1", "Buses leave the south campus at 4 pm.", {"school": "south"}),
    ("south#2", "Lunch at the south campus is free on Fridays.", {"school": "south"}),
]
STORE = {}  # chunk ID -> (vector, text, metadata)
```

## Exercise 1: Idempotent upsert

Write upsert, which stores the vector, text and metadata under the chunk ID. Load every chunk twice and print the store size. Then upsert a new text for north number 2 and print its stored text.

**Starter code**

```python
def upsert(cid, text, meta):
    # TODO: store (embed(text), text, meta) under cid
    pass

for _ in range(2):  # ingest the same batch twice
    for cid, text, meta in CHUNKS:
        upsert(cid, text, meta)
print(len(STORE))
upsert("north#2", "Lunch at the north campus costs four dollars.", {"school": "north"})
print(STORE.get("north#2", (None, "TODO"))[1])
```

**Expected output**

```text
4
Lunch at the north campus costs four dollars.
```

## Exercise 2: Filtered search

Write search. It keeps only chunks for the given school, scores them with cosine rounded to 2 places, drops scores of zero, and returns the top k as pairs of score and chunk ID, best first.

**Starter code**

```python
def search(query, school, k=2):
    # TODO: filter by meta school, score with cosine, round to 2,
    # drop zero scores, sort best first, return top k (score, cid)
    return []

print(search("When do buses leave?", "south", k=1))
print(search("How much is lunch?", "north"))
```

**Expected output**

```text
[(0.35, 'south#1')]
[(0.18, 'north#2')]
```

## Exercise 3: Delete and verify

Write delete, which removes a chunk and returns True if it existed, False if not. Delete north number 1 twice, then search the north school for buses to prove the deleted chunk never comes back.

**Starter code**

```python
def delete(cid):
    # TODO: remove cid from STORE; True if it was there, else False
    return None

print(delete("north#1"), delete("north#1"))
print(search("When do buses leave?", "north"))
```

**Expected output**

```text
True False
[]
```

---

## Solutions

### Exercise 1: Idempotent upsert

```python
def upsert(cid, text, meta):
    STORE[cid] = (embed(text), text, meta)

for _ in range(2):  # ingest the same batch twice
    for cid, text, meta in CHUNKS:
        upsert(cid, text, meta)
print(len(STORE))
upsert("north#2", "Lunch at the north campus costs four dollars.", {"school": "north"})
print(STORE.get("north#2", (None, "TODO"))[1])
```

### Exercise 2: Filtered search

```python
def search(query, school, k=2):
    q = embed(query)
    hits = [(round(cosine(q, vec), 2), cid)
            for cid, (vec, text, meta) in STORE.items()
            if meta["school"] == school]
    hits = [h for h in hits if h[0] > 0]
    return sorted(hits, key=lambda h: -h[0])[:k]

print(search("When do buses leave?", "south", k=1))
print(search("How much is lunch?", "north"))
```

### Exercise 3: Delete and verify

```python
def delete(cid):
    return STORE.pop(cid, None) is not None

print(delete("north#1"), delete("north#1"))
print(search("When do buses leave?", "north"))
```
