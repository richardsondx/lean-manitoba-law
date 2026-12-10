# Steward charter and run record: Lean Manitoba Law

## The job

A Steward run of the provincial and territorial law in Lean
program, approved by Richardson Dec 8, 2026: build the
Manitoba repo to the same definition of complete as the
federal repo (lean-canadian-law) and the Ontario pilot
(lean-ontario-law), from Manitoba's official source only, and
push it as a public repo. No rules layer. Nothing posted to X
or anywhere else.

## Scope

The structure layer and the reference-proof layer, for
Manitoba law as published by Manitoba Laws:

- every current C.C.S.M. Act and consolidated regulation the
  official source serves (517 Acts and 1,095 regulations, each
  one bilingual page read as two language instruments: 3,224
  instrument records), as generated Lean values
- kernel-proved reference checks per instrument (internal,
  external, definition references), over references extracted
  from the untagged official text by documented patterns, with
  the extraction precision measured on a hand-judged sample,
  the internal fault list's composition measured on a seeded
  sample of the list itself, and the inverse problem floored
  by a seeded sample of resolved internal citations
- executable checks for duplicate designations and for
  English/French structural divergence
- a generated results folder, a full build record, branding,
  README

Out of scope: the typed rules layer; meaning-level
English/French comparison; an Act-family scope rerun of the
definition check; municipal Acts, private Acts, annual Acts,
and regulations under non-CCSM Acts (MODEL.md E1); the other
12 provinces and territories (each is its own Steward run).

## Verification standard (adopted Dec 8, 2026)

Adopted from the program brief,
`~/workspace/provincial-law-lean-BRIEF.md`, on Richardson's
order of Dec 8, 2026. The brief's text is the canonical
wording for now; the federal CHARTER will carry the canonical
text once its fix unit lands. The standard, in substance:

1. The generator declares its modeling assumptions in
   writing: what a reference belongs to, how labels are
   compared, what each block type in the source means, what
   is excluded and why. For Manitoba that register is
   [MODEL.md](MODEL.md).
2. A golden corpus: a few instruments whose expected
   structure and references are written by hand from the raw
   official source by an agent who is not the generator,
   covering every block type the source has. The generator
   must reproduce them exactly, checked on every generator
   change. Manitoba's golden corpus is in `golden/`, checked
   by `tools/check-golden.py`.
3. A model audit role, separate from the verifier: it starts
   from the raw source and the statute text, reads the
   generator's rules, and hunts for classes of legal material
   the rules misread, sampling by anomaly (biggest clusters,
   strangest labels, most-faulted blocks). Its record is in
   VERIFICATION.md.
4. Hard gate: this repo is not judged complete while a
   declared assumption is untested, a golden case fails, or
   a model-audit finding is open. Any item open at push time
   is written into the README limits.

Manitoba difference, noted explicitly as the standard
requires: the source is one bilingual HTML page per
instrument (not one document per language, as in Ontario),
and it tags no references, so the golden corpus tests parsing
and reference extraction together, and the extraction
patterns carry a measured precision (results/precision.json)
that the federal build does not need. The four Ontario
reader-feedback classes (name scope over lists and lead-ins,
defined names, cited documents, and the local definition
scope) are implemented from day one (MODEL.md R9, R10, R11),
not retrofitted.

## Completion predicate

The run is done when all of these hold, checked by an
independent verifier and a judge in fresh context:

1. The generator covers every document the official source
   serves, with part/schedule context in section identity.
   Exclusions are named, with the source-side reason.
2. Reference checks are proved in Lean per instrument, with an
   exact fault list per instrument. Kernel proofs and
   executable checks are never blurred, and the untagged-text
   extraction is labelled and measured wherever its numbers
   appear.
3. results/ holds the full generated fault lists, counts, and
   the precision measurement.
4. The library builds and every shard checks from a clean
   state: no sorry, no native_decide, no extra axioms.
5. Branding files exist under assets/ and the SVGs render.
6. README.md states the real generated counts, the method, the
   results with honest breakdowns, the build, the reproduction
   steps, the sources with dates and licence terms, and the
   limits.
7. The repo is pushed: remote HEAD equals local HEAD, and the
   GitHub page shows the README.
