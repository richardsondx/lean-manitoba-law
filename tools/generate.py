#!/usr/bin/env python3
"""Generator: Manitoba Laws HTML cache -> Lean shards + results.

Usage:
  python3 tools/generate.py parse   # parse cached pages, write src-data/cache.json
  python3 tools/generate.py emit    # from cache: write MbLaw/Index.lean, Gen/*.lean, results/*
  python3 tools/generate.py all

Source: the cache written by tools/fetch.py from the official
Manitoba Laws site (https://web2.gov.mb.ca/laws/). Each instrument
is ONE bilingual HTML page: English in div.regcol-e, French in
div.regcol-f, inside div.regrow rows. The page is parsed once and
read as two instruments, one per language (groups en-acts,
fr-acts, en-regs, fr-regs), mirroring the Ontario build.

Semantics mirror MbLaw/Basic.lean exactly, which mirrors
OnLaw/Basic.lean: position-based triples, (context, label)
section identity, local-scope definition check. The modelling
rules are in MODEL.md (rule ids I/B/T/R/E are cited in comments).

How references are extracted (the source tags none of them):
from the visible text of each section, note blocks excluded,
italic runs wrapped in « » markers. Name scope over lists and
lead-ins, defined names, and cited documents are implemented
from day one (MODEL.md R9, R10, R11), following the Ontario
reader-feedback review of Dec 9, 2026. The measured precision
of this extraction is in results/precision.json
(tools/precision.py). The Lean proofs are exact for the
extracted data; the extraction is code, not proof.
"""
import argparse, json, os, re, sys
from html.parser import HTMLParser

# ---------------- label splitting / canonicalization ----------------
# Ported from the Ontario generator (federal lesson 2, MODEL I2).

def expand_label(label):
    """Split a combined or ranged section label into the
    individual designations it covers: "69-76" -> 69..76,
    "42.2-42.6" -> 42.2..42.6, "12.1.1 à 12.1.6" -> the six,
    "8 et 9" -> 8, 9. Returns None when the label is not a
    splittable combination."""
    m = re.match(r"^(\d+(?:\.\d+)*)\s*(,|and|et)\s*(\d+(?:\.\d+)*)$",
                 label.strip())
    if m:
        return [m.group(1), m.group(3)]
    m = re.match(r"^(\d+(?:\.\d+)*)\s*(?:-|–|—|à|to)\s*(\d+(?:\.\d+)*)$",
                 label.strip())
    if not m:
        return None
    a, b = m.group(1), m.group(2)
    pa, pb = a.split("."), b.split(".")
    if pa[:-1] != pb[:-1] or not pa[-1].isdigit() or not pb[-1].isdigit():
        return None
    lo, hi = int(pa[-1]), int(pb[-1])
    if hi <= lo or hi - lo > 400:
        return None
    prefix = ".".join(pa[:-1])
    # rule numbers pad their last component ("1.01 to 1.06"
    # in the Court of King's Bench Rules): keep the printed
    # width, or the expansion invents labels 1.1 to 1.6 that
    # the text never named
    pad = max(len(pa[-1]), len(pb[-1])) \
        if (len(pa[-1]) > 1 and pa[-1].startswith("0")) or \
           (len(pb[-1]) > 1 and pb[-1].startswith("0")) else 0
    return [((prefix + ".") if prefix else "")
            + (str(n).zfill(pad) if pad else str(n))
            for n in range(lo, hi + 1)]

def canon_label(label):
    """Canonical form of a combined label expand_label cannot
    split (endpoints crossing a dotted prefix boundary): the
    French "11 à 11.2" and the English "11-11.2" are the same
    combined label, canonical "11-11.2"."""
    m = re.match(r"^(\d+(?:\.\d+)*)\s*(?:-|–|—|à|to)\s*(\d+(?:\.\d+)*)$",
                 label.strip())
    if not m:
        return label
    return f"{m.group(1)}-{m.group(2)}"

# ---------------- HTML row extraction ----------------

class RowParser(HTMLParser):
    """Flatten one Manitoba Laws page into regrow rows. Each row:
    {"id": str|None, "cols": {"e": [block], "f": [block]}}.
    A block is one <p>, <h2> or <h6> element inside a column:
    its classes, its visible text with italic runs wrapped in
    « » markers, the <span class="secnum"> and <span
    class="clause"> marker texts (kept out of the text), the
    first <b> run (definition terms print in bold), and whether
    it sits inside a <table>. <p class="note"> blocks are kept
    as blocks flagged note: they are amendment credits, not
    host text (MODEL T1). Spans classed termFr in the English
    column and termEn in the French column carry the other
    language's defined term and are skipped for that column."""
    BLOCK_TAGS = ("p", "h2", "h3", "h4", "h5", "h6")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.div_depth = 0
        self.row_depth = None
        self.lang = None
        self.col_depth = None
        self.block = None
        self.table_depth = 0
        self.skip_span = 0       # inside termFr/termEn span
        self.marker = None       # "secnum" | "clause" while inside
        self.italic = 0
        self.bold = 0

    def _new_block(self, tag, classes):
        return {"tag": tag, "classes": classes, "text": [],
                "secnum": [], "clause": [], "bold": [],
                "intable": self.table_depth > 0,
                "note": "note" in classes}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "div":
            self.div_depth += 1
            if "regrow" in classes and self.row is None:
                self.row = {"id": a.get("id"), "cols": {"e": [], "f": []}}
                self.row_depth = self.div_depth
            elif self.row is not None and self.lang is None:
                if "regcol-e" in classes:
                    self.lang, self.col_depth = "e", self.div_depth
                elif "regcol-f" in classes:
                    self.lang, self.col_depth = "f", self.div_depth
            return
        if tag == "table":
            self.table_depth += 1
            return
        if self.row is None or self.lang is None:
            return
        if tag in self.BLOCK_TAGS:
            if self.block is not None:
                self._close_block()
            self.block = self._new_block(tag, classes)
            self.marker = None
            self.italic = 0
            self.bold = 0
            self.skip_span = 0
            return
        if self.block is None:
            return
        if tag == "span":
            if (self.lang == "e" and "termFr" in classes) or \
               (self.lang == "f" and "termEn" in classes):
                self.skip_span += 1
            elif "secnum" in classes:
                self.marker = "secnum"
            elif "clause" in classes:
                self.marker = "clause"
        elif tag == "i":
            if not self.skip_span and not self.marker:
                self.italic += 1
                self.block["text"].append("«")
        elif tag == "b":
            self.bold += 1

    def _close_block(self):
        b = self.block
        # The source prints invisible word joiners (U+2060) and
        # zero-width characters inside designators ("16(1)⁠(c)");
        # they carry no meaning and break pattern matching, so
        # they are removed from every captured string.
        def clean(x):
            x = "".join(b[x]).replace("\u2060", "").replace("\ufeff", "") \
                .replace("\u200b", "").replace("\u00ad", "")
            return " ".join(x.split())
        rec = {"tag": b["tag"], "classes": b["classes"],
               "text": clean("text"), "secnum": clean("secnum"),
               "clause": clean("clause"), "bold": clean("bold"),
               "intable": b["intable"], "note": b["note"]}
        self.row["cols"][self.lang].append(rec)
        self.block = None

    def handle_endtag(self, tag):
        if tag == "div":
            if self.row is not None and self.lang is not None \
                    and self.div_depth == self.col_depth:
                if self.block is not None:
                    self._close_block()
                self.lang = None
                self.col_depth = None
            if self.row is not None and self.div_depth == self.row_depth:
                if self.block is not None and self.lang is not None:
                    self._close_block()
                self.rows.append(self.row)
                self.row = None
                self.row_depth = None
            self.div_depth -= 1
            return
        if tag == "table":
            if self.table_depth:
                self.table_depth -= 1
            return
        if self.block is None:
            return
        if tag in self.BLOCK_TAGS:
            self._close_block()
            return
        if tag == "span":
            if self.skip_span:
                self.skip_span -= 1
            elif self.marker:
                self.marker = None
        elif tag == "i":
            if self.italic and not self.skip_span and not self.marker:
                self.italic -= 1
                self.block["text"].append("»")
        elif tag == "b":
            if self.bold:
                self.bold -= 1

    def handle_data(self, data):
        if self.block is None or self.skip_span:
            return
        if self.marker == "secnum":
            self.block["secnum"].append(data)
        elif self.marker == "clause":
            self.block["clause"].append(data)
        else:
            self.block["text"].append(data)
            if self.bold:
                self.block["bold"].append(data)

META_RE = {
    "ActEn": re.compile(r'name="ActEn" content="([^"]*)"'),
    "ActFr": re.compile(r'name="ActFr" content="([^"]*)"'),
    "TitleEn": re.compile(r'name="TitleEn" content="([^"]*)"'),
    "TitleFr": re.compile(r'name="TitleFr" content="([^"]*)"'),
}

def page_meta(html):
    out = {}
    for k, rx in META_RE.items():
        m = rx.search(html)
        out[k] = m.group(1) if m else ""
    return out

def deinvert(title):
    """Catalogue act titles are inverted: "Adoption Act, The"
    -> "The Adoption Act"; "Assistance Act, The Manitoba" ->
    "The Manitoba Assistance Act"."""
    t = " ".join(title.split())
    m = re.match(r"^(.*),\s*The\s+(.+)$", t)
    if m:
        return f"The {m.group(2)} {m.group(1)}"
    m = re.match(r"^(.*),\s*The$", t)
    if m:
        return f"The {m.group(1)}"
    return t

def strip_chapter_suffix(title):
    """ "Loi sur l'adoption, c. A2 de la C.P.L.M." -> "Loi sur
    l'adoption"; "The Adoption Act, C.C.S.M. c. A2" -> "The
    Adoption Act"; "Adoption Regulation, M.R. 19/99" ->
    "Adoption Regulation"."""
    t = " ".join(title.split())
    t = re.sub(r",?\s*(?:c\.\s*\S+\s+de la C\.P\.L\.M\.|C\.P\.L\.M\.\s*c\.\s*\S+|"
               r"C\.C\.S\.M\.\s*c\.\s*\S+|M\.R\.\s*\S+|R\.M\.\s*\S+)\s*$", "", t)
    return t.strip(" ,")

# ---------------- document structure parsing ----------------

ROW_SECTION = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?)$")
ROW_RANGE = re.compile(r"^(\d+(?:\.\d+)*)-(\d+(?:\.\d+)*)$")
ROW_SUBSECTION = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?)\(([^)]*)\)$")
ROW_SCHED = re.compile(r"^([A-Z]|\d+(?:\.\d+)?)_(.+)$")
SCHED_HEAD = {"en": re.compile(r"^\s*SCHEDULE\s+([A-Z]|\d+(?:\.\d+)?)\b"),
              "fr": re.compile(r"^\s*ANNEXE\s+([A-Z]|\d+(?:\.\d+)?)\b")}
SCHED_BARE = {"en": re.compile(r"^\s*SCHEDULE\b"),
              "fr": re.compile(r"^\s*ANNEXE\b")}
ARTICLE_HEAD = re.compile(r"^\s*Article\s+(\d+(?:\.\d+)?)\b")
PART_HEAD = {"en": re.compile(r"^\s*PART\s+(\d+(?:\.\d+)?|[IVX]+)\b"),
             "fr": re.compile(r"^\s*PARTIE\s+(\d+(?:\.\d+)?|[IVX]+)\b")}
STD_HEAD = {"en": re.compile(r"^\s*STANDARD\s+(\d+|[IVX]+)\b"),
            "fr": re.compile(r"^\s*NORME\s+(\d+|[IVX]+)\b")}

def _roman(tok):
    """A printed roman numeral as an arabic string; arabic
    tokens pass through."""
    if tok.isdigit():
        return tok
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total, prev = 0, 0
    for ch in reversed(tok.upper()):
        v = vals.get(ch, 0)
        total += -v if v < prev else v
        prev = max(prev, v)
    return str(total) if total else tok
REPEALED = {"en": re.compile(r"^\s*\[Repealed\]"),
            "fr": re.compile(r"^\s*\[Abrogé\]")}

def sub_kind(marker, classes):
    """Subdivision kind from the clause marker text and the
    paragraph's indent class (MODEL B2). Marker "(1)" is a
    subsection; "(a)" a paragraph at ind1, a clause at ind2, a
    subclause at ind3; "(i)" a subparagraph at ind1, a
    sub-subclause deeper; "(A)" follows the letter rule."""
    m = marker.strip()
    inner = m.strip("()")
    ind = next((c for c in classes if re.fullmatch(r"ind\d", c)), "")
    if re.fullmatch(r"\d+(?:\.\d+)?", inner):
        return "ss"
    if re.fullmatch(r"[ivxlcdm]+", inner) and inner not in ("c", "d"):
        # roman numeral markers; single "i"/"v"/"x" are roman,
        # single "c"/"d" read as letters at this source's sizes
        return {"ind1": "sp", "ind2": "scl"}.get(ind, "ssc")
    if re.fullmatch(r"[a-z]+", inner) or re.fullmatch(r"[A-Z]+", inner):
        return {"ind1": "p", "ind2": "cl", "ind3": "ssc"}.get(ind, "p")
    return "p"

DEF_TERM_EN = re.compile(r'^"([^"]{1,140})"')
DEF_TERM_FR = re.compile(r"^[«\"]([^»\"]{1,140})[»\"]")

