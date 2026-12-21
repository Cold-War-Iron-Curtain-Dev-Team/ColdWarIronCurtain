# MKUltra (Classified Research Programs)

Reference for the United States' classified-research layer on `mkultra-dev`, slated for CWIC
0.5. Everything below was read from the scripts on disk; nothing here has been checked in a
running game.

## Overview

MKUltra is a USA-only system of finite research dossiers run from one decision category,
`USA_MKULTRA_RESEARCH` ("Classified Research Programs"). A CIA charter (1953) and an Army
"Gateway" charter (1983) each hold paid research slots; a dossier moves through commission,
research, report, renewal and replication stages, each a timed mission. Three meters on the USA
carry the program: Research Record (`USA_mkultra_progress`), Exposure (`USA_mkultra_exposure`)
and Harm (`USA_mkultra_harm`), all 0-100. Dated events (Inspector General 1963, records order
1973, Church 1975, Senate 1977, AIR 1995) and side layers (people, careers, litigation,
allied programs, interplay) run on monthly pulses until the 1 January 1999 cutoff. Canada and
Britain receive four events of their own from the allied layer.

The Soviet and Warsaw Pact side, and the East-West interplay that card 18 shows, are in
`Psychotronics_Documentation.md`.

## Game rule

`common/game_rules/USA_MKUltra_game_rules.txt`, rule `USA_MKULTRA_MODE`:

| Option | What the code does |
|---|---|
| `DEFAULT` (Historical) | Everything below. |
| `USA_MKULTRA_OFF` | `USA_mkultra_enabled_trigger` is false, so `USA_mkultra_initialize`, the 1980 seed and every pulse do nothing and the category stays hidden. The 50s focus still adds the legacy idea `project_mkultra_research`, which initialize would otherwise remove. |
| `USA_MKULTRA_GATEWAY_EXPANDED` | Identical to Historical except one gate: event `cwic_mkultra.420` (the fictional early-assessment episode, card 9) can fire after 1984.6.1. It is the only reference to this option (`USA_MKUltra_on_actions.txt:159`). |

## How it starts

- **1949 start.** Nothing exists until a focus calls `USA_mkultra_initialize`:
  `USA_50s_Begin_Project_MUKULTRA` (`national_focus/USA_CIA_50s.txt`) or
  `USA_60s_Project_MKUltra` via `USA_mkultra_complete_60s_focus`
  (`national_focus/USA_CIA_Shared_60s.txt`). `on_monthly_USA` also initializes whenever either
  focus is complete (`USA_mkultra_has_entry_authority_trigger`) or a schema variable exists.
  Initialize sets `USA_mkultra_initialized` and `USA_mkultra_preparatory_authority`, removes
  `project_mkultra_research`, and runs the phase-2 initialize (schema 5) and the reconcile.
- **The charter.** `USA_mkultra_reconcile` opens the CIA charter (`USA_mkultra_charter_state = 1`)
  once preparatory authority exists and the date is past 1953.4.12, adds the idea
  `USA_mkultra_restricted_charter` and fires `cwic_mkultra.100` once.
- **Later focuses** unlock dossiers: `USA_60s_Operation_MIDNIGHT_CLIMAX` (card 3),
  `USA_60s_Project_MKNAOMI` (card 10), `USA_60s_Project_MKSEARCH` (card 5, through
  `USA_mkultra_unlock_mksearch_focus`) and `USA_60s_Project_MKOFTEN` (card 11), all in
  `USA_CIA_Shared_60s.txt`. Cards 14 and 15 are unlocked from `USA_mkultra_mknaomi_reconcile`;
  card 17 from that reconcile and from the Gateway authorization.
- **1980 start.** `on_startup` checks `cwic_bookmark_1980_start` (set by `common/bookmarks/1980.txt`)
  and runs `USA_mkultra_seed_1980_archive` (`USA_MKUltra_phase_2_effects.txt`): CIA charter
  closed, records destroyed, Church and Senate resolved, capacity 2, Record 52, Exposure 15,
  Harm 28, and the historical dossiers present as archived files without replaying costs or
  rewards. It ends with `USA_mkultra_expansion_seed_late_start`, which seeds every side layer.
  The mod has only two bookmarks, 1949.5.23 and 1980.1.1.
