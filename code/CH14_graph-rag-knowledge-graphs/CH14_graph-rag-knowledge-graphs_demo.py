"""Chapter 14 · Graph RAG & Knowledge Graphs: multi-hop impact analysis.
Facts -> resolve entities -> graph with provenance -> traverse -> cite text.
Standard library only, no graph database: a dict of edges stands in for one,
and the facts are hand-written where an LLM or parser would extract them.
Run:  python ch14_graph_rag_knowledge_graphs_demo.py
"""
from collections import defaultdict, deque

# Source passages: every graph fact must point back to one of these
DOCS = {
    "arch#1": "Checkout calls the Login API to verify each shopper.",
    "arch#2": "The Login API is part of IdentityHub, our identity platform.",
    "arch#3": "Payroll sends single sign-on requests to IdH.",
    "arch#4": "Reports reads order data from Checkout every night.",
    "inc#7": "Incident 7: IdentityHub outage, sign-ins are failing.",
}
# Extracted facts: (subject, relation, object, source ID, confidence)
FACTS = [
    ("Checkout", "depends_on", "Login API", "arch#1", 0.9),
    ("Login API", "part_of", "IdentityHub", "arch#2", 0.95),
    ("Payroll", "depends_on", "IdH", "arch#3", 0.8),
    ("Reports", "depends_on", "Checkout", "arch#4", 0.7),
    ("Incident 7", "affects", "IdentityHub", "inc#7", 1.0),
]
ALIASES = {"idh": "IdentityHub", "identity hub": "IdentityHub"}

def resolve(name):  # entity resolution: different names, one node
    return ALIASES.get(name.lower(), name)

def build_graph(facts):  # index edges by their target, keeping provenance
    incoming = defaultdict(list)
    for subj, rel, obj, sid, conf in facts:
        incoming[resolve(obj)].append((resolve(subj), rel, sid, conf))
    return incoming

# Graph retrieval: walk dependency edges backwards, up to max_hops
def impacted(graph, start, max_hops=3):
    found, queue = {}, deque([(start, [start], [], 1.0)])
    while queue:
        node, path, sids, conf = queue.popleft()
        for subj, rel, sid, c in graph[node]:
            if rel in ("depends_on", "part_of") and subj not in found \
                    and len(path) <= max_hops:
                hop = ([subj] + path, [sid] + sids, min(conf, c))
                found[subj] = hop
                queue.append((subj, *hop))
    return found

if __name__ == "__main__":
    graph = build_graph(FACTS)
    print(f"resolved alias: IdH -> {resolve('IdH')}")
    target = [o for s, r, o, sid, c in FACTS if s == "Incident 7"][0]
    print(f"Incident 7 affects {target} [inc#7]")
    for name, (path, sids, conf) in impacted(graph, target).items():
        flag = "  (low: verify)" if conf < 0.8 else ""
        print(" -> ".join(path))
        print(f"   sources {', '.join(sids)}, confidence {conf}{flag}")
    words = [sid for sid, t in DOCS.items() if "IdentityHub" in t]
    print(f"keyword search for IdentityHub: {', '.join(words)}")
    print(f"why Reports: {DOCS['arch#4']}")
