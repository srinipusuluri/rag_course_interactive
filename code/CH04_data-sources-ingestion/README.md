# Lab for Chapter 4: Data Sources & Ingestion

RAG: The Complete 20-Chapter Field Guide

Files: `CH04_data-sources-ingestion_lab_starter.py` (fill in the TODOs) and `CH04_data-sources-ingestion_lab_solution.py` (check your work).

Run a file with `python <file>.py`. Needs: Python 3.10+ (standard library only). No install? Paste the code into Google Colab and press Run.

Both files start with this shared setup:

```python
import csv, hashlib, io

def sha(text):
    """A short checksum: it changes whenever the text changes."""
    return hashlib.sha256(text.encode()).hexdigest()[:8]

# A school's class schedule, exported from a database as CSV
SCHEDULE = "course,room,time\nMath,101,9 am\nArt,204,11 am\n"
```

## Exercise 1: Keep table labels

Write rows to text, which reads the CSV schedule and turns each row into one line of label and value pairs, separated by semicolons, so no value is detached from its column label. Print every line.

**Starter code**

```python
def rows_to_text(text):
    # TODO: read rows with csv.DictReader and join 'label: value' pairs
    return []

for line in rows_to_text(SCHEDULE):
    print(line)
```

**Expected output**

```text
course: Math; room: 101; time: 9 am
course: Art; room: 204; time: 11 am
```

## Exercise 2: Detect what changed

Write diff, which compares the old checksums with a new snapshot of a source and sorts every chunk ID into added, changed, unchanged, or deleted. Print each group as a sorted list.

**Starter code**

```python
OLD = {"faq#1": sha("Doors open at 8 am."), "faq#2": sha("Lunch is at noon."),
       "faq#3": sha("Buses leave at 3 pm.")}
NEW = {"faq#1": "Doors open at 8 am.", "faq#2": "Lunch is at 12:30 pm.",
       "faq#4": "Clubs meet on Fridays."}

def diff(old, new):
    # TODO: compare IDs and checksums; return a dict of sorted lists
    return {"added": [], "changed": [], "unchanged": [], "deleted": []}

for group, ids in diff(OLD, NEW).items():
    print(group, ids)
```

**Expected output**

```text
added ['faq#4']
changed ['faq#2']
unchanged ['faq#1']
deleted ['faq#3']
```

## Exercise 3: Validate extraction

Write check pages. For each page, numbered from 1, report empty, needs OCR when it has no text, garbled text when fewer than half of its non-space characters are letters, and ok otherwise.

**Starter code**

```python
PAGES = ["Fire exits are marked in green.", "   ",
         "#$%@ ~~ 0x1F ^^ ##", "Call 555 0100 for help."]

def check_pages(pages):
    # TODO: return one 'page N: status' line per page
    return []

for line in check_pages(PAGES):
    print(line)
```

**Expected output**

```text
page 1: ok
page 2: empty, needs OCR
page 3: garbled text
page 4: ok
```

---

## Solutions

### Exercise 1: Keep table labels

```python
def rows_to_text(text):
    rows = csv.DictReader(io.StringIO(text))
    return ["; ".join(f"{k}: {v}" for k, v in r.items()) for r in rows]

for line in rows_to_text(SCHEDULE):
    print(line)
```

### Exercise 2: Detect what changed

```python
OLD = {"faq#1": sha("Doors open at 8 am."), "faq#2": sha("Lunch is at noon."),
       "faq#3": sha("Buses leave at 3 pm.")}
NEW = {"faq#1": "Doors open at 8 am.", "faq#2": "Lunch is at 12:30 pm.",
       "faq#4": "Clubs meet on Fridays."}

def diff(old, new):
    out = {"added": [], "changed": [], "unchanged": [], "deleted": []}
    for cid, text in new.items():
        if cid not in old:
            out["added"].append(cid)
        elif old[cid] != sha(text):
            out["changed"].append(cid)
        else:
            out["unchanged"].append(cid)
    out["deleted"] = [cid for cid in old if cid not in new]
    return {group: sorted(ids) for group, ids in out.items()}

for group, ids in diff(OLD, NEW).items():
    print(group, ids)
```

### Exercise 3: Validate extraction

```python
PAGES = ["Fire exits are marked in green.", "   ",
         "#$%@ ~~ 0x1F ^^ ##", "Call 555 0100 for help."]

def check_pages(pages):
    out = []
    for n, text in enumerate(pages, 1):
        chars = text.replace(" ", "")
        if not chars:
            status = "empty, needs OCR"
        elif sum(c.isalpha() for c in chars) < len(chars) / 2:
            status = "garbled text"
        else:
            status = "ok"
        out.append(f"page {n}: {status}")
    return out

for line in check_pages(PAGES):
    print(line)
```
