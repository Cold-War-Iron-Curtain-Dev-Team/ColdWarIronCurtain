# GDR_1953_family report (Tier 1)

Status: **done for broken things and wiring; polish largely unfinished** (see "Not finished").

## What the family is
- Loaded from GDR_Initial_Political (June 1953 crisis) via gdr_1953.1/.3, SOV_GDR.1000 and FCB_REIMANN53.2: 1953 trees Ulbricht (historical), Grotewohl, Dahlem, Schirdewan, Herrnstadt, Niekisch, Reimann, Nuschke, Wirth.
- Nuschke/Wirth set `DDR_Elections_1955_to_be_held`; `ic_pulse` fires GDR_1955_Elections.1 (Mar-May 1955) -> Oelsner, Adam, Nuschke 1955, Gerlach.
- 1956 crisis DDR_1956.1-.3 -> Steinhoff or Ackermann (was unreachable, now wired).
- All DDR trees swap to GDR_1960s in 1960 (`CWIC_focus_tree_transitions.txt`, unconditional for DDR; unaffected).
- Dead: `GDR_1957_Neumann` (no loader anywhere), `DDR_1950s` (factor 0, no loader), events GDR_1956_UNREST.0-.11 (empty skeleton, no caller).
- Shared branches GDR_50s_ECON (econ plans + Volkspolizei military) were reworked last round; untouched, still lint-clean.

## Scores (Pass 1, 0-3)
| Area | Score | Evidence |
|---|---|---|
| Tradeoffs | 1 | Few exclusive pairs carry costs; most rewards are discontent/legitimacy ticks |
| CWIC mechanics | 1 | GDR balance-of-power and SED variables used; budget/development barely |
| Modifier range | 1 | Spirits lean on stability/PP/consumer goods |
| Clarity | 1 | Many event-only focuses; bare flag gates (fixed) |
| Diplomacy | 0 | Foreign focuses fire one-ended events at WGR/SOV/POL/KPA |
| Integration | 1 | 1956 chain and Neumann were disconnected (1956 fixed) |
| AI | 0 -> 2 | 4/68 forks weighted before, 59/68 after |
| Loc and icons | 2 | Wirth had no descriptions (fixed); otherwise complete |
| Layout | 2 | Coherent offsets; not changed |
| Off-history | 1 | Wirth softlock without WGR (fixed); many foreign events not existence-checked |

## Counts
| | Before | After |
|---|---|---|
| Focuses (18 files) | 476 | 476 |
| Focus days (cost x5) | 22,615 | 22,615 |
| Empty rewards | 2 | 0 |
| Missing loc | 15 | 0 |
| Flat-money calls in focus files | 0 | 0 |
| currentMoney gates (card-game triggers) | 259 | 259 (blocked) |
| Influence calls | 0 | 0 |
| Forks with AI weighting | 4 / 68 | 59 / 68 (all 9 unweighted are in dead DDR_1950s) |
| Lint FAIL | 406 | 259 (all currentMoney, blocked) |
| Lint WARN | 70 | 11 (all in dead DDR_1950s) |
| Permanent spirits per path | not measured | not measured |

## Changes by branch
See `GDR_1953_family_commit.txt` (plain English) and `GDR_1953_family_audit.csv` (rows marked done). Summary:
- **1956 crisis**: new `common/on_actions/DDR_1950s_on_actions.txt` (`on_monthly_DDR`) starts and resolves the DDR_1956 chain; Steinhoff/Ackermann now reachable.
- **Tree switches**: 16 `load_focus_tree` calls in my events now `keep_completed = yes`.
- **Wirth**: WGR-gone fallback, requirement tooltips, 14 descriptions.
- **Stubs/old steps** (Niekisch, Reimann, Schirdewan, Gerlach, Oelsner, Ackermann, Steinhoff, Neumann): real effects via policy swaps, policing step, economy steps, development progress.
- **Indian economy effects**: 15 replaced with `step_towards_*`.
- **Ideas**: 6 missing spirits defined; invalid tokens fixed.
- **Events**: 62 undefined pictures replaced; undefined wgr.10/.11 calls commented; AI chances on gdr_1953.3, SOV_GDR.1000, GDR_1955_Elections.1.
- **AI**: 55 forks weighted.

