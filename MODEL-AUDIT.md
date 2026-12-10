# Model Audit: Manitoba Steward Run

Auditor: model auditor, separate from the generator and the verifier.
Date: December 10, 2026.
Method: rules in MODEL.md and tools/ checked against the raw official HTML in
src-data/docs/, the generator's records in src-data/cache.json and
src-data/citations.json, the fault CSVs, the golden corpus, and three official
PDFs fetched from web2.gov.mb.ca on December 10, 2026. All three measurement
samples were judged from full section text, recovered with the generator's own
parser, not from snippets alone.

## Measurement results (official judging)

- Precision: 192 of 200 correct, 0.96. Written to results/precision.json.
  By stratum: en-internal 37/40, en-external 40/40, fr-internal 38/40,
  fr-external 37/40, defrefs 40/40 (en 5/5, fr 35/35).
  Verdicts: results/precision-verdicts.json.
- Fault list composition (200-row sample of the 1,654 internal faults):
  genuine dangling references 20 (10.0%), citations of another instrument or
  document misread as internal 149 (74.5%), target exists but the index or a
  context rule missed it 25 (12.5%), unclear 6 (3.0%).
  Verdicts: results/fault-verdicts.json.
- Inverse check (100 resolved internal citations whose snippet attaches an
  instrument name; pool 220): 23 are really citations of another instrument
  that passed only because the number exists in the citing instrument.
  Floor estimate by the tool's method: about 51 of the 220 pool rows are
  misresolved. Only 2 of the 23 have an external twin record; 21 are silent.
  Verdicts: results/inverse-verdicts.json.

## Rulings on the four federal lessons

Lesson 1, misattributed block references: the T rules hold for the Manitoba
source, with one leak. See findings 1 and 2.
Lesson 2, combined and ranged labels: NO ISSUE. See finding 3.
Lesson 3, table references: the separate class holds. See finding 4.
Lesson 4, section identity with restarts: the (context, label) identity rule
holds. Two indexing gaps sit under it. See findings 5 and 6.

## Findings

### Finding 1. Reprint schedules and NOTE rows are handled, beyond the golden cases
- Class: block attribution (lesson 1).
- Evidence: 84 language records carry a generic schedule context, including
  Acts A3 (48 Convention articles), C360 (45), I61 (65), S11 (100 CISG
  articles), T165 (32), W150 (15), and regulations such as M.R. 122/88R
  (126 schedule sections) and M.R. 1/98, whose schedule reprints a municipal
  by-law. Citations inside those schedules resolve inside the schedule
  context. NOTE rows in the raw HTML appear as "NOTE:", "NOTE&#8239;:" and
  "NOTE&nbsp;:" and are excluded as T1 requires.
- Size: 84 records with a schedule context; 40,274 notes excluded corpus-wide.
- Disposition: NO ISSUE.

### Finding 2. One NOTE form leaks: the overview NOTE paragraph inside a section row
- Class: block attribution (lesson 1), small leak.
- Evidence: The Employment Standards Code, c. E27, s.123, in both languages.
  The section row contains a paragraph of the form
  `<p class="overview"><b>NOTE: ...</b></p>` reading "NOTE: S.M. 2012, c. 35,
  Schedule A, except Part 11 and section 121, came into force by
  proclamation...". The T1 exclusion matches NOTE rows, not this paragraph
  form, so "section 121" and one more reference were extracted as internal
  citations of E27. Both happened to resolve, so no fault row was made.
- Size: 4 such paragraphs corpus-wide; 2 false internal records.
- Disposition: FIX REQUIRED (small). The class manufactures false records;
  the fix is one pattern.

### Finding 3. No separator or range artefact in the divergence file
- Class: combined and ranged labels (lesson 2).
- Evidence: all 1,755 divergence rows were scanned. Zero rows carry a range
  or separator character in either language's target, and no citation target
  in the corpus contains a hyphen outside defined terms. The rows are 99.5%
  internal-ref-target rows (1,403 English-only, 344 French-only, 8
  section-only): one language's text was extracted and the other's was not.
  Sampled rows, for example A2 targets 36 and 38 present only in English,
  are extraction asymmetry, not spelling artefacts.
- Size: 1,755 rows checked, 0 artefacts.
- Disposition: NO ISSUE. The asymmetry itself is already stated in the
  README limits.

### Finding 4. Table references stay in their own class; one language asymmetry to state
- Class: table references (lesson 3).
- Evidence: 294 table references (115 internal, 176 external, 3 defref) sit
  outside the main classes. Table-heavy instruments sampled: M.R. 19/99
  forms schedules and M.R. 30/2026 (Electrical Code). In 30/2026 the French
  text carries 110 external table references against 1 in English, because
  the French code amendments print as tables while the English text prints
  the same material as running text. Fee-schedule text that is not in table
  markup, for example M.R. 137/2006 Schedule A, keeps its "of the Act"
  citations in the main class, which is correct: the text is body text.
- Size: 294 table references; the 110-to-1 split is one instrument.
- Disposition: DISCLOSE. A property of the source layout, for the README
  limits. No body text was found lost into the table class and no table text
  was found in the main classes beyond finding 10's heading case.

