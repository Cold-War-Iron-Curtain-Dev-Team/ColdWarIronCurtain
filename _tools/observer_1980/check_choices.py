"""Exercise the campaign's scripted AI weights without launching the game."""
from check_scripts import MOD, REPUBLICS, parse, read_text


def allowed(node, *, historical, rules, flags, leader, tag, direct_start, historical_focus):
    def test(n):
        if n.key in ("AND", "limit", "trigger"):
            return all(test(c) for c in n.children)
        if n.key == "OR":
            return any(test(c) for c in n.children)
        if n.key == "NOT":
            if len(n.children) != 1:
                raise ValueError(f"Use an explicit AND or OR in the weight on line {n.line}")
            return not test(n.children[0])
        if n.key == "has_game_rule":
            return rules.get(n.scalar("rule"), "DEFAULT") == n.scalar("option")
        if n.key == "cwic80_historical_ai":
            return historical == (n.value == "yes")
        if n.key == "cwic_started_from_1980_bookmark":
            return direct_start == (n.value == "yes")
        if n.key == "is_historical_focus_on":
            return historical_focus == (n.value == "yes")
        if n.key in ("has_country_flag", "has_global_flag"):
            return n.value in flags
        if n.key == "has_country_leader":
            return n.scalar("name") == leader
        if n.key == "tag":
            return n.value == tag
        if n.key == "factor":
            return True
        raise ValueError(f"Unknown AI condition {n.key} on line {n.line}")
    return all(test(c) for c in node.children)


def eligible(event, historical=True, rules=None, flags=(), leader="Boris Yeltsin", tag="RUS",
             direct_start=True, historical_focus=True):
    choices = []
    context = dict(historical=historical,rules=rules or {},flags=set(flags),leader=leader,
                   tag=tag,direct_start=direct_start,historical_focus=historical_focus)
    for option in event.getall("option"):
        guard = option.get("trigger")
        if guard and not allowed(guard,**context):
            continue
        chance = option.get("ai_chance")
        weight = float(chance.scalar("factor"))
        for modifier in chance.getall("modifier"):
            if allowed(modifier,**context):
                weight *= float(modifier.scalar("factor"))
        if weight > 0:
            choices.append(option.scalar("name").rsplit(".",1)[-1])
    return set(choices)


