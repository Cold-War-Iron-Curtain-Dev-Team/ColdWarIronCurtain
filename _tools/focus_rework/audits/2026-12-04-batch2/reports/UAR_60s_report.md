# UAR_60s report (Tier 1, Egypt / United Arab Republic 1960s)

Status: **done**. Full table of findings and changes: `UAR_60s_audit.csv` (93 rows). Player-facing changelog: `UAR_60s_commit.txt`.

## Pass 1 summary

- Loaded for every EGY in Jan 1960 by `CWIC_focus_tree_transitions.txt:207` (plain load, no keep_completed). Egypt has no later tree, so UAR_60s runs to the end of the game. Nasser dies by fixed-date event `egypte.12` (1970.9.28).
- 92 focuses, all cost 10 (4,600 days). Branches: economy (14), nationalization (6), Syria fork (5), faith/education/ASU (6), National Charter chain to Tiran (16), navy/army/air (16), then Six-Day War split: victory (18) / an-Naksah (16). Forks: Stack vs Ba'ath, Victory vs Naksah, Amer vs Assad, Sadat vs Boghdadi.
- Scores before (0-3): tradeoffs 0 (no costs anywhere), CWIC mechanics 0 (3 focuses), modifier range 0 (18 generic spirit grants), clarity 1 (hidden Syrian secession, no war warning), diplomacy 0 (opinion/stability pokes only), integration 1 (Six-Day War wired, nothing else), AI 0 (0/8 forks), loc/icons 2 (5 desc keys misspelled), layout 2, off-history 0 (no existence checks; post-war locked without Israel).
- Plan size: no focuses added or removed, no restructure (one new prerequisite: Six-Day War now follows Close the Straits of Tiran, it was already event-gated behind it). Approval not needed.

## Counts

| Measure | Before | After |
|---|---|---|
| Focuses | 92 | 92 |
| Days (cost x 5) | 4,600 | 2,685 |
| Empty rewards | 2 | 0 |
| Missing loc | 5 | 0 |
| Flat money / influence calls | 0 / 0 (influence text in 2 loc lines) | 0 / 0 |
| Focuses using a CWIC mechanic | 3 | 47 |
| `add_political_power` / `add_stability` lines | 13 / 12 | 5 / 11 |
| Spirit grants (`add_ideas`) | 18 (16 permanent generic) | 3 (all family spirits) |
| Distinct modifiers in family spirits added | 0 | 13 |
| Permanent spirits added by tree, victory path | up to 16 | 2 (Arab Socialism/Charter, Leader of the Arab Nation) |
| Permanent spirits added by tree, defeat path | up to 12 | 0 (Arab Socialism retired at Economic Liberalization; An-Naksa timed) |
| Diplomacy focuses, two-ended | 0 | 5 (Soviet Aid, Strengthen Soviet Ties, Revitalize Pan-Arab, Arab Economic Cooperation, Rogers Plan) |
| Forks with AI weighting | 0/8 | 8/8 |
| Lint FAIL | 14 | 0 |

Start/end spirit count depends on which 1950s path Egypt took (EGY_50s adds spirits per path); not verifiable statically. The tree now retires `illegitimate_government`, officer-corps tiers, `repression` and `gulag_politic` where present.

## Mandatory checks

