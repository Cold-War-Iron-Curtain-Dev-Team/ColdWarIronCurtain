# Economy rework: Phase 2B Finance entry points

Stay on `econ-ic-rework`. B1–B20 and the [static inventory](economy_finance_trade_inventory.md) are complete at the caller-group level. Phase 2B has migrated DDR cards, paid special-project complications and Malaya/VIE conflict purchases. Keep native delivery, payment, compensation and the live economy rule. No new campaign sweep.

**Save policy (approved 2026-12-16): fresh campaigns only.** Saves from earlier economy implementations are unsupported. Do not write migration shims, compatibility aliases or reconstruction for them, and mark breaking commits with `!`. Saving, reloading and continuing a new campaign must still work without duplication, lost balances or corrupted schedules; keep binary reload checks in every runtime fixture.

## Start here

**Phase 2A offline checks implemented.** Read [replay instructions](economy_finance_trade_inventory.md#production-recorder-cwic_ft1), [offline evidence](economy_phase_2_preparation.md#phase-2a-offline-reconciliation) and the [Finance queues](economy_finance_trade_inventory.md#finance-and-exceptions). Run `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`. No retained runtime logs. Keep `econ-ic-rework`.

**Recorder retained.** [Seven controlled reloads](economy_phase_2_preparation.md#controlled-neutrality-follow-up) found no reproducible recorder-caused mutation. No correction or repeat investigation without new evidence. This was not a clean-load or universal equivalence result. Keep CWIC_FT1 for controlled closes; measure off-pulse actions directly.

**Phase 2B:** read the [Finance contract](economy_finance_trade_inventory.md#phase-2b-domestic-spending) and [DDR evidence](economy_phase_2_preparation.md#phase-2b-east-german-cards). All 262 DDR rows share one preview and execution contract. Strict PP and treasury surplus, non-consuming disabled rows 18/66/67 and fresh campaigns only are approved. No remaining card purchases use automatic borrowing.

**Special projects migrated.** Read the [classification](economy_finance_trade_inventory.md#phase-2b-special-project-outcomes) and the [engine and runtime evidence](economy_phase_2_preparation.md#phase-2b-special-project-outcomes). 398 paid options use strict elective spend; when unfunded they take the approved setback, never a loan. N1 test stand a is the only remaining compulsory `cwic_change_money` call in special projects. `python _tools/economy_check/special_project_census.py --compare` checks the worktree against the `57a001e474` oracle; `special_project_runtime.py build|check` rebuilds and checks the in-engine fixture. Runtime evidence needs the Steam-connected sandbox with Gotterdammerung logged active. Forcing `complete_prototype_reward_option` on an idle project crashes the game.

**MLA/VIE migrated.** See the [Finance inventory](economy_finance_trade_inventory.md#phase-2b-conflict-financing-mlavie) and [runtime evidence](economy_phase_2_preparation.md#conflict-purchase-verification). Run `python _tools/economy_check/conflict_finance_census.py --compare` against `d2976ac85c`. `conflict_finance_runtime.py build DIR` and `check --mode enabled|disabled FRESH.log RELOAD.log` exercise the purchase boundaries. The AI loop and duplicate description selector remain separate content defects.

**Environment migrated.** See the [classification](economy_finance_trade_inventory.md#phase-2b-environment-spending) and [runtime evidence](economy_phase_2_preparation.md#environment-implementation-and-runtime-evidence-2026-12-16). The ten land/water campaign tiers pay with strict elective spend after a PP and running-campaign recheck; the dead religion duplicate is deleted. Run `python _tools/economy_check/environment_finance_census.py --compare` against `62e6a99a4f`; `environment_finance_runtime.py build DIR [--disabled]` and `check --mode enabled|disabled FRESH.log RELOAD.log` exercise the boundaries. The Disabled frozen counter remains a reported rule defect.

**Religion campaign migrated.** See the [classification](economy_finance_trade_inventory.md#phase-2b-religion-campaign) and [runtime evidence](economy_phase_2_preparation.md#religion-implementation-and-runtime-evidence-2026-12-17). The confirm rechecks selection, eligibility (shared `religion_campaign_target_allowed`) and running campaign, recomputes the price and refuses a changed one, then pays with strict elective spend before PP and mission; entry clicks and Exit clear the selection. ROOT pays for sphere states. The Sunni missionaries grant is unchanged. Run `python _tools/economy_check/religion_finance_census.py --compare` against `af97e64201`; `religion_finance_runtime.py build DIR [--disabled]` and `check --mode enabled|disabled FRESH.log RELOAD.log` exercise the boundaries. The Disabled frozen counter remains a reported rule defect.

**Ordinary spending classified; batch 1 migrated.** See the [census and batches](economy_finance_trade_inventory.md#phase-2b-ordinary-spending-focuses-events-decisions) and the [batch 1 evidence and proposal](economy_phase_2_preparation.md#phase-2b-ordinary-spending-batch-1-space). `python _tools/economy_check/ordinary_finance_census.py` accounts for all 586 literal `cwic_change_money` calls against `64710ea523` (496 ordinary, 90 in other queues) plus 412 pass-through wrapper calls: 908 posting sites, of which 624 debits and 284 receipts. Batch 1 (three space launches, the joint-mission event) is migrated as approved: strict launch gates in both modes, rewards only when paid, an unfunded join resolves as the decline, AI weight 0 at or below .5 D. Run `ordinary_finance_census.py --compare` against `64710ea523`; `space_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled [--no-clicks] FRESH.log RELOAD.log` exercise the boundaries ([evidence](economy_phase_2_preparation.md#batch-1-implementation-and-runtime-evidence-2026-12-17)).

**Batch 2 split; 2a classified.** See the [split and 2a classification](economy_finance_trade_inventory.md#phase-2b-batch-2-elective-decision-purchases) and the [runtime probes and proposal](economy_phase_2_preparation.md#phase-2b-ordinary-spending-batch-2a-rgo-development). Batch 2 (266) = 2a RGO development 74, 2b VIE 50, 2c JAP 39, 2d generic and influence 32, 2e country decisions 71; `ordinary_finance_census.py --rows --batch 2a` and `--rgo` reproduce it. Probes: the AI respects a strict `custom_cost_trigger` on a global tier price; a decision cannot remove itself from its own `complete_effect` (`remove_effect` still runs, `fire_only_once` consumed).

**Batch 2a migrated as approved (2026-12-17).** All 74 RGO development decisions use a strict `custom_cost_trigger` at their price term with tier cost texts (`_blocked`/`_tooltip` variants included), `cwic_try_elective_spend` in `complete_effect` with the paid-only body, and a duration guard on `remove_effect`. `ordinary_finance_census.py --compare` covers batches 1 and 2a; `rgo_finance_runtime.py build|check` passed in Full and Disabled, fresh and binary reload, including human clicks ([evidence](economy_phase_2_preparation.md#batch-2a-implementation-and-runtime-evidence-2026-12-17)). 510 literal `cwic_change_money` calls remain. Batch 1 space cost texts lack `_blocked` variants (reported, not changed).

**Batch 2b migrated as approved.** `ordinary_finance_census.py --vie` gives the [50 VIE oracle purchases](economy_finance_trade_inventory.md#batch-2b-vie-decision-purchases-50). Both literal purchases now use .5 D: the engine read ±.499999 as ±4.99999 D. Do not copy that token. The separate Huu grant and 72 conflict GUI branches are unchanged. `--compare` covers batches 1, 2a and 2b; 508 literal calls and 356 `add_money_with_tooltip_effect` calls remain. `vie_finance_runtime.py build|check` exercises the [VIE cases](economy_phase_2_preparation.md#batch-2b-implementation-and-runtime-evidence). Space cost variants fixed separately in `08961a21c4`.

**Next: classify 2c JAP (39) and get approval before migrating.** Then 2d generic/influence (32) and 2e country decisions (71), each separately. Batch 2 has 142 outstanding purchases.

- Before migrating any family, account for every call, price, scope, prerequisite and reward, including repeatable and random branches. Preserve grants and compulsory financing. Get approval for changed choice availability, fallback outcomes and exact-funds rules. For elective choices test preview and execution after funds change, strict boundaries, duplicate resolution, rewards and ledger in Full and Disabled, AI and human selection, binary reload and the next close.
- Queue: ordinary spending batch 2 elective decisions (266), 3 event options with a free alternative (20), 6 decision obligations (9), 7 GUI effects (17), 4 focus costs (245) and 5 compulsory events (26); grants (265 with debug and preview lines) stay and 56 paired or imposed legs join the paired-transfer queue. Keep direct writes classified: `IncomeGenerator.txt` operating post, subsidy payer and service/lender legs, `common/scripted_guis/Finance_Tab.txt` payoff, seeds/reconstruction and freeze are not elective purchases. Handle loans, restructuring, intervention and paired transfers separately. No global wrapper.
- Phase 2 continues with Trade requests/entitlements, destination receipts, exclusive settlement and atomic reader/compensation cutover for fresh campaigns. Keep native authoritative. Phase 3 procurement/aid/credit; 4 dated state output and capital; 5 weighted IC, households and public works; 6 models, blocs, power and long-run controller validation. See [exit criteria](economy_industrial_capacity_spec.md#10-implementation-sequence-and-file-scope). Incidence and FX, sub-tick billing, concessions and custody need decisions before posting. Q7 retirement is approved. Manual is the default control preset; Assisted and Automated are optional (decided 2026-12-16).

## Retained evidence and sandbox reference

The following notes preserve the experimental controls, not instructions to rerun them. [Preparation](economy_phase_2_preparation.md) holds the full historical record.

## B20 result: one dispatch, two buyers, two productive closes

[Three short 1949 starts](economy_phase_2_preparation.md#b20-shared-steel-lots). Both paid registration orders produced five Singapore and two Kuwait basic goods in July and again in August. One June US steel left 0.58 in seller inventory after 0.42 applied. Buyer payments equalled US receipts of 0.00420 per run. US basic output matched the no-dispatch control. This proves carry in the fixture, not recovery into native production or fair rationing.

The disposable overlay used B17 B. At first pool sync restore the old US dispatch cost before applying its replacement, reserve the unit only once, and cap combined buyer shares at opening inventory. At the recipe debit reduce seller inventory by actual imported use, exclude it from domestic holds and guard payment by close and buyer. Keep forecasts separate from withdrawals.

## B19 result: pay for use, share the lot

[Two 1949 starts and one reload](economy_phase_2_preparation.md#b19-settlement-on-application-under-a-one-unit-offer). KUW won in both orders, used 0.06 steel for two goods in July and September and left 0.94 recorded for the USA each time. SGP got nothing. The paid arm transferred 0.00060 each productive close, never twice. August interruption and September retry reconciled through reload. The offer was capped, not the seller's physical stock.

Reload shortcut: copy the day-75 save into scratch `save games`, set `filename` in scratch `continue_game.json`, launch with `-continuelastsave -force_text_save` instead of hands-off, and verify mount, date and counter before accepting evidence. The B19 overlay was disposable.

## B18 result: deliver to the household pool

[B18 evidence](economy_phase_2_preparation.md#b18-household-material-receipts). Both free allocation and paid monthly bundles restored Singapore and Kuwait from zero to full final basic coverage at both starts. The USA supplied every tested dispatch. The 1980 output gap reversed in the allocation repeat; seller safety under scarcity remains open. No gated checkpoint showed native routes or lent CIC.

Balanced cash did not make the purchase efficient. In the first 1949 contract run, 136 payments transferred 0.544, but 63.36 steel and all 136 units each of aluminium, oil and tungsten exceeded same-close recipe use. Keep delivery separate from consumption. Neither the 1949 B/F solvency ranking nor B17's zero idle holds held consistently. Retain 70% as a comparator, not a calibrated floor.

## B17 result: basic first, construction floor

[B17 evidence](economy_phase_2_preparation.md#b17-basic-first-orders-over-three-years): ten isolated 1095-day sessions. Arm B priced input-feasible orders each close, gave basic goods first claim on 30% of civs and split the rest pro rata. It locked by accumulator and recomputed orders 14 days after each close.

- Against the 50% ceiling: world basic coverage within 1–3 points, USA, Canada and Sweden at 100%, and India at 74–81% against 100%. B also staffed 8–11% more construction, completed 10–16% more projects and held 22–26% fewer civs.
- Against the 20% ceiling: seven to eight points more world coverage for 4–6% less construction staffing.
- No idle holds; G and F left 4–12. Accumulator balances stayed under 0.1 IC-month per country with no drift. Mid-month recomputation only trimmed orders slightly; no sampled country lost inputs mid-month.
- Singapore and Kuwait: zero coverage for three years in all gated arms, 98–100% live.
- 1949 single runs: USA cash dipped to −206 (B) and −218 (G) but not in F or live, and Sweden borrowed in B and G. Repeat before attributing.
- Timing: no arm differed beyond run-to-run spread (repeat F 703–731 ms/day against 576–592).

This remains an imposed AI rule in a disposable overlay, not a Q7 controller or production behaviour.

## B16 result: size orders from inputs

[B16 evidence](economy_phase_2_preparation.md#b16-input-feasible-household-orders): 36 isolated 138-day sessions at both starts. B12b gates, the B14 single charge and the B11 hybrid were active in every arm except live. Each close, the order was the lesser of demand and input-feasible units, priced in points at that close's power factor. Recomputing it released orders whose inputs had gone. This is an imposed AI rule in a disposable overlay, not a Q7 controller or production behaviour.

- Single (20% fixed) left 40–44 civs in 28–32 countries reserved for nothing at every close. Feasible orders had none after the first close.
- Same 20% ceiling: USA staffing unchanged (213), more basic goods and higher coverage than Single. 50% ceiling: about 95% coverage for the USA, Canada and Sweden, but world staffed construction fell 24% (1949) and 19% (1980) against Single.
- Recovery: an order appeared at the first close after materials arrived, goods followed at the next close, and release came at the first close after they left (14–25 idle days). Rounding Singapore's 0.225 IC order up took its only civ for 61 days. An accumulator delivered the same goods without stopping construction but left 0.18–0.48 IC-months unsettled.
- Funded public works raised Singapore's infrastructure from two to six with no construction factory. Gated runs had zero export routes and zero lent CIC at every checkpoint.
- Timing stayed within run-to-run noise: 575–638 ms/day over 104 steady days, closes 988–1105 ms. Two slow 1980 first windows did not reproduce in repeats.

Open: ceiling and priority rule, release inside the month, settlement of accumulator balances, startup demand calibration without the legacy estimator, human and Assisted controls, and campaigns longer than 138 days.

## B14 result: charge households once

[B14 controls and conversion inventory](economy_phase_2_preparation.md#b14-consumer-goods-deductions-and-usable-capacity). Compare fresh starts with both native minima and all expected-value sources neutralised together. With 12 civs staffed and none free, the old 10% add-back still issued 50 points. Pass only reserved IC to the monthly owner. Keep fractional IC, fractional points and prior material holds separate. Repeat the zero, scarce and supplied controls before timing. Do not give the AI the test supply grants.

[B13 queue and public works controls](economy_phase_2_preparation.md#b13-factory-independence-and-public-works). Use signed changes against separate held counters. Preserve outside grants, 5% monthly carry and immediate demobilisation. Compare saved assignments and work across the whole queue: law readings changed without staffing changing, and the lead project can be saturated. Track state output separately. Test observer AI and player delegation separately; record missing controller functions as gaps, not successful automation.

## B12b result: keep native settlement

[B12b evidence and caller inventory](economy_phase_2_preparation.md#b12b-purchase-gates-and-whole-unit-receipts). Test fresh starts only for the proposed replacement. Gating twelve script sites and applying B6 on startup still allowed pre-pulse coal orders. Neutralising ordinary and subject offers exposed a separate Philippine light-metal sale to the USA. Removing targeted access too blocked the tested orders without global define changes. Scripted releases bypassed the tested hooks. Preserve preferential rights in the replacement; do not ship blanket suppression. An old Malayan route retained three CIC through the February close.

The signed bridge rounded 2.66664 units to three. Applying two and recording 0.66664 separately reconciled escrow through reload, but one existing deficit absorbed a unit before it reached a line. Require a consumer receipt, rules for remainders and interrupted cargo, and combined settlement and access trials before cutover. Do not count a national resource delta as delivery. B13 does not depend on solving this.

## B11 comparator

Carry the [hybrid comparator](economy_phase_2_preparation.md#b11-electricity-across-monthly-closes) forward. Leave native factory power alone. Remove only electricity caps and debits in the four CG recipes. Scale the common points rate once by `0.8 + 0.2 × energy_ratio` before rounding. Do not add a second construction or production modifier. The coefficient is not final. Keep metallurgical fuel separate. The frozen grid hid Sweden's deficit and left native AI seeing surplus.

At both bookmarks repeat B6 offer and subject suppression, disable the scripted CG buyer and reverse only recorded compensation. Check `resource.1250`, `cwic_trade_civ_neutrality` and the monthly owner. Compare with automatic buying restored. Save on close morning as well as the next day: in August 1949 the hybrid buyer created 50 routes lending 222 CIC for zero delivered goods. Count actual route records, not just displayed offers or later imports. Track stock and debits before clamps: even without electricity recipes, steel and aluminium floors can spend more than is available. Reject negative supply and recalculate any shock when local production changes.

## Rebuilding the test environment

The previous overlays, logs and saves were disposable and removed. Do not assume shell functions or Python state survived. Use the installed HOI4 1.20 game under `~/.local/share/Steam/steamapps/common/Hearts of Iron IV` and a separate temporary root per run. **`-userdir` and changing HOME alone did not isolate the real profile.**

- Use headless Sway with Xwayland, private runtime directory (0700), `WLR_BACKENDS=headless`, `WLR_RENDERER=pixman` and a 1280×720 output. Read the allocated X display from the Sway log. Copy only settings and the CWIC descriptor into the scratch profile. Enable CWIC followed by a dependent overlay in scratch `dlc_load.json`. Replace only `tests` and `common/bookmarks` there. Use the original `the_gathering_storm.txt` for 1949 or `1980.txt` with `NDefines.NGame.START_DATE = "1980.1.1.12"` for 1980.
- Run from the game directory using bubblewrap: read-only `/`, private `/dev` and `/proc`, writable scratch root, and **bind the scratch profile over the real absolute `~/.local/share/Paradox Interactive/Hearts of Iron IV` path**. Use private HOME, cache and runtime, unset host Wayland/Sway variables, use the nested DISPLAY, dummy audio and game library path. Launch `hoi4 -hands_off -start_tag=USA -start_speed=5 -force_text_save`. Verify the profile inode under `/proc/<pid>/root` matches the scratch profile. Never launch unisolated or stop unrelated game processes.
- In the overlay use `on_daily_USA` for a day counter and per-country logs. Instrument the actual monthly owner in country scope; `ROOT` inside a USA loop is not the sampled country. Day 1 is the bookmark date; the June/February close previously read day 9/31 before the daily increment. Key by date and marker. Use test cases with `success = { always = no }` and `fail` on selected USA counter values to generate deliberate `TEST_FAIL_*.hoi4` plaintext checkpoints the following morning. Set `last_date` past the last window. Budget roughly 120 MB per save. Check overlay errors and log completion markers, then stop only verified sandbox PIDs and remove scratch data after reconciliation.

**B16 harness notes.** `-start_speed=5` left the game at speed 1 (2 s per game hour, 48 s per day). Set `NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }` in the overlay to run unbound. On this host the headless output throttled vsynced GL to about 1 FPS. Run Sway with `WLR_RENDERER=gles2` on the AMD render node (`WLR_RENDER_DRM_DEVICE=/dev/dri/renderD129`). Give the sandbox only the NVIDIA device nodes and `renderD128`, and set `__GLX_VENDOR_LIBRARY_NAME=nvidia` and `__GL_SYNC_TO_VBLANK=0`. Each 138-day run then took about 170 s, including load. The `on_startup` effect has no scope; wrap it in a country scope. Global variables use `set_variable = { global.x = ... }`. The day-1 test counter starts at 0 so that the bookmark date logs as day 1. Construction lives in `countries.<TAG>.production.general_lines.building` and trade routes in `countries.<TAG>.resources.export`, not `exported`. Plaintext saves contain column-0 braces, so parse by brace counting, not indentation. The disposable B16 scripts may remain under `~/b16/kit`; verify them before reuse. B17 added arm `B`, a `long` mode in `build_overlay.py` (checkpoints at 15, 180, 365, 545, 730, 910 and 1090 days), a run length per batch spec (`name:start:arm:days`) and `long.py` for three-year summaries. Each three-year run took 12–15 minutes; checkpoint saves were parsed and deleted as the batch ran.

For accelerated B11 runs, use headless Sway with `WLR_RENDERER=gles2` and a private `/dev` exposing only the required render node if software rendering is too slow. Verify the nested display and profile mount before sending input. A scratch `continue_game.json` pointing to the shortage checkpoint and Singleplayer → Continue worked for reload; check the loaded date and counter, not just the launch arguments.

**B18 harness notes.** The original `~/b16/kit` is unchanged. The external B18 copy wrapped `build_overlay.py` in `build.py` and used `batch.py` with `name:start:arm:1095`. Rebuild from B17 if absent. Keep the requested arm in the run name: D, C, 60 and 80 all build on B. Change the ceiling only for 60/80. Verify the nested X socket, fail closed on a missing profile mount or final marker, and require seven parsed checkpoints for long runs.

- At the first post-start close log zero feasible basic orders with positive demand and civs (`B16Z`) and freeze recipients (`B16T`). Sample membership changed between campaigns. Pin tags for paired tests.
- At the first pool sync per date restore only the prior dispatch to the seller balance, set the replacement `country_resource_cost_*`, and adjust the seller pool by old minus new dispatch. Add receipts after clamping the buyer's domestic pool, including at mid-month. Remove the imported portion from the new domestic hold. Never add the same credit to national production.
- `report.py` joined `B16A` (close coverage/output), `B16R` (opening/free/sent/in/bill per input), `B16P` (cash deltas) and `B16F` (failure) to `long.py`. Reconcile by close and material, not just campaign totals. Reject any unmatched debit. For B19 add a batch ID and a separate applied-quantity receipt.

## Later integration gates

| Trial | Required evidence before cutover |
|---|---|
| Trade cutover gate | Preserve preferential access and content rewards, verify destination receipts, settle residuals and interrupted cargo, and repeat the B12b ledger tests under the full purchase gates. |
| CG conversion gate | Migrate B14's modifier sources and readers, preserve content benefits and verify staffing after live transitions before changing production. |
| Shared inventory regression | Reuse B20, then offer less than combined demand. Reverse claims, interrupt and reload. Reconcile native return or continued custody. Trace idle holds and settle accumulators on handover or annexation. |

Record results, limitations and next decision in the [preparation log](economy_phase_2_preparation.md). Keep native settlement authoritative until delivery and exclusivity pass. No production rule change follows automatically from a successful experiment.

## Approved transition: implementation gates

- Implement Manual (player decides; the default), Assisted (recommendations, explicit acceptance) and Automated (delegated execution) as control presets over identical accounts. Assisted and Automated are optional. Decide whether they are lobby settings or changeable per-country settings. Support separate delegation for taxes/spending, imports, allocation and investment. Preserve manual overrides, existing orders, budgets and critical alerts. Never let two controllers place the same order. Automation is not a performance substitute for Disabled.
- [Rule migration queue](economy_finance_trade_inventory.md#household-loop-and-rules): 118 direct trigger references in 42 scripts, not a complete dependency graph. Preserve policy rewards and retire frozen balances, crisis clearing, substitute consumer industry and insurgency PP upkeep together.
- Fresh campaigns only (approved). Disabled seeds `currentMoney = 1000000`, zeroes debt and freezes indicators; no simulation is ever enabled on such a save. Test both bookmarks, multiplayer ownership changes, delegation toggles and reloads within new campaigns. Before removing the rule, exercise the Q7 acceptance cases and interface handover checks. Do not treat hands-off runs as human delegation tests.
