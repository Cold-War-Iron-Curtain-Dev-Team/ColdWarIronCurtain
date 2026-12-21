# Psychotronics (Soviet and Warsaw Pact) and East-West Interplay

Reference for the Eastern research layer on `mkultra-dev`, slated for CWIC 0.5. Everything
below was read from the scripts on disk; nothing here has been checked in a running game.

## Overview

Each Warsaw Pact service runs a small national psychotronics file through its own decision
category: Czechoslovakia (section, from 1967), Bulgaria (Institute of Suggestology, from
1966), East Germany (MfS security review) and Poland (statistical audit) once a Czechoslovak or
Bulgarian file has been sent or a late date passes, Hungary and Romania (from 1972). The
Soviet Union reviews the Prague file, runs its own appraisal and can convene the
**Directorate**, a shared archive whose global record, scrutiny and coordination its members
feed and spend; it closes on 1 August 1991. An optional fictional file, Project X, sits on top.
The **interplay** layer links this to the American MKUltra program (holds, leaks, briefings,
defectors) and shows on MKUltra card 18 and Directorate card 8. Every value describes the
quality and politics of an archive; the file headers state that none measures paranormal
power, and the national charters add no idea, modifier or operative of their own.

Countries: SOV, CZE, BUL, DDR, POL, HUN, ROM (all by `original_tag`), and the USA for the
interplay. The MKUltra side is in `MKUltra_Documentation.md`.

## Game rules

| Rule (file) | Options | What the code does |
|---|---|---|
| `WP_PSYCHOTRONICS_MODE` (`WP_Psychotronics_game_rules.txt`) | `DEFAULT` Historical, `WP_PSYCHOTRONICS_OFF` | Off makes every `<TAG>_psych_enabled_trigger` (CZE, DDR, BUL, POL) and `WP_psych_historical_network_enabled_trigger` (HUN, ROM, membership, the Directorate) false: no national file initializes, the Directorate cannot be formed, and the register shows only cards 1 and 8. |
| `SOV_PSYCHOTRONICS_MODE` (`SOV_Psychotronics_game_rules.txt`) | `DEFAULT` Historical, `SOV_PSYCHOTRONICS_OFF` | Off makes `SOV_psych_enabled_trigger` false: no Soviet file, no Directorate, and `CWIC_interplay_enabled_trigger` false (the American interplay briefings still read only the USA side). |
| `SOV_PROJECT_X_MODE` (`SOV_Project_X_game_rules.txt`) | `DEFAULT` Off, `SOV_PROJECT_X_ON` | On enables Project X (`SOV_project_x_enabled_trigger`): the anomaly record and bar, card 9, the Project X decisions and the wind-down decision. Nothing in the historical charters checks it. |

## How it starts

National files initialize on `on_startup` and again on each country's `on_monthly_<TAG>`, so a
country that turns communist later still gets its file:

| Country | Initializes when | Category |
|---|---|---|
| CZE | communism, after 1966.12.31 | `WP_PSYCHOTRONICS` "Psychotronics Section" |
| BUL | communism, after 1965.12.31 | `BUL_PSYCHOTRONICS` "Institute of Suggestology" |
| DDR | communism and `DDR_psych_file_ready_trigger` (CZE or BUL file sent, or after 1969.12.31) | `DDR_PSYCH_WATCH` |
| POL | communism and `POL_psych_file_ready_trigger` (file sent, or after 1974.12.31) | `POL_PSYCH_WATCH` |
| HUN, ROM | communism, after 1971.12.31 | `HUN_PSYCHOTRONICS`, `ROM_PSYCHOTRONICS` |
| SOV | KGB, KGB_Improved or MGB idea, after 1964.12.31, and the Prague file ready (CZE or BUL file sent, or after 1968.1.1) | `SOV_PSYCHOTRONICS` "Psychotronic Appraisal" |

- **Directorate.** SOV takes `SOV_psych_convene_directorate` when
  `SOV_psych_can_form_directorate_trigger` holds (state 0, a file sent or ready in Prague or
  Sofia, or after 1971.12.31). While the Directorate runs, `on_monthly_SOV` calls
  `WP_psych_invite_eligible_members`, which sends `cwic_wp_directorate.1` once to each member that
  is communist and in a faction with SOV (`WP_psych_joint_eligible_trigger`).
