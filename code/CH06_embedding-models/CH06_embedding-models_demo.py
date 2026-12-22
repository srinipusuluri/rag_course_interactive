"""Chapter 6 · Embedding Models: meaning as vectors, stored with model metadata.
A toy embedding model maps words onto six concept dimensions, so a paraphrase
can match with no shared words. Vectors are unit length, stored with their
model ID, and never compared across different models or versions.
Standard library only: a real system calls an embedding model instead.
Run:  python ch06_embedding_models_demo.py
"""
import math, re

# 1. The stand-in model: word -> concept weights (a real model learns these)
MODEL = "toy-embed@v1"
DIMS = ["access", "account", "money", "shipping", "time", "security"]
LEXICON = {
    "access": {"access": 1}, "regain": {"access": .5, "account": .3},
    "recovery": {"access": .8, "account": .6}, "account": {"account": 1},
    "password": {"access": .4, "security": .8}, "email": {"account": .4},
    "refund": {"money": 1}, "money": {"money": 1}, "card": {"money": .5},
    "package": {"shipping": 1}, "ship": {"shipping": 1},
    "warehouse": {"shipping": .6}, "day": {"time": .6}, "when": {"time": .2},
    "yearly": {"time": .4},
}

def embed(text, model=MODEL):  # text -> unit-length vector + model metadata
    vec = [0.0] * len(DIMS)
    for w in re.findall(r"[a-z]+", text.lower()):
        weights = LEXICON.get(w) or LEXICON.get(w.rstrip("s"), {})  # plurals
        for dim, weight in weights.items():
            vec[DIMS.index(dim)] += weight
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0  # normalize to length 1
    return {"model": model, "vec": [v / norm for v in vec]}

# 2. Index: each chunk's text, vector, and the model that made the vector
CHUNKS = {
    "acct#1": "Account recovery: verify your email, then set a new password.",
    "refund#1": "Refunds reach your card within five days.",
    "ship#1": "Packages ship from our warehouse within two days.",
    "sec#1": "Passwords must have twelve characters and change yearly.",
}
INDEX = {cid: {"text": text, **embed(text)} for cid, text in CHUNKS.items()}
INDEX["faq#7"] = {"text": "Old sign-in FAQ.", "model": "toy-embed@v0",
                  "vec": [0.0, 0.0, 0.0, 0.0, 1.0]}  # an old 5-dim model's vector

# 3. Query time: embed the question with the SAME model, then compare
def search(question, k=2):
    q, hits, skipped = embed(question), [], []
    for cid, rec in INDEX.items():
        if rec["model"] != q["model"]:  # incompatible space: never compare
            skipped.append(cid); continue
        score = sum(a * b for a, b in zip(q["vec"], rec["vec"]))  # cosine
        hits.append((round(score, 2), cid))
    return sorted(hits, reverse=True)[:k], skipped

def shared_words(a, b):  # what a plain keyword match would see
    words = lambda t: set(re.findall(r"[a-z]+", t.lower())) - {"i", "do", "my"}
    return sorted(words(a) & words(b))

if __name__ == "__main__":
    print(f"model {MODEL}: {len(DIMS)} dims, unit-length vectors")
    print("acct#1 vector:", [round(v, 2) for v in INDEX["acct#1"]["vec"]])
    for q in ["How do I regain access?", "When will my money come back?",
              "Can I access my account from abroad?"]:
        hits, skipped = search(q)
        best = hits[0][1]
        print(f"query: {q}")
        print(f"  top {hits}  shared words with {best}:",
              shared_words(q, INDEX[best]["text"]))
    print("skipped (different model, needs re-embedding):", skipped)
