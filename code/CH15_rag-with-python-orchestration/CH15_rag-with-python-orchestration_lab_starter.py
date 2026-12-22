"""
RAG: The Complete 20-Chapter Field Guide
Chapter 15: RAG with Python Orchestration | Lab STARTER

Complete each exercise below, then run this file and compare with the expected output.
Run:  python CH15_rag-with-python-orchestration_lab_starter.py
Needs: Python 3.10+ (standard library only)
"""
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


# ======================================================================
# Exercise 1: A splitter interface
# Write split documents. It cuts each Document into sentences, and each
# chunk is a new Document that keeps its parent's metadata plus a chunk
# number. Print every chunk with its key.
# Expected output:
#   pasta.md#0: Pasta cooks in ten minutes.
#   pasta.md#1: Salt the water well.
#   pasta.md#2: Drain and serve hot.
#   rice.md#0: Rice needs two cups of water per cup.
#   rice.md#1: Rest it for five minutes.
# ======================================================================
print("--- Exercise 1 ---")
def split_documents(docs):
    # TODO: one Document per sentence, metadata = parent's + chunk index
    return []

CHUNKS = split_documents(DOCS)
for c in CHUNKS:
    print(f"{key(c)}: {c.text}")


# ======================================================================
# Exercise 2: A retriever interface
# Write retrieve. Score each chunk by shared words, skip chunks from
# other sources when a source filter is given, drop zero scores, and
# return the top k pairs of score and key, best first.
# Expected output:
#   [(2, 'rice.md#0'), (1, 'pasta.md#1')]
#   [(1, 'pasta.md#1')]
# ======================================================================
print("--- Exercise 2 ---")
def retrieve(query, k=2, source=None):
    # TODO: score chunks, apply the optional source filter,
    # drop zero scores, sort best first, return top k (score, key)
    return []

print(retrieve("how much water for rice"))
print(retrieve("how much water for rice", source="pasta.md"))


# ======================================================================
# Exercise 3: A tested answer chain
# Write answer question. It returns a dictionary with the best chunk's
# text as the answer and the keys of all hits as sources, or an I don't
# know answer with no sources. Then test the no-answer path.
# Expected output:
#   {'answer': 'Pasta cooks in ten minutes.', 'sources': ['pasta.md#0']}
#   tests passed
# ======================================================================
print("--- Exercise 3 ---")
TEXT = {key(c): c.text for c in CHUNKS}

def answer_question(query):
    # TODO: retrieve; no hits -> I don't know + empty sources;
    # else the top chunk's text and every hit's key
    return {"answer": "TODO", "sources": []}

print(answer_question("how long does pasta cook"))
assert answer_question("best pizza oven")["sources"] == []
print("tests passed")