- **1980 start** (`cwic_bookmark_1980_start`): `<TAG>_psych_seed_1980` for SOV, CZE, DDR, BUL
  and POL; `WP_psych_seed_1980_global` from SOV's `on_startup` (Directorate active, record 50);
  `WP_psych_seed_1980_member` from `WP_Psychotronics_directorate_on_actions.txt` for every
  member, which needs that global state already set. The member seed therefore depends on
  `SOV_Psychotronics_on_actions.txt` running first; the two files sort in that order, but the
  order was not checked in a game.
- **1949 start:** nothing exists until the dates above.
- **End.** After 1991.8.1 `on_monthly_SOV` archives a running Directorate
  (`cwic_wp_directorate.22`), closes the Soviet charter and fires `cwic_sov_psych.4`.
  `cwic_sov_psych.10` can still follow after 1994.7.16.
- **Annexation** of SOV or a member runs `WP_psych_handle_annexed_country` (`on_annex`, FROM).

Dated Soviet events (`SOV_psych_monthly_incidents`): `.5` 1973.11-1979, `.6` 1978.10-1981,
`.7` 1983.2-1985, `.8` 1989.10.15-1991.8.1, `.9` 1991.5.1-1991.7.4, `.10` after 1994.7.16;
`.3` after 1986.1.1 while the charter is active. CZE gets `cwic_wp_psych.3` when Prague Spring
begins; BUL `cwic_wp_psych.7` after 1981.7.21.

## Directorate mechanics

| Global | Range | Meaning in code |
|---|---|---|
| `global.WP_psych_directorate_state` | 0-4 | 0 not formed, 1 organizing, 2 active, 3 under review, 4 archived |
| `global.WP_psych_record` | 0-100 | contributions; > 24 opens the second dossier wave (HUN, ROM, DDR and POL work for members), > 49 allows the integrated assessment |
| `global.WP_psych_scrutiny` | 0-100 | > 49 moves state 2 to 3; > 74 starts the funding crisis (`cwic_wp_directorate.20`) once |
| `global.WP_psych_coordination` | 0-100 | joint work needs > 29; > 69 adds +2 record per shared dossier |
| `global.WP_psych_review_slot` | 0-9 | central appraisal slot: 1 integrated assessment, 9 Project X |
| `global.WP_psych_anomaly_record` | 0-100 | Project X only; the prototype needs 30 |

`WP_psych_evaluate_thresholds` applies the thresholds after every contribution. Each member's
archive is imported once (`WP_psych_contribute_<TAG>_archive`, `_share_<TAG>_archive`,
one-time global flags `WP_psych_<TAG>_record_imported` / `_share_imported`). Members may start
joint work only through `WP_psych_can_start_joint_work_trigger` (state 2, scrutiny < 50,
coordination > 29, no funding crisis).

**Project X** (`SOV_project_x_stage`): 1 established, 2 screening, 3 screened, 4 resonance,
5 resonance done, 6 prototype, 7 awaiting `cwic_wp_directorate.30`, 8 contained or operational
(a 730-day idea each; the operational branch fires `.31`), 9 terminated.
`SOV_project_x_wind_down` (`SOV_Project_X_extra_decisions.txt`) ends a stage-5 file whose
anomaly record stays below 30.

## Interplay (Phase 5)

`CWIC_psych_interplay_on_actions.txt` runs `CWIC_interplay_reconcile` from the USA's monthly
pulse while `CWIC_interplay_enabled_trigger` holds (USA initialized and before its 1999 cutoff,
SOV enabled), and `CWIC_interplay_moscow_files_check` every month.

| Global | Range | Meaning |
|---|---|---|
| `global.CWIC_interplay_west_holds` / `_east_holds` | 0-3 | documented leverage on the other side |
| `global.CWIC_interplay_west_leaks` / `_east_leaks` | 0-2 | leaks spent |
| `global.CWIC_interplay_mirror_race` | 0-5 | mutual alarm; raised by briefings |

- 1972.6.30: `cwic_interplay.1` (the DIA report) and `CWIC_interplay_file_opened`, which
  reveals MKUltra card 18 (`CWIC_interplay_file_open_trigger`).
- Holds come from debriefing defectors (USA), the rezidentura (SOV, needs an active American
  charter with exposure > 39) and compiling Church and Senate disclosures (SOV). The native
  operation `operation_exfiltrate_defector` calls `CWIC_interplay_defector_exfiltrated`
  (`common/operations/CWIC_cold_war_operations.txt:769` and `:819`).
- Leaks and releases cost the other side. The layer writes American exposure and harm,
  `SOV_psych_scrutiny`, and the Directorate's scrutiny and coordination; Directorate globals
  move only for a running Directorate member (`WP_psych_extra_directorate_member_trigger`).
