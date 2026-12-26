"""Check the four PRC extension points in a trusted CWIC game checkout."""

import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys


MOD = "Cold War Iron Curtain"
EFFECTS = "common/scripted_effects/PRC_80s_scripted_effects.txt"
TREE = "common/national_focus/PRC_80s.txt"
EVENTS = "events/PRC_post_mao.txt"
PLENUM = "PRC_80s_on_deng_plenum"
START = "PRC_80s_on_1980_ready"
LEADER = "PRC_80s_on_party_leader_change"
TOUR = "PRC_80s_on_southern_tour"
HOOKS = {PLENUM, START, LEADER, TOUR}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def single(parent, key, field=None, value=None):
    matches = [n for n in parent.getall(key) if not field or n.scalar(field) == value]
    require(len(matches) == 1, f"Expected one {key} {value or ''}, found {len(matches)}")
    return matches[0]


def check_locations(roots, allow_content):
    effects = roots[EFFECTS]
    expected = set()
    for key in sorted(HOOKS):
        definition = single(effects, key)
        require(definition.op == "=" and definition.children is not None, f"Invalid {key} definition")
        require(allow_content or not definition.children, f"{key} is no longer empty")
        expected.add(definition)

    def last_call(block, key):
        call = single(block, key)
        require(call.op == "=" and call.value == "yes", f"Invalid call to {key}")
        require(block.children[-1] is call, f"{key} must follow the existing effects at line {call.line}")
        expected.add(call)

    plenum = single(roots[EVENTS], "country_event", "id", "PRC_post_mao.4")
    deng = single(plenum, "option", "name", "PRC_post_mao.4.a")
    require(deng.scalar("set_country_flag") == "PRC_post_mao_deng", "Missing Deng outcome")
    last_call(single(deng, "hidden_effect"), PLENUM)

    setup = single(effects, "PRC_80s_complete_seventies")
    single(setup, "clr_country_flag")
    require(setup.scalar("clr_country_flag") == "PRC_80s_setup", "Setup flag was not cleared")
    last_call(setup, START)

    tree = single(roots[TREE], "focus_tree", "id", "PRC_80s")
    for focus, character in (
        ("Seventy_Percent_Right", "PRC_Hu_Yaobang"),
        ("Dismiss_Hu_Yaobang", "PRC_Zhao_Ziyang"),
        ("Jiang_Zemin_from_Shanghai", "PRC_Jiang_Zemin"),
    ):
        reward = single(single(tree, "focus", "id", "PRC_80s_" + focus), "completion_reward")
        require(any(n.key == "add_country_leader_role" and n.scalar("character") == character
                    and n.scalar("promote_leader") == "yes" for n in reward.iter()),
                f"Missing promotion for {character} in {focus}")
        last_call(reward, LEADER)

    tour = single(tree, "focus", "id", "PRC_80s_The_Southern_Tour")
    last_call(single(tour, "completion_reward"), TOUR)
    return expected


def fingerprint(node, skip):
    """Preserve order, repeated keys, operators and the distinction between scalars and blocks."""
    children = None if node.children is None else tuple(
        fingerprint(child, skip) for child in node.children if child not in skip
    )
    return node.key, node.op, node.value, children


def check(repo, baseline, allow_content):
    mod = repo / MOD
    parser_dir = repo / "_tools" / "bug_crawl"
    require((parser_dir / "xref_check.py").is_file(), f"Missing CWIC parser in {parser_dir}")
    sys.path.insert(0, str(parser_dir))
    from xref_check import parse, read_text

    def parsed(text, label):
        root, errors = parse(text)
        require(not errors, f"{label} has brace errors: {errors[:3]}")
        return root

    roots = {}
    for name in (EFFECTS, EVENTS, TREE):
        path = mod / name
        require(path.is_file(), f"Missing {path}. Use a checkout containing the PRC_80s tree.")
        roots[name] = parsed(read_text(path), name)
    expected = check_locations(roots, allow_content)
    names = {k.lower() for k in HOOKS}
    for folder in ("common", "events", "history"):
        for path in (mod / folder).rglob("*.txt"):
            name = path.relative_to(mod).as_posix()
            root = roots.get(name)
            if root is None:
                if b"prc_80s_on_" not in path.read_bytes().lower():
                    continue
                root = parsed(read_text(path), name)
            for node in root.iter():
                if (node.key or "").lower() in names:
                    require(node in expected, f"Unexpected {node.key} at {name}:{node.line}")

    if baseline:
        for name, root in roots.items():
            raw = subprocess.check_output(
                ["git", "-C", str(repo), "show", "--no-textconv", f"{baseline}:{MOD}/{name}"]
            )
            old = parsed(raw.decode("utf-8-sig"), f"{baseline}:{name}")
            require(fingerprint(root, expected) == fingerprint(old, set()),
                    f"Changes beyond the hooks in {name}")
        print(f"PASS  All three scripts match {baseline} after excluding the empty hooks.")

    counts = Counter(n.key for n in expected if n.value == "yes")
    for key in sorted(HOOKS):
        print(f"PASS  {key}: one definition, {counts[key]} call(s)")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("checkout", type=Path, help="CWIC repo root containing the game and _tools")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--baseline", metavar="REV", help="Compare all three scripts to a pre-hook Git revision")
    mode.add_argument("--allow-content", action="store_true", help="Check wiring after authors fill in the hooks")
    args = cli.parse_args()
    try:
        check(args.checkout.resolve(), args.baseline, args.allow_content)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"FAIL  {error}")
