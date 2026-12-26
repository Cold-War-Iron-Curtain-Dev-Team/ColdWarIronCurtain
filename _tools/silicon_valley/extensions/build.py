"""Build an offline overlay and reviewable patch. Never write to the installed mod."""
import argparse
from difflib import unified_diff
from pathlib import Path

import industry
import washington
from script import ENGINE, HERE, MOD, attach_engine, bridge, read

MODES = ("both", "people", "washington")


def compose(mode="both"):
    if mode not in MODES:
        raise ValueError(mode)
    people, politics = mode != "washington", mode != "people"
    files, changes = bridge(people, politics), {ENGINE: attach_engine()}
    if people:
        files.update(industry.generate())
    if politics:
        generated, shared = washington.generate()
        files.update(generated)
        changes.update(shared)
    for name in files:
        if (MOD / name).exists():
            raise ValueError(f"Existing live extension would collide with {name}")
    return files, changes


def patch(changes):
    parts = []
    for name, new in sorted(changes.items()):
        path = MOD.name + "/" + name
        old = read(name)
        if not old.endswith("\n") or not new.endswith("\n"):
            raise ValueError("Missing final newline for " + name)
        parts.extend(unified_diff(old.splitlines(True), new.splitlines(True), "a/" + path, "b/" + path))
    return "".join(parts)


def targets(mode="both"):
    files, changes = compose(mode)
    files = {MOD.name + "/" + name: value for name, value in files.items()}
    files["integration.patch"] = patch(changes)
    return files


def stage(mode):
    return HERE / ("staged" if mode == "both" else "preview-" + mode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=MODES, default="both")
    parser.add_argument("--check", action="store_true", help="Compare the staged overlay to the current board and source data.")
    args = parser.parse_args()
    folder = stage(args.only)
    output = targets(args.only)
    unexpected = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - output.keys()
    stale = []
    for name, source in output.items():
        path = folder / name
        if not path.resolve().is_relative_to(HERE.resolve()) or path.resolve().is_relative_to(MOD.resolve()):
            raise ValueError("Unsafe output " + name)
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != source:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source.encode("utf-8"))
    if stale or unexpected:
        print("Changed or missing:", sorted(stale), "Unexpected:", sorted(unexpected))
        return 1
    print(f"{'Checked' if args.check else 'Built'} {len(output)-1} scripts and localisation files plus integration.patch in {folder.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