- **Annexation or capitulation** of the USA closes both charters (`on_annex` reads FROM,
  `on_capitulation` reads ROOT; `USA_MKUltra_on_actions.txt`).

### Dated milestones (`on_monthly_USA`, `USA_MKUltra_on_actions.txt`)

| After | Condition | Event |
|---|---|---|
| 1963.7.26 | CIA charter active and harm > 7, exposure > 24 or Midnight Climax paid | `.300` IG audit |
| 1965.6.30 | IG chose reorganization | `.340` MKSEARCH offer |
| 1970.2.14 | MKNAOMI unlocked: state 1 forecloses silently to 10, states 2-8 get `.365` | `.365` |
| 1972.6.30 | MKSEARCH remit held | `.345` funding ends |
| 1973.1.1 | initialized | `.320` records order |
| 1975.5.1 | harm > 0, exposure > 20 or records decided | `.325` Church Committee |
| 1977.7.15 | Church resolved | `.330` Senate hearing |
| 1983.6.9 | initialized | `.400` Gateway assessment (opens the Army charter) |
| 1984.6.1 | Gateway Expanded rule only | `.420` |
| 1991.1.1 | initialized | `.460` cultural afterlife |
| 1995.9.29 | `.440` if the remote-viewing remit was paid, else `.441` | |
| 1999.1.1 | initialized | `.500` Y2K epilogue: `immediate` records the endings (`USA_mkultra_prepare_y2k_epilogue`); the option runs `USA_mkultra_resolve_y2k_epilogue`, which sets `USA_mkultra_feature_cutoff`, closes both charters and queues `.880` (the final ledger) a day later |

Five further `on_monthly_USA` blocks run the side layers (see the file map); the engine
merges them.

## Mechanics in brief

- **Slots.** `USA_mkultra_capacity` starts at 1; `USA_mkultra_expand_charter_capacity`
  raises it to 2. Slot states are `USA_mkultra_slot_1_state` / `_slot_2_state`, recomputed by
  `USA_mkultra_recompute_slot_states`. Bluebird and MKDELTA (cards 12-13) need no slot.
- **Stages.** Each dossier has a stage or state variable and flags `_paid`,
  `_record_awarded`, `_archived`; the numbering is in the header of each effects file (for
  example `USA_MKUltra_phase_2_effects.txt` lines 1-7). Research and review stages are
  missions (`activation = { always = no }`, started by `activate_mission`); the timeout pays
  the Record once, guarded by `_record_awarded`.
- **Exposure bands.** 25-49 basic inquiry (`USA_mkultra_evaluate_basic_inquiry`), 50-74
  formal scrutiny (`.235`), 75+ public crisis (`.237`; `USA_MKUltra_scrutiny_effects.txt`). A
  live inquiry (`USA_mkultra_inquiry_state = 1`) or exposure of 75+ blocks every new start.
- **Endings.** `USA_MKUltra_endings_effects.txt` maps Church and Senate severity to tiers 1-3
  and records one CIA ending (1-5) and one Army ending (1-3), reported by `.505` and `.506`.
- **Reconcile.** `USA_mkultra_reconcile` and `USA_mkultra_phase_2_reconcile` repair derived
  state only (missing timers, slot states) from durable flags; they never replay a cost,
  reward or exposure change. Keep any new code to that rule.
- **Expansion hooks.** New layers plug in through single-line hooks in
  `USA_MKUltra_expansion_hooks_effects.txt`: settle (charter closure), reconcile, slot_states,
  seed_late_start, church_score_adjust, senate_adjust and final_ledger. The cards in
  `USA_MKUltra_mknaomi_effects.txt` (10, 11, 14, 15, 17) bypass these hooks: phase 2 calls
  `USA_mkultra_settle_mknaomi_and_mkoften`, `USA_mkultra_mknaomi_reconcile` and
  `USA_mkultra_mknaomi_slot_states` directly (`USA_MKUltra_phase_2_effects.txt:669, 1136, 1253`).

