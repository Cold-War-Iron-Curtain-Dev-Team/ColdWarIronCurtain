# Intelligence merge implementation and acceptance

The source fixes and release-prep work for MKUltra, Warsaw Pact / Soviet Psychotronics,
LaR Cold War operations, Core Espionage, Operation Gladio, and Stage 9a/9b Black Ops
projects are implemented. **Native HOI4 acceptance on the final head remains required
before merging `mkultra-dev` into `development-branch`.**

## Implemented behavior

- **Branch & asset hygiene:** Removed the 812 files accidentally resurrected by
  `9afe0eae25`, relocated `_tools/intelligence/*` to repo root, removed dead test/joke
  sprites in `interface/_espionage_portraits.gfx`, declared `GFX_idea_USA_MKUltra` in
  `interface/USA_MKUltra.gfx`, fixed `.dds` -> `.tga` portrait paths, and repointed
  missing `CIA_ALBANIA_*.png` sprite entries to valid covert-ops textures (0 missing
  textures in feature `.gfx` files).
- **USA MKUltra:**
  - Versioned MKNAOMI/MKOFTEN migration restores archive and cancellation states
    without replaying costs or rewards.
  - 1970 MKNAOMI EO forecloses uncommissioned `state = 1` -> `10` silently without
    firing `cwic_mkultra.365`; `_comply`/`_conceal` preserve terminal states `8/9/10`,
    free review slots and missions, and guard `cache_retained`.
  - Restricted Artichoke finding application to active charter (`stage = 3`), replaced
    `always = no` Grill Flame timeout/cancel stubs with skeptical resolution, and fixed
    focus tooltips, archive default flags, AI second-slot/two-study triggers, mission
    reconcile, GUI dirty flags, and records-room / case-file presentation.
- **SOV & WP Psychotronics:**
  - Removed global `fire_only_once = yes` from multi-country events
    (`cwic_wp_directorate.23`, `cwic_wp_psych.21`) and added per-country archive notice
    guards.
  - Fixed `GetWPPsychSelectedStage` Active/Review branches (`stage = 2/3`), Card 1
    precedence, Card 9 cancelled state, Project X GUI reconcile/dirty flags,
    `original_tag = SOV` follow-up guards, member mission `cancel_trigger`, and loc
    formatting/color tags.
- **LaR Operations & Interplay:**
  - Added `remove_operation_token` across all 13 `outcome_extra_execute` blocks in
    `CWIC_cold_war_operations.txt`, wired `CWIC_interplay_defector_exfiltrated = yes` on
    `operation_exfiltrate_defector`, expanded `operation_sponsor_coup` to all 19 CWIC
    ideologies, removed nonexistent `has_tech = nuclear_reactor`, added self-target
    guards, and fixed typo'd operation sprites.
- **Core Espionage & UI:**
  - Economy & math: Catalogue costs remain in millions (`$1M-$125M`) and convert to
    billions (`× 0.001`) in `CWIC_espionage_calculate_selected_operation` (`$M` / `$B`
    display); Mission Type 5 casualty typo fixed (`0.05/0.08`); black-market cost boost
    and smoothed counter-intelligence curve wired; agency maintenance synced.
  - Multi-slot, MIA queues & Abort: Idempotent Slots 1–3 reconcile preserves Slots 2/3;
    per-seat MIA FIFO queues (`CWIC_esp_mia_q_page_1..5`, `CWIC_espionage_advance_mia_queue`)
    prevent overwriting captures across squads; Slot 1–3 Abort Operation decisions added;
    unwired `embeded_ongoing_tab` hidden; `wia_recovery_effect` and Gladio startup gated
    by `CWIC_espionage_enabled_trigger`.
  - Recruitment, names & UI: Fixed Replacement Agent re-use and KIA/WIA/MIA/XP reset on
    all 5 seats; added 40 Polish first/surnames (`POL.id`) + universal fallback; fixed
    loyalty tier scale; wired `urban_surveillance_density`, `insurgency_resilience`,
    differentiated Synergy 35, and opened Western Synergies 41–45; fixed estimate
    overlap, agency logos (`GetBlackOpsAgencyLogo`), and all tooltips (0 `MY_TOOLTIP2`).
