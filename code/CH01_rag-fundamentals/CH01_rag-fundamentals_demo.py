"""Chapter 1 · RAG Fundamentals: a tiny RAG pipeline in plain Python.
Retrieve -> augment -> generate, with citations and a no-evidence path.
Standard library only, no API key: generate() stands in for a real model call.
Run:  python ch01_rag_fundamentals_demo.py
"""
import re

# 1. Trusted knowledge: every passage keeps a source ID so answers can cite it
KNOWLEDGE = [
    ("warranty#2", "The Model X router has a two-year limited warranty."),
    ("warranty#3", "The warranty does not cover water damage or unauthorized repairs."),
    ("returns#1", "Unused items can be returned within 30 days with a receipt."),
    ("setup#4", "To reset the router, hold the reset button for ten seconds."),
]
STOP = {"the", "a", "an", "is", "what", "does", "do", "for", "of", "to", "my",
        "with", "or", "can", "i", "it"}

def terms(text):  # lowercase words, minus common filler words
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

# 2. Retrieval: score each passage by how many question terms it shares
def retrieve(question, k=2, min_score=1):
    q = terms(question)
    scored = [(len(q & terms(text)), sid, text) for sid, text in KNOWLEDGE]
    scored = [s for s in scored if s[0] >= min_score]
    return sorted(scored, key=lambda s: -s[0])[:k]

# 3. Augmentation: one prompt with instructions, numbered evidence, question
def build_prompt(question, evidence):
    lines = ["Answer ONLY from the evidence. Cite sources. If missing, say so."]
    lines += [f"[{sid}] {text}" for _, sid, text in evidence]
    return "\n".join(lines + [f"Question: {question}"])

# 4. Generation: a stand-in for the model call (in practice: send to an LLM)
def generate(prompt, evidence):
    return " ".join(f"{text} [{sid}]" for _, sid, text in evidence)

def answer(question):
    evidence = retrieve(question)
    if not evidence:  # grounding: no evidence means no made-up answer
        return "I don't have evidence for that in the knowledge base."
    return generate(build_prompt(question, evidence), evidence)

if __name__ == "__main__":
    q1 = "What does the Model X router warranty cover?"
    for score, sid, _ in retrieve(q1):
        print(f"retrieved {sid} (score {score})")
    print("--- prompt ---")
    print(build_prompt(q1, retrieve(q1)))
    print("--- answer ---")
    print(answer(q1))
    print("--- question with no evidence ---")
    print(answer("Who won the football game last night?"))