1. Removed paths: no focus ids, flags or events removed. Removed generic spirit grants (communism_intensifies, nationalized_resources, more_escuelas, gen_equal_1, gen_openist_1, activate_capitalism, socialist_values, womens_rights, minimum_wages, repression, secular_influence, profit_sharing, gulag_politic, socialism_healthcare, safety_net, art_and_liberalization, tax_increase, soviet_technical_advisors_PRC): no file reads these on EGY (other hits are each tree's own checks: 60sgeneric, 50s_PER). `remove_ideas gulag_politic/repression` kept, guarded (EGY_50s can add them). `policy_union_temp_*` removes replaced by `swap_workers_ideas`. Syria_Seccession.1 still fired (now 30 days delayed); readers of `Syria_Seccession.4`, `EGY_accepted_syrian_secession` unchanged.
2. Tags: ISR SOV SAU JOR SYR LEB YEM DRY LBA SUD IRQ ALG KUW TUN MOR PAL USA ENG all in `common/country_tags/`.
3. No `has_building`.
4. `free_building_slots` only on steel_factory, renewable_powerplant, dockyard, agri_industrial_complex.
5. No `$PARAM$`; all scripted effects take temp variables.
6. No `relative_position_id`.
7. No `for_each_scope_loop`.
8. Scopes: development progress and terraforming in state scope; loan in EGY scope with SOV saved as `cwic_loan_lender` in the event's ROOT; opinion and tech sharing in country scope.
9. Transitions: `load_focus_tree = UAR_60s` for `tag = EGY` reads nothing from this tree; unaffected. `IC_scripted_effects.txt:7424` still reads `UAR_Close_the_Straits_of_Tiran`; `Six_Days_War.txt` still completes the three war focuses.
10. No pulse logic added.

Lint: 0 FAIL, 0 WARN on all touched files (baseline 14 FAIL, 98 WARN). `check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (tool problem, outside this family).

## EGY_50s -> UAR_60s handover

- `EGY_SOV_ALIGNMENT_ACCEPTED` (50s Align with Moscow) and Soviet sphere membership are read by Strengthen Soviet Ties (no second request if already aligned).
- `illegitimate_government` (left on some 50s paths) is removed by The Nasser Era.
- `EGY_incompetent_officer_corps_big/normal/low` (50s military) step down via Purge Amer and Sack the Military Ministers.
- 50s Helwan already builds a steel factory; 60s Helwan adds one more only if a slot is free.
- `egypt.txt` and `Egypt.txt` changes are append-only for EGY_50s ideas/events (`illegitimate_government`, `EGY_expand_the_army`, `egypte.10` untouched).

## New content

- Spirits (egypt.txt): `UAR_arab_socialism`, `UAR_arab_socialism_charter`, `UAR_pan_arab_leadership`, `UAR_naksa`, `UAR_soviet_technicians`.
- Events (Egypt.txt): `egypte.20` (SOV: credits, accept/decline), `egypte.21` (Arab state: Pan-Arab call, accept/decline). `egypte.2`/`egypte.3` (existing, unused, no loc) now serve as the accept/decline notices with loc.
- No new files.

## Cuts and merges

None. Research slots cut from 3 to 1 (Al-Azhar keeps it).

## Focuses needing art

None (all icons defined). Events egypte.20/.21 reuse `GFX_Aswan_Dam_Built` and `GFX_UAR_Unification_Generic`.

## Unverifiable / doubts

- Six-Day War focus completion relies on `has_border_war_between` in SIX_DAYS_WAR.207/.208; not changed, not testable.
- `cwic_take_loan` with 1 (billion) for Egypt: matches India/Yugoslavia usage; scale not testable.
- Ideology mapping: Ba'ath = `fascism`, Nasserism = `nationalist` as in the original file.
- `egypte.12` (Nasser's death) fires for any Egyptian government and always installs Sadat; Boghdadi_Successor unread (no Boghdadi portrait).
- UAR_60s loads for non-Nasser Egypt too (Ikhwan, Wafd, Naguib, Mohieddin): the tree assumes Nasser.

## Not owned, reported

- `events/UAR_Influence.txt`: no influence calls remain, but PRO_UAR_COUP.1 and UAR_INTEGRATION.1 are only fired from `common/decisions/New folder/` (not loaded): dead.
- `EGY_scripted_effects.txt` stubs (`FinishMePlease`) left: `reduce_public_discontent` is called by GDR_1953_Nuschke/Wirth.
- `Yemani_Coup.1-3` in Egypt.txt are never fired (decision uses `Yemeni_Coup.1`).
- `NDP_events_l_english.yml`: egypte.4.a text says "continue fighting" on the surrender option.

## Suggestions (not built)

- War of Attrition 1967-70 chain on the defeat path (Rogers Plan as its end).
- North Yemen intervention focus (loc `UAR_Sponsor_Regime_Change_in_Yemen` exists without a focus), tied to Launch_Coup_YEM and the Yemen civil war.
- Alternative 1960s trees for non-Nasser Egypt.
