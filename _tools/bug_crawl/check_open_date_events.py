"""Find self-firing events that a late start fires at once.

An event without `is_triggered_only = yes` is polled by the game. When its
trigger holds only a tag and a `date >` floor, with no `date <` ceiling, every
game started after that floor fires it within days. For example, the 1954
Capitol shooting news page (us_50s_flavor.1) fired in November 1989 in a 1980
start.

The check fails on those events. It lists the others with an open date floor
before the last start date and some other gate, such as a flag, idea or country
that a late start may lack, for a reader to judge.

    py -3 _tools/bug_crawl/check_open_date_events.py [--all]
"""
from datetime import date
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EVENTS = HERE.parents[1] / "Cold War Iron Curtain" / "events"
sys.path.insert(0, str(HERE))
from xref_check import parse, read_text

LAST_START = date(1980, 1, 1)
EVENT_KEYS = {"country_event", "news_event", "state_event", "unit_leader_event", "operative_leader_event"}
TAG_KEYS = {"tag", "original_tag"}


def as_date(text):
    parts = [int(p) for p in text.split(".")[:3]]
    while len(parts) < 3:
        parts.append(1)
    return date(*parts)


def scan(events_dir=EVENTS):
    """Yields (file, line, id, floor, gated) for open floors before LAST_START."""
    for path in sorted(events_dir.rglob("*.txt")):
        root, _ = parse(read_text(path))
        for event in root.children:
            if event.key not in EVENT_KEYS or not event.children:
                continue
            if event.scalar("is_triggered_only") == "yes":
                continue
            trigger = event.get("trigger")
            if trigger is None or not trigger.children:
                continue
            top = trigger.children
            floors = [as_date(c.value) for c in top if c.key == "date" and c.op == ">"]
            ceilings = [c for c in top if c.key == "date" and c.op == "<"]
            ceilings += [c for c in top if c.key == "NOT" and c.get("date") is not None and c.get("date").op == ">"]
            if not floors or ceilings or max(floors) >= LAST_START:
                continue
            others = [c for c in top if c.key not in TAG_KEYS and c.key != "date"]
            yield path.name, event.line, event.scalar("id") or "?", max(floors), bool(others)


def main(argv):
    bad, gated = [], []
    for hit in scan():
        (gated if hit[4] else bad).append(hit)
    for name, line, eid, floor, _ in bad:
        print(f"FAIL {name}:{line} {eid}: only a tag and date > {floor}, no ceiling: fires at once in a later start")
    if "--all" in argv:
        for name, line, eid, floor, _ in gated:
            print(f"note {name}:{line} {eid}: date > {floor} with no ceiling, behind other conditions")
    print(f"{len(bad)} ungated, {len(gated)} gated open date floors before {LAST_START}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
