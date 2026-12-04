# SAF_1960s report

Status: done (tier 2). No focuses added or removed; no restructure.

## Changes by branch

- **Politics and elections**: the Sharpeville root opens after 20 March 1960, with a capital-flight spirit. The 1961, 1966 and 1970 election markers are date-gated, cost 1, and fire the new `SAF_POL60s.2/.3/.4`, which pick the winner from National Party vs United Party popularity. Victory pairs are gated on the winner's flag, are mutually exclusive, and carry AI weights. The Verwoerd assassination is gated on 6 September 1966 and Verwoerd ruling, and retires him. Vorster and Schoeman are promoted.
- **Republic**: the referendum campaign now moves `Refferendum_Support` (stubs filled). `Refferendum_SAF.12` resolves the vote. The Constitution Act needs a Yes and is bypassed on a No. Britain answers the Commonwealth application (`SAF_Republic.3`). Re-apply, Accepted/Withdrawn and Relations Act were moved down a row.
- **Apartheid**: National Party laws use the minorities law, forced-removal and pass-law refreshes, education cuts, job reservation, or a State Repression step. They no longer raise `apartheidValue`, so oppression no longer gives stability. United Party repeals ease the minorities law, cut repression, remove the 1950s apartheid spirits and roll back `apartheidValue`. Transkei now cores TRN instead of TRS.
- **Economy and industry**: free instant buildings are replaced with development progress, queued arms factories and one dockyard. Industrial Boom and American Investment now follow Adopt the Rand; Reform Tax follows Safari-1; Tighten Imports follows Expand Mining. Tech bonuses are smaller.
- **Military**: equipment gifts to Portugal and Rhodesia come from SAF stock (5000 infantry, 100 motorized). Purchases are cut: Buccaneer 16, Mirage 40, Alouette 40/10. The Border War also opens after 25 August 1966 while SAF holds South West Africa. The Zambezi bunkers need Kavangoland.
- **Diplomacy**: Alcora is a secret pact (invitations and military access) instead of a faction. The Rhodesia, Portugal, Israel, Lesotho, Swaziland, Malawi, SACU and loan events now have accept and decline answers. Foreign scopes check that the country exists and is at peace.
- **Loc**: descriptions for all 188 focuses, loc for all 178 events, 9 new ideas and about 45 tooltips.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 188 | 188 |
| Total days | 9400 | 4260 |
| Lint FAIL | 55 | 0 |
| Lint WARN | 21 | 0 |
| Empty rewards | 9 | 0 |
| Missing loc (lint) | 2 | 0 |
| Empty focus descs | 188 | 0 |
| Money / influence | 0 / 0 | 0 / 0 |
| Forks with AI | 0 / 20 | 26 / 26 |
| WIP-gated focuses | 20 | 20 (kept) |

## Mandatory checks

1. Removed paths still reached: `SAF_Refferendum_Yes` is now set by `Refferendum_SAF.12`; it is read only by SAF_1960s files. `Anglo_Dominated_Military` and `Bantu_Education_Act` removals are guarded. The Alcora faction is gone; ZIM_60s_Join_the_Alcora_Exercise used `SAF = { add_to_faction = ZIM }`, so a ledger fix is proposed. USA Alcora focuses don't read the faction. Pass, with that ledger item.
2. Tags: every three-letter scope used is defined (TRS→TRN fixed). NMB is guarded by `country_exists`. Pass.
3. No `has_building`. Pass.
4. `free_building_slots` is used only for dockyard and arms_factory (state buildings). Pass.
5. No `$PARAM$`. Pass.
6. `relative_position_id` order checked by script, none points forward. Pass.
7. No `for_each_scope_loop` in the tree. Pass.
8. Scopes: state effects (`cwic_add_development_progress`, `terraforming_or_something_idk`, Bantu authority effects) all run in state scope. One bug fixed: the Oxbow accept checked ROOT (Lesotho) instead of FROM. Pass.
9. Transitions: the SAF blocks in `CWIC_focus_tree_transitions.txt` are untouched and still load SAF_1960s. There is no 1970s tree. Pass.
10. No pulse logic added; no on_actions used. Pass.

`check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`, as in batch 2. Not in our files.

## Hooks

See `ledger/SAF_1960s.md`. Reads four SAF_1950s flags. Sets election, referendum, republic, Alcora, Rhodesia, Portugal, SACU, Israel and Oxbow flags for ZIM/POR/ISR/ENG trees.

## Cuts and merges

- The Alcora faction creation and `coalition_init` were removed. Historically Alcora was a secret planning pact, not an alliance.
- POR was dropped from the SACU invitation.
- `establish_ANC_exile_tag`, `establish_namibia_bantustans` and `SAF_United_Party_Factionalism.0` calls were commented out with restore notes; their targets don't exist.

## Art needs

None new. The 9 new ideas reuse existing GFX.

## Unverifiable / doubts

- Adopt the Rand: the rand (1961) was not a devaluation; the flavour is kept neutral.
- SAFARI-1 is a research reactor; its industrial tie-ins are generous.
- The Ovambo strike was 1971–72, so the fork is early.
- The Sacatxai airstrikes are of doubtful historicity.
- `party_popularity@Liberal_Conservatism` usage in `SAF_POL60s` should be checked in game.
- `give_military_access` behaviour between non-allied states should be checked in game.
- Bypass on event-completed markers can skip their events if a flag is set early.

## Open issues

- 20 WIP-gated focuses (kept; their dependants were rewired).
- The Pondoland modifiers stay inert until ledger edit 1 lands.
- ZIM Alcora `add_to_faction` stays a no-op until ledger edit 2 lands.
- `saf_elections` in `events/saf.txt` is dead (ledger note 3).
- `SAF_bantustan_policy` (1950s) is not read.

## Suggestions

- Ungate the WIP focuses once their content is finished.
- Add a UN resolution event for the Rivonia trial.
- Add an ANC exile tag and Namibian homeland tags so the commented calls can return.
- Add a United Party factionalism chain.
- Read `SAF_bantustan_policy` in the homelands branch.