def parse_page(html, lang):
    """Parse one bilingual page for one language. Returns a
    record with sections (ctx, label, subs, per-paragraph texts),
    defs, tableUnits, frontmatter text, notesExcluded count."""
    p = RowParser()
    p.feed(html)
    col = "e" if lang == "en" else "f"
    sections = []
    defs = []
    table_units = []      # [site, text]
    orphans = []          # (ctx, text): schedule text with no section
    orphan_buf = []
    pending = []          # frontmatter paragraph texts
    cur = None
    ctx = "body"
    sched_letter = None
    sched_parts = 0
    notes = 0
    page_has_ids = any(r["id"] and (ROW_SECTION.match(r["id"])
                                    or ROW_SUBSECTION.match(r["id"])
                                    or ROW_SCHED.match(r["id"]))
                       for r in p.rows)
    last_sec_key = None

    def site():
        if cur is not None:
            return f"{cur['ctx']}:{cur['label']}"
        if ctx != "body":
            return ctx
        return "frontmatter"

    def flush_orphan():
        if orphan_buf:
            orphans.append((ctx, " ".join(orphan_buf)))
            orphan_buf.clear()

    def add_table(text):
        if not text:
            return
        s = site()
        if table_units and table_units[-1][0] == s:
            table_units[-1][1] += " " + text
        else:
            table_units.append([s, text])

    for row in p.rows:
        if row["id"] == "mainTOCdiv":
            continue
        blocks = row["cols"][col]
        rid = row["id"] or ""
        # table text first: any block inside a <table> is table
        # text (MODEL B6), whatever the row type.
        for b in blocks:
            if b["intable"]:
                if b["note"]:
                    notes += 1
                else:
                    add_table(b["text"])
        blocks = [b for b in blocks if not b["intable"]]
        # an "overview" paragraph that is a NOTE is editorial
        # matter, not host text (MODEL T1; audit finding 2):
        # mark it as a note block so every later stage excludes
        # it like a <p class="note"> credit
        for b in blocks:
            if "overview" in b["classes"] and \
                    re.match(r"^\s*NOTE\b", b["text"]):
                b["note"] = True
        # row_text is operative text: headings (h5 included)
        # carry none, and a heading-only row must read as
        # empty, as it did before h5 blocks were captured
        row_text = " ".join(b["text"] for b in blocks
                            if not b["note"] and b["tag"] != "h5")
        # --- old-format pages: some rows carry no id and the
        # section number lives only in the first paragraph's
        # secnum span (The Survivorship Act has no row ids at
        # all). Recover the row id from the secnum when the
        # guards hold: body context, the page either has no
        # id'd section rows or a body section is already open,
        # and the number does not go backwards. Quoted foreign
        # text at the front of a page (regulations reprinting
        # an Act's provisions out of order) fails the guards
        # and stays continuation text, as before.
        if not rid and ctx == "body":
            firstp = next((b for b in blocks
                           if b["tag"] == "p" and not b["note"]), None)
            if firstp is not None:
                snm = re.fullmatch(r"(\d+(?:\.\d+)*)(?:\(([^)]*)\))?",
                                   firstp["secnum"].strip())
                if snm is not None and (not page_has_ids or sections):
                    base = snm.group(1)
                    key = tuple(int(x) for x in base.split("."))
                    if (cur is not None and cur["ctx"] == "body"
                            and cur["label"] == base) \
                            or last_sec_key is None or key >= last_sec_key:
                        rid = firstp["secnum"].strip()
                        last_sec_key = key
        # --- part heading rows (id P..., incl. PI, PI.1, P1s) ---
        if rid.startswith("P") and rid[1:].replace(".", "").replace("s", "").strip("IVX0123456789") == "":
            pm = PART_HEAD[lang].match(row_text)
            if sched_letter is not None:
                sched_parts += 1
                n = pm.group(1) if pm else str(sched_parts)
                ctx = f"sch{sched_letter}-p{n}"
            else:
                ctx = "body"
            cur = None
            flush_orphan()
            continue
        # --- schedule heading rows that carry the heading id
        # itself (id "SchC" / "AnnC") ---
        schid = re.match(r"^(?:Sch|Ann)([A-Z])$", rid)
        if schid:
            flush_orphan()
            sched_letter = schid.group(1)
            sched_parts = 0
            ctx = f"sch{sched_letter}"
            cur = None
            notes += _count_notes(blocks)
            continue
        # --- schedule heading rows (no id, heading text only) ---
        sm = SCHED_HEAD[lang].match(row_text) if not rid else None
        if sm:
            flush_orphan()
            sched_letter = sm.group(1)
            sched_parts = 0
            ctx = f"sch{sched_letter}"
            cur = None
            continue
        if not rid and SCHED_BARE[lang].match(row_text):
            # a schedule with no letter or number of its own
            # ("SCHEDULE CONVENTION ON THE CIVIL ASPECTS OF
            # INTERNATIONAL CHILD ABDUCTION"): the generic
            # schedule context
            flush_orphan()
            sched_letter = None
            sched_parts = 0
            ctx = "sch"
            cur = None
            continue
        # --- schedule section rows (id A_1, or 9_1 inside a
        # numbered schedule: SCHEDULE 9 in the provincial roads
        # regulations) ---
        schm = ROW_SCHED.match(rid)
        if schm and schm.group(1).isdigit() and sched_letter != schm.group(1):
            schm = None  # a numeric prefix opens a schedule
            # section only inside its own numbered schedule
        if schm and not re.fullmatch(r"\d+(?:\.\d+)*",
                                     schm.group(2).replace("_", ".")):
            schm = None  # a malformed id (the source carries a
            # few, e.g. "S_S_64-110 Unbalanced"): the row is a
            # continuation of the current section, not a section
        # --- schedule subsection rows (id A_7(2)): belong to
        # schedule section A_7, like body N(k) rows ---
        ssubm = re.match(r"^([A-Z]|\d+(?:\.\d+)?)_(\d+(?:\.\d+)*)"
                         r"\(([^)]*)\)$", rid)
        if ssubm and (not ssubm.group(1).isdigit()
                      or sched_letter == ssubm.group(1)):
            pfx, lab, sub = ssubm.group(1), ssubm.group(2), ssubm.group(3)
            sctx = "sch" if pfx == "S" else f"sch{pfx}"
            if cur is None or cur["label"] != lab or cur["ctx"] != sctx:
                cur = next((s for s in reversed(sections)
                            if s["label"] == lab and s["ctx"] == sctx), None)
                if cur is None:
                    cur = {"ctx": sctx, "label": lab, "subs": [], "paras": [],
                           "_early": True}
                    sections.append(cur)
            ctx = sctx
            if pfx != "S":
                sched_letter = pfx
            notes += _fill_subsection_row(cur, blocks, lang, sub, defs)
            continue
        if schm:
            if schm.group(1) == "S":
                if sched_letter is None and not ctx.startswith("sch"):
                    ctx = "sch"
            elif sched_letter != schm.group(1):
                # a section row of a new lettered schedule:
                # its prefix names the context, whether or not
                # the schedule's heading row was recognized
                sched_letter = schm.group(1)
                sched_parts = 0
                ctx = f"sch{sched_letter}"
            flush_orphan()
            slab = schm.group(2).replace("_", ".")
            # a schedule row whose id duplicates an earlier
            # article's id (CISG Article 50 prints in a row
            # id'd S_5, the same id as Article 5): the printed
            # heading carries the true number, split by a
            # space in the English column ("Article 5 0")
            h5b = next((b for b in blocks if b["tag"] == "h5"), None)
            if h5b is not None:
                hm = re.match(r"^\s*Article\s+([0-9][0-9 ]*?)\s*$",
                              h5b["text"])
                if hm:
                    hlab = hm.group(1).replace(" ", "")
                    if hlab and hlab != slab:
                        slab = hlab
            if not row_text:
                cur = next((s for s in sections
                            if s["label"] == slab and s["ctx"] == ctx),
                           None)
                if cur is not None:
                    notes += _count_notes(blocks)
                    continue
            cur = next((s for s in sections
                        if s["label"] == slab and s["ctx"] == ctx
                        and s.get("_early")), None)
            if cur is not None:
                cur.pop("_early")
            else:
                cur = {"ctx": ctx, "label": slab, "subs": [], "paras": []}
                sections.append(cur)
            _fill_section(cur, blocks, lang, defs,
                          lambda: notes)
            notes += _count_notes(blocks)
            continue
        # --- ranged section row (a repealed range printed as
        # one row, "4.4-4.20") ---
        rm = ROW_RANGE.match(rid)
        if rm:
            flush_orphan()
            parts = expand_label(f"{rm.group(1)}-{rm.group(2)}")
            labels = parts if parts else [canon_label(rid)]
            for i, lab in enumerate(labels):
                s = {"ctx": ctx, "label": lab, "subs": [], "paras": []}
                sections.append(s)
                if i == 0:
                    cur = s
            if cur is not None and labels:
                _fill_section(cur, blocks, lang, defs, lambda: notes)
                notes += _count_notes(blocks)
            continue
        # --- plain section row ---
        secm = ROW_SECTION.match(rid)
        if secm:
            firstp = next((b for b in blocks if b["tag"] == "p" and not b["note"]), None)
            heading = firstp["secnum"] if firstp is not None else ""
            if not heading and firstp is not None:
                hm = re.match(r"^\s*([\d.]+(?:\s*(?:to|à|et|and|-)\s*[\d.]+)?)\s+NOTE\b",
                              firstp["text"])
                heading = hm.group(1) if hm else ""
            combined_heading = bool(re.search(r"\b(?:to|à|et|and)\b|-", heading))
            if firstp is not None and combined_heading and (
                    any("sec_note" in b["classes"] for b in blocks)
                    or re.search(r"\bNOTE\b", firstp["text"])):
                # A NOTE row headed by a combined label ("131 to
                # 134"): block attribution runs before label
                # splitting, so no phantom sections are created
                # (MODEL T1, golden class 7).
                notes += _count_notes(blocks) + 1
                continue
            flush_orphan()
            lab = secm.group(1)
            if re.fullmatch(r"\d+(?:\.\d+)*", lab):
                last_sec_key = tuple(int(x) for x in lab.split("."))
            parts = expand_label(lab) or [canon_label(lab)]
            if not row_text:
                # an empty anchor row for an identity that
                # already exists (the source repeats a few,
                # e.g. two empty S_5 / "45" rows in reprinted
                # schedules): not a second section
                cur = next((s for s in sections
                            if s["label"] == parts[0] and s["ctx"] == ctx),
                           None)
                if cur is not None:
                    notes += _count_notes(blocks)
                    continue
            cur = next((s for s in sections
                        if s["label"] == parts[0] and s["ctx"] == ctx
                        and s.get("_early")), None)
            if cur is not None:
                cur.pop("_early")
            else:
                cur = {"ctx": ctx, "label": parts[0], "subs": [], "paras": []}
                sections.append(cur)
            for extra in parts[1:]:
                sections.append({"ctx": ctx, "label": extra,
                                 "subs": [], "paras": []})
            _fill_section(cur, blocks, lang, defs, lambda: notes)
            notes += _count_notes(blocks)
            continue
        # --- subsection row (id N(k)): belongs to section N ---
        subm = ROW_SUBSECTION.match(rid)
        if subm:
            lab, sub = subm.group(1), subm.group(2)
            if cur is None or cur["label"] != lab or cur["ctx"] != ctx:
                cur = next((s for s in reversed(sections)
                            if s["label"] == lab and s["ctx"] == ctx), None)
                if cur is None:
                    # a subsection row printed before its section
                    # row (The Elections Act prints 183(0.1)
                    # before 183): open the section here; the
                    # section row, when it comes, fills into this
                    # record instead of duplicating the identity
                    cur = {"ctx": ctx, "label": lab, "subs": [], "paras": [],
                           "_early": True}
                    sections.append(cur)
            notes += _fill_subsection_row(cur, blocks, lang, sub, defs)
            continue
        # --- no-id / other rows ---
        if not blocks:
            continue
        if ctx != "body":
            # an article of a reprinted instrument printed as a
            # plain paragraph row ("Article 1 The objects of
            # the present Convention are ..."), with no row id
            # and no secnum span: it opens a section of the
            # schedule context (MODEL T4)
            firstb = next((b for b in blocks if not b["note"]), None)
            am = ARTICLE_HEAD.match(firstb["text"]) if firstb else None
            if am and firstb["tag"] == "p":
                flush_orphan()
                # a reprint mixes id rows and Article-head
                # paragraphs for the same article: fill into
                # the existing record when there is one
                cur = next((s for s in sections
                            if s["label"] == am.group(1)
                            and s["ctx"] == ctx), None)
                if cur is None:
                    cur = {"ctx": ctx, "label": am.group(1), "subs": [],
                           "paras": []}
                    sections.append(cur)
                cur["paras"].append((firstb["text"], ""))
                notes += _count_notes(blocks)
                continue
        if sched_letter is not None:
            pm = PART_HEAD[lang].match(row_text)
            if pm and any(b["tag"] in ("h2", "h3", "h4") for b in blocks):
                flush_orphan()
                sched_parts += 1
                ctx = f"sch{sched_letter}-p{pm.group(1)}"
                cur = None
                notes += _count_notes(blocks)
                continue
            stm = STD_HEAD[lang].match(row_text)
            if stm and any(b["tag"] in ("h2", "h3", "h4") for b in blocks):
                # a schedule divided into Standards (the
                # practical nursing regulation's Schedule A):
                # numbering restarts inside each Standard,
                # as inside a schedule part
                flush_orphan()
                sched_parts += 1
                ctx = f"sch{sched_letter}-p{_roman(stm.group(1))}"
                cur = None
                notes += _count_notes(blocks)
                continue
        heads = all(b["tag"] in ("h2", "h6") or
                    any(c.startswith(("centred", "center")) for c in b["classes"])
                    for b in blocks if not b["note"])
        if heads and row_text:
            # centred division heading: no numbering effect,
            # no operative text (MODEL B3)
            notes += _count_notes(blocks)
            continue
        for b in blocks:
            if b["note"]:
                notes += 1
                continue
            if b["tag"] in ("h2", "h5", "h6"):
                continue
            if re.match(r"^\s*NOTE\b", b["text"]):
                notes += 1
                continue
            if cur is not None and cur["ctx"] == ctx:
                cur["paras"].append((b["text"], b["clause"]))
            elif ctx != "body":
                orphan_buf.append(b["text"])
            elif not sections:
                pending.append(b["text"])
            elif cur is not None:
                cur["paras"].append((b["text"], b["clause"]))
    flush_orphan()
    units = []
    if pending:
        units.append(("frontmatter", [(t, "") for t in pending]))
    for s in sections:
        if s["paras"]:
            units.append((f"{s['ctx']}:{s['label']}", s["paras"]))
    for c, t in orphans:
        units.append((c, [(t, "")]))
    out_sections = [{"ctx": s["ctx"], "label": s["label"],
                     "subs": s["subs"]} for s in sections]
    for n in _detect_rule_items(sections):
        out_sections.append({"ctx": "rules", "label": str(n),
                             "subs": [], "rule": True})
    return {"sections": out_sections,
            "defs": defs, "units": units,
            "tableUnits": table_units, "notesExcluded": notes}

_RULE_LEAD = re.compile(
    r"(?:following|suivantes|énumérées|enumerated)[^.]{0,80}"
    r"\b(?:rules?|règles?)\b|\b(?:rules?|règles?)\b[^.]{0,40}:"
    r"|\b(?:rules?|règles?)\b[^.]{0,40}?"
    r"(?:énumérées|suivantes|enumerated|following)\b",
    re.I)

def _detect_rule_items(sections):
    """Numbered rule lists printed inside a section (MODEL
    R12): a section whose own lead-in names rules ("the
    following rules:", "les règles énumérées ci-dessous :")
    and whose paragraphs then run "1. ...", "2. ...", or
    print «Rule N» / run-in "Rule N" heads. The items are
    provisions of the instrument, cited elsewhere as
    "rule N"; they are indexed under the context "rules".
    Detection is narrow on purpose: a run of at least three
    items numbered from 1, inside a body section that names
    rules in a lead-in or prints rule heads."""
    items = set()
    if sum(1 for s in sections
           if re.fullmatch(r"\d+\.\d{2}", s["label"])) >= 10:
        # a rule-code instrument (the Court of King's Bench
        # Rules): its own provisions are the rules; a numbered
        # list inside one of them is not a second rule index
        return []
    for s in sections:
        if s["ctx"] != "body" or not s["paras"]:
            continue
        texts = [t for t, _ in s["paras"]]
        gated = any(_RULE_LEAD.search(t) for t in texts)
        seq = []
        heads = []

        def flush(nums):
            if len(nums) < 3:
                return
            expect = 1
            for n in nums:
                if n == expect:
                    items.add(n)
                    expect += 1
                elif n == expect - 1:
                    continue        # the same item printed twice
                else:
                    break

        for t in texts:
            m = re.match(r"^«\s*(?:Rule|Règle)\s+(\d+)\s*»\s*$", t) \
                or re.match(r"^(?:Rule|Règle)\s+(\d+)"
                            r"(?=[A-Z][a-z]|\s+[A-Z][a-z])", t)
            if m:
                # a printed rule head: the rule's content
                # paragraphs follow it, so heads accumulate
                # across the whole section
                heads.append(int(m.group(1)))
                continue
            # numbered items accumulate across the section:
            # clause paragraphs inside one item do not break
            # the list
            m = re.match(r"^\s*(\d{1,2})[.)](?:\s+|(?=[A-ZÀ-Þ]))", t)
            if m and gated:
                seq.append(int(m.group(1)))
        flush(seq)
        flush(heads)
    return sorted(items)

