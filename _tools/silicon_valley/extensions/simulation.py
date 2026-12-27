"""The board's interpreter with a House and a Senate, for the tests of people, firms, Congress and the president."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import script_sim as sim  # noqa: E402


class Campaign(sim.Board):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The size of the House and the shares of its factions, which the country's own history files set in the game.
        self.vars.update(US_HOUSE_SIZE=435, moderate_dem=22, progressive_dem=7, dixiecrat_dem=16,
                         liberal_gop=10, moderate_gop=21, conservative_gop=20)

    def run_effect(self, name):
        self.run(self.effects[name], {})
