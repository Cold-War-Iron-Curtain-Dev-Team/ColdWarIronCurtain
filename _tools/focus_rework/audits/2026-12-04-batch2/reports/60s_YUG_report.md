# 60s_YUG report (Tier 1)

Status: **done** (Pass 1-3). Lint: 186 FAIL / 16 WARN baseline -> 0 FAIL / 0 WARN on all touched files.
`check_generated_content.py` crashes before checking anything (`ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`), outside these files.

## Pass 1 summary
- Tree `60s_YUG` (149 focuses, every cost 10 = 7,450 days). Loaded from `YUG_50sR` in Jan 1960 only if the government is Titoist (`trotskyism`). No swap out: `YUG_70s` is loaded only by a debug decision, so the tree lives 1960-1970+.
- Branches: politics (Brijuni/Rankovic fork, media fork, culture), economy (Third FYP -> reform fork: Abandon FYP vs Admit Failure), Future of the State (Titoism vs Hardline), Cold War (anti-Soviet vs rapprochement -> NAM vs Communist World, Prague Spring fork, nuclear 3-way), military (army/air/navy).
- Scores before (0-3): tradeoffs 1 (forks exist, no costs); CWIC mechanics 0 (one welfare/health/service call each); modifier range 1 (borrowed ideas); clarity 0 (no descriptions, hidden variable effects); diplomacy 1 (opinion only, free gifts abroad); integration 1 (YUG events fired, no 50sR systems); AI 0 (no ai_will_do); loc/icons 1 (titles only, icons defined); layout 2 (coherent, no overlaps); off-history 0 (no existence checks, Skopje/Prague softlocks).
- Holes: Soviet CPSU/gulag variables did nothing on YUG; 13 wrong-country ideas; seven empty rewards; NAM founding with no members; Warsaw Pact joined without Moscow; no use of YUG's own federalisation / ethnic-opinion systems from 50sR.
- Plan: no focus added or removed, no layout change (positions identical). Fix, rewire and describe in place.

## Changes by branch
- **Politics:** Rankovic fork wired to federalisation (Listen = more federal, Ignore = more central), police budget and Serbian/Albanian opinion. Kosovo focuses use the minorities law and the ethnic-opinion system; Kosovo autonomy adds development in Kosovo. Media fork uses the media law (2 or 4) plus a timed state TV spirit. Culture focuses use timed generic spirits, education budget and opinion. Soviet `cpsu_strength_*` / `gulag_factor*` writes removed.
- **Economy:** Third FYP converts the PDG `Economic_Recession5` into the YUG recession modifier, which now heals and disappears. Free factories replaced by development progress in named states (fallback capital) or one named plant behind a slot check. Reform fork uses economic-axis steps, inflation, corporate tax, credit rating, service/healthcare/welfare/military steps, workers law. Correct states for Tuzla, Zenica, Bajina Basta, Bar railway, Zastava.
- **Future of the State:** Titoism vs Hardline with AI weights; Skopje earthquake has a bypass and a timed disaster spirit removed by Redevelopment; market-socialism chain uses market/private steps, cooperatives, consumer industry; hardline chain uses workers/media law cuts, planned step, recollectivisation, purge spirit, Warsaw Pact request.
- **Diplomacy:** 19 focuses now send two-ended events (aid offers, nuclear cooperation, Warsaw Pact accession, NAM invitations, US credit). Opinions cut to small/medium and existence-checked. Anti-Soviet / Prague denunciation leave the Soviet sphere if in it.
- **Military:** experience trimmed, budget steps (army, air, navy), 50% tech bonuses, US equipment behind USA existence with bypass, coastal bunkers at Split and Boka.
- **Events/decisions:** yug.3 undefined character removed; YUG.63 and three road decisions use domestic bonds instead of flat money; YUG.53/55/57/58/59/61 get descriptions; profane option replaced; 15 new events YUG.300-314.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 149 | 149 |
| Total days | 7,450 | 3,810 |
| Days on historical path (98 focuses) | 4,900 | 2,480 (1960 to ~1967) |
| Empty rewards | 7 | 0 |
| Missing loc (desc) | 149 | 0 |
| Flat-money calls (family) | 4 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC/YUG mechanic | 16 | 100 |
| Distinct modifiers in family's new spirits | n/a (borrowed) | 19 |
| Permanent spirits added by the tree | 9 (+ law ideas) | 0 (only NAM/Comecon org ideas) |
| Permanent spirits start / end, each path | start = whatever 50sR leaves; end unchanged by this tree | same |
| Diplomacy focuses with a two-ended event | 0 | 19 |
| Forks with AI weighting | 0 / 15 | 17 / 17 |

