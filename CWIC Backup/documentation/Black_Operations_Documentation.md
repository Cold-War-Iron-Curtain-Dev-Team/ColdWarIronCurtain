# Black Operations (custom espionage system)

Reference for the special-operations espionage system on `mkultra-dev`, slated for CWIC 0.5:
the Black Operations window, its squads, operations and scripted projects, and the native
Cold War operations that sit beside it. Everything below was read from the scripts on disk;
nothing here has been checked in a running game.

## Overview

A service recruits squads of five operatives, each with a type, a culture-based name, a
portrait and a trait tree. From the Black Operations window it picks a project (a target list
or a scripted campaign), an operation and a squad, and launches the operation into one of up to
three slots. Each slot is a timed mission; its timeout rolls success and detection, applies the
operation's outcome, rolls casualties per operative and shows an intelligence bulletin.
Captured operatives wait for an exchange or disavowal. AI services do not use squads: they
resolve operations headless on a timer.

Services (`CWIC_espionage_has_service_trigger`, `CWIC_Espionage_completion_triggers.txt`): USA,
SOV, PRC; the Warsaw Pact desks DDR, POL, CZE, HUN, ROM, BUL, ALB; the Western desks ENG, FRA,
ISR, WGR, INO, TUR, ITA; and any country with `cwic_esp_service`, granted mid-game by
`CWIC_espionage_grant_service` (called from focuses or decisions).

Scripted projects (`black_ops_project_list` ids):

| Id | Project | Owner, when added | Operation tokens |
|---|---|---|---|
| 100 | generic operations against any country | USA, SOV, PRC, every Pact and Western desk (`on_startup_defines.txt`), granted services | 1-22 |
| 1 | Cuban Regime Change (Bay of Pigs) | USA (`on_startup_defines.txt`) | 100-116 |
| 1000 | Operation Gladio | USA (`on_startup_defines.txt`) | 351-359, 3510-3518 |
| 20000 | CIA Tibetan Program | USA, 1949 start only (`on_startup.txt`) | 20000-20009 |
| 20050 | Operation Valuable (Albania) | USA, 1949 start only | 20050-20054, 20056-20061 |
| 500 | Pacifying Western Ukraine | SOV, 1949 start only | 500-506 |
| 501 | Restoring Order to the Baltics | SOV, 1949 start, if it owns a state that is an FBK core | 510-516 |

Project ids and operation tokens are separate number spaces that overlap: project 1 is Cuba
but token 1 is the generic black-site operation; project 100 is the generic list but token 100
is the first Cuban step; project 501 is the Baltics but token 501 is the second Ukrainian step.

## Game rule

`common/game_rules/CWIC_Espionage_game_rules.txt`, rule `CWIC_ESPIONAGE_MODE`, read through
`CWIC_espionage_enabled_trigger` (`common/scripted_triggers/CWIC_Espionage_rule_triggers.txt`):

| Option | What the code does |
|---|---|
| `DEFAULT` (Enabled) | everything below |
| `CWIC_ESPIONAGE_OFF` | the `on_startup` setup blocks are skipped (synergy options, risk tables, projects, recruit pools, Gladio arrays), the window button is hidden, slot reconcile, upkeep, the AI tick and the WIA pulse (`IC_scripted_effects.txt:39`) do not run, `CWIC_ESPIONAGE_PERSONNEL` is hidden, and `CWIC_espionage_grant_service` grants only the vanilla agency. Native operations are not affected. |

The same file defines `CWIC_espionage_coup_ready_trigger = { always = yes }`, which gates the
Gladio coup token 3518 (`IC_Espionage_effects.txt:6403`).

## How it starts

| Hook | File | What |
|---|---|---|
| `on_startup`, "SPY SETUP" (any start) | `on_startup_defines.txt` from line 1990 | `global.default_risk_level`, `global.default_risk_modifier`, `global.mission_type`, intel regions; projects 100, 1, 1000 and the USA recruit pool; Pact, Western and PRC pools |
| `on_startup`, USA "GLADIO" (any start) | `on_startup_defines.txt` from line 1808 | `GLADIO_MEMBER`, `_POSITION`, `_STAY_BEHIND_STRENGTH`, `_INFILITRATION_STRENGTH`: 15 entries each, LUX at index 9 |
| `on_startup` (any start) | `on_startup.txt` from line 51 | `global.espionage_squad_synergy_options` 1-50 |
| `on_startup`, inside `#1949 Start Date` | `on_startup.txt` lines 954, 1228 | projects 500 / 501 (SOV), 20000 / 20050 (USA) |
| `on_startup`, `on_monthly` | `CWIC_Espionage_lifecycle_on_actions.txt` | `CWIC_espionage_reconcile_operation` for any country with a live slot |
| `on_monthly` | `CWIC_Espionage_completion_on_actions.txt` | `CWIC_espionage_monthly_upkeep` ($2M per squad) and, for AI services, `CWIC_espionage_ai_tick` |
| `ic_pulse` | `IC_scripted_effects.txt:39` | `wia_recovery_effect` (one WIA level per pulse) |

A 1980 start gets the "any start" blocks only; there is no 1980-specific seed.

## Lifecycle of one operation

1. **Squad.** The recruitment list (`country_special_operations_recruitment_list`) rolls names
   with `espionage_recruitment_generation` (`Espionage_Name_Generation.txt`). Five confirmed
   rows (`CWIC_espionage_confirm_recruit`) and `CWIC_espionage_can_create_group_trigger`
   (25 PP, $50M, room under the cap of 2 squads, 3 with more than 2 agency upgrades, 4 with
   more than 5, 5 with more than 8) allow Create Group, which pays
   (`CWIC_espionage_pay_group_creation`) and runs `CWIC_espionage_init_new_squad_state`. A
   replacement costs 5 PP and $2M.
2. **Choice.** Clicking a project row (`black_ops_projects_list_menu_list`) runs
   `CWIC_espionage_reset_project_views`, sets exactly one `show_<project>` variable and calls
   that project's builder, which fills the eight `local_possible_operations*` arrays (display
   id, risk level, mission family, cost in millions, repeatable condition, id token,
   personnel target, target). Generic operations are grouped into seven toggles,
   `CWIC_espionage_add_generic_category` (`CWIC_espionage_toggle_id` 1-7). Project rows are
   always listed; `current_entry_visible_trigger` (`scripted_triggers/IC_Espionage.txt:3027`)
   gates their Details button.
