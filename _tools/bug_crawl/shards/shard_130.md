# shard_130

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/dynamic_modifiers/wuw_dynamic_modifiers.txt` lines 1-1693
- `common/equipment_groups/mio_equipment_groups.txt` lines 1-343
- `common/factions/goals/CWIC_cold_war_faction_goals.txt` lines 1-162
- `common/factions/goals/faction_goals_long_term.txt` lines 1-334
- `common/factions/goals/faction_goals_medium_term.txt` lines 1-777
- `common/factions/goals/faction_goals_short_term.txt` lines 1-854
- `common/factions/goals/faction_manifests.txt` lines 1-1259
- `common/factions/icons/pool.txt` lines 1-24
- `common/factions/member_upgrades/member_groups/member_upgrade_groups.txt` lines 1-17
- `common/factions/member_upgrades/member_upgrades.txt` lines 1-16
- `common/factions/rules/call_to_war_rules.txt` lines 1-81
- `common/factions/rules/change_leader_rules.txt` lines 1-137
- `common/factions/rules/dismissal_rules.txt` lines 1-78
- `common/factions/rules/faction_set_goal_rules.txt` lines 1-6
- `common/factions/rules/goverment_in_exile_rules.txt` lines 1-19
- `common/factions/rules/groups/rule_groups.txt` lines 1-219
- `common/factions/rules/joining_rules.txt` lines 1-390
- `common/factions/rules/manpower_contribution_rule.txt` lines 1-48
- `common/factions/rules/peace_rules.txt` lines 1-94
- `common/factions/rules/war_declaration_rules.txt` lines 1-157
- `common/factions/templates/CPB_Arakan_State_Alliance.txt` lines 1-30
- `common/factions/templates/FRE_French_Indochina.txt` lines 1-27
- `common/factions/templates/KAY_Karen_National_Union.txt` lines 1-32
- `common/factions/templates/KPA_Peoples_Liberation_Front.txt` lines 1-25
- `common/factions/templates/SAU_Peninsula_Shield_Force.txt` lines 1-25
- `common/factions/templates/SOV_Cominform_Warsaw_Pact.txt` lines 1-49
- `common/factions/templates/USA_North_Atlantic_Treaty_Organization.txt` lines 1-20
- `common/factions/templates/VIE_State_of_Vietnam.txt` lines 1-29
- `common/factions/templates/VIN_Viet_Minh.txt` lines 1-30
- `common/factions/templates/generic_factions.txt` lines 1-54
- `common/focus_inlay_windows/SOV_Molotov_presidium_inlay_window.txt` lines 1-61
- `common/focus_inlay_windows/SOV_Stalin_presidium_inlay_window.txt` lines 1-1544

## Phase 1 findings touching these files

- [global flags checked but never set] `COG_uprising_happened_flag` checked at `common/dynamic_modifiers/wuw_dynamic_modifiers.txt:1547`, `common/dynamic_modifiers/wuw_dynamic_modifiers.txt:1568`
- [country flags checked but never set] `coalition_settlement_enabled` checked at `common/factions/goals/faction_goals_long_term.txt:261`
- [country flags checked but never set] `SOV_Rejected_Percentage_Agreements` checked at `common/factions/goals/faction_goals_short_term.txt:231`
- [Unknown `key = yes/no` (undefined scripted effect/trigger or silently ignored typo)] `GFX_SOV_pres_blank = yes/no` at `common/focus_inlay_windows/SOV_Molotov_presidium_inlay_window.txt:12`, `common/focus_inlay_windows/SOV_Molotov_presidium_inlay_window.txt:16`, `common/focus_inlay_windows/SOV_Molotov_presidium_inlay_window.txt:20` (+10 more)
- [Unknown `key = yes/no` (undefined scripted effect/trigger or silently ignored typo)] `GFX_Vyacheslav_Molotov_60s = yes/no` at `common/focus_inlay_windows/SOV_Molotov_presidium_inlay_window.txt:8`
- [Unknown `key = yes/no` (undefined scripted effect/trigger or silently ignored typo)] `GFX_leader_unknown = yes/no` at `common/focus_inlay_windows/SOV_Stalin_presidium_inlay_window.txt:68`, `common/focus_inlay_windows/SOV_Stalin_presidium_inlay_window.txt:100`, `common/focus_inlay_windows/SOV_Stalin_presidium_inlay_window.txt:132` (+44 more)