## Files

| Folder | File | Holds |
|---|---|---|
| decisions | `USA_MKUltra_decisions.txt` | 42 decisions: open the case files, cards 1-4, charter capacity, policy, terminate CIA charter, close Gateway charter |
| | `USA_MKUltra_dossiers_decisions.txt` | 19: Hypnosis (card 6) and Behavioral (card 7) |
| | `USA_MKUltra_mknaomi_decisions.txt` | 33: MKNAOMI, MKOFTEN, Subproject 68, Artichoke, Grill Flame (cards 10, 11, 14, 15, 17) |
| | `USA_MKUltra_mksearch_decisions.txt` | 8: MKSEARCH (card 5) |
| | `USA_MKUltra_remote_viewing_decisions.txt` | 8: Army remote-viewing remit (card 8) |
| | `USA_MKUltra_subprojects_decisions.txt` | 5: Bluebird, MKDELTA (cards 12-13) |
| | `USA_MKUltra_early_assessment_decisions.txt` | 5: early assessment (card 9) |
| | `USA_MKUltra_people_decisions.txt` | 3: appoint Dulles, Helms, Gottlieb |
| | `USA_MKUltra_careers_decisions.txt` | 1: appoint Helms as DDP |
| | `USA_MKUltra_litigation_decisions.txt` | 1: reopen the notification search |
| decisions/categories | `USA_MKUltra_categories.txt` | `USA_MKULTRA_RESEARCH`, with `scripted_gui = USA_MKUltra_header_gui` |
| game_rules | `USA_MKUltra_game_rules.txt` | the rule above |
| ideas | `USA_MKUltra_ideas.txt` | restricted charter and four finding spirits |
| | `USA_MKUltra_people_ideas.txt` | Dulles, Helms, Gottlieb spirits |
| | `USA_MKUltra_careers_ideas.txt` | Helms as DDP, Helms retained, Gottlieb as TSD chief |
| | `USA_MKUltra_aftermath_ideas.txt` | four timed spirits (helpers in `USA_MKUltra_aftermath_effects.txt`) |
| on_actions | `USA_MKUltra_on_actions.txt` | startup, dated milestones, annex/capitulation |
| | `USA_MKUltra_expansion_on_actions.txt` | people (to 1976), consequences (1974.12-1999), subprojects reconcile (to 1955.3) |
| | `USA_MKUltra_careers_on_actions.txt`, `_litigation_on_actions.txt`, `_allied_on_actions.txt` | monthly pulses of those layers |
| opinion_modifiers | `USA_MKUltra_allied_opinion_modifiers.txt` | five modifiers used by the allied layer |
| scripted_effects | `USA_MKUltra_effects.txt` | initialize, reconcile, Missing Baseline, terminate charter |
| | `USA_MKUltra_phase_2_effects.txt` | cards 1-4, inquiries, slots, Gateway charter, 1980 seed, Y2K epilogue (2,256 lines) |
| | `USA_MKUltra_dossiers_effects.txt` | cards 6-7 and the shared stage charges |
| | `USA_MKUltra_mknaomi_effects.txt` | cards 10, 11, 14, 15, 17, the 1970 order and `USA_mkultra_migrate_mknaomi_archives` |
| | `USA_MKUltra_mksearch_effects.txt`, `_remote_viewing_effects.txt`, `_early_assessment_effects.txt`, `_subprojects_effects.txt` | cards 5, 8, 9, 12-13 |
| | `USA_MKUltra_scrutiny_effects.txt` | exposure-band episodes |
| | `USA_MKUltra_endings_effects.txt` | severity tiers, charter endings, epilogue preparation |
| | `USA_MKUltra_gui_effects.txt` | case-file window state (presentation only) |
| | `USA_MKUltra_expansion_effects.txt` | card hooks 9-21 for the GUI |
| | `USA_MKUltra_expansion_hooks_effects.txt` | lifecycle hooks listed above |
| | `USA_MKUltra_people_effects.txt` | spirits and the Olson events `.600` / `.605` |
| | `USA_MKUltra_careers_effects.txt` | Gottlieb and Helms careers |
| | `USA_MKUltra_reckoning_effects.txt` | events `.660`-`.673` |
| | `USA_MKUltra_consequences_effects.txt` | events `.700`-`.810`, `.880` |
| | `USA_MKUltra_litigation_effects.txt` | events `.820`-`.840`, card 19 |
| | `USA_MKUltra_allied_effects.txt` | events `.718`, `.722`, `cwic_tripartite.*`, card 20 |
| | `USA_MKUltra_aftermath_effects.txt` | timed-spirit helpers |
| scripted_triggers | `USA_MKUltra_triggers.txt` and 16 `USA_MKUltra_<layer>_triggers.txt` | gates, affordability, `_due_trigger` windows, card reveals (`USA_MKUltra_expansion_triggers.txt`) |
| scripted_guis | `USA_MKUltra_gui.txt` | case-file folder, record sheet, category header |
| | `WMD_Tab_case_files.txt` | folder tabs on the WMD window (also the Warsaw Pact one) |
| scripted_localisation | `USA_MKUltra_gui_scripted_localisation.txt` | base card selectors (cards 1-8) |
| | `USA_MKUltra_expansion_gui_scripted_localisation.txt` | X selectors (cards 9-18) |
| | `USA_MKUltra_cards_scripted_localisation.txt` | Y selectors (cards 19-21) |
| | `USA_MKUltra_scripted_localisation.txt`, `_phase_2_`, `_consequences_`, `_litigation_`, `_reckoning_`, `_allied_` | status lines, ending text, final-ledger sentences |
| events | `USA_MKUltra_events.txt` | 33 events: `.100`-`.506`, `.360`-`.395`, hidden relay `.3660` |
| | `USA_MKUltra_people_events.txt` (2), `_subprojects_events.txt` (2), `_careers_events.txt` (15), `_reckoning_events.txt` (10), `_consequences_events.txt` (8), `_litigation_events.txt` (7), `_allied_events.txt` (2) | namespace `cwic_mkultra` |
| | `CWIC_tripartite_events.txt` | `cwic_tripartite.3`, `.4` (CAN), `.10`, `.11` (ENG) |
| | `CWIC_psych_debug_events.txt` | console helpers (below) |
| interface | `USA_MKUltra_GUI.gui` | windows (below) |
| | `CWIC_case_files.gfx` | folder, sheet, row and tab textures (`gfx/GUI/case_files/`), the photograph cards, fonts `cwic_case_file_16/22` |
| | `CWIC_psych_bars.gfx` | `GFX_USA_mkultra_bar` (and the Warsaw Pact bar) |
| | `USA_MKUltra.gfx`, `USA_MKUltra_careers.gfx` | `GFX_idea_USA_MKUltra`; Gottlieb idea and four event pictures |
| localisation/english | `USA_MKUltra_l_english.yml` and ten `USA_MKUltra_*_l_english.yml` | all text; card 18 text is in `CWIC_psych_interplay_l_english.yml` |