3. **Preview.** `CWIC_espionage_calculate_selected_operation`
   (`CWIC_Espionage_lifecycle_effects.txt`) is the one calculation for preview and launch:
   squad modifiers (`compile_squad_modifiers`, 93 `squad_combined_*` values) by mission family
   (1-26), bonuses clamped to +/-0.30, underfunding and target counter-intelligence
   (`CWIC_espionage_update_counter_intelligence`, 1.5% per target agency upgrade up to 25%),
   operative levels, local network, Gladio blackmail; success and detection kept within 5-95%.
   Costs are stored in millions and converted to billions (`* 0.001`) for `currentMoney`.
4. **Launch.** `launch_operation_effect` (`IC_Espionage_effects.txt`) recomputes, checks
   `CWIC_espionage_launch_ready_trigger` (supported token, a free slot under
   `CWIC_espionage_slot_cap`, five fit operatives, money), pays, snapshots into the
   `slot_one_*` registers and starts a slot mission (`CWIC_espionage_activate_slot_mission`).
   The slot cap is 1, +1 with two squads, +1 with more than 3 agency upgrades.
5. **Closeout.** The mission timeout (`common/decisions/Espionage_System.txt`) runs
   `CWIC_espionage_before_closeout`, `CWIC_espionage_load_slot_<N>`,
   `operation_closeout_effect` (rolls, then `CWIC_espionage_dispatch_operation_outcome`, which
   ends by calling `CWIC_espionage_dispatch_project_outcome` for project tokens),
   `CWIC_espionage_after_action` (status 0 returned, 1 wounded, 2 killed, 3 captured; bulletin)
   and `CWIC_espionage_release_slot_<N>`. An active latch stops a repeated callback from paying
   or awarding twice. `CWIC_esp_abort_slot_1`-`_3` abort without refund.
6. **Captured operatives** go into per-seat FIFO queues (`CWIC_esp_mia_q_page_<1-5>`,
   `_q_target_<1-5>`); events `cwic_esp.1`-`.5` ask once per seat, and the
   `CWIC_ESPIONAGE_PERSONNEL` decisions (exchange or disavow per seat) stay while
   `CWIC_esp_mia_pending_<N> = 1`.

**AI.** `CWIC_espionage_ai_tick` (`CWIC_Espionage_completion_effects.txt`): every 60-120 days
divided by `esp_ai_squads` (1, +1 for a major, +1 with more than 5 upgrades), an AI service
picks a target from a list refreshed yearly and resolves one operation on the spot
(`CWIC_espionage_ai_resolve`, `_ai_apply_outcome`), with detection consequences. No squads,
money or bulletins.

## Native Cold War operations

`common/operations/CWIC_cold_war_operations.txt` holds 13 native HOI4 operations (vanilla
operative system): sponsor coup, infiltrate nuclear program, covert arms drop, exfiltrate
defector, assassinate commander and admiral, black site, four sabotage operations, embed
advisors, counter-insurgency sweep. Visibility reads `cwic_has_1_operative` /
`cwic_has_2_operatives` (`operation_strat_effects.txt`). `operation_exfiltrate_defector` calls
`CWIC_interplay_defector_exfiltrated` (lines 769, 819; see `Psychotronics_Documentation.md`).
They do not use squads or the Black Operations window.

## Files

| Folder | File | Holds |
|---|---|---|
| decisions | `Espionage_System.txt` | the three slot missions `Espionage_Operation_Slot_1`-`_3` (category `variables_calculation_category`) |
| | `CWIC_Espionage_completion_decisions.txt` | 13: exchange / disavow per seat, abort per slot |
| decisions/categories | `CWIC_Espionage_completion_categories.txt` | `CWIC_ESPIONAGE_PERSONNEL` |
| game_rules | `CWIC_Espionage_game_rules.txt` | the rule |
| scripted_triggers | `CWIC_Espionage_rule_triggers.txt` | rule and coup triggers |
| | `CWIC_Espionage_lifecycle_triggers.txt` | supported tokens, launch readiness, squad-row readiness |
| | `CWIC_Espionage_completion_triggers.txt` | Create Group, replacement, service lists, national-trait picks |
| | `CWIC_Espionage_projects_triggers.txt` | `CWIC_espionage_project_token_done_trigger` |
| | `CWIC_Espionage_api_triggers.txt` | Content API checks (see Content API) |
| | `IC_Espionage.txt` | trait tier checks, `current_entry_visible_trigger`, synergy gates |
| | `Espionage_Synergy_Scripted_Triggers.txt` | `synergy_selection_trigger_check` |
| scripted_effects | `CWIC_Espionage_lifecycle_effects.txt` | calculation, preview, snapshot, closeout, casualties, reconcile |
| | `CWIC_Espionage_completion_effects.txt` | project views, after-action, upkeep, MIA queue, slot store/load/release/abort, grant service, AI |
| | `CWIC_Espionage_projects_effects.txt` | project dispatcher, builders and outcomes (Cuba, Ukraine, Baltics, Tibet, Valuable), Gladio index and coup |
| | `CWIC_Espionage_recruitment_effects.txt` | group builder |
| | `IC_Espionage_effects.txt` | launch, generic dispatcher (tokens 1-22, 100, Gladio), generic and Gladio builders, level-ups (6,544 lines) |
| | `IC_Espionage_Trait_Effects.txt`, `IC_Espionage_Trait_Metas.txt` | trait tree and `compile_squad_modifiers`; 198 `trait_meta_*` |
| | `espionage_synergy_scripted_effects.txt` | 52 synergy effects |
| | `Espionage_Casualty_Script.txt` | `remove_current_operative_1`-`_5` and older casualty helpers |
| | `Espionage_Scripting_Special_Effects.txt` | Tibetan agency, `generic_espionage_calculation_base`, shared XP |
| | `Espionage_WIA_Pulse.txt` | `wia_recovery_effect` |
| | `CWIC_Espionage_api_effects.txt` | Content API (see Content API) |
| | `IC_Espionage_Name_Effects.txt`, `Espionage_Name_Generation.txt` | list sizes; name rolls |
| scripted_guis | `IC_Espionage_Expansion.txt` | 28 scripted GUIs (7,342 lines) |
| | `IC_Espionage_Replacement_Agent_Sub_Menu.txt` | replacement recruit list |
| scripted_localisation | `IC_espionage.txt` | 86 selectors: bulletins, titles, costs, phases, traits, synergies |
| | `IC_operation_gladio.txt` | Gladio panel text |
| | `IC_Espionage_Cloned_Entries.txt` | per-seat type, portrait and loyalty selectors; `CWIC_ESP_SEAT_NAME`, the one seat-name selector |
| | `IC_Espionage_Name_Lists.txt` | culture name lists, plain (recruitment) and `_v` (seats); 8.7 MB |
| | `CWIC_Espionage_polish_names_scripted_localisation.txt`, `_recruitment_`, `_completion_` | Polish names; Create Group tooltip lines; after-action lines |
| ideas | `CWIC_Espionage_Skill_Traits_GUI.txt` | trait ideas used by the trait window |
| | `CWIC_Espionage_completion_ideas.txt` | national traits `CWIC_esp_trait_601`-`606` |
| modifier_definitions | `CWIC_espionage_modifiers.txt` | 95 modifier definitions |
| unit_leader | `IC_Special_Operations_Espionage_Traits.txt` | operative leader traits |
| dynamic_modifiers | `CWIC_Espionage_projects_dynamic_modifiers.txt` | `CWIC_espionage_bop_air_strikes` |
| opinion_modifiers | `CWIC_Espionage_opinion_modifiers.txt` | ten project and detection modifiers |
| on_actions | `CWIC_Espionage_lifecycle_on_actions.txt`, `CWIC_Espionage_completion_on_actions.txt` | reconcile; upkeep and AI |
| operations | `CWIC_cold_war_operations.txt` | the 13 native operations |
| events | `CWIC_Espionage_completion_events.txt` | `cwic_esp.1`-`.5` captured operative; `Generic_Terrorist_Attack.0`/`.1` (token 13) |
| | `Operation_Gladio.txt` | news events `Italy_Gladio_Coup.1`/`.2` (fired from `run_gladio_coup_script_effect`) |
| | `CWIC_Espionage_debug_events.txt` | console helpers (below) |
| | `LaR_espionage_operations.txt` | `lar_fake_intel_units.1` (fired from `common/operations/00_operations.txt`) and `lar_collab_gov.1`; native-operation events, not part of the custom system |
| interface | `CWIC_Espionage.gui` | 46 window types |
| | `_espionage_portraits.gfx` | synergy and portrait sprites (224 sprite lines) |
| | `_espionage_portraits.gui` | two test containers no GUI uses |
| localisation/english | `CWIC_Espionage_Rework_l_english.yml`, `_completion_`, `_projects_`, `_recruitment_`, `_rules_`, `lar_operations_l_english.yml`, `IC_Gladio_l_english.yml` | text; `lar_operations` and `IC_Gladio` also have french, japanese (and russian for `lar_operations`) files |

