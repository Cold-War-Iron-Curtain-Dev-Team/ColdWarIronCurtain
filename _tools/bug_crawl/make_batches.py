#!/usr/bin/env python3
"""Phase 3 prep: merge findings/*.json, dedup by file+line, drop known-refuted
patterns, and pack candidates into verification batches grouped by file.
Writes candidates.json and batches/batch_NNN.json."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATCH = 15

rows = []
for f in sorted((HERE / "findings").glob("shard_*.json")):
    for it in json.loads(f.read_text(encoding="utf-8")):
        if not isinstance(it, dict) or not it.get("file"):
            continue
        it["shard"] = f.stem
        it["file"] = it["file"].replace("\\", "/").lstrip("/")
        try:
            it["line"] = int(it.get("line") or 0)
        except (TypeError, ValueError):
            it["line"] = 0
        rows.append(it)

# known-refuted: vanilla accepts both autonomy_state and autonomous_state
REFUTED = re.compile(r"autonom(y|ous)_state", re.I)
seen, cands, dropped = {}, [], []
for it in rows:
    text = f"{it.get('summary','')} {it.get('evidence','')}"
    if REFUTED.search(text) and re.search(r"ignor|misspel|typo|wrong key|invalid", text, re.I):
        dropped.append(it)
        continue
    key = (it["file"].lower(), it["line"])
    if key in seen:
        seen[key].setdefault("dups", []).append(it.get("summary"))
        continue
    seen[key] = it
    cands.append(it)

for n, c in enumerate(cands, 1):
    c["id"] = f"C{n:04d}"

by_file = {}
for c in cands:
    by_file.setdefault(c["file"], []).append(c)

out = HERE / "batches"
out.mkdir(exist_ok=True)
for old in out.glob("batch_*.json"):
    old.unlink()
batches, cur = [], []
for fpath in sorted(by_file):
    items = sorted(by_file[fpath], key=lambda x: x["line"])
    for i in range(0, len(items), BATCH):
        chunk = items[i:i + BATCH]
        if cur and len(cur) + len(chunk) > BATCH:
            batches.append(cur)
            cur = []
        cur += chunk
if cur:
    batches.append(cur)
for n, b in enumerate(batches, 1):
    (out / f"batch_{n:03d}.json").write_text(json.dumps(b, indent=1), encoding="utf-8")

(HERE / "candidates.json").write_text(json.dumps(cands, indent=1), encoding="utf-8")
(HERE / "refuted_autonomy.json").write_text(json.dumps(dropped, indent=1), encoding="utf-8")
print(f"{len(rows)} raw, {len(cands)} unique, {len(dropped)} pre-refuted, {len(batches)} batches")