8. The verification standard's hard gate holds: every
   assumption in MODEL.md is tested by the golden corpus or
   the model audit or is named open in the README limits;
   every golden case passes; no model-audit finding is open.
9. The four federal lessons (adopted Dec 8, 2026, after the
   federal build's post-verification findings) are each ruled
   on against the Manitoba source, in MODEL.md and by the
   model audit reading the source behind each item: block
   attribution (T1 to T5, with the negative finding at T2),
   combined labels split in both languages before any
   comparison (I2, with block attribution running first, B7),
   table references classed separately from the start (B6),
   and section identity (I1). Until the audit reports per item
   and the golden corpus passes with those cases included,
   every count and fault list in this repo is PROVISIONAL and
   the README says so; headline numbers stand as final only
   when this unit passes.
10. The licence unit: the repo's licence record states
    Manitoba Laws' own terms verbatim (quoted in LICENSE and
    in the README licence section), states the research
    reading the project proceeds on, states that written
    consent from King's Printer for Manitoba was NOT sought,
    and states that the maintainer will respond promptly to
    any objection from King's Printer, including removing
    material if required. The record never claims Manitoba
    granted a licence it did not grant.

## Unit record

Filled at close-out. Full record in VERIFICATION.md.

- Generator: see VERIFICATION.md and results/counts.json.
- Golden corpus: 8 of 8 cases pass on the generator's run.
  One case was open at first build (class4, M.R. 19/99
  s.6): a disagreement between the golden file's reference
  records (four records at that site) and the raw text plus
  the golden file's own notes (five citations at that
  site). The golden author corrected the file; the
  generator was not changed for it. See VERIFICATION.md.
- Licence unit: the licence record is in LICENSE and the
  README licence section, in the form unit 10 requires.
- Build: the library builds and all 44 shards pass the
  kernel check (results/build-log.txt). The first build's
  run completed in two passes after the first was stopped
  by memory pressure from other work on the shared machine;
  the model audit fix cycle's build ran in one pass, 44
  PASS and no FAIL.
- One repair to MbLaw/Basic.lean as delivered: line 88
  used an unbound identifier (`rest`) and the file did not
  compile; the generator bound it in the pattern, the
  reading the surrounding code requires, changing no
  definition's meaning. Recorded in VERIFICATION.md and in
  the generator's report to the coordinator.

## Fix cycles during generation

- F-string quantifiers: the generator's `rf"..."` patterns
  carry their `{m,n}` quantifiers doubled (`{{3,140}}`), as
  the Ontario generator does, because a single-braced
  quantifier inside an f-string is evaluated as a tuple and
  the pattern silently never matches. A cleanup pass that
  "fixed" the doubled braces broke the trailing-name,
  chapter, unmarked-name, court-rules, and cited-document
  patterns; the failure showed up as missing golden records,
  the braces were restored, and the lesson is recorded here:
  in an `rf"..."` pattern, `{{m,n}}` is correct and `{m,n}`
  is a bug.
- Invisible characters: the source prints word joiners
  (U+2060) inside designators ("16(1)⁠(c)"), which broke the
  trailing-designator patterns for "clause 16(1)(c) of ..." and
  "clause 120(2)(a) of the Act". The parser now removes word
  joiners and zero-width characters from every captured
  string.
- Schedule part headings: inside a schedule, a Part heading
  prints as an `h3` element (id `P1s`) inside an unnumbered
  row, not as a part row. The first parse put all of Schedule
  A's sections in one context; the parser now reads those
  headings and produces the `schA-p1` / `schA-p2` contexts
  the golden corpus expects.
- Unmarked indented blocks: a clause-list paragraph with no
  clause marker (M.R. 19/99 s.16) is an indented block and
  counts as a subdivision of its indent level; the first
  parse counted it as a continuation and the golden
  subdivision counts were short by one in each such section.
- Italic defined terms: French text cites the defined name in
  italics ("article 36 de la «Loi»", once misprinted by the
  source as "«Loi.»"). The trailing-name pattern now routes a
  one-word italic name through the instrument's definitions
  before treating it as a name as written.
- Self-designations: "subclause 5(1)(a)(i)" inside s.5 was
  first recorded as an internal reference to section 5. It is
  a reference inside one provision, and the golden corpus
  does not record it; the extractor now claims such spans
  without recording them (MODEL.md R2).
