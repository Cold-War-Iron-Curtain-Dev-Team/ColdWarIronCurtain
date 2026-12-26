"""Run generated overlays with Claude's board interpreter, without touching MOD."""
import sys
from functools import lru_cache
from pathlib import Path

import build
import congress
from script import METERS, load, read

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import script_sim as sim  # noqa: E402


@lru_cache(maxsize=None)
def overlay(mode):
    files, changes = build.compose(mode)
    merged = {**files, **changes}
    effects, triggers, events, votes, selectors = {}, {}, {}, {}, {}
    tokens = {}
    if mode != "people":
        merged.update({p: read(p) for p in (
            "common/scripted_effects/USA_congress_vote_effects.txt",
            "common/scripted_triggers/USA_congress_gui_triggers.txt",
            "common/scripted_effects/CWIC_1990s_effects.txt")})
        # Only include the House setup and cleanup helpers used by these votes.
        init = read("common/scripted_effects/Initialization.txt")
        merged["common/scripted_effects/house.txt"] = init[init.index("bipartisan_house_calc = {"):init.index("USA_congress_can_lobby = yes")].rsplit("\n}", 1)[0] + "\n}"
        tokens = {"token:" + k: float(i) for i, k in enumerate(
            (k.strip() for k in merged[congress.TOKENS].splitlines() if k.strip() and not k.startswith("#")), 1)}
    merged["common/scripted_triggers/1980.txt"] = read("common/scripted_triggers/CWIC_1980_campaign.txt")
    merged["common/scripted_triggers/bookmark.txt"] = read("common/scripted_triggers/CWIC_bookmark_bridge_triggers.txt")
    for name, text in merged.items():
        if name.endswith(".yml") or name == congress.TOKENS:
            continue
        for key, _, body in sim.parse(text):
            if name.startswith("common/scripted_effects"):
                effects[key] = body
            elif name.startswith("common/scripted_triggers"):
                triggers[key] = body
            elif key == "country_event":
                events[sim.first(body, "id")] = body
            elif key == "defined_text":
                selectors[sim.first(body, "name")] = sim.every(body, "text")
            elif key == "CONGRESS_US":
                votes.update({k: v for k, _, v in body if isinstance(v, list)})
    return effects, triggers, events, votes, selectors, tokens


class Campaign(sim.Board):
    """Real board scripts plus additional HOI4 primitives used by the Congress fixtures."""
    def __init__(self, start="1949.5.23", mode="both", historical=True, **kwargs):
        self.start, self.mode = sim.as_date(start), mode
        self.historical, self.war = historical, False
        self.active_votes = {}
        super().__init__(start=start, **kwargs)
        self.vars.update(US_HOUSE_SIZE=435, moderate_dem=22, progressive_dem=7, dixiecrat_dem=16,
                         liberal_gop=10, moderate_gop=21, conservative_gop=20)

    def load(self):
        super().load()
        effects, triggers, events, self.votes, self.selectors, self.tokens = overlay(self.mode)
        self.effects.update(effects)
        self.triggers.update(triggers)
        self.events.update(events)

    def run_effect(self, name):
        self.run(self.effects[name], {})

    def select(self, name):
        for text in self.selectors[name]:
            if self.test(sim.first(text, "trigger", []), {}):
                return sim.first(text, "localization_key")
        raise AssertionError("No applicable text for " + name)

    def get(self, name, temps):
        if name.startswith("token:"):
            return self.tokens[name]
        if name == "global.num_days":
            return self.today
        return super().get(name, temps)

    def trigger(self, key, op, value, temps):
        if key == "has_start_date":
            return self.start < sim.as_date(value) if op == "<" else self.start > sim.as_date(value)
        if key == "has_war":
            return self.war == (value == "yes")
        if key == "is_historical_focus_on":
            return self.historical == (value == "yes")
        if key == "has_variable":
            return value in self.vars or value in temps
        if key == "has_decision":
            return value in self.active_votes
        if key == "has_game_rule" and sim.first(value, "rule") == "CWIC_1980_CAMPAIGN":
            return self.rules.get("CWIC_1980_CAMPAIGN", "DEFAULT") == sim.first(value, "option")
        return super().trigger(key, op, value, temps)

    def effect(self, key, value, temps):
        if key == "clear_variable":
            return self.vars.pop(value, None)
        if key == "activate_decision":
            return self.start_vote(value)
        if key == "country_event" and isinstance(value, list) and sim.first(value, "id") in ("parliament.1", "us_congress.100"):
            self.stats[sim.first(value, "id")] += 1
            return
        if key in ("add_ideas", "remove_ideas") and isinstance(value, str):
            return self.ideas.add(value) if key == "add_ideas" else self.ideas.discard(value)
        if key == "add_timed_idea":
            return self.ideas.add(sim.first(value, "idea"))
        # Unrelated vanilla rewards and CWIC policy changes do not participate in a vote.
        if key in ("increase_education_rate", "swap_ideas", "capital_scope", "increase_cpi_policy",
                   "step_towards_market", "step_towards_private", "step_towards_planned"):
            self.stats[key] += 1
            return
        return super().effect(key, value, temps)

    def start_vote(self, token):
        if self.active_votes:
            raise AssertionError("A second bill reached the floor")
        decision = self.votes[token]
        self.active_votes[token] = self.today + int(sim.first(decision, "days_remove"))
        self.run(sim.first(decision, "complete_effect"), {})

    def tick_missions(self):
        super().tick_missions()
        for token, deadline in list(self.active_votes.items()):
            if self.today >= deadline:
                self.end_vote(token)

    def end_vote(self, token):
        self.run(sim.first(self.votes[token], "remove_effect"), {})
        del self.active_votes[token]


if __name__ == "__main__":
    if "--tiers" in sys.argv:
        from industry import TIERS
        game = Campaign()
        print(*METERS, "ms_dom")
        for cutoff in TIERS:
            game.advance(".".join(map(str, sim.next_day(sim.as_date(cutoff)))))
            print(cutoff, tuple(game.vars["USA_sv_" + key] for key in METERS + ("ms_dom",)))
    else:
        for start in ("1949.5.23", "1980.1.1"):
            game = Campaign(start).advance("2005.1.1")
            print(start, "landed", game.vars["USA_sv_landed"], "lost", game.vars["USA_sv_lost"],
                  "firm decisions", [game.vars.get("USA_sv_fork_" + f["key"]) for f in load("forks")])
