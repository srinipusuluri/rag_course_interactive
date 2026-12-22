"""Chapter 5 · Document Chunking: fixed-size windows vs structure-aware chunks.
Fixed-size: word windows with overlap. Structure-aware: split on headings, then
paragraphs, then sentences, keeping heading paths and parent sections.
Standard library only; word counts stand in for real token counts.
Run:  python ch05_document_chunking_demo.py
"""
import re

HANDBOOK = """# Leave
## Eligibility
Staff are eligible for parental leave after six months. Contractors are not.
## How to apply
Submit the form in the HR portal four weeks ahead. Your manager approves it.
# Safety
## Ladders
Never climb a ladder alone. Ask a colleague to hold it steady. Check the feet
for damage before each use. Store ladders flat in the shed."""

# 1. Fixed-size: simple and predictable, but blind to sentences and headings
def fixed_size(text, size=12, overlap=3):
    if not 0 <= overlap < size:  # guard against an endless loop
        raise ValueError("need size > overlap >= 0")
    words = re.sub(r"(?m)^#+ ", "", text).split()  # headings become plain words
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        start += size - overlap  # step forward, repeating `overlap` words
    return chunks

def cut_mid_sentence(text):  # quality check: starts or ends mid-thought?
    return text[0].islower() or not text.endswith(".")

# 2. Structure-aware + hierarchical: sections -> parents, sentences -> children
def sections(text):  # heading path -> that section's body text, in order
    out, path = {}, []
    for line in text.splitlines():
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            path = path[:level - 1] + [line.lstrip("# ")]
        else:
            out[tuple(path)] = (out.get(tuple(path), "") + " " + line).strip()
    return out

def child(pid, path, sentences, children):  # one child chunk + its metadata
    n = sum(c["parent"] == pid for c in children) + 1
    return {"id": f"{pid}#{n}", "parent": pid, "path": " > ".join(path),
            "text": " ".join(sentences)}

def structure_chunks(text, max_words=15):
    parents, children = {}, []
    for path, body in sections(text).items():
        pid, piece = path[0].lower(), []  # parent = the whole top-level section
        parents[pid] = (parents.get(pid, "") + " " + body).strip()
        for sent in re.split(r"(?<=\.) ", body):  # never split inside a sentence
            if piece and len(" ".join(piece + [sent]).split()) > max_words:
                children.append(child(pid, path, piece, children)); piece = []
            piece.append(sent)
        children.append(child(pid, path, piece, children))
    return parents, children

def best_child(question, children):  # 3. match text AND heading path
    words = lambda t: set(re.findall(r"[a-z]+", t.lower()))
    score = lambda c: len(words(question) & words(c["path"] + " " + c["text"]))
    return max(children, key=score)

if __name__ == "__main__":
    fixed = fixed_size(HANDBOOK)
    bad = sum(map(cut_mid_sentence, fixed))
    print(f"fixed-size, 12 words, overlap 3: {len(fixed)} chunks, {bad} cut")
    for c in fixed[:2]:
        print(f"  '{c}'")
    parents, children = structure_chunks(HANDBOOK)
    bad = sum(cut_mid_sentence(c["text"]) for c in children)
    print(f"structure-aware: {len(children)} chunks, {bad} cut")
    for c in children:
        n = len(c["text"].split())
        print(f"  {c['id']:9} {c['path']:22} {n:2} words: {c['text'][:18]}...")
    hit = best_child("How do I apply for leave?", children)
    print(f"question -> child {hit['id']} ({hit['path']})")
    print(f"parent '{hit['parent']}': {parents[hit['parent']]}")