- Decisions: five in `USA_MKULTRA_RESEARCH` and five in `SOV_PSYCHOTRONICS`
  (`CWIC_psych_interplay_decisions.txt`). The Soviet five live in a category hidden once
  `SOV_psych_charter_state = 2`.
- The header comments state that nothing in this layer moves research, Research Record,
  proof or dossier progress; the writes found in `CWIC_psych_interplay_effects.txt` agree.

## Files

| Folder | File | Holds |
|---|---|---|
| decisions | `WP_Psychotronics_decisions.txt` | 22: CZE section, BUL institute, DDR review, POL audit |
| | `WP_Psychotronics_directorate_decisions.txt` | 29: open records, convene and run the Directorate, integrated assessment, Project X, HUN and ROM files |
| | `WP_Psychotronics_extra_decisions.txt` | 1: Moscow's request for the Hungarian report |
| | `SOV_Psychotronics_decisions.txt` | 7: Prague file, demonstration, foreign assessment, close |
| | `SOV_Project_X_extra_decisions.txt` | 1: Project X wind-down |
| | `CWIC_psych_interplay_decisions.txt` | 10 interplay decisions (5 USA, 5 SOV) |
| decisions/categories | `WP_Psychotronics_categories.txt`, `_directorate_categories.txt`, `SOV_Psychotronics_categories.txt` | the seven categories above plus `WP_PSYCH_DIRECTORATE` (with `scripted_gui = WP_Psychotronics_header_gui`) |
| game_rules | `WP_Psychotronics_game_rules.txt`, `SOV_Psychotronics_game_rules.txt`, `SOV_Project_X_game_rules.txt` | the three rules |
| ideas | `WP_Psychotronics_ideas.txt` | BUL training, DDR procedures, two Project X ideas |
| | `WP_Psychotronics_consequence_ideas.txt`, `_extra_ideas.txt` | timed consequence spirits; cooled Soviet exchange |
| | `CWIC_psych_interplay_ideas.txt` | Soviet and Western disclosure ideas |
| on_actions | `SOV_Psychotronics_on_actions.txt` | SOV startup, monthly, 1991 epilogue |
| | `WP_Psychotronics_on_actions.txt` | CZE, DDR, BUL, POL startup and monthly |
| | `WP_Psychotronics_directorate_on_actions.txt` | HUN, ROM, 1980 member seeds, annexation |
| | `WP_Psychotronics_extra_on_actions.txt` | clocks for events `.21`, `.25`, `.27` |
| | `CWIC_psych_interplay_on_actions.txt` | interplay pulse (USA) |
| opinion_modifiers | `WP_Psychotronics_opinion_modifiers.txt` | file shared / withheld |
| scripted_effects | `WP_Psychotronics_effects.txt` | CZE, DDR, BUL, POL national files and 1980 seeds |
| | `WP_Psychotronics_directorate_effects.txt` | Directorate, HUN, ROM, POL audit, DDR review, Project X, GUI state, migration and reconcile (1,520 lines) |
| | `WP_Psychotronics_extra_effects.txt` | consequences for `.20`, `.21`, `.25`, `.27` |
| | `WP_Psychotronics_consequence_effects.txt` | timed-spirit and Moscow-note helpers |
| | `SOV_Psychotronics_effects.txt` | Soviet file, incidents, epilogue |
| | `CWIC_psych_interplay_effects.txt` | interplay |
| scripted_triggers | `WP_Psychotronics_triggers.txt`, `_directorate_triggers.txt`, `_extra_triggers.txt`, `SOV_Psychotronics_triggers.txt`, `CWIC_psych_interplay_triggers.txt` | enable, eligibility and stage gates |
| scripted_guis | `WP_Psychotronics_gui.txt` | Directorate folder, record sheet, category header |
| | `WMD_Tab_case_files.txt` | the folder tab on the WMD window (shared with MKUltra) |
| scripted_localisation | `WP_Psychotronics_gui_scripted_localisation.txt` | 13 card and status selectors |
| | `SOV_Psychotronics_scripted_localisation.txt` | source and epilogue notes |
| | `CWIC_psych_interplay_scripted_localisation.txt` | ledger sentence for MKUltra `.880`, Soviet note |
| events | `WP_Psychotronics_events.txt` | `cwic_wp_psych.1`-`.9` (national files; no `fire_only_once`) |
| | `WP_Psychotronics_extra_events.txt` | `cwic_wp_psych.20`, `.21`, `.25`, `.27` |
| | `WP_Psychotronics_directorate_events.txt` | `cwic_wp_directorate.1`-`.31` (14 events) |
| | `SOV_Psychotronics_events.txt` | `cwic_sov_psych.1`-`.10` |
| | `CWIC_psych_interplay_events.txt` | `cwic_interplay.1`-`.61` (15 events) |
| | `CWIC_tripartite_events.txt` | Canadian and British events driven from the MKUltra pulse; see `MKUltra_Documentation.md` |
| | `CWIC_psych_debug_events.txt` | console helpers (below) |
| interface | `WP_Psychotronics_gui.gui` | windows (below) |
| | `CWIC_case_files.gfx`, `CWIC_psych_bars.gfx` | Soviet folder textures, fonts, `GFX_WP_psych_bar` |
| localisation/english | `WP_Psychotronics_l_english.yml`, `_directorate_`, `_extra_`, `_consequence_`, `SOV_Psychotronics_l_english.yml`, `CWIC_psych_interplay_l_english.yml`, `CWIC_psych_expansion_l_english.yml` | all text; the last holds four keys (two tech-bonus names, the wind-down decision) |