def _count_notes(blocks):
    return sum(1 for b in blocks if b["note"])

def _fill_section(cur, blocks, lang, defs, _unused):
    """Fill a section-start row's paragraphs into subs/paras.
    A repealed row keeps the label and gets no subdivisions
    and no text (MODEL B5)."""
    texts = [b for b in blocks if not b["note"] and b["tag"] == "p"]
    joined = " ".join(b["text"] for b in texts)
    if REPEALED[lang].match(joined) or re.match(r"^\s*(?:\d+(?:\.\d+)*\s+)?NOTE\b", joined):
        return
    for i, b in enumerate(texts):
        _add_para(cur, b, lang, defs, first=(i == 0))

def _fill_subsection_row(cur, blocks, lang, sub, defs):
    texts = [b for b in blocks if not b["note"] and b["tag"] == "p"]
    joined = " ".join(b["text"] for b in texts)
    notes = _count_notes(blocks)
    if REPEALED[lang].match(joined) or re.match(r"^\s*(?:\d+(?:\.\d+)*\s+)?NOTE\b", joined):
        return notes
    added = False
    for i, b in enumerate(texts):
        if i == 0:
            # the row's first paragraph is the subsection itself,
            # unless it carries its own clause marker
            if not b["clause"]:
                cur["subs"].append(f"ss:({sub})")
                cur["paras"].append((b["text"], ""))
                added = True
                continue
        _add_para(cur, b, lang, defs, first=False)
    return notes

def _add_para(cur, b, lang, defs, first):
    text = b["text"]
    if not text and not b["clause"]:
        return
    classes = b["classes"]
    if any(c.startswith("def") for c in classes):
        rx = DEF_TERM_EN if lang == "en" else DEF_TERM_FR
        src = b["bold"] if (lang == "en" and b["bold"]) else text
        m = rx.match(src.strip())
        term = ""
        if m:
            term = " ".join(m.group(1).split()).strip(" ,;«»\"“”")
        cur["subs"].append(f"def:{term}")
        if term and term not in defs:
            defs.append(term)
        cur["paras"].append((text, ""))
        return
    if b["clause"]:
        kind = sub_kind(b["clause"], classes)
        inner = b["clause"].strip().strip("()").strip()
        cur["subs"].append(f"{kind}:({inner})")
        cur["paras"].append((text, b["clause"]))
        return
    if first and b["secnum"]:
        m = re.search(r"\(([^)]*)\)", b["secnum"])
        if m:
            cur["subs"].append(f"ss:({m.group(1)})")
        cur["paras"].append((text, ""))
        return
    ind = next((c for c in classes if re.fullmatch(r"ind\d", c)), "")
    if ind == "ind1":
        cur["subs"].append("p:")
    elif ind == "ind2":
        cur["subs"].append("cl:")
    elif ind == "ind3":
        cur["subs"].append("ssc:")
    elif not first:
        cur["subs"].append("cont:")
    cur["paras"].append((text, ""))

# ---------------- name index ----------------

STOP = {"the", "of", "de", "la", "le", "les", "des", "du", "act", "loi",
        "code", "manitoba", "sur", "and", "et"}

def norm_name(s):
    s = s.replace("’", "'").lower()
    s = re.sub(r"[^a-zà-ÿ0-9' ]", " ", s)
    return " ".join(s.split())

def name_variants(nm):
    """Yield (kind, key) pairs for one instrument name: an exact
    normalized key, a no-leading-The key, and a stopword-free
    token-set key. Mirrors the Ontario index."""
    base = norm_name(strip_chapter_suffix(deinvert(nm)))
    out = [("exact", base)]
    stripped = re.sub(r"^(the|la|le)\s+", "", base)
    if stripped != base:
        out.append(("exact", stripped))
    toks = frozenset(w for w in base.split() if w not in STOP)
    if len(toks) >= 1:
        out.append(("tokens", toks))
    return out

def resolve_name(name_index, raw):
    """Resolve a cited name against the index: exact normalized
    match first, then the stopword-free token set, with
    colliding token keys dropped at index build time. Returns
    the target entry (chapter or number) or None."""
    base = norm_name(raw)
    for key in (base, re.sub(r"^(the|la|le)\s+", "", base)):
        if key in name_index["exact"]:
            return name_index["exact"][key]
    toks = frozenset(w for w in base.split() if w not in STOP)
    if toks in name_index["tokens"]:
        return name_index["tokens"][toks]
    return None

def build_name_index(entries):
    """entries: list of (target, [names]). Only Acts are
    registered as name targets (Ontario R5, same reason:
    registering a regulation's enabling-Act name under the
    regulation poisons the index)."""
    exact, tok_seen = {}, {}
    for target, names in entries:
        for nm in names:
            if not nm:
                continue
            for kind, key in name_variants(nm):
                if kind == "exact":
                    exact.setdefault(key, target)
                else:
                    if key in tok_seen and tok_seen[key] != target:
                        tok_seen[key] = None
                    else:
                        tok_seen.setdefault(key, target)
    return {"exact": exact,
            "tokens": {k: v for k, v in tok_seen.items() if v}}

# ---------------- reference extraction ----------------

NUM = r"\d+(?:\.\d+)*(?:[A-Z](?![a-z]))?"
PROV = rf"(?:{NUM})(?:\s*\(\s*(?:\d+(?:\.\d+)?|[a-z]+|[ivxlcdm]+)\s*\))*"
KW_EN = r"(?:sections?|subsections?|paragraphs?|subparagraphs?|clauses?|subclauses?|articles?|rules?|subrules?)"
KW_FR = r"(?:articles?|paragraphes?|alinéas?|sous-alinéas?|sous-paragraphes?|dispositions?|règles?)"
LIST_SEP = r"(?:\s*,\s*|\s*;\s*|\s+and\s+|\s+or\s+|\s+et\s+|\s+ou\s+|\s+ainsi\s+que\s+|\s+to\s+|\s+à\s+|\s*-\s*)"
# a list item: a provision number with its designators, or a
# bracketed designator alone continuing the previous item
# ("subsection 67(2) or (3)"). A list may repeat its keyword
# before later items ("sections 56 to 66, sections 69 to 77,
# section 90, clauses 91(1)(e) and (f)"). Manitoba's French
# text prints a subdivision designator without its opening
# parenthesis ("alinéa 4(1)d)", "alinéas 3(30.1)a) et
# 3(31)b)", "3(1)w.1)(iii)"), so an item is a number followed
# by any mix of bracketed and bare designators, and a bare
# designator alone ("ou e)", "et l)") continues the list.
_ITEM = rf"(?:{NUM}(?:\s*\(\s*(?:\d+(?:\.\d+)?|[a-z]+|[ivxlcdm]+)\s*\)|\s*[a-z]+(?:\.\d+)?\)){{0,4}}" \
        rf"|\(\s*(?:\d+(?:\.\d+)?|[a-z]+|[ivxlcdm]+)\s*\)|[a-z]+(?:\.\d+)?\))"
# a repeated keyword in a French list often carries its
# article with it ("ou au sous-alinéa 3(1)hh)(i)", "et les
# articles 4 à 8", "et l'alinéa 23(1)b)", "ou du paragraphe
# 19(1)"): the article is part of the item's prefix, not a
# break in the list
_ARTPFX = r"(?:(?:au|aux|du|des|les)\s+|(?:de\s+la|de\s+l['’]|à\s+la|à\s+l['’]|l['’])\s*)?"
LISTPAT = rf"(?:(?:{_ARTPFX}(?:{KW_EN}|{KW_FR}))\s+)?{_ITEM}" \
          rf"(?:{LIST_SEP}(?:(?:{_ARTPFX}(?:{KW_EN}|{KW_FR}))\s+)?{_ITEM})*"
# Trailing subdivision designators after a cited list, before
# the connector: "clause 16(1)(c) of ...", FR "alinéa 16(1)c)
# de la ..." (Manitoba prints the letter designator with and
# without its own parentheses).
DESIG = r"(?:\s*\(\s*(?:\d+(?:\.\d+)?|[a-z]+|[ivxlcdm]+)\s*\)|\s*[a-z]\))*"

def _label_key(lab):
    parts = lab.split(".")
    if all(x.isdigit() for x in parts):
        return tuple(int(x) for x in parts)
    return None

def list_numbers(span, labels=None):
    """Split a citation list span into provision numbers:
    ranges expand via expand_label, bracketed subsection
    designators are dropped (the reference is to the section),
    and each list item contributes its leading number. A range
    whose endpoints cross a dotted prefix boundary ("118 to
    119.1") cannot be enumerated arithmetically: when the
    target instrument's section labels are known (labels),
    the range expands to the labels in the interval, in
    document order (golden class 6: 118, 118.1, 119, 119.1)."""
    span = span.strip()
    if re.search(r"\d+-\d+F\d+", span):
        # a form number ("41-101F4") is not a provision list
        return []
    # repeated keywords inside a list ("sections 56 to 66,
    # sections 69 to 77") carry no numbers
    span = re.sub(rf"\b(?:{KW_EN}|{KW_FR})\b", " ", span, flags=re.I)
    out = []
    def _range(m):
        parts = expand_label(f"{m.group(1)}-{m.group(2)}")
        if not parts and labels:
            ka, kb = _label_key(m.group(1)), _label_key(m.group(2))
            if ka is not None and kb is not None:
                parts = [l for l in labels
                         if (k := _label_key(l)) is not None and ka <= k <= kb]
        if parts:
            out.extend(parts)
            return " "
        out.append(m.group(1))
        out.append(m.group(2))
        return " "
    span2 = re.sub(rf"({NUM})\s*(?:to|à|-)\s*({NUM})", _range, span)
    # bracketed designators are subdivisions of the cited
    # provision, not provisions themselves: "subsection 3(1)"
    # cites section 3, not sections 3 and 1
    span2 = re.sub(r"\(\d+(?:\.\d+)?\)", " ", span2)
    # French bare designators carry digits of their own
    # ("3(1)r.1)", "3(1)w.1)(iii)"): the letter part marks
    # them as designators of the cited provision, not as
    # provisions themselves
    span2 = re.sub(r"[a-z]+\.\d+\)", " ", span2)
    for tok in re.findall(rf"{NUM}", span2):
        if tok not in out:
            out.append(tok)
    return out

# Patterns, applied per paragraph in pass order. Each finder
# returns (start, end, kind, target-or-name, extra) records and
# claims its span so later passes do not re-read it.
NAMED_ACT = rf"(?:Act|Code|Charter|Act,|Code,)"
DOC_WORDS = r"(?:Code|Standard|Standards|Rules|Manual|Guidelines|Directive|By-law|Bylaw)"

def _ctx(text, a, b):
    return text[max(0, a - 90):b + 40]