## State

On the country unless marked global.

| Name | Written by | Read by |
|---|---|---|
| `black_ops_project_list` (array) | startup, grant service; projects remove themselves when finished | project list GUI, `GetBlackOpsTitle` |
| `show_generic_operations`, `show_bay_of_pigs`, `show_gladio`, `show_tibet`, `show_albania`, `show_uia`, `show_fbk` | project click; cleared by `CWIC_espionage_reset_project_views` | every project pane and text selector; exactly one may be 1 |
| `local_possible_operations*` (8 arrays) | builders | operation list, `current_entry_visible_trigger` |
| `selected_operation_index_*`, `selected_squad_origin`, `current_page` | operation and squad clicks | calculation, launch gate |
| `slot_one_*` working registers; `esp_s2_*`, `esp_s3_*` stores (35 names each); `esp_s<N>_active` | launch, store/load | closeout, reconcile |
| `current_operations` (count), `current_operation_list`, `CWIC_espionage_slot_cap` | launch, closeout, counter-intelligence | launch gate |
| `currentMoney` (billions) | launch, upkeep, group and replacement costs | gates, preview |
| `num_espionage_paramilitary_squads`, `paramilitary_squad_id`, `paramilitary_squad_id_status` (1 at home, 2 deployed) | Create Group, launch, closeout | squad lists, launch gate |
| `paramilitary_operative_squad_leader_*^<page>`, `paramilitary_operative_squad_unit_<2-5>_*^<page>`, `operative_<1-5>_wia^<page>`, `_mia^<page>` | recruitment, casualties, WIA pulse | launch gate, squad window |
| `black_ops_group_<page>_history*` (5 arrays per squad) | dispatcher | squad history window |
| `CWIC_esp_sel_traits`, `CWIC_esp_sel_level`, `CWIC_espionage_trait_page` | `CWIC_espionage_cache_selected_operative`, squad creation, replacement menu | trait triggers in `IC_Espionage.txt` |
| `CWIC_esp_mia_pending_<1-5>`, `CWIC_esp_mia_page_<1-5>`, `CWIC_esp_mia_q_page_<1-5>`, `CWIC_esp_mia_q_target_<1-5>` | after-action, MIA queue | personnel decisions and events |
| `CWIC_espionage_ci_penalty`, flag `CWIC_espionage_underfunded` (35 days) | counter-intelligence, upkeep | calculation |
| `GLADIO_MEMBER` and three parallel arrays (15 each) | startup | Gladio panel, `CWIC_espionage_resolve_gladio_index` |
| project progress flags (e.g. `Cuban_Emigre_Contacts_Token`, `CIA_Tibet_Contact_Done`) | project outcomes | `current_entry_visible_trigger`, `CWIC_espionage_project_token_done_trigger` |
| `esp_ai_squads`, `esp_ai_quality`, `CWIC_esp_ai_*` | AI tick | AI tick |
| `CWIC_espionage_gui_revision`, `paramilitary_toggle` | `CWIC_espionage_mark_gui_dirty`; window button | `dirty` of 22 GUIs (list under Interface); the tab's `visible` |
| global `espionage_squad_synergy_options`, `default_risk_level`, `default_risk_modifier`, `mission_type` | startup | synergy menu, calculation |

## Interface

The button `intelligence_button_overlay` (`parent_window_name = country_menu_window`, visible
with the rule and a service) toggles `paramilitary_toggle` between 0 and 2;
`paramilitary_tab_menu_window` is visible at 2. `IC_Espionage_Expansion.txt` holds 28 scripted
GUIs.

| Group | Scripted GUIs (parent) |
|---|---|
| Window and lists | `paramilitary_tab_menu_window`; `paramilitary_operation_list`, `espionage_paramilitary_display_select`, `Paramilitary_Intel_Button_Placeholder`, `black_ops_projects_list_menu_list` (all children of the tab) |
| Project panes | `black_ops_projects_generic_selection_menu`, `_generic_selected_menu`, `_bay_of_pigs_menu`, `_uia_menu`, `_fbk_menu`, `_gladio_desc`, `_gladio_menu`, `_operation_valuable_desc`, `_tibet_desc` (children of the tab); `black_ops_gladio_project_toggles_menu` (child of `_gladio_desc`); `black_ops_generic_project_toggles` (child of `_generic_selected_menu`) |
| Squads | `paramilitary_trait_tree_window` with children `death_squad_traits`, `death_squad_individual_traits`, `death_squad_history`; `synergy_menu`; `country_special_operations_recruitment_list`; `special_operations_recruitment_replacement_target_list` (`IC_Espionage_Replacement_Agent_Sub_Menu.txt`) |
| Operation | `country_special_operations_selection_list`, `operation_overview_window_black_ops` |
| Bulletin | `intelligence_bulletin_slot_one` with child `intelligence_bulletin_slot_one_choices` |