## State

Per country (prefix `<TAG>_psych_`):

| Pattern | Countries | Written by | Read by |
|---|---|---|---|
| `_initialized` (flag) | all seven | `_initialize`, `_seed_1980` | monthly hooks, categories |
| `_record`, `_scrutiny` | SOV, CZE, BUL, DDR, POL | national effects | national gates, text |
| `_charter_state` (0 none, 1 active, 2 closed) | SOV, CZE, BUL | open/close effects | categories, gates |
| `_demo_stage`, `_slot` | SOV, CZE, BUL | stage effects | decisions, GUI |
| `_note_state`, `_slot` | DDR, POL | initialize (1), directorate effects (2-7) | decisions, GUI |
| `_dossier_stage`, `_slot` | HUN, ROM | directorate effects | categories (visible while stage 1-3) |
| `SOV_psych_integrated_stage`, `SOV_project_x_stage` | SOV | directorate effects | Directorate decisions, GUI |

Shared flags: `WP_psych_directorate_participant`, `WP_psych_archive_access`,
`WP_psych_directorate_invited` (country); `WP_psych_global_initialized`,
`WP_psych_second_dossier_wave_open`, `WP_psych_funding_crisis_active` / `_fired` /
`_resolved`, `WP_psych_<TAG>_dossier_cancelled`, `cwic_cze_psych_file_sent`,
`cwic_bul_psych_file_sent`, `cwic_psychotronic_claims_circulating` (global). In all, 203 flags
with these prefixes and the `CWIC_interplay_` prefix.

GUI (per country): `WP_psych_dashboard_open`, `WP_psych_selected_record` (0-9),
`WP_psych_record_file_open`, `WP_psych_gui_dirty`, array `WP_psych_dossier_index_array`.

## Interface

| Scripted GUI | File | Window | Notes |
|---|---|---|---|
| `WP_Psychotronics_dashboard_gui` | `WP_Psychotronics_gui.txt` | `WP_Psychotronics_dashboard_window` | the folder; visible with `WP_psych_has_archive_access_trigger`; `dirty = WP_psych_gui_dirty` |
| `WP_Psychotronics_record_file_gui` | same | `WP_Psychotronics_record_file_window` | child of the dashboard; records 1-9, 9 only with Project X |
| `WP_Psychotronics_header_gui` | same | `WP_Psychotronics_header_window` | `context_type = decision_category`; record, scrutiny, coordination and (Project X) anomaly bars |
| `WP_Psychotronics_wmd_tab_gui` | `WMD_Tab_case_files.txt` | `WP_Psychotronics_wmd_tab_window` | child of `WMD_tab_menu`; visible while `show_wmd = 1` |

The folder also opens from the decision `WP_psych_open_directorate_records`.

**Child GUIs and file order.** A child (`parent_scripted_gui`) is only attached if its file is
read after the parent's, and files in `common/scripted_guis` are read in name order. That is
why the WMD tabs live in `WMD_Tab_case_files.txt`, which sorts after `WMD_Tab.txt`. The record
sheet's parent is defined above it in the same file.