class Extractor:
    def __init__(self, rec, lang, name_index):
        self.lang = lang
        self.isreg = rec["_isreg"]
        self.enabling = rec.get("_enabling") or ""     # chapter of enabling Act
        self.enabling_name = rec.get("_enablingName") or ""
        self.index = name_index
        self.defined = {k: v for k, v in
                        (rec.get("_definedNames") or {}).items()
                        if len(k.strip()) >= 2}  # term(lower) -> (mode, value)
        self.labels = [s["label"] for s in rec["sections"]]
        self.sections_list = rec["sections"]
        self.rule_labels = {s["label"] for s in rec["sections"]
                            if s["ctx"] == "rules"}
        self.body_pairs = {(s["ctx"], s["label"]) for s in rec["sections"]
                           if s["ctx"] != "rules"}
        self.body_labels = {l for _, l in self.body_pairs}
        self.enabling_labels = rec.get("_enablingLabels") or []
        self.internal, self.external, self.defrefs = [], [], []
        self.cites = []
        self.governor = None   # (mode, value) from a lead-in
        self.topic_gov = None  # (mode, value): the instrument a
        # section's first explicit citation names; governs later
        # bare items of the section that are not the citing
        # instrument's own provisions (weak governance)
        self.prev_texts = []   # paragraphs already seen in this
        # section (anaphora antecedents)
        self.instr_section = False  # this section is an
        # amendment-instruction section of a schedule
        self._last_claim_dn = None  # dn of the latest explicit
        # claim in the current paragraph

    # -- recording --
    def claim_ext(self, site, text, a, b, nums, name, mode="name"):
        """mode: name (resolve against index), chapter (value is
        a chapter code), regnum (value is a regulation number),
        doc (cited document: external under the name as written,
        class citedDoc)."""
        self._last_claim_dn = (mode, name)
        for num in nums:
            if mode == "chapter":
                target, nm = name, name
            elif mode == "regnum":
                target, nm = name, name
            elif mode == "doc":
                target, nm = name, name
            else:
                target = resolve_name(self.index, name)
                nm = name
                if target is None:
                    target = " ".join(name.split())
            self.external.append([site, target])
            self.cites.append({"site": site, "kind": "external",
                               "target": num, "name": nm,
                               "resolved": target if mode in
                               ("chapter", "regnum", "doc") or
                               (mode == "name" and
                                resolve_name(self.index, name)) else None,
                               "class": "citedDoc" if mode == "doc" else "instrument",
                               "context": _ctx(text, a, b)})

    def claim_int(self, site, text, a, b, nums):
        for num in nums:
            self.internal.append([site, num])
            self.cites.append({"site": site, "kind": "internal",
                               "target": num, "name": "",
                               "resolved": None, "class": "instrument",
                               "context": _ctx(text, a, b)})

    def claim_act(self, site, text, a, b, nums):
        """'of the Act' family: in a regulation, the enabling
        Act (MODEL R4); in an Act, the Act itself (internal)."""
        self._last_claim_dn = ("act", "")
        if self.isreg:
            dn = self.defined.get("act") or self.defined.get("loi")
            if dn:
                self._defined(site, text, a, b, nums, dn)
            elif self.enabling:
                for num in nums:
                    self.external.append([site, self.enabling])
                    self.cites.append({"site": site, "kind": "external",
                                       "target": num, "name": self.enabling_name or "the Act",
                                       "resolved": self.enabling,
                                       "class": "instrument",
                                       "context": _ctx(text, a, b)})
            else:
                for num in nums:
                    self.external.append([site, "the Act" if self.lang == "en" else "la Loi"])
                    self.cites.append({"site": site, "kind": "external",
                                       "target": num,
                                       "name": "the Act" if self.lang == "en" else "la Loi",
                                       "resolved": None, "class": "instrument",
                                       "context": _ctx(text, a, b)})
        else:
            self.claim_int(site, text, a, b, nums)

    def _defined(self, site, text, a, b, nums, dn):
        mode, value = dn
        prev_dn = self._last_claim_dn
        if mode != "self":
            self._last_claim_dn = dn
        if mode == "self":
            self.claim_int(site, text, a, b, nums)
        elif mode == "act":
            # a defined name for the Act family itself (a term
            # defined as a range of the Act's provisions,
            # MODEL R10): the Act family decides the target.
            # The claim does not become the paragraph's strong
            # governor: a definition paragraph that cites the
            # Division ("clause 104(3)(c) of the Prompt
            # Payment Division ... set out in subsection
            # 6(1)") goes on to cite the regulation's own
            # provisions in the same sentence, and strong
            # governance would sweep those in.
            self.claim_act(site, text, a, b, nums)
            self._last_claim_dn = prev_dn
        elif mode == "rawname":
            # a name that must not resolve through the Manitoba
            # index (a federal instrument marked "(Canada)"):
            # external under the name as written
            for num in nums:
                self.external.append([site, value])
                self.cites.append({"site": site, "kind": "external",
                                   "target": num, "name": value,
                                   "resolved": None, "class": "instrument",
                                   "context": _ctx(text, a, b)})
        else:
            self.claim_ext(site, text, a, b, nums, value, mode=mode)

    # -- main loop --
    def run(self, units):
        for site, paras in units:
            self.governor = None
            self.topic_gov = None
            self.prev_texts = []
            self.instr_section = False
            for text, marker in paras:
                self.paragraph(site, text, marker)
                self.prev_texts.append(text)
        return self.internal, self.external, self.defrefs, self.cites

    def paragraph(self, site, text, marker):
        if not text:
            return
        # a paragraph that is only a rule heading ("RULE 48
        # COMMENCEMENT OF PROCEEDINGS", "RULE 61 (Reserved)")
        # is a heading, not host text: no extraction runs on
        # it (the Court of King's Bench Rules print each
        # rule's heading as a paragraph in its first row)
        if re.fullmatch(r"(?:RULE|RÈGLE)\s+\d+(?:\.\d+)?\s*"
                        r"(?:\([^)]*\)|[A-ZÀ-Þ][A-ZÀ-Þ /'’\-—–&]*)",
                        text.strip()):
            return
        lang = self.lang
        self._last_claim_dn = None
        claimed = []

        def free(a, b):
            return all(b <= x or a >= y for x, y in claimed)

        def add(records):
            for a, b, fn in records:
                if free(a, b):
                    claimed.append((a, b))
                    fn()

        KW = KW_EN if lang == "en" else KW_FR
        # ---- definition references ----
        if lang == "en":
            for m in re.finditer(r"(?:the\s+)?definition of\s+[“\"]([^”\"]{1,140})[”\"]", text):
                a, b = m.start(), m.end()
                if free(a, b):
                    claimed.append((a, b))
                    term = " ".join(m.group(1).split())
                    self.defrefs.append([site, term])
                    self.cites.append({"site": site, "kind": "defref",
                                       "target": term, "name": "",
                                       "resolved": None, "class": "instrument",
                                       "context": _ctx(text, a, b)})
        else:
            for m in re.finditer(r"(?:la\s+)?définition\s+d[e']\s*[«\"]([^»\"]{1,140})[»\"]", text):
                a, b = m.start(), m.end()
                if free(a, b):
                    claimed.append((a, b))
                    term = " ".join(m.group(1).split())
                    self.defrefs.append([site, term])
                    self.cites.append({"site": site, "kind": "defref",
                                       "target": term, "name": "",
                                       "resolved": None, "class": "instrument",
                                       "context": _ctx(text, a, b)})

        # ---- a defined name that a paragraph is about governs
        # the paragraph's bare and anaphoric citations (MODEL
        # R10): Manitoba's Income Tax Act drafts whole
        # paragraphs about the federal Act it defines ("...
        # deducted under section 118.06 (volunteer firefighter
        # tax credit) or section 118.07 (...) of the federal
        # Act ... under that Act"), and the bare items in such
        # a paragraph are the defined instrument's provisions.
        # A term that names the federal instrument ("federal
        # Act", "loi fédérale") routes as written, never
        # through the Manitoba index. Computed before every
        # other pass so the Act-family pass can defer to it. ----
        para_gov = None
        para_gov_upto = None
        para_gov_from = None
        for term, dn in self.defined.items():
            if term in ("act", "loi", "this act"):
                continue
            if re.search(rf"(?:of the|under the|de la|du|en vertu de la|"
                         rf"en vertu du|sous le régime de la)\s+"
                         rf"{re.escape(term)}\b", text, re.I):
                if ("federal" in term or "fédéral" in term) and dn[0] == "name":
                    para_gov = ("rawname", dn[1])
                else:
                    para_gov = dn
                break
        if para_gov is None:
            # a trailing «name» anywhere in the paragraph
            # governs the bare items that precede it, including
            # an enumeration that repeats its keywords ("Les
            # articles 118, 128 et 236, le paragraphe 239(3),
            # l'article 248, ... de la «Loi sur les
            # assurances»"), which no single list span covers
            tm = None
            for tm in re.finditer(
                    rf"(?:of the|de la|de l['’]|du|des|de)\s+"
                    rf"«([^»]{{3,140}})»", text):
                pass
            if tm is not None:
                tname = " ".join(tm.group(1).split()).strip(" .;,«»")
                if self._is_doc(tname):
                    para_gov = ("doc", tname)
                else:
                    para_gov = ("name", tname)
                para_gov_upto = tm.end()
                # the trailing name governs only the list it
                # trails: chain the bare matches before it
                # backwards across list-like gaps (separators,
                # conjunctions, a repeated keyword, a
                # parenthetical). An item separated from the
                # name by a full clause belongs to another
                # sentence part and is not governed (audit
                # finding 8: the host's own list inside a
                # paragraph that ends "... under section 26 of
                # the «Chicken Broiler Quota Order»")
                spans = [mm for mm in re.finditer(
                    rf"\b{KW}\s+({LISTPAT})", text[:tm.start()], re.I)]
                if spans:
                    start = spans[-1].start()
                    for prev, nxt in zip(reversed(spans[:-1]),
                                         reversed(spans[1:])):
                        gap = text[prev.end():nxt.start()]
                        if re.fullmatch(
                                rf"[\s,;:]*?(?:(?:and|or|et|ou)\s+)?"
                                rf"(?:{KW}\s+)?(?:\([^)]*\)\s*)?",
                                gap, re.I):
                            start = prev.start()
                        else:
                            break
                    para_gov_from = start

        # ---- named-instrument citations (italic «Name») ----
        # trailing name: KW LIST of the «Name» / de la «Name»
        pat_trail = re.compile(
            rf"\b{KW}\s+({LISTPAT}){DESIG}(?:\s*\([^)]*\))?\s*(?:of\s+the|of|under|de\s+la|de\s+l['’]|du|des|de)\s*"
            rf"«([^»]{{3,140}})»", re.I)
        for m in pat_trail.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            name = " ".join(m.group(2).split()).strip(" .;,«»")
            if free(a, b) and nums:
                claimed.append((a, b))
                dn = self.defined.get(name.strip().lower())
                if dn is not None and " " not in name.strip():
                    # an italic defined term: "article 36 de la
                    # «Loi»" is the defined name, not a name as
                    # written (MODEL R10)
                    self._defined(site, text, a, b, nums, dn)
                elif name.strip().lower() in ("loi", "act"):
                    # a bare italic «Loi» / «Act» with no
                    # definition in this instrument follows the
                    # Act family (MODEL R4): the enabling Act
                    # in a regulation, the Act itself in an Act
                    self.claim_act(site, text, a, b, nums)
                elif self._is_doc(name):
                    self.claim_ext(site, text, a, b, nums, name, mode="doc")
                else:
                    self.claim_ext(site, text, a, b, nums, name)
        # leading name: «Name», KW LIST / «Name» KW LIST
        pat_lead = re.compile(
            rf"«([^»]{{3,140}})»\s*,?\s+(?:(?:section|article|sections|articles)\s+)?"
            rf"(?={KW}\s+{LISTPAT})", re.I)
        # (the leading-name list form is handled by the governor
        # pass below; see _lead_in)

        # ---- chapter citations: KW LIST ... C.C.S.M. c. X ----
        pat_chap = re.compile(
            rf"\b{KW}\s+({LISTPAT})\s+of\s+the\s+[^«.]{{0,80}}?"
            rf"C\.C\.S\.M\.\s*c\.\s*([A-Z]\d+(?:\.\d+)?)", re.I)
        pat_chap_fr = re.compile(
            rf"\b{KW}\s+({LISTPAT})\s+d[eau]\s+[^«.]{{0,80}}?"
            rf"(?:c\.\s*([A-Z]\d+(?:\.\d+)?)\s+de la C\.P\.L\.M\.|C\.P\.L\.M\.\s*c\.\s*([A-Z]\d+(?:\.\d+)?))", re.I)
        for pat in (pat_chap, pat_chap_fr):
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1))
                chap = m.group(2) or (m.group(3) if m.lastindex and m.lastindex >= 3 else None)
                if free(a, b) and nums and chap:
                    claimed.append((a, b))
                    self.claim_ext(site, text, a, b, nums, chap, mode="chapter")

        # ---- regulation-by-number citations ----
        reg_pats = [
            re.compile(rf"\b{KW}\s+({LISTPAT})\s+(?:of|under|de|du|des)\s+"
                       rf"(?:the\s+)?(?:Manitoba Regulation|M\.R\.)\s*(\d+\s?/\s?\d+)", re.I),
            re.compile(rf"\b{KW}\s+({LISTPAT})\s+(?:du|de la|des)\s+"
                       rf"(?:règlement du Manitoba|R\.M\.)\s*(\d+\s?/\s?\d+)", re.I),
            re.compile(rf"(?:in|under|sous|dans)\s+(?:the\s+)?(?:Manitoba Regulation|M\.R\.|"
                       rf"règlement du Manitoba|R\.M\.)\s*(\d+\s?/\s?\d+)\s*,?\s*"
                       rf"{KW}\s+({LISTPAT})", re.I),
        ]
        for pat in reg_pats:
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                if m.lastindex == 2 and pat is reg_pats[2]:
                    numreg, nums = m.group(1), list_numbers(m.group(2))
                else:
                    nums, numreg = list_numbers(m.group(1)), m.group(2)
                numreg = numreg.replace(" ", "")
                if free(a, b) and nums:
                    claimed.append((a, b))
                    self.claim_ext(site, text, a, b, nums, numreg, mode="regnum")

        # ---- defined names in « »: KW LIST of the «term» where
        # term is a defined name was covered by pat_trail; route
        # it here when the name is a defined name of this
        # instrument (checked again: pat_trail already claimed;
        # defined-name routing happens in _defined via the
        # governor and Act patterns below) ----

        # ---- unmarked trailing names: "sections 88, 89 and 93
        # of The Manitoba Evidence Act" (the name prints in
        # italics in the HTML for most Acts, but the pattern
        # also fires when it does not) ----
        unmarked = [
            re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}(?:\s*\([^)]*\))?\s+of\s+the\s+"
                       rf"([A-Z][A-Za-zÀ-ÿ'’\- ]{{2,70}}?(?:Act|Code|Charter|Regulation|Order))\b", re.I),
            re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}(?:\s*\([^)]*\))?\s+de\s+la\s+"
                       rf"(Loi\s+(?:sur|de|d['’])\s+[^.;,]{{2,70}})"),
            re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}(?:\s*\([^)]*\))?\s+du\s+"
                       rf"(Code\s+[^.;,]{{2,60}})"),
        ]
        for pat in unmarked:
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1))
                name = " ".join(m.group(2).split())
                if free(a, b) and nums:
                    claimed.append((a, b))
                    self.claim_ext(site, text, a, b, nums, name)

        # ---- defined names cited in plain text: "section N of
        # the Convention", "article N de la Convention" ----
        for term, dn in self.defined.items():
            if term in ("act", "loi", "this act"):
                continue
            pat = re.compile(
                rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:of\s+the|de\s+la|de\s+l['’]|du)\s+"
                rf"{re.escape(term)}\b", re.I)
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1), labels=self.labels)
                if free(a, b) and nums:
                    claimed.append((a, b))
                    self._defined(site, text, a, b, nums, dn)
        conv_pat = re.compile(
            rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:of\s+the|de\s+la)\s+Convention\b", re.I)
        for m in conv_pat.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            if free(a, b) and nums and "convention" not in self.defined:
                claimed.append((a, b))
                nm = "the Convention" if lang == "en" else "la Convention"
                self.claim_ext(site, text, a, b, nums, nm, mode="doc")

        # ---- court rules cited by rule number (MODEL R11):
        # the italic form first ("rule 70.31 of the «Court of
        # King's Bench Rules»"), then the unmarked form ----
        rule_ital = re.compile(
            rf"\b(?:rule|règle)\s+({PROV})\s+(?:of\s+the|des|de\s+la|de)\s+"
            rf"«([^»]{{3,140}})»")
        for m in rule_ital.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            name = " ".join(m.group(2).split())
            if free(a, b) and nums:
                claimed.append((a, b))
                self.claim_ext(site, text, a, b, nums, name, mode="doc")
        rule_pat = re.compile(
            rf"\b(?:rule|règle)\s+({PROV})\s+(?:of\s+the|des|de\s+la)\s+"
            rf"([A-ZÀ-Þ][^.;,]{{3,80}}?(?:Rules|Règles))\b")
        for m in rule_pat.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            name = " ".join(m.group(2).split())
            if free(a, b) and nums:
                claimed.append((a, b))
                self.claim_ext(site, text, a, b, nums, name, mode="doc")

        # ---- 'of this regulation' / 'du présent règlement' ----
        self_pat = re.compile(
            rf"\b{KW}\s+({LISTPAT})\s+(?:of\s+this\s+regulation|"
            rf"du\s+présent\s+règlement|de\s+la\s+présente\s+loi)\b", re.I) \
            if lang == "en" else re.compile(
            rf"\b{KW}\s+({LISTPAT})\s+(?:du\s+présent\s+règlement|"
            rf"de\s+la\s+présente\s+loi)\b", re.I)
        for m in self_pat.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1), labels=self.labels)
            if free(a, b) and nums:
                claimed.append((a, b))
                self.claim_int(site, text, a, b, nums)

        # ---- 'of the Act' / 'de la Loi' family ----
        if lang == "en":
            act_pats = [
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+of\s+this\s+Act\b", re.I), "self"),
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+of\s+the\s+Act\b", re.I), "act"),
            ]
        else:
            act_pats = [
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+de\s+la\s+présente\s+loi\b", re.I), "self"),
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+de\s+la\s+Loi\b", re.I), "act"),
            ]
        for pat, which in act_pats:
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1), labels=(
                    self.enabling_labels if self.isreg else self.labels))
                if free(a, b) and nums:
                    claimed.append((a, b))
                    if which == "self":
                        if self.isreg:
                            # "this Act" inside a regulation names
                            # the enabling Act where the regulation
                            # defines "Act" so; otherwise internal
                            # is wrong, so treat as the Act family.
                            self.claim_act(site, text, a, b, nums)
                        else:
                            self.claim_int(site, text, a, b, nums)
                    elif para_gov is not None and (
                            para_gov_upto is None or b <= para_gov_upto):
                        # "of the Act" in a paragraph about a
                        # defined instrument (the federal Act in
                        # the Income Tax Act) names that
                        # instrument, not the Act family
                        self._defined(site, text, a, b, nums, para_gov)
                    else:
                        self.claim_act(site, text, a, b, nums)

        # ---- federal instruments named in plain words: "of
        # the federal regulations", "de la loi fédérale" ----
        fed_pats = [
            (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:of|under)\s+the\s+"
                        rf"federal\s+(Act|regulations?|Regulation)\b", re.I), "en"),
            (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:de\s+la|en\s+vertu\s+de\s+la)\s*"
                        rf"«?»?\s*(loi\s+fédérale)\b", re.I), "fr"),
            (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:des|en\s+vertu\s+des|de)\s*"
                        rf"«?»?\s*(règlements?\s+fédéraux?)\b", re.I), "fr"),
        ]
        for pat, pl in fed_pats:
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1))
                if free(a, b) and nums:
                    claimed.append((a, b))
                    if pl == "en":
                        nm = "the federal regulations" \
                            if m.group(2).lower().startswith("reg") \
                            else "the federal Act"
                    else:
                        nm = " ".join(m.group(2).split())
                    self._defined(site, text, a, b, nums, ("rawname", nm))

        # ---- 'of that Act' / 'de cette loi' anaphora (audit
        # finding 7): "that Act" is never the citing instrument;
        # it is the instrument named most recently in this
        # section. With no antecedent in the section, a
        # regulation reads it as the Act family; an Act records
        # it under the words as written, unresolved. 'of that
        # regulation' / 'de ce règlement' with no antecedent
        # keeps the bare reading (the citing instrument). ----
        if lang == "en":
            that_pats = [
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+of\s+that\s+Act\b", re.I), "act"),
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+of\s+that\s+regulation\b", re.I), "reg"),
            ]
        else:
            that_pats = [
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+de\s+cette\s+loi\b", re.I), "act"),
                (re.compile(rf"\b{KW}\s+({LISTPAT}){DESIG}\s+de\s+ce\s+règlement\b", re.I), "reg"),
            ]
        for pat, kind in that_pats:
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1), labels=(
                    self.enabling_labels if self.isreg else self.labels))
                if not free(a, b) or not nums:
                    continue
                dn = self._antecedent(text, a, kind)
                if dn is not None:
                    claimed.append((a, b))
                    self._defined(site, text, a, b, nums, dn)
                elif kind == "act":
                    claimed.append((a, b))
                    if self.isreg:
                        self.claim_act(site, text, a, b, nums)
                    else:
                        nm = "that Act" if lang == "en" else "cette loi"
                        self.claim_ext(site, text, a, b, nums, nm, mode="name")

        # ---- generic short names (MODEL R10) ----
        short = []
        if lang == "en":
            short = [(r"of\s+the\s+Code\b", "the Code"),
                     (r"of\s+the\s+former\s+Act\b", "the former Act"),
                     (r"of\s+the\s+old\s+Act\b", "the old Act"),
                     (r"of\s+the\s+General\s+Regulation\b", "the General Regulation")]
        else:
            short = [(r"du\s+Code\b", "du Code"),
                     (r"de\s+l['’]ancienne\s+loi\b", "l'ancienne loi"),
                     (r"du\s+règlement\s+général\b", "le règlement général")]
        for spat, nm in short:
            pat = re.compile(rf"\b{KW}\s+({LISTPAT})\s+{spat}", re.I)
            for m in pat.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(1))
                if free(a, b) and nums:
                    claimed.append((a, b))
                    mode = "doc" if "Code" in nm or "code" in nm else "name"
                    self.claim_ext(site, text, a, b, nums, nm, mode=mode)

        # ---- National Instrument / norme canadienne (audit
        # finding 12): the number is part of the document's
        # name ("clause 8.18(3)(e) of National Instrument
        # 81-101"); the provisions belong to the document ----
        ni_pat = re.compile(
            rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:of\s+the\s+|de\s+la\s+|du\s+|de\s+)?"
            rf"(National\s+Instrument\s+\d+-\d+|norme\s+canadienne\s+\d+-\d+)",
            re.I)
        for m in ni_pat.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            name = " ".join(m.group(2).split())
            if free(a, b) and nums:
                claimed.append((a, b))
                self.claim_ext(site, text, a, b, nums, name, mode="doc")

        # ---- standards cited by designation (audit finding
        # 11): "sections 38.2 ... of the CSA standard C22.1",
        # "articles 18, 20 ... de la norme CSA C22.1", CAN/CGSB
        # numbers. The designation names a cited document; its
        # numbered provisions are never internal targets ----
        std_pat = re.compile(
            rf"\b{KW}\s+({LISTPAT}){DESIG}\s+(?:of|de|du|des|de\s+la)\s+"
            rf"(?:the\s+|la\s+|le\s+)?(?:norme\s+|standard\s+)?"
            rf"((?:CSA|CAN/CGSB|ASTM|ISO|UL|NFPA|ANSI|ASME)\s*[A-Z]?\d[\w./-]*)",
            re.I)
        for m in std_pat.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            name = " ".join(m.group(2).split()).strip(" .")
            if free(a, b) and nums:
                claimed.append((a, b))
                self.claim_ext(site, text, a, b, nums, name, mode="doc")

        # ---- cited documents, unmarked names (MODEL R11) ----
        doc_pat = re.compile(
            rf"\b{KW}\s+({LISTPAT})\s+(?:of|de|du|des|de la)\s+(?:the\s+|la\s+|le\s+)?"
            rf"([A-ZÀ-Þ][A-Za-zÀ-ÿ'’\- ]{{2,60}}?{DOC_WORDS})\b")
        for m in doc_pat.finditer(text):
            a, b = m.start(), m.end()
            nums = list_numbers(m.group(1))
            name = " ".join(m.group(2).split())
            if free(a, b) and nums and not resolve_name(self.index, name):
                claimed.append((a, b))
                self.claim_ext(site, text, a, b, nums, name, mode="doc")

        # ---- name-first citations (MODEL R9): "«The Consumer
        # Protection Act» subsection 13(2) (title) subsection
        # 13(3) (title) ..." — the name leads the list and
        # governs the rest of the paragraph's bare items ----
        nf_italic = re.compile(
            rf"«\s*([^»]{{3,140}})»\s*{KW}\s+({LISTPAT})", re.I)
        nf_plain = re.compile(
            rf"\b([A-ZÀ-Þ][A-Za-zÀ-ÿ'’\- ]{{3,80}}?(?:Act|Code|Charter|Loi|Règlement))"
            rf"\s+{KW}\s+({LISTPAT})", re.I)
        nf_fr = re.compile(
            rf"\b((?:Loi|Règlement)\s+(?:sur|de|du|des|d['’]|concernant)\s*"
            rf"[A-Za-zÀ-ÿ'’\- ]{{2,60}}?)\s+{KW}\s+({LISTPAT})", re.I)
        if lang == "fr":
            nf_plain = nf_fr
        for nf in (nf_italic, nf_plain):
            for m in nf.finditer(text):
                a, b = m.start(), m.end()
                nums = list_numbers(m.group(2))
                name = " ".join(m.group(1).split())
                if not free(a, b) or not nums:
                    continue
                claimed.append((a, b))
                dn = self.defined.get(name.strip().lower())
                if dn is not None:
                    self._defined(site, text, a, b, nums, dn)
                elif name.strip().lower() in ("the act", "la loi"):
                    self.claim_act(site, text, a, b, nums)
                elif self._is_doc(name):
                    self.claim_ext(site, text, a, b, nums, name, mode="doc")
                else:
                    self.claim_ext(site, text, a, b, nums, name, mode="name")

        # ---- lead-in governance (MODEL R9). A paragraph that
        # itself claims a citation is not a lead-in for what
        # follows (audit finding 8): the governor is set only
        # when the paragraph claimed nothing itself, or is a
        # list lead-in ending in a colon. ----
        gov = self._lead_in(text)
        if gov is not None and (not claimed or text.rstrip().endswith(":")):
            self.governor = gov
        else:
            gov = None
        # strong same-paragraph governance: the latest explicit
        # claim of this paragraph; it also becomes the section's
        # topic when the section has none yet
        para_gov_strong = self._last_claim_dn
        if para_gov_strong is not None and self.topic_gov is None:
            self.topic_gov = para_gov_strong
        # ---- self-designations: claim, do not record ----
        site_label = site.split(":", 1)[1] if ":" in site else ""
        if site_label:
            selfdes = re.compile(
                rf"\b{KW}\s+{re.escape(site_label)}[\dA-Za-z().]*", re.I)
            for m in selfdes.finditer(text):
                a, b = m.start(), m.end()
                # only the designated form: the match must carry
                # a bracketed designator right after the label
                if re.match(rf"\b{KW}\s+{re.escape(site_label)}\s*\(",
                            text[a:b + 1], re.I) and free(a, b):
                    claimed.append((a, b))

        # ---- land descriptions (Dominion Land Survey): claim,
        # do not record. "Section 6-1-3 E.P.M." is section 6,
        # township 1, range 3 of the survey grid, and land lists
        # print capitalized "Sections 3, 4 and 5" under a
        # Township heading. Neither is a provision citation.
        # The provincial roads and land designation regulations
        # are mostly land descriptions. ----
        land_kw = re.compile(rf"\b(?:sections?|articles?)\s+({LISTPAT})", re.I)
        for m in land_kw.finditer(text):
            a, b = m.start(), m.end()
            if free(a, b) and (re.search(r"\d+\s*-\s*\d+\s*-\s*\d+", m.group(1))
                               or re.match(r"\s*-\s*\d+\s*-\s*\d+",
                                           text[b:b + 12])):
                claimed.append((a, b))
        strong_land = re.search(
            r"(?:Townships?|townships?|canton)\s+\d|E\.P\.M|W\.P\.M|"
            r"\bEPM\b|\bWPM\b|Meridian|méridien", text)
        if strong_land:
            # a survey paragraph: every still-free bare span in
            # it is a land section, not a provision citation
            for m in land_kw.finditer(text):
                a, b = m.start(), m.end()
                if free(a, b):
                    claimed.append((a, b))
        elif re.search(r"\b(?:Township|township|Twp\.?|canton|Range|range)\b",
                       text):
            for m in land_kw.finditer(text):
                a, b = m.start(), m.end()
                if not free(a, b):
                    continue
                head = text[m.start():m.start() + 1]
                after = text[b:b + 20]
                before = text[max(0, a - 40):a]
                if head.isupper() or re.search(
                        r"(?:Township|township|canton|Range|range|rang)\b",
                        after) or re.search(
                        r"(?:township|range)\s*\d*\s*:?\s*$", before, re.I):
                    claimed.append((a, b))

        # ---- adopted documents' own sections: a capitalized
        # "Sections" list in a paragraph about the appendices
        # of an adopted standard ("Appendices 3A, 3B, 4B
        # (excluding Sections 1, 2, 3.1-3.7, ...)") numbers
        # the document's sections, not Manitoba provisions ----
        apx = re.search(r"\bAppendices\b|\bAppendix\b|\bappendices\b", text)
        if apx:
            for m in re.finditer(rf"\b(Sections?|articles?)\s+({LISTPAT})",
                                 text):
                a, b = m.start(), m.end()
                if free(a, b) and a > apx.start():
                    claimed.append((a, b))

        # ---- adopted-code rule numbers: claim, do not record.
        # A schedule that amends a code adopted by reference
        # (the Manitoba Electrical Code regulation amending the
        # Canadian Electrical Code) lists the code's own rules
        # in N-NNN form ("articles 6-402 à 6-412"). Manitoba
        # provision labels never take that form, and the lists
        # name no document in the span; they are the code's own
        # numbering, not citations of a Manitoba provision
        # (MODEL R11). ----
        for m in re.finditer(rf"\b{KW}\s+({LISTPAT})", text, re.I):
            a, b = m.start(), m.end()
            if free(a, b) and re.search(r"\d\s*-\s*\d{3,4}\b", m.group(1)):
                claimed.append((a, b))

        # ---- form and instrument numbers in year form: claim,
        # do not record. "règle 2005-24" and "MSC Rule 2005-4"
        # are form and instrument numbers, not provisions
        # (audit finding 12). ----
        for m in re.finditer(rf"\b{KW}\s+\d{{4}}-\d{{1,3}}\b", text, re.I):
            if free(m.start(), m.end()):
                claimed.append((m.start(), m.end()))

        # ---- amendment instructions in schedules (audit
        # finding 7): a schedule that amends another instrument
        # (in the named cases, a federal regulation) instructs
        # "Section 62 is replaced with the following:" and then
        # quotes the foreign text. The instruction's own number
        # and the quoted text's citations belong to the amended
        # instrument, not to this schedule: claim, do not
        # record. ----
        if site_ctx(site) != "body":
            instr = re.match(
                r"^\s*(?:The part of\s+)?"
                r"(?:sections?|subsections?|articles?|paragraphes?|"
                r"alinéas?|dispositions?|parts?|parties?|schedules?|"
                r"annexes?)\s+"
                rf"({LISTPAT})\b[^.]{{0,140}}?"
                r"\b(?:is|are|est|sont)\s+(?:amended|replaced|repealed|"
                r"renumbered|substituted|modifié|remplacé|abrogé|"
                r"renuméroté)", text, re.I) or re.match(
                r"^\s*(?:The following is added|Il est ajouté|"
                r"Le texte suivant est ajouté)[^.]{0,80}?"
                r"\b(?:sections?|articles?|dispositions?)\s+"
                rf"({LISTPAT})\b", text, re.I)
            if instr:
                self.instr_section = True
                claimed.append((instr.start(), instr.end(1)))
                for m in re.finditer(rf"\b{KW}\s+({LISTPAT})",
                                     text[instr.end():], re.I):
                    claimed.append((instr.end() + m.start(),
                                    instr.end() + m.end()))
            elif self.instr_section:
                # quoted foreign text inside an instruction
                # section: claim every bare span, record nothing
                for m in re.finditer(rf"\b{KW}\s+({LISTPAT})", text, re.I):
                    if free(m.start(), m.end()):
                        claimed.append((m.start(), m.end()))

        # ---- bare citations, governed or internal ----
        bare = re.compile(rf"\b{KW}\s+({LISTPAT})", re.I)
        for m in bare.finditer(text):
            a, b = m.start(), m.end()
            if not free(a, b):
                continue
            # a bare match that is the head of an already-claimed
            # longer citation was claimed above; a match followed
            # within 40 chars by "of the «" was the trailing-name
            # form and is claimed. Anything else: governed if a
            # governor is live and this paragraph is list-like,
            # else internal.
            # governance strength (MODEL R9/R10, audit findings
            # 7 and 8): a strong governor (an explicit claim in
            # this paragraph, a live lead-in) governs every item
            # it covers; a weak governor (a trailing mention, a
            # defined-term topic, the section's topic) governs
            # only items that are not the citing instrument's
            # own provisions
            if para_gov_strong is not None:
                eff_gov, strength = para_gov_strong, "strong"
            elif para_gov is not None:
                eff_gov, strength = para_gov, "weak"
            elif self.governor is not None:
                eff_gov, strength = self.governor, "strong"
            elif self.topic_gov is not None:
                eff_gov, strength = self.topic_gov, "weak"
            else:
                eff_gov, strength = None, None
            gov_labels = self.labels
            if eff_gov is not None and eff_gov[0] == "act" and self.isreg:
                gov_labels = self.enabling_labels
            nums = list_numbers(m.group(1), labels=gov_labels)
            # a number with a three-digit fraction is a
            # standard's own numbering (FMVSS 571.218), never a
            # Manitoba provision label
            nums = [n for n in nums
                    if not re.fullmatch(r"\d+\.\d{3,}", n)]
            if not nums:
                continue
            claimed.append((a, b))
            governed = False
            if eff_gov is not None:
                if eff_gov is para_gov_strong:
                    # items after an explicit claim in this
                    # paragraph belong to the claimed instrument;
                    # items before the claim do not, even in a
                    # clause paragraph (a list that precedes
                    # "... under section 26 of the «X Order»"
                    # is not the Order's list)
                    governed = any(a >= cb for ca, cb in claimed[:-1])
                elif eff_gov is para_gov:
                    # a trailing mention governs only its own
                    # list region; a defined-term topic governs
                    # its paragraph (upto is None there)
                    governed = (para_gov_upto is None
                                or b <= para_gov_upto) and \
                               (para_gov_from is None
                                or a >= para_gov_from)
                elif eff_gov is self.governor:
                    if self._list_like(text, marker):
                        governed = True
                    elif gov is not None:
                        # a lead-in set by this paragraph
                        # governs the items after its naming
                        # phrase
                        pos = self._gov_pos(eff_gov, text)
                        governed = pos is not None and a >= pos
                elif eff_gov is self.topic_gov:
                    governed = self._list_like(text, marker)
            if governed and self._self_sentence(text, a):
                governed = False
            if governed:
                mode, value = eff_gov
                if strength == "weak":
                    own = [n for n in nums
                           if resolve_pair(self.sections_list, site, n)
                           is not None]
                    other = [n for n in nums if n not in own]
                    if own:
                        self.claim_int(site, text, a, b, own)
                    nums = other
                    if not nums:
                        continue
                if mode == "self":
                    self.claim_int(site, text, a, b, nums)
                elif mode == "act":
                    self.claim_act(site, text, a, b, nums)
                else:
                    self._defined(site, text, a, b, nums, (mode, value))
            else:
                # a rule/règle citation of an indexed in-section
                # rule list (MODEL R12): the number is one of
                # the instrument's rules, not one of its
                # sections, when the instrument has no such
                # section
                kwm = re.match(rf"(?:{KW_EN}|{KW_FR})", m.group(0), re.I)
                kw = kwm.group(0).lower().rstrip("s") if kwm else ""
                if kw in ("rule", "règle") and self.rule_labels:
                    body, rules = [], []
                    for n in nums:
                        if n in self.rule_labels \
                                and n not in self.body_labels:
                            rules.append("rules:" + n)
                        else:
                            body.append(n)
                    if body:
                        self.claim_int(site, text, a, b, body)
                    if rules:
                        self.claim_int(site, text, a, b, rules)
                else:
                    self.claim_int(site, text, a, b, nums)
        # bracket-continuation items under a live governor:
        # "(3) ..." items in a governed list paragraph
        if self.governor is not None and marker:
            pass  # markers alone carry no section number; nothing to record
        if not self._list_like(text, marker):
            # a non-list paragraph ends a lead-in region, unless
            # it set a new governor itself
            if gov is None:
                self.governor = None

    def _is_doc(self, name):
        """An italic name that is a cited document, not an
        instrument: it carries a document word and no Act/Code
        instrument word, or it names a known document family."""
        low = name.lower()
        if re.search(r"\b(act|loi|charter|charte)\b", low):
            return False
        if re.search(r"\b(standard|norme|rules|règles|manual|manuel|"
                     r"guideline|directive|by-?law|règlement municipal)\b", low):
            return True
        if "national building code" in low or "code national du bâtiment" in low:
            return True
        if re.search(r"\bcode\b", low) and not resolve_name(self.index, name):
            # "the National Building Code" prints without "Act";
            # a bare Code name that resolves to no Act in the
            # index is a cited document (e.g. a CSA code).
            return "national" in low or "csa" in low
        return False

    def _list_like(self, text, marker):
        if marker:
            return True
        t = text.strip()
        KW = KW_EN if self.lang == "en" else KW_FR
        return bool(re.match(rf"(?:{KW}|{NUM}\b|\(\w+\))", t, re.I))

    def _antecedent(self, text, upto, kind):
        """The instrument named most recently in this section
        before an anaphoric citation ("of that Act", "de ce
        règlement"): the last «name», regulation-number or
        chapter mention in the section's earlier paragraphs or
        earlier in this paragraph, or (for Act anaphora) the
        last plain name mention. None when the section names
        nothing."""
        hay = "\n".join(self.prev_texts + [text[:upto]])
        best = None
        for m in re.finditer(r"«([^»]{3,140})»", hay):
            name = " ".join(m.group(1).split()).strip(" .;,«»")
            low = name.lower()
            if low in ("act", "loi", "the act", "la loi"):
                dn = ("act", "")
            elif low in self.defined:
                dn = self.defined[low]
            elif self._is_doc(name):
                dn = ("doc", name)
            else:
                dn = ("name", name)
            best = (m.start(), dn)
        for m in re.finditer(r"(?:Manitoba Regulation|M\.R\.|"
                             r"règlement du Manitoba|R\.M\.)\s*"
                             r"(\d+\s?/\s?\d+)", hay):
            dn = ("regnum", m.group(1).replace(" ", ""))
            if best is None or m.start() > best[0]:
                best = (m.start(), dn)
        for m in re.finditer(r"C\.C\.S\.M\.\s*c\.\s*([A-Z]\d+(?:\.\d+)?)|"
                             r"c\.\s*([A-Z]\d+(?:\.\d+)?)\s+de la C\.P\.L\.M\.",
                             hay):
            dn = ("chapter", m.group(1) or m.group(2))
            if best is None or m.start() > best[0]:
                best = (m.start(), dn)
        if kind == "act":
            for m in re.finditer(
                    r"\b(?:The|the)\s+([A-Z][A-Za-zÀ-ÿ'’\- ]{2,70}?"
                    r"(?:Act|Code|Charter|Regulation|Order))\b", hay):
                if best is None or m.start() > best[0]:
                    best = (m.start(), ("name", "The " + m.group(1)))
            for m in re.finditer(
                    r"\b(Loi\s+(?:sur|de|d['’])\s+[^.;,]{2,70})", hay):
                if best is None or m.start() > best[0]:
                    best = (m.start(), ("name", m.group(1)))
        return best[1] if best else None

    def _gov_pos(self, gov, text):
        """Where a lead-in governor's naming phrase sits in this
        paragraph; items before it are not governed by it."""
        mode, value = gov
        if mode == "act":
            m = re.search(r"\bof\s+the\s+Act\b|\bde\s+la\s+Loi\b",
                          text, re.I)
            return m.start() if m else None
        if mode == "self":
            return 0
        if mode in ("name", "doc", "rawname"):
            i = text.find(value)
            return i if i >= 0 else None
        return 0

    def _self_sentence(self, text, a):
        """True when the sentence segment before the bare span
        names the citing instrument itself ("the following
        sections of this regulation", "les articles du présent
        règlement"): such a span is a self-reference and stays
        internal under any governor (audit finding 8)."""
        seg = re.split(r"[.;]", text[:a])[-1]
        if self.isreg:
            return bool(re.search(r"this regulation|présent règlement",
                                  seg, re.I))
        return bool(re.search(r"this Act|présente loi", seg, re.I))

    def _lead_in(self, text):
        """A lead-in naming an instrument once governs the bare
        items that follow it (MODEL R9): 'the following
        provisions of the «X Act»:', 'under the Act:', a defined
        name followed by a colon, in this paragraph. Returns a
        governor (mode, value) or None."""
        lang = self.lang
        if text.rstrip().endswith(":"):
            m = re.search(r"((?:règles de procédure|Rules of Procedure)"
                          r" de la NERC|NERC Rules of Procedure)", text)
            if m:
                # a lead-in adopting a named document's rules
                # (the Reliability Standards Regulation adopting
                # the NERC Rules of Procedure): the numbered
                # items that follow are the document's sections
                return ("doc", " ".join(m.group(1).split()))
        m = re.search(r"«([^»]{3,140})»\s*\(Canada\)", text)
        if m and re.search(r"reference to|renvoi", text):
            # "the «Income Tax Act» (Canada) were read without
            # reference to sections 122.2 and 122.4 to 122.64":
            # the (Canada) mark makes the name federal; it is
            # recorded as written, never through the index
            return ("rawname", " ".join(m.group(1).split()))
        m = re.match(r"\s*«([^»]{3,140})»\s*[:.]?\s*$", text)
        if m:
            # a paragraph that is only a name (a list heading
            # inside a section, e.g. the Real Property
            # Regulation's «The Builders' Liens Act» items). A
            # quoted paragraph that is only a defined TERM (a
            # definition list's « administrateur » heading) is
            # not an instrument name and sets no governor
            # (audit finding 8).
            name = " ".join(m.group(1).split())
            if re.search(r"\b(Act|Loi|Code|Charter|Charte|Règlement|"
                         r"Regulation|Convention|Rules|Règles|Order|"
                         r"Ordonnance|Standard|Norme)\b", name) \
                    or resolve_name(self.index, name) \
                    or name.strip().lower() in self.defined:
                if name.strip().lower() in self.defined:
                    return self.defined[name.strip().lower()]
                if self._is_doc(name):
                    return ("doc", name)
                return ("name", name)
            return None
        m = re.search(r"«([^»]{3,140})»\s*(\(Canada\))?\s*[:;]?\s*$", text)
        if m and m.group(2):
            # "... que prévoit le «Code criminel» (Canada) :"
            # a federal lead-in ending in a colon
            return ("rawname", " ".join(m.group(1).split()))
        if lang == "en":
            if re.search(r"following\s+provisions\s+of\s+the\s+Act\b", text) or \
               (text.rstrip().endswith(":")
                    and re.search(r"\bof\s+the\s+Act\b", text)):
                return ("act", "")
        else:
            if re.search(r"(?:dispositions|articles)\s+suivantes?\s+de\s+la\s+Loi\b",
                         text) or \
               (text.rstrip().endswith(":")
                    and re.search(r"\bde\s+la\s+Loi\b", text)):
                return ("act", "")
        m = re.search(r"«([^»]{3,140})»\s*[:;]?\s*$", text)
        if m and re.search(r"(?:following|provisions|sections|articles|"
                           r"suivantes?|dispositions)", text, re.I):
            name = " ".join(m.group(1).split())
            if self._is_doc(name):
                return ("doc", name)
            return ("name", name)
        m = re.search(r"(?:following|suivantes?|dispositions)[^«:]{0,60}"
                      r"«([^»]{3,140})»", text, re.I)
        if m:
            name = " ".join(m.group(1).split())
            if self._is_doc(name):
                return ("doc", name)
            return ("name", name)
        if lang == "en":
            if re.search(r"\bof\s+the\s+Act\s*:\s*$", text) or \
               re.search(r"provisions\s+of\s+the\s+Act\b[^:]{0,40}:\s*$", text):
                return ("act", "")
            if re.search(r"\bof\s+this\s+Act\s*:\s*$", text):
                return ("self", "")
            if re.search(r"\bof\s+this\s+regulation\s*:\s*$", text):
                return ("self", "")
            if re.search(r"(?:following\s+provisions|provisions)\s+of\s+the\s+"
                         r"federal\s+regulations?\b", text, re.I):
                return ("rawname", "the federal regulations")
            if re.search(r"(?:following\s+provisions|provisions)\s+of\s+the\s+"
                         r"federal\s+Act\b", text, re.I):
                return ("rawname", "the federal Act")
            if re.search(r"\bof\s+the\s+Convention\s*:\s*$", text):
                return self.defined.get("convention") or \
                    ("doc", "the Convention")
        else:
            if re.search(r"de\s+la\s+Loi\s*:\s*$", text):
                return ("act", "")
            if re.search(r"de\s+la\s+présente\s+loi\s*:\s*$", text):
                return ("self", "")
            if re.search(r"du\s+présent\s+règlement\s*:\s*$", text):
                return ("self", "")
            if re.search(r"(?:dispositions|articles)[^:]{0,60}"
                         r"règlements?\s+fédéraux?\b", text, re.I):
                return ("rawname", "les règlements fédéraux")
            if re.search(r"(?:dispositions|articles)[^:]{0,60}"
                         r"loi\s+fédérale\b", text, re.I):
                return ("rawname", "la loi fédérale")
            if re.search(r"\bde\s+la\s+Convention\s*:\s*$", text):
                return self.defined.get("convention") or \
                    ("doc", "la Convention")
        if lang == "en":
            m = re.search(r"(?:following\s+provisions|provisions)\s+of\s+the\s+"
                          r"([A-Z][A-Za-zÀ-ÿ'’\- ]{2,60}?(?:Act|Code|Charter))\s*:\s*$", text)
            if m:
                return ("name", " ".join(m.group(1).split()))
        else:
            m = re.search(r"(?:dispositions|articles|paragraphes)\s+(?:du|de\s+la|des)\s+"
                          r"([A-ZÀ-Þ][A-Za-zÀ-ÿ'’\- ]{2,60}?(?:Code|Acte|Loi)?[A-Za-zÀ-ÿ'’\-]*)"
                          r"(?:\s+qui\s+suivent)?\s*:\s*$", text)
            if m:
                return ("name", " ".join(m.group(1).split()))
        # a lead-in that names a regulation by number and
        # opens its list in the same paragraph ("The
        # provisions of the «Chicken Broiler Quota Order»,
        # M.R. 228/2006, referred to in subsection (3) are as
        # follows:"): the items that follow are that
        # regulation's, governed as a regulation-by-number
        # citation (MODEL R9)
        m = re.search(r"«([^»]{3,140})»\s*,\s*(?:M\.R\.|R\.M\.)\s*"
                      r"(\d+\s?/\s?\d+)", text)
        if m and re.search(r"as follows\s*:\s*$", text.rstrip()):
            return ("regnum", m.group(2).replace(" ", ""))
        # defined name lead-in: "... of the grant regulation:"
        # the term must sit inside an instrument phrase ("of
        # the X", "en vertu du X"); a section's own opening
        # words that happen to contain a defined term ("Le
        # tuteur et curateur public peut :") are not a lead-in
        # (audit finding 8)
        for term, dn in self.defined.items():
            if term in ("act", "loi", "this act"):
                continue
            if re.search(rf"(?:of the|under the|de la|du|en vertu de la|"
                         rf"en vertu du|sous le régime de la)\s+"
                         rf"{re.escape(term)}\b[^:]{{0,40}}:\s*$",
                         text, re.I):
                return dn
        # a lead-in that applies a defined instrument and ends
        # by opening the exception list ("Part 38 of the
        # Workplace Safety and Health Regulation applies to a
        # mine, except that") governs the items that follow
        if re.search(r"(?:except that|sauf que|malgré ce qui suit)\s*$",
                     text.rstrip(), re.I) or text.rstrip().endswith(":"):
            for term, dn in self.defined.items():
                if term in ("act", "loi", "this act"):
                    continue
                if re.search(rf"(?:of the|under the|de la|du|"
                             rf"en vertu de la|en vertu du|"
                             rf"sous le régime de la)\s+"
                             rf"{re.escape(term)}\b", text, re.I):
                    return dn
        return None

