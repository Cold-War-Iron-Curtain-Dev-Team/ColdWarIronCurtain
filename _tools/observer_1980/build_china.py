"""Rebuild named effects, which cannot take parameter blocks in HOI4.

Edit China_effects.in for shared province, district, treaty or external seat
logic. Top-level calls in the hand-written scripts determine the instances.
Run with --check to detect drift without writing.
"""
from pathlib import Path
import argparse
import re

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "Cold War Iron Curtain"
TARGET = MOD / "common/scripted_effects/CWIC_China.txt"
TEMPLATES = HERE / "China_effects.in"
MARK = "# Ordinary scripted effects expanded from the provincial and treaty tables."


def render():
    source = TARGET.read_text(encoding="utf-8")
    main = source.split(MARK)[0].rstrip()
    calls = [main]
    for path in ("events", "common/decisions"):
        calls.append((MOD / path / TARGET.name).read_text(encoding="utf-8"))
    generated = {}
    for template in TEMPLATES.read_text(encoding="utf-8").strip().split("\n\n"):
        name = template.split(" ", 1)[0]
        key, = set(re.findall(r"\$[A-Z]+\$", template))
        pattern = r"\b(" + name + r"_(\w+))\s*=\s*yes\b"
        for full, suffix in re.findall(pattern, "\n".join(calls)):
            generated[full] = full + template[len(name):].replace(key, suffix)
    return "\n\n".join([main, MARK] + [generated[k] for k in sorted(generated)]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    built = render()
    if args.check:
        if built != TARGET.read_text(encoding="utf-8"):
            raise SystemExit("Run build_china.py to refresh the named effects.")
    else:
        TARGET.write_bytes(built.encode("utf-8"))
    print("China effect tables are current.")
