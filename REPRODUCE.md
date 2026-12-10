# Reproduce

## Fetch the source

`tools/fetch.py` downloads the Manitoba Laws index pages, builds
`src-data/catalogue.json` (517 C.C.S.M. Acts and 1,095 consolidated
regulations), and caches every instrument's bilingual HTML page under
`src-data/docs/acts/` and `src-data/docs/regs/`:

```
python3 tools/fetch.py
```

Each instrument is one bilingual page: English in `div.regcol-e`,
French in `div.regcol-f`. The HTML is unofficial; only the bilingual
PDF of an Act is an official copy (an Act's PDF is at
`statutes/ccsm/_pdf.php?cap=<chapter>` with the chapter in lower
case). The fetch records the source URLs and retrieval date in
`src-data/manifest.json`.

## Generate

```
python3 tools/generate.py all
```

This parses the cached pages into `src-data/cache.json` (one record
per instrument per language), emits `MbLaw/Index.lean` and the `Gen/`
shards (grouped by language and type, size-capped), and writes
`results/` (counts.json, faults-internal.csv, faults-external.csv,
faults-defRefs.csv, duplicates.csv, divergences.csv,
table-refs.csv). `parse` and `emit` run the two halves separately.

After any generator change, the golden corpus must still pass:

```
python3 tools/check-golden.py
```

## Build

```
lake build MbLaw
sh tools/build-all.sh
```

`build-all.sh` builds the library first, then checks every shard
sequentially. Never run two builds at once; the shards are checked
one at a time on purpose. A shard that is killed by memory can be
re-run on its own:

```
lake env lean Gen/<shard>.lean
```

## Measurements

```
python3 tools/precision.py sample
python3 tools/measure_faults.py sheet
python3 tools/measure_inverse.py sheet
```

Each tool prints its seed and writes its sample under `results/`.
Judging is done by hand against the cached source; the judged files
(`results/precision-judged.json`,
`results/fault-composition-judged.json`,
`results/inverse-judged.json`) feed the tools' `score` modes and the
README's results section.
