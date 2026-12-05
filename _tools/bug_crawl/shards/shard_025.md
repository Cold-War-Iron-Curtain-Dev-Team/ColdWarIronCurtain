# shard_025

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_effects/SOV_spirit_slots.txt` lines 1-3993
- `common/scripted_effects/SOV_spirit_slots_goals.txt` lines 1-126
- `common/scripted_effects/Space_Equipment_Effects.txt` lines 1-432
- `common/scripted_effects/StartingPoliciesBogosort.txt` lines 1-266
- `common/scripted_effects/StartupMoney.txt` lines 1-926
- `common/scripted_effects/TUR_scripted_effects.txt` lines 1-12
- `common/scripted_effects/Tibetan_Region_Effects.txt` lines 1-219
- `common/scripted_effects/UN_Scripted_Effects.txt` lines 1-699
- `common/scripted_effects/UN_Voting.txt` lines 1-558
- `common/scripted_effects/UN_historical_schedule.txt` lines 1-1459
- `common/scripted_effects/UN_vote_effects.txt` lines 1-150
- `common/scripted_effects/USA_1980s_scripted_effects.txt` lines 1-414
- `common/scripted_effects/USA_Electoral_Scripted_Effects_WIP.txt` lines 1-109
- `common/scripted_effects/USA_Indochina_Effects.txt` lines 1-215

## Phase 1 findings touching these files

- [country flags checked but never set] `PR_Nautralist` checked at `common/on_actions/on_startup_defines.txt:2904`, `common/scripted_effects/StartingPoliciesBogosort.txt:255`
- [country flags set but never checked] `fiscal_policies_set` set at `common/scripted_effects/StartingPoliciesBogosort.txt:100`
- [Events fired but undefined] `UN_RESOLUTION.50` fired at `common/scripted_effects/UN_Scripted_Effects.txt:528`
- [country flags set but never checked] `UN_Indonesia_Observers` set at `common/scripted_effects/UN_Scripted_Effects.txt:615`, `common/scripted_effects/UN_Scripted_Effects.txt:622`, `common/scripted_effects/UN_Scripted_Effects.txt:628`
- [country flags set but never checked] `UN_Kashmir_Commission_Expanded` set at `common/scripted_effects/UN_Scripted_Effects.txt:600`
- [country flags set but never checked] `UN_Palestine_Armistice_Observed` set at `common/scripted_effects/UN_Scripted_Effects.txt:560`, `common/scripted_effects/UN_Scripted_Effects.txt:567`, `common/scripted_effects/UN_Scripted_Effects.txt:573` (+3 more)
- [country flags set but never checked] `UN_Peacekeepers_Enabled` set at `common/scripted_effects/UN_Scripted_Effects.txt:425`
- [country flags checked but never set] `Anti_Apartheid_FP` checked at `common/scripted_effects/UN_Voting.txt:45`
