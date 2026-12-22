# Maintaining Private Military Affairs

Start here for a mercenary task in CWIC, whether you are a contributor, Claude, Codex or another coding assistant. The [player guide and scripting API](../../docs/mercenaries.md) describe the design. The [roadmap](ROADMAP.md) tracks open work, acceptance criteria and evidence. This file explains how to change the implementation.

## Starting a session

1. Check `git status --short --branch` and `git log -1 --oneline` from the repository root. The original implementation is `fe25ab8d95` on `mercenaries-dev`. Use that revision as a reference when comparing checkouts. Follow the user's requested branch and preserve unrelated edits.
2. Locate [the core effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/Mercenaries.txt) and [the generator](build.py). If either is missing, check the selected revision before recreating files. For a specific assignment, work on that request. For an open-ended continuation, pick the first applicable unchecked roadmap item and read its completion criteria.
3. Identify the source file below. Run the relevant baseline checks, make the smallest coherent change, regenerate affected outputs and repeat the checks. Record any remaining engine checks in the handoff.

### Example request for Claude or Codex

Adapt the branch and task ID to the assignment. This example targets the first open issue on the original feature branch.

> Work on `mercenaries-dev` in the CWIC checkout. Read `_tools/mercenaries/README.md`, `_tools/mercenaries/ROADMAP.md` and `docs/mercenaries.md`. Take M1.1 only. Reproduce the prototype bug, add a failing regression, fix the relevant effects and rerun the checks available in this checkout. Record the result and any remaining native checks in the roadmap. Leave the game closed and the changes local for review.

## Which file should I edit?

The mod root is [Cold War Iron Curtain](../../Cold%20War%20Iron%20Curtain/). Paths in the two tables are relative to that directory unless linked directly. HOI4 loads the mod files. Python is only used during development.

### Handwritten game scripts

Most logic lives in [common/scripted_effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/). The suffixes below identify files named `CWIC_Mercenaries_<suffix>.txt`.

| Area | Source | First symbols to inspect |
|---|---|---|
| Founding, national payments, payroll, company totals | [Mercenaries.txt](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/Mercenaries.txt) | `cwic_merc_setup`, `cwic_merc_establish_company`, `cwic_merc_national`, `cwic_merc_monthly_company` |
| Eligibility, caps, opposing clients, intelligence access | [common/scripted_triggers/CWIC_Mercenaries.txt](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Mercenaries.txt) | `cwic_merc_job_valid`, `cwic_merc_ready`, `cwic_merc_can_sign`, `cwic_merc_network` |
| Office, state selection, construction, regional briefs | [management](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_management.txt) | `cwic_merc_open`, `cwic_merc_refresh`, `cwic_merc_campaigns` |
| Personnel, squads, recovery, splits, development | [personnel](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_personnel.txt) | `cwic_merc_add_specialist`, `cwic_merc_recover`, `cwic_merc_split`, `cwic_merc_progress` |
| Vehicle records and repairs | [fleet](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_fleet.txt) | `cwic_merc_find_vehicle`, `cwic_merc_receive_vehicle` |
| Offers, signature, payments, duration and renewal | [market](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_market.txt) | `cwic_merc_offer_contract`, `cwic_merc_start_contract`, `cwic_merc_tick`, `cwic_merc_renew` |
| Outcomes, return of assets, refunds, reports | [results](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_results.txt) | `cwic_merc_resolve`, `cwic_merc_reward`, `cwic_merc_return`, `cwic_merc_end_contract` |
| Historical availability, AI budgets, bidding | [ai](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_ai.txt) | `cwic_merc_registry`, `cwic_merc_ai_budget`, `cwic_merc_ai_week`, `cwic_merc_ai_month` |
| Focus rewards, embargo, Kahle Brigade | [content](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_content.txt) | `cwic_merc_contacts`, `cwic_merc_dismiss`, `create_GDR_communist_mercenary_group` |
| What each decision and event option does, the lists the register shows | [orders](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_orders.txt) and [its triggers](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Mercenaries_orders.txt) | `cwic_merc_d_order`, `cwic_merc_d_engage`, `cwic_merc_d_answer`, `cwic_merc_d_send`, `cwic_merc_d_found`, `cwic_merc_d_bars`, `cwic_merc_d_register_lists` |
| Startup, clocks, war, peace and annexation | [common/on_actions/CWIC_Mercenaries.txt](../../Cold%20War%20Iron%20Curtain/common/on_actions/CWIC_Mercenaries.txt) | Daily employer tick, weekly registry and AI, monthly company and campaign updates |

The files named `CWIC_Mercenaries.txt` under `common/game_rules`, `common/dynamic_modifiers` and `common/opinion_modifiers` are also handwritten. Existing focus hooks live in `common/national_focus` in `BFR_60s.txt`, `COG_60s.txt`, `DOM_49.txt`, `GDR_1953_Dahlem.txt` and `RHO_Smith_1965.txt`. Preserve the existing national formations and East German civilian route.

