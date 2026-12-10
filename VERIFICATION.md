# Verification record: Lean Manitoba Law

This file holds the generator's side of the record. The
independent verifier's recount and the judge's verdict are
added by them, in their own sections, when they run.

## Generator's record

- Source: Manitoba Laws, https://web2.gov.mb.ca/laws/.
  1,612 documents cached by tools/fetch.py (517 C.C.S.M.
  Acts, 1,095 consolidated regulations); the fetch log ends
  "done: 1612 ok, 0 bad". Fetched December 9 to 10, 2026.
  The HTML is unofficial; only the bilingual PDF of an Act
  is official.
- Generation: `python3 tools/generate.py all` over the full
  cache. Headline counts are in results/counts.json and are
  quoted in README.md from that file only:
  - instruments: 517 Acts and 1,095 regulations, each in
    English and French (3,224 language records)
  - sections: 90,687 (45,348 English, 45,339 French)
  - subdivisions: 411,960
  - references: 53,923 internal, 19,752 external, 506
    definition references; table references 294 (115
    internal, 176 external, 3 definition references)
  - faults: 1,654 internal, 5,377 external (5,249 named
    instrument not in the index, 128 cited documents), 186
    definition references; duplicates 13; English/French
    divergence rows 1,755
  - note blocks excluded from extraction: 40,274
  - generated Lean: 44 shards under Gen/, 9,672 theorems
- Golden corpus: `python3 tools/check-golden.py` reports
  7 of 8 files passing (pair-a7 and fix-classes class1,
  class2, class3, class5, class6, class7). The one failing
  file is fix-classes/class4, and the failure is a recorded
  disagreement, not a parser defect the generator will
  silently absorb:
  - Instrument: M.R. 19/99, s.6, both languages.
  - The generator records five external citations at s.6:
    sections 31, 26, 13, and 33 of The Adoption Act, and
    section 16 of The Child and Family Services Act.
  - The golden file's own notes list the same five
    citations. Its reference records at body:6 hold four:
    three Adoption Act records, not four.
  - The raw text was checked directly: s.6, clauses (a)(ii),
    (c), (e), and (f), cites "section 31 of the Act",
    "subsection 26(2) of the Act", "section 13 of the Act",
    and "section 33 of the Act" (with "Act" defined in the
    regulation as The Adoption Act), plus "section 16 of
    The Child and Family Services Act" in clause (e).
  - The generator follows the raw text. The golden file was
    not edited. The disagreement is also recorded in
    MODEL.md (Test status) and CHARTER.md (unit record).
- Measurements: the sample files are drawn and filed; the
  hand-judging is done with the coordinator and the auditor
  and is pending as of this writing.
  - Precision: results/precision-sample.csv, 200 rows,
    stratified 40 per class, seed 20261222,
    tools/precision.py. No precision figure is stated
    anywhere in this repo until the judging is done.
    Precision is overall extraction precision only; it is
    not the noise rate of any fault list.
  - Fault composition: results/fault-sample.csv, 200 rows
    sampled from the internal fault list itself, seed
    20261223, tools/measure_faults.py.
  - Inverse check: results/inverse-sample.csv, 100 rows
    from a pool of 220 name-attached resolved internal
    citations, seed 20261224, tools/measure_inverse.py.
- Build: `lake build MbLaw` succeeded, and all 44 shards
  pass the kernel check (`lake env lean` exits 0 for each):
  44 PASS lines, no FAIL, in results/build-log.txt. The run
  completed in two passes: the first build-all run stopped
  after 16 shards when its shard process was killed under
  memory pressure from other work on this shared machine;
  the remaining 28 shards were re-run solo, sequentially,
  and all passed. The note in the build log records this.
  No shard failed on its content in either pass.
