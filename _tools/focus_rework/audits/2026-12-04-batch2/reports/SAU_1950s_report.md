# SAU_1950s report (Tier 2)

Tree `SAU_1950s` (common/national_focus/SAU_1950s.txt), loaded by default for SAU; swapped to `Saudi_60s` by `CWIC_focus_tree_transitions.txt` in Jan–Feb 1960 (tag check only). 122 focuses; no focus added or removed; layout and prerequisites untouched. Full findings: `SAU_1950s_audit.csv` (90 rows).

## Pass 1 summary
- Branches: oil/economy (x0–11), Abdulaziz domestic (x13–22, y0–3), Saud era with a 3-way political split (Faisal / Talal / Free Officers revolution, y5–16), military (advisers fork then US / middle / Egypt 3-way, or domestic army), foreign policy (Suez, Jordan crisis, CENTO, regional tour).
- Scores before (0–3): tradeoffs 0, CWIC mechanics 0, modifier range 1, clarity 0 (no descriptions), diplomacy 0 (opinion only), integration 1 (Egypt coup decision, coronation event), AI 1 (strategy plans, no ai_will_do), loc/icons 1, layout 2, off-history 0.
- Defects: every focus doubled `completion_reward`; 4 flat-money calls; 3 removed `policy_union_temp` blocks; 4 locked focuses (`always = no`) with no completer that cut off 21 focuses; inverted illiteracy ladder; dead rewards (resource rights, `incompetent_officer_corps`, `tribalism_politics`, `alg_victory_points`); ideas from East Germany, France, penutbrittle and an intelligence spirit; 20+ permanent spirits possible; 3 research slots; cost 10 everywhere.

## Changes by branch
- **Oil/economy:** Fifty-Fifty spirit replaces the hidden trade idea and dead resource-rights call; oil gains cut from +250 to +90 in the Eastern Province; free slots/factories become development progress; IMF gives credit rating; Combat Inflation lowers inflation; Five-Year Plan uses development spending instead of the East German plan.
- **Abdulaziz domestic:** Interior Ministry raises policing instead of encryption; foreign workers become a timed workforce spirit instead of +250k manpower; railways target Medina and the capital.
- **Saud era:** coronation, Free Officers plot, Suez, Jordan and Baghdad Pact focuses now unlock on world state with tooltips; Faisal/Talal/Revolution each carry one permanent government spirit; mosque expansions add Hajj tourism; Talal's renegotiation and the revolution's nationalisation move the economy from rentier to petrostate.
- **Military:** all adviser and army spirits timed; equipment gifts scaled down; purges set `SAU_free_officers_purged`, which stops Egypt's coup event from succeeding.
- **Foreign:** five two-ended deals (Jordan subsidy, Jeddah Pact, CENTO application, troops to Jordan, Dhahran lease), a UN resolution on Aden, Arab League membership check, real cost for the 1956 embargo, FLN arms shipment.

## Counts

| | before | after |
|---|---|---|
| focuses | 122 | 122 |
| total days (cost × 5) | 6030 | 3030 |
| historical path days | ~3350 (67 focuses) | 1670 (67 focuses) |
| empty rewards | 3 | 0 |
| missing loc (desc) | 122 | 0 |
| flat money / influence | 4 / 0 | 0 / 0 |
| focuses using a CWIC mechanic | 8 | 47 |
| distinct modifier tokens in family spirits | 0 (no family spirit file; borrowed ideas) | 28 |
| permanent national spirits at start (incl. legacy fiscal_collapse_3, illiteracy_2) | 4 | 4 |
| permanent at end: Faisal / Talal / Revolution | up to ~14 / ~12 / ~14 | 4 / 4 / 3–4 (government spirit replaces Desert Nomads) |
| two-ended diplomacy focuses | 0 | 5 (+ UN Aden, Arab League) |
| forks with ai_will_do | 0 / 17 | 17 / 17 |
| lint FAIL | 147 | 0 |

## Mandatory checks
1. Removed paths: ideas removed (`trade_treaty_USA`, `increased_encryption`, `DDR_idea_first_five_year_plan`, `centralization`, `egyptian_technical_advisors_`, `american_advisors`, `egyptian_advisors`, `american_air_advisors`, `political_commissars_focus`, `paramilitarism_focus`, `total_loyalty`, `ideological_fanaticism_focus`, `nationalized_resources`, `secular_influence`, `basic_welfare_state`, `city_economies`, `urban_planning`, `Freedom_for_Minorities`, `communism_banned`, `workers_culture`, `increased_living_standards`, `economic_growth`, `american_loans`): grep finds no `has_idea` reader in any SAU, generic or CWIC file. Flag `naval_effort_built` dropped: read only by 60s_Generic.txt and 50s_PER.txt (SAU loads Saudi_60s). `CENTO_member` still added (via event .24/.25). Fiscal-collapse and illiteracy step-downs kept (illiteracy now goes the right way). Coronation and Dismantle still completed by their events. No focus ids or events removed. PASS.
2. Tags: USA EGY JOR IRQ ISR ENG FRA SOV YUG YEM KUW QAT BHR ALG LEB SYR all in common/country_tags. PASS.
3. No `has_building`. PASS.
4. `free_building_slots` only on `air_base` (state building, original Expand Airstrips); dockyard check removed. PASS.
5. No `$PARAM$`; all scripted effects use temp variables. PASS.
6. No `relative_position_id`. PASS.
7. No `for_each_scope_loop`. PASS.
8. Scopes: development/tourism in state scope; `give_guarantee = PREV` inside `FROM` in events .22/.26; JOR/IRQ stability inside their scopes. PASS.
9. Transition block for SAU checks only tag/date/`focus_tree_60_reset`; nothing changed affects it. PASS.
10. No new pulses. PASS.

Lint: 0 FAIL, 0 WARN on all four touched files (baseline 147 FAIL). `check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (outside this family). `cwic_wip_content_enabled`: not used in these files.

## Cuts and merges
None. Research slots removed from Expand Educational Opportunities and Launch New Literacy Programs (King Saud University keeps one).

## Art
No new focus icons. Spirits reuse existing idea pictures. Events .20–.31 use `GFX_report_event_generic_sign_treaty1`.

## Unverifiable without the game / historical doubts
- Join the UAR still uses `EGY = { change_tag_from = SAU }` then annexes SAU: untested.
- `cwic_take_loan` amounts (1 and 2) chosen by analogy; scale not verified.
- Join the IMF is not date-gated (Saudi Arabia joined in 1957).
- "Execute the Princes" and "Nasser Al-Saeed" are alt-history content left as designed.
- common/ai_focuses/SAU.txt lists Support Nuwar as historical (ledgered).

## Suggestions (not built)
- Buraimi Oasis dispute 1952–55 (UN state resolution, action 9) – missing story.
- OPEC groundwork (1959 Arab Petroleum Congress) feeding Saudi_60s.
- Saudi_60s should read `SAU_path_*` flags (republic or reformist kingdom).
- A Yemen/Imam response tree reading `YEM_jeddah_pact_signed`.
