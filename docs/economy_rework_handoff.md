# Economy rework: resume at B11

**First action: run B11 in disposable overlays on `econ-ic-rework`.** Do not reset to development, remove the rule, or start production cutover. The last completed experiment is B10 (`8c7184cd1a`). Phase 1 is complete. Draft 04 has initial owner support; more interface feedback is pending. Phase 2 is still in preparation.

Read [Phase 2 preparation](economy_phase_2_preparation.md) B9–B10 first, then [the specification](economy_industrial_capacity_spec.md) §§5–8 and 10.0. Use the [Phase 1 audit](economy_phase_1_audit.md) for baseline saves and the [interface handoff](economy_phase_1_5_handoff.md) for presentation. Paths below are relative to `Cold War Iron Curtain/` unless noted. Read GOTCHAS and `skill://cwic-hoi4-tools` before scripting.

## Decision carried forward

The project lead favours retiring Disabled in favour of one simulated economy with optional assistance and automation. The transition is deferred. Owner approval of the prototype is not approval of a breaking rule change. Q7 and Disabled regression checks still apply to production. Experiments may test global changes in isolation. B10's hybrid is a comparator, not a settled choice.

A developer proposed an API with vanilla fallbacks. The content API is now part of §10.0 regardless of the rule decision. It abstracts calls from focuses, events and decisions, not engine-owned construction, history, defines or autonomous trade. Start with a caller inventory for Finance and Trade, not an extra simulation or a second set of wrappers.

## B11: choose the electricity model

Run three Full arms at **23 May 1949 and 1 January 1980**. Keep trade suppression, compensation removal, CG auto-buy policy, staffing checks and non-power inputs identical. Also retain clean Disabled controls at both starts while Q7 stands. Never interpret an overlay with global defines as preserving Disabled.

| Arm | Native factory power | CG treatment |
|---|---|---|
| Current accounting | Unchanged | Existing coal recipes and floors |
| Hybrid | Unchanged | Remove electricity recipe caps and debits; scale monthly points once by native `energy_ratio` response |
| Scripted grid | Zero `NProduction.BASE_ENERGY_COST` and `ENERGY_SCALING_COST_BY_FACTORY_COUNT` | Apply the same CG response using scripted fulfilment; apply construction and line modifiers once |

1. Reproduce B10's 1949 control first. Inspect `common/scripted_effects/IC_Consumer_Goods.txt` (factory calculation, point allocation, input caps, debits and final output), `IC_Trade_Scripted_Effects.txt` (compensation), `common/on_actions/00_on_actions.txt`, `events/IC_Influence_events.txt` (`resource.1250`) and `common/dynamic_modifiers/0_dynamic_modifiers.txt`. Remove only recorded compensation offsets. Verify the modifier stays absent through close. Suppress offers and subject privileges as in B6. Check actual routes, not just the display.
2. Calibrate supply separately for each start. Snapshot full supply and native demand before shocking it. Use stable normal, roughly half, zero coal and restored supply windows **each spanning a monthly close**. B10's short partial and recovery windows measured line speed, not monthly CG recovery. Use separate matched starts or staggered months with controls. Log immediately before and after close; save during shortage, reload, and verify recovery at the next close. Check actual fulfilment; zero coal still leaves base energy. Reject accidental negative supply.
3. Start with B10's illustrative CG factor `1 - 0.20 × (1 - fulfilment)` in both alternatives. Use one effective points rate for allocation and production. In the grid arm reproduce the frozen-load comparison first; then vary factory load and generation to test real responsiveness. Do not present a fixed demand proxy as a functioning grid. Retain metallurgical coal separately. Test normal plants and AI investment incentives when native `energy_ratio` is always one.
4. Match construction by project, site, type and staffing; match production by line, variant and staffing, exclude other input shortages and normalise speed by summed active efficiency. Record sample sizes, actual progress, power generation/use, all four CG plans, input spending, realised output, household coverage, imports, shortages and cash/FX. Do a second pass with purchasing enabled to measure substitution. Include a large producer, a power-deficient country and a minor. Compare equal-duration monthly timings without save overhead.
5. Acceptance: no duplicate power bill, no free output from hidden pool overdrafts, no spurious GDP from delivery adjustments, unchanged fully powered output under matched inputs, monotonic shortage response, recovery and reload without stacked penalties. Explain AI divergence and unmatched samples. Compare complexity and measured cost before choosing. If a global change wins, mark it contingent on the rule decision.

B10 reference: US 1949 at 0.444% fulfilment retained 64.26% construction and 55.27% normalised production speed. Both native arms allocated 1,975 CG points; recipe limits halved delivered output in the shortage. The scripted experiment retained 1,582 points. Country consumption −1 did not reliably neutralise native load. These are observations, not balance targets.