## State

All on the USA unless marked global.

| Name | Written by | Read by |
|---|---|---|
| `USA_mkultra_initialized` (flag) | initialize, 1980 seed | every pulse, category, GUI |
| `USA_mkultra_feature_cutoff` (flag) | `USA_mkultra_resolve_y2k_epilogue` | the gates of every pulse and of interplay; nothing runs after it |
| `USA_mkultra_progress` / `_exposure` / `_harm` (0-100) | stage effects, events | header bars, inquiry and ending logic |
| `USA_mkultra_schema_version` (5), `USA_mkultra_expansion_schema`, `USA_mkultra_mknaomi_schema` | initialize / hooks / MKNAOMI migration | startup and monthly guards |
| `USA_mkultra_charter_state` (0 none, 1 active, 2 closed), `USA_mkultra_gateway_charter_state` | reconcile, terminate, `.400` | `_charter_active_trigger`s |
| `USA_mkultra_capacity`, `_slot_1_state`, `_slot_2_state`, `_assigned_slot` | phase 2, `USA_mkultra_assign_free_slot` | start gates |
| `USA_mkultra_<dossier>_stage` / `_state`, `_slot`, `_profile` (16 dossiers; MKNAOMI and MKOFTEN use `_state`) | the dossier's effects | its decisions, GUI selectors |
| `USA_mkultra_inquiry_state`, `_security_scare_state`, `_information_policy` | phase 2, scrutiny | start gates, GUI |
| `USA_mkultra_church_severity`, `_senate_severity`, `_cia_ending`, `_army_ending` | endings and the senate_adjust hooks | `.325`, `.330`, `.505`, `.506`, `.880` text |
| `USA_mkultra_gottlieb_liability`, `_helms_liability` (0-10), `_gottlieb_months`, `_gottlieb_pulse` | careers, reckoning | reckoning events, ledger |
| `USA_mkultra_foia_reach`, `_litigation_contested`, `_litigation_settled` | litigation | card 19 |
| `USA_mkultra_tripartite_ties` (0-6) | `USA_mkultra_tripartite_reconcile`, recomputed from flags | litigation event `.830` cost |
| `USA_mkultra_dashboard_open`, `_selected_record` (0-21), `_record_file_open`, `_gui_dirty` | GUI effects and clicks | the windows |
| `USA_mkultra_dossier_index_array`, `_evidence_dimension_array` | `USA_mkultra_gui_reconcile` | the two dynamic lists |
| global flags `cwic_tripartite_*` | allied effects | allied triggers, CAN/ENG events |
| `CWIC_esp_people_tss`, `CWIC_esp_people_ci` | careers effects | nothing (see gaps) |