### Generated game files

Edit the Python source and regenerate. A manual fix to any output in this table disappears on the next build.

| Source in this folder | What it controls | Outputs |
|---|---|---|
| [catalogue.py](catalogue.py) and [common.py](common.py) | Stable item order, IDs, fees, names, localization and shared script helpers | Used by the generators below |
| [tables.py](tables.py) | Quotes, development, promotions, prerequisites, locked unit packages, deployment and removal | `common/scripted_effects/CWIC_Mercenaries_tables.txt`, `common/scripted_triggers/CWIC_Mercenaries_tables.txt`, **`common/scripted_effects/CWIC_Mercenaries_field.txt`**, `common/units/CWIC_Mercenaries.txt` |
| [desk.py](desk.py), [roster.py](roster.py), [trading.py](trading.py) | Navigation and HQ, personnel through research, contracts through archives | `interface/CWIC_Mercenaries.gui`, `common/scripted_guis/CWIC_Mercenaries.txt`. This is the first, ten-tab desk. It is being replaced by the two modules below and stays reachable from one decision until they cover all of it. |
| [decisions.py](decisions.py) | The two decision categories, every decision, and events 20 to 25 that the decisions open | `common/decisions/CWIC_Mercenaries.txt`, `common/decisions/categories/CWIC_Mercenaries.txt`, `events/CWIC_Mercenaries_orders.txt` |
| [register.py](register.py) | The headers under the two categories, the read-only company register and its tab on the Black Operations window | `interface/CWIC_Mercenaries_register.gui`, `common/scripted_guis/Mercenaries_register.txt` (named to load after `IC_Espionage_Expansion.txt`, which holds the parent window), `gfx/interface/cwic_mercenaries/{register,row,report,folder}.dds` |
| [art.py](art.py) | Compound, emblems, controls and references to CWIC portraits | `gfx/interface/cwic_mercenaries/*.dds`, `interface/CWIC_Mercenaries.gfx`. The portraits under `gfx/leaders/_espionage` are existing dependencies. |
| [build.py](build.py) | Build order, events 1 to 16, story text and collection of English strings and scripted texts from every module | `events/CWIC_Mercenaries.txt`, `common/scripted_localisation/CWIC_Mercenaries.txt`, `localisation/english/CWIC_Mercenaries_l_english.yml` with UTF-8 BOM. A dollar sign in a string is written `$$`, as the game needs. |

### Decisions first

Play happens in decisions and events. A window only shows. This is the team's interface rule (2026-11-30) and the reason for the rebuild that began on 2026-12-21.

- Every `complete_effect` and every event option calls one `cwic_merc_d_*` effect from the handwritten orders file, with the choice in `cm_pick`. [simulate.py](simulate.py) can then test it. Put no logic in [decisions.py](decisions.py).
- A decision opens its event at once, also while the game is paused. An event shows five options at most: the frame has no room for a sixth. Gate the options so that no state of the ledgers offers more.
- The staff proposes the team for a job (`cwic_merc_d_propose`, three packages). Choosing one officer, squad and vehicle by hand was given up with the old desk.
- Name only icon-sized sprites as a decision's `icon`. The game draws the sprite at its full size, and `GFX_decision_mercenaries` is a 500 by 250 picture.
- A targeted decision (`target_array`) appears a game day after its target qualifies and is listed after the category's other decisions. A country is not offered itself as a target.
- One scripted window per register page. A window nested inside another ignores its own `visible`.

## How a contract moves between countries

| Step | Country in scope | State to check |
|---|---|---|
| Post | Employer | `cm_phase` goes from 0 (idle) to 1 (open). Reserve the fee in `cm_escrow`, increment `cm_serial` and add the employer to `global.cm_board` for up to 30 days. |
| Preview and sign | Sponsor | `cwic_merc_read_offer` copies the serial to `cm_seen`. Recheck the live employer, serial, invitation, eligibility and resources at signature. Reject stale offers before spending. |
| Mobilize | Employer | `cwic_merc_activate` removes the board entry, sets phase 2 and pays the first installment. A sponsored order stores `cm_provider`, `cm_bound`, `cm_officer`, optional `cm_aide`, `cm_asset` and `cm_serial_no`. Independent firms use `cm_vendor` and the global busy flag. |
| Serve | Employer | `cwic_merc_tick` owns the remaining days. Field jobs count the dedicated battalions. A valid final-month renewal funds an extra term and settles the old one. |
| Close | Employer, then sponsor for asset return | `cwic_merc_end_contract` uses phase 3 during active settlement. `cwic_merc_return` reads the employer through `PREV`. Release the stored deployment, refund the unearned balance and return to phase 0. Repeated closure must have no further effect. |

### Compatibility and accounting

