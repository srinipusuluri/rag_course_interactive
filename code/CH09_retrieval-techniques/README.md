# Lab for Chapter 9: Retrieval Techniques

RAG: The Complete 20-Chapter Field Guide

Files: `CH09_retrieval-techniques_lab_starter.py` (fill in the TODOs) and `CH09_retrieval-techniques_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
import re

# Help articles for a music app (ID, text)
ARTICLES = [
    ("a1", "Code P-404 means the playlist was deleted by its owner."),
    ("a2", "Songs stop playing offline when your downloads have expired."),
    ("a3", "Code P-500 means the music server is busy; try again later."),
    ("a4", "Downloaded music works offline for thirty days."),
]
# Meaning stand-in: words mapped to shared concepts (a real system uses embeddings)
SYNONYMS = {"songs": "music", "tracks": "music", "music": "music",
            "offline": "offline", "airplane": "offline", "stop": "stop", "pause": "stop"}

def words(text):
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())

def meaning_search(query, k=3):
    def concepts(t): return {SYNONYMS[w] for w in words(t) if w in SYNONYMS}
    q = concepts(query)
    scored = [(len(q & concepts(t)), i) for i, t in ARTICLES]
    return [i for s, i in sorted(scored, key=lambda s: -s[0]) if s > 0][:k]
```

## Exercise 1: Keyword search

Write keyword search: score each article by how many words it shares with the query, drop zero scores, and return the top k IDs. Compare it with meaning search on an exact code and on a paraphrase.

**Starter code**

```python
def keyword_search(query, k=3):
    # TODO: count shared words(), drop zeros, best first, top k IDs
    return []

print(keyword_search("What is code P-404?"))
print(meaning_search("Why do tracks pause in airplane mode?"))
print(keyword_search("Why do tracks pause in airplane mode?"))
```

**Expected output**

```text
['a1', 'a3']
['a2', 'a4', 'a3']
[]
```

## Exercise 2: Reciprocal rank fusion

Write rrf. Each ID earns one divided by 60 plus its rank in every list it appears in, ranks starting at 1. Return all IDs sorted by total, best first.

**Starter code**

```python
def rrf(*ranked_lists, c=60):
    # TODO: add 1 / (c + rank) per appearance, return IDs best first
    return []

print(rrf(["a2", "a4", "a1"], ["a4", "a3"]))
print(rrf(["a1"], ["a3", "a1"]))
```

**Expected output**

```text
['a4', 'a2', 'a3', 'a1']
['a1', 'a3']
```

## Exercise 3: Hybrid with a paper trail

Write hybrid. Fuse meaning search and keyword search with rrf, keep the top k, and label each ID with the paths that found it, like a2 colon meaning plus keyword.

**Starter code**

```python
def hybrid(query, k=3):
    dense, sparse = meaning_search(query), keyword_search(query)
    # TODO: fuse with rrf, keep top k, and return strings like
    # 'a2:meaning+keyword' listing the lists each ID appears in
    return []

print(hybrid("Do downloaded songs work offline?"))
```

**Expected output**

```text
['a2:meaning+keyword', 'a4:meaning+keyword', 'a3:meaning']
```

---

## Solutions

### Exercise 1: Keyword search

```python
def keyword_search(query, k=3):
    q = set(words(query))
    scored = [(len(q & set(words(t))), i) for i, t in ARTICLES]
    return [i for s, i in sorted(scored, key=lambda s: -s[0]) if s > 0][:k]

print(keyword_search("What is code P-404?"))
print(meaning_search("Why do tracks pause in airplane mode?"))
print(keyword_search("Why do tracks pause in airplane mode?"))
```

### Exercise 2: Reciprocal rank fusion

```python
def rrf(*ranked_lists, c=60):
    fused = {}
    for ranked in ranked_lists:
        for rank, i in enumerate(ranked, start=1):
            fused[i] = fused.get(i, 0) + 1 / (c + rank)
    return sorted(fused, key=lambda i: -fused[i])

print(rrf(["a2", "a4", "a1"], ["a4", "a3"]))
print(rrf(["a1"], ["a3", "a1"]))
```

### Exercise 3: Hybrid with a paper trail

```python
def hybrid(query, k=3):
    dense, sparse = meaning_search(query), keyword_search(query)
    out = []
    for i in rrf(dense, sparse)[:k]:
        paths = [n for n, lst in (("meaning", dense), ("keyword", sparse))
                 if i in lst]
        out.append(i + ":" + "+".join(paths))
    return out

print(hybrid("Do downloaded songs work offline?"))
```
