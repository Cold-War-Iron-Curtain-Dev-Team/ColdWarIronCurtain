"""Build an offline overlay and reviewable patch. Never write to the installed mod."""
import argparse
import json
from difflib import unified_diff

import industry
import washington
from script import BLOCS, ENGINE, HERE, MOD, attach_engine, bridge, load, read

MODES = ("both", "people", "washington")


def compose(mode="both"):
    if mode not in MODES:
        raise ValueError(mode)
    people, politics = mode != "washington", mode != "people"
    files, changes = bridge(people, politics), {ENGINE: attach_engine(politics)}
    if people:
        files.update(industry.generate())
        changes[ENGINE] = industry.seat(changes[ENGINE])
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


def bindings(mode):
    """Names for build_screen.py. Use raw keys for text and [selectors] for defined_text."""
    ui = {}
    if mode != "washington":
        ui["people"] = []
        for p in load("people"):
            base = "USA_sv_person_" + p["id"]
            ui["people"].append(dict(id=p["id"], name=base + "_name", agenda=base + "_agenda",
                                     effect=base + "_effect", employer=f"[{base}_employer]",
                                     status=f"[{base}_state]", portrait=f"[{base}_portrait]"))
        ui["decisions"] = [dict(bloc=f["bloc"], title=f"USA_SVF.{f['id']}.t",
                                result="[USA_sv_fork_" + f["key"] + "_result]") for f in load("forks")]
    if mode != "people":
        ui["docket"] = [dict(title="USA_CONGRESS_SHORT_" + b["token"],
                             status="[USA_sv_ext_law_" + b["id"] + "_state]",
                             stakes=b["blocs"]) for b in load("bills")]
        ui["firms"] = [dict(bloc=b, tooltip=f"[USA_sv_favour_{b}]",
                            click_enabled="USA_sv_can_call_" + b, click="USA_sv_call_" + b) for b in BLOCS]
        ui["crises"] = {row["key"]: "[USA_sv_ext_" + row["key"] + "_context]"
                        for row in load("presidents")["pages"] if not row["key"].startswith("sd")}
    return ui


def targets(mode="both"):
    files, changes = compose(mode)
    files = {MOD.name + "/" + name: value for name, value in files.items()}
    files["integration.patch"] = patch(changes)
    files["bindings.json"] = json.dumps(bindings(mode), indent=2) + "\n"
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
    print(f"{'Checked' if args.check else 'Built'} {len(output)-2} game files, integration.patch and bindings.json in {folder.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
