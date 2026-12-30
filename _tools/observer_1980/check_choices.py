"""Exercise the campaign's scripted AI weights without launching the game."""
from check_scripts import MOD, REPUBLICS, parse, read_text

# Resolve the production conditions so that the historical checkbox and the
# direct-start campaign rule can be exercised independently.
transition = parse(read_text(MOD/"common/scripted_triggers/CWIC_Soviet_Collapse_triggers.txt"))[0]


europe = parse(read_text(MOD/"common/scripted_triggers/CWIC_European_Settlement.txt"))[0]


def allowed(node, *, historical, rules, flags, leader, tag, direct_start, historical_focus, allied):
    def test(n):
        if n.key in ("AND", "limit", "trigger"):
            return all(test(c) for c in n.children)
        if n.key == "OR":
            return any(test(c) for c in n.children)
        if n.key == "NOT":
            if len(n.children) != 1:
                raise ValueError(f"Use an explicit AND or OR in the weight on line {n.line}")
            return not test(n.children[0])
        if n.key in ("CWIC_transition_historical", "CWIC_soviet_open_succession"):
            return all(test(child) for child in transition.get(n.key).children) == (n.value == "yes")
        if n.key in ("cwic_eu_separate", "cwic_eu_unity", "cwic_eu_guided"):
            return all(test(child) for child in europe.get(n.key).children) == (n.value == "yes")
        # For regional AI cases the leader argument represents the government in Moscow.
        if n.key in ("CWIC_collapse_reformer_in_moscow", "cwic89_backed", "cwic89_guarantees_active", "cwic89_presidium", "cwic89_supply_bargain"):
            return all(test(child) for child in transition.get(n.key).children) == (n.value == "yes")
        if n.key == "country_exists":
            return n.value == "SOV"
        if n.key == "SOV":
            return allowed(n, historical=historical, rules=rules, flags=flags, leader=leader,
                           tag="SOV", direct_start=direct_start, historical_focus=historical_focus, allied=allied)
        if n.key == "has_government":
            return tag == "SOV" and n.value == "communism"
        if n.key in ("is_subject_of", "is_in_faction_with"):
            return allied and n.value == "SOV"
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
             direct_start=True, historical_focus=True, allied=True):
    choices = []
    context = dict(historical=historical,rules=rules or {},flags=set(flags),leader=leader,
                   tag=tag,direct_start=direct_start,historical_focus=historical_focus,allied=allied)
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
    for file in ("CWIC_Soviet_Collapse.txt", "SOV_Andropov_Events.txt", "CWIC_Reform_1989.txt"):
        root = parse(read_text(MOD/"events"/file))[0]
        for event in root.getall("country_event") + root.getall("news_event"):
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
        bargain = {"cwic89_party_control", "cwic89_patronage"}
        backed = n in (24, 27, 29, 30, 31, 32)
        check(eid, "b" if backed else "a", leader="Grigory Romanov", flags=bargain)
        check(eid, "a", leader="Grigory Romanov", flags={"cwic89_party_control","cwic89_discipline"})
        check(eid, "ab", leader="Grigory Romanov", flags=bargain, historical=False)
        check(eid, "a", leader="Grigory Romanov", flags=bargain, rules={"CWIC_1980_TREATY":"DISSOLUTION"})
        check(eid, "a" if n in (20,21,22,25,28,33) else "b", leader="Grigory Romanov",
              flags=bargain, rules={"CWIC_1980_TREATY":"UNION"})
        # Republics whose legislatures historically rejected the center can refuse the alternative treaty.
        check(eid, "a" if n in (20,21,22,25,28,33) else "b",rules={"CWIC_1980_TREATY":"UNION"})

    for tag in sorted(REPUBLICS - {"RUS"}):
        recognizes_committee = tag in {"AZR","BLR","KAZ","KYR","TAJ","TMS","UZB"}
        check("cwic80_union.9", "a" if recognizes_committee else "b", tag=tag)
        check("cwic80_union.9", "a" if recognizes_committee else "b", tag=tag, rules={"CWIC_1980_TREATY":"DISSOLUTION"})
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
    for direct in (False, True):
        # For a direct start, deliberately set Historical AI opposite the campaign override.
        for guided in (True, False):
            ctx = dict(direct_start=direct, historical=direct and guided,
                       historical_focus=not guided if direct else guided)
            for leader, preferred in (("Mikhail Gorbachev","a"), ("Grigory Romanov","b")):
                for stage in (1,2,3,4,5,8):
                    check(f"cwic89.{stage}", preferred if guided else "ab", leader=leader, tag="SOV", **ctx)
                for stage in (6,7,12,13,31,41,42,51):
                    check(f"cwic89.{stage}", "a" if guided else "ab", leader=leader, **ctx)
                for stage, tag in ((10,"HUN"),(11,"HUN"),(20,"DDR"),(21,"DDR"),(30,"CZE"),(40,"BUL"),(50,"ROM")):
                    for guaranteed, allied in ((True, True), (True, False), (False, True)):
                        flags = {"cwic89_guarantees"} if guaranteed else {"cwic89_restraint"}
                        expected = "b" if guaranteed and allied else "a"
                        check(f"cwic89.{stage}", expected if guided else ("abc" if stage == 21 else "ab"),
                              leader=leader, flags=flags, allied=allied, tag=tag, **ctx)
            for stage in ("cwic89.5", "cwic_collapse.9"):
                check(stage, "b" if guided else "ab", leader="Mikhail Gorbachev", flags={"cwic89_party_control"}, **ctx)
                check(stage, "a" if guided else "ab", leader="Grigory Romanov", flags={"cwic89_contested_seats"}, **ctx)
            for stage in (1,3,5,7,8,10,13,16,17,18):
                check(f"cwic_collapse.{stage}", "a" if guided else "ab", **ctx)
            check("cwic_collapse.9", "a" if guided else "ab", leader="Mikhail Gorbachev", **ctx)
            check("cwic_collapse.9", "b" if guided else "ab", leader="Grigory Romanov", **ctx)
            check("soviet_leader_change.3", "a" if guided else "ab", **ctx)
            check("SOV_AND.24", "a" if guided else "ab", **ctx)
            check("soviet_leader_change.6", ("a2",), **ctx)
            for flag, candidate in (("Gorbius_chosen","gorbachev"), ("Romanov_chosen","romanov")):
                check("soviet_leader_change.6", ("a2",) if guided else ("a2",candidate), flags=(flag,), **ctx)
                check("soviet_leader_change.7", ("a2",) if guided else ("a2","b2"), flags=(flag,), **ctx)
        for rule in ("REFORM", "ROMANOV"):
            for guided in (True, False):
                ctx = dict(direct_start=direct, historical=guided and direct, historical_focus=guided,
                           rules={"CWIC_1980_REFORM":rule})
                restricted = direct or guided
                deputy = "b" if direct and rule == "ROMANOV" else "a"
                check("SOV_AND.24", deputy if restricted else "ab", **ctx)
                check("soviet_leader_change.3", "a" if restricted else "ab", **ctx)
                check("soviet_leader_change.6", ("a2",) if restricted else ("a2","romanov"),
                      flags=("Romanov_chosen",), **ctx)
    # The German game rule decides the wall in a 1980 start, whatever Moscow has guaranteed.
    # In an earlier start the rule is ignored and the old weights apply.
    for guided in (True, False):
        for guaranteed, allied in ((True, True), (True, False), (False, True)):
            ctx = dict(leader="Mikhail Gorbachev", tag="DDR", allied=allied, rules={"CWIC_1980_GERMANY":"UNITY"},
                       flags={"cwic89_guarantees"} if guaranteed else {"cwic89_restraint"})
            check("cwic89.21", "a", historical=guided, historical_focus=not guided, **ctx)
            earlier = ("b" if guaranteed and allied else "a") if guided else "abc"
            check("cwic89.21", earlier, direct_start=False, historical=False, historical_focus=guided, **ctx)
    for error in errors:
        print(error)
    print(f"AI choice cases={cases} failures={len(errors)}")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())