- The board stores employer references. Each employer has one order. A sponsor tracks up to four active clients in `cm_clients`. A domestic contract exercises both roles in the same country. Test this separately from a foreign pair.
- Keep company amounts in millions. Pass signed national transfers through `cwic_merc_national` which converts to billions for `cwic_change_money` or uses political power with the economy off. For a closed contract, all funded terms combined must equal payments plus refunds. Deduct the company's deployment costs separately. Keep preview effects such as `mercenary_calc` free of payments and clock updates.
- Keep the original indices for personnel, squads, vehicles and reports. These arrays start at zero. Each row spans several arrays. Use status fields for retirement, death or loss. Settlement uses the dispatch records even when the player has since changed the selection.
- Most catalog IDs start at one. Append new entries and check explicit ID limits, cycles, array initialization and migration of existing saves. Independent IDs 9 and above can already belong to splinter companies. Reserving another historical ID requires a migration strategy. Check `cm_version_1` and `cm_registry_1` before changing startup data.
- Keep Black Operations and company personnel separate. The sponsor queries `cwic_esp_has_service` and `cwic_esp_network_at_least` for covert work. Test ordinary contracts with espionage unavailable.
- Keep a field formation tied to its employer, dedicated template and `cm_detachment_1` through `cm_detachment_4`. IDs 881901–881904 are generated in [tables.py](tables.py). Verify concurrent clients and cleanup in the engine before declaring these IDs safe across countries.

## Checks from the repository root

### Code-only checkout

This subset runs with Python and the repository's [Clausewitz parser](../intelligence/pdx_parse.py). It needs no portraits, DDS files, Pillow or game installation.

```sh
python -B _tools/mercenaries/test_mercenaries.py Transactions Sources.test_all_files_and_api Sources.test_legacy_units_isolated
```

It skips `Sources.test_rendering_contract`, which checks texture paths as well as interface bindings. The full generator also compares DDS bytes in check mode. Report those checks as pending when assets are absent. If a generator changed, identify the outputs that still need regeneration in a full checkout. Keep the checkout's asset policy intact.

### Full local checkout

Use Python 3.12 with Pillow. Run the first command **only when intentionally regenerating** after a generator change. It writes all generated outputs. Review the resulting file list, including untracked files.

```sh
python -B _tools/mercenaries/build.py
git status --short
```

For verification, run the read-only generator comparison, full mercenary suite and existing intelligence checks.

```sh
python -B _tools/mercenaries/build.py --check
python -B _tools/mercenaries/test_mercenaries.py
python -B _tools/intelligence/check_merge.py
git diff --check
```

For a GUI change, set `HOI4_DIR` to the local game installation if the previewer's default differs. These PowerShell commands use the offline renderer.

```powershell
python -I -B _tools/gui_preview/lint_fit.py CWIC_Mercenaries.gui
python -I -B _tools/gui_preview/lint_fit.py CWIC_Mercenaries_register.gui
python -B _tools/gui_preview/render_mercenaries.py "$env:TEMP\cwic-merc-register"
python -B _tools/mercenaries/preview.py "$env:TEMP\cwic-merc-desk"
```

Inspect `page0.png` for founding and `page1.png` through `page10.png` in tab order. Check the missing-sprite list, clipping and the meaning of the displayed values. [preview.py](preview.py) supplies sample data. [simulate.py](simulate.py) interprets selected effects with controlled inputs. Neither exercises actual HOI4 scheduling, save files, combat or multiplayer. [render_mercenaries.py](../gui_preview/render_mercenaries.py) draws the register pages, both category headers and the Black Operations tab the same way.

### Native fixtures

Two scripts write run-only mods for an authorized isolated playtest. Neither is part of CWIC, and both expect an isolated copy of the game and of the mod at the paths named at the top of [fixture.py](fixture.py). [fixture.py](fixture.py) drives the lifecycle from a daily on_action and writes one `CWIC_MERCFX` line per check to `game.log`. [fixture_ui.py](fixture_ui.py) prepares a campaign for clicking through the decisions (`--tag` names the country played) and writes that country's ledger every day as `CWIC_MERCUI`. Check `system.log` for the expected active mod count before trusting a run: the game drops a mod whose descriptor name repeats another's without an error.

## Finishing a task

For a behavior change, add a regression in [test_mercenaries.py](test_mercenaries.py) and update [the public guide](../../docs/mercenaries.md) if a player or content author would notice. For a new regional brief, check `cwic_merc_campaigns`, `cwic_merc_job_valid`, `cwic_merc_reward`, the AI choice and the generated event text together. Test both the normal outcome and the situation ending early.

Use the [roadmap evidence record](ROADMAP.md#recording-results) to report the tested revision, changes, commands, results and outstanding work. The [native checklist](../../docs/mercenaries.md#native-acceptance-still-required) is for an authorized isolated playtest. A documentation or offline task leaves the launcher, normal playset and saves alone.
