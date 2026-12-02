# shard_034

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/on_actions/00_on_actions.txt` lines 1-612
- `common/on_actions/04_mtg_on_actions.txt` lines 1-292
- `common/on_actions/05_lar_on_actions.txt` lines 1-261
- `common/on_actions/10_Yearly_On_Action.txt` lines 1-69
- `common/on_actions/CWIC_1990s_on_actions.txt` lines 1-19
- `common/on_actions/CWIC_Economy_Log_on_actions.txt` lines 1-54
- `common/on_actions/CWIC_Struggle_on_actions.txt` lines 1-645
- `common/on_actions/CWIC_WW3_Campaign_on_actions.txt` lines 1-23
- `common/on_actions/CWIC_bookmark_bridge_on_actions.txt` lines 1-15
- `common/on_actions/CWIC_division_limit_on_actions.txt` lines 1-87
- `common/on_actions/CWIC_economic_cache_compatibility.txt` lines 1-11
- `common/on_actions/CWIC_focus_tree_on_actions.txt` lines 1-24
- `common/on_actions/CWIC_game_rules_on_actions.txt` lines 1-51
- `common/on_actions/CWIC_save_cleanup_on_actions.txt` lines 1-11
- `common/on_actions/CWIC_super_event_news_init.txt` lines 1-10
- `common/on_actions/Colombia_on_actions.txt` lines 1-13
- `common/on_actions/DOM_on_actions.txt` lines 1-41
- `common/on_actions/FRE_CEFEO_on_actions.txt` lines 1-23
- `common/on_actions/IC_Failsafe_on_actions.txt` lines 1-277
- `common/on_actions/IC_Indochina_AFK_Validation_on_actions.txt` lines 1-51
- `common/on_actions/INO_on_actions.txt` lines 1-169
- `common/on_actions/MLA_on_actions.txt` lines 1-43
- `common/on_actions/NATO_on_actions.txt` lines 1-63
- `common/on_actions/RCO_on_actions.txt` lines 1-16
- `common/on_actions/SDI_on_actions.txt` lines 1-274
- `common/on_actions/SOV_Molotov_presidium_on_actions.txt` lines 1-14
- `common/on_actions/SOV_Stalin_presidium_on_actions.txt` lines 1-15
- `common/on_actions/USA_congress_gui_on_actions.txt` lines 1-34
- `common/on_actions/VIE_on_actions.txt` lines 1-205
- `common/on_actions/VIN_Dak_Doa_on_actions.txt` lines 1-8
- `common/on_actions/WW3_on_actions.txt` lines 1-1057
- `common/on_actions/debug_decolon_startup.txt` lines 1-31
- `common/on_actions/influence_on_actions.txt` lines 1-71
- `common/on_actions/on_declare_war.txt` lines 1-164
- `common/on_actions/on_startup.txt` lines 1-1590
- `common/on_actions/on_startup_defines.txt` lines 1-3358
- `common/on_actions/tutorial.txt` lines 1-34
- `common/on_actions/wars_end_on_actions.txt` lines 1-321

## Phase 1 findings touching these files

- [country flags checked but never set] `SDI_suceed` checked at `common/on_actions/00_on_actions.txt:489`
- [global flags checked but never set] `cwic_debug_skip_econ` checked at `common/on_actions/00_on_actions.txt:62`
- [global flags checked but never set] `cwic_debug_skip_education` checked at `common/on_actions/00_on_actions.txt:67`
- [country flags set but never checked] `achievement_listen_carefully_flag` set at `common/on_actions/05_lar_on_actions.txt:247`
- [global flags set but never checked] `kill_me_alive_flag` set at `common/on_actions/05_lar_on_actions.txt:139`
- [unit_leader flags set but never checked] `le_clerc2` set at `common/on_actions/05_lar_on_actions.txt:82`
- [Events fired but undefined] `smk.13` fired at `common/on_actions/INO_on_actions.txt:142`
- [country flags set but never checked] `SOV_FRA_CAPTURED` set at `common/on_actions/WW3_on_actions.txt:273`
- [country flags set but never checked] `SOV_ITA_CAPTURED` set at `common/decisions/debug_decisions.txt:39`, `common/on_actions/WW3_on_actions.txt:215`
- [global flags set but never checked] `cwic_mnc_nat_consts_init` set at `common/on_actions/on_startup.txt:39`
- [country flags checked but never set] `PR_Atheist` checked at `common/on_actions/on_startup_defines.txt:2895`
- [country flags checked but never set] `PR_Irreligious` checked at `common/on_actions/on_startup_defines.txt:2894`
- [country flags checked but never set] `PR_Nautralist` checked at `common/on_actions/on_startup_defines.txt:2904`, `common/scripted_effects/StartingPoliciesBogosort.txt:255`
- [country flags set but never checked] `bonds.25` set at `common/on_actions/on_startup_defines.txt:2862`
- [country flags checked but never set] `CCW_Over` checked at `common/decisions/KMT_China_decisions.txt:583`, `common/on_actions/wars_end_on_actions.txt:259`, `common/on_actions/wars_end_on_actions.txt:277` (+3 more) — set as global flag instead