### Finding 5. Identity with restarts works where numbering repeats
- Class: section identity (lesson 4).
- Evidence: 212 language records carry the same label in more than one
  context. Examples: C150.5 has label "1" in the body and in 64 numbered
  schedules; M.R. 19/99 has repeated labels across body, Schedule A Part 1
  and Schedule A Part 2. Identities stay distinct by (context, label), and
  cross-context citations resolve by the R3 order: own context first, then
  the body, then document order.
- Size: 212 records with repeated labels.
- Disposition: NO ISSUE.

### Finding 6. Two indexing gaps: a missing article and an unindexed Act
- Class: index completeness (lesson 4, underneath it).
- Evidence: (a) S11, the CISG Act: the schedule row for Article 50 carries
  the HTML row id "S_5", the same id as Article 5, and the heading text
  "Article 5\t0". The index runs 49, 51 with no 50, so Article 44's citation
  of Article 50 faults. (b) S250, The Survivorship Act: the page has no
  section ids at all in either language, so the whole Act fell to
  frontmatter and every citation of it faults, one row per language in the
  sample. Only 4 records in the corpus have zero sections: S250 in both
  languages and the forms regulation M.R. 99/86 in both languages, which
  plausibly has no numbered sections.
- Size: 2 Acts affected; at least 3 fault rows manufactured.
- Disposition: FIX REQUIRED. The index must carry Article 50 of S11 and the
  sections of S250, or state both as known gaps.

### Finding 7. The dominant fault class: Act-family and anaphoric citations read as internal
- Class: name scope and anaphora, the Ontario class in Manitoba dress.
- Evidence, all from the judged fault sample:
  - Bare and list citations of the enabling Act in regulations, where
    "of the Act" or "de la Loi" is printed on one list item or a
    neighbouring clause only, so the rest of the list reads as internal.
  - "of that Act" in Acts, pointing at an Act named earlier: O37 cites The
    Oil and Gas Act this way and carries 21 fault rows in that Act alone;
    C170 s.222 "section 32 of that Act" is The Arbitration Act, and the same
    citation was also extracted as a correct-looking internal record
    (precision sample row 9, judged false).
  - A trailing name defeated by a parenthetical title between the number
    and the name: "section 93.2 (by-law on expenses and contributions) of
    The Municipal Act", repeated across the municipal amalgamation
    regulations; O37 s.12 "subsection 192(1) (charges are recoverable as
    debt to Crown) of The Oil and Gas Act".
  - The applied Act in regulations that apply another Act's scheme:
    P94.6 and M.R. 79/2017; federal regulations incorporated by reference:
    M.R. 79/2017 and M.R. 31/2001.
  - Quoted or reprinted text of another instrument: M.R. 53/2005, D76,
    M.R. 72/2007 schedules, M.R. 55/2003 schedules amending the federal
    dangerous-goods regulations.
- Size: 149 of the 200 sampled internal fault rows (74.5%) are misreads of
  another instrument or document; this class is the largest part of them.
  Projected on 1,654 internal fault rows, roughly three quarters of the
  list is manufactured. The same class drives the inverse result: 23 of 100
  sampled name-attached resolved citations are really other-instrument
  citations, floor about 51 of the 220-row pool.
- Disposition: FIX REQUIRED. As in Ontario, a misread class that
  manufactures fault rows blocks the run.

### Finding 8. The name governor overreaches: self-citations recorded as external
- Class: name scope (rules R9 and R10), the mirror image of finding 7.
- Evidence: the paragraph and section governor attributes every bare
  citation in a governed paragraph to the named instrument, including
  citations of the citing instrument itself. M.R. 246/2004 records about
  40 external records to "Chicken Broiler Quota Order" and M.R. 228/2006
  for its own ss.19.x self-citations. P205 (French) records its own s.6(1)
  and s.6(2) as external to the Loi sur la santé mentale (M110) because a
  later clause of s.5 names that Act. Precision sample rows 150 and 158
  are this class, judged false. Row 152 is a sibling: P32 s.1 records its
  own s.21.4 as external under the name "administrateur".
- Size: about 40 records in M.R. 246/2004 alone. The exposed pool is the
  8,069 external citations whose numeric target also exists in the citing
  instrument; that pool is not itself proof, but it bounds the class.
- Disposition: FIX REQUIRED. The governor must stop at self-citations: a
  bare citation in a governed paragraph that the paragraph's own text marks
  as the citing instrument's, or that follows a self-reference in the same
  sentence chain, is not the named instrument's.

### Finding 9. Whole-unit citations: "Rule 55" against provisions 55.01 and on
- Class: citations of a whole numbered unit whose provisions are
  decimal-numbered.
- Evidence: M.R. 553/88, the Court of King's Bench Rules, is the largest
  internal fault cluster in the corpus: 70 English and 62 French rows.
  The text cites whole rules ("Rule 54", "Rule 58", "Règle 75") whose
  provisions are numbered 54.01, 54.02 and so on. The index carries no
  group level, so every whole-rule citation faults. In the judged sample,
  18 rows are this class. The generator's report of the cluster is right
  as a class to state; faulting the rows as dangling references is wrong,
  because the cited unit exists in the source.
