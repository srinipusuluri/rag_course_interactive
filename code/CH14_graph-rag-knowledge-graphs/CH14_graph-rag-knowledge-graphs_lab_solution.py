"""
RAG: The Complete 20-Chapter Field Guide
Chapter 14: Graph RAG & Knowledge Graphs | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH14_graph-rag-knowledge-graphs_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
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


# ======================================================================
# Exercise 1: Resolve entities
# Write resolve, which maps a name to its canonical form using ALIASES,
# ignoring case, and keeps unknown names as they are. Print one lookup,
# then the sorted set of entities in all the facts.
# Expected output:
#   Calculus
#   ['Algebra', 'Calculus', 'Ms Rao', 'Physics', 'Robotics', 'Statistics']
# ======================================================================
print("--- Exercise 1 ---")
def resolve(name):
    return ALIASES.get(name.lower(), name)

print(resolve("CALC"))
print(sorted({resolve(x) for s, r, o, sid in FACTS for x in (s, o)}))


# ======================================================================
# Exercise 2: Build the graph
# Write build, which returns a graph mapping each resolved subject to a
# list of relation, resolved object, and source ID. Print every edge
# that leaves Algebra, with its source.
# Expected output:
#   Algebra prereq_of Calculus [cat#1]
#   Algebra prereq_of Statistics [cat#4]
# ======================================================================
print("--- Exercise 2 ---")
def build():
    graph = defaultdict(list)
    for s, rel, o, sid in FACTS:
        graph[resolve(s)].append((rel, resolve(o), sid))
    return graph

GRAPH = build()
for rel, obj, sid in GRAPH["Algebra"]:
    print(f"Algebra {rel} {obj} [{sid}]")


# ======================================================================
# Exercise 3: A multi-hop path
# Write path, a breadth-first search that follows only prerequisite
# edges and returns the courses on the way from start to goal and the
# source of every hop. Print the path from Algebra to Robotics.
# Expected output:
#   Algebra -> Calculus -> Physics -> Robotics
#   sources: cat#1, cat#2, cat#3
# ======================================================================
print("--- Exercise 3 ---")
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
