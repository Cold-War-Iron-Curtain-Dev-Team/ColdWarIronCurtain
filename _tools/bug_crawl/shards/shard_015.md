# shard_015

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_effects/GetReligionPercentages.txt` lines 1-303
- `common/scripted_effects/IC_Consumer_Goods.txt` lines 1-2108
- `common/scripted_effects/IC_Econ_2024.txt` lines 1-1134
- `common/scripted_effects/IC_Economic_Scripted_Effects.txt` lines 1-2329
- `common/scripted_effects/IC_Economy_Effects.txt` lines 1-813
- `common/scripted_effects/IC_Financial_Scripted_Effects_for_Content.txt` lines 1-307
- `common/scripted_effects/IC_Flag_Building_Effects.txt` lines 1-343
- `common/scripted_effects/IC_Indonesia_Effects.txt` lines 1-1623
- `common/scripted_effects/IC_Industrial_Pulse.txt` lines 1-392
- `common/scripted_effects/IC_Inflation_Effect.txt` lines 1-782
- `common/scripted_effects/IC_Latam_effects.txt` lines 1-207

## Phase 1 findings touching these files

- [Block keys that look like typos of a known effect/trigger] `land_army_expenditure = {…}` at `common/scripted_effects/IC_Econ_2024.txt:269` — did you mean `calc_land_army_expenditure`?
- [country flags checked but never set] `Space_Program_Active` checked at `common/scripted_effects/IC_Econ_2024.txt:611`, `common/scripted_effects/IncomeGenerator.txt:1637`
- [state flags checked but never set] `arid_mountains` checked at `common/scripted_effects/IC_Industrial_Pulse.txt:300`
- [state flags checked but never set] `tundra` checked at `common/scripted_effects/IC_Industrial_Pulse.txt:298`
