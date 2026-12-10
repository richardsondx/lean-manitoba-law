#!/usr/bin/env python3
"""Fetcher: Manitoba Laws official site -> local cache under src-data/.

The Manitoba Laws website (https://web2.gov.mb.ca/laws/) publishes
each consolidated Act and regulation as one bilingual HTML page:
the English text in `div.regcol-e` columns and the French text in
`div.regcol-f` columns of the same `div.regrow` rows. The `?lang=`
parameter only changes the page chrome, not the legal text (verified
by fetching both and comparing the columns), so each instrument is
fetched once.

Endpoints used (exactly the pages the site itself links):
  GET /laws/statutes/index_ccsm.php?o=t
      The C.C.S.M. acts index: chapter code, title, and the
      "Current version (HTML)" link per Act.
  GET /laws/regs/index.php
      The consolidated regulations index: regulation number,
      title, enabling Act chapter (the row's class), and the
      current-version link per regulation.

Usage:
  python3 tools/fetch.py enumerate   # write src-data/catalogue.json
  python3 tools/fetch.py docs        # fetch every instrument page
  python3 tools/fetch.py all

Fetched files are cached under src-data/docs/{acts,regs}/ and are
NOT committed. src-data/manifest.json records what was fetched and
when.
"""
import json, os, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

BASE = "https://web2.gov.mb.ca/laws"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
      "Accept": "text/html"}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "src-data")

def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last

class LinkParser(HTMLParser):
    """Collect (href, text, tr-class) for every <a> in an index page."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.cur = None
        self.tr_class = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self.tr_class = a.get("class")
        if tag == "a" and a.get("href"):
            self.cur = {"href": a["href"], "text": [], "tr": self.tr_class,
                        "title": a.get("title")}
    def handle_data(self, data):
        if self.cur is not None:
            self.cur["text"].append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self.cur is not None:
            self.cur["text"] = " ".join("".join(self.cur["text"]).split())
            self.links.append(self.cur)
            self.cur = None

def enumerate_acts():
    html = get(f"{BASE}/statutes/index_ccsm.php?o=t")
    p = LinkParser(); p.feed(html)
    acts = {}
    for lk in p.links:
        if lk.get("title") == "Current version (HTML)" and lk["href"].startswith("ccsm/"):
            fname = lk["href"].split("/")[-1].split("?")[0]
            acts[fname] = {"file": fname, "title": lk["text"]}
    # chapter codes from the Info links: _info1act.php?c=A1.5&...
    for lk in p.links:
        m = re.search(r"_info1act\.php\?c=([^&]+)", lk["href"])
        if m:
            chap = m.group(1)
            # the Info link sits in the same row as the act link; match
            # by order: handled below via a second pass over the raw html
            pass
    # second pass: rows pair the act link with its Info link
    rows = re.findall(r"<tr.*?</tr>", html, re.S)
    by_file = {}
    for row in rows:
        m1 = re.search(r'href="ccsm/([^"]+\.php)\?lang=en"[^>]*>([^<]+)</a>', row)
        m2 = re.search(r"_info1act\.php\?c=([^&]+)", row)
        if m1:
            by_file[m1.group(1)] = {"file": m1.group(1),
                                    "title": " ".join(m1.group(2).split()),
                                    "chapter": m2.group(1) if m2 else None}
    for f, rec in acts.items():
        if f in by_file and by_file[f].get("chapter"):
            rec["chapter"] = by_file[f]["chapter"]
    return [acts[f] for f in sorted(acts)]

def enumerate_regs():
    html = get(f"{BASE}/regs/index.php")
    p = LinkParser(); p.feed(html)
    regs = {}
    for lk in p.links:
        m = re.match(r"current/([^/]+\.php)\?lang=en$", lk["href"])
        if m and re.fullmatch(r"[\d/]+(?:\s?[A-Za-z])?", lk["text"]):
            fname = m.group(1)
            regs[fname] = {"file": fname,
                           "number": lk["text"].replace(" ", ""),
                           "act": lk.get("tr")}
    # titles from the <summary> of each row
    rows = re.findall(r"<tr.*?</tr>", html, re.S)
    for row in rows:
        m1 = re.search(r'href="current/([^/]+\.php)\?lang=en"[^>]*>([\d/]+(?:\s?[A-Za-z])?)</a>', row)
        m2 = re.search(r"<summary>([^<]+)</summary>", row)
        if m1 and m1.group(1) in regs and m2:
            regs[m1.group(1)]["title"] = " ".join(m2.group(1).split()).rstrip("*").strip()
    return [regs[f] for f in sorted(regs)]

def enumerate_all():
    cat = {"acts": enumerate_acts(), "regs": enumerate_regs()}
    os.makedirs(SRC, exist_ok=True)
    with open(os.path.join(SRC, "catalogue.json"), "w") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in cat.items()}, file=sys.stderr)
    return cat

def fetch_one(job):
    kind, rec = job
    path = os.path.join(SRC, "docs", kind, rec["file"])
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        return (kind, rec["file"], "cached")
    url = (f"{BASE}/statutes/ccsm/{rec['file']}?lang=en" if kind == "acts"
           else f"{BASE}/regs/current/{rec['file']}?lang=en")
    try:
        data = get(url)
        if "regcol-e" not in data:
            return (kind, rec["file"], "no-columns")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(data)
        return (kind, rec["file"], "ok")
    except Exception as e:
        return (kind, rec["file"], f"error: {e}")

def fetch_docs(workers=4):
    with open(os.path.join(SRC, "catalogue.json")) as f:
        cat = json.load(f)
    jobs = [("acts", r) for r in cat["acts"]] + [("regs", r) for r in cat["regs"]]
    print(f"{len(jobs)} documents to fetch", file=sys.stderr)
    bad, done = [], 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for kind, fname, status in ex.map(fetch_one, jobs):
            done += 1
            if status not in ("ok", "cached"):
                bad.append([kind, fname, status])
                print(f"BAD {kind} {fname}: {status}", file=sys.stderr)
            if done % 200 == 0:
                print(f"{done}/{len(jobs)} done, {len(bad)} bad", file=sys.stderr)
    manifest = {"source": BASE,
                "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "documents": len(jobs), "failures": bad}
    with open(os.path.join(SRC, "manifest.json"), "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(f"done: {len(jobs) - len(bad)} ok, {len(bad)} bad", file=sys.stderr)
    return manifest

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("enumerate", "all"):
        enumerate_all()
    if mode in ("docs", "all"):
        fetch_docs(workers=int(sys.argv[2]) if len(sys.argv) > 2 else 4)