- Numbered schedules (first full parse): the provincial
  roads regulations carry over a hundred numbered schedules
  (SCHEDULE 1 to SCHEDULE 122 and beyond), whose section rows
  have ids like `9_1`. The first parse knew only lettered
  schedules, so every schedule section's text fell into the
  last body section as orphan text. The parser now opens a
  context per numbered schedule (MODEL.md B3).
- Land descriptions (first full parse): the same
  regulations, and the land designation regulations, describe
  land in Dominion Land Survey terms ("Section 6-1-3
  E.P.M."), and the bare-citation pattern read each survey
  triple as three provision citations: 19,336 internal faults
  in the first full parse, over 14,000 of them in the roads
  and land regulations. A land-description rule now claims
  those spans without recording them (MODEL.md R2a). The
  first version of the rule missed multi-digit township
  numbers ("Section 5-14-12") because its triple pattern
  allowed only single digits in the middle; that is fixed.
- Schedule forms found by the anomaly pass (first and second
  full parses): schedule subsection rows (`A_7(2)`) first
  read as new sections; a lettered schedule's section rows
  kept the previous schedule's context (Schedule B's sections
  recorded as Schedule A's); schedule headings that carry
  their own row id (`SchC`) never opened their context, so a
  form schedule's numbered rows duplicated the body's;
  schedules divided into Standards (STANDARD I to V in
  M.R. 27/2002) restart numbering with no context change;
  a subsection row printed before its section row (The
  Elections Act's 183(0.1)) duplicated the section; empty
  anchor rows repeated in reprints (The Insurance Act's
  schedule) duplicated articles; a bare SCHEDULE heading
  with no letter (The Child Custody Enforcement Act's Hague
  Convention reprint) never opened a context, and its
  articles print as plain paragraphs. Each form is now read
  as MODEL.md B3, B5, and T4 state.
- Adopted-code rule numbers (second full parse): the
  Manitoba Electrical Code regulation's schedule amends the
  Canadian Electrical Code rule by rule ("articles 6-402 à
  6-412"), and the bare pattern read each rule number as a
  provision range: 2,678 French internal faults in one
  regulation. The N-NNN and N-NNNN forms are claimed, not
  recorded (MODEL.md R11a). The same parse found the NERC
  Rules of Procedure lists in the Reliability Standards
  Regulation, now governed as cited-document records (R9),
  and that regulation's appendix-section lists (R11b).
- Name scope completions (second and third full parses):
  name-first lists ("«The Consumer Protection Act»
  subsection 13(2) (title) ..."), name-only heading
  paragraphs (the Real Property Regulation's lists),
  "(Canada)" lead-ins ending in a colon, trailing names
  after keyword-repeating enumerations (M.R. 139/2000 s.4),
  "following provisions of the Act" lead-ins with no colon,
  and a defined name governing its whole paragraph
  (Manitoba's Income Tax Act on the federal Act). Each form
  is stated in MODEL.md R9 and R10.
- The empty defined term (third full parse): a definition
  paragraph whose quoted term is an empty string in the
  source harvested a defined name with an empty key, and the
  paragraph governor then matched every "de la ..." phrase
  in the instrument: The Cooperatives Act's French text
  recorded hundreds of its own sections as citations of The
  Vital Statistics Act. The harvest now skips terms shorter
  than two characters, and the extractor filters them too.
  This one bug accounted for most of the French external
  faults and most of the English/French divergences in that
  parse.
- The Rules' own vocabulary (fourth full parse): the Court
  of King's Bench Rules (M.R. 553/88) cite themselves with
  "rule" and "subrule", words the citation keyword set did
  not carry, so the English text recorded 25 of its own
  cross-references where the French recorded 127. "rule",
  "subrule", and "règle" are citation keywords now; the
  regulation records 656 English and 637 French internal
  references. The same parse showed two smaller defects in
  that instrument: rule headings print as paragraphs inside
  the first row of each rule ("RULE 48 ...") and were read
  as citations (MODEL.md T3), and zero-padded ranges
  ("rules 1.01 to 1.06") expanded to labels the text never
  named (MODEL.md R8). Both are fixed.
- Stale shards (before the first build): the emit step did
  not clear the Gen directory, so shard files from earlier
  parses survived beside the current set and would have
  been kernel-checked against data no longer in the index.
  Emit now removes every Gen/*.lean file before writing;
  the final set is 44 shards.
- Model audit fix cycle (Dec 10, 2026): the auditor's
  measurements of the first build (precision 0.96; fault
  composition 74.5 percent misread) came with eight FIX
  REQUIRED findings. The fixes, each stated in MODEL.md:
  overview NOTE paragraphs are note blocks (T1); a schedule
  article's label is recovered from its printed heading
  when the row id duplicates an earlier article's (I3);
  old-format rows with no id take their section from the
  secnum span under guards (I4); rule-code instruments
  carry whole-unit group identities (I5); in-section rule
  lists are indexed under a rules context (I6); "of that
  Act" resolves to the instrument named most recently in
  the section (R6); governance is strong or weak, a weak
  governor never sweeps the citing instrument's own
  provisions, a trailing mention governs only the list it
  trails, and a paragraph that claims a citation is not a
  lead-in (R9a); the definition harvest requires the named
  instrument to be the definition's direct object, and
  chained definitions inherit (R10); standards and
  National Instruments are cited documents by designation
  and by number (R11); amendment instructions and quoted
  text in schedules, and form numbers, are claimed and not
  recorded (R12). Two defects found on the way: a clause
  marker made every clause paragraph "list-like", which let
  a strong governor reach items printed before the claim
  that set it (M.R. 246/2004 s.19.9 again); and capturing
  h5 headings made heading-only rows read as non-empty,
  which duplicated a reprinted article (c. I63, Article 45
  and Article 45 bis) until heading text was excluded from
  the row text again. The corpus was regenerated and
  rebuilt; the internal fault list fell from 1,654 to 798
  rows and the external from 5,377 to 4,955, and the golden
  corpus passes 8 of 8. The auditor re-draws and re-judges
  the measurement samples on the new build; the first
  build's verdict files stand as its record.
- Defined-name fix cycle (Dec 10, 2026): the auditor's
  re-measurement of the second build put precision at
  0.965 and the fault composition at 20.0 percent genuine,
  but the inverse floor rose to about 100 of a 228-row pool
  (44 of 100 sampled name-attached resolved internal
  citations really other-instrument citations, 35 of them
  silent), dominated by French regulations citing "article
  N de la «Loi»" where the regulation also has a section N.
  The confirmed mechanism, stated in MODEL.md rule R10:
  the definition harvest never recorded «Loi» (the French
  term prints with its own quotation marks and the
  parser's italic wrap adds a second pair, so the
  paragraph opens "« «Loi» » ..." and the direct-object
  test failed; the English ""Act" means «...»;" form failed
  the same test because the verb stripper expects a space
  after the verb), and the citation often never reached
  the name (French subdivision designators print without
  their opening parenthesis, "4(1)d)", "3(30.1)a)", and
  lists repeat their keyword with its article, "ou au
  sous-alinéa ...", either form breaking the list span
  before "de la «Loi»"). The fixes: the harvest collapses
  the doubled guillemets and accepts the verb alone; the
  list pattern carries the bare designators, the
  article-carrying keyword repetitions, "sous-alinéa" and
  "sous-paragraphe" as keywords, and "ainsi que" as a
  separator; a term defined as a range of the Act's
  provisions (M.R. 113/2024's "Prompt Payment Division")
  is an Act-family name; and a lead-in naming a regulation
  by number governs its list (the English half of M.R.
  246/2004 s.19.1; the French half is disclosed, not
  fixed). Checked against the auditor's own sample, 30 of
  the 44 misresolved rows now record external; the 14
  remaining are companion-item and anaphoric forms under
  rule R9a's tradeoff. The corpus was regenerated and
  rebuilt: internal faults 798 to 645, external 4,955 to
  4,727, divergences 1,091 to 964, golden 8 of 8, build 44
  PASS, 9,672 theorems. Six measured classes were
  disclosed in the README limits with the auditor's sizes
  instead of being fixed (M.R. 67/99, M.R. 139/2000 s.4,
  c. C308 s.2, M.R. 99/2015, the Northern Affairs preamble
  quotations, M.R. 163/2018's "section 181 certificate"),
  plus the French half of M.R. 246/2004 s.19.1. The
  auditor re-draws and re-judges the samples on this
  build; the earlier builds' verdict files stand as their
  records.
