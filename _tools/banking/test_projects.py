"""Exercise CWIC project scripts with shared temporary values and scoped country/state fixtures."""
import copy
import re
import unittest

from test_banking import BankCountry, MOD, ONE, br, get, load_blocks, parse

COMMON = MOD / "common"
ECON = COMMON / "scripted_effects"
JRD = load_blocks(ECON / "JAP_resource_development.txt")
ECON_EFFECTS = dict((k, v) for k, _, v in parse((ECON / "IC_Economic_Scripted_Effects.txt").read_text(encoding="utf-8-sig")))
ECON_TRIGGERS = load_blocks(COMMON / "scripted_triggers/IC_Economic_System_Triggers.txt")
DEVELOP = load_blocks(ECON / "CWIC_state_development.txt")


class Japan(BankCountry):
    """Provide the four firm selections read by the original Japanese quote."""
    def value(self, token):
        if token.startswith("jrd_join"):
            return ONE if int(token[8]) <= self.partners else 0
        if token.startswith("jrd_bonus") and "^" in token:
            return 2 * ONE
        return super().value(token)


class QuoteTests(unittest.TestCase):
    def test_all_japanese_projects_against_original_formula(self):
        src = (COMMON / "decisions/JAP_decisions.txt").read_text(encoding="utf-8-sig")
        rows = re.findall(r"JRD_plan_(\d+) = \{.*?jrd_id = (\d+) \}.*?jrd_base = (\d+) \}.*?"
                          r"jrd_budget = (\d+) \}.*?jrd_term = (\d+) \}.*?jrd_total_(\w+) = jrd_delivered", src, re.S)
        self.assertEqual(len(rows), 30)
        self.assertEqual(len({row[0] for row in rows}), 30)
        c = Japan(tag="JAP", economy=False)
        for site, idx, units, budget, base, resource in rows:
            for n in range(5):
                for score in (-10, -5, 0, 5):
                    with self.subTest(state=site, partners=n, host=score):
                        c.partners = n
                        c.saved.update(jrd_id=int(idx)*ONE, jrd_base=int(units)*ONE, jrd_budget=int(budget)*ONE,
                                       jrd_term=int(base)*ONE, jrd_host=score*ONE)
                        c.execute(JRD["jrd_quote"])
                        private = int(budget)*ONE*n//5
                        public = int(budget)*ONE - private
                        expected = dict(count=n*ONE, bonus=2*n*ONE, private_pct=n*20*ONE,
                                        public_pct=(100-20*n)*ONE, public=public, private=private, loan=public//1000,
                                        days=(int(base)+45*n)*ONE, chance=(55+8*n+score)*ONE,
                                        output=int(units)*ONE*(100+2*n)//100)
                        for key, val in expected.items():
                            self.assertEqual(c.value("jrd_"+key), val, key)
        self.assertNotIn("global.cwic_bank_schema", c.saved)


class Scope(BankCountry):
    """Only scope transitions, map facts, notifications and the random source are simulated."""
    def __init__(self, world, idx):
        super().__init__()
        self.world = world
        self.idx = idx
        self.prev = None
        self.live = True
        self.opinion = 0
        self.wars = set()
        self.embargo = set()
        self.resources = set()
        self.notifications = []
        self.owner = self.controller = None
        self.roll = 0
        world[idx] = self

    def value(self, token):
        if token in ("THIS", "THIS.id"):
            return self.idx * ONE
        if token == "PREV":
            return self.prev.idx * ONE
        if token.startswith("PREV."):
            return self.prev.value("THIS.id" if token == "PREV.id" else token[5:])
        if token == "random":
            return self.roll
        return super().value(token)

    def enter(self, key, body, trigger=False):
        if key.startswith("var:"):
            target = self.world.get(self.value(key[4:]) // ONE)
        elif key == "random_other_country":
            target = self.world[2]
        elif key == "random_owned_state":
            target = self.world[101]
        else:
            target = getattr(self, key)
        if target is None:
            return False
        previous = target.prev
        target.prev = self
        try:
            if trigger:
                return target.limit(body)
            if target.limit(get(body, "limit", [])):
                target.execute([row for row in body if row[0] != "limit"])
        finally:
            target.prev = previous

    def condition(self, key, op, arg):
        if key.startswith("var:"):
            return self.enter(key, arg, True)
        if key in ("cwic_trade_route_allowed", "cwic_can_afford_elective"):
            return self.limit(ECON_TRIGGERS[key]) == (arg == "yes")
        if key == "exists":
            return self.live == (arg == "yes")
        if key == "has_war_with":
            return self.prev.idx in self.wars
        if key == "is_in_array":
            country = self.prev if get(arg, "array").startswith("PREV.") else self
            return self.value(get(arg, "value")) // ONE in country.embargo
        if key == "has_resources_amount":
            return get(arg, "resource") in self.resources
        if key == "has_opinion":
            return self.opinion > int(get(arg, "value"))
        if key == "is_owned_by":
            return self.owner is self.prev
        if key == "is_controlled_by":
            return self.controller is self.prev
        if key == "any_owned_state":
            return self.enter("random_owned_state", arg, True)
        return super().condition(key, op, arg)

    def execute(self, block):
        i = 0
        while i < len(block):
            start = i
            key, _, body = block[i]
            i += 1
            if key.startswith("var:") or key in ("owner", "controller", "random_owned_state", "random_other_country"):
                self.enter(key, body)
            elif key == "random":
                self.execute([row for row in body if row[0] != "chance"])
            elif key == "country_event":
                self.notifications.append(get(body, "id"))
            elif key == "remove_dynamic_modifier":
                self.modifiers.discard(get(body, "modifier"))
            elif key in ("cwic_try_elective_spend", "cwic_post_funded_spend"):
                self.execute(ECON_EFFECTS[key])
            elif key == "cwic_add_development_progress":
                self.execute(DEVELOP[key])
            elif key == "custom_effect_tooltip":
                continue
            else:
                if key == "if":
                    while i < len(block) and block[i][0] in ("else", "else_if"):
                        i += 1
                super().execute(block[start:i])


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.world = {}
        self.a, self.h, self.b, self.site, self.site2 = [Scope(self.world, i) for i in (1, 2, 3, 101, 102)]
        self.site.owner = self.site.controller = self.h
        self.site2.owner = self.site2.controller = self.a
        for country in (self.a, self.h, self.b):
            country.run("cwic_bank_init_country")
            country.saved["currentDebt"] = ONE * 5
        self.day(100)

    def day(self, n):
        scratch = {}
        for item in self.world.values():
            item.saved["global.num_days"] = n * ONE
            item.temp = scratch

    def request(self, sponsor=None, site=101, sector=1, size=1, partners=4, quote=False):
        c = sponsor or self.a
        c.temp.update(cwic_bank_api_state=site*ONE, cwic_bank_api_sector=sector*ONE,
                      cwic_bank_api_size=size*ONE, cwic_bank_api_partners=partners*ONE)
        c.run("cwic_bank_api_quote_project" if quote else "cwic_bank_api_propose_project")
        return c.value("cwic_bank_api_ok")

    def test_quote_is_pure_and_all_sectors_are_gated(self):
        for sector, item in enumerate(("rubber", "oil", "aluminium", "tungsten", "steel", "chromium", "coal"), 1):
            before = [dict(c.saved) for c in self.world.values()]
            if sector > 1:
                self.assertEqual(self.request(sector=sector, quote=True), 0)
                self.site.resources.add(item)
            self.assertEqual(self.request(sector=sector, size=2, partners=1, quote=True), ONE)
            self.assertEqual(self.a.value("cwic_bank_api_public_b"), br.raw("0.12"))
            self.assertEqual(self.a.value("cwic_bank_api_days"), 405 * ONE)
            self.assertEqual([c.saved for c in self.world.values()], before)
        for args in (dict(site=102), dict(size=3), dict(partners=0), dict(partners=5), dict(sector=8)):
            self.assertEqual(self.request(**args), 0)
        self.site.saved["state_development"] = 5 * ONE
        self.assertEqual(self.request(), 0)
        self.site.saved["state_development"] = 2 * ONE
        self.a.flags.add("CWIC_DEFAULTED")
        self.assertEqual(self.request(), 0)
        self.a.flags.remove("CWIC_DEFAULTED")
        self.a.saved["cwic_bank_stress_tier"] = 3 * ONE
        self.assertEqual(self.request(), 0)

    def test_consent_payment_reload_success_and_end(self):
        self.assertEqual(self.request(), ONE)
        self.assertEqual(self.h.notifications, ["cwic_exim.1"])
        self.assertEqual(self.a.value("cwic_pf_valid"), ONE)
        self.assertEqual(self.a.value("cwic_pf_reason"), 0)
        self.assertEqual(self.a.value("currentMoney"), 100 * ONE)
        self.assertEqual(self.request(), 0)
        self.assertEqual(self.request(self.b), 0)
        self.assertEqual(self.request(self.h, 102), ONE)
        self.h.run("cwic_bank_click_incoming")
        self.h.run("cwic_bank_click_accept")
        self.h.run("cwic_bank_click_accept")
        self.assertEqual(self.a.value("cwic_pf_phase"), 2 * ONE)
        self.assertEqual(self.h.value("cwic_pf_phase"), ONE)
        self.assertEqual(self.a.value("currentMoney"), br.raw("99.99"))
        self.assertEqual(self.h.value("currentMoney"), 100 * ONE)
        self.assertEqual(self.a.value("cwic_pf_due"), 460 * ONE)
        self.a.modifiers.add("JRD_supply")
        self.day(459)
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.site.value("development_progress"), 0)
        # Reconstruct from saved data without pending temporary variables.
        self.world = copy.deepcopy(self.world)
        self.a, self.h, self.site = [self.world[i] for i in (1, 2, 101)]
        self.day(460)
        self.a.run("cwic_pf_advance")
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.site.value("development_progress"), 5 * ONE)
        self.assertEqual(self.a.value("cwic_pf_supply_rubber"), ONE)
        self.assertIn("cwic_pf_supply", self.a.modifiers)
        self.day(2285)
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.a.value("cwic_pf_result"), 5 * ONE)
        self.assertEqual(self.a.value("cwic_pf_supply_rubber"), 0)
        self.assertNotIn("cwic_pf_supply", self.a.modifiers)
        self.assertIn("JRD_supply", self.a.modifiers)
        for c in (self.a, self.h):
            self.assertEqual(c.value("currentDebt"), 5 * ONE)
        self.assertEqual(self.site.value("development_progress"), 5 * ONE)

    def test_gui_draft_rechecks_host_and_accepts_only_a_reviewed_offer(self):
        self.a.saved.update(cwic_pf_site=101*ONE)
        self.a.run("cwic_bank_click_projects")
        for effect in ("size", "cycle_sector", "partners"):
            self.a.run("cwic_bank_click_" + effect)
        self.assertEqual(self.a.value("cwic_pf_valid"), 0)
        self.site.resources.add("oil")
        self.a.run("cwic_bank_click_projects")
        self.assertEqual(self.a.value("cwic_pf_cost"), br.raw("0.09"))
        self.site.owner = self.site.controller = self.b
        self.a.run("cwic_bank_click_propose")
        self.assertEqual(self.a.value("cwic_pf_phase"), 0)
        self.assertEqual(self.a.value("cwic_pf_host"), 3*ONE)
        self.a.run("cwic_bank_click_propose")
        self.b.run("cwic_bank_click_accept")
        self.assertEqual(self.a.value("cwic_pf_phase"), ONE)
        self.b.run("cwic_bank_click_incoming")
        self.b.run("cwic_bank_click_accept")
        self.assertEqual(self.a.value("currentMoney"), br.raw("99.91"))
        self.day(550)
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.site.value("development_progress"), 10*ONE)
        self.assertEqual(self.a.value("cwic_pf_supply_oil"), 3*ONE)
        self.b.embargo.add(1)
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.site.value("development_progress"), 10*ONE)
        self.assertNotIn("cwic_pf_supply", self.a.modifiers)

    def test_expiry_decline_and_stale_reply(self):
        self.request()
        self.h.run("cwic_bank_click_incoming")
        self.day(130)
        self.h.run("cwic_bank_click_accept")
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.a.value("cwic_pf_result"), 2 * ONE)
        self.assertEqual(self.request(), ONE)
        self.h.temp.update(cwic_bank_api_sponsor=ONE, cwic_bank_api_id=ONE, cwic_bank_api_accept=ONE)
        self.h.run("cwic_bank_api_answer_project")
        self.assertEqual(self.h.value("cwic_bank_api_ok"), 0)
        self.h.run("cwic_bank_click_incoming")
        self.h.run("cwic_bank_click_decline")
        self.assertEqual(self.a.value("cwic_pf_result"), ONE)
        self.assertEqual(self.a.value("currentMoney"), 100 * ONE)

    def test_ai_proposal_and_acceptance_then_failed_roll(self):
        self.a.ai = self.h.ai = True
        self.a.run("cwic_pf_ai_sponsor")
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.a.value("currentMoney"), br.raw("99.97"))
        self.day(370)
        self.a.roll = br.raw("0.99")
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.a.value("cwic_pf_result"), 4 * ONE)
        self.assertEqual(self.site.value("development_progress"), 0)
        self.a.run("cwic_pf_ai_sponsor")
        self.assertEqual(self.a.value("cwic_pf_phase"), 0)
        self.h.opinion = -30
        self.request()
        self.a.run("cwic_pf_advance")
        self.assertEqual(self.a.value("cwic_pf_result"), ONE)
        self.assertEqual(self.a.value("currentMoney"), br.raw("99.97"))

    def test_failed_funding_and_route_loss(self):
        self.assertEqual(self.request(), ONE)
        self.a.saved["currentMoney"] = br.raw("0.01")
        self.h.run("cwic_bank_click_incoming")
        self.h.run("cwic_bank_click_accept")
        self.assertEqual(self.a.value("currentMoney"), br.raw("0.01"))
        self.assertEqual(self.a.value("cwic_pf_result"), 3 * ONE)
        self.assertEqual(self.request(), 0)
        for cause in ("owner", "controller", "war", "embargo", "annexation"):
            with self.subTest(cause=cause):
                self.setUp()
                self.request()
                self.h.ai = True
                self.a.run("cwic_pf_advance")
                if cause in ("owner", "controller"):
                    setattr(self.site, cause, self.b)
                elif cause == "war":
                    self.h.wars.add(1)
                elif cause == "embargo":
                    self.a.embargo.add(2)
                else:
                    self.h.live = False
                self.a.run("cwic_pf_advance")
                self.assertEqual(self.a.value("cwic_pf_result"), 3 * ONE)
                self.assertEqual(self.h.value("cwic_pf_from"), 0)
                self.assertEqual(self.a.value("currentMoney"), br.raw("99.99"))

    def test_disabled_debug_and_read_status(self):
        for disabled in (True, False):
            self.a.economy = not disabled
            if not disabled:
                self.a.global_flags.add("cwic_debug_skip_econ")
            before = dict(self.a.saved)
            self.assertEqual(self.request(), 0)
            self.a.run("cwic_bank_api_read_project")
            self.assertEqual(self.a.value("cwic_bank_api_ok"), 0)
            self.assertEqual(before, self.a.saved)


if __name__ == "__main__":
    unittest.main()
