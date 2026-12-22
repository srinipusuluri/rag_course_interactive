"""Chapter 10 · Re-ranking: retrieve a broad pool cheaply, then re-score it carefully.
Standard library only. rerank_score() is a stand-in for a cross-encoder such as
cross-encoder/ms-marco-MiniLM-L-6-v2, which reads the query and passage together.
Run:  python ch10_reranking_demo.py
"""
import re

PASSAGES = [
    ("building#1", "Access cards, access hours, access zones and access badges."),
    ("api#3", "API access keys and access tokens give access to the API."),
    ("account#5", "To restore access to your account, use Forgot password."),
    ("faq#2", "Account restore links expire after one hour."),
    ("building#2", "Report lost access cards to building security."),
    ("api#4", "API access is limited to 100 requests per minute."),
]
STOP = {"how", "can", "i", "to", "my", "the", "and", "a", "your", "is", "use"}

def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

# 1. First stage: fast and broad. It counts every occurrence of a query term,
# so a passage that repeats "access" looks great even if it can't answer.
def first_stage(query, depth):
    q = set(words(query))
    scored = [(sum(w in q for w in words(t)), pid) for pid, t in PASSAGES]
    ranked = sorted(scored, key=lambda s: -s[0])
    return [(s, pid) for s, pid in ranked if s > 0][:depth]

# 2. Re-ranker stand-in: scores the query and ONE passage as a pair, asking how
# much of the question this passage covers. A real cross-encoder learns far more.
def rerank_score(query, passage):
    q = set(words(query))
    return len(q & set(words(passage))) / len(q)

# 3. Re-rank only the shortlist, then keep the few best for the context window
def rerank(query, pool, keep):
    text = dict(PASSAGES)
    scored = [(rerank_score(query, text[pid]), pid) for pid in pool]
    return sorted(scored, key=lambda s: -s[0])[:keep]

if __name__ == "__main__":
    q = "How can I restore access to my account?"
    print(f"Q: {q}")
    for depth in (4, 2):
        first = first_stage(q, depth)
        print(f"--- candidate depth {depth} ---")
        print("first stage:", *(f"{pid}({s})" for s, pid in first))
        for score, pid in rerank(q, [pid for _, pid in first], keep=2):
            print(f"  context: {pid:10} rerank {score:.2f}")
