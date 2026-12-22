"""
RAG: The Complete 20-Chapter Field Guide
Chapter 14: Graph RAG & Knowledge Graphs | Lab STARTER

Complete each exercise below, then run this file and compare with the expected output.
Run:  python CH14_graph-rag-knowledge-graphs_lab_starter.py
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
    # TODO: look the lowercase name up in ALIASES, default to name
    return name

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
    # TODO: add (rel, resolve(o), sid) under resolve(s) for each fact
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
    # TODO: breadth-first search over prereq_of edges in GRAPH;
    # return (list of nodes, list of source IDs), or (None, [])
    return None, []

nodes, sids = path("Algebra", "Robotics")
print(" -> ".join(nodes or []))
print("sources:", ", ".join(sids))
