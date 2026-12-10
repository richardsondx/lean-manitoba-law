## What changed

## Evidence

- Golden corpus: the result of `python3
  tools/check-golden.py` (every case exact, or the diff and
  why it is expected). A fix that closes a misread class adds
  a golden case; say which one.
- MODEL.md: updated, or not updated, and why.
- Generated files: none edited by hand. Maintainers
  regenerate from the source cache and diff before merging.
  If you regenerated locally, say which documents you
  fetched.
- No `sorry` or `native_decide` introduced.
- If the change claims a full build: the build log, one PASS
  line per shard.