Flags: 398 `USA_mkultra_*` and `cwic_tripartite_*` flags in all. The per-dossier pattern is
`USA_mkultra_<dossier>_unlocked / _paid / _record_awarded / _archived / _finding_applied`,
plus one `_<NNN>_resolved` or `_<NNN>_fired` per event and one flag per choice; each layer's
effects file lists its own at the top.

## Interface

Three pieces, all read-only; every action is a decision.

| Scripted GUI | File | Window | Notes |
|---|---|---|---|
| `USA_MKUltra_dashboard_gui` | `USA_MKUltra_gui.txt` | `USA_MKUltra_dashboard_window` | the folder; dynamic list `USA_mkultra_dossier_grid` over `USA_mkultra_dossier_index_array`; `dirty = USA_mkultra_gui_dirty` |
| `USA_MKUltra_record_file_gui` | same | `USA_MKUltra_record_file_window` | child of the dashboard; the file sheet; evidence rows from `USA_mkultra_evidence_dimension_array` |
| `USA_MKUltra_header_gui` | same | `USA_MKUltra_header_window` | `context_type = decision_category`; three bars and four status lines under the category |
| `USA_MKUltra_wmd_tab_gui` | `WMD_Tab_case_files.txt` | `USA_MKUltra_wmd_tab_window` | child of `WMD_tab_menu` (`WMD_Tab.txt`); visible only while `show_wmd = 1`; toggles the folder |
| `USA_MKUltra_black_ops_tab_gui` | `USA_MKUltra_gui.txt` | `USA_MKUltra_black_ops_tab_window` | opens or closes the same folder from the right edge of `paramilitary_tab_menu_window` |

The folder also opens from the decision `USA_mkultra_open_dashboard` (AI weight 0).

**Child GUIs and file order.** A child (`parent_scripted_gui`) is only attached if its file is
read after the parent's, and files in `common/scripted_guis` are read in name order. That is
why the WMD tabs live in `WMD_Tab_case_files.txt`, which sorts after `WMD_Tab.txt`; read first,
the engine logs "Parent window for ... is not found" and draws the tab loose (the comment at
the top of that file). The record sheet's parent is defined above it in the same file.

