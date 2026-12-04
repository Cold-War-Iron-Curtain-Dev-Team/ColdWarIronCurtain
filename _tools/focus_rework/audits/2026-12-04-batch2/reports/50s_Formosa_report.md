# 50s_Formosa report (Tier 1)

Status: **done** (pending ledger application of 7 loc description fixes).

## What the tree is
- Tag **CHI**. Loaded only by `KMT_Taiwan50s.55` (The Formosan Revolution), fired from `IC_scripted_effects.txt:617-630` when Taiwan's native-unrest variable `kmt_50s_native_taiwan_var` drops below -0.3 (ROC_50s Taiwan route), or for an AI Taiwan after 1950-06-01 under the `CHI_aftermath_of_defeat = ABANDON_HOPE` game rule. No successor tree; `CWIC_focus_tree_transitions.txt` never touches CHI.
- 72 focuses: an 18-focus revolution trunk (collapse of KMT rule -> Formosan Revolution -> Provisional Government -> One China One Formosa), then the 1954 and 1958 elections, each completing one of three party markers by event (`Taiwan_Elections.1/.2`, with game rules), each opening a 9-focus branch (DPP / Taiwanese Communist Party / China Democratic Socialist Party).
- No `mutually_exclusive`; the forks are the election events (they have `ai_chance` and game-rule weights).

## Pass 1 scores (before)
| Area | Score | Evidence |
|---|---|---|
| Tradeoffs | 0 | No choices outside elections; every focus a pure bonus |
| CWIC mechanics | 0 | None; offsite factories, flat ideas, removed `policy_*_temp` ideas |
| Modifier range | 1 | Borrowed generic ideas, several stability/PP stacks |
| Clarity | 1 | Election markers locked with bare `always = no`; no tooltips |
| Diplomacy | 0 | Opinion swaps and forced ideas on foreign countries |
| Integration | 1 | Events for elections/news only; no link to spheres, COMECON, Indochina |
| AI | 0 | Root focus `is_ai = no` softlocked the AI that the game rule gives this tree |
| Loc and icons | 2 | All titles/descs present (some joke/incorrect), icons defined |
| Layout | 2 | Coherent; left untouched |
| Off-history | 0 | No existence checks; Hainan handed over unconditionally |

## Changes by branch
- **Revolution trunk:** AI softlock removed; repression now raises policing spending and Equal Rights lowers it; minority rights via `swap_minorities_ideas`; education via `increase_education_rate`; free-market via `step_towards_market`; new tiered spirit Formosan Awakening -> Sovereign Formosa; US recognition and Japanese normalisation are two-ended request events; One China One Formosa guarded.
- **DPP 1954/1958:** factories -> healthcare/military/navy spending, Japanese consumer industry (if Japan agreed) or Taipei development; tax reform raises the upper tax bracket; Indonesia trade is a request event; US arms cost a military-spending step.
- **TCP 1954/1958:** union, media, religion, women and minority laws via swap effects; economy steps toward public/planned; Soviet aid and COMECON through Soviet-sphere request (`Formosa.23`); Viet Minh aid feeds the Indochina struggle.
- **CDSP 1954/1958:** welfare/healthcare spending steps, workers/women/media/minority laws, development in Taipei/Taichung/Hualien, smaller infrastructure grant.

## Counts
| | Before | After |
|---|---|---|
| Focuses | 72 | 72 |
| Days, all focuses (x5) | 3,600 | 2,310 |
| Days, main path (trunk + one 1954 + one 1958 branch) | ~1,700 | ~1,015 |
| Empty rewards | 6 | 0 |
| Missing loc | 0 | 0 |
| Flat money / influence calls (tree) | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 0 | 37 |
| Distinct modifiers in family's own new spirits | n/a | 5 |
| Permanent spirits added by tree, any path | 6-9 | 1 (tiered) |
| Two-ended diplomacy focuses | 0 | 5 (+6 guarded opinion focuses) |
| Forks with AI weighting | 0 of 0 (event forks weighted) | 0 of 0 (event forks weighted, 1958 incumbency added) |
| Lint FAIL (family files) | 46 | 19 |

