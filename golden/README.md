# Golden corpus

Hand-written expected structure and references for Manitoba
instruments, read row by row from the raw official bilingual HTML
published by Manitoba Laws (https://web2.gov.mb.ca/laws/) and
cached under `src-data/docs/{acts,regs}/`, written independently
of the generator. The author of this corpus is not the generator
author.

## How Manitoba's source is shaped (read from the HTML itself)

- One bilingual page per instrument. English sits in
  `div.regcol-e`, French in `div.regcol-f`, inside `div.regrow`
  rows. The `?lang=` parameter changes only the page chrome.
- Each operative row carries its provision designator as the
  row's `id`: `"1"`, `"1(2)"`, `"5(1.1)"` for body provisions and
  `"A_1"`, `"A_2"` for schedule sections, `"S_1"`..`"S_48"` for
  the articles of a reprinted convention. Part headings are rows
  with ids like `"P1"`. A table of contents row (`mainTOCdiv`),
  the enacting clause, and page chrome rows carry no provision
  id.
- A section's identity is its printed context plus its label.
  Contexts used in these files, named from the printed structure:
  `body`, `schA-p1` and `schA-p2` (Schedule A, Part 1 and Part 2),
  `schB`. The generator's MODEL.md may name contexts differently;
  each case file states the printed structure in words so the
  coordinator can reconcile naming (for example: "Schedule A
  Part 1: 1, 2; Schedule A Part 2: 1, 2, 3, 4, 5, 6").
- Subdivisions, counted by hand: the indented clause blocks of a
  section across all its rows (`p.ind1` and `p.ind2` blocks),
  plus definition blocks (`p.def1`) in a definitions section.
  The section's own subsection rows are not counted again.
- A reference is recorded when the text cites a provision by
  number: "section N", "subsection N (k)", "clause N (k) (x)",
  "article N", "paragraphe N (k)", "alinéa N (k) x)". Every
  number in a list or a range is its own citation, head included.
  A bare mention of an instrument by name with no provision
  number is not a reference. A citation to a Part or a Schedule
  as a whole, with no section number, is not recorded. A bare
  "subsection (1)", "clause (b)" or "the present section" with
  no section number is not recorded.
- References are given per language (`referencesEn`,
  `referencesFr`) because the two texts name instruments in
  their own language; the citing sites and targets are otherwise
  the same unless a file's notes say otherwise.
- Amendment credits printed as `<p class="note">` blocks inside
  a section row, and standalone NOTE rows, are not operative
  text of the host instrument and carry no references (case 7).

## Derivation, case by case

Every expected value below was derived by reading the raw HTML
columns myself. Scripts were used only to locate candidate
instruments, to split the page into its rows, and to tally
indented blocks inside rows I then read; no expected value was
copied from generator output (no Manitoba generator output
exists yet).

1. Numbering restart: `fix-classes/class1-numbering-restart-reg-19-99.json`.
   Adoption Regulation, M.R. 19/99. Read in full from the
   fetcher's sample download of the regulation page (the regs
   cache had not landed when this was written; the file it will
   land at is `src-data/docs/regs/019-99.php`). Body sections
   run 1 to 58 continuously across Parts 1 to 7 (Part headings
   do not restart numbering). Schedule A restarts twice:
   Part 1 has sections 1 and 2, Part 2 has sections 1 to 6.
   Schedule B is a forms table with no sections. The full
   (context, label) identity list for body and both Schedule A
   parts is in the file, for both languages, with subdivision
   counts and the s.1 defined terms.
2. Trailing-name list: `fix-classes/class2-trailing-name-en-c170-s226.json`.
   The Condominium Act, C.C.S.M. c. C170, s.226(4): "sections
   88, 89 and 93 of The Manitoba Evidence Act" (FR: "articles
   88, 89 et 93 de la Loi sur la preuve au Manitoba"). All
   three items are external; none is internal, even though the
   Condominium Act has its own sections 88, 89 and 93.
3. Lead-in list: `fix-classes/class3-lead-in-en-h60-s242-3.json`.
   The Highway Traffic Act, C.C.S.M. c. H60, s.242.3(3)(a):
   "one or more of the following provisions of the Criminal
   Code:" followed by six bare items. All six are external to
   the Criminal Code (Canada). Read from the fetcher's sample
   download of the Act page (cache path `src-data/docs/acts/h060.php`).
   The same form at s.264(1) was read and is noted in the file.
4. Defined name: `fix-classes/class4-defined-name-reg-19-99.json`.
   M.R. 19/99 s.1(1) defines "Act" as The Adoption Act. The
   file lists every numbered reference in the 14 sections that
   cite "section N of the Act" (ss.1, 5, 6, 7, 8, 15, 16, 18,
   21, 22, 26, 27, 31, 32), each one external to The Adoption
   Act, plus the internal "of this regulation" citations in the
   same sections.
5. Cited document: `fix-classes/class5-cited-document-en-a120-s38-1.json`.
   The Arbitration Act, C.C.S.M. c. A120, s.38.1: "rule 70.31
   of the Court of King's Bench Rules" (FR: "la règle 70.31
   des Règles de la Cour du Banc du Roi"). The Rules are a
   separate document; the citation is never an internal
   reference of the host Act.
6. Combined labels: `fix-classes/class6-combined-labels-pair-a2.json`.
   The Adoption Act, C.C.S.M. c. A2: s.107.8 "sections 107.1
   to 107.7" / "articles 107.1 à 107.7" and s.119.4(1)
   "sections 118 to 119.1" / "articles 118 à 119.1". Split
   into individual sections, the two languages cite identical
   internal targets; the expected divergence is zero.
7. Block attribution: `fix-classes/class7-block-attribution-notes-reprints.json`.
   Three positive cases and one negative finding. Positive:
   the `<p class="note">` amendment credits inside M.R. 19/99
   section rows (55 note blocks counted in that document);
   the NOTE row headed "131 to 134" in The Adoption Act, which
   is not four sections; and the Schedule to The Intercountry
   Adoption (Hague Convention) Act, C.C.S.M. c. A3, which
   reprints the Hague Convention as Articles 1 to 48 (row ids
   `S_1` to `S_48`), whose references belong to the Convention.
   Negative: no "Amendments Not in Force" or "Related
   Provisions" block, and no not-yet-in-force printed block,
   exists in the Manitoba HTML consolidations searched (every
   row of the 192 Acts cached at writing time, chapters A to C,
   plus the Highway Traffic Act sample; the search strings and
   the one unrelated hit are recorded in the file). Manitoba
   marks history through note credits and NOTE rows only.
8. Small complete instrument: `pair-a7.json`. The Age of
   Majority Act, C.C.S.M. c. A7: all 9 sections, both
   languages, full structure and all 4 references, end to end.

## Corrections

- Correction (Dec 10, 2026, golden author, on re-reading the
  cached source): `class4-defined-name-reg-19-99.json` was
  missing one record per language at body:6. Section 6 of
  M.R. 19/99 cites, in order, "section 31 of the Act"
  (clause (a)(ii)), "section 26 of the Act" (clause (c)),
  "section 13 of the Act" and "section 16 of The Child and
  Family Services Act" (clause (e)), and "section 33 of the
  Act" (clause (f)): four citations to The Adoption Act plus
  one to The Child and Family Services Act. The file's own
  notes listed all five, but its records at body:6 held only
  three Adoption Act records: the "section 13 of the Act"
  record was dropped in transcription (FR mirror: "article 13
  de la Loi", between "article 26 de la Loi" and "article 16
  de la Loi sur les services à l'enfant et à la famille").
  One external record for The Adoption Act (EN) / Loi sur
  l'adoption (FR) was added at body:6 in each language, in
  document order before the Child and Family Services Act
  record. The omission was found by the generator's
  check-golden.py, which failed class4 by exactly that one
  record per language; the correction was made from the raw
  cached source (`src-data/docs/regs/019-99.php`), not from
  generator output. No other class4 record was changed.
- Re-verification (Dec 10, 2026): class1 and class3, first
  written from the fetcher's sample downloads before the
  cache landed, were re-read against the cached copies
  (`src-data/docs/regs/019-99.php`,
  `src-data/docs/acts/h060.php`). Class1 agrees in full: all
  66 section identities per language (body 1 to 58, Schedule
  A Part 1: 1, 2; Schedule A Part 2: 1 to 6), every
  subdivision count, the s.1 defined terms in each language's
  printed order, and its one reference (Schedule A Part 1
  s.2, "section 1" / "l'article 1", internal to schA-p1:1).
  Class3 agrees on its records: s.242.3 subdivisions 88 (EN)
  and 86 (FR), and the six external Criminal Code / Code
  criminel records at s.242.3(3)(a) (provisions 320.13,
  320.14, 320.15, 320.16, 320.17, 320.18 in both languages).
  One prose error in class3's notes was corrected in the
  same pass: the notes sentence gave the s.242.3 subdivision
  counts as "EN 51, FR 49", contradicting the file's own
  section entries; a fresh count of the cached page gives
  88 and 86, and the sentence now says so. No class1 or
  class3 record was changed. This resolves the caveat in
  "What could not be covered" below for class1, class3 and
  class4: the cached copies match the samples on everything
  these files record, apart from the class4 omission above,
  which was in the golden file, not in the sample.

## Printed-structure surprises (for the generator team)

- French defined terms in M.R. 19/99 s.1 are printed in French
  alphabetical order, English terms in English alphabetical
  order: the two columns of the same row hold the definitions
  in different orders.
- Four sections of M.R. 19/99 print different numbers of
  indented blocks in the two languages (s.16: EN 16, FR 15;
  s.20: EN 9, FR 7; s.42: EN 9, FR 8; s.33: EN 2, FR 0). The
  French s.33(1) is rewritten as a single sentence with no
  clause list at all. These are real printed differences, each
  verified by reading both columns; a checker that assumes the
  two languages always split blocks the same way will report
  false structure divergences on this regulation.
- The Highway Traffic Act s.242.3(25.1) prints 2 indented
  blocks in English and none in French.
- The Adoption Act's NOTE row after s.130 is itself headed by
  a combined label ("131 to 134" / "131 à 134") for sections
  that no longer exist. A combined-label splitter that runs
  before block attribution will invent four phantom sections.
- The English heading of Age of Majority Act s.7(2) reads
  "Application of section" where the French reads "Application
  du présent article". Headings are not identity; the pair
  still matches.
- In the Hague Convention reprint (c. A3), Articles 12, 13 and
  24 print their heading in one row and their body text in a
  following row with no id. Row count is not article count;
  the id set `S_1` to `S_48` is the reliable identity list.
- "Division" in Manitoba adoption law is a subdivision of a
  Part of the enabling Act, and the French text renders it
  "section" (M.R. 19/99 s.1(2): EN "a reference to a Division
  is a reference to a Division of Part 3 of the Act", FR
  "toute mention d'une section vaut mention d'une section que
  contient la partie 3 de la Loi"). Division and section
  numbers share one number space in citations like "Division
  5 or 6"; they carry no section number of the host instrument
  and are not recorded in these files.

## What could not be covered

- No Manitoba analog of the federal "Amendments Not in
  Force" / "Related Provisions" block was found; see case 7
  for the search and its evidence. If the generator's MODEL
  declares such a block type for Manitoba, this corpus records
  that the source does not have one.
- A citation of the National Building Code, a CSA standard or
  the Manitoba Fire Code by section or part was not found in
  the instruments read for this corpus; the cited-document
  case uses the Court of King's Bench Rules instead, which
  the Arbitration Act cites by rule number. Building-code
  regulations sit in the regs cache, which had not landed when
  this corpus was written.
- Two source pages (M.R. 19/99 and the Highway Traffic Act)
  were read from the fetcher's own sample downloads of the
  official URLs, taken minutes before the cache run reached
  those chapters, because the cache was still filling. The
  cache paths they land at are named in the case files; if the
  cached copies differ from the samples, the affected files
  are class1, class3 and class4.
