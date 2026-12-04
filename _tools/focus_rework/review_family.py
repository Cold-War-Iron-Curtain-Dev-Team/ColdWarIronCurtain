#!/usr/bin/env python3
"""Coordinator review for one batch-2 family.

    python _tools/focus_rework/review_family.py FAMILY

Checks: lint vs baseline (new FAILs), modified files outside any ownership
list, removed paths still reached (flags, ideas, events, tree loads),
and that CWIC_focus_tree_transitions.txt still loads every tree it loaded at HEAD.
"""
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MOD = REPO / "Cold War Iron Curtain"
B = HERE / "audits" / os.environ.get("CWIC_BATCH", "2026-12-04-batch2")
TRANS = "common/scripted_effects/CWIC_focus_tree_transitions.txt"


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def strip(t):
    return re.sub(r"#[^\n]*", "", t)


def mod_text():
    out = {}
    for sub in ("common", "events", "history", "interface"):
        for p in (MOD / sub).rglob("*.txt"):
            try:
                out[p.relative_to(MOD).as_posix()] = strip(p.read_text("utf-8-sig", "replace"))
            except OSError:
                pass
    return out


PATTERNS = {
    "flag_set": re.compile(r"set_country_flag\s*=\s*(?:\{\s*flag\s*=\s*)?([\w@.]+)"),
    "flag_read": re.compile(r"has_country_flag\s*=\s*(?:\{\s*flag\s*=\s*)?([\w@.]+)"),
    "gflag_set": re.compile(r"set_global_flag\s*=\s*(?:\{\s*flag\s*=\s*)?([\w@.]+)"),
    "gflag_read": re.compile(r"has_global_flag\s*=\s*(?:\{\s*flag\s*=\s*)?([\w@.]+)"),
    "idea_add": re.compile(r"(?:add_ideas\s*=\s*|add_idea\s*=\s*|idea\s*=\s*)(\w+)"),
    "idea_read": re.compile(r"(?:has_idea\s*=\s*|remove_ideas\s*=\s*|remove_idea\s*=\s*)(\w+)"),
    "event_fire": re.compile(r"(?:country_event|news_event|state_event)\s*=\s*(?:\{[^}]*?id\s*=\s*)?(\w+\.\d+)"),
    "tree_load": re.compile(r"load_focus_tree\s*=\s*(?:\{\s*tree\s*=\s*)?(\w+)"),
    "decision_unlock": re.compile(r"(?:activate_decision|unlock_decision_tooltip|activate_mission)\s*=\s*(\w+)"),
}


def main():
    fam = sys.argv[1]
    own = json.loads((B / "ownership.json").read_text("utf-8"))
    files = own[fam]["files"]
    owner_of = {f: k for k, v in own.items() for f in v["files"]}
    report = []
    R = report.append

    # 1. lint vs baseline
    new_files = [f for f in git("status", "--porcelain", "--untracked-files=all", "--", "Cold War Iron Curtain").splitlines()]
    changed = set()
    for ln in new_files:
        p = ln[3:].strip().strip('"')
        if p.startswith("Cold War Iron Curtain/"):
            changed.add(p[len("Cold War Iron Curtain/"):])
    created = sorted(f for f in changed if f not in owner_of)
    extra = sys.argv[2:]  # files the worker created (from its report)
    lint_files = sorted(set(files) | set(extra))
    res = subprocess.run([sys.executable, str(HERE / "focus_lint.py"), *[f for f in lint_files if (MOD / f).exists()]],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    def fails(text):
        s = set()
        for ln in text.splitlines():
            if ln.startswith("FAIL "):
                s.add(re.sub(r":\d+ ", " ", ln))
        return s
    base = fails((B / "baseline" / f"{fam}.txt").read_text("utf-8"))
    now = fails(res)
    newf = sorted(now - base)
    R(f"## {fam}\nlint: baseline {len(base)} FAIL -> now {len(now)} FAIL; new: {len(newf)}")
    for x in newf[:80]:
        R("  NEW " + x)
    counts = [ln for ln in res.splitlines() if ln.startswith("  common/national_focus/")]
    R("counts now:\n" + "\n".join(counts))

    # 2. unowned changed files (anyone's)
    stray = sorted(f for f in changed if f not in owner_of and not f.startswith("localisation/english/") and "/national_focus/" not in f)
    R("unowned changed/new files (all workers): " + (", ".join(stray) if stray else "none"))

    # 3. removed paths
    diff = git("diff", "-U0", "--", *[f"Cold War Iron Curtain/{f}" for f in files])
    minus = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("-") and not l.startswith("---"))
    plus = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    minus, plus = strip(minus), strip(plus)
    texts = mod_text()
    alltxt = "\n".join(texts.values())
    issues = []
    for kind in ("flag_set", "gflag_set", "idea_add", "event_fire", "tree_load", "decision_unlock"):
        rx = PATTERNS[kind]
        removed = set(rx.findall(minus)) - set(rx.findall(plus))
        for tok in sorted(removed):
            still = len(rx.findall(alltxt)) and tok in set(rx.findall(alltxt))
            if still:
                continue
            readers = []
            if kind in ("flag_set", "gflag_set"):
                rr = PATTERNS["flag_read" if kind == "flag_set" else "gflag_read"]
                readers = [f for f, t in texts.items() if tok in rr.findall(t)]
            elif kind == "idea_add":
                readers = [f for f, t in texts.items() if tok in PATTERNS["idea_read"].findall(t)]
            elif kind == "event_fire":
                readers = ["(event no longer fired anywhere)"]
            elif kind == "tree_load":
                readers = ["(tree no longer loaded anywhere)"]
            elif kind == "decision_unlock":
                readers = ["(decision no longer unlocked anywhere)"]
            if readers:
                issues.append(f"  {kind} `{tok}` removed, no other setter; read by: {', '.join(readers[:5])}")
    R("removed paths with no remaining setter:\n" + ("\n".join(issues) if issues else "  none"))

    # 4. transitions
    head = strip(git("show", f"HEAD:Cold War Iron Curtain/{TRANS}"))
    cur = strip((MOD / TRANS).read_text("utf-8-sig", "replace"))
    lost = set(PATTERNS["tree_load"].findall(head)) - set(PATTERNS["tree_load"].findall(cur))
    R("transitions: " + ("intact" if not lost else "LOST loads: " + ", ".join(sorted(lost))))
    # transitions conditions referencing this family's removed focus ids / flags
    removed_ids = set(re.findall(r"\bid\s*=\s*(\w+)", minus)) - set(re.findall(r"\bid\s*=\s*(\w+)", plus))
    hits = [i for i in removed_ids if re.search(r"\b%s\b" % re.escape(i), cur)]
    if hits:
        R("transitions reference removed ids: " + ", ".join(sorted(hits)))
    print("\n".join(report))


if __name__ == "__main__":
    main()