**The sheet is a printed form.** Its texture (`usa_research_sheet.png`, drawn by `New-FormSheet 'research'` in
`_tools/assets/case_files/make_case_file_art.ps1`) carries the boxes, the rules and their
captions; the window types the values into them, so the positions in the `.gui` file and in
`New-FormSheet` have to move together. The particulars are six boxes (file number, status, stage, owner, commitment, recorded harm), each one line; the record is a table of four numbered lines, 24 px each; the register shows each file's number. Check a change with
`python -I -B _tools/gui_preview/lint_fit.py USA_MKUltra_GUI.gui`.

**Photographs.** Every sheet has a place for a photograph clipped beside its first text. A file
with a line in `_tools/assets/case_files/photos.tsv` shows its photograph, with a two-line
caption under it and the credit (what it shows, author, licence) when the pointer rests on it;
any other file shows an empty mount. To add or change one: put the picture in a folder, add or
edit its line in `photos.tsv` (sheet, source file, the row its print starts at, caption, author,
licence, source), then run `make_case_file_art.ps1 -Out <folder> -Photos <folder>`, copy the card
into `gfx/GUI/case_files/`, and run `python -I -B _tools/assets/case_files/apply_photos.py`, which
writes the sprite, the icon, its trigger, the caption and
`CWIC Backup/documentation/Case_File_Picture_Credits.md`. Use only public-domain or CC BY / CC
BY-SA pictures, and none that shows an identifiable patient, inmate or test subject.

**Text.** Card and sheet text comes from 14 selectors. The base selectors in
`USA_MKUltra_gui_scripted_localisation.txt` answer cards 1-8; for any index above 8 they
return `USA_mkultra_gui_x_<Name>`, defined in `USA_MKUltra_expansion_l_english.yml` as
`[GetUSA_MKUltraY<Name>]`. The Y selectors answer cards 19-21 and otherwise return
`USA_mkultra_gui_y_<Name>` (`USA_MKUltra_cards_l_english.yml`) = `[GetUSA_MKUltraX<Name>]`, which
answers cards 9-18. Text uses the `cwic_case_file` fonts, which remap colour codes to inks.

### Cards

| # | Title (loc) | Revealed when |
|---|---|---|
| 1 | Front Grant: The Missing Baseline | always |
| 2 | Internal Countermeasure Evaluation | `_countermeasure_introduced` or stage > 0 |
| 3 | Special Operations: Midnight Climax | `_midnight_climax_unlocked` or stage > 0 |
| 4 | Army INSCOM: The Gateway Assessment | `_gateway_assessment_unlocked` or stage > 0 |
| 5 | Continuation: MKSEARCH | stage > 0 |
| 6 | Front Grant: The Demonstration (hypnosis) | stage > 0 |
| 7 | Front Grant: The Assessment Battery (behavioral) | stage > 0 |
| 8 | Army Remit: Remote-Viewing Appraisal | `USA_mkultra_rv_stage > 0` |
| 9-18 | Early Memorandum, MKNAOMI, MKOFTEN, Bluebird/Artichoke, MKDELTA, Subproject 68, ARTICHOKE teams, Olson File, GRILL FLAME, The Mirror File | `USA_mkultra_card_<N>_revealed_trigger` (`USA_MKUltra_expansion_triggers.txt`) |
| 19-21 | Litigation Docket, Tripartite File, Personnel File | triggers in the litigation, allied and careers trigger files |

Cards 1-8 are revealed in `USA_mkultra_gui_reconcile` and in the record GUI's `visible`; cards
9-21 only through their reveal triggers.

## Adding a case-file card (card 22)

1. State: a stage variable or an unlock flag, written only by your effects.
2. `USA_MKUltra_expansion_triggers.txt`: add `USA_mkultra_card_22_revealed_trigger`, and add 22
   to `USA_mkultra_expansion_record_index_valid_trigger` and
   `USA_mkultra_expansion_record_revealed_trigger`.
