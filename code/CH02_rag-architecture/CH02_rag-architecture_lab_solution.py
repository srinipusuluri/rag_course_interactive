"""
RAG: The Complete 20-Chapter Field Guide
Chapter 2: RAG Architecture | Lab SOLUTION

Reference solutions. Try the starter file first!
Run:  python CH02_rag-architecture_lab_solution.py
Needs: Python 3.10+ (standard library only)
"""
import hashlib

def sha(text):
    """A short checksum: it changes whenever the text changes."""
    return hashlib.sha256(text.encode()).hexdigest()[:8]

# An IT help-desk knowledge base: (doc ID, access group, paragraphs)
DOCS = [
    ("vpn-guide", "staff", ["Install the VPN client from the portal.",
                            "Sign in with your staff email."]),
    ("server-runbook", "admins", ["Restart the web server with the deploy tool.",
                                  "Page the on-call admin for outages."]),
]


# ======================================================================
# Exercise 1: Idempotent ingestion
# Write ingest, which stores each paragraph under a stable chunk ID: the
# doc ID, a hash sign, and the paragraph number from 1. Keep its text,
# access group and checksum. Ingest every document twice and check there
# are no duplicates.
# Expected output:
#   4 ['server-runbook#1', 'server-runbook#2', 'vpn-guide#1', 'vpn-guide#2']
# ======================================================================
print("--- Exercise 1 ---")
INDEX = {}

def ingest(index, doc_id, acl, paras):
    for n, text in enumerate(paras, 1):
        index[f"{doc_id}#{n}"] = {"text": text, "acl": acl, "sha": sha(text)}

for _ in range(2):
    for doc in DOCS:
        ingest(INDEX, *doc)
print(len(INDEX), sorted(INDEX))


# ======================================================================
# Exercise 2: Filter by access group
# Write permitted, which returns the sorted chunk IDs whose access group
# is in the caller's groups. In a real system this filter runs before
# retrieval scores anything. Test a staff user and an admin who is also
# staff.
# Expected output:
#   ['vpn-guide#1', 'vpn-guide#2']
#   ['server-runbook#1', 'server-runbook#2', 'vpn-guide#1', 'vpn-guide#2']
# ======================================================================
print("--- Exercise 2 ---")
def permitted(index, groups):
    return sorted(cid for cid, r in index.items() if r["acl"] in groups)

print(permitted(INDEX, {"staff"}))
print(permitted(INDEX, {"staff", "admins"}))


# ======================================================================
# Exercise 3: Incremental update
# Write changed, which compares a new version of a document with the
# index and returns the chunk IDs that are new or whose checksum
# differs. Only those chunks need to be embedded again. An unchanged
# document returns an empty list.
# Expected output:
#   ['vpn-guide#2', 'vpn-guide#3']
#   []
# ======================================================================
print("--- Exercise 3 ---")
def changed(index, doc_id, paras):
    out = []
    for n, text in enumerate(paras, 1):
        cid = f"{doc_id}#{n}"
        if cid not in index or index[cid]["sha"] != sha(text):
            out.append(cid)
    return out

new_vpn = ["Install the VPN client from the portal.",
           "Sign in with your staff badge number.",
           "Reconnect after any password change."]
print(changed(INDEX, "vpn-guide", new_vpn))
print(changed(INDEX, "server-runbook", DOCS[1][2]))