def harvest_defined_names(rec, lang):
    """Defined names (MODEL R10): terms this instrument defines
    as another instrument. Read from the definition paragraphs
    in the record's units: a def paragraph whose text names an
    italic instrument, a regulation number, or a chapter.
    Returns {term_lower: (mode, value)} with mode in
    name/chapter/regnum/doc/self."""
    out = {}
    chain = {}
    chap_rx = re.compile(r"C\.C\.S\.M\.\s*c\.\s*([A-Z]\d+(?:\.\d+)?)|"
                         r"c\.\s*([A-Z]\d+(?:\.\d+)?)\s+de la C\.P\.L\.M\.")
    reg_rx = re.compile(r"(?:Manitoba Regulation|M\.R\.|règlement du Manitoba|R\.M\.)\s*(\d+/\d+)")

    _VERB = re.compile(r"^(?:means|is|signifie|désigne|comprend|est|"
                       r"s['’]entend(?:\s+de)?|"
                       r"has the meaning assigned by)\s+", re.I)
    _CONN = {"de", "la", "le", "les", "du", "des", "of", "the", "sur",
             "and", "et", "chapitre", "chapter"}

    def _direct_obj(rest, start, capname):
        """True when the instrument reference at offset `start`
        is the definition's direct object: between the defining
        verb and the reference there may be only articles and,
        when capname is set, a capitalized instrument name.
        A definition that merely MENTIONS an instrument ("means
        a marketing cycle as defined in the «X Order»",
        "«curateur» désigne le curateur public visé par la
        «Loi...»") does not define the term as that instrument
        (audit finding 8)."""
        pre = rest[:start].strip(" ,;")
        pre = _VERB.sub("", pre, count=1).strip(" ,;")
        if pre.lower() in ("means", "is", "signifie", "désigne",
                           "comprend", "est", "s'entend"):
            # the defining verb alone, its trailing space
            # stripped away with the pre-text ("\"Act\" means
            # «The Retail Sales Tax Act»;"): the verb pattern
            # requires a following space, so it did not strip
            pre = ""
        if not pre:
            return True
        qm = re.fullmatch(r"(?:the\s+|le\s+|la\s+)?«[^»]+»", pre)
        if qm:
            return True
        if not capname:
            return bool(re.fullmatch(r"(?:the|le|la|les|du|de|des|of)",
                                     pre, re.I))
        for tok in pre.split():
            t = tok.strip(" ,;")
            if not t:
                continue
            if t[0].isupper() or t.lower() in _CONN:
                continue
            if re.match(r"^[ld]['’][a-zà-ÿ]", t):
                continue
            return False
        return True
    own_def = {"en": re.compile(r"[“\"]([^”\"]{1,140})[”\"]\s+(?:means|is)\b"),
               "fr": re.compile(r"[«\"]([^»\"]{1,140})[»\"]\s*(?:s['’]entend|signifie|désigne|comprend|est)\b")}
    for site, paras in rec["units"]:
        for text, _marker in paras:
            # a French defined term prints with its own « »
            # quotation marks, and the parser wraps italic
            # runs in a second pair, so a definition paragraph
            # opens "« «Loi» » La «Loi sur ...».": the term
            # pattern reads only to the first », the rest of
            # the definition then starts with " » La ..." and
            # the direct-object test fails, so no French
            # regulation's «Loi» was ever harvested. Collapse
            # the doubled marks so the term and the rest read
            # as they do in English.
            _t = text.strip()
            _mn = re.match(r"^«\s*«([^»]{1,140})»\s*»\s*", _t)
            if _mn:
                text = "«" + _mn.group(1).strip() + "» " + _t[_mn.end():]
            m = (DEF_TERM_EN if lang == "en" else DEF_TERM_FR).match(text.strip())
            if not m:
                # a definition printed in running text (MODEL
                # R10): a quoted term followed by a defining
                # verb, anywhere in the paragraph (the Hague
                # Convention Act, s.1, defines "Convention"
                # inline in a plain paragraph).
                m = own_def[lang].search(text)
                if not m:
                    continue
            term = " ".join(m.group(1).split()).strip(" ,;«»\"“”").lower()
            if len(term) < 2:
                # an empty quoted string in the source (a
                # placeholder in a definition paragraph) defines
                # no term; an empty key would match every
                # "de la ..." phrase in the extractor
                continue
            rest = text[m.end():]
            cm = chap_rx.search(rest)
            if cm and len(term.split()) <= 4 \
                    and _direct_obj(rest, cm.start(), True):
                out[term] = ("chapter", cm.group(1) or cm.group(2))
                continue
            rm = reg_rx.search(rest)
            if rm and _direct_obj(rest, rm.start(), True):
                out[term] = ("regnum", rm.group(1).replace(" ", ""))
                continue
            # a term defined as a range of the Act's own
            # provisions ("“Prompt Payment Division” means
            # sections 79 to 125 of the Act"; "« section sur
            # le paiement rapide » S'entend des articles 79 à
            # 125 de la «Loi»"): the term names a part of the
            # Act family, so a citation "of the <term>" is an
            # Act-family citation, never an internal one
            # (MODEL R10). The range must be the definition's
            # direct object: only the defining verb and
            # articles may precede it, so a definition that
            # merely mentions such a range ("means a licence
            # issued under sections 3 to 5 of the Act") does
            # not define the term as the Act.
            rng = re.search(
                rf"(?:sections?|subsections?|clauses?|paragraphs?|"
                rf"articles?|alinéas?|dispositions?)\s+{NUM}\s+"
                rf"(?:to|à)\s+{NUM}\s+(?:of\s+the\s+Act\b|"
                rf"de\s+la\s+«?\s*Loi\b)", rest)
            if rng:
                pre = rest[:rng.start()].strip(" ,;")
                pre = _VERB.sub("", pre, count=1).strip(" ,;")
                if pre.lower() in ("means", "is", "signifie",
                                   "désigne", "comprend", "est",
                                   "s'entend"):
                    pre = ""
                if not pre or all(
                        t.strip(" ,;").lower() in _CONN
                        or t.strip(" ,;").lower() in
                        ("des", "les", "aux", "au")
                        for t in pre.split()):
                    out[term] = ("act", "")
                    continue
            im = re.search(r"«([^»]{3,140})»", rest)
            if im and _direct_obj(rest, im.start(), False):
                nm = " ".join(im.group(1).split())
                if len(nm) >= 8 and re.search(r"\b(Act|Code|Charter|Loi|Règlement|Regulation|Convention)\b", nm):
                    out[term] = ("name", nm)
                    continue
            if "set out in the Schedule" in rest or "dont le texte figure" in rest:
                sm = re.search(r"^\s*(?:means\s+|s['’]entend\s+)?(?:the\s+|La\s+|Le\s+)?"
                               r"([A-Z][^;,]{3,140}?)"
                               r"(?:\s+set out in the Schedule|\s+dont le texte figure|;|\.)",
                               rest)
                if sm:
                    # a document set out in a schedule (the Hague
                    # Convention in c. A3): citations of the term
                    # are cited-document records naming it
                    out[term] = ("doc", " ".join(sm.group(1).split()))
                continue
            if lang == "fr":
                lm = re.search(r"(Loi\s+(?:sur|de|d['’])\s+[^;,]{2,80})", rest)
                if lm and _direct_obj(rest, lm.start(), True):
                    out[term] = ("name", " ".join(lm.group(1).split()))
                    continue
            # a definition whose object is another defined term
            # ("applied Act" means the federal Act): record the
            # candidate; chains are resolved after the pass
            rest2 = _VERB.sub("", rest.strip(" ,;"), count=1)
            chm = re.match(r"^\s*(?:the\s+|la\s+|le\s+)?"
                           r"([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’\- ]{1,60}?)"
                           r"(?:\s+as\b|\s+referred to\b|[.;,]|\s*$)",
                           rest2)
            if chm:
                cand = " ".join(chm.group(1).split()).lower()
                if cand != term and len(cand.split()) <= 5:
                    chain.setdefault(term, cand)
    # chained definitions inherit the target term's mapping
    # ("applied Act" -> "federal Act" -> the named federal Act)
    for _ in range(3):
        grew = False
        for term, cand in chain.items():
            if term not in out and cand in out:
                out[term] = out[cand]
                grew = True
        if not grew:
            break
    # the standard self names
    if lang == "en":
        out.setdefault("this act", ("self", ""))
    return out

