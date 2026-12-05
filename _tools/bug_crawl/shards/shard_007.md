# shard_007

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_effects/CWIC_Super_Event_System.txt` lines 1-77
- `common/scripted_effects/CWIC_Tech_Revolution_effects.txt` lines 1-224
- `common/scripted_effects/CWIC_USA_Utah_init_effect.txt` lines 1-858
- `common/scripted_effects/CWIC_Unused_Religion_Effects.txt` lines 1-752
- `common/scripted_effects/CWIC_Utah_1949_initialize_district_arrays.txt` lines 1-411
- `common/scripted_effects/CWIC_WW3_Campaign_effects.txt` lines 1-207
- `common/scripted_effects/CWIC_WW3_Objectives_effects.txt` lines 1-406
- `common/scripted_effects/CWIC_armour_supply_effects.txt` lines 1-6112
- `common/scripted_effects/CWIC_bookmark_bridge_effects.txt` lines 1-53
- `common/scripted_effects/CWIC_chemical_warfare_effects.txt` lines 1-15
- `common/scripted_effects/CWIC_company_compatibility.txt` lines 1-51
- `common/scripted_effects/CWIC_division_limit_effects.txt` lines 1-209
- `common/scripted_effects/CWIC_focus_tree_transitions.txt` lines 1-399
- `common/scripted_effects/CWIC_game_rule_effects.txt` lines 1-82

## Phase 1 findings touching these files

- [character flags set but never checked] `CWIC_DEMOCRAT` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:30`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:51`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:72` (+22 more)
- [character flags set but never checked] `CWIC_REPUBLICAN` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:9`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:91`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:108` (+19 more)
- [character flags set but never checked] `CWIC_UT_1949_CONGRESSIONAL_INCUMBENT` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:7`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:28`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:49` (+1 more)
- [character flags set but never checked] `CWIC_UT_1949_GOVERNOR` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:400`
- [character flags set but never checked] `CWIC_UT_1949_HOUSE_1` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:50`
- [character flags set but never checked] `CWIC_UT_1949_HOUSE_2` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:71`
- [character flags set but never checked] `CWIC_UT_1949_SENATE_CLASS_1` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:8`
- [character flags set but never checked] `CWIC_UT_1949_SENATE_CLASS_3` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:29`
- [character flags set but never checked] `CWIC_UT_POLITICIAN` set at `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:6`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:27`, `common/scripted_effects/CWIC_USA_Utah_init_effect.txt:48` (+44 more)
- [global flags checked but never set] `SOV_Operation_Red_Dusk_Activated` checked at `common/scripted_effects/CWIC_WW3_Campaign_effects.txt:170` — set as country flag instead
- [global flags set but never checked] `European_is_Soviet` set at `common/scripted_effects/CWIC_WW3_Campaign_effects.txt:27`, `common/scripted_effects/CWIC_WW3_Campaign_effects.txt:96` (cleared too)
- [global flags set but never checked] `Full_Soviet_Domination` set at `common/scripted_effects/CWIC_WW3_Campaign_effects.txt:133` (cleared too)
- [global flags set but never checked] `cwic_historical_bridge_1980` set at `common/scripted_effects/CWIC_bookmark_bridge_effects.txt:38`
- [country flags set but never checked] `cwic_facing_chemical_weapons` set at `common/scripted_effects/CWIC_chemical_warfare_effects.txt:6`
- [country flags checked but never set] `cwic_invite_cd_gécamines_mining` checked at `common/scripted_effects/CWIC_company_compatibility.txt:45`
- [global flags checked but never set] `krim_won` checked at `common/scripted_effects/CWIC_focus_tree_transitions.txt:209`, `common/scripted_effects/IC_scripted_effects.txt:14665`