- Size: 132 fault rows in M.R. 553/88; 18 of 200 sampled fault rows.
- Disposition: FIX REQUIRED. Either carry the rule-group level in the
  index or move whole-unit citations out of the fault list into a stated
  class. In the official judging these rows are classified "missed": the
  target exists at a level the index does not carry.

### Finding 10. Numbered lists inside one section are not indexed
- Class: index levels, sibling of finding 9.
- Evidence: M.R. 13/2009 s.8 cites "règle 17" and M.R. 86/2004 s.4 cites
  rules 6, 8 and 9. In both, the rules are printed as a numbered list
  inside a single section, so the index holds only the section and the
  rule citations fault. Five rows in the judged sample.
- Size: 5 of 200 sampled fault rows; at least 2 instruments.
- Disposition: FIX REQUIRED (small). Same remedy as finding 9: carry the
  level or state the class outside the fault list.

### Finding 11. Cited non-legislative documents read as provisions
- Class: cited documents (rule R11), partial coverage.
- Evidence: M.R. 212/2011 cites CSA standard C22.1; M.R. 51/2013 cites
  CAN/CGSB 32.310; M.R. 133/2026 (French) cites FMVSS 571.218 and the
  extractor took "571.218" as a provision target. Standards named in the
  R11 list are handled; standards cited by number alone are not.
- Size: small; at least 3 instruments, a handful of fault rows.
- Disposition: FIX REQUIRED (small). A number that belongs to a cited
  standard must not become a provision target.

### Finding 12. Form numbers and heading text read as provision numbers
- Class: extraction noise.
- Evidence from the judged samples: "règle 2005-24" (a form number) gave
  target 2005; "41-101F4" gave target 4; "81-101" gave target 8.18; the
  heading "RULE 38 APPLICATIONS" inside rule 37.12 of M.R. 553/88 gave
  target 38; M.R. 105/97 s.1.1 gave target "1I" from "Rule 1" of its own
  standard-selection rules (precision row 17, judged false); M.R. 553/88's
  costs tariff gave target "30" from the heading-like text "(Rule 30)".
- Size: at least 6 sampled rows across the three samples.
- Disposition: FIX REQUIRED (small). Form numbers and headings need the
  same exclusion the NOTE rows already get.

### Finding 13. "Loi" anaphora in French regulations is correct behaviour, to state
- Class: external faults, anaphora.
- Evidence: 515 external records carry the bare name "Loi"; 514 are in
  French regulations and 1 in a French Act. In a regulation, "la Loi" is
  the enabling Act, so an unresolved number under that name is an external
  fault by the stated rule, not a misread.
- Size: 515 records.
- Disposition: DISCLOSE. Correct under rules R4 and R5; the README limits
  should say the French external list is dominated by this anaphora.

### Finding 14. The reported external composition checks out
- Class: external fault composition.
- Evidence: samples of each reported class were read in the raw text.
  Federal Acts: Criminal Code 330 English records, "Code criminel" 331
  French; the federal Income Tax Act 158 and 156; the Divorce Act 87 and
  76. Amending Acts cited by name: The Insurance Amendment Act, 131
  records. The Cape Town treaty: 74 English and 108 French records. The
  City of Winnipeg Charter: 83 records; it is an S.M. charter, outside the
  C.C.S.M., so external is correct. The generic name "Code": 128 records.
  Regulations cited by name, for example "Règlement sur la sécurité et la
  santé au travail", 83 records: rule R5 registers only Acts as name
  targets, so these fault as external, which matches the stated model.
- Size: classes as counted above, of 5,377 external faults.
- Disposition: NO ISSUE.

### Finding 15. Genuine defects the fault list gets right
- Class: real dangling references in the law as consolidated.
- Evidence from the judged sample (20 genuine rows):
  - F55 s.113 cites ss.82 to 110 as coming into force; the consolidation's
    index runs 81, 111, 112, 113. Nine sampled rows are this one defect.
    F55 carries 28 fault rows in each language, the second-largest cluster.
  - W150 s.61 cites ss.53 to 57; 53 exists, 54, 56 and 57 do not.
  - Single missing sections: P93 s.68, S167 s.33, I40 s.61, P250 s.278
    (277 and 279 exist), W40 s.17.2 (17 and 17.1 exist), M.R. 148/96 s.25
    (the index runs 23, 27).
  - Citations to a provision "as it read before" amendment, where the
    former number no longer exists: L110 s.59(4), M.R. 64/92 s.29.2.
- Size: 20 of 200 sampled rows (10.0%).
- Disposition: NO ISSUE for the generator. These rows are the fault list
  working as intended, and they are the part of the list worth a reader's
  attention.

### Finding 16. Unclear rows, recorded honestly
- Class: judging residue.
- Evidence: 6 of 200 fault rows stayed unclear after full-text reading.
  Three are M.R. 163/2018's "section 181 certificate": s.181 exists
  nowhere in that regulation, and the source instrument of the s.181
  faculty category was not settled. The others: C225 to 21.2, M.R. 207/87R
  to 24 (the regulation has about 20 sections), and one French R130 row.
- Size: 6 rows (3.0%).
- Disposition: DISCLOSE. The composition statement carries them as
  unclear; no verdict was forced.

## PDF spot check (item 5)

Three Acts were fetched as official bilingual PDFs from
web2.gov.mb.ca/laws/statutes/ccsm/_pdf.php on December 10, 2026 and their
section identity lists compared with the generator's.