def extract_refs(rec, lang, name_index, units=None):
    ex = Extractor(rec, lang, name_index)
    return ex.run(units if units is not None else rec["units"])

# ---------------- position resolution (mirrors Basic.lean) ----------------

def site_ctx(site):
    return "body" if site == "frontmatter" else site.split(":", 1)[0]

def target_pair(site, tgt):
    if ":" in tgt:
        c, l = tgt.split(":", 1)
        return (c, l)
    return (site_ctx(site), tgt)

def resolve_pair(sections, site, tgt):
    """The section identity a bare internal target resolves to
    (Ontario R3 as restated Dec 9, 2026): the citing context
    first; if the label is absent there but present in another
    context of the same instrument, that context (the body
    first, then contexts in document order). A target recorded
    as "ctx:label" resolves only in that context."""
    pair = target_pair(site, tgt)
    pairs = {(s["ctx"], s["label"]) for s in sections}
    if pair in pairs:
        return pair
    if ":" in tgt:
        return None
    label = tgt
    ctx_order = []
    for s in sections:
        if s["ctx"] not in ctx_order:
            ctx_order.append(s["ctx"])
    if "body" in ctx_order:
        ctx_order.remove("body")
        ctx_order.insert(0, "body")
    for c in ctx_order:
        if (c, label) in pairs:
            return (c, label)
    return None

