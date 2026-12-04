# GDR_1960s report (Tier 1)

Status: **done** for broken things, flat money, free factories, AI, costs and missing loc. Diplomacy depth and Soviet equipment deliveries are not reworked (proposed).

Note: while I was working, my edits to `GDR_1960s.txt`, `EastGerman_1960s.txt` and both DDR loc files were committed by someone else in `76f7fb67b2` and `be87b7a23d`. The diff to review is `ba3ea11558..working tree` for these files.

## What the tree is
- Loaded unconditionally for DDR between 31 Dec 1959 and 1 Mar 1960 (`CWIC_focus_tree_transitions.txt:122`). No later DDR tree, so it runs to game end; the story ends with Ulbricht's fall (pulse, Apr to Jul 1971).
- Branches: youth and culture (left), Seven-Year Plan and NES economy (left centre), Republikflucht, Wall and Ulbricht-era politics (centre), Honecker or Sindermann succession (centre, completed by `ulbricht_purge.2`), NVA army, air force and navy (right).
- 119 focuses, 7 exclusive pairs, 5,950 days before (5 days a point).

## Scores (Pass 1, 0-3)
| Area | Before | Evidence |
|---|---|---|
| Tradeoffs | 1 | Pairs existed but most had no cost (Subsidize had no reward at all) |
| CWIC mechanics | 0 | 4 of 119 focuses used one; 17 instant builds, 4 flat-money calls |
| Modifier range | 1 | Uses existing generic ideas; no new spirits possible (ideas file not owned) |
| Clarity | 1 | Hidden labour modifier and factory closures, bare flag gate, 16 missing descriptions |
| Diplomacy | 1 | Soviet request events existed (COMECON, credits, trade terms), mostly opinion otherwise |
| Integration | 1 | Ulbricht purge fired twice; COMECON gate could softlock |
| AI | 0 | 0 of 14 forks weighted |
| Loc and icons | 2 | Icons all defined; 16 descriptions missing |
| Layout | 2 | Coherent; not changed |
| Off-history | 1 | Soviet-gone softlocks, Seven-Year-Plan expiry softlock, unchecked state scopes |

## Changes by branch
- **Republikflucht and Wall:** labour-shortage modifier visible; Failure of the Main Economic Task gated on the Seven Year Plan focus, not its timed spirit (softlock); Wall not before 1 Aug 1961; Khrushchev's fall not before 1 Oct 1964.
- **Seven-Year Plan and NES:** all instant factories, refineries, steel and slot rewards replaced by development progress in named Bezirke (Halle, Cottbus, Frankfurt, Karl-Marx-Stadt, Dresden, Neubrandenburg, East Berlin, Leipzig, Erfurt, Gera, Rostock) or the consumer-industry system; Prepare NES raises development spending; flat money replaced by Soviet loans and credit-rating progress; inflation ideas replaced by the inflation rate; Subsidize/Close and Raise Salaries/Consumer Prices now cost something real.
- **Honecker / Sindermann:** Return to Central Planning retires the NES spirit and steps toward planning; Sindermann's independent course steps toward market and cools Soviet relations; Ulbricht's fall no longer fires its event twice.
- **Foreign:** COMECON gate fixed and explained; SOV-gone bypasses; opinion rewards cut to small.
- **Culture:** decriminalisation uses the LGBT policy swap; TV and car spirits timed.
- **Military:** 16 descriptions; date floors on anachronistic Soviet kit; SOV-gone bypasses; Hai III gives ASW not submarine research.
- **AI and pacing:** all 14 forks weighted (historical side base 10); 49 narrative focuses 10 -> 5.

