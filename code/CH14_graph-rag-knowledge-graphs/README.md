# Lab for Chapter 14: Graph RAG & Knowledge Graphs

RAG: The Complete 20-Chapter Field Guide

Files: `CH14_graph-rag-knowledge-graphs_lab_starter.py` (fill in the TODOs) and `CH14_graph-rag-knowledge-graphs_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
from collections import defaultdict, deque

# A small course catalog as extracted facts: (subject, relation, object, source)
FACTS = [
    ("Algebra", "prereq_of", "Calc", "cat#1"),
    ("Calculus", "prereq_of", "Physics", "cat#2"),
    ("Physics", "prereq_of", "Robotics", "cat#3"),
    ("Algebra", "prereq_of", "Stats", "cat#4"),
    ("Ms Rao", "teaches", "Robotics", "staff#2"),
]
ALIASES = {"calc": "Calculus", "stats": "Statistics"}
```

## Exercise 1: Resolve entities

Write resolve, which maps a name to its canonical form using ALIASES, ignoring case, and keeps unknown names as they are. Print one lookup, then the sorted set of entities in all the facts.

**Starter code**

```python
def resolve(name):
    # TODO: look the lowercase name up in ALIASES, default to name
    return name

print(resolve("CALC"))
print(sorted({resolve(x) for s, r, o, sid in FACTS for x in (s, o)}))
```

**Expected output**

```text
Calculus
['Algebra', 'Calculus', 'Ms Rao', 'Physics', 'Robotics', 'Statistics']
```

## Exercise 2: Build the graph

Write build, which returns a graph mapping each resolved subject to a list of relation, resolved object, and source ID. Print every edge that leaves Algebra, with its source.

**Starter code**

```python
def build():
    graph = defaultdict(list)
    # TODO: add (rel, resolve(o), sid) under resolve(s) for each fact
    return graph

GRAPH = build()
for rel, obj, sid in GRAPH["Algebra"]:
    print(f"Algebra {rel} {obj} [{sid}]")
```

**Expected output**

```text
Algebra prereq_of Calculus [cat#1]
Algebra prereq_of Statistics [cat#4]
```

## Exercise 3: A multi-hop path

Write path, a breadth-first search that follows only prerequisite edges and returns the courses on the way from start to goal and the source of every hop. Print the path from Algebra to Robotics.

**Starter code**

```python
def path(start, goal):
    # TODO: breadth-first search over prereq_of edges in GRAPH;
    # return (list of nodes, list of source IDs), or (None, [])
    return None, []

nodes, sids = path("Algebra", "Robotics")
print(" -> ".join(nodes or []))
print("sources:", ", ".join(sids))
```

**Expected output**

```text
Algebra -> Calculus -> Physics -> Robotics
sources: cat#1, cat#2, cat#3
```

---

## Solutions

### Exercise 1: Resolve entities

```python
def resolve(name):
    return ALIASES.get(name.lower(), name)

print(resolve("CALC"))
print(sorted({resolve(x) for s, r, o, sid in FACTS for x in (s, o)}))
```

### Exercise 2: Build the graph

```python
def build():
    graph = defaultdict(list)
    for s, rel, o, sid in FACTS:
        graph[resolve(s)].append((rel, resolve(o), sid))
    return graph

GRAPH = build()
for rel, obj, sid in GRAPH["Algebra"]:
    print(f"Algebra {rel} {obj} [{sid}]")
```

### Exercise 3: A multi-hop path

```python
def path(start, goal):
    queue, seen = deque([(start, [start], [])]), {start}
    while queue:
        node, nodes, sids = queue.popleft()
        if node == goal:
            return nodes, sids
        for rel, obj, sid in GRAPH[node]:
            if rel == "prereq_of" and obj not in seen:
                seen.add(obj)
                queue.append((obj, nodes + [obj], sids + [sid]))
    return None, []

nodes, sids = path("Algebra", "Robotics")
print(" -> ".join(nodes or []))
print("sources:", ", ".join(sids))
```