def main():
    events = {}
    for file in (MOD/"events").glob("cwic80_*.txt"):
        for event in parse(read_text(file))[0].getall("country_event"):
            events[event.scalar("id")] = event
    for file in ("SovietUnion_Historical_Events.txt","RUS_FSB_1990s.txt","CWIC_chernobyl_aftermath.txt"):
        for event in parse(read_text(MOD/"events"/file))[0].getall("country_event"):
            events[event.scalar("id")] = event
    errors = []
    cases = 0
    def check(eid, expected, **context):
        nonlocal cases
        cases += 1
        actual = eligible(events[eid],**context)
        if actual != set(expected):
            errors.append(f"{eid} expected {expected} got {','.join(sorted(actual))}, {context}")

    for n in range(20,35):
        eid = f"cwic80_union.{n}"
        check(eid,"a")
        check(eid,"ab",historical=False)
        check(eid,"a",historical=False,rules={"CWIC_1980_TREATY":"DISSOLUTION"})
        # Republics whose legislatures historically rejected the center can refuse the alternative treaty.
        check(eid, "a" if n in (20,21,22,25,28,33) else "b",rules={"CWIC_1980_TREATY":"UNION"})

    for tag in sorted(REPUBLICS - {"RUS"}):
        recognizes_committee = tag in {"AZR","BLR","KAZ","KYR","TAJ","TMS","UZB"}
        check("cwic80_union.9", "a" if recognizes_committee else "b", tag=tag)
        check("cwic80_union.9", "b", tag=tag, rules={"CWIC_1980_TREATY":"DISSOLUTION"})
        check("cwic80_union.9", "ab", tag=tag, historical=False)

    for eid,rule,opts in [
        ("cwic80_chernobyl.1","CHERNOBYL",["HISTORICAL","DISCLOSE"]),
        ("cwic80_union.1","TREATY",["DISSOLUTION","UNION"]),
        ("cwic80_union.2","COUP",["FAIL","HARDLINE"]),
        ("cwic80_world.1","GERMANY",["UNITY","SEPARATE"]),
        ("cwic80_world.2","KUWAIT",["LIBERATE","WITHDRAW"]),
        ("cwic80_world.3","YUGOSLAVIA",["DAYTON","FEDERATION"]),
        ("cwic80_russia.1","RUS_CONSTITUTION",["PRESIDENT","COMPACT","PARLIAMENT"]),
        ("cwic80_russia.3","RUS_ELECTION",["YELTSIN","ZYUGANOV","REFORM"]),
        ("cwic80_russia.5","RUS_SUCCESSOR",["PUTIN","PRIMAKOV"])]:
        flags=("RUS_putin_fsb_director",)
        check(eid,"a",flags=flags)
        check(eid,"abc"[:len(opts)],historical=False,flags=flags)
        for i,option in enumerate(opts):
            for historical in (True,False):
                check(eid,"abc"[i],historical=historical,flags=flags,rules={"CWIC_1980_"+rule:option})
    check("cwic80_russia.5","b",flags=())
    check("cwic80_russia.5","b",rules={"CWIC_1980_RUS_SUCCESSOR":"PUTIN"},flags=())
    check("cwic80_russia.6","ab",historical=False)
    for chosen in ("PUTIN","PRIMAKOV"):
        check("cwic80_russia.6","a",historical=False,rules={"CWIC_1980_RUS_SUCCESSOR":chosen})
    check("cwic80_russia.3","b",leader="Alexander Rutskoy")
    check("cwic80_russia.3","b",leader="Alexander Rutskoy",rules={"CWIC_1980_RUS_ELECTION":"YELTSIN"})
    for eid in ("cwic80_chernobyl.4","cwic80_russia.6","cwic80_russia.7","cwic80_russia.9","cwic80_russia.12"):
        check(eid,"a")
    check("cwic80_union.10","a")
    check("cwic80_union.10","ab",historical=False)
    check("soviet_leader_change.7",("a2",))
    check("soviet_leader_change.7",("a2","b2"),historical=False)
    for choice, expected in (("REFORM","a2"),("ROMANOV","b2")):
        for guided in (True,False):
            check("soviet_leader_change.7",(expected,),historical=guided,rules={"CWIC_1980_REFORM":choice})
    check("soviet_leader_change.7",("a2",),historical=False,direct_start=False,rules={"CWIC_1980_REFORM":"ROMANOV"})
    check("soviet_leader_change.7",("a2","b2"),historical=False,direct_start=False,historical_focus=False)
    check("RUS_FSB90.4","a")
    check("RUS_FSB90.4","ab",historical=False)
    check("RUS_FSB90.4","a",historical=False,rules={"CWIC_1980_RUS_SUCCESSOR":"PUTIN"})
    check("RUS_FSB90.4","ab",historical=False,direct_start=False,rules={"CWIC_1980_RUS_SUCCESSOR":"PUTIN"})
    # Non-1980 starts run cwic80_chernobyl.1..9 and cwic_chernobyl.10..19 too:
    # 1980 game rules must not leak into earlier starts, and Historical AI Focuses must pin option 'a'.
    check("cwic80_chernobyl.1","a",historical=False,direct_start=False,rules={"CWIC_1980_CHERNOBYL":"DISCLOSE"})
    check("cwic80_chernobyl.1","ab",historical=False,direct_start=False,historical_focus=False,rules={"CWIC_1980_CHERNOBYL":"HISTORICAL"})
    check("cwic80_chernobyl.1","ab",historical=False,direct_start=False,historical_focus=False,rules={"CWIC_1980_CHERNOBYL":"DISCLOSE"})
    for eid in ("cwic80_chernobyl.2","cwic80_chernobyl.4","cwic80_chernobyl.5","cwic80_chernobyl.6",
                "cwic80_chernobyl.7","cwic80_chernobyl.8",
                *(f"cwic_chernobyl.{n}" for n in range(10,20))):
        all_opts = "abc" if eid == "cwic_chernobyl.10" else "ab"
        check(eid,"a")
        check(eid,all_opts,historical=False)
        check(eid,"a",historical=False,direct_start=False,historical_focus=True)
        check(eid,all_opts,historical=False,direct_start=False,historical_focus=False)
    for error in errors:
        print(error)
    print(f"AI choice cases={cases} failures={len(errors)}")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())