## Mandatory checks
1. Removed paths: only calls to undefined events (Ulbricht53.8/.9, GDR_Adam.0/.1/.15/.18/.20, wgr.10/.11), stub effects (no-ops) and the `tag = GDR` typo were removed. Old social steps and `policy_media_temp` idea writes were replaced by `swap_*_ideas`, which remove/add the same ideas. No flags, ideas, focus ids or tree loads were removed. **OK.**
2. Tags used: DDR, WGR, SOV, POL all exist. **OK.**
3. No `has_building`. **OK.**
4. No `free_building_slots` on province buildings. **OK.**
5. No `$PARAM$`; all scripted effects called with temp variables (`policy_target_temp`, `development_progress_change`). **OK.**
6. No `relative_position_id` added. **OK.**
7. No `limit` in `for_each_scope_loop`. **OK.**
8. Scopes: development progress inside `capital_scope`; WGR opinion inside `WGR = {}`; ledger fixes the Hungarian aftershock scope. **OK.**
9. Transitions file: DDR -> GDR_1960s unconditional in 1960; no flag or id I touched is read there. **OK.**
10. New pulse is `on_monthly_DDR` in a new DDR-prefixed on_actions file, not global `on_monthly`. **OK.**

Lint: 0 new FAIL vs baseline; 406 -> 259 (remaining all `currentMoney` in DDR_scripted_triggers.txt, blocked). `check_generated_content.py` fails with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (tool problem outside this family).

## Hooks and shared edits
See `ledger/GDR_1953_family.md` (1 shared edit: Hungarian_Revolution.txt aftershock scope).

## Cuts and merges
None.

## Focuses needing art
None newly; Neumann root uses `GFX_generic_focus_research_bandages` (placeholder, dead tree).

## WIP gates (cwic_wip_content_enabled) left in place
21 focuses across Dahlem (5), Herrnstadt, Nuschke 1953, Reimann, Schirdewan, Ulbricht (2), Adam (6, including the tree root), Nuschke 1955 (2), Ackermann (2). Consequences:
- The whole **Adam 1955 tree is locked** (root gated) though the NDPD election result can load it.
- **Ulbricht church branch softlock**: after Relax Persecution of the Junge Gemeinde, both follow-ups are gated, so Ten Commandments of Socialist Morals can never be taken.

## Not finished (plainly)
- Card-game money: 259 `currentMoney` gates and 242 `cwic_change_money` costs (CWIC_GDR_Card_Game_Effects.txt, not owned) unconverted.
- Reward conversion to budget/development: 17 instant-build/slot focuses and 5 permanent research slots untouched.
- `decrease_religion_policy` old step (6 uses) untouched: ladder direction unclear.
- Costs: every focus still 10 (50 days); SED 1953 trees (1,000-1,500 days) are longer than the ~1,230 days to the 1956 crisis.
- Diplomacy branches not built; no sphere/aid two-ended exchanges.
- Descriptions outside Wirth not reviewed for quality.
- Permanent spirit counts not audited.
- GDR_1957_Neumann has no loader (dead).

## Unverifiable without the game
- `on_monthly_DDR` firing (pattern used by `on_daily_<TAG>` elsewhere in the mod; monthly tag variant is engine-supported).
- DDR_1956.3 outcomes depend on GDR_Government_Support reaching -0.25 and `sed_intllgentsia_strength` > 0.029; balance untested.
- Whether `cwic_add_development_progress` shows its own tooltip.

## Suggestions (not built)
- A loader for Neumann: e.g. a 1957 "hardliner restoration" outcome when the Steinhoff/Ackermann government loses Soviet confidence.
- A real unification chain for Wirth's "The Unification of Germany" with a WGR answer and both trees reading the result.
- Two-ended Soviet aid for "Seek Soviet Economic Assistance"/"Request Soviet Aid in Factory Modernization" via `cwic_take_loan` (lender 11, SOV).
- GDR_1960s reading `DDR_1956_*_path` flags.