Permanent spirit count at tree start depends on what ROC_50s left after `KMT_Taiwan50s.55` strips its ideas; not measurable statically.

## Mandatory checks
1. Removed paths: no focus ids, flags, events or `load_focus_tree` removed. `remove_ideas policy_*_temp_*` replaced by the swap effects (which remove them). `has_completed_focus = CHI_One_China_One_Formosa` in the elections' `available` replaced by a prerequisite (1954) and the 1954-elections requirement (1958). Ideas no longer added (safety_net, traditional_culture, art_and_liberalization, rights_for_people, comecon_member etc.) are generic; no CHI-specific reader found.
2. Tags: USA, JAP, KOR, KPA, VIE, VIN, INO, PRC, SOV (plus owners of states 326/729) all exist.
3. No `has_building`. 4. No `free_building_slots`. 5. No `$PARAM$`; temp variables then `= yes`. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: development progress inside state scopes; `add_to_sphere` and `COMECON_member_join` in the member's (FROM) scope; opinion targets guarded against self. 9. Transitions file untouched and does not reference CHI or this tree. 10. No pulse logic.

## Lint
19 FAIL left, all baseline: 10 flat-money decisions (7 ROC_50s arms purchases, 3 KMT_1950s_Victory), 8 flat-money KMT_50s_Mainland events (KMT_1950s_Victory), 1 false positive (`promote_character = social_democrat` is a valid sub-ideology). All in the audit as blocked. No new FAIL.
`check_generated_content.py`: crashes on `import check_unset` from `_tools/companies/build_companies.py` when run as documented (tool path issue, not my files); with `PYTHONPATH=_tools/companies` it PASSES.

## Hooks
See `ledger/50s_Formosa.md`. Created: election-winner flags, `CHI_Formosa_USA_aid_*`, `CHI_Formosa_JAP_*`, `CHI_Formosa_INO_trade_*`, `CHI_Formosa_SOV_*`, `CHI_Formosa_COMECON_requested`.

## KMT_1950s_Victory
Not dead as briefed: the bss.2 loader is commented out, but `PRC_Lose_CCW` (`PRC_scripted_effects.txt:32`) runs `complete_national_focus = CHI_CIVILWAR_Sweet_Victory`, whose reward (`KMT_Chinese_Civil_War.txt:1988`) does `load_focus_tree = KMT_1950s_Victory`. `PRC_Lose_CCW` is called from wars_on_actions, KMT decisions, RCO events and KMT_China_Events. Not reworked.

## Cuts and merges
None. All 72 focuses and ids kept.

## Art needed
- Formosan identity spirit (3 tiers) reuses `traditional_culture`.
- Formosan League leader portrait borrows `gfx/leaders/KRD/Council.dds`.

## Not verifiable without the game
- Whether `add_ideas` honours `allowed_civil_war` on `soviet_advisors`/`american_advisors` (both timed now).
- Bare leader picture paths; the new full paths are assumed to resolve.
- Whether `add_to_sphere` for CHI (a sphere leader of itself) cleanly leaves its own sphere.
- Historical doubts: DPP (founded 1986) and Thomas Liao presidency are alt-history by design.

## Wanted `cwic_wip_content_enabled`
Not present in owned files.

## Suggestions (not built)
- 1955-57 mid-term chain (Strait crisis, US defence treaty) to fill the gap before the 1958 elections.
- UN membership for Formosa via `UN_QUEUE_SCRIPTED_RESOLUTION`.
- Request events for South Korea / South Vietnam / North Korea once those trees read a flag.
- Leaders for each election winner.
- A budget mechanic for repeatable foreign arms purchases (would clear the ROC_50s money FAILs).
