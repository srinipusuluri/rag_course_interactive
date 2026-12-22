# Lab for Chapter 15: RAG with Python Orchestration

RAG: The Complete 20-Chapter Field Guide

Files: `CH15_rag-with-python-orchestration_lab_starter.py` (fill in the TODOs) and `CH15_rag-with-python-orchestration_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
import re
from dataclasses import dataclass, field

@dataclass
class Document:
    text: str
    metadata: dict = field(default_factory=dict)

# Two recipe cards, already loaded as Documents
DOCS = [
    Document("Pasta cooks in ten minutes. Salt the water well. Drain and serve hot.",
             {"source": "pasta.md"}),
    Document("Rice needs two cups of water per cup. Rest it for five minutes.",
             {"source": "rice.md"}),
]

def words(text):
    return set(re.findall(r"[a-z]+", text.lower()))

def key(chunk):
    """Stable chunk ID: source name and chunk number."""
    return f"{chunk.metadata['source']}#{chunk.metadata['chunk']}"
```

## Exercise 1: A splitter interface

Write split documents. It cuts each Document into sentences, and each chunk is a new Document that keeps its parent's metadata plus a chunk number. Print every chunk with its key.

**Starter code**

```python
def split_documents(docs):
    # TODO: one Document per sentence, metadata = parent's + chunk index
    return []

CHUNKS = split_documents(DOCS)
for c in CHUNKS:
    print(f"{key(c)}: {c.text}")
```

**Expected output**

```text
pasta.md#0: Pasta cooks in ten minutes.
pasta.md#1: Salt the water well.
pasta.md#2: Drain and serve hot.
rice.md#0: Rice needs two cups of water per cup.
rice.md#1: Rest it for five minutes.
```

## Exercise 2: A retriever interface

Write retrieve. Score each chunk by shared words, skip chunks from other sources when a source filter is given, drop zero scores, and return the top k pairs of score and key, best first.

**Starter code**

```python
def retrieve(query, k=2, source=None):
    # TODO: score chunks, apply the optional source filter,
    # drop zero scores, sort best first, return top k (score, key)
    return []

print(retrieve("how much water for rice"))
print(retrieve("how much water for rice", source="pasta.md"))
```

**Expected output**

```text
[(2, 'rice.md#0'), (1, 'pasta.md#1')]
[(1, 'pasta.md#1')]
```

## Exercise 3: A tested answer chain

Write answer question. It returns a dictionary with the best chunk's text as the answer and the keys of all hits as sources, or an I don't know answer with no sources. Then test the no-answer path.

**Starter code**

```python
TEXT = {key(c): c.text for c in CHUNKS}

def answer_question(query):
    # TODO: retrieve; no hits -> I don't know + empty sources;
    # else the top chunk's text and every hit's key
    return {"answer": "TODO", "sources": []}

print(answer_question("how long does pasta cook"))
assert answer_question("best pizza oven")["sources"] == []
print("tests passed")
```

**Expected output**

```text
{'answer': 'Pasta cooks in ten minutes.', 'sources': ['pasta.md#0']}
tests passed
```

---

## Solutions

### Exercise 1: A splitter interface

```python
def split_documents(docs):
    return [Document(s, {**d.metadata, "chunk": i}) for d in docs
            for i, s in enumerate(re.split(r"(?<=\.) ", d.text))]

CHUNKS = split_documents(DOCS)
for c in CHUNKS:
    print(f"{key(c)}: {c.text}")
```

### Exercise 2: A retriever interface

```python
def retrieve(query, k=2, source=None):
    hits = [(len(words(query) & words(c.text)), key(c)) for c in CHUNKS
            if source in (None, c.metadata["source"])]
    hits = [h for h in hits if h[0] > 0]
    return sorted(hits, key=lambda h: -h[0])[:k]

print(retrieve("how much water for rice"))
print(retrieve("how much water for rice", source="pasta.md"))
```

### Exercise 3: A tested answer chain

```python
TEXT = {key(c): c.text for c in CHUNKS}

def answer_question(query):
    hits = retrieve(query)
    if not hits:
        return {"answer": "I don't know from these recipes.", "sources": []}
    return {"answer": TEXT[hits[0][1]], "sources": [k for _, k in hits]}

print(answer_question("how long does pasta cook"))
assert answer_question("best pizza oven")["sources"] == []
print("tests passed")
```
