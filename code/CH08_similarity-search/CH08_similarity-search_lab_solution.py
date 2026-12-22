"""
RAG: The Complete 20-Chapter Field Guide
Chapter 8: Similarity Search | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH08_similarity-search_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
import math

# Toy 2-number vectors for a recipe helper (stand-ins for real embeddings)
QUERY = (0.8, 0.6)  # think: "quick pasta dinner"
RECIPES = {
    "pasta-15min": (0.9, 0.5),
    "pasta-bake": (1.6, 0.6),
    "salad": (0.2, 1.0),
    "soup": (0.6, 0.8),
    "cake": (-0.3, 0.9),
}


# ======================================================================
# Exercise 1: Cosine by hand
# Write cosine: the dot product of two vectors divided by the product of
# their lengths. Print each recipe with its cosine similarity to the
# query, rounded to 2 places.
# Expected output:
#   pasta-15min 0.99
#   pasta-bake 0.96
#   salad 0.75
#   soup 0.96
#   cake 0.32
# ======================================================================
print("--- Exercise 1 ---")
def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))

for name, vec in RECIPES.items():
    print(name, round(cosine(QUERY, vec), 2))


# ======================================================================
# Exercise 2: Two metrics, two rankings
# Write rank, which returns the names of the 3 closest recipes for a
# metric. Higher is closer for cosine, lower is closer for Euclidean
# distance. Print both rankings and spot the difference.
# Expected output:
#   ['pasta-15min', 'soup', 'pasta-bake']
#   ['pasta-15min', 'soup', 'salad']
# ======================================================================
print("--- Exercise 2 ---")
def rank(metric, higher_is_closer, k=3):
    scored = sorted(((metric(QUERY, v), n) for n, v in RECIPES.items()),
                    reverse=higher_is_closer)
    return [n for _, n in scored[:k]]

print(rank(cosine, True))
print(rank(math.dist, False))


# ======================================================================
# Exercise 3: Top-k with a threshold
# Write top k, which returns up to k pairs of recipe name and cosine
# score rounded to 2, best first, keeping only scores at or above the
# threshold. Compare a loose threshold with a strict one.
# Expected output:
#   [('pasta-15min', 0.99), ('soup', 0.96)]
#   [('pasta-15min', 0.99)]
# ======================================================================
print("--- Exercise 3 ---")
def top_k(k, threshold):
    scored = sorted(((cosine(QUERY, v), n) for n, v in RECIPES.items()),
                    reverse=True)
    return [(n, round(s, 2)) for s, n in scored if s >= threshold][:k]

print(top_k(2, 0.5))
print(top_k(5, 0.97))