- A7, The Age of Majority Act (small): the PDF shows sections 1 to 9 in
  both languages. The generator's list is body 1 to 9. Exact agreement.
- A3, The Intercountry Adoption (Hague Convention) Act (schedule): the PDF
  table of contents shows sections 1 to 11 and a Schedule; s.9 is a NOTE
  section and is kept as an identity in both. The Schedule is the Hague
  Convention, Articles 1 to 48. The generator's list is body 1 to 11 plus
  schedule 1 to 48. Agreement.
- H60, The Highway Traffic Act (large, 386 generator sections): the PDF
  text was searched for sampled identities. Section 242.3 appears in the
  table of contents and in the body with subsections (1) to (25.4) in both
  languages; s.26.0.1 appears in the table of contents and the body. Both
  match the generator's identities, including the golden lead-in case at
  s.242.3.
- Result: agreement on all three Acts. No identity difference found.

## Scope and exclusions (item 6)

- The live C.C.S.M. index (web2.gov.mb.ca, "Updated to: December 8, 2026")
  runs from A1.5 to Y50 and matches the catalogue's first and last entries.
  The catalogue holds 517 Acts and 1,095 regulations; the cached HTML
  folders hold 517 and 1,095 files.
- The live consolidated regulations index states "Regulations in force on
  December 8, 2026" and lists repealed regulations only on request
  ("Include repealed regulations"), which matches exclusion E1.
- The Manitoba Laws site groups its material as the MODEL.md exclusions
  describe: consolidated Acts are split into C.C.S.M., municipal Acts and
  private Acts, with unconsolidated (annual) Acts separate, and
  regulations split into consolidated and original. The excluded lists
  are as MODEL.md states.
- Disposition: NO ISSUE.

## Summary of dispositions

- FIX REQUIRED: findings 2, 6, 7, 8, 9, 10, 11, 12.
- DISCLOSE: findings 4, 13, 16.
- NO ISSUE: findings 1, 3, 5, 14, 15, and the scope check.
- The headline fault counts in the README stay provisional until the
  generator acts on findings 7 to 12 and the samples are re-judged: on
  this judging, about 10% of the internal fault list is genuine, about
  75% is other-instrument citations misread as internal, and about 12.5%
  is targets the index missed.

## Re-measurement and fix check (second build)

Auditor: model auditor, returning for the re-measurement unit.
Date: December 10, 2026.
Scope: the regenerated build recorded in VERIFICATION.md, "Generator's
record: model audit fix cycle" (internal faults 798, external 4,955,
internalRefs 54,899). The first build's sample and verdict files are
preserved unchanged under results/first-build/. The three samples below
were re-drawn with fresh seeds and re-judged from full section text
recovered from src-data/docs/ with the generator's own parser. The
tools carry the first build's seeds as constants and the auditor does
not edit tools/, so the draws replicate the tools' sampling code
exactly (same strata, sizes, pools, and shuffle order) with the new
seeds substituted; the scoring was likewise replicated for
results/precision.json.

### New measurements

- Precision: 193 of 200 correct, 0.965 (first build 0.96). Seed
  20270111, tools/precision.py method. By stratum: en-internal 38/40,
  en-external 38/40, fr-internal 40/40, fr-external 38/40, defrefs
  39/40 (en 5/5, fr 34/35). Written to results/precision.json;
  verdicts in results/precision-verdicts.json. The 7 false rows:
  en-internal: C151 s.7, "article 28(2) of the International Law"
  recorded internal (the defined term names the UNCITRAL Model Law in
  Schedule B; the record resolved against Schedule B's article 28 by
  the cross-context fallback, so the defined-name route and the
  fallback disagree and the fallback won); R130 s.3, a target taken
  from the editorial bracket "[Renumbered as subsection 26(13)]".
  en-external: P160 s.140, a target taken from the quoted definition
  of "former Act" ("In sections 141 to 144...") with the definition
  sentence recorded as the instrument name; P32 s.37, ss.29 and 30 of
  P32 itself recorded as external to the Old Age Security Act, which
  an earlier clause of the same long regulation-making section names
  (the finding 8 governor, surviving in a section-topic form).
  fr-external: M257 s.21.1, the host Act's own articles recorded as
  external under the defined term "autorité locale" as the name;
  M.R. 107/2015, schedule list target 179(1), which sits in the
  «Code de la route» list, recorded under «Loi sur l'intrusion», a
  later heading in the same schedule unit. defref: M.R. 28/2018, the
  recorded target is the single character "«", carved out of the
  nested quotation « «»services désignés » in the source; the real
  term is "services désignés".
- Fault list composition: 200 rows sampled from the new 798-row
  internal fault list, seed 20270112, tools/measure_faults.py method.
  Genuine dangling references 40 (20.0%), citations of another
  instrument or document misread as internal 154 (77.0%), target
  exists but the index or a context rule missed it 0 (0.0%), unclear
  6 (3.0%). Verdicts in results/fault-verdicts.json. First build:
  genuine 10.0%, misread 74.5%, missed 12.5%, unclear 3.0% of 1,654
  rows. The missed class is gone from the sample: findings 6, 9, and
  10 closed the index gaps. The genuine share doubled because the
  list shrank around the genuine rows, not because genuine rows
  grew: projected genuine rows are about 160 of 798, against about
  165 of 1,654 on the first build's judging. The misread share is
  unchanged in proportion; the misread count fell by roughly half
  in absolute terms (projected about 615 of 798, against about
  1,232 of 1,654).
