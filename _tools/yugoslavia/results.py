"""Summarize one private HOI4 historical run without counting unobserved tests as passes."""

import argparse
import csv
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

STAMP = re.compile(r"\[(\d{4})\.(\d{1,2})\.(\d{1,2})\.(\d+)\]")
CHECK = re.compile(r"YU_HIST\|([\d-]+)\|(\w+)\|(PASS|FAIL)\b")
FRONT = "Failed to build a front against enemy that doesn't have a front against us"
PAIR = "Adding unwanted province pair to the front"
START = re.compile(r"Start-date:\s*(\d{4})\.(\d+)\.(\d+)\.(\d+)")
RELEVANT = re.compile(
    r"(?i)(?:\byu[_.]|\b(?:FBH|HRB|WBH|RSK)\b|18045|CWIC_1980|CWIC_bookmark_bridge|YUG_1980|yu_observe|yu_test|\bSubUnitDef\b|Failed to build a front|Adding unwanted province pair to the front)"
)


def read(path):
    if path.is_file():
        with path.open(encoding="utf8", errors="replace") as stream:
            yield from stream


def check_fronts(profile):
    """The accelerated scenario must finish and the engine must refresh its borders."""
    stages = defaultdict(list)
    seen = Counter()
    ended = False
    for line in read(profile / "logs/game.log"):
        stage = re.search(r"CWIC-YU\|handover\|(release|transfer)", line)
        if stage:
            match = STAMP.search(line)
            if match:
                stages[stage[1]].append(date(*map(int, match.groups()[:3])))
        test = re.search(r"YU_TEST\|(\w+)\|(PASS|FAIL)", line)
        if test:
            seen[test[1], test[2]] += 1
        if "YU_TEST|END" in line:
            ended = True
    # HOI4 also reports :2903 while loading the map, before the first on_daily test.
    # Surface these separately from the handover and retain them in the historical audit.
    alerts = []
    for line in read(profile / "logs/error.log"):
        if PAIR in line and "[1980.01.01.12]" in line:
            print("Map startup:", line.strip())
        elif FRONT in line or PAIR in line or "SubUnitDef" in line:
            alerts.append(line.strip())
    required = [
        "start",
        "republics",
        "land",
        "deadlock",
        "fifth_vote",
        "withdrawals",
        "three_seats",
        "enclaves",
        "dayton",
        "kosovo",
        "timed_choice",
        "release",
        "interval",
        "separation",
    ]
    failed = [key for key in required if seen[key, "PASS"] != 1 or seen[key, "FAIL"]]
    dates_ok = (
        len(stages["release"]) == len(stages["transfer"]) == 1
        and (stages["transfer"][0] - stages["release"][0]).days >= 2
    )
    print(f"{len(required) - len(failed)}/{len(required)} checks passed", dict(stages), "alerts", len(alerts))
    if failed:
        print("Failed or absent:", failed)
    for line in alerts[:5]:
        print(line)
    return (
        0
        if ended and dates_ok and not alerts and not failed and (profile / "logs/error.log").is_file()
        else 1
    )


def segments(profile, resumes):
    """Cut off each replayed stretch at the actual hour of the next save."""
    phases = [(profile, (0, 0, 0, 0))]
    for path in resumes:
        if (path / "expected.csv").read_bytes() != (profile / "expected.csv").read_bytes():
            raise ValueError(f"Different checkpoint manifest in {path}")
        starts = [
            tuple(map(int, m.groups())) for line in read(path / "logs/game.log") if (m := START.search(line))
        ]
        if len(starts) != 1 or starts[0] <= max((1980, 1, 1, 12), phases[-1][1]):
            raise ValueError(f"Need a single later save start in {path}")
        phases.append((path, starts[0]))
    return phases


def timeline(phases, log):
    for i, (path, start) in enumerate(phases):
        stop = phases[i + 1][1] if i + 1 < len(phases) else None
        for line in read(path / "logs" / log):
            if m := STAMP.search(line):
                instant = tuple(map(int, m.groups()))
                if instant < start or (stop and instant >= stop):
                    continue
            elif i:
                continue
            yield line