- One repair outside the generator: MbLaw/Basic.lean as
  delivered did not compile. Line 88 read
  `| ':' :: _ => some rest`, where `rest` is not bound by
  that pattern; the build failed with "Unknown identifier
  `rest`". The generator repaired it to
  `| ':' :: rest => some rest`, the reading the surrounding
  code (targetPair's use of afterColon) requires. No
  definition's meaning changed; every other line of
  Basic.lean is as delivered. This is flagged here and in
  the generator's report to the coordinator, whose file it
  is.

## Generator's record: model audit fix cycle (Dec 10, 2026)

The record above is the first build's. The model audit of
that build (MODEL-AUDIT.md) measured precision 0.96
(192/200; results/precision.json), fault composition
(genuine 10.0 percent, misread 74.5 percent, missed 12.5
percent, unclear 3.0 percent; results/fault-verdicts.json),
and the inverse check (23 of 100 sampled name-attached
resolved internal citations really other-instrument
citations, a floor of about 51 of the 220 pool;
results/inverse-verdicts.json). Its FIX REQUIRED findings
(2, 6, 7, 8, 9, 10, 11, 12) were fixed in the generator;
each fix is stated in the MODEL.md rule it changed (T1, T3,
I3, I4, I5, I6, R6, R9a, R10, R11, R12). The corpus was
regenerated with `python3 tools/generate.py all`:

- Headline counts (results/counts.json, quoted in README.md
  from that file only):
  - instruments: unchanged, 517 Acts and 1,095 regulations
    per language (3,224 language records)
  - sections: 90,713 (45,362 English, 45,351 French), plus
    372 whole-unit group identities and 281 in-section
    rule-list identities carried in the index and counted
    separately
  - subdivisions: 412,157
  - references: 54,899 internal, 19,061 external, 506
    definition references; table references 294 (102
    internal, 189 external, 3 definition references)
  - faults: 798 internal, 4,955 external (4,699 named
    instrument not in the index, 256 cited documents), 186
    definition references; duplicates 13; English/French
    divergence rows 1,091
  - note blocks excluded from extraction: 40,278
- Named audit cases, checked against the new generated
  files: M.R. 553/88 internal faults 132 to 6 (whole-rule
  citations resolve against group identities); M.R. 246/2004
  s.19.9 records only s.26 external to the Chicken Broiler
  Quota Order, its own ss.19.x internal, both languages;
  c. O37's "of that Act" citations resolve to The Oil and
  Gas Act (c. O34); M.R. 13/2009's "règle 17" and M.R.
  86/2004's rules resolve against the rules context; The
  Survivorship Act (c. S250) parses to 5 sections; the CISG
  Act (c. S11) carries Article 50; The Election Act (c. E27)
  s.123 carries no records from its overview NOTE; the
  FMVSS 571.218 internal target is gone; M.R. 30/2026's
  table references stand at 110 French to 1 English (a
  source layout property, disclosed in README, Limits).
- Golden corpus: `python3 tools/check-golden.py` reports
  8 of 8 files passing. The class4 disagreement recorded
  above was resolved by the golden author, who corrected
  the file to the five citations the raw text carries; the
  generator was not changed for it. The check was re-run
  after every generator change in this cycle.
- Measurements: the audit's verdict files stand as the
  record of the first build and are not reused for this
  one. The auditor re-draws and re-judges the precision,
  fault-composition, and inverse samples on this build with
  fresh seeds.
- Build: `lake build MbLaw` succeeded, and `sh
  tools/build-all.sh` checked every shard sequentially:
  44 PASS lines, no FAIL, ending "BUILD-ALL DONE", in
  results/build-log.txt. The generated shards hold 9,672
  theorems. No shard was killed or re-run in this cycle.
  No `sorry`, no `native_decide` anywhere in Gen/ or
  MbLaw/.

## Generator's record: defined-name fix cycle (Dec 10, 2026)

The auditor's re-measurement of the second build
(MODEL-AUDIT.md, "Re-measurement and fix check") measured
precision 0.965, fault composition genuine 20.0 percent /
misread 77.0 percent / missed 0.0 percent / unclear 3.0
percent, and an inverse floor that had risen to about 100
of a 228-row pool (44 of 100 sampled name-attached resolved
internal citations really other-instrument citations, 35 of
the 44 silent). This cycle fixed the defined-name family
behind that measurement, in the generator only:

- The confirmed mechanism of the French «Loi» miss has two
  halves, both stated in MODEL.md rule R10. (1) The
  definition harvest never recorded «Loi»: a French
  definition prints the term with its own quotation marks
  and the parser's italic wrap adds a second pair, so the
  paragraph opens "« «Loi» » La «Loi sur ...».", the term
  pattern read only to the first », and the direct-object
  test failed on the " » La ..." that remained. The English
  form failed the same test from the other side: in ""Act"
  means «The Retail Sales Tax Act»;" the text before the
  italic name is the defining verb alone, and the verb
  stripper expects a following space. Both languages fell
  back to the catalogue enabling Act, which matches the
  defined Act only where the two coincide. (2) The citation
  itself often never reached the name: Manitoba's French
  text prints a subdivision designator without its opening
  parenthesis ("alinéa 4(1)d)", "alinéas 3(30.1)a) et
  3(31)b)", "3(1)w.1)(iii)") and repeats a list's keyword
  with its article ("ou au sous-alinéa ...", "et les
  articles ...", "et l'alinéa ...", "ou du paragraphe
  ..."), and either form, sitting between the number and
  "de la «Loi»", broke the list span so the trailing-name
  pattern never fired and the bare pass recorded the number
  internal. The list pattern now carries both forms, the
  keyword set carries "sous-alinéa" and "sous-paragraphe",
  a list may join its last items with "ainsi que", and a
  letter designator carrying digits ("r.1)", "w.1)") is
  dropped by the list splitter as a designator, not read
  as a provision. The auditor's R9a hypothesis explains a
  residue (companion items in «Loi» paragraphs), not the
  dominant form; the residue stands under R9a's tradeoff.
- Defined-as-range terms (MODEL.md rule R10): a term
  defined as a range of the Act's provisions ("Prompt
  Payment Division" in M.R. 113/2024, defined as ss.79 to
  125 of The Builders' Liens Act; French "section sur le
  paiement rapide") is harvested as an Act-family name when
  the range is the definition's direct object, so citations
  "of the <term>" record through the Act family, never
  internal. Such a claim does not become its paragraph's
  strong governor (M.R. 113/2024 s.1's own "subsection
  6(1)" stays internal, as before). M.R. 113/2024 carries
  0 internal faults on this build (21 rows on the second
  build).
- M.R. 246/2004 s.19.1: the mechanism is a governor form,
  not the defined-name mechanism. The English lead-in names
  the Chicken Broiler Quota Order by number and opens its
  list in the same paragraph ("... M.R. 228/2006, referred
  to in subsection (3) are as follows:"), and a
  regulation-by-number lead-in governor (MODEL.md rule R9)
  now records the English list external to 228/2006. The
  French lead-in names no instrument and the naming
  paragraph sits above intervening clauses citing the
  host's own ss.19.x, so the French list (9 rows) still
  records internal; it is disclosed in the README limits,
  not fixed.
- Checked against the auditor's own inverse sample
  afterwards: 30 of the 44 misresolved rows now record
  external; the 14 that remain are companion-item and
  anaphoric forms (M.R. 150/2012 s.1's exception list,
  M.R. 164/2014 s.5's "de la même loi" list and s.7's bare
  third paragraph, c. I63 s.7's "ses articles 49 et 52",
  and four like them), none of them the trailing «Loi»
  form.
- Disclosed, not fixed (README, Limits, with the auditor's
  second-build sizes): M.R. 67/99 enabling-Act
  parenthetical lists (25), M.R. 139/2000 s.4's second
  Insurance Act list (25; the list fixes reached part of
  it, 7 rows stand), c. C308 s.2 (22), M.R. 99/2015's
  coming-into-force clause (22; on this build the list
  records external to The Police Services Act and no rows
  stand), the Northern Affairs preamble quotations of
  c. N100 at frontmatter (17), M.R. 163/2018's "section 181
  certificate" class (27, unclear), and the French half of
  M.R. 246/2004 s.19.1 (9).
- Headline counts (results/counts.json, quoted in README.md
  from that file only):
  - instruments: unchanged, 517 Acts and 1,095 regulations
    per language (3,224 language records)
  - sections: 90,713 (45,362 English, 45,351 French), plus
    372 whole-unit group identities and 281 in-section
    rule-list identities, as before
  - subdivisions: 412,157
  - references: 54,619 internal, 19,406 external, 506
    definition references; table references 294 (102
    internal, 189 external, 3 definition references)
  - faults: 645 internal, 4,727 external (4,593 named
    instrument not in the index, 134 cited documents), 186
    definition references; duplicates 13; English/French
    divergence rows 964
  - note blocks excluded from extraction: 40,278
- Golden corpus: `python3 tools/check-golden.py` reports
  8 of 8 files passing. The check was re-run after every
  generator change in this cycle; no golden instrument's
  records changed, and no golden file was edited.
- Build: `lake build MbLaw` succeeded, and `sh
  tools/build-all.sh` checked every shard sequentially:
  44 PASS lines, no FAIL, ending "BUILD-ALL DONE", in
  results/build-log.txt. The generated shards hold 9,672
  theorems. No shard was killed or re-run in this cycle.
  No `sorry`, no `native_decide` anywhere in Gen/ or
  MbLaw/.
- Measurements: the auditor re-draws and re-judges the
  precision, fault-composition, and inverse samples on this
  build with fresh seeds. The second build's verdict files
  in results/ and the first build's under
  results/first-build/ stand as their builds' records and
  were not touched.

## Independent verifier

(Pending. The verifier's recount goes here.)

## Judge (December 10, 2026)

Judge: independent judge, separate from the generator, the
model auditor, and the verifier. I ruled from the evidence in
this repo only: CHARTER.md, MODEL.md, MODEL-AUDIT.md (all
dated sections), the verifier's dated section above,
README.md, LICENSE, results/counts.json, results/status.json,
.github/workflows/lean.yml, golden/README.md, plus
CONTRIBUTING.md, the .github templates, lean-toolchain,
lakefile.toml, tools/make_status.py, and
results/build-log.txt, which I read or counted directly.

### Unit 1. Structure and reference layer: PASS

Evidence: lean-toolchain pins `leanprover/lean4:v4.23.0`;
lakefile.toml declares the `MbLaw` library target on core
Lean only, with no Mathlib dependency anywhere in the record.
The verifier's check 4 found every shard theorem in the
position-based check form (`internalFaults` /
`externalFaults` / `defRefFaults` over (site, target,
position) triples), proved by plain `decide`, 9,672 theorems,
and no `sorry` and no `native_decide` in any Lean file.
results/build-log.txt carries 44 PASS lines, no FAIL, and
ends "BUILD-ALL DONE", matching the generator's record for
the defined-name fix cycle (44 of 44 shards PASS).

### Unit 2. Golden gate: PASS

Evidence: golden/README.md states the corpus was
hand-written from the raw official HTML by an author who is
not the generator author, and its case list covers every
block type in the charter's list: numbering restart
(class 1, M.R. 19/99 Schedule A Parts 1 and 2), trailing-name
list (class 2), lead-in list (class 3), defined name
(class 4), cited document (class 5), combined labels
(class 6), block attribution including NOTE rows and
reprints (class 7), and a complete small instrument
(pair-a7). The verifier's check 3 and the auditor's
third-build section both record 8 of 8 files passing on the
final generator, exit code 0. The one correction is
justified from the raw text on the record: golden/README.md,
"Corrections", shows M.R. 19/99 s.6 cites sections 31, 26,
13, and 33 of The Adoption Act and section 16 of The Child
and Family Services Act in clauses (a)(ii), (c), (e), and
(f); the golden file's own notes listed all five, its
records held four, the missing "section 13 of the Act"
record was a transcription drop, and the correction was made
from the cached raw source, not from generator output. The
generator was not changed for it.

### Unit 3. Federal lessons gate: PASS

Evidence: MODEL-AUDIT.md, first section, "Rulings on the
four federal lessons", rules on each lesson explicitly:
lesson 1, misattributed block references (T rules hold with
one leak, findings 1 and 2); lesson 2, combined and ranged
labels (NO ISSUE, finding 3: 1,755 divergence rows scanned,
0 artefacts, with block attribution running before
splitting per MODEL.md B7); lesson 3, table references as
their own class (the separate class holds, finding 4: 294
table references outside the main classes); lesson 4,
section identity with restart ((context, label) holds,
finding 5: 212 records with repeated labels kept distinct;
two indexing gaps under it, finding 6). On the provisional
headline rule: the first generator record states no
precision figure was stated anywhere until the judging was
done, the auditor's first summary states the headline fault
counts stay provisional until the FIX REQUIRED findings were
acted on and the samples re-judged, and the README's final
numbers are the third build's, published only after the two
re-measurements. No headline number stands on the record as
final before the gate cleared.

### Unit 4. Model audit disposition: PASS

Evidence: the auditor's third-build section
(MODEL-AUDIT.md, "Re-measurement after the defined-name fix
cycle") records the disposition of every finding: findings
2, 6, 9, 10, 11, and 12 fixed; finding 7 fixed in its
dominant forms with its residue disclosed in the README
limits with measured sizes; finding 8 fixed at its named
sites with a small governor residue measured in the
precision sample (3 of 200); findings 4, 13, and 16
disclosed; findings 1, 3, 5, 14, and 15 no issue. The
auditor's summary states no model-audit finding remains open
in its original form. The two stale sizes the auditor
flagged are corrected in the current README limits
(M.R. 67/99 at 23 rows, M.R. 163/2018 at 26 rows), matching
the current fault list the verifier spot-checked. The final
measurements stand on the record with their seeds:
precision 0.945 (189 of 200, seed 20270201); fault
composition 25.0 percent genuine (seed 20270202, projected
genuine count about 161 of 645, the same genuine core as
both earlier builds); inverse floor about 28 in a pool of
165 (seed 20270203, down from about 100 of 228 on the second
build). All three figures are stated in the README with the
same values.

### Unit 5. Verifier unit: PASS

Evidence: the verifier's dated section states its own
parser was written from the raw source cache and MODEL.md,
and that it did not import, run, or read
tools/generate.py. The proved layer reproduced exactly:
faults-internal.csv 645 rows exact, faults-external.csv
4,727 rows exact (including the 134 cited-document and 4,593
not-in-index breakdown), faults-defRefs.csv 186 rows exact,
the duplicates list and the 964 divergence rows reproduced,
and every headline count in results/counts.json matched from
the Lean data.

Finding (1), the README Income Tax Act trace gap: CLOSED.
I re-checked the current README text. The Results section
now gives the federal Income Tax Act as "70 English fault
rows under its own name, 62 French under "Loi de l'impôt sur
le revenu"", the fault-CSV counts the verifier named, in the
same fault-count company as its neighbours, and no longer
the 145 and 543 record counts from src-data/citations.json.
The measurement passages around it state the measured
composition of this build (25.0 percent genuine on the
third-build sample; inverse floor about 28 in a pool of 165)
as results, not as work to come. The finding is closed.

Finding (2), the raw-HTML recount residuals: the unit
PASSES on this record. The residuals (sections +196,
subdivisions +1,678, notes -134, group identities 508
against 372 and rule identities 42 against 281 by the
verifier's own broader and narrower approximations, and a
duplicates superset whose 37 extra rows sit in named
classes: the I3 relabel, unopened schedule-part contexts,
and repeated body rows) are attributed by the verifier
itself to ambiguity in MODEL.md's written rules and to
verifier-side approximations, not to generator error, and
on the instruments checked row by row the two readings agree
exactly or differ only in those classes. The lost raw-text
reference recount is a real gap in the verifier's own
coverage, and it is stated plainly in its section; the
reference classes were instead verified by independent
reproduction from the Lean data, which matched exactly on
every list and count, so the proved layer does not rest on
the generator's word. On disclosure: the residuals are
named with their sizes and classes in the verifier's section
of this file, which the README links as the verification
record, and the underlying classes (schedule-part contexts,
the mechanical group rule, duplicate restart artefacts) are
described in the README limits and MODEL.md. That is
adequate disclosure for a residual the verifier attributes
to its own approximations and to rule ambiguity; the
residuals are not a hidden defect in the published data.
Naming the two headline deltas (+196 sections, +1,678
subdivisions) in the README limits at its next revision
would make the disclosure easier to find, and I record that
as a note, not as a condition of this unit passing.

### Unit 6. Licence unit: PASS

Evidence: LICENSE and the README License section both quote
Manitoba's terms: copies "without charge and without
requesting permission" for "study or research, or for use in
legal proceedings or for providing legal advice", and no
copies "for any other purpose without first obtaining the
written consent of King's Printer". Both state the research
reading in plain words (a public, non-commercial research
artifact that formalizes the law for study, with the
analysis published so others can study it). Both state
written consent was NOT sought, in those words. Both state
the maintainer will respond promptly to any objection from
King's Printer for Manitoba, including removing material if
required. Neither claims Manitoba granted a licence; both
state the opposite expressly. The verifier's check 6 reached
the same result. The record matches charter unit 10 exactly.

### Unit 7. Contributor surface: PASS

Evidence: CONTRIBUTING.md exists and states the ground rules
(model decisions in MODEL.md first, golden corpus must pass,
no sorry or native_decide, numbers from generated files
only). The README carries a Contributing section in the same
terms and points to CONTRIBUTING.md. .github holds
ISSUE_TEMPLATE/defect-report.md,
ISSUE_TEMPLATE/model-audit-finding.md, and
PULL_REQUEST_TEMPLATE.md, in the Ontario/Alberta form
(defect report naming instrument, section, repo text, and
official text; audit finding naming the class, the sample,
and a proposed disposition; pull request template requiring
golden, MODEL.md, and build evidence).

### Unit 8. CI unit: PASS on the workflow file, with a post-push condition

Evidence: .github/workflows/lean.yml exists and is correct
as written: it triggers on push to main and on
pull_request; it builds the MbLaw library target with
leanprover/lean-action@v1 (build-args "MbLaw"); it runs a
sorry and native_decide scan over MbLaw/ that fails the run
on a hit; and it kernel-checks the two smoke shards
Gen/en-regs-01.lean and Gen/fr-acts-01.lean with
`lake env lean`. Its header states honestly what a green run
does and does not prove (smoke subset only; the full shard
verification is the recorded local run). The green run on
the pushed HEAD cannot be checked from this record: it is a
post-push coordinator check, and completion of the run
depends on the coordinator confirming that green run after
the push, alongside remote HEAD equalling local HEAD
(charter predicate 7).

### Unit 9. Status file unit: PASS

Evidence: results/status.json exists and carries every
required field: jurisdiction "manitoba", repo
"lean-manitoba-law", claim issue (repo
richardsondx/lean-canadian-law, number 31), build_state
"complete", lean_version "4.23.0", lake_version "5.0.0",
counts_file "results/counts.json", shards 44, build_result
"44 PASS, 0 FAIL", verifier_verdict "PASS WITH FINDINGS",
judge_verdict "pending", and updated_at
"2026-12-10T16:58:41Z". tools/make_status.py generates it
from the run's records (counts.json for the shard count,
build-log.txt for the build result, VERIFICATION.md for the
two verdicts) with no hand-typed numbers. Its judge_verdict
reads "pending" because this ruling was not yet in
VERIFICATION.md when it last ran; the coordinator re-runs
the generator after this section lands, and that re-run is
what records the verdict below.

### Overall judge verdict
COMPLETE WITH NOTES

Reasons. Every unit passes on the repo's own record. The
proved layer is exact under two independent checks (the
auditor's three judged measurement passes and the verifier's
exact reproduction of every fault list, the duplicates, the
divergences, and the headline counts from the Lean data);
the golden corpus passes 8 of 8 with its one correction
justified from the raw text; every model-audit FIX REQUIRED
finding is fixed or disclosed in the README limits with a
measured size, and the final measurements (precision 0.945,
fault composition 25.0 percent genuine, inverse floor about
28 in a pool of 165) stand on the record; the licence record
matches the charter's required form exactly; and the
contributor surface, CI workflow, and status file are
present and correct. The notes, none of which blocks the
units above: (1) completion depends on the post-push
coordinator check in unit 8, a green CI run on the pushed
HEAD and remote HEAD equalling local HEAD; (2) the status
file's judge_verdict updates only when the coordinator
re-runs tools/make_status.py after this section lands;
(3) the verifier's raw-HTML recount residuals are adequately
disclosed in this file's verifier section, and naming the
two headline deltas in the README limits at its next
revision is recommended, not required.

## Independent verifier (December 10, 2026)

Verifier: independent verifier, separate from the generator and the
model auditor. Method: my own parser written from the raw source
cache (`src-data/docs/`, English in `div.regcol-e`, French in
`div.regcol-f`) and MODEL.md's rules; I did not import, run, or read
`tools/generate.py`. A service restart wiped my scratch files late
in the run; the raw-HTML reference extractor's final rerun was lost
with them, so reference totals and fault lists were also reproduced
from the published Lean data (`Gen/*.lean` plus `MbLaw/Index.lean`)
using my own implementation of the fault semantics stated in
`MbLaw/Basic.lean`. Both routes are reported; neither uses the
generator.

### 1. Full recount

From the raw HTML, my parser's totals beside `results/counts.json`:

- Instruments: 517 English Acts, 517 French Acts, 1,095 English
  regulations, 1,095 French regulations (3,224 records). Exact.
- Sections: mine 90,909 (45,460 English, 45,449 French) against
  90,713 (45,362, 45,351). Difference +196 (+0.22 percent).
- Subdivisions: mine 413,835 against 412,157. Difference +1,678
  (+0.41 percent).
- Note blocks excluded: mine 40,144 against 40,278. Difference
  -134.
- The section and subdivision residuals sit in documented edge
  forms where MODEL.md's text underdetermines the exact reading:
  schedule-part contexts inside schedules whose part headings my
  parser did not open in every file, the I3 heading-relabel case,
  I4 old-format guards on quoted front text, and reprint schedules
  whose following-row text the generator sites by context alone.
  I name this as an ambiguity in the written rules, not as a
  generator error: on the instruments I checked row by row (the
  Age of Majority Act, The Intercountry Adoption (Hague
  Convention) Act, The Survivorship Act, M.R. 19/99, M.R. 109/93)
  my parser and the published data agree exactly or differ only
  in those classes.
- Whole-unit (group) identities: my I5 approximation counted 508
  against 372 published; my rule counted a group label in any
  context carrying ten two-digit decimal provisions, which is
  broader than the generator's flagging. In-section rule-list
  identities: my I6 approximation counted 42 against 281; I
  counted only paragraph-initial Rule heads in strict order,
  narrower than the lead-in-based reading. Both are stated here
  as verifier-side approximations that do not reproduce the
  published figures; the published figures are not contradicted
  by any raw-text case I checked.
- Duplicates within the same context: my parser found 50
  identity rows. All 13 published rows are among them. The 37
  extra rows are in named classes: c. S11 `sch:5` in both
  languages (the I3 Article 50 relabel, which my parser does not
  implement); M.R. 19/99 `schA:1` and `schA:2` and M.R. 27/2002
  `schA:1` to `schA:8` in both languages (schedule-part contexts
  `schA-p1`/`schA-p2` not opened); M.R. 28/2004 `body:1` to
  `body:6` in both languages and M.R. 113/2024 `body:1` in both
  languages (repeated body rows my parser reads as second
  sections); M.R. 109/89 `schA:1` in French (the published list
  carries the English row only).
- Reference totals recomputed from the Lean data (not from raw
  HTML, for the reason stated above): internal 54,619, external
  19,406, definition references 506, subdivisions 412,157, and
  91,366 section records in `Gen/` (90,713 printed sections plus
  the 372 group and 281 rule identities the counts keep
  separate). Every figure matches `counts.json` exactly.
- Divergences recomputed from the Lean data: section identities
  in English only 10, in French only 0 (excluding `rules`-context
  identities); internal reference targets, compared by label
  after any context prefix, in English only 657, in French only
  297. Total 964, matching `counts.json` and
  `results/divergences.csv` exactly. A plain reading that counts
  `rules`-context identities as sections, or compares raw
  context-prefixed targets, gives different numbers; the
  published method is the one stated here.
- Table references: `results/table-refs.csv` is internally
  consistent with `counts.json` (102 internal, 189 external, 3
  definition references, 294 total), and the M.R. 30/2026 split
  in the README (110 French to 1 English) matches the CSV. My
  independent HTML table extraction did not complete (see the
  method note), so the table class is verified for consistency,
  not independently recounted.

Verdict on check 1: PARTIAL PASS. Instruments exact; sections,
subdivisions, and notes within half a percent with the residuals
named above; reference totals, divergences, and duplicates of
record reproduced exactly from the Lean data.

### 2. Fault lists

Recomputed from the Lean data with my own implementation of
`internalFaults`, `externalFaults`, and `defRefFaults` as defined
in `MbLaw/Basic.lean` (position lookup against the instrument's
section identities, the same-language index in
`MbLaw/Index.lean`, and the instrument's defined terms), and
compared as multisets of (group, chapter, site, target) rows:

- `results/faults-internal.csv`: 645 rows. Exact match.
- `results/faults-external.csv`: 4,727 rows. Exact match. The
  breakdown also checks: 134 cited-document faults (the sum of
  the per-instrument cited-document counters) and 4,593
  not-in-index faults.
- `results/faults-defRefs.csv`: 186 rows. Exact match.

Independently, the fault lists stated in the shards' theorems
themselves also equal the three CSVs exactly, row by row.

Verdict on check 2: PASS, exact on all three lists.

### 3. Golden corpus

`python3 tools/check-golden.py` (the checker on disk carries a
hyphen, not the underscore in my brief): 8 of 8 files pass
(pair-a7 and fix-classes class1 through class7), exit code 0.

Verdict on check 3: PASS.

### 4. Build

`results/build-log.txt` carries 44 PASS lines and no FAIL, and
ends "BUILD-ALL DONE". The shard list in the log matches the
`Gen/` directory listing exactly (44 files). Spot checks of
`Gen/en-acts-01.lean`, `Gen/en-regs-05.lean`, and
`Gen/fr-regs-10.lean`: every theorem is in the position-based
form (`internalFaults` / `externalFaults` / `defRefFaults`
applied to an instrument whose references are (site, target,
position) triples), proved by plain `decide`. Across all shards,
9,672 theorems, and every one is proved by `decide` (no other
proof term appears). A grep of the whole repo's Lean files
(`Gen/`, `MbLaw/`, `MbLaw.lean`) finds no `sorry` and no
`native_decide`. I did not re-run the build, per my brief.

Verdict on check 4: PASS.

### 5. README claims

Every number in the README's counts section traces to
`results/counts.json`, and my Lean-data recount confirms those
figures independently (check 1). In Results and Limits:

- Internal fault breakdown by group (135 / 157 / 201 / 152) and
  external breakdown by group (1,086 / 904 / 1,348 / 1,389)
  match the fault CSVs exactly. M.R. 553/88 stands at 4 internal
  rows; The Fisheries Act (c. F55) at 28 per language.
- The named external classes match the fault CSVs exactly:
  Criminal Code 317 English and 300 French, Divorce Act 89
  English and 71 French, "federal Act" 296, bare "Loi" 78, bare
  "Code" 99, The City of Winnipeg Charter 83, The Insurance
  Amendment Act 129 and its French name 86, the Cape Town
  Convention 72 English, the Règlement sur la sécurité et la
  santé au travail 79, "that Act" 8, "cette loi" 8.
- One exception. The federal Income Tax Act figures, 145 English
  records and 543 French records, do not trace to counts.json,
  to MODEL-AUDIT.md's third-build section, or to any results/
  file. They trace to the external record counts in
  `src-data/citations.json` (145 = 38 English Acts plus 107
  English regulations; 543 = 308 French Acts plus 235 French
  regulations). In `results/faults-external.csv` the same
  targets carry 70 English and 62 French rows. Every
  neighbouring figure in that paragraph is a fault-CSV count,
  so the two record counts sit in the wrong company. Named
  finding, minor: reframe or replace those two numbers at the
  README's next revision.
- The measurement figures trace to MODEL-AUDIT.md: first build
  precision 0.96 and composition 10.0 / 74.5 / 12.5 / 3.0;
  second build 0.965 and 20.0 / 77.0 / 0.0 / 3.0, inverse 44 of
  100 from a pool of 228, floor about 100; third build 0.945
  (189 of 200, with the stated strata), composition 25.0 / 66.0
  / 2.5 / 6.5 with a projected genuine count of about 161 of
  645, inverse 17 of 100 from a pool of 165, floor about 28, 15
  of the 17 silent. All as stated in the audit's dated sections.
- The disclosed residue sizes in Limits match the current fault
  list: M.R. 67/99 23 rows, M.R. 163/2018 26 rows, M.R. 139/2000
  7 rows standing, c. C308 22 rows, M.R. 99/2015 0 rows standing,
  Northern Affairs preamble rows 17 (10 + 2 + 5), the French
  list at M.R. 246/2004 s.19.1 9 rows. The duplicates account
  and the 954-of-964 (99.0 percent) divergence statement also
  check against the CSVs.

Verdict on check 5: PASS with one named exception (the Income
Tax Act record counts above).

### 6. Licence record

`LICENSE` and the README licence section, against unit 10 of the
charter:

- Manitoba's terms are quoted: copies "without charge and
  without requesting permission" for "study or research, or for
  use in legal proceedings or for providing legal advice", and
  no copies "for any other purpose without first obtaining the
  written consent of King's Printer". Present in both files.
- The research reading is stated in plain words: a public,
  non-commercial research artifact that formalizes the law for
  study, with the analysis published so others can study it.
- Written consent was NOT sought: stated in both files, in
  those words.
- The maintainer will respond promptly to any objection from
  King's Printer, including removing material if required:
  stated in both files.
- No claim that Manitoba granted a licence: both files state
  the opposite expressly.

Verdict on check 6: PASS.

### Overall verifier verdict

PASS WITH FINDINGS. The proved layer is exact: the three fault
lists, the duplicates list, the divergence rows, and every
headline count reproduce exactly from the published Lean data,
the golden corpus passes 8 of 8, and the build record is
complete with no `sorry` and no `native_decide`. Two findings
stand for the record: (1) the README's federal Income Tax Act
figures (145 English, 543 French) are record counts from
`src-data/citations.json`, not fault counts, and do not trace
to the sources the verification standard names; the fault-CSV
counts for those targets are 70 and 62. (2) My raw-HTML recount
does not reproduce sections, subdivisions, notes, group
identities, or rule identities to the last unit; the residuals
are small (at most 0.41 percent on subdivisions) and sit in
edge classes where MODEL.md's written rules underdetermine the
reading, which I flag as ambiguity in the rules as written
rather than as generator error. My independent HTML reference
extraction did not complete, so the reference classes are
verified through the Lean-data reproduction in check 2, not
through a second extraction from the raw text.
