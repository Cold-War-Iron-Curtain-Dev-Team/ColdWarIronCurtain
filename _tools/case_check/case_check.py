#!/usr/bin/env python3
"""Catch file-name case problems that make Linux players see a different game.

Windows ignores case, Linux does not. A path that only matches by case works
on Windows and silently breaks (or, in checksummed folders, changes the
multiplayer checksum) on Linux.

Checks:
  1. Repo paths (files or folders) that differ only by case.
  2. Mod files that match a vanilla file only by case (the mod file overrides
     vanilla on Windows, but on Linux both load or vanilla wins).
  3. Quoted file references in .gfx/.gui/.asset/.txt/.sfx files, and country
     files in common/country_tags, that only match a real file by case.
  4. Flags whose tag or ideology suffix only matches by case.
  5. .gitattributes still forces CRLF checkouts (identical bytes for everyone).

Usage (from anywhere inside the repo):
  python _tools/case_check/case_check.py
  python _tools/case_check/case_check.py --update-vanilla "D:/SteamLibrary/steamapps/common/Hearts of Iron IV"

Reads the file list from git, so in CI only the text files need checking out.
"""
import argparse
import os
import re
import subprocess
import sys

MOD = "Cold War Iron Curtain"
HERE = os.path.dirname(os.path.abspath(__file__))
VANILLA_LIST = os.path.join(HERE, "vanilla_paths.txt")
VANILLA_DIRS = ("common", "events", "history", "map", "gfx", "interface", "music", "sound", "portraits")
CHECKSUMMED = {  # from the game's checksum_manifest.txt
    "common": (".txt", ".lua"),
    "events": (".txt",),
    "history": (".txt",),
    "map": (".txt", ".map", ".bmp", ".csv"),
}
REF_EXTS = (".gfx", ".gui", ".asset", ".txt", ".sfx")
REF_DIRS = ("common", "events", "history", "interface", "gfx", "music", "sound", "map", "portraits")
REF_RE = re.compile(
    r'"((?:gfx|music|sound|map|common|history|events|interface|portraits)[/\\][^"\n]+?'
    r'\.(?:dds|tga|png|ogg|wav|mesh|txt|asset|gfx|gui|anim|bmp|csv|fx|shader))"',
    re.IGNORECASE,
)
COUNTRY_REF_RE = re.compile(r'=\s*"(countries/[^"\n]+)"')


def repo_root():
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, cwd=HERE)
    return out.stdout.strip()


def git_files(root):
    out = subprocess.run(
        ["git", "-c", "core.quotepath=off", "ls-files", "-z", "--", MOD],
        capture_output=True, cwd=root, check=True,
    )
    prefix = MOD + "/"
    return [p[len(prefix):] for p in out.stdout.decode("utf-8").split("\0") if p.startswith(prefix)]


def read_text(path):
    try:
        with open(path, "rb") as f:
            return f.read().decode("utf-8", errors="replace")
    except OSError:
        return None  # not checked out (sparse) or missing