def summarize(profile, resumes=()):
    phases = segments(profile, resumes)
    results = defaultdict(list)
    last = None
    end = False
    invalid = False
    events = []
    for line in timeline(phases, "game.log"):
        m = STAMP.search(line)
        if m:
            day = date(*map(int, m.groups()[:3]))
            if last is None or day > last:
                last = day
        if "YU_HIST|FINISH|2008-12-31" in line:
            end = True
        if "YU_HIST|INVALID_OBSERVER|" in line:
            invalid = True
        if "CWIC-YU|" in line or "YU_HIST|" in line:
            events.append(line)
        m = CHECK.search(line)
        if m:
            results[m[1], m[2]].append(m[3])
    findings = []
    for line in timeline(phases, "error.log"):
        if stamp := STAMP.search(line):
            day = date(*map(int, stamp.groups()[:3]))
            if last is None or day > last:
                last = day
        if RELEVANT.search(line):
            findings.append(line)
    output = []
    with (profile / "expected.csv").open(encoding="utf8", newline="") as s:
        for row in csv.DictReader(s):
            hits = results[row["date"], row["key"]]
            passed = hits[0] if len(hits) == 1 else "DUPLICATE" if hits else "PENDING"
            if not hits and (end or (last and row["date"] < last.isoformat())):
                passed = "MISSING"
            output.append({**row, "result": passed})
    return (
        output,
        events,
        findings,
        {
            "last": str(last),
            "finished": end,
            "invalid": invalid,
            "fronts": sum(FRONT in l for l in findings),
            "front_pairs": sum(PAIR in l for l in findings),
            "subunit_assertions": sum("SubUnitDef" in l for l in findings),
            "crashed": any((phases[-1][0] / "crashes").glob("hoi4_*")),
            "missing_error_logs": sum(not (path / "logs/error.log").is_file() for path, _ in phases),
        },
    )


def report(profile, destination, resumes=()):
    rows, events, findings, info = summarize(profile, resumes)
    destination.mkdir(exist_ok=True, parents=True)
    with (destination / "checks.csv").open("w", encoding="utf-8-sig", newline="") as s:
        writer = csv.DictWriter(s, fieldnames=["date", "key", "result", "condition"])
        writer.writeheader()
        writer.writerows(rows)
    (destination / "campaign.log").write_text("".join(events), encoding="utf8")
    (destination / "diagnostics.log").write_text("".join(findings), encoding="utf8")
    groups = {"Yugoslavia": Counter(), "World": Counter()}
    for row in rows:
        groups["World" if row["key"].startswith("world_") else "Yugoslavia"][row["result"]] += 1
    print(info)
    for name, counts in groups.items():
        print(name, dict(counts))
    bad = [r for r in rows if r["result"] not in {"PASS", "PENDING"}]
    for row in bad[:10]:
        print(row["date"], row["key"], row["result"])
    if bad or any(
        info[key]
        for key in ("invalid", "fronts", "front_pairs", "subunit_assertions", "crashed", "missing_error_logs")
    ):
        return 1
    return 0 if info["finished"] else 2


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", type=Path)
    cli.add_argument("destination", type=Path, nargs="?")
    cli.add_argument(
        "--fronts", action="store_true", help="Check the accelerated handover and the native error log"
    )
    cli.add_argument(
        "--resume",
        type=Path,
        action="append",
        default=[],
        help="Later private profile loaded from this campaign's save. Repeat in order.",
    )
    args = cli.parse_args()
    if args.fronts and args.resume:
        cli.error("--resume applies to historical campaigns only")
    if args.fronts:
        raise SystemExit(check_fronts(args.profile))
    if args.destination is None:
        cli.error("provide a results directory for historical runs")
    try:
        raise SystemExit(report(args.profile, args.destination, args.resume))
    except ValueError as err:
        cli.error(str(err))