3. `USA_MKUltra_expansion_effects.txt`: add the 22 block to `USA_mkultra_expansion_gui_cards`.
4. `USA_MKUltra_gui_effects.txt`: raise the clamp `max = 21` on `USA_mkultra_selected_record`.
5. Text: answer index 22 in all 14 selectors of one selector set (Y or X; the redirect chain
   needs no change) and add the loc keys. Size the boxes against the longest text.
6. Gameplay: decisions in `USA_MKULTRA_RESEARCH` with missions for timed stages; affordability
   triggers that include every scripted charge; a free slot via `USA_mkultra_assign_free_slot`
   if it uses one.
7. Lifecycle: add one sub-call to each hook it needs in
   `USA_MKUltra_expansion_hooks_effects.txt` (settle on charter closure, reconcile, slot
   states, 1980 seed, severity adjustments, final ledger).
8. Call `USA_mkultra_gui_reconcile` and `USA_mkultra_mark_gui_dirty` after every state change.
9. Add the card to `cwic_psych_debug.1` if it should show in the console preview.
10. A photograph, if a free one exists: a line in `_tools/assets/case_files/photos.tsv` (see
    Interface). Without one the sheet shows the empty mount.

A dossier inside an existing card follows steps 6-8 only. A new monthly layer gets its own
`on_monthly_USA` file gated on `USA_mkultra_enabled_trigger`, `USA_mkultra_initialized` and
`NOT USA_mkultra_feature_cutoff`.

## Allied programs (card 20)

Driven from the USA pulse (`USA_MKUltra_allied_on_actions.txt`, from 1951.5.31 while
`USA_mkultra_tripartite_live_trigger` holds). `USA_mkultra_tripartite_incidents` fires
`cwic_mkultra.718` on the USA and `cwic_tripartite.3`/`.4` on CAN and `.10`/`.11` on ENG, a day
later, each inside its `_due_trigger` window. `USA_mkultra_tripartite_catch_up` records the
historical outcome without events when a window passes. USA events 710, 712, 714 and Canadian
`.1`/`.2` are not in the events files; the catch-up writes their outcomes at the start of each
window (comment at `USA_MKUltra_allied_effects.txt:73-77`).

## Debug helpers and tests

Console events in `events/CWIC_psych_debug_events.txt` (namespace `cwic_psych_debug`; nothing
fires them; they overwrite state, so use a throwaway game):

| Event | As | Does |
|---|---|---|
| `.1` | USA | initialize, sample meters, reveal cards 16, 19, 20, 21, open the folder |
| `.2` / `.3` / `.4` | USA | open file 19 / 20 / 21 |
| `.5` | USA | close the folder |
| `.10`-`.15` | SOV | the Warsaw Pact equivalents (see `Psychotronics_Documentation.md`) |

Repository tests, run from the repository root with `python -I -B <path>`. They parse the
scripts; none is an engine simulation.

| Tool | Class | Checks |
|---|---|---|
| `_tools/intelligence/check_merge.py` | `MergeContracts` (16 tests) | runs effect ASTs: MKNAOMI/MKOFTEN archive migration and the 1970 order guards (three tests touch MKUltra), plus the espionage contracts; compares against `origin/development-branch` for changed-file BOM and assignment syntax |
| `_tools/intelligence/check_projects.py` | `ProjectContracts` (12) | Black Operations project chains only |
| `_tools/intelligence/check_release_hygiene.py` | `ReleaseHygieneTests` (14) | BOM and brace parse on changed files; no `<=`/`>=` in `check_variable`; PNG bit depth; textures and sprites (including `USA_MKUltra*` events, scripted loc and idea pictures); English loc keys for MKUltra events, decision tooltips and selectors; balanced colour codes in `USA_MKUltra*.yml`; a `# Sources:` comment above every described event; `Bibliography.md` matches the comments; every carrier aircraft unit also has `submarine_carrier_air_wing_size` (without it the AI stops the clock, found 1 December 2026); `for_each_loop` names in lower case; plus espionage checks (the museum's checks moved with it to its own branch on 2 December 2026) |
| `_tools/test_espionage_recruitment.py` | `RecruitmentTests` (15) | espionage only |

All four passed on the tree of 2026-11-30. `_tools/intelligence/sources_index.py` rebuilds
`CWIC Backup/documentation/Bibliography.md` from the `# Sources:` comments (`--check` only
compares).

## Conventions

- English localisation only; no other language has MKUltra files.
- yml files: UTF-8 with BOM, CRLF (all eleven are). Script, GUI and gfx files carry no BOM
  (the hygiene test fails a changed one that does).
- ASCII text: the mod's fonts have no en or em dash. The colour-code character (section
  sign) is the only non-ASCII character in these yml files.