## Counts
| | Before | After |
|---|---|---|
| Focuses | 119 | 119 |
| Days (cost x5) | 5,950 | 4,750 |
| Empty rewards | 1 | 0 |
| Missing loc | 16 | 0 |
| Flat-money calls (tree + events) | 6 | 0 |
| Influence calls | 0 | 0 |
| Instant builds | 17 | 0 |
| Focuses using a CWIC mechanic | 4 | 29 |
| Political power handed out | 1,050 | 575 |
| Distinct modifiers in family spirits | n/a (no spirits owned; uses shared ideas) | unchanged |
| Permanent spirits, start (1960, from history) | 4 (Republikflucht, industrial corruption, Economic_Isolation3, gulag_politic) | 4 |
| Permanent spirits, end: historical Honecker path | 6 (+NES, Defense Law, limited_exports, TV, cars; -Republikflucht) | 4 (Defense Law in, NES out, Republikflucht out) |
| Permanent spirits, end: Sindermann path | 6 | 5 (NES kept) |
| Diplomacy focuses (opinion or two-ended event) | 7 | 8 |
| Forks with AI weighting | 0 / 14 | 14 / 14 |
| Lint FAIL / WARN | 30 / 15 | 0 / 0 |

## Mandatory checks
1. **Removed paths:** `country_event = ulbricht_purge.2` from the Ulbricht focus (still fired by the 1971 pulse in `IC_scripted_effects.txt`); `policy_saga_temp_*` writes (now `swap_lgbt_ideas`, which writes the same ideas); `inflation_3/4/5` adds (no DDR reader; British ideas); permanent `increase_TV_use`/`increase_auto_use` (now timed; no other reader); tooltips `Soviet_Credits_TT`, `Add_Money_150_TT`, `Debt_for_Build_Up_TT`, `send_money_100` (no English loc). No flags, focus ids or tree loads removed. External readers of this tree's ids (`IC_Consumer_Goods.txt:1584` NES, `IC_scripted_effects.txt:2462`, events completing Sindermann/Honecker) unaffected. **OK.**
2. Tags: DDR, SOV, WGR, GER all in `00_countries.txt`. **OK.**
3. No `has_building`. **OK.**
4. No `free_building_slots`. **OK.**
5. No `$PARAM$`; every scripted effect gets its temp variables first. **OK.**
6. No `relative_position_id`. **OK.**
7. No `for_each_scope_loop`. **OK.**
8. Development progress inside state scopes; opinion and flags in the right country scope; loans in the borrower's scope with the lender saved as event target. **OK.**
9. Transitions file: DDR loads GDR_1960s unconditionally in early 1960; no condition reads anything I changed. **OK.**
10. No pulse added. **OK.**

Lint: 0 FAIL, 0 WARN (baseline 30 FAIL, 15 WARN). `check_generated_content.py` fails with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (tool problem outside this family, same as batch 2).

## Shared-file edits and hooks
See `ledger/GDR_1960s.md` (1 proposed edit: WGR existence check in the Überholen mission).

## Cuts and merges
None.

## Focuses needing art
None. Spirits `increase_TV_use` and `increase_auto_use` have no picture (`#picture = WIP` in `New_Ideologies_Ideas.txt`).

## Not verifiable without the game
- Whether loans of 2-4 bn are well sized against DDR's 1960s GDP (treasury starts at 21).
- Whether `cwic_add_consumer_industry` values (2 capability, 0.03 output) feel right for DDR.
- Inflation step sizes (+0.5/+0.25/-1 a year) versus the planned-economy price model.

## Historical doubts
- Su-17, MiG-23 and T-72 reached the NVA only in the late 1970s/1980s; date floors 1970-1972 are a compromise.
- Decriminalisation (1968) kept at the original policy level ("partial equality"); "tolerance with discrimination" (level 3) may be closer given the separate age of consent.

## Open issues (proposed, not done)
- Empower the Technocrats still grants a permanent research slot.
- Soviet equipment focuses create 100-250 units from nothing instead of a request answered from SOV's stockpile.
- Sindermann path ends with 5 permanent spirits.
- WGR check in the Überholen mission (ledger).

## Suggestions (not built)
- A two-ended Ostpolitik/Basic Treaty exchange with WGR (1969-1972), with both trees reading the result.
- Read the 1950s `DDR_1956_*_path` flags in A New German Identity.
- Turn the Soviet equipment focuses into purchase requests answered by SOV.
