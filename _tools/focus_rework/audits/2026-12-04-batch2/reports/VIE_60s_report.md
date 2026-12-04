# VIE_60s (South Vietnam 1960s) — Pass 1 report

**Status: blocked: needs approval.** The tree is never loaded, so per section 3 ("do not rework dead trees") no Pass 2 edits were made. Any useful rework would also cut more than a quarter of it (82 of 164 focuses are the generic 1960s template), which needs approval anyway.

## What loads it: nothing

- `history/countries/VIE - Vietnam.txt:460`: `#load_focus_tree = VIE_60s` is commented out, and it sits in the `1960.1.1` history block. That block only runs on a 1960+ start, and the bookmarks are 1949 and 1980.
- The real 1960 loader was in `IC_scripted_effects.txt`'s 1960 swap. Commit `11a589dca9` (2019-10-29, "tes") replaced it with `load_focus_tree = ENG_60s`. The tree has been dead since then.
- VIE is not in the 1960 tag list in `CWIC_focus_tree_transitions.txt:33-67`. No event, decision, on_action or scripted effect names `VIE_60s`. Its focus ids are read nowhere outside the file.
- Earlier tree: VIE starts on `VIE_Initial_Political_49`, and `VIE_Events.txt:1216,1235,5869` move it to `VIE_Bao_Dai_50` (or `VIE_CuongDe_50` / `VIE_50s_French_Hinh`). It stays there for the whole 1960s. The 1963 Diem coup reaches VIE through `USA_CIA_Shared_60s.txt:1595` (`VIE_install_duong_van_minh`, `Diem_Coup.1`).

## What the tree is

- 164 focuses. 163 cost 10 and one costs 1, so 1,631 points × 5 days = **8,155 days** (about 22 years) for a one-decade tree.
- Left half (82 `VIE_1960s_*`): the generic 1960s template. Industry, resources, army, air and navy efforts, plus a three-way exclusive Non-aligned / Soviet / American alignment fork, each side with about 20 aid and equipment focuses.
- Right half (82 `VIE_60s_*` / `VIA_*`): RVN politics from Diem's personalism through the Buddhist crisis, the 1963 coup (success or failure fork), Khanh, the 1964 coup attempt, and Junta (Thieu) or Viet Quoc. Diplomacy columns cover SE Asia (Thailand, Cambodia ties or Greater Vietnam, Laos, India), the patron choice (France, KMT alliance or America), and East Asia (Japan, ROK, ROC, Philippines).
- Exclusive paths: alignment (3), fighter/bomber, flexible/large navy, coup success/failure, Junta/Viet Quoc, Cambodia/Greater Vietnam/Laos, India ties/condemn, France/KMT/America, Japan ties/condemn.

## Story holes

- The coup is a player fork, and it duplicates the USA CIA coup.
- No Indochina struggle feed, no sphere, no budget. Diplomacy is mirrored opinion plus one generic join-war event.
- A Soviet alignment path for South Vietnam has no world gate.

## Scores (0-3)

| Area | Score | Evidence |
|---|---|---|
| Tradeoffs | 1 | Real forks, but rewards are free |
| CWIC mechanics | 0 | Only consumer-industry and aid-shipment calls |
| Modifier range | 0 | Generic shared spirits only |
| Clarity | 0 | 157/164 descriptions missing |
| Diplomacy | 1 | Opinion pairs and one join-war event |
| Integration | 0 | Never loaded; duplicates the CIA coup |
| AI | 0 | No `ai_will_do` in the file |
| Loc and icons | 1 | Titles exist; generic icons |
| Layout | 2 | Coherent columns |
| Off-history | 1 | Some existence checks; Laos softlock |

## Defects (all in the audit CSV)

3 empty rewards; 157 missing descriptions; 6 removed `policy_media_temp_*` references; duplicated prerequisites ×4 (`VIE_1960s_reform_officer_corps_2`); duplicate `bonus` keys (CAS, NAV); Laos-intervention softlock; 50-factory gate; 3,870 political power across 21 grants; 32 large opinion pairs; cores on all of Cambodia and Laos; KMT war on PRC declared from VIE's focus. No flat money and no influence calls in the tree itself.

## Counts (before = after; no edits)

| Measure | Value |
|---|---|
| Focuses | 164 |
| Days | 8,155 |
| Empty rewards | 3 |
| Missing loc | 157 |
| Flat money / influence in tree | 0 / 0 |
| Focuses using a CWIC mechanic | 6 (2 consumer-industry, 3 aid shipment, 1 `VIE_install_duong_van_minh`) |
| Distinct modifiers in family spirits used by this tree | 0 VIE spirits (shared generic ideas only) |
| Permanent spirits start/end | n/a (tree unreachable) |
| Diplomacy focuses | about 45 |
| Forks with AI weighting | 0 of 21 |
| Lint FAIL baseline → now | 393 → 393 |

## Mandatory checks

1. Removed paths: none (no edits).
2. Tags: every tag the tree uses exists (KMP, CAM, LOS, LAO, SIA, JAP, CHI, PRC, KOR, PHI, AST, POR, SPR, RAJ, FRA, VIN, USA, SOV). Historical doubt: which of CAM/KMP is the royal government and which is the insurgency.
3-8. No edits, so nothing new. Existing tree: no `has_building`, no `$PARAM$`, no `limit` in `for_each_scope_loop` found. `relative_position_id` is unused.
9. Transitions file: VIE is not in it. Nothing changed.
10. No pulse logic added.

## Support files

`VIE_Effects.txt`, `VIE_Triggers.txt` and `VIE_Events.txt` hold 229 flat-money and removed-identifier FAILs. They belong to the live `VIE_Bao_Dai_50` / `VIE_CuongDe_50` economy, which this tree never calls. They are left for a Bao Dai pass, so as not to break that tree. The 11 `VIE_ideas.txt` FAILs are lint false positives (`country_resource_steel`, idea `rule` tokens, `<ideology>_drift` for real ideology groups).

## Decision needed

A. **Declare VIE_60s dead** (recommended unless the team wants a 1960s RVN tree). VIE keeps Bao Dai plus the CIA-driven coup.
B. **Revive it.** Ledger a 1960 loader (audit row 3), then do a Tier 1 rework. That means merging the 82 template focuses into about 15, cutting or gating the Soviet path, gating the coup on the CIA event, adding a sphere, struggle and budget wiring, and writing 157 descriptions. This is a restructure and needs approval.

## Suggestions (not built)

- One shared RVN 1960s tree loaded from `VIE_Bao_Dai_50` and `VIE_CuongDe_50` at the 1960 swap, reading Diem/Cuong De flags.
- A Buddhist crisis event chain tied to the CIA coup.

## Files changed or created

None in the mod. Outputs only: `VIE_60s_audit.csv`, `reports/VIE_60s_report.md`, `reports/VIE_60s_commit.txt`, `ledger/VIE_60s.md`.

## Tool results

- Lint: no mod files touched; baseline unchanged (393 FAIL, 21 WARN).
- `check_generated_content.py`: as invoked, it crashes with `ModuleNotFoundError: check_unset` (an import in `_tools/companies/build_companies.py`, outside this family). With `PYTHONPATH=_tools/companies` it passes: "11 generated files reproduce exactly; 680 generated effects have one definition each."
