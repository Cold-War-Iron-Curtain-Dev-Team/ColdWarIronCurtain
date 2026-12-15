#!/usr/bin/env python3
"""
CWIC companies (MNC): find variables and flags that are read but never set.

A variable or flag that the company code checks but that nothing in the mod ever
sets silently reads as 0 / false in HoI4, so the code that depends on it never runs.
This scans the whole mod for writes and reports every such name read by the company files.

  Run:  python _tools/companies/check_unset.py      (build_companies.py also runs it)
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Cold War Iron Curtain')

# Files whose reads are checked. Writes are collected from the whole mod.
CHECKED = [
    "common/scripted_effects/CWIC_MNC_*.txt",
    "common/scripted_triggers/cwic_mnc_*.txt",
    "events/MNC_Events.txt",
]
SCANNED = ["common/**/*.txt", "events/**/*.txt", "history/**/*.txt", "interface/**/*.gui"]

NAME = r"((?:global\.)?[A-Za-z_][A-Za-z0-9_@^]*)"
READS = [
    r"check_variable\s*=\s*\{\s*(?:var\s*=\s*)?" + NAME,
    r"has_variable\s*=\s*" + NAME,
    r"has_(?:country|global|state)_flag\s*=\s*(?:\{\s*flag\s*=\s*)?" + NAME,
    r"(?:set|add_to|subtract_from|multiply|divide)_(?:temp_)?variable\s*=\s*\{\s*[A-Za-z0-9_.@^:]+\s*=\s*" + NAME,
    r"\b(?:min|max)\s*=\s*" + NAME,
]
WRITES = [
    r"(?:set|add_to)_(?:temp_)?variable\s*=\s*\{\s*(?:var\s*=\s*)?" + NAME,
    r"set_(?:country|global|state)_flag\s*=\s*(?:\{\s*flag\s*=\s*)?" + NAME,
]
# Only names owned by the company system; engine and other systems' names are out of scope.
OWNED = re.compile(r"^(?:global\.)?(?:CWIC_CORP_|CWIC_mnc_|cwic_mnc_|cwic_invite_|corp_)")


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def files(patterns):
    for p in patterns:
        yield from glob.glob(os.path.join(MOD, p), recursive=True)


def find(patterns, regexes):
    found = {}
    for path in files(patterns):
        text = strip_comments(open(path, encoding="utf-8-sig", errors="replace").read())
        for rx in regexes:
            for m in re.finditer(rx, text):
                found.setdefault(m.group(1), os.path.relpath(path, MOD))
    return found


def unset_names():
    written = set(find(SCANNED, WRITES))
    reads = find(CHECKED, READS)
    return {n: f for n, f in reads.items() if OWNED.match(n) and n not in written}


def main():
    missing = unset_names()
    for name, where in sorted(missing.items()):
        print("NEVER SET: %s (read in %s)" % (name, where))
    if missing:
        sys.exit("%d company variables/flags are read but never set anywhere in the mod." % len(missing))
    print("unset check: every company variable/flag that is read is also set somewhere")


if __name__ == "__main__":
    main()
