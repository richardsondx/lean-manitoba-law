# Modeling assumptions register: Lean Manitoba Law

Adopted under the verification standard in CHARTER.md. Every
assumption the generator (`tools/generate.py`) makes about the
Manitoba Laws source is declared here. Each assumption is
either tested by the golden corpus (`golden/`,
`tools/check-golden.py`), covered by the model audit, or named
as open in the README limits. The hard gate: this repo is not
complete while a declared assumption is untested, a golden case
fails, or a model-audit finding is open.

## What the source is

- A1. Manitoba Laws (https://web2.gov.mb.ca/laws/) publishes
  each consolidated instrument as ONE bilingual HTML page:
  English in `div.regcol-e`, French in `div.regcol-f`, inside
  `div.regrow` rows. The `?lang=en` and `?lang=fr` pages carry
  the same legal text (the fetcher verified the columns are
  identical in substance; only the page chrome differs), so
  each instrument is fetched once and read as two instruments,
  one per language. The HTML is unofficial; only the bilingual
  PDF of an Act is an official copy (see README, Sources).
- A2. The catalogue (`src-data/catalogue.json`, built by
  `tools/fetch.py` from the site's own index pages) gives each
  Act's file, title, and C.C.S.M. chapter, and each
  regulation's file, number, title, and enabling-Act chapter
  (the index row's class). A regulation's enabling Act in R4
  is the catalogue's chapter.

## What a block is

The page is a sequence of `div.regrow` rows. Each row carries
its provision designator as its `id`. The generator's reading:

- B1. A row whose id is a plain label (`"1"`, `"4.1"`,
  `"26.0.1"`) opens a new section with that label. A row whose
  id is `label(sub)` (`"1(2)"`, `"5(1.1)"`) is a subsection row
  of that section: its first paragraph is the subsection
  itself. A row whose id is a range (`"4.4-4.20"`, a repealed
  range printed as one row) is split by I2. The table-of-
  contents row (`id="mainTOCdiv"`) and the page chrome rows
  carry no law structure and are skipped.
- B2. Inside a section, each `<p>` is a subdivision unit,
  classed by its printed form: a `def1` paragraph is a
  definition (`def:term`); a paragraph carrying a
  `<span class="clause">` marker is a subdivision whose kind
  comes from the marker and the indent class (`ind1` letter
  marker: `p`; `ind2`: `cl`; `ind3`: `ssc`; roman markers:
  `sp` at ind1, `scl` at ind2, `ssc` deeper; a numeric marker
  is a subsection, `ss`); an unmarked indented paragraph is a
  subdivision of its indent level (`p:` at ind1, `cl:` at
  ind2, `ssc:` at ind3); any other later paragraph of the
  section is a continuation (`cont:`). The marginal heading
  (`h6.secheading`) is not a subdivision and carries no
  operative text. The first paragraph of a section row, whose
  `<span class="secnum">` carries a subsection designator
  (`1(1)`), is that subsection (`ss:(1)`).
- B3. Headings: a part-heading row (id `P1`, `PI`, `PI.1`, ...)
  or, inside a schedule, a part heading printed as an `h3`
  inside an unnumbered row (id `P1s` on the heading element),
  names a Part. Parts of the body do NOT restart numbering
  (Manitoba body sections run continuously across Parts), so
  the body is one context. A centred division heading
  (unnumbered row, heading text only) has no numbering effect
  and carries no operative text. A schedule-heading row
  (unnumbered row whose text starts SCHEDULE (EN) / ANNEXE
  (FR) plus a letter or a number) opens a schedule context
  named for its token (`schA`, `schB`, ..., `sch9`,
  `sch58.1`): some regulations carry many numbered schedules
  (the provincial roads regulations run past SCHEDULE 122),
  whose section rows carry ids `Number_Label` (`9_1`) and sit
  in the numbered schedule's context. A part heading inside a
  schedule opens a sub-context (`schA-p1`, `schA-p2`):
  numbering restarts inside each part of a schedule (the
  Adoption Regulation, M.R. 19/99, Schedule A: Part 1 has
  sections 1, 2 and Part 2 has sections 1 to 6, all with row
  ids `A_1`, `A_2`, ...). Schedule section rows carry ids
  `Letter_Number` (`A_1`); the articles of a reprinted
  instrument carry ids `S_1` to `S_48` and sit in the generic
  schedule context `sch` when the schedule has no letter of
  its own (T4). A few source rows carry malformed ids that
  are not designations at all (the Electrical Code
  regulation's `S_S_64-110 Unbalanced` rows, an artifact of
  the publisher's system): a schedule row id whose label part
  is not a plain dotted number opens no section, and the row
  is read as a continuation of the section it follows. A schedule with no numbered sections (a forms
  schedule, M.R. 19/99 Schedule B) adds no identities; its
  text is table text (B6) or schedule text sited by context
  alone (R2).
- B4. A `<p class="note">` block is an amendment credit (links
  and references to S.M. chapters or M.R./R.M. numbers). It is
  not host text: it is excluded from the host instrument's
  text and counted in the parse log (`notesExcluded` in
  `results/counts.json`). A standalone NOTE row (an unnumbered
  row, or a row whose whole operative text is a NOTE) is
  editorial matter, not law (T1).
- B5. A repealed unit prints as a row whose text is
  "[Repealed] ..." (EN) / "[Abrogé] ..." (FR): the label
  exists as a section identity, with no subdivisions and no
  text. A numbered section row whose whole text is a NOTE
  (The Intercountry Adoption (Hague Convention) Act, c. A3,
  s.9) likewise keeps its identity and carries no text and no
  references. Two source artifacts are declared here. A
  subsection row can print before its section row (The
  Elections Act, c. E30, prints 183(0.1) before 183): the
  subsection opens the section record and the section row
  fills into it, so the identity is one section. An empty
  anchor row (no text in either column) whose identity
  already exists is not a second section (the reprinted
  schedules in The Sale of Goods Act, c. S11, and The
  Insurance Act, c. I63, repeat a few). The converse also
  occurs and is kept: The Labour Relations Act, c. L10,
  prints the current s.94.1 and, later, the repealed
  predecessor s.94.1 as its own "[Repealed]" row. Both
  records stand, and the duplicates check reports the
  identity, because the source itself prints it twice.
- B6. Text inside `<table>` elements carries no section
  structure. References inside table text are a class of
  their own (table references): extracted with the same
  patterns, sited at the containing section (or by context
  alone in a schedule with no sections), counted in
  `results/counts.json`, listed in `results/table-refs.csv`,
  and never mixed into the main reference classes or the Lean
  data. Manitoba regulations are table-heavy (fee tables,
  forms lists), and table numbers read as section citations;
  the separate class is what keeps the main classes clean
  (federal lesson 3).
- B7. Block attribution runs BEFORE label splitting: a NOTE
  row headed by a combined label (The Adoption Act, c. A2:
  the row headed "131 to 134" / "131 à 134" after s.130,
  whose whole text is a NOTE about the original Act's Part 8)
  is a note block, not four sections. The splitter never sees
  it (federal lesson 2, with the ordering stated; golden
  class 7).

## Section identity

- I1. A section's identity is the pair (context, label): its
  part or schedule context plus its designation. Numbering
  restarts inside schedules and inside parts of schedules, so
  the label alone never identifies a section. Internal
  references are checked against the identities in the
  context they name (R3), in Lean as in the generator.
- I2. A combined or ranged label ("69-76", "42.2-42.6",
  "12.1.1 à 12.1.6", "8 et 9") is split into the individual
  designations it covers, in both languages, before any count
  or English/French comparison. A label whose parts have
  different dotted prefixes is a single designation in a
  hyphenated numbering scheme, not a range. A range whose
  endpoints cross a dotted prefix boundary ("118 to 119.1")
  cannot be enumerated arithmetically; when it appears as a
  citation, it expands to the target instrument's own section
  labels inside the interval (the Adoption Act's ss.118,
  118.1, 119, 119.1), and when it appears as a section label
  it stays one section under the canonical hyphen spelling
  (Ontario's canon_label rule, ported).
- I3. A schedule row whose id duplicates an earlier
  article's id takes its label from its printed heading when
  the heading carries one: the CISG Act (c. S11) prints
  Article 50 in a row id'd `S_5`, the same id as Article 5,
  under the heading "Article 5 0" (English) / "Article 50"
  (French); the heading's number, spaces removed, is the
  label (audit finding 6).
- I4. Old-format pages carry rows with no id at all, the
  section number living only in the first paragraph's
  `secnum` span (The Survivorship Act, c. S250, has no row
  ids; its whole text fell to front matter before this rule).
  Such a row is a section or subsection row when the guards
  hold: body context; the page either has no id'd section
  rows or a body section is already open; and the number
  does not go backwards (it is the open section's own number
  or not smaller than the last section's). Quoted foreign
  text at the front of a page (a regulation reprinting an
  Act's provisions out of order) fails the guards and stays
  continuation text, as before.
- I5. Whole-unit identities. In a rule-code instrument (a
  context carrying at least ten two-digit decimal
  provisions, as the Court of King's Bench Rules carry
  54.01, 54.02, ...), a citation of the whole unit ("Rule
  54", "Règle 75") cites the group. The index carries the
  group label as an identity of its own in that context,
  flagged in the generated data, so such citations resolve;
  the counts keep group identities separate from the
  instrument's printed sections (audit finding 9).
- I6. In-section rule lists. Some instruments print a
  numbered list of rules inside one section (M.R. 13/2009
  s.8's rules 1 to 17; M.R. 86/2004 s.4's rules; M.R.
  31/2001 s.3's «Rule 1» heads). When a body section's own
  lead-in names rules ("the following rules:", "les règles
  énumérées ci-dessous") or the section prints «Rule N» /
  run-in "Rule N" heads, and the items run from 1 in order
  (at least three), the items are indexed under the context
  "rules", flagged in the generated data and counted
  separately. A rule-code instrument (I5) is excepted: its
  own provisions are the rules. A citation by the rule
  keyword ("règle 17") whose number is an indexed rule and
  is not also a section of the instrument records against
  the rules context (audit finding 10).

## Block attribution: whose references a block's are

- T1. Amendment credits (`<p class="note">` blocks) and NOTE
  rows: the citations in them belong to the amending
  instruments and to the instrument's history, not to the law
  the block sits in. They are excluded from the host entirely
  and counted (B4). 55 note blocks sit inside M.R. 19/99
  alone (golden class 7). An "overview" paragraph whose text
  is a NOTE (`<p class="overview"><b>NOTE: ...</b></p>` inside
  a section row, four in the corpus) is the same material in
  another dress: it is marked as a note block at parse time
  and excluded the same way (audit finding 2; The Election
  Act, c. E27, s.123, carried two false internal records
  before the rule).
- T2. Not-yet-in-force and related-provisions blocks: the
  Manitoba HTML consolidations have none. The golden corpus
  searched every row of the cached Acts for "not in force",
  "not yet in force", "pas encore en vigueur", and "non en
  vigueur" and found no such block (one unrelated French
  sentence in The Condominium Act, s.51(2)); Manitoba folds
  amendments into the consolidation and marks history only
  through note credits and NOTE rows. There is therefore no
  attribution rule to state for a block type that does not
  exist here, and any in-force section's citation is checked
  against the consolidation as printed. (One of the four
  federal lessons, checked against the Manitoba source;
  golden class 7 records the search.)
- T3. Headnotes, marginal headings, tables of contents, and
  page chrome: any citation forms in them belong to the
  editor's apparatus, not to the law. Excluded (B2, B3).
  The Court of King's Bench Rules (M.R. 553/88) print each
  rule's heading as a paragraph inside its first row ("RULE
  48 COMMENCEMENT OF PROCEEDINGS", "RULE 61 (Reserved)"); a
  paragraph that is only such a heading carries no host
  references and no extraction runs on it. The same holds
  for a heading paragraph printed inside a later row ("RULE
  38 APPLICATIONS — JURISDICTION AND PROCEDURE" inside rule
  37.12's row).
- T4. A schedule that reprints another instrument (the Hague
  Convention reprinted as the Schedule to The Intercountry
  Adoption (Hague Convention) Act, c. A3, articles 1 to 48,
  row ids `S_1` to `S_48`): the reprinted text's references
  belong to the reprinted instrument. In this corpus they are
  sited in the schedule's context (`sch`), internal
  references are checked only within that context, and the
  host body's citations of the reprinted instrument ("Article
  45 of the Convention", "Articles 15 to 21 of the
  Convention") are external records naming it, through the
  host's own definition of "Convention" (R10). The corpus
  does not split a host instrument into two instruments.
  Articles 12, 13, and 24 of the reprint print their heading
  in one row and their body text in a following unnumbered
  row; the unnumbered row's text belongs to the article it
  follows. A reprint schedule may also carry no letter and no
  row ids at all: The Child Custody Enforcement Act, c. C360,
  prints "SCHEDULE CONVENTION ON THE CIVIL ASPECTS OF
  INTERNATIONAL CHILD ABDUCTION" as a bare schedule heading
  and the Convention's articles as plain paragraph rows
  ("Article 1 The objects of the present Convention are
  ..."). A bare SCHEDULE / ANNEXE heading opens the generic
  schedule context, and in a schedule context a paragraph
  that opens with "Article N" opens that article as a
  section of the context.
- T5. Forms inside schedules (forms lists, fee tables):
  their text is table text (B6) or schedule text sited by
  context alone when the schedule has no sections (R2).
  Drafting instructions inside a form are not citations (R2).

## What a reference is, and what it belongs to

- R1. A reference belongs to the section whose text contains
  it. Front-matter text before the first section belongs to a
  synthetic "frontmatter" context. Text of a schedule that has
  no numbered sections is sited by its context alone.
- R2. References are extracted from visible text only, by the
  patterns in `tools/generate.py`, English and French
  mirrored. Italic spans are wrapped in « » markers before
  stripping, so a citation that names an instrument in italics
  ("section 12 of the «Court of King's Bench Rules»") is
  distinguishable from plain text. A reference carries a
  provision number: a bare mention of an instrument by name,
  with no section or rule number, is not a reference and is
  not recorded. A citation to a Part, a Division, or a
  Schedule as a whole, with no section number, is not recorded
  (Manitoba adoption law's Divisions share the section number
  space in phrases like "Division 5 or 6"; they carry no
  section number of the host instrument). A citation of a
  subdivision of the citing section itself, carrying the
  section's own number with a designator ("subclause
  5(1)(a)(i)" inside s.5), is a self-reference inside one
  provision, not a section reference, and is not recorded;
  "subsection (1)" and "the present section" carry no section
  number and are not recorded either.
- R2a. Land descriptions are not citations. Manitoba
  designation regulations (provincial roads, provincial
  forests, wildlife lands) describe land in Dominion Land
  Survey terms: "Section 6-1-3 E.P.M." is section 6,
  township 1, range 3 of the survey grid, and land lists
  print "Sections 3, 4 and 5" or "sections 1, 2 and 3" under
  a township heading. A citation keyword followed by a
  hyphenated section-township-range triple is claimed and
  not recorded, in any paragraph; in a paragraph carrying a
  survey marker (a Township or canton number, E.P.M. or
  W.P.M., a meridian), every still-unclaimed bare span is a
  land section and is not recorded; in a paragraph carrying
  only the weaker survey words, a capitalized "Section" list
  or a list governed by a township or range phrase is not
  recorded. A numbered provision citation never takes the
  triple form, and a genuine citation in such a paragraph
  almost always names its instrument (and so is claimed by
  the named passes first). This rule removed the single
  largest fault cluster of the first full parse: the three
  provincial roads regulations alone produced over 8,900
  phantom internal faults at one site each before it.
- R3. A bare citation ("section 12", "subsection 5 (2)",
  "article 12", "paragraphe 5 (2)", "alinéa 5 (2)") is an
  internal reference to the same instrument. It resolves
  against the citing section's own context first (body or the
  same schedule part); if the label is absent there but
  present in another context of the same instrument, it
  resolves against that context, the body first and then
  contexts in document order. It faults only when no context
  of the instrument carries the label. A citation that names
  a schedule context in its recorded target ("schA-p1:1")
  resolves only in that context.
- R4. In a regulation, "section N of the Act" / "article N de
  la Loi" with no name cites the enabling Act: the
  regulation's own definition of "Act" where one exists (R10),
  else the enabling Act named in the catalogue (A2). In an
  Act, the same words cite the Act itself and are internal.
  "Section N of this regulation" / "article N du présent
  règlement" is internal. "Section N of this Act" inside a
  regulation follows the Act family (the regulation's
  definition of "Act" governs where one exists).
- R5. A citation that names an instrument resolves to the
  Manitoba index by name: exact normalized match first, then
  a stopword-free token-set match, with colliding token keys
  dropped. French catalogue names are the ActFr meta names of
  the Act pages ("Loi sur l'adoption"). Only Acts are
  registered as name targets; regulations resolve by number
  (R6).
- R6. A citation of a regulation by number ("section 5 of
  Manitoba Regulation 57/86", "M.R. 93/2021", "règlement du
  Manitoba 57/86", "R.M. 93/2021") is an external reference
  whose target is the regulation number. A chapter citation
  ("section 5 of the X Act, C.C.S.M. c. C80"; "article 5 de
  la Loi ..., c. C80 de la C.P.L.M.") resolves through the
  chapter code. An anaphoric citation ("section 5 of that
  Act", "article 5 de cette loi", "section 5 of that
  regulation", "article 5 de ce règlement") names the
  instrument named most recently in the same section: an
  earlier paragraph of the section, or earlier in the same
  paragraph, supplies the antecedent (a «name», a regulation
  number, a chapter code, or a plain name mention), and the
  citation is recorded against it (audit finding 7; The Oil
  and Gas Act's provisions cited as "of that Act" inside
  c. O37 are the standing case, 21 fault rows before the
  rule). With no antecedent in the section, "of that Act" in
  a regulation follows the Act family (R4), and in an Act it
  is recorded under the words as written ("that Act",
  "cette loi"), unresolved; "of that regulation" with no
  antecedent keeps the bare reading (R3).
- R7. A definition reference ("the definition of “owner”",
  "la définition de «propriétaire»") is checked against the
  terms defined in the same instrument only (local scope).
  The defined terms are harvested from `def1` definition
  paragraphs. A term defined in the enabling Act and used in
  its regulations counts as a fault here, and that is normal
  drafting (see README, Limits).
- R8. Labels are compared as exact strings after whitespace
  normalization. "12.1" and "12.10" are different sections;
  no numeric comparison is done, except the interval
  expansion of I2, which orders dotted labels as tuples of
  integers. Range expansion preserves the printed width of
  a zero-padded last component: the Court of King's Bench
  Rules' "rules 1.01 to 1.06" expands to 1.01, 1.02, ...,
  1.06, never to 1.1 to 1.6, which are labels the text did
  not name.
- R9. Name scope across lists and lead-ins (from day one, on
  the Ontario reader-feedback review's evidence). An
  instrument name that trails a citation list governs every
  citation in the list: "sections 88, 89 and 93 of The
  Manitoba Evidence Act" (The Condominium Act, s.226(4)) makes
  all three numbers citations of the named Act, never internal
  references, even though the citing Act has its own sections
  88, 89, and 93. The name may print in italics (« ») or plain.
  A lead-in naming an instrument once governs the bare items
  that follow it in the same provision: "one or more of the
  following provisions of the Criminal Code:" followed by
  lettered items citing subsections 320.13 to 320.18 (The
  Highway Traffic Act, s.242.3(3)(a)) makes every item a
  Criminal Code citation. What the implementation covers,
  exactly: a trailing name in the same paragraph as the list;
  a lead-in in a paragraph of the citing section whose text
  names the instrument (in « », or a plain capitalized name
  ending in Act, Code, or Charter, or the Act family, or a
  defined name) and ends with a colon or a "following /
  qui suivent" form, governing later paragraphs of the same
  section while they are list-like (they carry a clause
  marker, or open with a citation keyword or a number); a
  paragraph that is only a name (the Real Property
  Regulation, M.R. 198/2011, s.4, lists provisions under
  bare «The Builders' Liens Act» heading paragraphs), which
  governs the list items that follow it the same way (a
  quoted paragraph that is only a defined term, a definition
  list's « administrateur » heading in c. P32, is not an
  instrument name and sets no governor: the name must be
  instrument-like, resolve in the index, or be a defined
  name); and a
  name that LEADS its list inside one paragraph ("«The
  Consumer Protection Act» subsection 13(2) (prominence of
  APR disclosure) subsection 13(3) ...", a disclosure
  schedule in M.R. 227/2006), which governs the rest of that
  paragraph. A list may join its last items with "ainsi
  que" ("articles 47 à 59 ainsi que 61 et 62 de la
  «Convention»", c. I63, s.7). A lead-in that names a
  regulation by number and opens its list in the same
  paragraph ("The provisions of the «Chicken Broiler Quota
  Order», M.R. 228/2006, referred to in subsection (3) are
  as follows:", M.R. 246/2004, s.19.1) governs the items
  that follow it the same way, as a regulation-by-number
  citation (R6); the French list at the same site is not
  covered, because its own lead-in ("Les dispositions
  visées au paragraphe (3) sont les suivantes :") names no
  instrument and the naming paragraph sits above
  intervening clauses that cite the host's own sections
  (see README, Limits). A name followed by "(Canada)" is a federal
  instrument: where the same sentence then cites provisions
  "without reference to" it (the Survivor's Pension Benefits
  Remission Order, M.R. 123/95, on the federal Income Tax
  Act's ss.122.2 and 122.4 to 122.64), the citations are
  external records under the name as written and never
  resolve through the Manitoba index, even when a Manitoba
  Act carries the same name; the same routing applies to a
  federal lead-in that ends in a colon ("... que prévoit le
  «Code criminel» (Canada) :", M.R. 138/2001, s.1, whose
  sub-items list Criminal Code offences). A trailing «name»
  anywhere in a paragraph governs the bare items that
  precede it in that paragraph, including an enumeration
  that repeats its keywords between items ("Les articles
  118, 128 et 236, le paragraphe 239(3), l'article 248, ...
  de la «Loi sur les assurances»", M.R. 139/2000, s.4), which
  no single list span covers; items after the name are not
  governed by it. A lead-in that names no instrument but
  frames the list as the Act's own ("The following
  provisions of the Act do not apply...", "the following
  provisions of the Payday Loans Part:" in a section that
  cites the Act) governs its items as Act-family citations.
  What the implementation does not cover: a name that sits
  in an earlier section, a name carried only by a heading,
  and list forms whose items are separated from the lead-in
  by a non-list paragraph (the governor ends there). Inside
  a governed region, a citation that names another
  instrument in its own words is not governed.
- R9a. Governance strength (audit findings 7 and 8). A
  governor is strong or weak. Strong: an explicit citation
  claimed in the same paragraph (the items that follow the
  claim in that paragraph are the claimed instrument's), and
  a lead-in governor while it is live. Weak: a trailing
  mention, a defined-term topic (R10), and the section topic
  (the instrument the section's first explicit citation
  names, governing later paragraphs of the section). A weak
  governor governs only items that are not the citing
  instrument's own provisions: an item whose number is one
  of the citing instrument's own section labels stays
  internal, and the rest of the list follows the governor.
  A trailing mention governs only the list it trails: the
  governed items are chained backwards from the name across
  list-like gaps only (separators, conjunctions, a repeated
  keyword, a parenthetical), so an item separated from the
  name by a full clause is not governed (M.R. 246/2004
  s.19.9: the host's own ss.19.3 to 19.6 list, separated
  from "section 26 of the «Chicken Broiler Quota Order»" by
  a full clause, stays internal; only s.26 is the Order's).
  A paragraph that itself claims a citation is not a
  lead-in for what follows: a lead-in governor is set only
  when the paragraph claimed nothing, or itself ends in a
  colon. A bare span whose own sentence names the citing
  instrument itself ("the following sections of this
  regulation", "les articles du présent règlement") is a
  self-reference and stays internal under any governor.
  A lead-in set by a paragraph governs the items after its
  naming phrase in that paragraph, not items before it.
  A name that leads or trails a list may carry a
  parenthetical between the number and the name ("section
  93.2 (by-law on expenses and contributions) of The
  Municipal Act"), and a list may repeat its keyword before
  later items and continue with bracketed designators alone
  ("sections 56 to 66, sections 69 to 77, section 90,
  clauses 91(1)(e) and (f)"; "subsection 67(2) or (3)"):
  both forms are single lists under the one name.
  Federal instruments named in plain words ("of the federal
  regulations", "de la loi fédérale", "les règlements
  fédéraux"), as attached citations or as lead-ins ("The
  following provisions of the federal regulations do not
  apply:"), are recorded under the words as written, never
  through the Manitoba index. A lead-in naming the
  Convention ("under the following articles of the
  Convention:") governs its items as citations of the
  Convention (through the instrument's definition of
  "Convention" where one exists, else as a cited document).
- R10. Defined and short names. Where the citing instrument's
  own text defines a name as another instrument ("“Act” means
  The Adoption Act" in M.R. 19/99; "«Loi» La Loi sur
  l'adoption"; "“Convention” means the Convention on
  Protection of Children ... set out in the Schedule" in
  c. A3), citations of that name are citations of the
  instrument or document it names: "section N of the Act" in
  M.R. 19/99 is an external reference to The Adoption Act in
  all 14 citing sections the golden corpus lists. The
  definition harvest reads `def1` paragraphs and definitions
  printed in running text (a quoted term followed by "means"
  or a French defining verb, anywhere in a paragraph: the
  Hague Convention Act, s.1, defines its terms inline). A
  definition whose text names an instrument in italics, a
  C.C.S.M. chapter, or a regulation number maps the term to
  that target; a definition naming a document set out in a
  schedule maps the term to that document (a cited-document
  target, R11). The named instrument must be the
  definition's direct object: between the defining verb and
  the instrument there may be only articles and a
  capitalized instrument name. A definition that merely
  mentions an instrument does not define the term as that
  instrument (audit finding 8): "marketing cycle" in M.R.
  246/2004 is "a marketing cycle as defined in the «Chicken
  Broiler Quota Order»", not the Order; "curateur" in c. P205
  is "le curateur public visé par la «Loi sur la santé
  mentale»", not that Act. A definition whose object is
  another defined term inherits that term's mapping
  ("applied Act" means the federal Act, and "federal Act"
  is defined as the Pooled Registered Pension Plans Act, in
  c. P94.6). A defined name set as a lead-in governor must
  sit inside an instrument phrase ("of the X", "en vertu du
  X") before the colon; a section's own opening words that
  happen to contain a defined term ("Le tuteur et curateur
  public peut :") set no governor. A lead-in that applies a
  defined instrument and opens an exception list ("Part 38
  of the Workplace Safety and Health Regulation applies to
  a mine, except that") governs the items that follow it.
  An italic defined term cited in the text
  ("article 36 de la «Loi»", including the source's own
  misprint "«Loi.»") routes through the same definition.
  Two harvest failures hid this route for a whole build
  (second fix cycle, Dec 10, 2026; the confirmed mechanism
  behind the second build's inverse measurement, where 44
  of 100 sampled name-attached resolved internal citations
  were really other-instrument citations and the trailing
  «Loi» forms were the largest part of them). First, the
  French definition of «Loi» prints the term with its own
  quotation marks and the parser's italic wrap adds a
  second pair, so the definition paragraph opens
  "« «Loi» » La «Loi sur ...».": the term pattern read only
  to the first », the rest of the definition then started
  with " » La ..." and the direct-object test failed, so
  no French regulation's «Loi» was harvested at all. The
  harvest now collapses the doubled marks before reading
  the term. The English form failed the same test from the
  other side: in ""Act" means «The Retail Sales Tax Act»;"
  the text before the italic name is the defining verb
  alone, and the verb stripper, which expects a following
  space, left it in place. Both languages then fell back
  to the catalogue enabling Act in R4, which gives the
  same target only where the defined Act is the enabling
  Act. Second, the citation itself often never reached
  the name: Manitoba's French text prints a subdivision
  designator without its opening parenthesis ("alinéa
  4(1)d)", "alinéas 3(30.1)a) et 3(31)b)", "3(1)w.1)(iii)")
  and repeats a list's keyword with its article ("ou au
  sous-alinéa ...", "et les articles ...", "et l'alinéa
  ...", "ou du paragraphe ..."), and either form, sitting
  between the provision number and "de la «Loi»", broke
  the list span, so the trailing-name pattern never fired
  and the bare pass recorded the number as an internal
  reference. The list pattern now carries both forms; a
  letter designator that carries digits ("r.1)", "w.1)")
  is a designator of the cited provision, not a provision,
  and the list splitter drops it. The auditor's R9a
  hypothesis (a weak governor leaving an item internal
  when its number is one of the citing instrument's own
  labels) explains a residue of the sample, not the
  dominant form: companion items in a paragraph that
  mentions «Loi» (exception lists such as M.R. 150/2012
  s.1's "à l'exception des articles 15 à 17", "de la même
  loi" lists in M.R. 164/2014 s.5, the bare third
  paragraph of M.R. 164/2014 s.7) still read under R9a's
  stated tradeoff, because the same sample carries
  companion items that are the host's own (M.R. 179/2006
  s.7's "alinéa 4(1)e)").
  A term defined as a range of the Act's own provisions
  ("“Prompt Payment Division” means sections 79 to 125 of
  the Act" in M.R. 113/2024; "« section sur le paiement
  rapide » S'entend des articles 79 à 125 de la «Loi»")
  names a part of the Act family: the harvest maps the
  term to the Act family when the range is the
  definition's direct object (only the defining verb and
  articles precede it; a definition that merely mentions
  such a range does not qualify), and a citation "of the
  <term>" is an Act-family citation, never an internal
  one. Such a claim does not make its paragraph a strong
  governor: a definition that cites the term's provisions
  may cite the citing instrument's own provisions in the
  same sentence (M.R. 113/2024 s.1, "subsection 6(1)"),
  and those stay internal.
  A fixed list of generic short names is likewise recorded
  external under the name as written: "the Code" and "du
  Code", "the former Act", "the old Act", "l'ancienne loi",
  "the General Regulation", "le règlement général".
  A defined name also governs its paragraph: where a
  paragraph cites a provision "of the <defined name>" (or
  "under the <defined name>", "en vertu de la <defined
  name>"), the paragraph's bare citations and its anaphoric
  citations ("of that Act", "de cette loi") are that
  instrument's provisions. Manitoba's Income Tax Act drafts
  whole paragraphs about the federal Act it defines
  ("deducted under section 118.06 (volunteer firefighter tax
  credit) or section 118.07 (...) of the federal Act"), and
  without the rule those read as internal faults by the
  hundred. A defined term that names the federal instrument
  ("federal Act", "loi fédérale") routes under the name as
  written, never through the Manitoba index, on the same
  footing as the "(Canada)" rule in R9.
- R11a. Adopted-code rule numbers. A schedule that amends a
  code adopted by reference (the Manitoba Electrical Code
  regulation, M.R. 30/2026, amending the Canadian Electrical
  Code) lists and amends the code's own rules in the code's
  numbering ("articles 6-402 à 6-412", "L'article 12-2208
  est modifié"): a hyphenated pair whose second part has
  three or four digits. Manitoba provision labels never take
  that form (a range prints with "to" or "à"), and the lists
  name no document in the citation span itself; the adopting
  provision names the code once, with no provision number,
  which R2 already leaves unrecorded. Such spans are claimed
  and not recorded. A citation that names its document in the
  span is recorded under R11.
- R11b. An adopted standard's appendix sections. A
  regulation that adopts a standard with appendices refers
  to the appendices' own sections in the document's
  numbering ("Appendices 3A, 3B, 4B (excluding Sections 1,
  2, 3.1-3.7, 3.20, 3.21, 6.5 and 6.6)", the Reliability
  Standards Regulation, M.R. 25/2012). A capitalized
  "Sections" list in a paragraph about the appendices
  numbers the document's sections and is claimed, not
  recorded, on the same footing as R11a.
- R11. Cited documents. Documents that are not legislation
  (court rules, codes and standards incorporated by
  reference, manuals, by-laws) are cited documents: a
  citation of their provisions is recorded as an
  external-class record under the document's name as written,
  never as an internal reference. Court rules cited by rule
  number are the standing Manitoba case: "rule 70.31 of the
  Court of King's Bench Rules" (The Arbitration Act,
  s.38.1) is one external cited-document record. In the
  results, external faults are broken down into
  named-instrument-not-in-index faults and cited-document
  faults (`externalBreakdown` in `results/counts.json`), so
  the two classes are never summed silently. A document name
  that resolves to no Act in the index and carries a document
  word (Code, Standard, Rules, Manual, Guidelines, Directive,
  By-law) is treated as a cited document; the National
  Building Code and CSA standards are the expected Manitoba
  instances in regulations. A standard cited by its
  designation ("sections 38.2, 38.5, ... of the CSA standard
  C22.1", "articles 18, 20, ... de la norme CSA C22.1",
  CAN/CGSB 32.310, FMVSS 571.218) is a cited document under
  the designation as written; its numbered provisions are
  the document's, and a bare number with a three-digit
  fraction (571.218) is a standard's own numbering, never a
  Manitoba provision label (audit finding 11). A National
  Instrument or norme canadienne cited by number ("clause
  8.18(3)(e) of National Instrument 81-101", "de la norme
  canadienne 31-103") is a cited document whose name
  includes the number; the number is part of the document's
  name, not a provision of the citing instrument (audit
  finding 12).
- R12. Amendment instructions in schedules. A schedule that
  amends another instrument instructs in the amended
  instrument's numbering ("Section 62 is replaced with the
  following:", "The following is added after section 1.4:")
  and then quotes the foreign text. In a schedule context,
  the instruction's own opening number and every citation
  inside the quoted text of an instruction section are
  claimed and not recorded: they belong to the amended
  instrument, not to the host schedule (audit finding 7;
  M.R. 55/2003's and M.R. 72/2007's schedules amend federal
  regulations). Form and instrument numbers in year form
  ("règle 2005-24", "MSC Rule 2005-4") and form numbers
  ("41-101F4") are claimed and not recorded the same way:
  no Manitoba provision label takes those forms. A number
  word whose letter suffix runs into the next word ("Rule
  1If a standard...") is the number alone; the suffix letter
  counts only when it is not followed by a lowercase letter.

## What is excluded, and why

- E1. Municipal Acts, Private Acts, annual (original) Acts,
  public non-C.C.S.M. Acts, re-enacted statutes (R.S.M. 1987 /
  1988), proclamations, and regulations under non-C.C.S.M.
  Acts are outside the scope: the build is the Continuing
  Consolidation of the Statutes of Manitoba (517 Acts) plus
  the consolidated regulations under C.C.S.M. Acts (1,095
  regulations), the two collections the official site's own
  indexes enumerate as the current consolidated law.
  Municipal and private Acts are local or personal in
  application, and annual Acts are the historical record the
  consolidation replaces; each is a separate collection with
  its own index on the same site, named here so the boundary
  is checkable.
- E2. Repealed regulations and repealed Acts are not in the
  consolidated indexes and are not fetched: the build is the
  current consolidation only. Repealed sections inside a
  current instrument are kept as identities (B5).
- E3. Table text never enters the main reference classes or
  the Lean data (B6: it is counted as its own class), and
  note blocks and NOTE rows are excluded from host text (T1).
- E4. Forms-only lists (a schedule that is only a list of
  forms, M.R. 19/99 Schedule B) carry no sections: the list
  is table text under B6, and the schedule adds no section
  identities. This is stated because a forms list's "Reference
  to section of Act" column would otherwise read as citations
  of the enabling Act from a schedule context that does not
  exist in the identity model; those references are in the
  table class, sited by context alone.

## Test status

- Golden corpus: `golden/`, checked by
  `tools/check-golden.py` on every generator change. Eight
  cases (the Age of Majority Act pair, plus seven scoped
  classes: numbering restart, trailing-name list, lead-in
  list, defined name, cited document, combined labels, block
  attribution). All eight pass. At first build one
  disagreement was open: at M.R. 19/99 s.6 the generator
  records five numbered citations (ss.31, 26, 13, and 33 of
  The Adoption Act and s.16 of The Child and Family Services
  Act), and the golden file's records at that site held
  four. The golden author corrected the file; the generator
  was not changed for it, and the file now records the same
  five the raw text carries.
- Model audit fix cycle (Dec 10, 2026): the auditor's
  findings 2, 6, 7, 8, 9, 10, 11, and 12 were fixed in the
  generator and the corpus was regenerated and rebuilt.
  Each fix is stated in the rule it changed: T1 (overview
  NOTE blocks), T3 (heading paragraphs), I3, I4 (indexing),
  I5 (whole-unit identities), I6 (in-section rule lists),
  R6 (anaphora), R9a (governance strength), R10 (definition
  harvest), R11 (documents by designation and by number),
  R12 (amendment instructions, form numbers). The auditor's
  measurement files for the pre-fix build
  (results/precision.json, results/precision-verdicts.json,
  results/fault-verdicts.json, results/inverse-verdicts.json)
  stand as the record of that build; the samples are
  re-drawn and re-judged on the new build, and the old
  verdicts are not reused.
- Defined-name fix cycle (Dec 10, 2026): the auditor's
  re-measurement of the second build found the inverse
  floor had risen to about 100 of a 228-row pool (44 of 100
  sampled name-attached resolved internal citations really
  other-instrument citations, 35 of the 44 silent). The
  generator fixed the defined-name family: the definition
  harvest (nested « «Loi» » terms, the defining verb alone
  before an italic name), the French list grammar
  (designators without their opening parenthesis,
  keyword repetitions with their article, "ainsi que"),
  range-defined terms (R10), and a regulation-by-number
  lead-in governor (R9). Checked against the auditor's own
  sample afterwards: 30 of the 44 misresolved rows now
  record external; the 14 that remain are companion-item
  and anaphoric forms that sit under R9a's stated tradeoff,
  none of them the trailing "article N de la «Loi»" form.
  The internal fault list fell from 798 to 645 rows and
  the external from 4,955 to 4,727. The classes the cycle
  did not fix are disclosed in the README limits with the
  auditor's measured sizes. The auditor re-draws all three
  samples on this build with fresh seeds.
- Precision of the extraction patterns (R2): measured on a
  hand-judged stratified sample (tools/precision.py, seed
  recorded in results/precision.json). That figure is overall
  extraction precision only; it is not the noise rate of any
  fault list. The internal fault list's composition is
  measured directly on a seeded sample of the list itself
  (tools/measure_faults.py), and the inverse problem (external
  citations that resolve internally by number coincidence) is
  floored by tools/measure_inverse.py. Both measurements are
  reported in the README with their seeds.