**The sheet is a printed form.** Its texture (`sov_archive_sheet.png`, drawn by `New-FormSheet 'archive'` in
`_tools/assets/case_files/make_case_file_art.ps1`) carries the boxes, the rules and their
captions; the window types the values into them, so the positions in the `.gui` file and in
`New-FormSheet` have to move together. The particulars are three boxes (file number, stage, owner) with Russian captions; the first two sections run beside the photograph and the four lower ones each stand under a printed hairline. Check a change with
`python -I -B _tools/gui_preview/lint_fit.py WP_Psychotronics_gui.gui`.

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

Cards (`WP_psych_gui_reconcile`): 1 Soviet Central Appraisal and 8 Western Threat Assessment
always; 2 Czechoslovak, 3 Bulgarian, 4 Polish, 5 Hungarian, 6 Romanian, 7 East German while
the WP rule is on; 9 Project X with its rule. Text comes from the 13 `GetWPPsych*` selectors in
`WP_Psychotronics_gui_scripted_localisation.txt`, keyed on
`WP_psych_dossier_index_array^WP_psych_dossier_index` (register) or `WP_psych_selected_record`
(sheet).

## Adding a national file (a tenth card)

1. Rule gate: `<TAG>_psych_enabled_trigger` reading `WP_PSYCHOTRONICS_MODE` (or reuse
   `WP_psych_historical_network_enabled_trigger`, as HUN and ROM do).
2. Effects: `<TAG>_psych_initialize`, `_clamp_variables`, `_seed_1980`, stage effects with
   one-time flags, and a cancel effect.
3. Hooks: an `on_startup` block and an `on_monthly_<TAG>` block that initializes and calls
   `WP_psych_reconcile_country`; add the tag's clamp to `WP_psych_reconcile_country`.
4. Category and decisions: `allowed = { original_tag = <TAG> }`, missions for timed stages,
   joint-work gates through `WP_psych_can_start_joint_work_trigger`.
5. Directorate: add the tag to `WP_psych_is_member_tag_trigger`, the `WP_PSYCH_DIRECTORATE`
   `allowed` list, `WP_psych_invite_eligible_members`, `WP_psych_accept_directorate`,
   `WP_psych_cancel_all_member_work`, `WP_psych_handle_annexed_country`,
   `WP_psych_seed_1980_member`, and `WP_psych_import_legacy_archives` if it has legacy state;
   write `WP_psych_contribute_<TAG>_archive` / `_share_<TAG>_archive` on the existing pattern.
6. GUI: add the index in `WP_psych_gui_reconcile`, raise the clamp `max = 9`, change the record
   sheet's `< 10` in `WP_Psychotronics_gui.txt`, answer the index in all 13 selectors, add
   `WP_psych_dossier_<N>_title`.
7. Text: `# Sources:` above each described event; English loc only.
8. Interplay needs no change: `CWIC_interplay_eastern_defector_source_trigger` already accepts
   any running Directorate member as a defector's home country.

## Historical archive files (10-13)

Files 10 and up are historical files in the shared register, not research claims. They move
no Research Record and confirm nothing paranormal: 10 Punitive Psychiatry (SOV), 11 Zersetzung
(DDR, on `on_monthly_DDR`), 12 the Moscow Signal (SOV) and 13 Duga, the Woodpecker (SOV).

- Files: `SOV_Psychotronics_archive_*` (triggers, effects, events, on_actions, scripted loc,
  English loc). Namespace `cwic_sov_archive`.
- Gate: `SOV_archive_enabled_trigger` (the Soviet layer enabled and initialized), checked in
  `on_monthly_SOV`, which calls `SOV_archive_monthly`.
- Reveal: the global flag `WP_psych_archive_10_revealed`, since the register is shared by every
  member. `WP_psych_gui_reconcile` adds the index when it is set.
- Events, each inside a dated window: file 10 `.1`-`.3` (Honolulu 1977, Vienna 1983, Athens
  1989); file 11 `.4`-`.6` (Directive 1/76, Juergen Fuchs 1976-77, Erfurt December 1989);
  file 12 `.7`-`.8` (the beam strengthened 1975, disclosure February 1976); file 13 `.9`-`.10`
  (the Woodpecker 1976, the end in 1989). A window that
  passes with no choice records the historical outcome by date, so the sheet always tells the
  true story.
- Effects: Political Power and Scrutiny only. Defensive options add Scrutiny and give
  nothing back; honest options cost Political Power and lower Scrutiny.
- Sheet: for files 10-13 the six headings read THE FILE, WHAT WAS DONE, DOCUMENTED AND
  DISPUTED, HUMAN COST, SOURCES and DISPOSITION (`GetWPPsychHeader*` in
  `SOV_Psychotronics_archive_scripted_localisation.txt`); files 1-9 keep theirs.