**Child GUIs and file order.** A child (`parent_scripted_gui`) is only attached if its file is
read after the parent's, and files in `common/scripted_guis` are read in name order; that is
why the MKUltra and Directorate tabs on the WMD window live in `WMD_Tab_case_files.txt`. Here
every parent is defined above its children in the same file; keep it so, and put a child in a
new file only if that file sorts after `IC_Espionage_Expansion.txt`.

22 scripted GUIs carry `dirty = CWIC_espionage_gui_revision`: `intelligence_button_overlay`,
the replacement list, and (since 17 December 2026) both bulletin GUIs,
`country_special_operations_selection_list`, `paramilitary_tab_menu_window`,
`espionage_paramilitary_display_select`, `Paramilitary_Intel_Button_Placeholder`,
`black_ops_projects_list_menu_list`, the trait tree and its three children, `synergy_menu`,
and the project panes except `_gladio_desc`, `_operation_valuable_desc` and `_tibet_desc`.
These redraw only when the revision changes, so **any new effect that writes a variable one
of them reads must end in `CWIC_espionage_mark_gui_dirty`** (directly or through its caller),
or the window shows stale text until the next click. Left without `dirty`, because they read
things that change on their own: `operation_overview_window_black_ops` and
`country_special_operations_recruitment_list` (money, political power),
`paramilitary_operation_list` (war, control, resistance, flags), `_gladio_desc` (ideas,
factions), `_operation_valuable_desc` and `_tibet_desc` (country flags).

## Case files

A read-only folder for every player service, opened from a tab (46x190) on the right edge of
the Black Operations window, below the MKULTRA tab. Western services get the manila papers,
the Eastern services (SOV, PRC and the Pact desks) the grey ones; each window carries both and
shows one through `_visible` triggers (`CWIC_esp_cf_pact_palette_trigger`).

- Files: `common/scripted_guis/IC_Espionage_Folder_case_files.txt` (it must sort after
  `IC_Espionage_Expansion.txt`), `interface/CWIC_Espionage_case_files.gui`,
  `CWIC_Espionage_case_files_effects.txt`, `_triggers.txt`, `_scripted_localisation.txt` and
  `_l_english.yml`; tab sprites `GFX_USA_blackops_tab` / `GFX_SOV_blackops_tab`
  (`_tools/assets/case_files/make_case_file_art.ps1`).
- The sheet is a printed form (`GFX_USA_ops_sheet` / `GFX_SOV_ops_sheet`, drawn by
  `New-FormSheet 'ops'`; the MKULTRA and Directorate sheets are the same function's `research`
  and `archive` forms). The texture carries the rules and the captions, in English on the
  manila paper and in Russian on the grey; the window types the values in, so the positions in
  the `.gui` file and in `New-FormSheet` have to move together.
  - Particulars: six boxes (file number, code name, authority, area, owner, status), one
    selector each (`GetCWICEspCFFileNo`, `CodeName`, `Authority`, `Area`, `Owner`, `Stage`).
    The status is the game's; the other five are history and need a source.
  - Record: a table of five lines, 26 px each. The STEPS column shows a box for each step of
    the phase (`CWIC_esp_cf_row_step_N_trigger`, up to four) and a tick in the box of each
    step done (`..._step_N_done_trigger`, which reads that step's own flag or variable); a
    red cross marks the landing that failed. All of it is decided per line by `_visible`
    triggers on the line's own icons.
  - Photograph: one icon for each file that has one (`GFX_ops_photo_cuba`), shown by its
    `_visible` trigger, with a two-line caption (`GetCWICEspCFCaption`). The brief runs
    beside it (380 px) or across the sheet (604 px) when the file has none
    (`CWIC_esp_cf_has_photo_trigger`). Cards are drawn by `New-PhotoCard` from the
    photographs listed in `_tools/assets/case_files/photos.tsv` (file name, licence,
    source); the photographs themselves are not kept in the repository. The credit is shown
    when the pointer rests on the photograph (`CWIC_ops_photo_cuba_tt`, written by
    `_tools/assets/case_files/apply_photos.py`), and all credits are listed in
    `Case_File_Picture_Credits.md`. A Black Operations photograph's icon and trigger are
    placed by hand in the `.gui` and scripted GUI files; its line in `photos.tsv` has
    `ops` in the folder column.
- The register shows each file's number beside its name (`GetCWICEspCFCardNumber`).
- State: `CWIC_esp_cf_open`, `CWIC_esp_cf_selected`, `CWIC_esp_cf_sheet_open`, the register
  `CWIC_esp_cf_index_array` and the record lines `CWIC_esp_cf_row_array`, rebuilt by
  `CWIC_esp_cf_reconcile`. All three GUIs carry `dirty = CWIC_espionage_gui_revision`.
- Sheet 1, the **Service Ledger**: `CWIC_esp_ledger_completed`, `_succeeded`, `_failed`,
  `_detected` and `_unseen`, counted in `operation_closeout_effect` for operations run
  through the window (AI services resolve headless and keep no ledger).
- Sheet 2, **Cuban Regime Change**: filed once the project has been opened
  (`Bay_of_Pigs_Project_Setup`). A sourced historical brief and human cost, then five phase
  lines read from the project's own flags and variables (groundwork, air arm, landing force,
  strikes, the landing and `CWIC_esp_bop_outcome`), fourteen step boxes in all.