# ---------------- collection ----------------

GROUPS = ("en-acts", "fr-acts", "en-regs", "fr-regs")

def collect(root):
    src = os.path.join(root, "src-data")
    with open(os.path.join(src, "catalogue.json")) as f:
        cat = json.load(f)
    # read every cached page once; parse both languages
    pages = {}   # (kind, file) -> {lang: rec, meta}
    excluded = []
    for kind, key in (("acts", "acts"), ("regs", "regs")):
        for it in cat[key]:
            path = os.path.join(src, "docs", kind, it["file"])
            if not os.path.exists(path):
                excluded.append([kind, it["file"], "doc not fetched"])
                continue
            with open(path, encoding="utf-8", errors="replace") as f:
                html = f.read()
            meta = page_meta(html)
            pages[(kind, it["file"])] = {
                "en": parse_page(html, "en"), "fr": parse_page(html, "fr"),
                "meta": meta, "item": it}
    # whole-unit identities (audit finding 9): in a rule-code
    # instrument (a context carrying at least ten two-digit
    # decimal provisions, e.g. the Court of King's Bench
    # Rules' 54.01, 54.02, ...), a citation of the whole unit
    # ("Rule 54") is a citation of the group. The index
    # carries the group label as an identity of its own,
    # flagged "group" so the counts keep it separate from the
    # instrument's printed sections.
    for pg in pages.values():
        for lang in ("en", "fr"):
            rec = pg[lang]
            by_ctx = {}
            for s in rec["sections"]:
                by_ctx.setdefault(s["ctx"], []).append(s["label"])
            have = {(s["ctx"], s["label"]) for s in rec["sections"]}
            for ctx, labels in by_ctx.items():
                dotted = [l for l in labels
                          if re.fullmatch(r"\d+\.\d{2}", l)]
                if len(dotted) < 10:
                    continue
                for g in sorted({l.split(".")[0] for l in dotted}):
                    if (ctx, g) not in have:
                        rec["sections"].append(
                            {"ctx": ctx, "label": g, "subs": [],
                             "group": True})
    # name indexes per language: Acts only, keyed by chapter
    indexes = {}
    for lang in ("en", "fr"):
        entries = []
        for it in cat["acts"]:
            pg = pages.get(("acts", it["file"]))
            if not pg:
                continue
            names = []
            if lang == "en":
                names = [deinvert(it["title"]),
                         strip_chapter_suffix(pg["meta"]["ActEn"])]
            else:
                names = [strip_chapter_suffix(pg["meta"]["ActFr"])]
            entries.append((it["chapter"], names))
        indexes[lang] = build_name_index(entries)
    # enabling-act names per regulation (for 'of the Act')
    act_names = {}
    for it in cat["acts"]:
        act_names[it["chapter"]] = {
            "en": deinvert(it["title"]),
            "fr": strip_chapter_suffix(
                pages.get(("acts", _act_file(cat, it["chapter"])), {})
                .get("meta", {}).get("ActFr", "")) if _act_file(cat, it["chapter"]) else ""}
    groups = {g: [] for g in GROUPS}
    all_cites = []
    for kind, gkind in (("acts", "acts"), ("regs", "regs")):
        for it in cat[kind]:
            pg = pages.get((kind, it["file"]))
            if not pg:
                continue
            for lang in ("en", "fr"):
                rec = pg[lang]
                rec["_isreg"] = kind == "regs"
                if kind == "regs":
                    rec["_enabling"] = it.get("act") or ""
                    ep = pages.get(("acts", _act_file(cat, it.get("act") or "") or ""))
                    rec["_enablingLabels"] = ([x["label"] for x in ep[lang]["sections"]]
                                              if ep else [])
                    rec["_enablingName"] = act_names.get(
                        it.get("act") or "", {}).get(lang, "")
                else:
                    rec["_enabling"] = ""
                    rec["_enablingName"] = ""
                rec["_definedNames"] = harvest_defined_names(rec, lang)
                internal, external, defrefs, cites = extract_refs(
                    rec, lang, indexes[lang])
                t_units = rec.get("tableUnits") or []
                if t_units:
                    tunits = [(s, [(t, "")]) for s, t in t_units]
                    ti, te, td, _tc = extract_refs(
                        rec, lang, indexes[lang], units=tunits)
                else:
                    ti, te, td = [], [], []
                gname = f"{lang}-{gkind}"
                for c in cites:
                    c["group"] = gname
                    c["chapter"] = it["chapter"] if kind == "acts" else it["number"]
                all_cites += cites
                if kind == "acts":
                    chapter = it["chapter"]
                    title = (deinvert(it["title"]) if lang == "en"
                             else strip_chapter_suffix(pg["meta"]["ActFr"])
                             or deinvert(it["title"]))
                else:
                    chapter = it["number"].replace(" ", "")
                    tkey = "TitleEn" if lang == "en" else "TitleFr"
                    title = strip_chapter_suffix(pg["meta"][tkey]) or it.get("title") or ""
                groups[gname].append({
                    "chapter": chapter, "file": it["file"], "title": title,
                    "citedDocExternal": sum(1 for c in cites
                                             if c["kind"] == "external"
                                             and c.get("class") == "citedDoc"),
                    "sections": rec["sections"], "defs": rec["defs"],
                    "internalRefs": internal, "externalRefs": external,
                    "defRefs": defrefs,
                    "tableRefs": {"internal": ti, "external": te, "defRefs": td},
                    "notesExcluded": rec["notesExcluded"]})
                print(f"{gname} {it['file']}: {len(rec['sections'])} sections, "
                      f"{len(internal)} int, {len(external)} ext, "
                      f"{len(defrefs)} defref", file=sys.stderr)
    with open(os.path.join(src, "citations.json"), "w") as f:
        json.dump(all_cites, f, ensure_ascii=False)
    return groups, excluded