## Mandatory checks
1. Removed paths: `policy_*_temp` adds (replaced by swaps); Soviet cpsu/gulag vars (nothing reads them for YUG; dynamic modifiers are SOV/DDR/IND only); borrowed ideas (grep: only `YUG_70s.txt:474` uses `DDR_idea_first_five_year_plan` itself, unaffected); flags `YUGO_lib`/`YUGO_hardline` were never set; `retire_character YUG_josip_broz_tito_old` undefined. No focus id, event or flag that others read was removed; YUG.51-61 still fire.
2. Tags: SER KOS MNT VOJ BOS ALB INO NGA LBA CAR EGY RAJ GHA IRQ IVO MLI ITA WGR FRA POR DOC TZN ZAM ALG VIN COL BUL ROM DDR CZE HUN POL SOV USA PRC ISR NOR all in `common/country_tags/`.
3. No `has_building`. 4. `free_building_slots` only on shared buildings (synthetic_refinery, fossil_fuel_powerplant, steel_factory, renewable_powerplant, arms_factory); coastal bunkers use a province block, no slot check. 5. No `$PARAM$`; temp variables then `= yes`. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: `add_to_sphere`/`COMECON_member_join` in YUG (FROM) scope inside SOV's event; `set_autonomy`/`add_to_faction` in SOV scope; development effects in state scope; loans in borrower scope with lender saved as `cwic_loan_lender`. 9. Transition block (`tag = YUG`, `trotskyism`, `has_focus_tree = YUG_50sR`) untouched by my changes; tree id unchanged. 10. No new pulse logic.

## Cuts and merges
- Merged `mass_propaganda` + `state_media` into one timed `YUG_60s_state_television`.
- Cut: research slots (Novi Sad, Nuclear Effort), +6,275 manpower (Second Red Terror), free factories abroad, `popular_premier` trait, 2,875 manpower (Foreign Workers, now 2,000).

## Focuses needing art
None required (all icons defined). Weak fits: Ignore/Listen soldiers reused; `GFX_usa_*` icons on ~20 focuses (e.g. Improve Relations with US, West African Projects) would benefit from YUG art.

## Not verifiable without the game
- Variable case: history sets `YUG_serbian_opinion`, focuses (50sR and now 60s) write `yug_serbian_opinion`. If HOI4 variables are case-sensitive the ethnic-opinion modifier ignores focus changes.
- Tooltip text of `YUG_60s_add_development` (`[This.GetName]`, `[?development_progress_change]`) and the signed opinion tooltip flip.
- `current_*_policy` variables may be unset for YUG; lowering swaps also fire when unset.
- Historical doubts: "Employ Foreign Workers" is ahistorical (Yugoslavia exported workers); "Polish nuclear programme", "Arms to FARC", "Purchase 30bis/641" are alt-history kept as design intent.

## Suggestions (not built)
- A 1970 swap to `YUG_70s` in the transitions file once that tree is reviewed; a fallback 60s path for a non-Titoist Yugoslavia.
- Kosovo 1968 demonstrations and Croatian Spring event chain driven by the ethnic-opinion variables.
- Move the Belgrade Conference (1961) higher in the tree; currently reachable around 1964-65.
- A YUG decision to spend federal development funds per republic using `Yugoslavia_Regional_Economic_Funding.txt` (currently unused by the 60s tree).

## Review fixes
- Novi Sad University now raises college education in state 45 (capital fallback); YUG.301 no longer gives credit rating; YUG_improve_recession shows a tooltip instead of 25 PP when no recession; F-86 title. Lint still 0 FAIL / 0 WARN.

## Files
Changed: `common/national_focus/YUG_60s.txt`, `events/Yugoslavia.txt`, `common/decisions/Yugosslavia_Influence_Decisions.txt`, `common/scripted_effects/YUG_scripted_effects.txt`, `localisation/english/YUG_focus_l_english.yml`.
New: `common/ideas/YUG_60s_ideas.txt` (15 timed YUG spirits).
Unchanged owned: `common/scripted_effects/Yugoslavia_Regional_Economic_Funding.txt`.