- Inverse check: 100 rows sampled from a pool of 228 name-attached
  resolved internal citations (first build pool 220), seed 20270113,
  tools/measure_inverse.py method. 44 are really citations of another
  instrument that passed only because the number exists in the
  citing instrument; 55 are fine; 1 is unclear. Floor estimate by
  the tool's method: about 100 of the 228 pool rows are misresolved
  (first build: 23 of 100, floor about 51 of 220). Of the 44
  misresolved rows, 9 have an external twin record and 35 are
  silent. Verdicts in results/inverse-verdicts.json. The sample is
  dominated by one pattern: French regulations citing "article N de
  la «Loi»" (the enabling Act) where the regulation also has a
  section N, for example M.R. 75/88R on ss.3 and 4 of The Retail
  Sales Tax Act, M.R. 164/2014 on ss.51 and 26 to 31 of The
  Condominium Act, and c. I63 s.7 on Articles 47 to 59 of the Cape
  Town Convention, which resolve against I63's own sections. This
  measurement moved the wrong way in the fix cycle, and the timing
  points at R9a as a hypothesis, not a settled cause: a weak
  governor now leaves an item internal when its number is one of
  the citing instrument's own labels, and these pool rows sit in
  sections where a «Loi» governor is live. The generator should
  treat the inverse floor, not the fault count, as the binding
  number for finding 7's residue.

### Per-case fix check

- M.R. 246/2004 self-citations (finding 8): FIXED at the named site.
  At s.19.9, both languages, only s.26 is external to the Chicken
  Broiler Quota Order and the host's own ss.19.2 to 19.6 are
  internal, exactly as the generator records. Corpus-wide, 246/2004
  carries 11 external records to the Order. Partly fixed overall:
  at s.19.1 the list of the Order's own ss.56 to 64 ("Les
  dispositions visées au paragraphe (3) sont les suivantes:
  l'article 56; ... l'article 64.") is still recorded internal and
  makes 18 of the new fault rows (9 per language, targets 56 to
  64). That is finding 7's class, not finding 8's, and it is the
  regulation's largest remaining cluster.
- c. O37's 21 rows (finding 7): FIXED. O37 carries 0 internal
  faults on the new build; the "of that Act" citations resolve to
  The Oil and Gas Act (c. O34).
- M.R. 553/88 whole-rule citations (finding 9): FIXED as claimed,
  132 fault rows to 6. The 6 remaining rows are not whole-rule
  citations: 2 are the bare heading "RULE 48" / "RÈGLE 48" inside
  rule 47.02's row (the T3 heading class, one form still leaking);
  2 are the subrule headings 70.39.1 and 70.39.2 at rule 69.05,
  whose heading text mentions s.18.1 of the Divorce Act; 2 are
  French rule 70.03 list items (ss.15.1 and 15.2 of the Divorce
  Act) that slipped the governor.
- CISG Act (c. S11) Article 50 (finding 6a): FIXED. The index
  carries sch:50 in both languages (109 sections each) and S11
  carries 0 internal faults.
- The Survivorship Act (c. S250) sections (finding 6b): FIXED.
  The index carries body sections 1 to 5 in both languages.
- FMVSS 571.218 (finding 11): FIXED. No citation record in the
  corpus carries the target 571.218 in any class, and M.R.
  133/2026 carries 0 internal faults.
