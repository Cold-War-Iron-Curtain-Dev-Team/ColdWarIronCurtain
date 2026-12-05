#!/usr/bin/env python3
"""Split the AI review targets into ~400 KB shards (priority order) and attach
each shard's Phase 1 findings. Writes shards/shard_NNN.md and shards/index.json."""
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "Cold War Iron Curtain"
VANILLA = Path(r"D:/SteamLibrary/steamapps/common/Hearts of Iron IV")
LIMIT = 400_000
ORDER = ["common/scripted_effects", "common/scripted_triggers", "common/on_actions", "events",
         "common/decisions", "common/ideas", "common/scripted_guis", "common/national_focus", "common"]
# pure name/data lists with no script logic
SKIP_PREFIX = ("common/names", "common/units/names", "common/units/codenames_operatives")

vdirs = set()
for dp, _, _ in os.walk(VANILLA / "common"):
    vdirs.add(Path(dp).relative_to(VANILLA).as_posix())


def loaded(rp_dir):
    if rp_dir.startswith("events"):
        return rp_dir == "events"
    if rp_dir.count("/") >= 2 and vdirs:
        return rp_dir in vdirs
    return True


seen, files = set(), []
for top in ORDER:
    group = []
    for dp, dns, fns in os.walk(MOD / top):
        rd = Path(dp).relative_to(MOD).as_posix()
        if not loaded(rd):
            dns[:] = []
            continue
        for fn in fns:
            if not fn.endswith(".txt"):
                continue
            rp = f"{rd}/{fn}"
            if rp in seen or rp.startswith(SKIP_PREFIX):
                continue
            seen.add(rp)
            group.append(rp)
    files += sorted(group)

# split into (file, start, end) pieces
pieces = []
for rp in files:
    data = (MOD / rp).read_bytes()
    if len(data) <= LIMIT:
        pieces.append((rp, 1, data.count(b"\n") + 1, len(data)))
        continue
    lines = data.split(b"\n")
    start, size = 0, 0
    for i, ln in enumerate(lines):
        size += len(ln) + 1
        # cut only at a top-level closing brace line to keep blocks whole
        if size >= LIMIT and (ln.startswith(b"}") or size >= LIMIT * 1.3):
            pieces.append((rp, start + 1, i + 1, size))
            start, size = i + 1, 0
    if start < len(lines):
        pieces.append((rp, start + 1, len(lines), size))

shards, cur, cur_size = [], [], 0
for p in pieces:
    if cur and cur_size + p[3] > LIMIT:
        shards.append(cur)
        cur, cur_size = [], 0
    cur.append(p)
    cur_size += p[3]
if cur:
    shards.append(cur)

report = (HERE / "xref_report.md").read_text(encoding="utf-8").splitlines()
SKIP_SECTIONS = ("Sprites referenced", "Explicit localisation", "Localisation calls")
section = ""
by_file = {}
for ln in report:
    if ln.startswith("## "):
        section = ln[3:]
        continue
    if not ln.startswith("- ") or section.startswith(SKIP_SECTIONS):
        continue
    for f, l in re.findall(r"`([^`]+\.txt):(\d+)`", ln):
        by_file.setdefault(f, []).append((int(l), section, ln))

out = HERE / "shards"
out.mkdir(exist_ok=True)
index = []
for n, sh in enumerate(shards, 1):
    name = f"shard_{n:03d}"
    lines = [f"# {name}\n", "Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):\n"]
    for rp, a, b, sz in sh:
        lines.append(f"- `{rp}` lines {a}-{b}")
    lines.append("\n## Phase 1 findings touching these files\n")
    cnt, dup = 0, set()
    for rp, a, b, sz in sh:
        for l, sec, row in by_file.get(rp, []):
            if a <= l <= b and cnt < 150 and (sec, row) not in dup:
                dup.add((sec, row))
                lines.append(f"- [{sec}] {row[2:]}")
                cnt += 1
    if cnt == 0:
        lines.append("(none)")
    (out / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    index.append({"shard": name, "bytes": sum(p[3] for p in sh), "files": [[p[0], p[1], p[2]] for p in sh]})
(out / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
print(len(shards), "shards;", sum(p[3] for p in pieces) // 1000, "KB")