- Picture credit: `ops_photo_cuba.png` is made from Cecil Stoughton's White House photograph
  of the President and Mrs Kennedy greeting veterans of Brigade 2506 at the Orange Bowl,
  Miami, 29 December 1962 (John F. Kennedy Presidential Library; public domain as a work of
  the United States federal government;
  https://commons.wikimedia.org/wiki/File:JFK_Brigade_2506_meeting.jpg). The sheet's
  Sources line names the photographer.
- Debug: `cwic_esp_debug.95` fills the ledger, half-runs Cuba (USA) and opens the folder.
- Preview: `_tools/gui_preview/render_blackops_files.py`.

## Adding an operation to the generic list

1. Builder in `IC_Espionage_effects.txt` (or `CWIC_Espionage_completion_effects.txt`): append
   one entry to all eight `ROOT.local_possible_operations*` arrays in the target's scope, with
   a new token, a mission family 1-26, risk 1-6 and a cost in millions.
2. Call it from the right toggle in `CWIC_espionage_add_generic_category`. A new toggle id
   also needs a line in `generate_espionage_toggles`, which offers toggles by the network
   strength in the target, and its text and button in the toggle list.
3. Add the token to `CWIC_espionage_selected_operation_supported_trigger`
   (`CWIC_Espionage_lifecycle_triggers.txt`); without it Commence does nothing.
4. Add a `current_token = <N>` branch to `CWIC_espionage_dispatch_operation_outcome` with
   success and failure, history entry and experience, on the pattern of the existing ones.
5. If the family table does not cover it, add a token line after the family table in
   `CWIC_espionage_calculate_selected_operation`.
6. Text: the token in the selectors that branch on `selected_operation_index_id_token`
   (`Phase_1_Slot_Title` and its phase 2 and 3 twins, the bulletin selectors
   `Slot_One_Espionage_News_*`) and the loc keys they name.
7. AI: add the token to the weighted pick of `CWIC_esp_ai_op` in `CWIC_espionage_ai_resolve`
   and its result to `CWIC_espionage_ai_apply_outcome` if AI services should use it.
8. Run `check_merge.py` (mission tables must stay bounded).

## Adding a project

1. Pick an id not used in `black_ops_project_list` and a token range not used by operations.
2. Add the id at startup (`on_startup.txt` or `on_startup_defines.txt`, inside
   `CWIC_espionage_enabled_trigger`) or from a focus or decision.
3. `GetBlackOpsTitle` (`IC_espionage.txt`): the row title for the id.
4. A `show_<project>` variable: set it in the row click (`black_ops_projects_list_menu_list`,
   `IC_Espionage_Expansion.txt`, around line 7040) and clear it in
   `CWIC_espionage_reset_project_views`.
5. Builder `CWIC_espionage_build_<project>_operations` in `CWIC_Espionage_projects_effects.txt`,
   called from the row click.
6. Pane: a scripted GUI with `parent_scripted_gui = "paramilitary_tab_menu_window"` and a
   window type in `CWIC_Espionage.gui`.
7. Gating: an `AND` per token in `current_entry_visible_trigger` (`show_<project> = 1`, the
   prerequisite flags, not already in `current_operation_list`), and the token in
   `CWIC_espionage_project_token_done_trigger`.
8. Tokens in `CWIC_espionage_selected_operation_supported_trigger`.
9. A range in `CWIC_espionage_dispatch_project_outcome` with `_success`, `_failure` and a
   `_check_end` that removes the id from `black_ops_project_list`.
10. Text in the `show_*`-keyed selectors of `IC_espionage.txt` (`GetBlackOpsOperationName`,
    `BLACK_OPS_OPERATION_ENTRY_NAME`, `Phase1Picture`-`Phase3Picture`, `Phase_*_Slot_Title`,
    `GetBlackOpsOperationDescPhase1`-`3`, `GetBlackOpsOperationReward`, token and material
    requirements); loc in `CWIC_Espionage_projects_l_english.yml` or `_Rework_`.
11. A chain test in `check_projects.py` and list/step helpers in `CWIC_Espionage_debug_events.txt`.

## Content API

Focuses, decisions and events change Black Operations only through these helpers
(`common/scripted_effects/CWIC_Espionage_api_effects.txt`,
`common/scripted_triggers/CWIC_Espionage_api_triggers.txt`, text in
`CWIC_Espionage_api_l_english.yml`), never by writing the system's variables;
`check_merge.py` (`test_content_uses_the_api_not_raw_espionage_variables`) fails if a focus,
decision or event outside the espionage files writes `black_ops_project_list`,
`network_strength`, `Gladio_Blackmail_Tokens` or operative experience directly. Inputs are temp
variables set right before the call; they live for the whole effect block, so set every input on
every call. Every helper that changes something checks the rule first: with
`CWIC_ESPIONAGE_OFF` it shows `cwic_esp_inactive_TT` and changes nothing. A bad input changes
nothing and writes a line to `error.log`. Scope is the sponsoring service unless noted.

| Effect | Inputs | Notes |
|---|---|---|
| `cwic_esp_grant_service` | none | Intelligence agency, and with the rule on the Black Operations service (wraps `CWIC_espionage_grant_service`) |
| `cwic_esp_add_project` | `esp_project_id_temp` | Only playable projects, only for their sponsor: 100 any service; 1, 1000, 20000, 20050 USA; 500 SOV; 501 SOV while it owns a state that is a core of FBK. Already listed: nothing happens |
| `cwic_esp_remove_project` | `esp_project_id_temp` | Closes the project panes; running operations are left alone (abort them first if wanted) |
| `cwic_esp_change_network_strength` | `esp_network_target_temp` (a country id, e.g. `ITA.id`), `esp_network_change_temp` (0-1 scale) | A rise where there is no network establishes one; clamped 0-1. 0.15 is a new network; the generic toggles open from 0.40 |
| `cwic_esp_change_blackmail_tokens` | `esp_blackmail_change_temp` | **Scope: the Gladio member** (one of the 15 in `USA.GLADIO_MEMBER`); clamped 0-99; refreshes the panel copy |
| `cwic_esp_add_squad_experience` | `esp_squad_page_temp` (1 to `num_espionage_paramilitary_squads`), `esp_experience_change_temp` (0 or more) | Every rostered, not-missing operative; levels up as after an operation (100/200/400); slot one's squad register is restored |
| `cwic_esp_launch_operation` | `esp_squad_page_temp`, `esp_op_token_temp`, `esp_op_index_temp` (0: the token), `esp_op_target_temp`, `esp_op_personnel_target_temp` (0: the target), `esp_op_family_temp` 1-26, `esp_op_risk_temp` 1-6, `esp_op_cost_temp` (millions) | The values a builder writes for the token's row. Runs the Launch button's path, so `CWIC_espionage_launch_ready_trigger` decides (supported token, free slot, squad at home with five fit operatives, funds) and the cost and duration are computed as for the player. The player's selection is put back. Sets `esp_launch_ok_temp` to 1 or 0 |
| `cwic_esp_abort_operation` | `esp_slot_temp` 1-3 | As the Abort decision: squad home, slot freed, no outcome, no refund |

| Trigger | Inputs | True when |
|---|---|---|
| `cwic_esp_has_service` | none | Rule on and `CWIC_espionage_has_service_trigger` (USA, SOV, PRC, Pact and Western services, or a granted one) |
| `cwic_esp_has_squad` | none | At least one squad |
| `cwic_esp_has_ready_squad` | none | A squad at home with five fit operatives (the squad window's row test) |
| `cwic_esp_has_project` | `esp_project_id_temp` | The project is listed |
| `cwic_esp_slot_active` | `esp_slot_temp` | An operation runs in that slot |
| `cwic_esp_has_free_slot` | none | Fewer operations than the slot cap |
| `cwic_esp_operation_running` | `esp_op_token_temp` | An operation with that token runs in any slot |
| `cwic_esp_network_at_least` | `esp_network_target_temp`, `esp_network_min_temp` | An established network at least that strong |
| `cwic_esp_blackmail_at_least` | `esp_blackmail_min_temp` | **Scope: the Gladio member**; at least that many tokens |

Example, a focus that builds a network and opens a project:

```
completion_reward = {
	set_temp_variable = { esp_network_target_temp = ITA.id }
	set_temp_variable = { esp_network_change_temp = 0.25 }
	cwic_esp_change_network_strength = yes
	set_temp_variable = { esp_project_id_temp = 1000 }
	cwic_esp_add_project = yes
}
```

**Moved onto the API (December 2, 2026).** The 26 network writes in
`national_focus/USA_1950s_WW3.txt` and two in `events/USA_1980s_CIA.txt` (`Gladio80.4`,
`Gladio80.7`) wrote `network_strength` directly, indexed by a tag or scope keyword
(`^WGR`, `^PREV`, `^FROM`) where the rest of the system indexes by country id, never marked the
network established and did not clamp. They now call `cwic_esp_change_network_strength` with the
target's id; where a focus already has its own espionage tooltip the calls are hidden behind it.
Not yet seen in game.

**Tests** (`check_merge.py`, run through its script interpreter): sponsors and idempotence of
projects, the rule switch, network establishment and clamping, Gladio-only blackmail, experience
and level-ups with slot one restored, launch through the gate with the selection restored (and
six refused launches that charge nothing), abort and the slot triggers, the sponsor list against
the projects the list can open, launch writing and restoring every register the row click writes,
and the no-raw-writes rule above.

## Debug helpers and tests

`events/CWIC_Espionage_debug_events.txt` (namespace `cwic_esp_debug`, 22 events; nothing fires
them; they overwrite operation and project state):

| Events | As | Does |
|---|---|---|
| `.1` / `.2` / `.3` | whoever runs the operation | end slot one now: success undetected / failure undetected / failure detected (casualty rolls zeroed) |
| `.4` | same | end slot one now on its own odds and casualty rolls |
| `.5` | any | +$5 billion, +100 PP, underfunding lifted |
| `.10` / `.11` | USA | Cuba on the list / every step before the landing (116) done |
| `.20`-`.24` | USA | Gladio on the list; coup ready in Italy (de Lorenzo, Borghese), Greece, Turkey |
| `.30` / `.31` | USA | Tibet on the list / every step before the uprising (20009) done |
| `.40`-`.42` | USA | Valuable on the list / steps before the uprising done, monarchists or republicans |
| `.50` / `.51` | SOV | Ukraine on the list with cooldowns lifted / all but 505 done |
| `.60` / `.61` | SOV | Baltics on the list / all but 515 done |
| `.90` | either | reset this country's projects to their first step (flags and counters only) |

The file's header explains the limits (slot one only; the landing at 116 rolls its own odds;
no squad helper). `CWIC_espionage_ai_force` (`CWIC_Espionage_completion_effects.txt`) runs an
AI service's next action at once; its comment gives the console form.

Tests, run from the repository root with `python -I -B <path>`; they parse and interpret the
scripts and are not an engine run:

| Tool | Class | Checks |
|---|---|---|
| `_tools/intelligence/check_merge.py` | `MergeContracts` (16) | runs the real effect ASTs: squad and bonus selection, probability bounds, all base mission tables bounded, launch snapshots against selection changes and double callbacks, unready launches never charge, casualties from the launched squad, recovery by stored ids, in-flight save migration, multi-slot reconcile keeps slots 2-3, abort releases without refund, MIA FIFO; changed-file BOM and assignment syntax against `origin/development-branch`; no `<=`/`>=` in `check_variable`; plus three MKNAOMI tests |
| `_tools/intelligence/check_projects.py` | `ProjectContracts` (12) | every engine name in the projects file is documented (needs the game's `documentation` folder at the hard-coded `G:` path, else skipped); every offered token can launch and has an outcome; builders repair a doubled table; Cuba reaches the landing; no negative materials; landing odds follow preparation; row markers; Ukraine, Baltics, Tibet and Valuable chains end; Gladio alignment and coup 3518 |
| `_tools/intelligence/check_release_hygiene.py` | `ReleaseHygieneTests` (14) | BOM and braces on changed files; PNG bit depth (including `gfx/interface/operations`); textures in the espionage gfx; sprites in `CWIC_Espionage.gui`, the operations and selectors; tooltip keys of `CWIC_Espionage.gui` and no placeholder text; LaR invariants (13 `remove_operation_token`, 19 ideologies, defector hook, no `has_tech = nuclear_reactor`); rule gates on Gladio startup and the WIA pulse; operative name lists complete and numbered for every rolled list; shown `lar_operations` text calls only defined functions; plus MKUltra, psychotronics, bibliography, carrier aircraft and loop-variable checks (the museum's checks moved with it to its own branch on 2 December 2026) |
| `_tools/test_espionage_recruitment.py` | `RecruitmentTests` (15) | the recruitment scripts: five distinct confirmations, stale members, cost and caps, names and name length, cursor reset, highlighting, PP gate, pool sizing, new-squad state, pay then initialise, tooltip lines, AI choices, replacement reset, Polish names and fallback (imports `_tools/mio/validate_mios.py`) |

All four passed on the tree of 2026-11-30.

## Conventions

- New text is English only (`CWIC_Espionage_*_l_english.yml`); older `lar_operations` and
  `IC_Gladio` also ship other languages.
- yml: UTF-8 with BOM and CRLF (all seven English files are). Script, GUI and gfx files carry no
  BOM.
- ASCII text: the mod's fonts lack en and em dashes, and many lack curly quotes and accented
  letters. The espionage text files hold none of them as of 1 December 2026.
- Loops: in a `for_each_loop` use the engine's own `v` and `i`. A name given to `index =` or
  `value =` that has an upper-case letter reads as 0 on every pass (shown in game on
  1 December 2026 with logging test events; lower-case names work). Four loops here had
  such names. If a helper needs a named variable, copy it: `set_temp_variable = { Name = v }`.
  The release test `test_loop_variables_are_lower_case` holds this for the whole mod.
- Inputs from outside the system: the operation calculation reads three things the MKUltra
  careers layer keeps for the United States, and nothing else from MKUltra.
  `CWIC_esp_people_tss` joins the success pool of mission type 7, `CWIC_esp_people_ci` joins
  the counter-intelligence penalty of whoever targets the country that holds it, and the
  flag `USA_mkultra_castro_devices_issued` adds 5% to token 116. All are absent in a game
  without MKUltra, where the calculation is unchanged.
- Money: `currentMoney` is in billions; catalogue prices are written in millions and converted
  in the calculation. Pay at launch with `subtract_from_variable`; `check_merge.py`'s
  interpreter rejects constructs it does not know.
- Exactly one `show_<project>` may be 1 at a time; always go through
  `CWIC_espionage_reset_project_views`.
- After state changes call `CWIC_espionage_mark_gui_dirty`.

## Known gaps

- **Indochina project dropped.** No Indochina id is ever added to `black_ops_project_list`.
  Residue: `show_indochina` is reset in `CWIC_espionage_reset_project_views`
  (`CWIC_Espionage_completion_effects.txt:13`) and gates 14 text branches in `IC_espionage.txt`
  from line 5583 ("400-450 Dedicated Key"), which nothing ever sets. The Indochina theatre
  uses native raids (`common/raids/Indochina_Raids.txt`).
- **Unused keys calling undefined functions.** 57 lines of `lar_operations_l_english.yml`
  (lines 34-75, 629, 882-895) call `[GetCurrentSquadTitle]`, `[GetTargetPlaceholder]` or
  `[GetSquadHistoryTooltip]`, defined nowhere. No script, GUI or event uses those keys; the
  hygiene test skips unused keys, which is why it passes.
- **Name lists (since 17 December 2026).** `IC_Espionage_Name_Lists.txt` holds 714 culture
  lists twice (8.7 MB, was 34.9 MB with six copies). The plain list reads `first_name^i` /
  `surname^i` for the recruitment list; the `_v` list reads `CWIC_esp_seat_first^v` /
  `CWIC_esp_seat_last^v` for every seat. The seat names in the trait tree and the after-action
  report are gridboxes (`CWIC_esp_tt_lead_grid`, `_tt_crew_grid`, `_aar_lead_grid`,
  `_aar_crew_grid`) over `CWIC_esp_seats_lead` ([1]) and `CWIC_esp_seats_crew` ([2,3,4,5]); each
  entry prints `CWIC_ESP_SEAT_NAME`, which picks the culture key `<CULTURE>_NAME_V` from
  `CWIC_esp_seat_type^v`. `CWIC_espionage_refresh_seat_names`, called by
  `CWIC_espionage_mark_gui_dirty`, copies seat 1-5 of `current_page` into the three
  `CWIC_esp_seat_*` arrays. A new culture needs its plain and `_v` lists, `<CULTURE>_NAME`
  and `<CULTURE>_NAME_V`, and a line in both selectors.
- **maya and rajput.** Their six lists exist and their sizes are set
  (`IC_Espionage_Name_Effects.txt:130-131` rajput, `:562-563` maya), but
  `Espionage_Name_Generation.txt` has no block that rolls them. The name-list test covers only
  rolled lists.
- **Black-market boost never applies.** `CWIC_esp_black_market_boost` is read
  (`CWIC_Espionage_lifecycle_effects.txt`, -10% cost in
  `CWIC_espionage_calculate_selected_operation`) but set nowhere. The squad stat that looks
  meant for it, `squad_combined_black_market_access_bonus`, is reset and summed but never
  used; it is one of 18 squad stats the operation calculation resets and does not read
  (among them `_operation_cp_cost_reduction`, `_squad_upkeep_cost_reduction`,
  `_urban_escape_chance`, `_agent_pool_size_bonus`). Which of them should count, and for how
  much, is a balance decision for the espionage author.
- **Token count.** The builders and the supported-token trigger hold 52 project tokens (Cuba
  17, Ukraine 7, Baltics 7, Tibet 10, Valuable 11).
- **Flags read but never set.** `Second_Iraqi_Kurdish_War`, `Third_Iraqi_Kurdish_War`,
  `Kurdish_Insurgency_Generic` (`IC_Espionage_effects.txt:5523-5539`), `USA_vietnam_war`,
  `second_indochina_war`, `third_indochina_war` (`:5647-5649`) are set nowhere in the mod, so
  those insurgency-list branches never match.
- **Flags set but never read (13).** `Bay_of_Pigs_Project_Setup`, `Anti_UIA_Project_Setup`,
  `Anti_FBK_Project_Setup`, `CIA_Tibet_Sabotage_Done`, `Op_Valuable_Sabotage_Done`,
  `cia_tibet_uprising_succeeded` / `_failed`, `op_valuable_uprising_succeeded` / `_failed`,
  `dalai_lama_in_exile`, `CWIC_esp_uia_pacified`, `CWIC_esp_insurgency_embed_@ROOT`,
  `played_song`.
- **Uncalled effects.** In `Espionage_Casualty_Script.txt`: `espionage_casualty_script_slot_1`
  (a wrapper for `CWIC_espionage_resolve_casualties`), `casualty_trait_impact_adjustment`,
  `casualty_trait_downgrade_impact_adjustment`, `casualty_exposure_rate_adjustment`,
  `finalize_casualty_impact_on_mission_end`. In `Espionage_Scripting_Special_Effects.txt`:
  `add_anti_PRC_tibetan_operations` (the GUI calls `CWIC_espionage_build_tibet_operations`
  directly).
- **Unused GUI file.** `interface/_espionage_portraits.gui` defines `espionage_test_container`
  and `espionage_test_entry_container`; no scripted GUI names them.
- **Placeholder trigger.** `CWIC_espionage_coup_ready_trigger` is `always = yes`.
- **A queued bulletin can name the wrong country or state.** 114 bulletin texts name the
  target through `slot_one_target` or `slot_one_personnel_target`
  (`lar_operations_l_english.yml`, `CWIC_Espionage_projects_l_english.yml`), but the bulletin
  queue saves and restores only `history_target` and `history_personnel_target`
  (`CWIC_Espionage_completion_effects.txt`). When a bulletin waits behind another and a new
  operation is launched in slot one, the waiting bulletin shows the new operation's target.
  The cure is to make the closing texts read `history_*`; the in-progress texts of the same
  operations must keep `slot_one_*`, so it is a line-by-line job and was not done.
- **Operation Valuable, token 20061: a branch that cannot run.** The success effect sets
  the new government and then tests `has_government = communism`, which is never true by
  then, so the -20% stability branch is dead and a communist civil war (0.45) always starts.
  Which of the two was meant is a design question.
- **Not established.** Rendering of the panes and bulletins on the current head; that needs a
  game run. Also not established, and only a game shows them: whether the Tibet resistance
  effects find any state with resistance (the People's Republic holds its own cores on most
  of Kham and Amdo); whether the Baltic and UIA raid rows resolve their state (the builders
  store `THIS.id` where the generic builders store `THIS`); whether the Forest Brothers'
  resistance stops after pacification (`cancel_resistance` is not called).

## Performance (surveyed 1 December 2026)

Nothing in this system, MKUltra or psychotronics runs daily or weekly. Every
recurring hook is monthly, and most run for one country; the all-country monthly hooks
(slot reconcile, upkeep, the AI tick) leave after a game-rule or a
variable check for every country with nothing running. In-game cost is low. Where the cost is:

- **Load time: the name lists.** Done 17 December 2026: `IC_Espionage_Name_Lists.txt` went
  from 34.9 MB (714 lists six times over, 37% of the bytes under `common/`) to 8.7 MB, and
  the Polish list file from 65 KB to 16 KB. The five per-seat copies were identical but for the
  variable they read; they gave way to one `_v` copy read by seat number through gridboxes
  (see Gaps, Name lists). With them went the five `NAME_SELECTOR_SCREEN_<N>` selectors
  (14,000 lines of `IC_Espionage_Cloned_Entries.txt`) and 1,780 `<CULTURE>_NAME_<N>` keys
  per language. **Needs a game run:** open the trait tree on several squads (one with a
  retired or dead member) and an after-action report, and check each of the five names
  shows, in white for seats 2-5, in the same place as before.
- **The windows, while open.** Done 17 December 2026: 20 more scripted GUIs take
  `dirty = CWIC_espionage_gui_revision` (list under Interface). Before adding each, every
  variable it reads (its `.gui` subtree, scripted localisation, loc and scripted triggers)
  was traced to every effect that writes it; every chain that writes one ends in a revision
  bump (clicks through `CWIC_espionage_refresh_preview`; close-out, casualties, reconcile,
  healing, MIA exchange and abort through their own or their caller's
  `CWIC_espionage_mark_gui_dirty`), and none of the 20 tests anything the engine changes by
  itself. Six windows stay without it (see Interface). **Needs a game run:** open each pane,
  click through squads, pages and traits, let an operation close and a casualty land with
  the window open, and check that nothing stays stale.

Done on 1 December 2026: the 15 trait-tree "complete" triggers test the row's trait type
before scanning the selected traits (180 blocks, same result, far fewer scans per frame);
and the two victory-point name tables (5,270 entries, keyed on province ids while every
operation that used them stores a state or an insurgency id, so they printed nothing or the
wrong town) gave way to the target's own name: the state for operations 13, 15, 17 and 19,
the target country for 18.

## Audit against the approved design (1 December 2026)

The four projects another author built were read against the tables approved in November
(Stage 8 and section B3 of that plan). Nothing can get stuck: every offered token is
supported and dispatched, every finale closes its project, the 20056/20057 choice holds and
the espionage rule gates all four.

**Defects fixed that day**

- The coup leader chosen for Italy was overwritten with de Lorenzo whenever a later
  "Determining a Coup Leader" succeeded against another member.
- Operations run at home (Forest Brothers, UIA) have the sponsor as target: the sponsor's
  own agency no longer counts as the opposing counter-intelligence, and a detected
  operation no longer gives the sponsor an opinion modifier or an alert against itself.
- With no People's Republic, the Tibet project targeted Tibet itself. It now targets
  whoever holds Lhasa against Tibet, and offers nothing when Tibet holds it.
- A finished project row kept its in-progress mark until the panel was reopened.
- Found by playing, not by the audit: every project row showed the first row's status (all
  in progress while one step ran, all completed once it was done), Operation Gladio never
  found the member an outcome belonged to, and the category boxes of the generic list all
  acted on the first box. One cause, four loops: see "Loops" under Conventions.
- Rows that stayed launchable after a finale (Tibet 20006-20008, Valuable 20052, 20058,
  20059) and the two Gladio rows labelled one-time (3514, 3515) are gated.
- Bulletin text: the 351 failure title showed a raw sprite name; two failure texts read
  "PLACEHOLDER IGNORE" (353, 3514); two described another operation (351, 357); the 3515
  text promised a list of leaders that only Italy has; the 20007 reward promised an exile
  government that nothing creates.

**Built differently from the approved tables (left for the espionage author)**

| Project | Approved | Built |
| --- | --- | --- |
| Gladio coup (3518) | Own roll (0.10 + infiltration/200 + stay-behind/400 + bonuses, cap 0.85), a narrow success that starts a civil war, ready only with a leader chosen, infiltration 50, stay-behind 40 and peace | The generic risk table plus bonuses, clamp 0.95; no narrow success; ready with the preparation flag alone |
| Gladio coup, result | New leader created, news for every target, -50 political power and "plot exposed" news on failure | No leader is created; news for Italy only; on failure -50 political power, target stability -5%, opinion -40, and it can be tried again at once |
| Gladio 3515 | Two or more candidates for every member (de Lorenzo or Borghese, Gursel, a generic general or strongman) | A choice for Italy only |
| Gladio 3510/3511 | A popularity table per country | The same four changes for every member |
| Forest Brothers (510-516) | Raid Bunkers, Operation Jungle, Destroyer Battalions, Amnesty, Zemaitis (1951), Ramanauskas (1954), Deportation Wave; a 1949-1956 window; ends when both leaders are taken or every state is under 10 | Seven different operations (Zemaitis, per-state MGB raids, the Priboi deportation, a radio game, Lithuanian cells, Latvian and Estonian cells, emigre couriers); no dates; ends when 510, 514 and 515 are done; the Soviet AI does not use it |
| Tibet (20000-20009) | 1957-1969 while the People's Republic holds a Tibetan core; resistance and trainee meters; the Dalai Lama's escape only to 1959 and worth +0.15 on the finale; a monarchist civil war as the finale | Offered from the start of the game with no dates; flags instead of meters; no finale bonus; the finale raises resistance and damages roads, with no civil war |
| Operation Valuable (20050-20061) | 1949-1954 while Albania is communist; a single chain; resistance and three faction meters; failure locks and the Philby penalty; a nationalist civil war whose rebels get the anti-communist focus tree | Offered from the start with no checks; several steps optional (20052, 20058-20060); popularity changes instead of meters; no failure effects on the early steps; Albania itself changes government and the communists rise (0.45) |

Not built at all: the dedicated coup roll and its leaders; Operation Jungle, the Destroyer
Battalions, the Amnesty and Ramanauskas; the Tibet and Albania meters and both civil-war
finales; the soft date windows of all three content projects; the Indochina project
(dropped, see above).