def update_vanilla(game_dir):
    paths = []
    for top in VANILLA_DIRS:
        base = os.path.join(game_dir, top)
        for dirpath, _, names in os.walk(base):
            for n in names:
                rel = os.path.relpath(os.path.join(dirpath, n), game_dir).replace("\\", "/")
                paths.append(rel)
    paths.sort()
    with open(VANILLA_LIST, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Vanilla HOI4 file paths (names only), for case_check.py. Regenerate with --update-vanilla.\n")
        f.write("\n".join(paths) + "\n")
    print(f"wrote {len(paths)} vanilla paths to {VANILLA_LIST}")


def load_vanilla():
    if not os.path.exists(VANILLA_LIST):
        return []
    with open(VANILLA_LIST, encoding="utf-8") as f:
        return [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-vanilla", metavar="GAME_DIR")
    args = ap.parse_args()
    if args.update_vanilla:
        update_vanilla(args.update_vanilla)
        return 0

    root = repo_root()
    mod_dir = os.path.join(root, MOD)
    files = git_files(root)
    vanilla = load_vanilla()
    problems = []

    # 1. case-only duplicates inside the repo (files and folders)
    seen = {}
    for p in files:
        parts = p.split("/")
        for i in range(1, len(parts) + 1):
            sub = "/".join(parts[:i])
            other = seen.setdefault(sub.lower(), sub)
            if other != sub:
                problems.append(f"[repo] '{sub}' and '{other}' differ only by case")
    problems = sorted(set(problems))

    # 2. mod files matching vanilla only by case
    v_lower = {v.lower(): v for v in vanilla}
    v_exact = set(vanilla)
    for p in files:
        v = v_lower.get(p.lower())
        if v is not None and p not in v_exact:
            top = p.split("/", 1)[0]
            tag = " (CHECKSUMMED: changes MP checksum on Linux)" if p.lower().endswith(CHECKSUMMED.get(top, ())) else ""
            problems.append(f"[vanilla] {p} vs vanilla {v}{tag}")

    # 3. references that only match by case
    nrefs = 0
    known = set(files) | v_exact
    known_lower = {}
    for k in known:
        known_lower.setdefault(k.lower(), k)
    for p in files:
        if not p.lower().endswith(REF_EXTS) or p.split("/", 1)[0] not in REF_DIRS:
            continue
        text = read_text(os.path.join(mod_dir, p))
        if text is None:
            continue
        refs = [m.replace("\\", "/") for m in REF_RE.findall(text)]
        if p.startswith("common/country_tags/"):
            refs += ["common/" + m for m in COUNTRY_REF_RE.findall(text)]
        nrefs += len(set(refs))
        for r in set(refs):
            r = re.sub(r"/+", "/", r)
            if r in known:
                continue
            real = known_lower.get(r.lower())
            if real:
                problems.append(f"[ref] {p}: '{r}' should be '{real}'")

    # 4. flags: tag / ideology suffix case
    ideologies = set()
    for p in files:
        if p.startswith("common/ideologies/") and p.endswith(".txt"):
            text = read_text(os.path.join(mod_dir, p)) or ""
            depth = 0
            for line in text.splitlines():
                line = line.split("#", 1)[0]
                m = re.match(r"\s*([A-Za-z_]+)\s*=\s*\{", line)
                if m and depth == 1:
                    ideologies.add(m.group(1))
                depth += line.count("{") - line.count("}")
    tags = set()
    for p in files:
        if p.startswith("common/country_tags/") and p.endswith(".txt"):
            tags.update(re.findall(r"^([A-Z0-9]{3})\s*=", read_text(os.path.join(mod_dir, p)) or "", re.M))
    ideo_lower = {i.lower(): i for i in ideologies}
    tag_lower = {t.lower(): t for t in tags}
    for p in files:
        m = re.match(r"gfx/flags/(?:medium/|small/)?([^/]+)\.tga$", p, re.I)
        if not m:
            continue
        name = m.group(1)
        tag, _, rest = name.partition("_")
        # Only names the game builds itself (TAG.tga / TAG_ideology.tga); other names are cosmetic tags.
        lookup = not rest or rest.lower() in ideo_lower
        if lookup and len(tag) == 3 and tag.lower() in tag_lower and tag_lower[tag.lower()] != tag:
            problems.append(f"[flag] {p}: tag '{tag}' should be '{tag_lower[tag.lower()]}'")
        if rest and rest.lower() in ideo_lower and ideo_lower[rest.lower()] != rest:
            problems.append(f"[flag] {p}: ideology '{rest}' should be '{ideo_lower[rest.lower()]}'")

    # 5. CRLF checkout rule
    ga = subprocess.run(["git", "show", "HEAD:.gitattributes"], capture_output=True, cwd=root).stdout.decode("utf-8", "replace")
    if not re.search(r"^\*\s+text=auto\s+eol=crlf\s*$", ga, re.M):
        problems.append("[gitattributes] '* text=auto eol=crlf' is missing: players may get different line endings and MP checksums")

    if not vanilla:
        print(f"warning: {VANILLA_LIST} missing, vanilla checks skipped", file=sys.stderr)
    if problems:
        print(f"checked {len(files)} files, {nrefs} references, {len(tags)} tags, {len(ideologies)} ideologies")
        print(f"{len(problems)} case problem(s) found (these break or differ on Linux):\n")
        for pr in problems:
            print("  " + pr)
            if os.environ.get("GITHUB_ACTIONS") == "true":
                print(f"::error::{pr}")
        return 1
    print(f"OK: {len(files)} files, {nrefs} references, {len(tags)} tags, {len(ideologies)} ideologies checked; no case problems.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
