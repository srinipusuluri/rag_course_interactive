"""Chapter 15 · RAG with Python Orchestration: small, swappable components.
load -> split -> embed -> store -> retrieve -> prompt -> generate, plus tests.
Standard library only: word-count vectors stand in for an embedding model,
a dict for a vector store, and a template for the LLM call.
Run:  python ch15_rag_with_python_orchestration_demo.py
"""
import math, re
from collections import Counter
from dataclasses import dataclass, field

RAW = {"hr.md": "Staff get 20 vacation days per year. Unused vacation days "
       "expire in March.", "it.md": "Laptops are replaced every three years. "
       "Report a lost laptop to IT within one day."}

@dataclass
class Document:  # one normalized shape for every loader and splitter
    text: str
    metadata: dict = field(default_factory=dict)

def load_sources(raw):  # loader: any source type -> Documents with metadata
    return [Document(text, {"source": name}) for name, text in raw.items()]

def split_documents(docs):  # splitter: sentence chunks keep their parent
    return [Document(s, {**d.metadata, "chunk": i}) for d in docs
            for i, s in enumerate(re.split(r"(?<=\.) ", d.text))]

def embed(text):  # embedding: the same function for chunks AND queries
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))

def cosine(a, b):  # similarity of two word-count vectors
    norm = math.hypot(*a.values()) * math.hypot(*b.values())
    return sum(a[w] * b[w] for w in a) / norm if norm else 0.0
@dataclass
class VectorStore:  # store: upsert, filtered similarity search, delete
    rows: dict = field(default_factory=dict)  # key -> (vector, chunk)
    def upsert(self, key, chunk):
        self.rows[key] = (embed(chunk.text), chunk)
    def search(self, query, k=2, source=None):  # optional metadata filter
        hits = [(round(cosine(embed(query), v), 2), key, c)
                for key, (v, c) in self.rows.items()
                if source in (None, c.metadata["source"])]
        return sorted(hits, key=lambda h: -h[0])[:k]
    def delete(self, source):
        self.rows = {k: (v, c) for k, (v, c) in self.rows.items()
                     if c.metadata["source"] != source}

def ingest(store):  # ingestion module: load, split, embed, upsert
    for c in split_documents(load_sources(RAW)):
        store.upsert(f"{c.metadata['source']}#{c.metadata['chunk']}", c)
    return len(store.rows)

def answer_question(store, question, min_score=0.3):  # query module
    hits = [h for h in store.search(question) if h[0] >= min_score]
    if not hits:  # explicit no-answer behavior
        return {"answer": "No supporting documents found.", "sources": []}
    prompt = "Answer only from:\n" + "\n".join(c.text for _, _, c in hits)
    answer = hits[0][2].text  # stand-in for llm(prompt + question)
    return {"answer": answer, "sources": [(key, s) for s, key, _ in hits]}

if __name__ == "__main__":
    store = VectorStore()
    print("indexed chunks:", ingest(store))
    for q in ("How many vacation days do staff get?", "What is the parking fee?"):
        result = answer_question(store, q)
        print(f"Q: {q}\n  A: {result['answer']}\n  sources: {result['sources']}")
    store.delete("it.md")
    print("after deleting it.md:", len(store.rows), "chunks")
    assert len(split_documents(load_sources(RAW))) == 4  # unit test: splitter
    assert answer_question(store, "parking fee")["sources"] == []  # no-answer
    print("tests passed: splitter, no-answer behavior")