- Every event with a description carries a `# Sources:` comment directly above it; detail no
  source supports is cut, inventions are marked as such in the comment.
- Side layers do not change Research Record (stated at the top of the aftermath, allied,
  litigation, reckoning and careers files). See the exceptions below.
- Effects that change state end with `USA_mkultra_clamp_variables`,
  `USA_mkultra_gui_reconcile` where cards change, and `USA_mkultra_mark_gui_dirty`.

## Known gaps

- **Research Record from side content.** `USA_MKUltra_consequences_effects.txt` adds to
  `USA_mkultra_progress` in nine choices (resolves of events 760, 770, 780, 790, 800 and 810,
  lines 151-352) and has no header claiming otherwise. Careers adds +1 every six months while
  Gottlieb is held and a slot is researching (`USA_MKUltra_careers_effects.txt:156`); its
  header documents that exception.
- **Option keys named like descriptions.** `cwic_mkultra.320.d_opt` is the fourth option of
  `.320` (`USA_MKUltra_events.txt:338`); `.320.d` is its description.
- **Flags read but set by nothing in the current script.** `USA_mkultra_mknaomi_cancelled` and
  `_mkoften_cancelled` (`USA_MKUltra_mknaomi_effects.txt`, `USA_mkultra_migrate_mknaomi_archives`)
  are read on purpose: versions before the schema change set them, and the migration turns them
  into state 9 for saves made then. `USA_mkultra_countermeasure_lessons_consumed`
  (`USA_MKUltra_gui_scripted_localisation.txt`) is read alongside `_earned`, which is set at the
  same time, so the stamp still shows.
- **State-marker flags nothing reads.** 43 flags are set and never read, for example
  `USA_mkultra_gui_initialized`, `_phase_2_migrated`, `_invoices_survived`, the `_owner_*`
  and `_unlocked` flags of cards 6-8, the reckoning and careers outcome flags (`_helms_backed`,
  `_order_verbal`, ...) and `cwic_tripartite_<N>_resolved`. Harmless; do not build on them
  without adding a reader.
- **Career ties into espionage: wired on 1 December 2026, not yet seen in game.** The three
  ties the careers design approved are now read by the espionage formulas:
  `CWIC_esp_people_tss` (0.02 with Gottlieb at TSS, 0.03 at TSD) is added to the success pool of
  assassination-family operations (`CWIC_Espionage_lifecycle_effects.txt`, mission type 7);
  `CWIC_esp_people_ci` (0.03 while Helms holds a post) is added to the counter-intelligence
  penalty of anyone operating against the United States
  (`CWIC_espionage_update_counter_intelligence`); and `USA_mkultra_castro_devices_issued` adds
  5% to the Bay of Pigs landing (token 116).
- **Missing allied events.** 710, 712, 714 and `cwic_tripartite.1`/`.2` are absent: their text
  waits on the Cooper opinion (1986), which could not be opened and has to be supplied by hand.
  Until then `USA_mkultra_tripartite_catch_up` records what happened historically.
- **Not established.** Whether the case files and header render as intended on the current
  head; that needs a game run.