- **Operation Gladio (`1000`, tokens `351–3518`):**
  - Added `LUX.id` at index 9 of `GLADIO_MEMBER` aligning all 15 nations and startup
    arrays; added `CWIC_espionage_resolve_gladio_index`, blackmail & coup preparation
    odds bonuses, ROOT-scope array clamping, `353` stay-behind activation, `3515/3516`
    non-softlock fixes, and activated Coup `3518` (`run_gladio_coup_script_effect` for
    ITA Piano Solo / Golpe Borghese + generic European pro-Western coups).
- **Black Ops Campaigns — Stage 9a & Stage 9b (50 project tokens):**
  - Stage 9a polish (`1` Bay of Pigs `100–116`, `500` UIA `500–506`): concurrent-launch
    guards, BoP recount/aircraft fixes, Phase 1–3 titles/pictures, and campaign-completion
    removal from `black_ops_project_list`.
  - Stage 9b Baltics (`501`, tokens `510–516`): re-enabled on SOV startup with full
    7-operation chain, progressive unlocks, completion cleanup, and English loc.
  - Stage 9b CIA Tibet (`20000`, tokens `20000–20009`) & Operation Valuable (`20050`,
    tokens `20050–20054, 20056–20061`): fixed misplaced news sprites/titles, wired full
    builders/outcomes/progressive prerequisites (including `20056`/`20057` mutual
    exclusion), filled all empty reward entries, fixed `"PLA"` typos, and enabled
    campaign description panels.
- **Windows 95 Release Event:**
  - Wired `USA_TECH.10` (August 24, 1995) and global `USA_TECH.110` (`CWIC_news_world`)
    with custom Windows 95 startup chime (`sound/cwic_windows_95.asset` ->
    `sound/events/cwic_windows_95_startup.wav`) and bespoke event artwork
    (`interface/CWIC_windows_95.gfx`).

## Source regression checks

Run from the repository root:

```powershell
python "_tools/intelligence/check_merge.py"
python -I "_tools/intelligence/check_projects.py"
python "_tools/test_espionage_recruitment.py"
python "_tools/intelligence/check_release_hygiene.py"
git diff --check $(git merge-base origin/development-branch HEAD)
```

The automated suites validate effect/trigger ASTs for MKNAOMI migration & 1970 EO
guards, operation preview/launch/closeout/abort/reconcile/MIA FIFO queues, all 156
mission-family/risk bounds, recruitment & Polish/fallback names, all 50 project tokens
across Bay of Pigs, UIA, Baltics, Tibet, and Valuable, Operation Gladio alignment and
Coup `3518`, engine-documented command coverage, BOM/encoding/brace hygiene, PNG bit
depth, sprite/texture integrity, and English localisation completeness. **These tests
are not an HOI4 engine simulation or a substitute for native in-game verification.**

## Native evidence collected on November 5, 2026

- HOI4 1.19.4.2, isolated CWIC candidate plus a disposable fixture overlay.
- Revision `60dad913125bf05c4b4a5fcffd1911c8ec5f07e7` reached the main menu and
  a fresh, paused USA campaign on May 23, 1949.
- Diagnostic files and the frozen source snapshot are retained under
  `G:\CWIC-Merge-Acceptance-20261105`.

## Remaining native sign-off gates

1. Launch HOI4 on the final `mkultra-dev` head (1949, 1960, 1970, 1980 bookmarks) and
   verify `error.log` reports zero feature-owned parser, sprite, sound, or loc errors.
2. In-game USA & SOV smoke tests: recruit/replace a 5-man squad (including `POL`),
   verify `$M`/`$B` costs, launch parallel Slots 1–3, abort a slot, verify MIA
   exchange/disavow event & decision queue, and inspect Black Ops tooltips and logos.
3. Verify Operation Gladio (`LUX` index 9, blackmail tokens, Coup `3518` on `ITA` and
   a non-`ITA` NATO target) and Stage 9a/9b project chains (`1`, `500`, `501`, `20000`,
   `20050`) in the Black Ops panel.
4. Exercise MKUltra (case-file folder UI, 1970 MKNAOMI EO, Artichoke, Grill Flame) and
   WP/SOV Psychotronics (multi-country archive notices, Project X, Directorate stages).
5. Console-test `event USA_TECH.10` and `event USA_TECH.110` to confirm the Windows 95
   startup chime plays cleanly and both event pictures render inside their frames.

The actual merge into `development-branch` is a separate action.
