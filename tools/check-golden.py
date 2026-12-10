#!/usr/bin/env python3
"""Golden corpus check: the generator must reproduce, exactly,
the hand-written expected structure and references in golden/.

The golden files were written by hand from the raw official
source by an agent who is not the generator's author (see
golden/README.md). Manitoba golden files carry both languages
of one bilingual page: sectionsEn / sectionsFr (context, label,
subdivisions, definedTerms) and referencesEn / referencesFr
(site, kind, target-or-name). Subdivisions are counted the
golden way: indented clause blocks (ind1/ind2) plus definition
blocks; subsection rows and continuation paragraphs are not
counted (golden/README.md). Internal targets are compared as
full identities ("ctx:label") after the generator's resolution
rule (MODEL R3) is applied.

Scoped files (golden/fix-classes/) assert the generator's
records at their named sites, complete for those sites unless
the file's scope says otherwise. class7 (block attribution)
is a set of programmatic assertions stated in its cases.

    python3 tools/check-golden.py

Exit code 0 means every golden case matches. A failing case
blocks completion under the CHARTER's hard gate.
"""
import glob
import importlib.util
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "generate", os.path.join(ROOT, "tools", "generate.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

GOLDEN_SUB_KINDS = {"p", "cl", "sp", "scl", "def"}


def catalogue():
    with open(os.path.join(ROOT, "src-data", "catalogue.json")) as f:
        return json.load(f)


def find_file(cat, alias):
    """alias: "statute/A7" (chapter) or "regulation/19-99"
    (regulation number) -> (kind, catalogue item)."""
    kind, key = alias.split("/", 1)
    if kind == "statute":
        for it in cat["acts"]:
            if it["chapter"] == key:
                return "acts", it
    else:
        for it in cat["regs"]:
            if it["number"].replace(" ", "") == key.replace("-", "/", 1) \
                    or it["number"].replace(" ", "") == key:
                return "regs", it
    raise KeyError(alias)


def name_indexes(cat):
    """Name indexes per language, Acts only, as in
    generate.collect: catalogue titles plus the ActEn/ActFr
    meta names of every cached Act page."""
    indexes = {}
    for lang in ("en", "fr"):
        entries = []
        for it in cat["acts"]:
            path = os.path.join(ROOT, "src-data", "docs", "acts", it["file"])
            names = []
            if lang == "en":
                names = [gen.deinvert(it["title"])]
            if os.path.exists(path):
                with open(path, encoding="utf-8", errors="replace") as f:
                    meta = gen.page_meta(f.read())
                key = "ActEn" if lang == "en" else "ActFr"
                if meta[key]:
                    names.append(gen.strip_chapter_suffix(meta[key]))
            entries.append((it["chapter"], names))
        indexes[lang] = gen.build_name_index(entries)
    return indexes


def generator_view(cat, indexes, alias):
    """Parse one bilingual page and extract both languages,
    exactly as generate.collect does for that instrument."""
    kind, it = find_file(cat, alias)
    path = os.path.join(ROOT, "src-data", "docs", kind, it["file"])
    with open(path, encoding="utf-8", errors="replace") as f:
        html = f.read()
    views = {}
    for lang in ("en", "fr"):
        rec = gen.parse_page(html, lang)
        rec["_isreg"] = kind == "regs"
        if kind == "regs":
            rec["_enabling"] = it.get("act") or ""
            ef = gen._act_file(cat, it.get("act") or "")
            ep = None
            if ef:
                epath = os.path.join(ROOT, "src-data", "docs", "acts", ef)
                if os.path.exists(epath):
                    with open(epath, encoding="utf-8", errors="replace") as f2:
                        ep = gen.parse_page(f2.read(), lang)
            rec["_enablingLabels"] = ([x["label"] for x in ep["sections"]]
                                      if ep else [])
            en_item = next((a for a in cat["acts"]
                            if a["chapter"] == it.get("act")), None)
            rec["_enablingName"] = ""
            if en_item:
                if lang == "en":
                    rec["_enablingName"] = gen.deinvert(en_item["title"])
                elif ep is not None:
                    pass
            if lang == "fr" and ef:
                epath = os.path.join(ROOT, "src-data", "docs", "acts", ef)
                if os.path.exists(epath):
                    with open(epath, encoding="utf-8", errors="replace") as f2:
                        meta = gen.page_meta(f2.read())
                    rec["_enablingName"] = gen.strip_chapter_suffix(meta["ActFr"])
        else:
            rec["_enabling"] = ""
            rec["_enablingName"] = ""
            rec["_enablingLabels"] = []
        rec["_definedNames"] = gen.harvest_defined_names(rec, lang)
        internal, external, defrefs, cites = gen.extract_refs(
            rec, lang, indexes[lang])
        sections = []
        for s in rec["sections"]:
            sections.append({
                "context": s["ctx"], "label": s["label"],
                "subdivisions": sum(
                    1 for sub in s["subs"]
                    if sub.split(":", 1)[0] in GOLDEN_SUB_KINDS),
                "definedTerms": sorted(sub[4:] for sub in s["subs"]
                                       if sub.startswith("def:") and sub[4:])})
        refs = []
        for c in cites:
            r = {"site": c["site"], "kind": c["kind"]}
            if c["kind"] == "internal":
                rp = gen.resolve_pair(rec["sections"], c["site"], c["target"])
                r["target"] = (f"{rp[0]}:{rp[1]}" if rp else c["target"])
            elif c["kind"] == "external":
                r["name"] = c["name"]
            else:
                r["term"] = c["target"]
            refs.append(r)
        views[lang] = {"sections": sections, "refs": refs,
                       "notesExcluded": rec["notesExcluded"],
                       "cites": cites, "rec": rec}
    return views


def rkey(r):
    t = r.get("target") or r.get("name") or r.get("term")
    if r["kind"] == "internal" and t and ":" in t:
        t = t.split(":", 1)[1]
    return (r["site"], r["kind"], t)


def compare_sections(want, got, problems, lang):
    ws = [{"context": s["context"], "label": s["label"],
           "subdivisions": s["subdivisions"],
           "definedTerms": sorted(s.get("definedTerms", []))}
          for s in want]
    if ws != got:
        problems.append(f"sections[{lang}] differ: golden {len(ws)}, "
                        f"generator {len(got)}")
        for i, (a, b) in enumerate(zip(ws, got)):
            if a != b:
                problems.append(f"  first diff at {i}: golden {a} vs generator {b}")
                break
        if len(ws) != len(got):
            extra = [f"{s['context']}:{s['label']}" for s in got[len(ws):]][:6]
            missing = [f"{s['context']}:{s['label']}" for s in ws[len(got):]][:6]
            if extra:
                problems.append(f"  generator extra: {extra}")
            if missing:
                problems.append(f"  golden extra: {missing}")


def compare_refs_at(want_refs, got_refs, problems, lang, label,
                    sites=None, submultiset=False):
    # ctx-qualified golden internal targets ("schA-p1:1") must
    # match the generator's resolved identity exactly
    got_ids = {(r["site"], r["target"]) for r in got_refs
               if r["kind"] == "internal"}
    for r in want_refs:
        if r["kind"] == "internal" and ":" in (r.get("target") or ""):
            if (r["site"], r["target"]) not in got_ids:
                problems.append(f"{label}[{lang}]: ctx-qualified target "
                                f"{r['target']} at {r['site']} not resolved "
                                f"to that identity by the generator")
    if sites is not None:
        got_refs = [r for r in got_refs if r["site"] in sites]
    wc, gc = Counter(map(rkey, want_refs)), Counter(map(rkey, got_refs))
    if submultiset:
        missing = wc - gc
        if missing:
            problems.append(f"{label}[{lang}]: scoped records missing")
            for k in sorted(missing.elements())[:8]:
                problems.append(f"  missing: {k}")
        return
    if wc != gc:
        problems.append(f"{label}[{lang}] differ: golden {sum(wc.values())}, "
                        f"generator {sum(gc.values())}")
        for k in sorted((wc - gc).elements())[:8]:
            problems.append(f"  only golden: {k}")
        for k in sorted((gc - wc).elements())[:8]:
            problems.append(f"  only generator: {k}")


def check_pair_file(path, cat, indexes):
    with open(path) as f:
        want = json.load(f)
    views = generator_view(cat, indexes, want["alias"])
    problems = []
    for lang, sk, rk in (("en", "sectionsEn", "referencesEn"),
                         ("fr", "sectionsFr", "referencesFr")):
        if sk in want:
            compare_sections(want[sk], views[lang]["sections"], problems, lang)
        compare_refs_at(want[rk], views[lang]["refs"], problems, lang, "references")
    if "pairExpectation" in want:
        en_ids = {f"{s['context']}:{s['label']}" for s in views["en"]["sections"]}
        fr_ids = {f"{s['context']}:{s['label']}" for s in views["fr"]["sections"]}
        en_t = {r["target"] for r in views["en"]["refs"] if r["kind"] == "internal"}
        fr_t = {r["target"] for r in views["fr"]["refs"] if r["kind"] == "internal"}
        differing = sorted((en_ids ^ fr_ids) | (en_t ^ fr_t))
        if differing != sorted(want["pairExpectation"]["differing"]):
            problems.append(f"pair divergence differs: expected "
                            f"{want['pairExpectation']['differing']}, got {differing[:8]}")
    return problems


def check_scoped_file(path, cat, indexes):
    with open(path) as f:
        want = json.load(f)
    base = os.path.basename(path)
    views = generator_view(cat, indexes, want["alias"])
    problems = []
    for lang, sk, rk in (("en", "sectionsEn", "referencesEn"),
                         ("fr", "sectionsFr", "referencesFr")):
        if sk in want:
            if base.startswith("class1"):
                compare_sections(want[sk], views[lang]["sections"], problems, lang)
            else:
                got_by_id = {(s["context"], s["label"]): s
                             for s in views[lang]["sections"]}
                for ws in want[sk]:
                    gsec = got_by_id.get((ws["context"], ws["label"]))
                    if gsec is None:
                        problems.append(f"sections[{lang}]: golden section "
                                        f"{ws['context']}:{ws['label']} missing")
                    elif (gsec["subdivisions"] != ws["subdivisions"]
                          or gsec["definedTerms"] != sorted(ws.get("definedTerms", []))):
                        problems.append(
                            f"sections[{lang}]: {ws['context']}:{ws['label']} "
                            f"golden {ws['subdivisions']} subdivs "
                            f"{sorted(ws.get('definedTerms', []))} vs generator "
                            f"{gsec['subdivisions']} {gsec['definedTerms']}")
        if rk not in want:
            continue
        sites = {r["site"] for r in want[rk]}
        if base.startswith("class1"):
            # complete for Schedule A references only
            sites = {s for s in sites if s.startswith("sch")}
            compare_refs_at(want[rk], views[lang]["refs"], problems, lang,
                            "references", sites=sites)
        elif base.startswith("class3"):
            # complete for the citing provision (3), which sits
            # inside the whole section's records: sub-multiset,
            # plus the forbidden internal records for the six
            # Criminal Code provisions
            compare_refs_at(want[rk], views[lang]["refs"], problems, lang,
                            "references", submultiset=True)
            six = {"320.13", "320.14", "320.15", "320.16", "320.17", "320.18"}
            bad = [r for r in views[lang]["refs"]
                   if r["site"] == "body:242.3" and r["kind"] == "internal"
                   and r.get("target", "").split(":")[-1] in six]
            if bad:
                problems.append(f"class3[{lang}]: forbidden internal records: {bad[:4]}")
        elif base.startswith("class6"):
            compare_refs_at(want[rk], views[lang]["refs"], problems, lang,
                            "references", sites=sites)
        else:
            compare_refs_at(want[rk], views[lang]["refs"], problems, lang,
                            "references", sites=sites)
    if "pairExpectation" in want:
        # scoped pair: internal target sets at the file's sites
        diffs = set()
        for lang_a, lang_b, rk in (("en", "fr", "referencesEn"),):
            sites = {r["site"] for r in want[rk]}
            ta = {r["target"] for r in views[lang_a]["refs"]
                  if r["kind"] == "internal" and r["site"] in sites}
            tb = {r["target"] for r in views[lang_b]["refs"]
                  if r["kind"] == "internal" and r["site"] in sites}
            diffs |= ta ^ tb
        if sorted(diffs) != sorted(want["pairExpectation"]["differing"]):
            problems.append(f"pair divergence differs: expected "
                            f"{want['pairExpectation']['differing']}, got {sorted(diffs)[:8]}")
    return problems


def check_class7(path, cat, indexes):
    problems = []
    # (a) M.R. 19/99 note blocks: 55 across both columns
    v = generator_view(cat, indexes, "regulation/19-99")
    total = v["en"]["notesExcluded"] + v["fr"]["notesExcluded"]
    if total != 55:
        problems.append(f"class7: 19/99 note blocks counted {total}, golden 55")
    # (b) Adoption Act: no sections 131-134
    v = generator_view(cat, indexes, "statute/A2")
    for lang in ("en", "fr"):
        bad = [s for s in v[lang]["sections"]
               if s["label"] in ("131", "132", "133", "134")]
        if bad:
            problems.append(f"class7: A2[{lang}] has phantom NOTE sections {bad[:4]}")
    # (c) Hague Convention Act: body 1-11, schedule articles 1-48,
    # body citations of the Convention external, s.9 carries none
    v = generator_view(cat, indexes, "statute/A3")
    for lang in ("en", "fr"):
        body = sorted((s["label"] for s in v[lang]["sections"] if s["context"] == "body"),
                      key=lambda x: [int(p) for p in x.split(".")])
        if body != [str(i) for i in range(1, 12)]:
            problems.append(f"class7: A3[{lang}] body labels {body}")
        sch = sorted((s["label"] for s in v[lang]["sections"] if s["context"] != "body"),
                     key=lambda x: int(x))
        if sch != [str(i) for i in range(1, 49)]:
            problems.append(f"class7: A3[{lang}] schedule labels {sch[:8]}... "
                            f"({len(sch)} sections)")
        cites = v[lang]["cites"]
        at2 = [c for c in cites if c["site"] == "body:2" and c["kind"] == "external"
               and c["target"] == "45" and "Convention" in c["name"]]
        if not at2:
            problems.append(f"class7: A3[{lang}] body:2 has no external "
                            f"Convention citation of Article 45")
        at5 = sorted(c["target"] for c in cites
                     if c["site"] == "body:5" and c["kind"] == "external"
                     and "Convention" in c["name"])
        if at5 != ["15", "16", "17", "18", "19", "20", "21"]:
            problems.append(f"class7: A3[{lang}] body:5 Convention targets {at5}")
        at9 = [c for c in cites if c["site"] == "body:9"]
        if at9:
            problems.append(f"class7: A3[{lang}] body:9 (NOTE row) has "
                            f"{len(at9)} references, expected none")
        insch = [c for c in cites if c["kind"] == "internal"
                 and c["site"].startswith("sch")]
        if not insch:
            problems.append(f"class7: A3[{lang}] has no internal references "
                            f"inside the reprinted Convention")
    return problems


def main():
    cat = catalogue()
    indexes = name_indexes(cat)
    failures = 0
    total = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "golden", "*.json"))):
        total += 1
        try:
            problems = check_pair_file(path, cat, indexes)
        except FileNotFoundError as e:
            problems = [f"source document not cached yet: {e.filename}"]
        if problems:
            failures += 1
            print(f"FAIL {os.path.basename(path)}")
            for p in problems:
                print(" ", p)
        else:
            print(f"PASS {os.path.basename(path)}")
    for path in sorted(glob.glob(os.path.join(ROOT, "golden", "fix-classes", "*.json"))):
        total += 1
        try:
            if os.path.basename(path).startswith("class7"):
                problems = check_class7(path, cat, indexes)
            else:
                problems = check_scoped_file(path, cat, indexes)
        except FileNotFoundError as e:
            problems = [f"source document not cached yet: {e.filename}"]
        if problems:
            failures += 1
            print(f"FAIL fix-classes/{os.path.basename(path)}")
            for p in problems:
                print(" ", p)
        else:
            print(f"PASS fix-classes/{os.path.basename(path)}")
    print(f"golden: {total - failures}/{total} pass")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