- The Election Act (c. E27) s.123 overview NOTE (finding 2):
  FIXED. The parsed s.123 text contains no NOTE paragraph. One
  internal record to s.121 remains at s.123 in each language, and
  it comes from the section's own operative coming-into-force
  text ("Part 11 and section 121 come into force on the day this
  Act receives royal assent"), not from the NOTE. The generator's
  wording, "no records from its overview NOTE", is accurate.
- Garbage targets (finding 12): "2005" FIXED (no record carries
  the target anywhere in the corpus); "1I" FIXED (no record;
  M.R. 105/97 s.1.1 now records its standard-selection rules as
  internal targets 1, 2, and 3 under the R12 suffix rule); "4"
  from "41-101F4" FIXED (no citation context in the corpus
  mentions 41-101); "8.18" from National Instrument 81-101 FIXED
  (no citation context mentions 81-101; the surviving target
  8.18 records are C80's own s.8.18 cited at s.8.19 and one
  external record to The Securities Act, both legitimate).
- In-section rule lists (finding 10): FIXED for M.R. 13/2009 in
  English (no faults; rule citations record against the rules
  context) and for M.R. 86/2004's rules 6, 8, and 9 (no faults).
  Partly fixed in French: at M.R. 13/2009 s.8, "règle 17" is
  recorded external to the Loi sur les conducteurs et les
  véhicules three times, a governor misroute, where English
  records it internal. M.R. 86/2004's two remaining faults are a
  different class: ss.3.1 and 80.11 "of the Schedule to the
  Traffic Control Devices Manual", a cited document the R11 fix
  does not reach.

### New fault list: biggest clusters

No new dominant misread class was introduced by the fixes. The
missed class is empty in the sample. The largest clusters, in
order:

- F55 s.113, 56 rows: GENUINE. The coming-into-force list citing
  ss.82 to 110 against an index that runs 81, 111, 112, 113. The
  same defect as the first build, now the list's largest cluster
  because the manufactured clusters around it were removed.
- M.R. 163/2018, 27 rows: the "section 181 certificate" class,
  judged unclear in both builds (6 of this sample's 6 unclear
  rows are this class or M.R. 207/87R's s.24). The source
  instrument of the s.181 faculty certificate is still not
  settled on the record.
- M.R. 67/99, 25 rows: MISREAD. Enabling-Act citations whose
  parenthetical headings carry "of the Act" on some list items
  only ("section 74 (recommencement of closed project) of the
  Act", beside bare items for ss.111, 128, 190, 191, 193).
- M.R. 139/2000 s.4, 25 rows, and C308 s.2, 22 rows: MISREAD.
  Long trailing-name lists of The Insurance Act and The
  Corporations Act; in 139/2000 the first list in s.4 is handled
  and the later list in the same section still leaks items.
- M.R. 99/2015 s.15, 22 rows: MISREAD. The coming-into-force
  clause naming The Police Services Act, S.M. 2009, c. 32, whose
  list items fault as internal.
- M.R. 113/2024, 21 rows: MISREAD, and the one newly prominent
  named class. Citations of the "Prompt Payment Division", a
  defined term in The Builders' Liens Act meaning its ss.79 to
  125, are recorded internal because the term is defined as a
  range of the Act's sections, not as the Act itself, so the
  R10 defined-name route does not fire.
- L110 s.69, 18 rows: GENUINE. The former ss.53 to 67, cited "as
  they were before the dissolution of the assembly of the 31st
  Legislature"; the current Act's numbering runs through s.52.x
  and the 90s, so the former numbers are not in the index.
- Northern Affairs preamble quotations, 17 rows (M.R. 209/88,
  140/91, 134/88, frontmatter): MISREAD. These regulations quote
  The Northern Affairs Act in their preambles ("provides in part,
  as follows: ... Sections 75 to 79 inclusive ..."), and the
  quoted numbers are extracted at frontmatter. A preamble
  quotation is not a note block, so T1 does not reach it.

### Summary of the re-measurement

- The fix cycle's claims check out at every named site, with two
  partial exceptions stated above: the M.R. 246/2004 s.19.1 list
  (finding 7 residue at the finding 8 instrument) and the French
  "règle 17" misroute at M.R. 13/2009 (finding 10 residue, wrong
  record, no fault row).
- Precision rose slightly, 0.96 to 0.965. The internal fault list
  fell from 1,654 to 798 rows and its composition improved in
  absolute terms on every class; the genuine share is now the
  second-largest class in the sample at 20.0%.
- The inverse measurement is the open problem: the floor rose
  from about 51 of 220 to about 100 of 228. Until the "de la Loi"
  coincidence class is closed, the internal reference count
  (54,899) carries a silent overstatement that the pool method
  floors at about 100 records in the name-attached pool alone.

## Re-measurement after the defined-name fix cycle (third build)

Auditor: model auditor, returning for the second re-measurement.
Date: December 10, 2026.
Scope: the third build recorded in VERIFICATION.md, "Generator's
record: defined-name fix cycle" (internal faults 645, external
4,727, internal refs 54,619, external refs 19,406, defRefs 506,
divergences 964, duplicates 13). The samples below were re-drawn
with fresh seeds and re-judged from full section text recovered
from src-data/docs/ with the generator's own parser, replicating
the tools' sampling code exactly (same strata, sizes, pools, and
shuffle order) with the new seeds substituted. The draws were
made in scratch space; the verdict files in results/ stand as
the second build's record and were not touched.
Seeds: precision 20270201, fault composition 20270202, inverse
20270203. (First build 20261222/20261223/20261224; second build
20270111/20270112/20270113.)

### New measurements

- Precision: 189 of 200 correct, 0.945 (first build 0.96,
  second build 0.965). By stratum: en-internal 38/40,
  en-external 35/40, fr-internal 39/40, fr-external 38/40,
  defrefs 39/40. The 11 false rows:
  en-internal: M.R. 55/2003 sch:4, "Sections 1.12 and 1.13 are
  struck out" (an amendment instruction in a schedule amending
  the federal dangerous-goods regulations, recorded internal;
  the R12 residue of finding 7); M.R. 208/96 s.11, "Sections 3
  and 5 are amended" (sections of M.R. 314/88R, the regulation
  the section amends, recorded internal).
  en-external: c. E27 s.53, its own ss.51 and 52 recorded as
  external to The Elections Act (the name belongs to s.75 only;
  a trailing name attached to the wrong list); M.R. 60/2022
  s.3.10 and M.R. 14/2011 s.11, correct Act citations whose
  recorded name is a sentence fragment ("Act is considered to
  be competent to perform a reserved act", "Act and by this
  regulation"), not an instrument name; M.R. 229/2015
  schedule, HTA subsection 68(4) recorded under The Trespass
  Act, the last heading in the schedule (a heading-governor
  misroute, the same form as the second build's M.R. 107/2015
  row); M.R. 155/2015 s.4, HTA s.116 recorded under The
  Conservation Officers Act (heading governor again).
  fr-internal: M.R. 79/2017 s.5, the federal regulation's
  s.37(2) ("le paragraphe 37(2) du règlement fédéral est
  ainsi libellé") recorded internal.
  fr-external: M.R. 146/2015 schedule A, target 29 recorded
  under the name "F90" (a chapter code; the item sits in the
  Manitoba Fishery Regulations, 1987 segment of the list);
  c. A3 sch:22, "la déclaration visée au paragraphe 2"
  recorded as external Article 2 of the Convention (it is
  Article 22's own paragraph 2, a subdivision self-reference).
  defref: M.R. 28/2018, target "«" carved out of the nested
  quotation « «»services désignés »: the same garbage target
  as the second build's one false defref, unchanged.
  The fall from 0.965 is five governor/name-form rows in the
  external strata, not a return of the defined-name family:
  every sampled "article N de la «Loi»" record in this draw
  (for example M.R. 95/2021 s.67, M.R. 60/2022 art. 102,
  M.R. 39/2010 s.21 in both its sites) is now external and
  correct.
- Fault list composition: 200 rows sampled from the new
  645-row internal fault list, seed 20270202. Genuine
  dangling references 50 (25.0%), citations of another
  instrument or document misread as internal 132 (66.0%),
  target exists but the index or a context rule missed it
  5 (2.5%), unclear 13 (6.5%). Second build: genuine 20.0%,
  misread 77.0%, missed 0.0%, unclear 3.0% of 798 rows.
  Projected genuine rows are about 161 of 645, against about
  160 of 798 on the second build's judging and about 165 of
  1,654 on the first: the genuine core is the same size for
  the third build running, and each cycle has shrunk the
  manufactured rows around it (projected misread rows about
  426 of 645, against about 615 of 798). The genuine rows
  are the known defects (F55 s.113, 14 sampled rows; W150
  s.61; P93 s.68; W40 s.17.2; P250 s.278) plus numbering-gap
  cases of the same kind: c. G110 ss.17 and 18 (the index
  runs 14, 20; the raw page has no rows for ss.15 to 19, so
  these are gaps in the consolidation, not indexing misses),
  c. A150 s.13 (index runs 10, 15), c. A132 s.36, c. P160
  s.123, c. P20 s.40, c. C223 s.398, M.R. 79/2017 s.21 (its
  own definitions section ranges over ss.17 to 24 and s.21
  is absent in both languages), M.R. 491/88R s.37, and range
  rows whose interval covers a gap (c. P250 s.21.21, c. E110
  s.153, c. L110's former ss.53 to 67). The 5 missed rows
  are a subdivision-level residue of findings 9 and 10:
  clause 1(a)/(b) and paragraph 8.2 self-references inside
  one section (M.R. 84/2021 s.2.4, c. R119 s.154), clause
  designators read as sections (c. H60 fr "alinéa 7a)" and
  "alinéa 10b)"), and one insurance-contract section
  (M.R. 95/2026, Section 19.06) that sits in another part of
  its own schedule. The 13 unclear rows are 10 of
  M.R. 163/2018's "section 181 certificate" class, c. C225
  to 21.2 and M.R. 207/87R to 24 (both unclear in earlier
  builds too), and one H26.5 row ("la section 5.1 de la
  partie 4", whose Part 4 the text at the site does not
  identify).
- Inverse check: 100 rows sampled from a pool of 165
  name-attached resolved internal citations (first build
  pool 220, second build pool 228), seed 20270203. 17 are
  really citations of another instrument that passed only
  because the number exists in the citing instrument; 83
  are fine; 0 unclear. Floor estimate by the tool's method:
  about 28 of the 165 pool rows are misresolved (first
  build: 23 of 100, floor about 51 of 220; second build:
  44 of 100, floor about 100 of 228). Of the 17 misresolved
  rows, 2 have an external twin record and 15 are silent.
  This is the headline number of the pass: the misresolved
  share fell from 44% to 17%, the floor from about 100 of
  228 to about 28 of 165, and the pool itself shrank by 63
  rows because the trailing «Loi» records that used to fill
  it now record external and never enter it. The 17 rows
  that remain are the forms the generator named: the
  M.R. 150/2012 s.1 exception list (3 rows), M.R. 164/2014
  s.5's "de la même loi" list (3 rows), c. C308 s.2's
  Corporations Act list (3 rows), and single rows of the
  companion-item and anaphoric forms (c. I63 s.7 "ses
  articles 49 et 52", M.R. 184/87R "ses paragraphes 30(3)",
  M.R. 246/2004 s.19.4's "l'article 16 de ce document",
  c. L107's "l'article 5 du projet de loi 21", c. O55's
  subsection 2(1) of the Class Proceedings Act, c. F52's
  s.20 of the Criminal Code, c. L153's s.207 of the
  Criminal Code, M.R. 60/2026's rules 2 and 4 of the Act's
  subsection 21.1(3)). None of the 17 is the trailing
  "article N de la «Loi»" form.

### Claim-by-claim verification of the fix cycle

- The 44 second-build misresolved rows: VERIFIED. Checked
  against the current citations data, 30 of the 44 now
  record external only. The other 14 still carry an internal
  record (11 internal only; 3, at c. I63 s.7, M.R. 164/2014
  s.7, and c. L153 s.77, carry both an internal and an
  external record at the same site and target, from
  different mentions in the same section). The 14 are the
  companion-item and anaphoric forms the generator listed
  (M.R. 150/2012's exception list, M.R. 164/2014's "de la
  même loi" list and bare third paragraph, c. I63's "ses
  articles", and like forms, plus three named-Act rows in
  Acts: c. L107, c. O55, c. C200). None of the 14 contexts
  is the trailing «Loi» form. The claim stands as written.
- M.R. 113/2024: VERIFIED. The regulation carries 0 rows in
  results/faults-internal.csv, in English and in French
  combined (the defined-as-range route of rule R10 fires;
  the second build carried 21 rows).
- M.R. 246/2004 s.19.1: VERIFIED. The English list (ss.56
  to 64) now records external to M.R. 228/2006, nine records
  at body:19.1, and the regulation carries no English
  internal fault at that site. The French list's 9 rows
  (targets 56 to 64 at body:19.1) still record internal and
  are the regulation's only 9 fault rows; the README limits
  state this with the size 9.
- Disclosed residue sizes: VERIFIED WITH TWO SMALL
  EXCEPTIONS. Spot-checked against the current fault list:
  M.R. 139/2000 stands at 7 rows (6 English, 1 French, all
  at s.4), exactly the standing count the README itself
  adds to the second-build size of 25; c. C308 stands at
  22, as disclosed; M.R. 99/2015 stands at 0, as the README
  states; the Northern Affairs preamble rows stand at 17
  (M.R. 209/88 10, M.R. 140/91 2, M.R. 134/88 5), as
  disclosed. Two disclosed sizes are the second build's
  and no longer match the current data exactly:
  M.R. 67/99 is disclosed at 25 rows and now carries 23
  (19 English, 4 French), and M.R. 163/2018 is disclosed
  at 27 rows and now carries 26 (13 per language). In both
  cases the current count is lower: the cycle's list fixes
  reached a few rows in each as a side effect. The README
  frames these numbers as the auditor's second-build sizes,
  so this is staleness in the disclosure, not an error in
  the data; the two sizes should be updated to 23 and 26
  or re-framed when the README is next revised.
- Golden corpus: VERIFIED. `python3 tools/check-golden.py`
  reports 8 of 8 files passing (pair-a7 and fix-classes
  class1 through class7), exit code 0, run on this build.

### Largest clusters of the new fault list

- F55 s.113, 56 rows: GENUINE, as in both earlier builds.
- M.R. 163/2018, 26 rows: the "section 181 certificate"
  class, unclear in all three builds.
- M.R. 67/99, 23 rows: MISREAD, the disclosed
  parenthetical-heading class.
- c. C308 s.2, 22 rows: MISREAD, the disclosed
  Corporations Act list.
- c. L110 s.69, 18 rows: GENUINE, the former sections.
- M.R. 79/2017, 18 rows: MISREAD in the main (the applied
  and federal regulation lists at ss.2 and 5 and the
  "loi appliquée" rows), with one genuine row (s.21).
- The second build's other named clusters are gone or
  shrunk as the generator records: M.R. 113/2024 21 to 0,
  M.R. 99/2015 22 to 0, M.R. 139/2000 25 to 7,
  M.R. 553/88 6 to 4.

### Summary of the re-measurement

- The defined-name fix cycle's claims check out at every
  named site. The inverse floor, the binding number of the
  second build, fell from about 100 of 228 to about 28 of
  165, and the dominant trailing «Loi» class behind it is
  closed: it appears in this pass's samples only as correct
  external records.
- The internal fault list fell from 798 to 645 rows. Its
  genuine share rose to 25.0% and its misread share fell
  to 66.0%; the projected genuine count is unchanged at
  about 161 rows, so the list is now about one quarter
  genuine defects, two thirds other-instrument citations
  still read as internal, and the residue is stated below.
- Precision fell slightly, 0.965 to 0.945, on five
  governor and name-form rows in the external strata; the
  class is finding 8's family in heading and list-governor
  form, at small size.
- Disposition of the findings: findings 2, 6, 9, 10, 11,
  and 12 are fixed (finding 9/10's family leaves the
  5-row subdivision-level residue measured above).
  Finding 7 is fixed in its dominant forms (the «Loi»
  family, the defined-as-range family, the by-number
  lead-in) and its residue stands disclosed in the README
  limits with measured sizes, subject to the two stale
  sizes recorded above (M.R. 67/99: 23, not 25;
  M.R. 163/2018: 26, not 27). Finding 8 is fixed at its
  named sites; its governor family survives at the small
  size the precision sample shows (3 of 200 sampled
  records). Findings 4, 13, and 16 stand disclosed;
  findings 1, 3, 5, 14, and 15 stand as no issue. No
  model-audit finding remains open in its original form:
  every finding is now fixed, or disclosed in the README
  limits with a measured size, with the two size
  corrections and the subdivision-level missed residue
  recorded in this section as the remaining items for the
  README's next revision.
