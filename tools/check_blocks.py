"""Validate the pilot against repository evidence before any local claim."""

import hashlib, json, subprocess
from pathlib import Path

(row,) = json.loads(Path("docs/rules-blocks.json").read_text())
data = Path(row["file"]).read_bytes()
doc = json.loads(data)
if (
    row["id"] != "mb-pair-a7"
    or row["anchor"] != "body:1"
    or row["languages"] != ["en", "fr"]
    or hashlib.sha256(data).hexdigest() != row["sha256"]
):
    raise ValueError("source or scope changed")
if row["sha256"] not in Path("MbLaw/Rules.lean").read_text():
    raise ValueError("stale Lean source")


def contains(rows):
    return any(
        (
            s[:2] == ["body", "1"]
            if isinstance(s, list)
            else s.get("context", s.get("ctx")) == "body" and s["label"] == "1"
        )
        for s in rows
    )


valid = all(contains(doc["sections" + k]) for k in ("En", "Fr"))
if not valid:
    raise ValueError("missing anchor")
subprocess.run(["lean", "MbLaw/Rules.lean"], check=True)
print(row["id"], "OK")