## Debug helpers and tests

`events/CWIC_psych_debug_events.txt` (namespace `cwic_psych_debug`, console only; it
overwrites state):

| Event | As | Does |
|---|---|---|
| `.10` | SOV | initialize globals, Directorate active (state 2, record 46, scrutiny 22, coordination 55), grant access, open the folder |
| `.11` | any member with access | open file 2 (Czechoslovak) |
| `.12` | same | open file 8 (Western Threat Assessment) |
| `.15` | any | close the folder |
| `.29`-`.32` | any member with access | reveal file 10, 11, 12 or 13 with its historical outcome and open it |
| `.1`-`.5` | USA | MKUltra (see `MKUltra_Documentation.md`) |

Repository tests (run from the repository root with `python -I -B <path>`; static checks, not
an engine run):

| Tool | Class | Checks for this layer |
|---|---|---|
| `_tools/intelligence/check_release_hygiene.py` | `ReleaseHygieneTests` (14) | BOM and braces on changed files; sprites in `WP_Psychotronics*` events and scripted loc; English loc keys for `WP_Psychotronics*` events, decisions and selectors; balanced colour codes in `WP_Psychotronics*.yml`; no `fire_only_once` in `WP_Psychotronics_events.txt` or on `cwic_wp_directorate.23`; the defector hook present in the LaR operations; a `# Sources:` comment above every described event of `WP_Psychotronics*`, `SOV_Psychotronics*`, `CWIC_psych_interplay*`, `CWIC_tripartite*`; `Bibliography.md` matches those comments |
| `_tools/intelligence/check_merge.py` | `MergeContracts` (16) | MKUltra and espionage only |
| `_tools/intelligence/check_projects.py`, `_tools/test_espionage_recruitment.py` | | espionage only |

All passed on the tree of 2026-11-30. `python -I -B _tools/intelligence/sources_index.py`
rebuilds `CWIC Backup/documentation/Bibliography.md`; add `--check` to compare only.

## Conventions

- English localisation only; there are no other-language files for this layer.
- yml: UTF-8 with BOM and CRLF (all seven files are). Scripts carry no BOM.
- ASCII text; the fonts lack en and em dashes. Only the colour-code and icon-code characters
  appear as non-ASCII in these yml files. Some script comments contain an en dash
  (`CWIC_psych_interplay_*.txt` headers); comments are not drawn.
- `# Sources:` comment above every described event; unsourced detail is cut.
- No psychotronics content changes a Research Record (stated in
  `WP_Psychotronics_consequence_ideas.txt`, `CWIC_psych_interplay_effects.txt` and
  `_triggers.txt`); the writes found agree.
- Multi-country events carry no `fire_only_once`; per-country guard flags are used instead.

## Known gaps

- **Unreachable legacy events.** `cwic_wp_psych.5` and `.8` are fired only by the scripted
  effects `DDR_psych_file_watch_note` and `POL_psych_file_watch_note`
  (`WP_Psychotronics_effects.txt:262-272`, `:527-537`), which nothing calls. The decisions of
  the same names call `DDR_psych_start_security_review` and `POL_psych_start_audit` instead,
  and the effects require `note_state = 0` while `_initialize` sets 1.
- **Option key named like a description.** `cwic_wp_psych.27.d` is the fourth option of `.27`
  (`WP_Psychotronics_extra_events.txt:165`); the descriptions are `.d_rigorous` and `.d_sponsor`.
- **Flags nothing reads.** 28 flags are set and never read. Thirteen are marked
  `# state marker; intentionally unread` (for example `SOV_psych_assessment_filed`,
  `POL_psych_audit_paid`, the `SOV_project_x_*` result flags, `WP_psych_gui_initialized`). The
  other fifteen carry no such note: `CWIC_interplay_debrief_fabricated`, `_dia_circulated`,
  `_dia_returned`, `_rezidentura_failed`, `_sov_candid`, `_sov_denounced`,
  `_sov_inflated_gap`, `_us_candid`, `_us_inflated_gap`, `_us_rebutted`,
  `POL_psych_method_classified`, `WP_psych_formal_review_active`,
  `WP_psych_moscow_note_smoothed`, `_moscow_note_stood`, `WP_psych_withdrawn`.
- **Startup order.** The 1980 member seed depends on the Soviet global seed having run in an
  earlier `on_startup` file (see How it starts); not verified in game.
- **Not established.** Whether the Directorate folder renders correctly on the current head.