def _act_file(cat, chapter):
    for it in cat["acts"]:
        if it["chapter"] == chapter:
            return it["file"]
    return None

# ---------------- Lean emission (mirrors the Ontario generator) ----------------

def esc(s):
    return (s.replace("\\", "\\\\").replace('"', '\\"')
             .replace("\n", " ").replace("\r", " "))

def lean_str(s):
    return '"' + esc(s) + '"'

def lean_str_list(xs):
    return "[" + ", ".join(lean_str(x) for x in xs) + "]"

def lean_pairs(xs):
    return "[" + ", ".join(f"({lean_str(a)}, {lean_str(b)})" for a, b in xs) + "]"

CHUNK = 250

def chunked(name, items, render):
    if len(items) <= CHUNK:
        return [], render[0](items)
    lines, names = [], []
    for ci in range(0, len(items), CHUNK):
        nm = f"{name}_{ci // CHUNK}"
        lines.append(f"def {nm} : {render[1]} := {render[0](items[ci:ci + CHUNK])}")
        names.append(nm)
    return lines, " ++ ".join(names)

def lean_triples(xs):
    return "[" + ", ".join("(%s, %s, %d)" % (lean_str(a), lean_str(b), n) for a, b, n in xs) + "]"

ITEM_BUDGET = 2000

def lean_instr(rec, idx, ext_triples, int_triples, defr_triples):
    lines = []
    sec_chunks, cur, cur_items = [], [], 0
    for s in rec["sections"]:
        item = "{ ctx := %s, label := %s, subs := %s }" % (
            lean_str(s["ctx"]), lean_str(s["label"]), lean_str_list(s["subs"]))
        w = 1 + len(s["subs"])
        if cur and cur_items + w > ITEM_BUDGET:
            sec_chunks.append(cur)
            cur, cur_items = [], 0
        cur.append(item)
        cur_items += w
    if cur:
        sec_chunks.append(cur)
    if len(sec_chunks) <= 1:
        sec_expr = "[" + ", ".join(sec_chunks[0] if sec_chunks else []) + "]"
    else:
        names = []
        for ci, ch in enumerate(sec_chunks):
            nm = f"instr_{idx}_sections_{ci}"
            lines.append("def %s : List Section := [%s]" % (nm, ", ".join(ch)))
            names.append(nm)
        sec_expr = " ++ ".join(names)
    trip_type = "List (String × String × Nat)"
    l2, defs_expr = chunked(f"instr_{idx}_defs", rec["defs"],
                            (lambda xs: lean_str_list(xs), "List String"))
    lines += l2
    if not l2:
        defs_expr = lean_str_list(rec["defs"])
    l2, int_expr = chunked(f"instr_{idx}_internalRefs", int_triples,
                           (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        int_expr = lean_triples(int_triples)
    l2, defr_expr = chunked(f"instr_{idx}_defRefs", defr_triples,
                            (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        defr_expr = lean_triples(defr_triples)
    l2, ext_expr = chunked(f"instr_{idx}_externalRefs", ext_triples,
                           (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        ext_expr = lean_triples(ext_triples)
    lines.append("def instr_%d : Instr := { chapter := %s, title := %s, sections := %s, "
                 "defs := %s, internalRefs := %s, externalRefs := %s, defRefs := %s }"
                 % (idx, lean_str(rec["chapter"]), lean_str(rec["title"]),
                    sec_expr, defs_expr, int_expr, ext_expr, defr_expr))
    return "\n".join(lines)

def faults(rec, chpos):
    internal = [r for r in rec["internalRefs"]
                if resolve_pair(rec["sections"], r[0], r[1]) is None]
    external = [r for r in rec["externalRefs"] if r[1] not in chpos]
    dset = set(rec["defs"])
    defrefs = [r for r in rec["defRefs"] if r[1] not in dset]
    return internal, external, defrefs

def weight(rec):
    nsubs = sum(len(s["subs"]) for s in rec["sections"])
    nrefs = len(rec["internalRefs"]) + len(rec["externalRefs"]) + len(rec["defRefs"])
    return 30 * len(rec["sections"]) + nsubs + 15 * nrefs + 200

def emit(cache, outdir, excluded):
    groups = cache
    os.makedirs(os.path.join(outdir, "Gen"), exist_ok=True)
    # remove stale shards from earlier runs: the shard set is
    # a pure function of the cache, and a leftover file would
    # be kernel-checked against data no longer in the index
    for stale in os.listdir(os.path.join(outdir, "Gen")):
        if stale.endswith(".lean"):
            os.remove(os.path.join(outdir, "Gen", stale))
    os.makedirs(os.path.join(outdir, "MbLaw"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "results"), exist_ok=True)
    chapters = {}
    for lang in ("en", "fr"):
        ch = []
        for g in (f"{lang}-acts", f"{lang}-regs"):
            ch += [r["chapter"] for r in groups[g]]
        chapters[lang] = ch
    with open(os.path.join(outdir, "MbLaw", "Index.lean"), "w") as f:
        f.write("/-! Generated by tools/generate.py from the Manitoba Laws\n"
                "    instrument index (chapters and regulation numbers, by\n"
                "    language). Do not edit by hand. -/\n")
        f.write("namespace MbLaw\n\n")
        for lang in ("en", "fr"):
            ch = chapters[lang]
            chunks = [ch[i:i + 400] for i in range(0, len(ch), 400)] or [[]]
            for ci, chunk in enumerate(chunks):
                f.write(f"def chapters{lang.upper()}Part{ci} : List String :=\n  {lean_str_list(chunk)}\n\n")
            joined = f"chapters{lang.upper()}Part{len(chunks) - 1}"
            for ci in range(len(chunks) - 2, -1, -1):
                joined = f"chapters{lang.upper()}Part{ci} ++ ({joined})"
            f.write(f"def chapters{lang.upper()} : List String :=\n  {joined}\n\n")
        f.write("end MbLaw\n")
    results = {"instruments": {}, "sections": 0,
               "groupIdentities": 0, "ruleIdentities": 0,
               "sectionsByLang": {"en": 0, "fr": 0},
               "subdivisions": 0, "internalRefs": 0, "externalRefs": 0,
               "defRefs": 0,
               "tableRefs": {"internal": 0, "external": 0, "defRefs": 0, "total": 0},
               "faults": {"internal": 0, "external": 0, "defRefs": 0,
                          "duplicates": 0,
                          "externalBreakdown": {"notInIndex": 0, "citedDocuments": 0}},
               "excluded": excluded, "notesExcluded": 0}
    fault_rows = {"internal": [], "external": [], "defRefs": []}
    table_rows, dup_rows = [], []
    gid = 0
    shard_files = []
    for gname in GROUPS:
        lang = gname[:2]
        recs = groups[gname]
        results["instruments"][gname] = len(recs)
        chpos = {}
        for pos, c in enumerate(chapters[lang]):
            chpos.setdefault(c, pos)
        shards, cur, curw = [], [], 0
        for rec in recs:
            w = weight(rec)
            if cur and curw + w > 120000:
                shards.append(cur); cur, curw = [], 0
            cur.append(rec); curw += w
        if cur:
            shards.append(cur)
        for si, shard in enumerate(shards, 1):
            name = f"{gname}-{si:02d}"
            lines = [f"-- Generated shard {name} by tools/generate.py. Do not edit by hand.",
                     "import MbLaw.Basic", "import MbLaw.Index", "",
                     "set_option maxRecDepth 8192", "set_option maxHeartbeats 0", "",
                     "namespace MbLaw.Gen", ""]
            for rec in shard:
                gid += 1
                fi, fe, fd = faults(rec, chpos)
                ext_triples = [(site, tgt, chpos.get(tgt, len(chapters[lang])))
                               for site, tgt in rec["externalRefs"]]
                pairpos = {}
                for pos, s in enumerate(rec["sections"]):
                    pairpos.setdefault((s["ctx"], s["label"]), pos)

                def int_triple(site, tgt, rec=rec, pairpos=pairpos):
                    rp = resolve_pair(rec["sections"], site, tgt)
                    if rp is None:
                        return (site, tgt, len(rec["sections"]))
                    spelled = (tgt if ":" in tgt or rp[0] == site_ctx(site)
                               else f"{rp[0]}:{rp[1]}")
                    return (site, spelled, pairpos.get(rp, len(rec["sections"])))
                int_triples = [int_triple(site, tgt) for site, tgt in rec["internalRefs"]]
                defpos = {}
                for pos, t in enumerate(rec["defs"]):
                    defpos.setdefault(t, pos)
                defr_triples = [(site, term, defpos.get(term, len(rec["defs"])))
                                for site, term in rec["defRefs"]]
                lines.append(lean_instr(rec, gid, ext_triples, int_triples, defr_triples))
                lines.append(f"theorem instr_{gid}_internal : internalFaults instr_{gid} = {lean_pairs(fi)} := by decide")
                lines.append(f"theorem instr_{gid}_external : externalFaults chapters{lang.upper()} instr_{gid} = {lean_pairs(fe)} := by decide")
                lines.append(f"theorem instr_{gid}_defrefs : defRefFaults instr_{gid} = {lean_pairs(fd)} := by decide")
                lines.append("")
                results["sections"] += sum(
                    1 for s in rec["sections"]
                    if not s.get("group") and not s.get("rule"))
                results["groupIdentities"] += sum(
                    1 for s in rec["sections"] if s.get("group"))
                results["ruleIdentities"] += sum(
                    1 for s in rec["sections"] if s.get("rule"))
                results["sectionsByLang"][lang] += sum(
                    1 for s in rec["sections"]
                    if not s.get("group") and not s.get("rule"))
                results["subdivisions"] += sum(len(s["subs"]) for s in rec["sections"])
                results["internalRefs"] += len(rec["internalRefs"])
                results["externalRefs"] += len(rec["externalRefs"])
                results["defRefs"] += len(rec["defRefs"])
                results["faults"]["internal"] += len(fi)
                results["faults"]["external"] += len(fe)
                results["faults"]["defRefs"] += len(fd)
                ndoc = rec.get("citedDocExternal", 0)
                results["faults"]["externalBreakdown"]["citedDocuments"] += ndoc
                results["faults"]["externalBreakdown"]["notInIndex"] += len(fe) - ndoc
                results["notesExcluded"] += rec.get("notesExcluded", 0)
                tr = rec.get("tableRefs") or {}
                for kind in ("internal", "external", "defRefs"):
                    rows = tr.get(kind) or []
                    results["tableRefs"][kind] += len(rows)
                    results["tableRefs"]["total"] += len(rows)
                    for site, target in rows:
                        table_rows.append([gname, rec["chapter"], site, kind, target])
                for kind, fl in (("internal", fi), ("external", fe), ("defRefs", fd)):
                    for site, target in fl:
                        fault_rows[kind].append([gname, rec["chapter"], site, target])
                seen, dups = set(), set()
                for s in rec["sections"]:
                    if s.get("group") or s.get("rule"):
                        continue
                    k = (s["ctx"], s["label"])
                    if k in seen and s["label"]:
                        dups.add(k)
                    seen.add(k)
                for ctx, lab in sorted(dups):
                    dup_rows.append([gname, rec["chapter"], f"{ctx}:{lab}"])
                results["faults"]["duplicates"] += len(dups)
            lines.append("end MbLaw.Gen")
            path = os.path.join(outdir, "Gen", name + ".lean")
            with open(path, "w") as f:
                f.write("\n".join(lines) + "\n")
            shard_files.append(path)
    # EN/FR divergences (executable only), paired by source file
    div_rows = []
    for kind in ("acts", "regs"):
        en = {r["file"]: r for r in groups[f"en-{kind}"]}
        fr = {r["file"]: r for r in groups[f"fr-{kind}"]}
        for k in sorted(set(en) | set(fr)):
            if k not in en:
                div_rows.append([kind, k, "instrument only in French", "", ""])
                continue
            if k not in fr:
                div_rows.append([kind, k, "instrument only in English", "", ""])
                continue
            a, b = en[k], fr[k]
            sa = {(s["ctx"], s["label"]) for s in a["sections"]
                  if s["label"] and not s.get("group") and not s.get("rule")}
            sb = {(s["ctx"], s["label"]) for s in b["sections"]
                  if s["label"] and not s.get("group") and not s.get("rule")}
            for ctx, lab in sorted(sa - sb):
                div_rows.append([kind, k, "section only in English", f"{ctx}:{lab}", ""])
            for ctx, lab in sorted(sb - sa):
                div_rows.append([kind, k, "section only in French", "", f"{ctx}:{lab}"])
            ra = {t for _, t in a["internalRefs"]}
            rb = {t for _, t in b["internalRefs"]}
            for t in sorted(ra - rb):
                div_rows.append([kind, k, "internal ref target only in English", t, ""])
            for t in sorted(rb - ra):
                div_rows.append([kind, k, "internal ref target only in French", "", t])
    results["divergences"] = len(div_rows)
    results["shards"] = len(shard_files)
    with open(os.path.join(outdir, "results", "counts.json"), "w") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)
    for kind, rows in fault_rows.items():
        with open(os.path.join(outdir, "results", f"faults-{kind}.csv"), "w") as f:
            f.write("group,chapter,site,target\n")
            for r in rows:
                f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "duplicates.csv"), "w") as f:
        f.write("group,chapter,designation\n")
        for r in dup_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "divergences.csv"), "w") as f:
        f.write("kind,chapter,divergence,english,french\n")
        for r in div_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "table-refs.csv"), "w") as f:
        f.write("group,chapter,site,kind,target\n")
        for r in table_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    print(json.dumps(results, indent=1, ensure_ascii=False))
    return results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["parse", "emit", "all"])
    ap.add_argument("--out", default=".")
    ap.add_argument("--cache", default="src-data/cache.json")
    a = ap.parse_args()
    root = os.path.dirname(os.path.abspath(__file__)) + "/.."
    cache = None
    excluded = []
    if a.mode in ("parse", "all"):
        cache, excluded = collect(root)
        with open(os.path.join(root, a.cache), "w") as f:
            json.dump({"groups": cache, "excluded": excluded}, f, ensure_ascii=False)
        print(f"cache written: {a.cache}; excluded: {len(excluded)}", file=sys.stderr)
    if a.mode in ("emit", "all"):
        if cache is None:
            with open(os.path.join(root, a.cache)) as f:
                d = json.load(f)
            cache, excluded = d["groups"], d["excluded"]
        emit(cache, os.path.join(root, a.out) if a.out != "." else root, excluded)

if __name__ == "__main__":
    main()