## Rebuilding the test environment

The previous overlays, logs and saves were disposable and removed. Do not assume shell functions or Python state survived. Use the installed HOI4 1.20 game under `~/.local/share/Steam/steamapps/common/Hearts of Iron IV` and a separate temporary root per run. **`-userdir` and changing HOME alone did not isolate the real profile.**

- Use headless Sway with Xwayland, private runtime directory (0700), `WLR_BACKENDS=headless`, `WLR_RENDERER=pixman` and a 1280×720 output. Read the allocated X display from the Sway log. Copy only settings and the CWIC descriptor into the scratch profile. Enable CWIC followed by a dependent overlay in scratch `dlc_load.json`. Replace only `tests` and `common/bookmarks` there. Use the original `the_gathering_storm.txt` for 1949 or `1980.txt` with `NDefines.NGame.START_DATE = "1980.1.1.12"` for 1980.
- Run from the game directory using bubblewrap: read-only `/`, private `/dev` and `/proc`, writable scratch root, and **bind the scratch profile over the real absolute `~/.local/share/Paradox Interactive/Hearts of Iron IV` path**. Use private HOME, cache and runtime, unset host Wayland/Sway variables, use the nested DISPLAY, dummy audio and game library path. Launch `hoi4 -hands_off -start_tag=USA -start_speed=5 -force_text_save`. Verify the profile inode under `/proc/<pid>/root` matches the scratch profile. Never launch unisolated or stop unrelated game processes.
- In the overlay use `on_daily_USA` for a day counter and per-country logs. Instrument the actual monthly owner in country scope; `ROOT` inside a USA loop is not the sampled country. Day 1 is the bookmark date; the June/February close previously read day 9/31 before the daily increment. Key by date and marker. Use test cases with `success = { always = no }` and `fail` on selected USA counter values to generate deliberate `TEST_FAIL_*.hoi4` plaintext checkpoints the following morning. Set `last_date` past the last window. Budget roughly 120 MB per save. Check overlay errors and log completion markers, then stop only verified sandbox PIDs and remove scratch data after reconciliation.

## After B11

| Trial | Required evidence before cutover |
|---|---|
| B12: trade isolation | B4's zero AI fraction left 49 CG routes costing 109 CIC. Test global controls alongside B6 suppression, manual and AI orders, existing routes, autonomy changes and released subjects. Test zero total vs zero free civs, two buyers for one unit in reverse order, B8 rationing, embargo, partial shipping, cancellation and reload. Reconcile seller loss, buyer use, no duplicated output, one payment and no CIC charge. |
| B13: factory independence | Capture dated state baselines before changing buildings. Compare native queues with held offsite deltas, conversion, loss of control and reload. Preserve unrelated grants. Prove funded public works progress at 0, 0.4, 0.9 and 1.7 discretionary IC with CG absorbing the pool. Zero free is not zero assigned. |
| B14: CG deductions | Isolate vanilla locks, laws, ideas and construction availability. Compare gross and usable capacity before and after removing the native deduction. Charge household production once, conserve all inputs and identify content needing conversion. |
| B15: AI and performance | Compare matched monthly and longer runs at both starts. Record tick time, shortages, solvency, investment, stalled queues and recovery. Test human control separately from observer AI. Compare automation with direct orders, including takeover and reload. |

Record results, limitations and next decision in the [preparation log](economy_phase_2_preparation.md). Keep native settlement authoritative until delivery and exclusivity pass. No production rule change follows automatically from a successful experiment.

## Rule transition work for the next design session

- Define Manual (player decides), Assisted (recommendations, explicit acceptance) and Automated (delegated execution) as control presets over identical accounts. Decide which are lobby defaults versus changeable per-country settings. Consider separate delegation for taxes/spending, imports, allocation and investment. Preserve manual overrides, existing orders, budgets and critical alerts. Never let two controllers place the same order. Automation is not a performance substitute for Disabled.
- Inventory `common/game_rules/00_game_rules.txt`, `CWIC_game_rule_triggers.txt`, `CWIC_game_rule_effects.txt`, rule modifiers, AI, UI, localisation and content callers. The initial scan found 118 direct trigger lines in 42 scripts, not a complete dependency graph. Audit frozen balances, crisis clearing, alternative consumer industry rewards and insurgency PP upkeep before deleting any fallback.
- Decide save policy explicitly. Disabled seeds `currentMoney = 1000000`, zeroes debt and freezes indicators. Do not enable simulation on that state without a tested migration. Prefer fresh starts if reconstruction cannot be proven. Test both bookmarks, multiplayer ownership changes, delegation toggles and reloads. Update Q7, acceptance cases, Phase 6, interface contracts and cutover gates together only when the transition is agreed.
