# HUN_50s_60s report

Trees: `1950s_Hungary` (103 focuses) and `HUN_60s_Kadar` (158 focuses). No focuses added, removed or renamed.

## Before / after

| | Before | After |
|---|---|---|
| Lint FAIL (family files + loc) | 169 | 0 |
| Lint WARN | 23 | 0 |
| 1950s tree days | 5150 | 3925 |
| Kádár tree days | 3795 | 3545 |
| Forks with AI weights | 0/18 | 18/18 |
| Flat money calls (focus/events/decisions) | 6 / 9 / 9 | 0 / 0 / 0 |
| Empty rewards | 3 | 0 |
| Missing focus loc | 64 | 0 |

`check_generated_content.py`: PASS (11 generated files reproduce; 680 effects defined once). Note: the script only runs with `PYTHONPATH=_tools/companies`; without it it crashes importing `check_unset` (tool issue, not family).

## Changes by branch

### 1950s tree
- **Rákosi / repression**: Rajk trial and State Protection Authority feed the repression system; State Protection Authority, Expand AVH, Extended AVH raise CPI policy (Expand AVH used to set an absolute level with an empty hidden effect; the agency creation used a missing logo).
- **Heavy industry / reconstruction**: free factories and slots replaced with development progress — Fund Heavy Industry (Miskolc 20 + planned step), Budapest hub (capital 25), Cement (Pécs, Debrecen 10 each), Urban Accommodation (Miskolc/Pécs/Debrecen 15; previously upgraded a Romanian state), Electrify (one power plant, slot-checked).
- **New Course (Nagy)**: Set Prices lowers inflation; NEP, Reduce Burden, Allow Cultivators, Increase Standard use market/tax/private/healthcare levers. Seek Approval from Moscow now has a working answer (SOV_HUN.1 option b used to fire the rejection to the USSR); both answers set flags.
- **1956**: Nagy's Falling Out (crushed) and Next Stage of Liberalization (won) keep their ids so HUNGARIAN_REV still completes them; as a fallback they open after 1 June 1957 depending on government. Double reward block merged.
- **Reform path**: Outreach to Yugoslavia now asks Belgrade (new events Nagy.2–4). Western Trade gives a market step and credit; Seek Foreign Funding is a 100 foreign-bank loan; End One-Party State allows elections; Neutrality leaves the Soviet sphere; collectivisation focuses add/remove People's Communes.
- **Military**: La-9 from SOV (100), MiG-21 only after mid-1959; costs trimmed to 7.
- Narrative/event focuses cut to 5 days, mid focuses 7, big economic focuses kept at 10.

### Kádár tree
- **Opening fork**: Solidify Eastern Ties / Ferryman of Europe now have rewards and AI weights.
- **Consolidation**: PP/stability rewards rebalanced (Reign in Paranoia, Address Party Unrest, Cement Authority, Expanding Goulash); Curtail Secret Police lowers CPI, Cement Authority raises it.
- **Diplomacy**: bloc trade deals with DDR/CZE/POL give opinion and development in Győr/Miskolc/Debrecen instead of factories on both sides; Expand Soviet Aid sends a real Soviet decision (HUN_Kadar.5, which previously gave the idea to the USSR); Western focuses give opinion with Western tags; Prague intervention needs August 1968 and both CZE and SOV.
- **Economy / NEM**: NEM is 10 days with a market step; light industry, self-service, refrigerator socialism and people's advertising use the consumer-industry levers; enterprise mergers, horizontal integration, Salesman of the People's Republic and Raising the Standard no longer hand out factories or offices in every state.
- **Trade deficit fork**: Open Trade with the West (AI default) vs No Collusion (asks Moscow for a 20-year credit at 0.5%).
- **Agriculture fork**: Status Quo vs New Course, both gated with tooltips; NEM in our Fields speeds agri complexes; private lots give development in Székesfehérvár/Pécs/Győr.
- **Society**: women and LGBT branches moved to the current swap-ideas system; education, media and infrastructure focuses give timed ideas (two ideas newly defined); infrastructure costs lowered with ownership checks.
- Decisions: Western loans are real loans; agrarian decisions give development or model steps instead of cash and free factories.

## 10 mandatory checks
1. Removed paths: no focus ids removed. `create_intelligence_agency` had no HUN readers; `Reinvigorated_Soviet_Trade` now comes from the focus; old policy ids replaced. Id readers (WGR juntas, IC_Consumer_Goods, decision categories, IC_Financial_Decisions flag) still resolve.
2. Tags: all used tags exist (SOV, YUG, FRA, CZE, DDR, POL, ROM, USA, PRC). `FEG` idea renamed to `HUN_FEG` (lint read it as a tag).
3. No `has_building`.
4. `free_building_slots` used only for `fossil_fuel_powerplant` and `arms_factory` (shared buildings).
5. No `$PARAM$`.
6. relative_position_id: lint clean.
7. No `limit` directly in `for_each_scope_loop`.
8. Scopes: development effects in state scope with owner/controller checks; Biszku leader moved from SOV to HUN scope; Soviet aid idea no longer added in SOV scope.
9. Transitions: Kádár tree had no loader. Tree weight set to 0 and a 1960 swap ledgered. **Until the ledger edit lands, the Kádár tree cannot be reached.**
10. Tag on_actions: none for HUN; revolution triggered from IC_scripted_effects (unchanged).

## Hooks
See ledger: flags for Moscow's answer, Yugoslav rapprochement, Soviet aid, Prague intervention, Biszku coup.

## Cuts / merges
- Nagy's Falling Out: two reward blocks merged.
- Removed free factories/slots and flat cash from ~25 focuses, 9 events, 9 decisions.

## Art needed
- 15 ideas use `GFX_unknown` (Hungarian_Ideas.txt).
- 36 HUN_60s events now use generic report/news pictures; bespoke Kádár-era pictures would help.
- Nagy.2–4 use generic diplomacy pictures.

## Unverifiable without the game
- Kádár tree layout after the 1960 swap (keep_completed carries 1950s completions over; ids differ so no overlap expected).
- Whether HUNGARIAN_REV.22 and Kádár's Rule both create a Kádár leader.
- AI balance of the new Yugoslav and Soviet aid answers.

## Suggestions
- Land ledger item 1 first; item 2 avoids a stalled revolution in games without PRC.
- YUG and CZE trees could read `YUG_HUN_Rapprochement` and `HUN_Joined_Prague_Intervention`.
