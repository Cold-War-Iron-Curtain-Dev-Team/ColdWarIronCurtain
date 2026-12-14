# Economy rework: resume at B12b

**First action: close the B12 purchase leaks in disposable B12b runs on `econ-ic-rework`.** Use disposable overlays. Do not reset to development or change production during these trials. Phase 1 is complete. Draft 04 has initial owner support; Draft 05 moves it into native-sized windows, and more interface feedback is pending. Phase 2 is still in preparation.

Read [Phase 2 preparation](economy_phase_2_preparation.md) B6, B8, B11, B12 and D first, then [the specification](economy_industrial_capacity_spec.md) §§3, 5–8 and 10.0. Use the [Phase 1 audit](economy_phase_1_audit.md) for baseline saves and the [interface handoff](economy_phase_1_5_handoff.md) for presentation. Paths below are relative to `Cold War Iron Curtain/` unless noted. Read GOTCHAS and `skill://cwic-hoi4-tools` before scripting.

## Decision carried forward

The team approved retiring Disabled. [Q7](economy_industrial_capacity_spec.md#8-monthly-order-migration-and-performance) now requires one simulated economy with Manual, Assisted and Automated controls. Assisted is a proposed default, not a settled lobby setting. Global changes are eligible for comparison. Keep the live rule intact until replacement controls, caller migration and save policy pass review. B11 selects the hybrid for testing, not release.

A developer proposed an API with vanilla fallbacks. The content API is now part of §10.0 for all controllers. It abstracts calls from focuses, events and decisions, not engine-owned construction, history, defines or autonomous trade. Start with a caller inventory for Finance and Trade, not an extra simulation or a second set of wrappers.

## B12 result: no trade cutover

[The B12 runs](economy_phase_2_preparation.md#b12-trade-isolation-and-physical-receipts) isolated the signed steel fixture but not the full market. High trade cutoff plus zero AI trade fraction still allowed human coal orders and automatic CG routes. Do not ship those defines. One 1980 route survived offer suppression. A newly released subject briefly lacked the modifier. Native embargo alone failed to block a new hold; the bilateral CWIC checks worked. Partial native shipping produced fractional imports while retaining the CIC charge.

**B12b:** inventory and gate every `create_import` and auto-buyer before replacing it. Compare B6 plus zero AI fraction without the high cutoff against B6 alone. Start suppression before player input and reapply it on release and status changes. Try a human order before the first daily pulse, an existing route, an embargo between dispatch and arrival, and a partial receipt through reload. Check that holds really restrict other spending and that delivery cannot become domestic GDP, a second CG input, a new export or a second budget posting. Require fresh starts if active native deals cannot be isolated. Keep native settlement authoritative meanwhile.

## B11 comparator

Carry the [hybrid comparator](economy_phase_2_preparation.md#b11-electricity-across-monthly-closes) forward. Leave native factory power alone. Remove only electricity caps and debits in the four CG recipes. Scale the common points rate once by `0.8 + 0.2 × energy_ratio` before rounding. Do not add a second construction or production modifier. The coefficient is not final. Keep metallurgical fuel separate. The frozen grid hid Sweden's deficit and left native AI seeing surplus.

At both bookmarks repeat B6 offer and subject suppression, disable the scripted CG buyer and reverse only recorded compensation. Check `resource.1250`, `cwic_trade_civ_neutrality` and the monthly owner. Compare with automatic buying restored. Save on close morning as well as the next day: in August 1949 the hybrid buyer created 50 routes lending 222 CIC for zero delivered goods. Count actual route records, not just displayed offers or later imports. Track stock and debits before clamps: even without electricity recipes, steel and aluminium floors can spend more than is available. Reject negative supply and recalculate any shock when local production changes.

## Rebuilding the test environment

The previous overlays, logs and saves were disposable and removed. Do not assume shell functions or Python state survived. Use the installed HOI4 1.20 game under `~/.local/share/Steam/steamapps/common/Hearts of Iron IV` and a separate temporary root per run. **`-userdir` and changing HOME alone did not isolate the real profile.**

- Use headless Sway with Xwayland, private runtime directory (0700), `WLR_BACKENDS=headless`, `WLR_RENDERER=pixman` and a 1280×720 output. Read the allocated X display from the Sway log. Copy only settings and the CWIC descriptor into the scratch profile. Enable CWIC followed by a dependent overlay in scratch `dlc_load.json`. Replace only `tests` and `common/bookmarks` there. Use the original `the_gathering_storm.txt` for 1949 or `1980.txt` with `NDefines.NGame.START_DATE = "1980.1.1.12"` for 1980.
- Run from the game directory using bubblewrap: read-only `/`, private `/dev` and `/proc`, writable scratch root, and **bind the scratch profile over the real absolute `~/.local/share/Paradox Interactive/Hearts of Iron IV` path**. Use private HOME, cache and runtime, unset host Wayland/Sway variables, use the nested DISPLAY, dummy audio and game library path. Launch `hoi4 -hands_off -start_tag=USA -start_speed=5 -force_text_save`. Verify the profile inode under `/proc/<pid>/root` matches the scratch profile. Never launch unisolated or stop unrelated game processes.
- In the overlay use `on_daily_USA` for a day counter and per-country logs. Instrument the actual monthly owner in country scope; `ROOT` inside a USA loop is not the sampled country. Day 1 is the bookmark date; the June/February close previously read day 9/31 before the daily increment. Key by date and marker. Use test cases with `success = { always = no }` and `fail` on selected USA counter values to generate deliberate `TEST_FAIL_*.hoi4` plaintext checkpoints the following morning. Set `last_date` past the last window. Budget roughly 120 MB per save. Check overlay errors and log completion markers, then stop only verified sandbox PIDs and remove scratch data after reconciliation.

For accelerated B11 runs, use headless Sway with `WLR_RENDERER=gles2` and a private `/dev` exposing only the required render node if software rendering is too slow. Verify the nested display and profile mount before sending input. A scratch `continue_game.json` pointing to the shortage checkpoint and Singleplayer → Continue worked for reload; check the loaded date and counter, not just the launch arguments.

## Remaining experiments

| Trial | Required evidence before cutover |
|---|---|
| B12b: exclusivity and settlement | Close the leaks above. Reuse B12’s zero-total and zero-free cases, reverse-order rationing, hard input reservations and before/after-payment reloads. Reconcile seller loss, buyer use, one payment and no CIC charge. |
| B13: factory independence | Capture dated state baselines before changing buildings. Compare native queues with held offsite deltas, conversion, loss of control and reload. Preserve unrelated grants. Prove funded public works progress at 0, 0.4, 0.9 and 1.7 discretionary IC with CG absorbing the pool. Zero free is not zero assigned. |
| B14: CG deductions | Isolate vanilla locks, laws, ideas and construction availability. Compare gross and usable capacity before and after removing the native deduction. Charge household production once, conserve all inputs and identify content needing conversion. |
| B15: AI and performance | Compare matched monthly and longer runs at both starts. Record tick time, shortages, solvency, investment, stalled queues and recovery. Test human control separately from observer AI. Compare automation with direct orders, including takeover and reload. |

Record results, limitations and next decision in the [preparation log](economy_phase_2_preparation.md). Keep native settlement authoritative until delivery and exclusivity pass. No production rule change follows automatically from a successful experiment.

## Approved transition: implementation gates

- Implement Manual (player decides), Assisted (recommendations, explicit acceptance) and Automated (delegated execution) as control presets over identical accounts. Decide which are lobby defaults versus changeable per-country settings. Support separate delegation for taxes/spending, imports, allocation and investment. Preserve manual overrides, existing orders, budgets and critical alerts. Never let two controllers place the same order. Automation is not a performance substitute for Disabled.
- Inventory `common/game_rules/00_game_rules.txt`, `CWIC_game_rule_triggers.txt`, `CWIC_game_rule_effects.txt`, rule modifiers, AI, UI, localisation and content callers. The initial scan found 118 direct trigger lines in 42 scripts, not a complete dependency graph. Audit frozen balances, crisis clearing, alternative consumer industry rewards and insurgency PP upkeep before deleting any fallback.
- Decide save policy explicitly. Disabled seeds `currentMoney = 1000000`, zeroes debt and freezes indicators. Do not enable simulation on that state without a tested migration. Prefer fresh starts if reconstruction cannot be proven. Test both bookmarks, multiplayer ownership changes, delegation toggles and reloads. Before removing the rule, exercise the Q7 acceptance cases and interface handover checks. Do not treat hands-off runs as human delegation tests.
