"""Run the shipped VC effect blocks in a narrow, deterministic offline fixture.

This exercises script branches and state transitions, not native HOI4 execution.
Unimplemented operations raise. Calendar, cash, notification and idea effects
are fixtures. Python numbers don't reproduce the engine's rounding exactly.
"""
from pathlib import Path
import json
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gui_preview"))
from guirender import Eval, State, get, parse
import vc_reference as ref
import build_stories

MOD = HERE.parents[1] / "Cold War Iron Curtain"
CFG = json.loads(ref.DATA.read_text(encoding="utf-8"))


def scripts(folder):
    # The venture module's own files, and the free-cash steps its payments call (CWIC_Finance_Cash*.txt).
    return {k: v for pattern in ("CWIC_Venture_Capital*.txt", "CWIC_Finance_Cash*.txt")
            for f in sorted((MOD / "common" / folder).glob(pattern))
            for k, _, v in parse(f.read_text(encoding="utf-8-sig"))}


EFFECTS = scripts("scripted_effects")
CHECKS = scripts("scripted_triggers")


class Fixture(Eval):
    def __init__(self, tags=("USA", "ENG", "FRA")):
        self.people = [State(tag=t, vars=dict(currentMoney=100, grossdomesticproduct=500,
                                              economic_x_axis=14, economic_y_axis=8),
                             gflags={"cwic_vc_ready"}) for t in tags]
        super().__init__(self, self.people[0])
        self.st.gvars.update(cwic_vc_schema=2, cwic_stock_week=2200, cwic_stock_k=4, cwic_vc_era=4,
                             cwic_vc_climate=70, cwic_vc_ipo_heat=1.25, cwic_vc_serial=1000,
                             cwic_vc_last_quarter=2200, year=1987)
        self.st.arrays.update(cwic_vc_hub_level=[2]*15, cwic_vc_hub_open=[1]*15,
                              cwic_vc_hub_ipos=[0]*15, cwic_vc_hosts=list(range(15)))
        self.roll = 100
        self.events = []
        self.ai = set()
        self.ideas = {t: set() for t in tags}
        self.unknown = {}
        self.disabled = False
        self.paused = False
        self.rewards = []
        self.parks = []

    def trigger(self, name):
        if name not in CHECKS:
            raise AssertionError("Unsupported trigger " + name)
        return CHECKS[name]

    def one(self, key, op, val, c):
        if key == "set_temp_variable":
            # A trigger may set a temporary variable; it is always true.
            name, _, expr = val[0]
            self.assign(name, self.var(expr, c), c)
            return True
        if key == "cwic_stock_enabled":
            return (not self.disabled) == (val == "yes")
        if key == "cwic_stock_ai_trading":
            return (not self.paused) == (val == "yes")
        if key == "is_in_array":
            return self.var(get(val, "value"), c) in self.array(get(val, "array"), c)
        if key == "is_ai":
            return (c.tag in self.ai) == (val == "yes")
        if key in ("exists", "owns_state", "controls_state"):
            return True
        if key == "country_exists":
            return any(p.tag == val for p in self.people)
        if key == "has_idea":
            return val in self.ideas.setdefault(c.tag, set())
        if key == "has_capitulated":
            return val == "no"
        if key == "has_political_power":
            return c.vars.get("pp", 100) > float(val)
        if key in ("has_central_state_planning_economy", "has_consumer_socialist_economy"):
            return c.vars["economic_x_axis"] < 7 and c.vars["economic_y_axis"] < 13
        return super().one(key, op, val, c)

    def array(self, key, c):
        if key.startswith("global."):
            return self.st.arrays.setdefault(key[7:], [])
        return c.arrays.setdefault(key, [])

    def var(self, name, ctx):
        if isinstance(name, list):
            a = 0
            for k, _, v in name:
                x = 1 if k == "round" else self.var(v, ctx)
                if k == "value": a = x
                elif k == "multiply": a *= x
                elif k == "add": a += x
                elif k == "subtract": a -= x
                elif k == "divide": a /= x
                elif k == "mod": a %= x
                elif k == "round": a = round(a)
                elif k == "max": a = max(a, x)
                elif k == "min": a = min(a, x)
                else: raise AssertionError(k)
            return a
        if "^" in str(name):
            k, ix = name.split("^")
            a = self.array(k, ctx)
            if ix == "num": return len(a)
            index = int(self.var(ix, ctx))
            if not 0 <= index < len(a):
                raise AssertionError(f"{ctx.tag} read {name} at {index} outside {len(a)}")
            return a[index]
        return super().var(name, ctx)

    def assign(self, key, v, c):
        if "^" in key:
            a, i = key.split("^")
            self.array(a, c)[int(self.var(i, c))] = v
        elif key.startswith("global."):
            self.st.gvars[key[7:]] = v
        else:
            c.vars[key] = v

    def run(self, name, c=None):
        self.execute(EFFECTS["cwic_vc_"+name], c or self.st)

    def execute(self, block, c):
        taken = False
        for k, _, v in block:
            if k == "limit": continue
            if k in ("if", "else_if", "else"):
                if k == "if": taken = False
                if not taken and self.all(get(v, "limit", []), c):
                    taken = True
                    self.execute(v, c)
            elif k == "for_loop_effect":
                stop = get(v, "break")
                body = [row for row in v if row[0] not in ("end", "value", "break")]
                for i in range(int(self.var(get(v, "end"), c))):
                    c.vars[get(v, "value")] = i
                    self.execute(body, c)
                    if stop and self.var(stop, c):
                        break
            elif k == "while_loop_effect":
                for _ in range(256):
                    if not self.all(get(v, "limit"), c): break
                    self.execute(v, c)
                else: raise AssertionError("Unbounded loop")
            elif k == "random_country":
                for country in self.people:
                    if self.all(get(v, "limit"), country):
                        self.execute(v, country)
                        break
            elif k.isdigit() and get(v, "add_building_construction"):
                self.parks.append((c.tag, int(k), get(get(v, "add_building_construction"), "type")))
            elif k == "every_country":
                for country in self.people:
                    if self.all(get(v, "limit"), country):
                        self.execute(v, country)
            elif k in ("set_global_flag", "clr_global_flag", "set_country_flag", "clr_country_flag"):
                flags = self.st.gflags if "global" in k else c.flags
                flag = get(v, "flag") if isinstance(v, list) else v
                (flags.discard if k.startswith("clr") else flags.add)(flag)
            elif k == "add_ideas":
                self.ideas.setdefault(c.tag, set()).add(v)
            elif k == "remove_ideas":
                self.ideas.setdefault(c.tag, set()).discard(v)
            elif k == "add_timed_idea":
                self.ideas.setdefault(c.tag, set()).add(get(v, "idea"))
            elif k == "swap_ideas":
                self.ideas.setdefault(c.tag, set()).discard(get(v, "remove_idea"))
                self.ideas.setdefault(c.tag, set()).add(get(v, "add_idea"))
            elif any(p.tag == k for p in self.people) and isinstance(v, list):
                target = next(p for p in self.people if p.tag == k)
                self.execute(v, target)
            elif k == "clear_array":
                self.array(v, c).clear()
            elif k == "add_to_array":
                a, _, x = v[0]
                self.array(a, c).append(self.var(x, c))
            elif k == "remove_from_array":
                self.array(get(v, "array"), c).pop(int(self.var(get(v, "index"), c)))
            elif k.startswith("clamp"):
                key = get(v, "var")
                self.assign(key, max(self.var(get(v, "min", -1e12), c),
                                     min(self.var(get(v, "max", 1e12), c), self.var(key, c))), c)
            elif k.startswith("round"):
                self.assign(v, round(self.var(v, c)), c)
            elif k.endswith("_variable"):
                key, _, expr = v[0]
                x = self.var(expr, c)
                if k.startswith("set"): result = x
                elif k.startswith("add"): result = self.var(key, c) + x
                elif k.startswith("subtract"): result = self.var(key, c) - x
                elif k.startswith("multiply"): result = self.var(key, c) * x
                elif k.startswith("divide"): result = self.var(key, c) / x
                else: raise AssertionError(k)
                self.assign(key, result, c)
            elif k == "cwic_change_money":
                c.vars["currentMoney"] += c.vars["money_change_temp"]
            elif k == "cwic_trade_held":
                # The economy's sum of the cash held for trade bills: nothing unless a test sets trade_held.
                c.vars["cwic_trq_held"] = c.vars.get("trade_held", 0)
            elif k == "cwic_vc_step_rng" and self.roll is not None:
                c.vars["cwic_vc_roll"] = self.roll
            elif k in ("country_event", "news_event"):
                self.events.append(get(v, "id"))
            elif k == "add_political_power":
                c.vars["pp"] = c.vars.get("pp", 100) + float(self.var(v, c) if not re.match(r"^-?\d+(\.\d+)?$", str(v)) else v)
            elif k == "add_tech_bonus":
                self.rewards.append((c.tag, get(v, "category")))
            elif k in EFFECTS:
                self.execute(EFFECTS[k], c)
            else:
                raise AssertionError(k)

    def offer(self, uid=201, stage=4, q=3, tag=0, hub=0, did=None):
        self.st.vars.update(cwic_vc_new_id=did or uid, cwic_vc_new_hub=hub, cwic_vc_new_sector=0,
                            cwic_vc_new_tag=tag, cwic_vc_new_stage=stage, cwic_vc_new_quality=q,
                            cwic_vc_new_signal=3, cwic_vc_new_bubble=0, cwic_vc_new_usd_m=10,
                            cwic_vc_new_until=self.st.gvars['cwic_stock_week']+51, cwic_vc_new_uid=uid)
        self.run("push_deal")

    def buy(self, country, slot=0, tier=1):
        country.vars.update(cwic_vc_slot=slot, cwic_vc_tier=tier)
        self.run("subscribe", country)
        return country.vars["cwic_vc_last_result"]

    def quarter(self, roll):
        self.roll = roll
        self.st.gvars["cwic_stock_week"] += 13
        self.st.gvars["cwic_vc_last_quarter"] += 13
        self.run("resolve_syndicates")
        self.run("expire_board")


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.a, self.b, self.c = self.fx.people

    def test_registry_rechecks_slot_after_reordering_and_counts_each_vote_once(self):
        f = self.fx
        for uid in (201, 202, 203):
            f.offer(uid=uid)
        for i in range(3):
            self.assertEqual(f.buy(self.a, slot=i), 1)
        for i in (1, 0):
            self.assertEqual(f.buy(self.b, slot=i), 1)
        self.assertEqual(f.buy(self.c, slot=1), 1)
        # Old positions can point beyond the new registry or at a different company.
        self.a.arrays["cwic_vc_pos_reg"][:] = [9, 0, 1]
        self.b.arrays["cwic_vc_pos_reg"][:] = [0, 2]
        self.c.arrays["cwic_vc_pos_reg"][:] = [1]
        self.a.arrays["cwic_vc_pos_vote"][:] = [1, 1, 0]
        self.b.arrays["cwic_vc_pos_vote"][:] = [-1, 0]
        self.b.arrays["cwic_vc_pos_age"][0] = 3
        # Stop at the registry boundary, before outcome draws consume those votes.
        for country in f.people:
            for i in range(len(country.arrays["cwic_vc_pos_uid"])):
                country.vars["cwic_vc_p"] = i
                f.run("register_stake", country)
        self.assertEqual(self.a.arrays["cwic_vc_reg_uid"], [201, 202, 203])
        self.assertEqual(self.a.arrays["cwic_vc_reg_investors"], [2, 3, 1])
        self.assertEqual(self.a.arrays["cwic_vc_reg_vote"], [self.a.arrays["cwic_vc_pos_principal"][0], 0, 0])
        self.assertEqual(self.a.arrays["cwic_vc_reg_age"][1], 3)
        self.assertEqual(self.b.arrays["cwic_vc_pos_reg"], [1, 0])
        self.assertEqual(self.b.vars["cwic_vc_j"], 0)  # Stopped on the first matching slot.
        self.assertNotIn("cwic_vc_j", self.c.vars)  # Still valid from last quarter.

    def test_co_investment_single_ipo_three_separate_proceeds(self):
        f = self.fx
        f.offer()
        for i, country in enumerate(f.people):
            self.assertEqual(f.buy(country, tier=i), 1)
            self.assertEqual(f.buy(country), 7)
        f.quarter(100)
        self.assertEqual(self.a.arrays["cwic_vc_hub_ipos"][0], 1)
        self.assertEqual(self.a.arrays["cwic_vc_deal_id"], [])
        for country, payout in zip(f.people, (40, 80, 160)):
            self.assertEqual(country.arrays["cwic_vc_record_reason"], [2])
            self.assertAlmostEqual(country.vars["cwic_vc_last_cash"], payout/1000)
            self.assertEqual(country.vars["cwic_vc_active_cost_total"], 0)
        f.quarter(100)
        self.assertEqual(self.a.vars["cwic_vc_closed_count"], 1)

    def test_board_choices_one_use_and_default(self):
        f = self.fx
        f.offer()
        for c in f.people:
            f.buy(c)
            f.run("board_refresh", c)
            f.run("click_manage", c)
        f.quarter(110)
        for c in f.people:
            f.run("board_refresh", c)
            self.assertEqual(c.vars["cwic_vc_pending_count"], 1)
        f.run("click_license", self.a)
        f.run("click_license", self.a)
        f.run("click_wait", self.b)
        f.run("click_wait", self.b)
        self.assertEqual(self.b.arrays["cwic_vc_pos_pending"], [12])
        f.quarter(300)
        self.assertEqual(len(f.rewards), 1)
        for country, payout in zip(f.people, (64, 104, 80)):
            self.assertAlmostEqual(country.vars["cwic_vc_last_cash"], payout/1000)
            self.assertEqual(country.vars["cwic_vc_closed_count"], 1)

    def test_default_exit_and_no_new_spending(self):
        f = self.fx
        f.offer()
        f.offer(202)
        f.buy(self.a)
        self.a.flags.add("CWIC_DEFAULTED")
        cash = self.a.vars["currentMoney"]
        self.assertEqual(f.buy(self.a, 1), 3)
        self.a.arrays["cwic_vc_pos_followon"][0] = 1
        self.a.vars["cwic_vc_pidx"] = 0
        f.run("execute_follow_on")
        self.assertEqual(self.a.vars["currentMoney"], cash)
        f.run("execute_secondary_exit")
        self.assertGreater(self.a.vars["currentMoney"], cash)
        self.a.flags.remove("CWIC_DEFAULTED")
        self.a.vars["economic_x_axis"] = 2
        self.assertEqual(f.buy(self.a), 4)

    def test_ai_gates_and_limits(self):
        f = self.fx
        f.ai.add("ENG")
        for i in range(3): f.offer(201+i)
        f.paused = True
        f.run("ai_invest", self.b)
        f.paused = False
        for key, val in (("cwic_monthly_balance", -1), ("grossdomesticproduct", 2), ("currentMoney", 0.05)):
            base = self.b.vars.get(key, 0)
            self.b.vars[key] = val
            f.run("ai_invest", self.b)
            self.b.vars[key] = base
        self.assertEqual(self.b.vars["currentMoney"], 100)
        for size in (1, 2, 2):
            self.a.gvars["cwic_vc_last_quarter"] += 13
            f.run("ai_invest", self.b)
            f.run("ai_invest", self.b)
            self.assertEqual(len(self.b.arrays["cwic_vc_pos_uid"]), size)
        self.assertEqual(f.buy(self.a), 1)

    def test_migration_preserves_legacy_values_and_oldest_stage(self):
        f = self.fx
        f.offer()
        for c in f.people:
            f.buy(c)
            for key in "uid principal managed vote cooldown offer pending issue reg".split():
                c.arrays.pop("cwic_vc_pos_"+key)
        self.b.arrays["cwic_vc_pos_age"] = [23]
        self.b.arrays["cwic_vc_pos_mark"] = [60]
        self.a.arrays["cwic_vc_hub_level"] = [2]*7
        self.a.arrays["cwic_vc_hub_ipos"] = [0]*7
        self.a.arrays["cwic_vc_deal_uid"] = []
        self.a.arrays["cwic_vc_deal_until"] = []
        f.st.gvars["cwic_vc_schema"] = 1
        f.run("migrate")
        f.run("migrate")
        self.assertEqual(self.b.arrays["cwic_vc_pos_uid"], [201])
        self.assertEqual(len(self.a.arrays["cwic_vc_hub_level"]), 15)
        self.assertEqual(self.b.arrays["cwic_vc_pos_mark"], [60])
        f.quarter(0)
        self.assertEqual(self.b.vars["cwic_vc_last_cash"], 0.12)
        self.assertEqual(self.c.vars["cwic_vc_last_cash"], 0.08)

    def test_generated_audit_identity_and_expiration(self):
        f = self.fx
        f.st.gvars["cwic_vc_schema"] = 2
        for uid in (1101, 1102):
            f.offer(uid, did=101)
        f.run("screen_refresh")
        f.run("click_audit")
        self.assertEqual(self.a.vars["cwic_vc_sel_audited"], 1)
        self.a.vars["cwic_vc_screen_slot"] = 1
        f.run("screen_refresh")
        self.assertEqual(self.a.vars["cwic_vc_sel_audited"], 0)
        self.a.gvars["cwic_stock_week"] += 52
        f.run("expire_board")
        self.assertEqual(self.a.arrays["cwic_vc_deal_uid"], [])
        f.run("click_invest")
        self.assertEqual(self.a.vars["currentMoney"], 100)

    def test_weighted_votes_and_tie(self):
        for tier, vote, risk, outcome in [(0, -20, 149, 1), (1, 0, 121, 4), (2, 40, 91, 4)]:
            f = Fixture()
            f.offer(stage=1)
            for c, t, direction in zip(f.people, (tier, 1), (1, -1)):
                f.buy(c, tier=t)
                c.arrays["cwic_vc_pos_vote"] = [direction]
            f.quarter(135)
            self.assertEqual(f.st.arrays["cwic_vc_reg_vote"], [vote])
            self.assertEqual(f.st.vars["cwic_vc_wo_p"], risk)
            self.assertEqual(f.st.arrays["cwic_vc_reg_out"], [outcome])

    def test_archive_bound_and_compaction(self):
        f = self.fx
        f.offer()
        for i in range(66):
            self.a.arrays["cwic_vc_deal_uid"] = [1100 + i]
            self.assertEqual(f.buy(self.a), 1)
            self.a.vars["cwic_vc_pidx"] = 0
            f.run("execute_secondary_exit")
            self.assertEqual(f.buy(self.a), 21)
        self.assertEqual(self.a.vars["cwic_vc_closed_count"], 66)
        self.assertTrue(all(len(arr) == 64 for key, arr in self.a.arrays.items() if key.startswith("cwic_vc_record_")))
        self.assertTrue(all(not arr for key, arr in self.a.arrays.items() if key.startswith("cwic_vc_pos_")))

    def test_all_deals_and_both_bookmarks(self):
        for start in ("1949-05-23", "1980-01-01"):
            timeline = list(ref.schedule(CFG, start))
            offered = [d["id"] for _, _, new in timeline for d in new]
            expected = [d["id"] for d in CFG["historical_deals"] if ref.date_to_week(d["end"]) >= timeline[0][0]]
            self.assertCountEqual(offered, expected)
            for w, board, new in timeline:
                self.assertLessEqual(len(board), 6)
                self.assertLessEqual(len(new), 2)
                self.assertTrue(all(ref.date_to_week(d["start"]) <= w <= ref.date_to_week(d["end"]) for d in board))

    def test_real_script_campaign_calendars(self):
        # Supply the stock calendar and all 15 eligible sovereign hosts.
        for start in ("1949-05-23", "1980-01-01"):
            f = Fixture([h["tag"] for h in CFG["hubs"]])
            f.st.countries = {c.tag: c for c in f.people}
            f.roll = None
            for w, board, added in ref.schedule(CFG, start):
                f.st.gvars["cwic_stock_week"] = w
                f.st.gvars["cwic_vc_era"] = max(e["id"] for e in CFG["eras"] if w >= ref.date_to_week(e["start"]))
                if w >= 1549: f.st.gflags.add("cwic_vc_church_committee_ban")
                if w >= 2805: f.st.gflags.add("cwic_vc_in_q_tel_active")
                f.run("sync_hubs")
                f.run("expire_board")
                f.run("spawn_due_historical")
                f.run("fill_procedural_deals")
                ids = f.st.arrays["cwic_vc_deal_id"]
                named = [i for i in ids if i < 101 or i > 124]
                self.assertCountEqual(named, [d["id"] for d in board], msg=f"{start}, week {w}")
                self.assertEqual(f.st.vars["cwic_vc_hist_added"], len(added))
                self.assertLessEqual(len(ids), 8)
                self.assertGreaterEqual(len(ids) - len(named), 2)
                self.assertEqual(len(set(f.st.arrays["cwic_vc_deal_uid"])), len(ids))
                self.assertTrue(all(len(a) == len(ids) for k, a in f.st.arrays.items() if k.startswith("cwic_vc_deal_")))

    def test_management_ceiling_cooldown_and_expired_hearing(self):
        f, a = self.fx, self.a
        for i in range(4):
            f.offer(201+i, stage=2)
            f.buy(a, i)
            a.vars["cwic_vc_board_uid"] = 201+i
            f.run("board_refresh")
            f.run("click_manage")
        self.assertEqual(a.arrays["cwic_vc_pos_managed"], [1,1,1,0])
        f.run("click_next")
        f.run("click_hearing")
        self.assertEqual(f.events, ["cwic_founders.201"])
        f.run("click_ceo")
        self.assertNotIn("pp", a.vars)
        f.run("hearing_patient")
        self.assertEqual(a.arrays["cwic_vc_pos_vote"], [1,0,0,0])
        f.run("click_manage")
        f.run("click_manage")
        self.assertEqual(a.arrays["cwic_vc_pos_issue"][0], 0)
        f.run("click_next")
        f.run("click_hearing")
        self.assertRegex(f.events[-1], r"cwic_founders\.3\d\d")
        for _ in range(4): f.quarter(950)
        f.run("hearing_growth")
        self.assertEqual(a.arrays["cwic_vc_pos_vote"], [0,0,0,0])
        self.assertTrue(all(a.arrays["cwic_vc_pos_issue"][:3]))

    def test_shared_write_off_and_buyout(self):
        f = self.fx
        f.offer(stage=2, q=1)
        f.offer(202, stage=3, q=2)
        for c in f.people:
            for i in range(2): f.buy(c, i)
            c.arrays["cwic_vc_pos_age"] = [23,23]
        f.quarter(888)
        for c in f.people:
            self.assertEqual(c.arrays["cwic_vc_record_reason"], [3,1])
            self.assertEqual(c.vars["cwic_vc_closed_count"], 2)
            self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])
            self.assertAlmostEqual(sum(c.arrays["cwic_vc_record_gain"])*1000, c.vars["cwic_vc_realised_total"])
        self.assertEqual(f.st.arrays["cwic_vc_deal_id"], [])

    def test_rule_barriers_and_channel_closure(self):
        f, a, b = self.fx, self.a, self.b
        f.offer(1121, did=112, tag=2)
        f.disabled = True
        self.assertEqual(f.buy(a), 4)
        f.disabled = False
        f.ai.add("ENG")
        f.run("ai_invest", b)
        self.assertEqual(b.vars["currentMoney"], 100)
        self.assertEqual(f.buy(a), 1)
        a.gflags.add("cwic_vc_church_committee_ban")
        self.assertEqual(f.buy(b), 8)
        f.run("force_church_divestiture")
        f.run("expire_board")
        self.assertEqual(a.arrays["cwic_vc_deal_uid"], [])
        self.assertEqual(a.arrays["cwic_vc_pos_uid"], [])
        self.assertEqual(a.vars["cwic_vc_covert_exposure"], 0)

    def test_all_host_programmes_and_local_investment_payoffs(self):
        evs = parse((MOD / "events/CWIC_Venture_Capital_Stories.txt").read_text())
        options = {get(e, "id"): [v for k, _, v in e if k == "option"]
                   for kind, _, e in evs if kind == "country_event"}
        decisions = get(parse((MOD / "common/decisions/CWIC_Venture_Capital_Stories.txt").read_text()),
                        "CWIC_vc_development")
        stories = json.loads(build_stories.DATA.read_text(encoding="utf-8"))
        for i, story in enumerate(stories["campaigns"]):
            with self.subTest(host=i):
                home = CFG["hubs"][i]
                f = Fixture([home["tag"]])
                a = f.st
                def choose(opt):
                    self.assertTrue(f.all(get(opt, "trigger", []), a))
                    f.execute([row for row in opt if row[0] not in ("trigger", "name")], a)
                def advance(weeks, number):
                    a.gvars["cwic_stock_week"] += weeks
                    for _ in range(2): f.run("campaign_calendar")
                    self.assertEqual(f.events.count(number), 1)

                base = 100 + 3*i
                names = [f"cwic_founders.{base+j}" for j in range(3)]
                a.gvars["cwic_stock_week"] = build_stories.week(story["year"])
                f.run("skip_old_stories")
                advance(0, names[0])
                choose(options[names[0]][0])
                decision = get(decisions, f"CWIC_vc_local_{i}")
                self.assertTrue(f.all(get(decision, "visible"), a))
                self.assertTrue(f.all(get(decision, "available"), a))
                f.execute(get(decision, "complete_effect"), a)
                park = options[names[2]][3]
                self.assertFalse(f.all(get(park, "trigger"), a))
                advance(52, names[1])
                choose(options[names[1]][i % 2])
                f.offer(uid=story["anchor"], hub=i)
                self.assertEqual(f.buy(a), 1)
                advance(104, names[2])
                self.assertFalse(f.all(get(decision, "visible"), a))
                self.assertTrue(f.all(get(options[names[2]][i % 2], "trigger"), a))
                self.assertFalse(f.all(get(options[names[2]][1-i % 2], "trigger"), a))
                choose(park)
                self.assertEqual(f.parks, [(a.tag, home["state"], "office_park")])
                self.assertFalse(f.all(get(park, "trigger"), a))

    def test_anchor_available_before_final_hearing(self):
        stories = json.loads(build_stories.DATA.read_text(encoding="utf-8"))
        for bookmark in ("1949-05-23", "1980-01-01"):
            timeline = list(ref.schedule(CFG, bookmark))
            for story in stories["campaigns"]:
                if build_stories.week(story["year"] + 5) < timeline[0][0]:
                    continue
                begin = next(w for w, _, _ in timeline[1:] if w >= build_stories.week(story["year"]))
                self.assertTrue(any(d["id"] == story["anchor"] for w, board, _ in timeline
                                    if begin <= w < begin + 156 for d in board), story["title"])

    def test_legacy_dilemmas_and_new_capital(self):
        f, a, b = self.fx, self.a, self.b
        f.offer(stage=1)
        f.buy(a)
        f.buy(b)
        f.quarter(160)
        self.assertFalse(any(e.startswith("cwic_vc.6") for e in f.events))
        self.assertEqual(a.arrays["cwic_vc_pos_followon"], [1])
        f.run("board_refresh")
        before = a.vars["currentMoney"]
        f.run("click_lead")
        f.run("click_lead")
        self.assertAlmostEqual(a.arrays["cwic_vc_pos_principal"][0], 60.3)
        self.assertAlmostEqual(a.arrays["cwic_vc_pos_cost"][0], 60.9)
        self.assertAlmostEqual(a.vars["currentMoney"], before - 0.020)
        self.assertAlmostEqual(a.vars["cwic_vc_carry"], 0.1)
        self.assertEqual(a.arrays["cwic_vc_pos_followon"], [0])
        self.assertEqual(b.arrays["cwic_vc_pos_followon"], [1])

    def test_proprietary_never_lists_and_missed_offers_cannot_repeat(self):
        f, a, b = self.fx, self.a, self.b
        f.offer(tag=2)
        f.buy(a)
        a.arrays["cwic_vc_pos_age"] = [23]
        f.quarter(100)
        self.assertEqual(a.arrays["cwic_vc_record_reason"], [3])
        self.assertEqual(a.arrays["cwic_vc_hub_ipos"][0], 0)
        f.offer(uid=203)
        f.buy(b)
        f.run("board_refresh", b)
        f.run("click_manage", b)
        f.quarter(100)
        f.run("board_refresh", b)
        f.run("click_wait", b)
        f.run("click_cash", b)
        f.quarter(990)
        self.assertEqual(b.vars["cwic_vc_last_result"], 19)
        self.assertAlmostEqual(b.vars["cwic_vc_last_cash"], 0.056)
        self.assertEqual(b.vars["cwic_vc_closed_count"], 1)
        self.assertEqual(a.arrays["cwic_vc_hub_ipos"][0], 1)

    def test_same_industry_cooldown_and_alumni_discount(self):
        f, a = self.fx, self.a
        f.offer(uid=219)
        f.buy(a)
        f.offer(uid=221)
        f.run("screen_refresh")
        a.vars["v"] = 1
        f.run("click_select_deal")
        self.assertEqual(a.vars["cwic_vc_sel_deal_id"], 221)
        f.run("click_audit")
        self.assertEqual(a.vars["pp"], 95)
        f.buy(a, 1)
        f.run("board_refresh")
        for _ in range(2):
            f.run("click_manage")
            f.run("click_research")
            f.run("click_next")
        self.assertEqual(len(f.rewards), 1)
        f.quarter(100)
        f.run("board_refresh")
        f.run("click_license")
        self.assertEqual(a.arrays["cwic_vc_pos_pending"], [2,2])
        f.run("click_cash")
        f.run("click_cash")
        self.assertAlmostEqual(a.vars["cwic_vc_last_cash"], 0.08)
        self.assertEqual(a.vars["cwic_vc_managed_count"], 0)
        self.assertEqual(a.vars["cwic_vc_closed_count"], 2)

    def test_stale_bridges_do_not_charge(self):
        f, a = self.fx, self.a
        f.offer(201)
        f.offer(202)
        f.buy(a, 0)
        f.buy(a, 1)
        a.vars.update(cwic_vc_dil_idx=0, cwic_vc_dil_id=201, cwic_vc_dil_uid=201,
                      cwic_vc_dil_week=2200, cwic_vc_pidx=0)
        f.run("execute_secondary_exit")
        cash = a.vars["currentMoney"]
        f.run("dil_bridge_lead")
        self.assertEqual(a.vars["currentMoney"], cash)
        self.assertEqual(a.arrays["cwic_vc_pos_uid"], [202])
        self.assertEqual(a.arrays["cwic_vc_pos_principal"], [40])

    def test_all_venture_localisation_selectors(self):
        files = list((MOD / "localisation/english").glob("CWIC_Venture_Capital*.yml"))
        text = "\n".join(p.read_text(encoding="utf-8-sig") for p in files)
        keys = re.findall(r'^ ([\w.]+):\d* "', text, re.M)
        self.assertEqual(len(set(keys)), len(keys))
        selectors = "\n".join(p.read_text(encoding="utf-8-sig") for p in
                              (MOD / "common/scripted_localisation").glob("CWIC_Venture_Capital*.txt"))
        self.assertFalse(set(re.findall(r"localization_key = ([\w.]+)", selectors)) - set(keys))
        self.assertFalse(set(re.findall(r"\[(GetCWICVC\w+)\]", text)) -
                         set(re.findall(r"name = (\w+)", selectors)))
        self.assertNotIn("[CWIC_vc_", text)

    def test_campaign_integrity(self):
        loc = (MOD / "localisation/english/CWIC_Venture_Capital_Stories_l_english.yml").read_bytes()
        self.assertTrue(loc.startswith(b"\xef\xbb\xbf"))
        keys = set(re.findall(r'^ ([\w.]+):0 "', loc.decode("utf-8-sig"), re.M))
        ev = parse((MOD / "events/CWIC_Venture_Capital_Stories.txt").read_text())
        ids = []
        for kind, _, block in ev:
            if kind == "add_namespace": continue
            ids.append(get(block, "id"))
            for field in ["title", "desc"]:
                self.assertIn(get(block, field), keys)
            for name, _, opt in block:
                if name == "option": self.assertIn(get(opt, "name"), keys)
        self.assertEqual(len(ids), 90)
        self.assertEqual(len(set(ids)), 90)
        routes = (MOD / "common/scripted_effects/CWIC_Venture_Capital_Stories.txt").read_text()
        self.assertCountEqual(ids, re.findall(r"id = (cwic_founders\.\d+)", routes))
        self.assertEqual(len(CFG["procedural_archetypes"]), 24)
        self.assertEqual({d["id"] for d in CFG["historical_deals"]}, set(range(1,86)) | set(range(201,251)))

    def test_phase3_schema2_migration_pads_who_holds_the_stake_and_its_raise_year(self):
        f, a = self.fx, self.a
        f.offer()
        f.buy(a)
        f.st.gvars["cwic_vc_schema"] = 2
        a.arrays.pop("cwic_vc_pos_fund")        # a save from before the sponsored vehicles
        a.arrays.pop("cwic_vc_pos_raised")       # and from before a stake remembered its fund
        f.run("migrate")
        self.assertEqual(f.st.gvars["cwic_vc_schema"], 5)
        self.assertEqual(a.arrays["cwic_vc_pos_fund"], [0])   # the country's own stake: the legacy book
        self.assertEqual(a.arrays["cwic_vc_pos_raised"], [0])  # already held: not given a vintage after the fact
        self.assertEqual(len(f.st.arrays["cwic_vc_bureau_level"]), 5)
        self.assertEqual(f.st.gvars["cwic_vc_cocom_heat"], 0)
        self.assertEqual(f.st.arrays["cwic_vc_sec_uid"], [])
        self.assertEqual(a.arrays["cwic_vc_pos_uid"], [201])

    def test_no_gdp_blocks_subscriptions_follow_ons_and_draws_not_repayment(self):
        f, a = self.fx, self.a
        f.offer(uid=201)
        a.vars.pop("grossdomesticproduct")
        self.assertEqual(f.buy(a), 5)
        a.vars["grossdomesticproduct"] = 100
        self.assertEqual(f.buy(a), 1)
        a.arrays["cwic_vc_pos_followon"][0] = 1
        a.vars.update(grossdomesticproduct=0, cwic_vc_credit_drawn=1,
                      cwic_vc_idx=0, cwic_vc_board_uid=201, cwic_vc_ui_credit_room=500)
        cash = a.vars["currentMoney"]
        f.run("execute_follow_on", a)
        self.assertEqual(a.vars["cwic_vc_last_result"], 5)
        f.run("draw_credit", a)
        self.assertEqual(a.vars["currentMoney"], cash)
        self.assertEqual(a.vars["cwic_vc_credit_drawn"], 1)
        self.assertEqual(a.arrays["cwic_vc_pos_followon"], [1])
        a.vars["currentMoney"] = 0.001
        f.run("repay_credit", a)
        self.assertEqual(a.vars["cwic_vc_credit_drawn"], 0)
        self.assertAlmostEqual(a.vars["currentMoney"], 0)

    def test_unpaid_interest_preserves_fractional_change(self):
        f, a = self.fx, self.a
        a.vars.update(currentMoney=0, cwic_vc_credit_drawn=126, cwic_vc_carry=0.25)
        f.run("service_credit", a)
        self.assertEqual(a.vars["cwic_vc_credit_drawn"], 129)
        self.assertAlmostEqual(a.vars["cwic_vc_carry"], 0.73)
        self.assertEqual(a.vars["currentMoney"], 0)

    def test_bridge_charges_exact_cash_and_preserves_change(self):
        for action, charge in (("lead", 0.35), ("cram", 0.15)):
            f = Fixture()
            a = f.people[0]
            f.offer()
            self.assertEqual(f.buy(a), 1)
            a.arrays["cwic_vc_pos_cost"][0] = 11
            a.vars.update(cwic_vc_active_cost_total=11, cwic_vc_carry=0.25,
                          cwic_vc_dil_idx=0, cwic_vc_dil_uid=201, cwic_vc_dil_id=201,
                          cwic_vc_dil_week=2200, currentMoney=0.1, grossdomesticproduct=0)
            effect = "dil_bridge_" + action
            f.run(effect, a)
            self.assertEqual(a.vars["currentMoney"], 0.1)
            self.assertEqual(a.vars["cwic_vc_dil_uid"], 201)
            whole = 4 if action == "lead" else 2
            a.vars.update(grossdomesticproduct=100, currentMoney=whole/1000)
            f.run(effect, a)
            self.assertAlmostEqual(a.vars["currentMoney"], 0)
            self.assertAlmostEqual(a.vars["cwic_vc_carry"], whole + 0.25 - 11*charge)
            self.assertAlmostEqual(a.vars["cwic_vc_active_cost_total"], 11*(1 + charge))

    def test_stale_seller_or_missing_output_cannot_charge_secondary_buyer(self):
        f, a, b = self.fx, self.a, self.b
        f.st.gvars["cwic_vc_schema"] = 3
        f.run("phase3_init")
        f.offer(uid=201, stage=3)
        self.assertEqual(f.buy(a), 1)
        a.vars["cwic_vc_board_uid"] = 201
        f.run("screen_refresh", a)
        f.run("click_list_sec", a)
        before = a.vars["currentMoney"], b.vars["currentMoney"]
        for gdp, pending, reason in ((0, 11, 5), (100, 0, 27)):
            b.vars["grossdomesticproduct"] = gdp
            a.arrays["cwic_vc_pos_pending"][0] = pending
            f.run("buy_secondary", b)
            self.assertEqual(b.vars["cwic_vc_last_result"], reason)
            self.assertEqual((a.vars["currentMoney"], b.vars["currentMoney"]), before)
            self.assertEqual(f.st.arrays["cwic_vc_sec_uid"], [201])
            self.assertFalse(b.arrays.get("cwic_vc_pos_uid"))

    def test_phase3_venture_credit_cap_interest_and_margin_call(self):
        f, a = self.fx, self.a
        f.st.gvars["cwic_vc_schema"] = 3
        a.vars["grossdomesticproduct"] = 100
        a.vars["currentMoney"] = 10.0
        f.run("screen_refresh", a)
        self.assertAlmostEqual(a.vars["cwic_vc_ui_credit_max"], 1.5)
        # Draw three 0.5% GDP tranches -> hits 1.5% GDP cap (1500 thousandths)
        for _ in range(4):
            f.run("click_credit_draw", a)
        self.assertEqual(a.vars["cwic_vc_credit_drawn"], 1500)
        self.assertAlmostEqual(a.vars["currentMoney"], 11.5)
        # Cap limit extends from 3% (3000) to 4.5% (4500)
        f.run("read_cap_limit", a)
        self.assertEqual(a.vars["cwic_vc_cap_limit"], 4500)
        # Quarterly 2% interest (30 thousandths = 0.030 units)
        before = a.vars["currentMoney"]
        f.run("service_credit", a)
        self.assertAlmostEqual(a.vars["currentMoney"], before - 0.030)
        # Repay one tranche (500 thousandths = 0.500 units)
        before = a.vars["currentMoney"]
        f.run("click_credit_repay", a)
        self.assertEqual(a.vars["cwic_vc_credit_drawn"], 1000)
        self.assertAlmostEqual(a.vars["currentMoney"], before - 0.500)
        # Dot-Com crash margin call when cash cannot cover quarterly interest
        a.vars["currentMoney"] = 0.0
        a.vars["cwic_vc_carry"] = 0.0
        f.st.gflags.add("cwic_vc_dotcom_crash_active")
        f.run("service_credit", a)
        self.assertIn("cwic_vc.84", f.events)

    def test_phase3_secondary_auction_transfer_and_expiry(self):
        f, a, b = self.fx, self.a, self.b
        f.st.gvars["cwic_vc_schema"] = 3
        f.run("phase3_init")
        f.offer(uid=201, stage=3, q=3)
        self.assertEqual(f.buy(a), 1)
        a.arrays["cwic_vc_pos_mark"][0] = 200
        a.vars["cwic_vc_board_uid"] = 201
        f.run("screen_refresh", a)
        f.run("click_list_sec", a)
        self.assertEqual(a.arrays["cwic_vc_pos_pending"], [11])
        self.assertEqual(len(f.st.arrays["cwic_vc_sec_uid"]), 1)
        self.assertAlmostEqual(f.st.arrays["cwic_vc_sec_price"][0], 170)
        # Seller cannot buy own lot, and quarterly pulse keeps frozen lot intact
        self.assertEqual(a.vars["cwic_vc_ui_sec_avail"], 0)
        f.quarter(100)
        self.assertEqual(a.arrays["cwic_vc_pos_pending"], [11])
        # Country B acquires lot at 85% of mark (170 thousandths = 0.170 units)
        f.run("screen_refresh", b)
        self.assertEqual(b.vars["cwic_vc_ui_sec_avail"], 1)
        seller_cash = a.vars["currentMoney"]
        buyer_cash = b.vars["currentMoney"]
        f.run("click_buy_sec", b)
        self.assertEqual(len(f.st.arrays["cwic_vc_sec_uid"]), 0)
        self.assertEqual(a.arrays["cwic_vc_pos_uid"], [])
        self.assertEqual(b.arrays["cwic_vc_pos_uid"], [201])
        self.assertEqual(b.arrays["cwic_vc_pos_stage"], [3])
        self.assertEqual(b.arrays["cwic_vc_pos_pending"], [0])
        self.assertAlmostEqual(b.vars["currentMoney"], buyer_cash - 0.170)
        self.assertAlmostEqual(a.vars["currentMoney"], seller_cash + 0.170)
        self.assertEqual(a.arrays["cwic_vc_record_reason"], [4])
        # Unsold lot auto-settles at 70% distress floor after 2 quarters
        f.offer(uid=202, stage=4, q=3)
        self.assertEqual(f.buy(a, slot=1), 1)
        a.arrays["cwic_vc_pos_mark"][0] = 100
        a.vars["cwic_vc_board_uid"] = 202
        f.run("screen_refresh", a)
        f.run("click_list_sec", a)
        seller_cash = a.vars["currentMoney"]
        f.st.gvars["cwic_stock_week"] += 27
        f.run("expire_secondary_pool")
        self.assertEqual(len(f.st.arrays["cwic_vc_sec_uid"]), 0)
        self.assertEqual(a.arrays["cwic_vc_pos_uid"], [])
        self.assertAlmostEqual(a.vars["currentMoney"], seller_cash + 0.070)

    def test_phase3_national_champion_three_tiers(self):
        f, a = self.fx, self.a
        f.run("check_champion_spinoff", a)
        self.assertEqual(f.ideas["USA"], {"cwic_vc_champ_cluster"})
        f.run("check_champion_spinoff", a)
        f.run("check_champion_spinoff", a)
        self.assertEqual(f.ideas["USA"], {"cwic_vc_champ_engine"})
        for _ in range(3):
            f.run("check_champion_spinoff", a)
        self.assertEqual(f.ideas["USA"], {"cwic_vc_champ_hegemon"})

    def test_phase3_soviet_linex_cocom_and_jv_bridge(self):
        f = Fixture(("SOV", "USA"))
        sov = f.people[0]
        sov.vars["economic_x_axis"] = 2
        sov.vars["economic_y_axis"] = 2
        sov.vars["currentMoney"] = 10.0
        sov.vars["pp"] = 200.0
        f.st.gvars["cwic_vc_schema"] = 3
        f.run("phase3_init")
        self.assertTrue(f.all([("cwic_vc_is_command_economy", "=", "yes")], sov))
        self.assertFalse(f.all([("cwic_vc_economy_eligible", "=", "yes")], sov))
        # First Line X op at low COCOM: -0.25 cash, -35 PP, +12 COCOM
        sov.vars["cwic_vc_lx_heat"] = 12
        f.run("run_linex_op", sov)
        self.assertAlmostEqual(sov.vars["currentMoney"], 9.75)
        self.assertAlmostEqual(sov.vars["pp"], 165.0)
        self.assertEqual(f.st.gvars["cwic_vc_cocom_heat"], 12)
        self.assertIn("cwic_vc_linex_network", f.ideas["SOV"])
        # Under COCOM >= 45: cost doubles (-0.50 cash, -50 PP)
        f.st.gvars["cwic_vc_cocom_heat"] = 50
        sov.vars["cwic_vc_lx_heat"] = 15
        f.run("run_linex_op", sov)
        self.assertAlmostEqual(sov.vars["currentMoney"], 9.25)
        self.assertAlmostEqual(sov.vars["pp"], 115.0)
        self.assertEqual(f.st.gvars["cwic_vc_cocom_heat"], 65)
        # Idle quarter decays COCOM by -3
        f.st.gflags.discard("cwic_vc_linex_active_q")
        f.run("phase3_quarter")
        self.assertEqual(f.st.gvars["cwic_vc_cocom_heat"], 62)
        # Reformist Joint-Venture Bridge unlocks commercial VC syndication
        sov.flags.add("cwic_vc_joint_venture_bridge")
        self.assertTrue(f.all([("cwic_vc_economy_eligible", "=", "yes")], sov))
        f.offer(uid=201)
        self.assertEqual(f.buy(sov), 1)

    def test_cash_held_for_trade_bills_buys_no_stake_and_follows_no_round(self):
        f, a = self.fx, self.a
        f.offer(uid=201)
        cash = a.vars["currentMoney"]
        a.vars["trade_held"] = cash                     # the whole treasury is set aside for trade bills
        self.assertEqual(f.buy(a), 2, "cash short, though the treasury holds a hundred units")
        self.assertEqual(a.vars["currentMoney"], cash)
        self.assertEqual(a.arrays.get("cwic_vc_pos_uid", []), [])
        a.vars["trade_held"] = 0
        self.assertEqual(f.buy(a), 1)
        paid = cash - a.vars["currentMoney"]
        self.assertGreater(paid, 0)
        a.arrays["cwic_vc_pos_followon"][0] = 1
        a.vars.update(cwic_vc_idx=0, cwic_vc_board_uid=201, trade_held=a.vars["currentMoney"])
        cash = a.vars["currentMoney"]
        f.run("execute_follow_on", a)
        self.assertEqual(a.vars["cwic_vc_last_result"], 2)
        self.assertEqual(a.vars["currentMoney"], cash)
        self.assertEqual(a.arrays["cwic_vc_pos_followon"], [1])

    def test_a_debt_is_repaid_from_free_cash_only(self):
        f, a = self.fx, self.a
        # Sums this fixture's floating point holds exactly; the game's own arithmetic is fixed point.
        a.vars.update(cwic_vc_credit_drawn=400, currentMoney=10, trade_held=9.875)
        f.run("repay_credit", a)
        self.assertAlmostEqual(a.vars["currentMoney"], 9.875, msg="an eighth of a unit was free: 125 thousandths")
        self.assertAlmostEqual(a.vars["cwic_vc_credit_drawn"], 275)
        f.run("repay_credit", a)
        self.assertAlmostEqual(a.vars["currentMoney"], 9.875, msg="nothing is free now")
        self.assertAlmostEqual(a.vars["cwic_vc_credit_drawn"], 275)

    def test_a_soviet_operation_is_charged_to_free_cash_and_the_rest_is_owed(self):
        f = Fixture(("SOV", "USA"))
        sov = f.people[0]
        sov.vars.update(economic_x_axis=2, economic_y_axis=2, currentMoney=10.0, pp=200.0, trade_held=9.875, cwic_vc_lx_heat=12)
        f.st.gvars["cwic_vc_schema"] = 3
        f.run("phase3_init")
        f.run("run_linex_op", sov)                      # 0.25 units; an eighth is free
        self.assertAlmostEqual(sov.vars["currentMoney"], 9.875, msg="the held cash is not spent")
        self.assertAlmostEqual(sov.vars["cwic_fin_owed"], 0.125)
        self.assertAlmostEqual(sov.vars["pp"], 165.0)
        self.assertEqual(f.st.gvars["cwic_vc_cocom_heat"], 12, "the operation itself went ahead")
        sov.vars["trade_held"] = 0
        f.execute(EFFECTS["cwic_fin_collect"], sov)     # the next day
        self.assertAlmostEqual(sov.vars["currentMoney"], 9.75)
        self.assertAlmostEqual(sov.vars["cwic_fin_owed"], 0)

    def test_the_old_decisions_test_free_cash_and_charge_it(self):
        for name, conditions, charges in (("CWIC_Venture_Capital_Decisions.txt", 2, 2), ("CWIC_Venture_Capital_Soviet_Decisions.txt", 18, 6)):
            text = (MOD / "common" / "decisions" / name).read_text(encoding="utf-8-sig")
            self.assertEqual(len(re.findall(r"custom_trigger_tooltip = \{ tooltip = CWIC_fin_tt_can_spend set_temp_variable = "
                                            r"\{ cwic_fin_cost = [\d.]+ \} cwic_fin_can_spend = yes \}", text)), conditions, name)
            pairs = re.findall(r"set_temp_variable = \{ cwic_fin_cost = ([\d.]+) \}\s+cwic_fin_charge = yes", text)
            self.assertEqual(len(pairs), charges, name)
            self.assertNotIn("cwic_change_money", text, name)
            # A decision that charges a sum offers itself only when free cash covers that sum.
            for block in re.split(r"\n\t(?=CWIC_vc_\w+ = \{)", text)[1:]:
                charged = re.findall(r"set_temp_variable = \{ cwic_fin_cost = ([\d.]+) \}\s+cwic_fin_charge = yes", block)
                if charged:
                    asked = re.findall(r"set_temp_variable = \{ cwic_fin_cost = ([\d.]+) \} cwic_fin_can_spend = yes", block)
                    self.assertEqual(asked, charged, block[:40])

    def test_a_dilemma_answer_that_costs_money_needs_it_free(self):
        f, a = self.fx, self.a
        option = lambda cost: [("set_temp_variable", "=", [("cwic_fin_free", "=", [("value", "=", "currentMoney"), ("subtract", "=", "cwic_fin_held")])]),
                               ("NOT", "=", [("check_variable", "=", [("cwic_fin_free", "<", cost)])])]
        a.vars.update(currentMoney=1, cwic_fin_held=0.875)      # an eighth of a unit is free
        self.assertFalse(f.all(option("0.15"), a))
        self.assertTrue(f.all(option("0.10"), a))
        events = (MOD / "events" / "CWIC_Venture_Capital_Events.txt").read_text(encoding="utf-8-sig")
        for cost in ("0.15", "0.10"):
            self.assertEqual(events.count("set_temp_variable = { cwic_fin_free = { value = currentMoney subtract = cwic_fin_held } } "
                                          "NOT = { check_variable = { cwic_fin_free < " + cost + " } }"), 1)
        # The answer itself, on a stake that has a dilemma open: with the cash held nothing is paid and nothing
        # is done; with it free the same answer is taken.
        f.offer(uid=201)
        self.assertEqual(f.buy(a), 1)
        a.vars.update(currentMoney=1, trade_held=0.875, cwic_vc_dil_uid=201, cwic_vc_dil_id=201, cwic_vc_dil_idx=0,
                      cwic_vc_dil_week=f.st.gvars["cwic_vc_last_quarter"])
        self.assertTrue(f.all([("cwic_vc_dilemma_valid", "=", "yes")], a))
        f.execute(EFFECTS["cwic_vc_dil_patent_fight"], a)
        self.assertEqual(a.vars["currentMoney"], 1)
        self.assertEqual(a.vars["cwic_vc_dil_uid"], 201, "the answer was not taken")
        a.vars["trade_held"] = 0.5
        f.execute(EFFECTS["cwic_vc_dil_patent_fight"], a)
        self.assertAlmostEqual(a.vars["currentMoney"], 0.85)
        self.assertEqual(a.vars["cwic_vc_dil_uid"], 0, "with the cash free the same answer is taken")

    def _stake_for_exit(self, year, fund_year):
        f, a = self.fx, self.a
        f.st.gvars["year"] = year
        a.vars["cwic_vc_fund_year"] = fund_year
        f.offer()
        self.assertEqual(f.buy(a), 1)
        a.arrays["cwic_vc_pos_offer"][0] = 2000
        a.arrays["cwic_vc_pos_cost"][0] = 1000
        a.arrays["cwic_vc_pos_pending"][0] = 3
        a.vars.update(cwic_vc_pi=0, cwic_vc_choice=0, cwic_vc_carry=0)
        return a.vars["currentMoney"]

    def test_a_1999_exit_pays_the_vintage_factor_and_a_1979_exit_does_not(self):
        f, a = self.fx, self.a
        before = self._stake_for_exit(1999, 1999)
        self.assertEqual(a.arrays["cwic_vc_pos_raised"], [1999])
        f.run("settle_cash", a)
        self.assertAlmostEqual(a.vars["cwic_vc_player_vintage"], 0.75592)
        self.assertAlmostEqual(a.vars["currentMoney"], before + 1.511)
        self.assertAlmostEqual(a.vars["cwic_vc_last_exit_mult"], 1.51184)
        self.assertAlmostEqual(a.arrays["cwic_vc_record_mult"][0], 1.51184)

        f2 = Fixture()
        self.fx, self.a = f2, f2.people[0]
        before = self._stake_for_exit(1979, 1979)
        a = self.a
        self.assertEqual(a.arrays["cwic_vc_pos_raised"], [1979])
        f2.run("settle_cash", a)
        self.assertEqual(a.vars["cwic_vc_player_vintage"], 0)
        self.assertAlmostEqual(a.vars["currentMoney"], before + 2.0)
        self.assertAlmostEqual(a.vars["cwic_vc_last_exit_mult"], 2.0)
        self.fx, self.a = f, f.people[0]

    def test_a_write_off_of_a_1999_stake_credits_nothing(self):
        f, a = self.fx, self.a
        f.st.gvars["year"] = 1999
        a.vars["cwic_vc_fund_year"] = 1999
        f.offer()
        self.assertEqual(f.buy(a), 1)
        self.assertEqual(a.arrays["cwic_vc_pos_raised"], [1999])
        for name in ("cwic_vc_reg_roll", "cwic_vc_reg_age", "cwic_vc_reg_stage", "cwic_vc_reg_quality",
                     "cwic_vc_reg_tag", "cwic_vc_reg_bubble"):
            f.st.arrays[name] = [0]
        f.st.arrays["cwic_vc_reg_out"] = [1]
        a.vars["cwic_vc_pi"] = 0
        money = a.vars["currentMoney"]
        cost = a.arrays["cwic_vc_pos_cost"][0]
        f.run("apply_company", a)
        self.assertEqual(a.vars["currentMoney"], money)
        self.assertEqual(a.vars["cwic_vc_last_result"], 20)
        self.assertEqual(a.arrays["cwic_vc_pos_uid"], [])
        self.assertAlmostEqual(a.vars["cwic_vc_realised_total"], -cost)

    def test_a_vehicle_stake_is_not_scaled_in_the_player_settlement(self):
        f, a = self.fx, self.a
        saved = EFFECTS["cwic_fv_close_stake"], EFFECTS["cwic_fv_sync"]
        EFFECTS["cwic_fv_close_stake"] = [("set_variable", "=", [("cwic_fv_seen_payout", "=", "cwic_vc_payout_th")])]
        EFFECTS["cwic_fv_sync"] = []
        try:
            f.offer()
            a.vars.update(cwic_vc_via=3, cwic_vc_fund_year=1999, cwic_vc_slot=0, cwic_vc_fund_cost=1000)
            f.run("enter_fund_stake", a)
            self.assertEqual(a.arrays["cwic_vc_pos_fund"], [3])
            self.assertEqual(a.arrays["cwic_vc_pos_raised"], [0])
            a.arrays["cwic_vc_pos_raised"][0] = 1999
            a.arrays["cwic_vc_pos_offer"][0] = 2000
            a.arrays["cwic_vc_pos_pending"][0] = 3
            a.vars.update(cwic_vc_pi=0, cwic_vc_choice=0, cwic_vc_carry=0)
            money = a.vars["currentMoney"]
            f.run("settle_cash", a)
            self.assertEqual(a.vars["currentMoney"], money)
            self.assertAlmostEqual(a.vars["cwic_fv_seen_payout"], 2000)
        finally:
            EFFECTS["cwic_fv_close_stake"], EFFECTS["cwic_fv_sync"] = saved

    def test_new_companies_stop_in_the_sixth_year_and_a_vehicle_stake_stores_no_raise_year(self):
        f, a = self.fx, self.a
        a.vars["cwic_vc_fund_year"] = 1979
        f.st.gvars["year"] = 1984
        f.offer()
        self.assertEqual(f.buy(a), 28)
        self.assertEqual(a.arrays.get("cwic_vc_pos_uid", []), [])
        f.st.gvars["year"] = 1983
        self.assertEqual(f.buy(a), 1)
        self.assertEqual(a.arrays["cwic_vc_pos_raised"], [1979])

    def test_the_fund_clock_raises_harvests_and_extends_one_country(self):
        f, a, b = self.fx, self.a, self.b
        a.vars["grossdomesticproduct"] = 100000
        f.st.gvars.update(cwic_vc_era=3, year=1978)
        f.run("fund_clock")
        self.assertEqual(a.vars.get("cwic_vc_fund_year", 0), 0)
        self.assertEqual(b.vars.get("cwic_vc_fund_year", 0), 0)

        f.st.gvars.update(cwic_vc_era=4, year=1979)
        f.run("fund_clock")
        self.assertEqual(a.vars["cwic_vc_fund_year"], 1979)
        self.assertEqual(a.vars["cwic_vc_fund_extra"], 0)
        self.assertEqual(a.vars["cwic_vc_fund_open_until"], 1983)
        self.assertEqual(a.vars["cwic_vc_fund_life_until"], 1988)
        self.assertEqual(a.vars["cwic_vc_fund_factor"], 0)
        self.assertEqual(b.vars["cwic_vc_fund_year"], 1979)

        f.offer()
        self.assertEqual(f.buy(a), 1)
        self.assertEqual(a.arrays["cwic_vc_pos_raised"], [1979])

        f.st.gvars["year"] = 1988
        f.run("fund_clock")
        self.assertEqual(a.vars["cwic_vc_fund_year"], 1979)
        a.arrays["cwic_vc_pos_followon"][0] = 1
        a.vars["cwic_vc_pidx"] = 0
        f.run("execute_follow_on", a)
        self.assertEqual(a.vars["cwic_vc_last_result"], 9)

        f.ai.add("ENG")
        f.run("extend_fund", b)
        self.assertEqual(b.vars["cwic_vc_fund_extra"], 0)
        f.ai.discard("ENG")
        f.run("extend_fund", a)
        self.assertEqual(a.vars["cwic_vc_fund_extra"], 1)
        self.assertEqual(a.vars["cwic_vc_fund_life_until"], 1989)
        self.assertEqual(a.vars["cwic_vc_fund_open_until"], 1983)
        f.offer(202)
        self.assertEqual(f.buy(a, slot=1), 28)
        self.assertEqual(len(a.arrays["cwic_vc_pos_uid"]), 1)

        f.st.gvars["year"] = 1989
        a.arrays["cwic_vc_pos_followon"][0] = 1
        f.run("execute_follow_on", a)
        self.assertEqual(a.vars["cwic_vc_last_result"], 9)
        self.assertEqual(f.buy(a, slot=1), 28)
        f.run("fund_clock")
        self.assertEqual(a.vars["cwic_vc_fund_year"], 1979)
        self.assertEqual(a.vars["cwic_vc_fund_extra"], 1)
        self.assertEqual(b.vars["cwic_vc_fund_year"], 1989)
        self.assertEqual(b.vars["cwic_vc_fund_extra"], 0)
        self.assertAlmostEqual(b.vars["cwic_vc_fund_factor"], 0.67565)

        f.st.gvars["year"] = 1990
        f.run("fund_clock")
        self.assertEqual(a.vars["cwic_vc_fund_year"], 1990)
        self.assertEqual(a.vars["cwic_vc_fund_extra"], 0)
        a.arrays["cwic_vc_pos_followon"][0] = 1
        f.run("execute_follow_on", a)
        self.assertEqual(a.vars["cwic_vc_last_result"], 29)

    def test_a_follow_on_in_the_eleventh_year_is_refused_before_the_next_fund(self):
        f, a = self.fx, self.a
        a.vars.update(cwic_vc_fund_year=1979, cwic_vc_fund_extra=0, grossdomesticproduct=100000)
        f.st.gvars["year"] = 1979
        f.offer()
        self.assertEqual(f.buy(a), 1)
        f.st.gvars["year"] = 1989
        a.arrays["cwic_vc_pos_followon"][0] = 1
        a.vars["cwic_vc_pidx"] = 0
        f.run("execute_follow_on", a)
        self.assertEqual(a.vars["cwic_vc_last_result"], 29)
        self.assertEqual(a.arrays["cwic_vc_pos_followon"], [1])


if __name__ == "__main__":
    unittest.main()
