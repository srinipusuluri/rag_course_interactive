"""Chapter 4 · Data Sources & Ingestion: load four kinds of source into one index.
Markdown, HTML, CSV records, and PDF pages -> clean text + metadata + lineage.
Checksums make re-runs incremental: unchanged chunks are skipped, edits are
updated, deleted records are removed, and empty pages are flagged for OCR.
Standard library only; real systems use pypdf, OCR, crawlers, and change feeds.
Run:  python ch04_data_sources_ingestion_demo.py
"""
import csv, hashlib, io
from collections import Counter
from html.parser import HTMLParser

PARSER = "parse-1.2"  # record the parser version so you can reprocess later

def from_markdown(text):  # keep the heading as the section metadata
    section, out = None, []
    for line in filter(str.strip, text.splitlines()):
        if line.startswith("#"): section = line.lstrip("# ")
        else: out.append((f"sec={section}", line.strip()))
    return out

class PageText(HTMLParser):  # keep page text, drop navigation noise
    SKIP = {"nav", "footer", "script"}
    depth, parts = 0, []
    def handle_starttag(self, tag, attrs): self.depth += tag in self.SKIP
    def handle_endtag(self, tag): self.depth -= tag in self.SKIP
    def handle_data(self, data):
        if not self.depth and data.strip():
            self.parts.append(" ".join(data.split()))

def from_html(text):
    page = PageText(); page.parts = []; page.feed(text)
    return [(f"para={n}", t) for n, t in enumerate(page.parts, 1)]

def from_csv(text):  # keep every value next to its column label
    rows = csv.DictReader(io.StringIO(text))
    return [(f"row={r['sku']}", "; ".join(f"{k}: {v}" for k, v in r.items()))
            for r in rows]

def from_pdf(pages):  # real: pypdf per page; empty text = an image-only page
    return [(f"page={n}", text.strip()) for n, text in enumerate(pages, 1)]

LOADERS = {"md": from_markdown, "html": from_html,
           "csv": from_csv, "pdf": from_pdf}
INDEX = {}  # chunk ID -> text + metadata

def ingest(sources):
    stats, seen, flagged = Counter(), set(), []
    for src, kind, acl, content in sources:
        for loc, text in LOADERS[kind](content):
            cid = f"{src}|{loc}"  # stable ID: source + location
            if not text:  # validate extraction: never index an empty page
                flagged.append(cid); stats["failed"] += 1; continue
            sha = hashlib.sha256(text.encode()).hexdigest()[:8]
            old = INDEX.get(cid); seen.add(cid)
            if old and old["sha"] == sha:  # unchanged: skip re-embedding
                stats["skipped"] += 1; continue
            stats["updated" if old else "added"] += 1
            INDEX[cid] = dict(text=text, kind=kind, acl=acl, sha=sha, parser=PARSER)
    for cid in sorted(set(INDEX) - seen):  # gone at the source: delete here too
        del INDEX[cid]; stats["deleted"] += 1
    return stats, flagged

def report(run, stats, flagged):
    keys = ("added", "updated", "skipped", "deleted", "failed")
    print(f"run {run}: " + ", ".join(f"{k} {stats[k]}" for k in keys))
    for cid in flagged:
        print(f"  flagged {cid}: no text, send to OCR")

HANDBOOK = "# Leave\nStaff get 20 days of leave.\n# Travel\nBook trips online."
PAGE = ("<nav>Home | Login</nav><h1>Expenses</h1>"
        "<p>Submit receipts within 30 days.</p><footer>(c) Acme</footer>")
PRODUCTS = "sku,item,warranty\nR100,Router,2 years\nM200,Modem,1 year\n"
MANUAL = ["Wear gloves when replacing the battery.", "   "]  # page 2 is a scan

if __name__ == "__main__":
    sources = [("handbook", "md", "staff", HANDBOOK),
               ("help", "html", "all", PAGE),
               ("products", "csv", "all", PRODUCTS),
               ("manual", "pdf", "staff", MANUAL)]
    report(1, *ingest(sources))
    for cid, r in INDEX.items():
        print(f"  {cid:19} {r['text']}")
    sources[0] = ("handbook", "md", "staff", HANDBOOK.replace("20", "22"))
    sources[2] = ("products", "csv", "all", PRODUCTS.split("M200")[0])
    report(2, *ingest(sources))
    print("  handbook|sec=Leave now:", INDEX["handbook|sec=Leave"]["text"])
