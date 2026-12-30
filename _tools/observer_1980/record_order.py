"""Read CWIC92 records from a game.log and print a Markdown campaign report."""
import argparse
from pathlib import Path
import re


def report(lines):
    snapshots = []
    changes = []
    current = None
    pending = []
    passed, failed = [], []
    complete = False
    for line in lines:
        if "CWIC92_TEST|END" in line:
            complete = True
        if "CWIC_UT_TEST|" in line:
            name, _, result = line.strip().partition("CWIC_UT_TEST|")[2].partition("|")
            if result in ("PASS", "FAIL"):
                (passed if result == "PASS" else failed).append(name)
        if "CWIC92|" not in line:
            continue
        fields = line.strip().partition("CWIC92|")[2].strip().split("|")
        if len(fields) >= 3 and fields[1] == "order":
            pending.append(" · ".join(fields[2:]))
            current = None
        elif len(fields) == 6 and fields[-1].startswith("controlled="):
            when, tag, leader, party, faction, count = fields
            if current is None or current[0] != when or tag in current[2]:
                current = (when, pending, {})
                snapshots.append(current)
                pending = []
            current[2][tag] = (leader, party, faction, count.split("=")[1], [])
        elif current and fields[0] in current[2]:
            current[2][fields[0]][-1].extend(fields[1:])
        elif len(fields) == 3 and re.fullmatch("[A-Z0-9]{3}", fields[1]):
            changes.append(fields)
    if not snapshots:
        raise ValueError("No diplomatic review was logged")
    out = ["# Diplomatic register", ""]
    if passed or failed or complete:
        out += ["**Accelerated test.** The overlay advances the political sequence in the opening weeks. "
                "The dates and officeholders come from the test setup.", "",
                f"{len(passed)} passed · {len(failed)} failed · " +
                ("End marker present" if complete else "Incomplete run"), ""]
        if failed:
            out += ["Failed checks include " + ", ".join(failed) + ".", ""]
    for when, routes, rows in snapshots:
        out += [f"## {when}", ""]
        if routes:
            out += [" · ".join(routes).capitalize(), ""]
        out += ["| Tag | Government | Party | Status | Faction | States controlled | Recorded commitments and territory |",
                "| --- | --- | --- | --- | --- | ---: | --- |"]
        for tag, (leader, party, faction, count, detail) in sorted(rows.items()):
            status = "Independent" if "independent" in detail else "Subject"
            if "member" in detail:
                status += " · Union member"
            if "human" in detail:
                status += " · Player"
            notes = ", ".join(d for d in detail if d not in {"independent", "human", "member"})
            out.append("| " + " | ".join([tag, leader or "—", party or "—", status, faction or "—",
                                         count, notes or "—"]) + " |")
        out.append("")
    if changes:
        out += ["## Agreements recorded between reviews", ""]
        out.extend(f"- {when} · {tag} · {detail}" for when, tag, detail in changes)
    return "\n".join(out).rstrip()+"\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("log", type=Path)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    with args.log.open(encoding="utf-8-sig", errors="replace") as lines:
        text = report(lines)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
