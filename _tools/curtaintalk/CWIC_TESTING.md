# Testing CurtainTalk in CWIC

## CWIC Reference Encyclopedia

The [Macintosh edition](ENCYCLOPEDIA.md) ships with this branch. Use a clean test profile with only this worktree's mod enabled. Confirm that fresh logs are under the isolated profile and that the running game has CWIC's bookmarks and the book launcher. Stop on a profile or mod mismatch. Keep the regular launcher files, settings and saves intact. Never install a second exported encyclopedia package over the shipped one.

1. Start the USA in 1980. Click the book by News while paused. Check the existing Quadra sound, Happy Mac, Welcome, twelve extensions and progress, Finder and library sequence. The authored duration is 8.42 seconds. Verify that clicks through the loading image do nothing. Check the same sequence with Restart at speed five.
2. Capture the index and each of the twelve articles. Check all Related links and a full Next cycle. Try **Factions → See: Treaties → Index → Resume: Treaties**. Move the case and confirm clicks still line up. Click its opaque areas over a province and verify that selection stays put.
3. Test Quit, Close and the book toggle. Advance the clock, reopen at the remembered index without a second boot and resume. Save with the reader closed, exit, reload and resume. Repeat with an article visible, then Restart. Check a second country and a fresh 1949 campaign for independent state. Log any replay on loading a still-open startup route separately.
4. Check the full case and book at 1920 × 1080, 1600 × 900 and 1366 × 768 at 1.0, then a larger UI scale. Check the food and budget readouts, expanded music controls, Intro, News, Help and Finance. Check availability with the economic systems disabled.
5. Save screenshots, exact revision, profile, UI scale and log findings. At 1.0 scale record the 620 × 476 display starting 38 pixels right and 34 down from the case origin. Use `node tools/measure_motion.js examples/encyclopedia.ct r0 recording.mkv --buttons` with the cursor outside the display. Compare the cue order and actual timing to the stack. Report cold and repeat timing separately.

**Evidence boundary.** Automated tests simulate the generated country effects, verify every link and compare the startup pixels at cue boundaries. Native appearance, sound, window stacking, input and saved-country behavior require the game checks above. The older measurements below are for other stacks.

### Native run on 19 December 2026

HOI4 1.20.2.1 (bf84), DirectX 11, CWIC only, local non-Ironman saves. The first 1600 × 900 run used the original placement from e31c6a708a. It exposed a conflict with the wrapping alert icons. The remaining runs used the corrected launcher group under the clock. The first three recordings precede the fractional-scale texture fix. The final row uses the corrected textures.

| USA or UK in 1980, UI scale 1.0 | Black screen to index | Largest cue offset | Distinct pictures |
| --- | ---: | ---: | ---: |
| UK first open, paused, 1366 × 768 | 8.367 s | 30 ms | 34 / 34 |
| USA restart, paused, 1600 × 900 | 8.383 s | 30 ms | 34 / 34 |
| USA restart, speed five, 1920 × 1080 | 8.384 s | 50 ms | 34 / 34 |
| USA restart after fixes, paused, 1600 × 900 | 8.400 s | 26 ms | 34 / 34 |

The table covers unobstructed 60 fps captures. The elapsed interval includes the black screen. The motion tool measures the subsequent cues relative to the first change. The authored route lasts 8.42 seconds. The game's audio level envelope tracked the existing Quadra cue on two starts. A click on a future article during startup left the index and map selection unchanged.

A tooltip covered the first US recording. The first restart recording included a return to the map and missed a short picture. Two centered speed-five runs had campaign events over the display. Dragging the case right kept the screen readable through an event. Events can still cover the reader.

Across the runs 53 still captures matched the expected article and index renders within eight levels per RGB channel. All twelve Next links, the wrap to page one, all twelve Related links and the moved window worked. Close, Quit and the book preserved the bookmark. The closed US save reopened at **Resume: Treaties**. The open save restored the article directly. Switching to the UK in the same campaign gave a clean first boot and **Resume: Museum** after reading. The USA still resumed Treaties on return. Restart cleared Resume.

Finance and the reader opened side by side. News and Intro opened, music expanded, and Food, Budget and Help showed their tooltips. At 1920 × 1080 with UI scale 1.25, a fresh USA game on 23 May 1949 with Economy Simulation and Stock Market both disabled played the opening and started without a bookmark. Campaign starts opened, closed and resumed.

At 125% the initial index showed lines where an animated sprite sampled a neighbouring frame. The exporter now adds a transparent margin with the edge colour, and includes a shared column at moving edges. The corrected opening and reopened indexes matched pixel for pixel. The lines between the progress bar and extension icons disappeared. At 100%, compositing the 33 rebuilt strips over the index using the exported GUI coordinates reproduced all 34 original images exactly.

On the corrected build three GDI recordings failed the ordering check. They included partial draws or black frames, some of which also obscured the case and map. A Windows Desktop Duplication recording of the same region in the same game session passed. If this occurs, check the surrounding map and repeat with FFmpeg’s `ddagrab` input before attributing blank frames to the stack.

The isolated runs logged shader, icon and setup UI errors. The logs contained no entries matching the encyclopedia's scripts, sprites or sound. Loading a save made midway through startup and multiplayer were outside these checks.

### Standalone test packages

For compiler development only, `node cli.js motion examples/encyclopedia.ct encyclopedia-motion.zip` creates an unmounted sample with debug events. It lacks the hardware, campaign persistence and native chime supplied by the shipped host. Use a test environment without the shipped reader for this sample.

Use the [museum example](examples/museum.ct) first to check navigation and graphics independently. Then use the [market example](examples/market.ct) to test the Finance actions. Each package installs its own console events. Checking out the branch alone will not register them.

## 1. Build the packages

From the CWIC repository root, run these commands with Node.js 18 or newer. No dependency installation is needed.

```sh
cd _tools/curtaintalk
node build.js
node --test
node cli.js check examples/museum.ct
node cli.js check examples/market.ct
node cli.js cwic examples/museum.ct museum-cwic.zip
node cli.js cwic examples/market.ct market-cwic.zip
```

The museum starts on a clickable card at 0 ms. The market reaches its first menu at 2500 ms. The CLI refuses to overwrite an existing archive. Choose a fresh name on a second run.

You can also open [HyperCurtain.html](HyperCurtain.html) locally, use the filename menu to choose a stack, and choose **Export → CWIC package**. The editor and CLI share the same exporter.

## 2. Load the test files

1. Use a separate local checkout of `curtaintalk-dev` for game testing. Close HOI4 before copying files.
2. Extract the archive into a temporary directory. Copy the contents of its **Cold War Iron Curtain** folder into the checkout's **Cold War Iron Curtain** folder. Avoid a second nested mod folder. Leave the archive's source and README outside the mod.
3. Confirm that the market event file, for example, is at `Cold War Iron Curtain/events/ct_market_debug.txt`. Check the other paths in the cleanup table below.
4. Launch the test checkout through your local mod setup. Start a single-player campaign with access to the console. Close Finance before opening a card. Both panels occupy the same area at (5, 78).

There is no automatic launch on game start. The exported cards use a static final frame at twice the logical resolution. A **Continue** button advances cards that would move on automatically. The timing, stepped fades and progress bar play in HyperCurtain. The game export bakes text into the textures.

## 3. Exercise the two stacks

The following are expected results to check in HOI4. Automated tests cover the exported files and simulated editor controls. In-game behavior remains unverified.

| Action | Expected result |
| --- | --- |
| Run `event ct_museum_debug.1` | The amber **After Hours** card opens. |
| Enter the reading room, then return to the index | Six dither levels appear. Back returns to the first card without leaving an extra panel. |
| Run `event ct_museum_debug.2` | The museum panel closes. |
| Run `event ct_market_debug.1` | The **Market Wire** boot card opens. Choose **Continue** to reach the desk. |
| Choose **Archive >**, then **< Back** | The weekly record card appears and then the desk returns. |
| Try **Quotes**, **Portfolio** and **Archive > → Weekly record** separately | With the stock system ready, the card closes and the requested Finance view opens. Close Finance and reopen the stack between checks. |
| Try a campaign with the market disabled | Finance actions are disabled. Navigation and **Close** should still work. |
| Run `event ct_market_debug.2` twice | Both calls leave the market cards closed. This clears the test card flags only. |
| Save and reload with a card open, then reset and reopen | Check for duplicate panels, stale flags and broken buttons. Repeat at your usual UI scale. |

If a test fails, record the stack, card, country, game date, UI scale and the first matching entry in `logs/error.log`. Include the branch commit and the exact steps to reproduce it.

## How the game connects to a stack

The stack name sets the file and flag prefix. For `STACK market`, call `ct_market_start = yes` from a country-scoped effect to open the first card or `ct_market_stop = yes` to clear that stack's flags. A card uses one country flag, such as `ct_market_card_desk`. The exporter clears the previous flags before activating the next card.

The market chart uses sample data. Clicking an enabled OPEN button clears the stack, then calls the following game effects in order.

| CurtainTalk action | First effect | Second effect |
| --- | --- | --- |
| `OPEN quotes` | `cwic_stock_open_finance_screen` | None |
| `OPEN portfolio` | `cwic_stock_open_finance_screen` | `cwic_stock_click_portfolio` |
| `OPEN history` | `cwic_stock_open_finance_screen` | `cwic_stock_click_history` |

Each OPEN button requires the `cwic_stock_enabled` trigger and the global flag `cwic_stock_ready`. The definitions and Workbench origin were checked at [CWIC commit 8285709](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/tree/82857092c88b5f4748650758feb379661888fe03).

- [Stock screen effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Stock_Market_Screen.txt)
- [Stock screen triggers](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Stock_Market_Screen.txt)
- [Stock availability](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Stock_Market_Triggers.txt)
- [Workbench layout](../../Cold%20War%20Iron%20Curtain/interface/CWIC_Stock_Market_Workbench.gui)

## Motion packages

A motion package plays `WAIT`, `FADE` and `VISUAL` in the game and shows `LIVE` values. Build one with `node cli.js motion <stack.ct> <archive.zip>` and install it as in section 2. Its ids start with `ctm_`: `event ctm_<name>_debug.1` opens it and `event ctm_<name>_debug.2` closes it. [motion.json](README.md#the-motion-package) in the archive lists every way into a card, its cues and its live values.

### What was measured

Measured on HOI4 1.20.1 on 16 and 17 December 2026, in an isolated game copy with its own profile. Each play was recorded at 60 frames a second and every recorded frame was held against the offline player in [src/motion.js](src/motion.js) with [tools/measure_motion.js](tools/measure_motion.js). A play passes when every frame is one whole picture of the route, the pictures come in order, none is missing, and each is within 50 ms of its time.

| Check | Where | Result |
| --- | --- | --- |
| All 13 visual-effect routes of [effects.ct](examples/effects.ct) | Base game, test mod | Pass, paused and at speed 5. Totals within 23 ms. A step due for under 50 ms is sometimes passed over. |
| Every kind of route in [test/trial.ct](test/trial.ct), and the museum fade | Base game | Pass. One play in about 60 had its last two changes about 350 ms late at speed 5. Not reproduced in six more takes. Cause unknown. |
| Close in the middle of a play, then start again | Base game | Pass. The play starts from the beginning. |
| A button pressed while still covered | Base game | Nothing happens. The same press after it shows works. |
| Save with a card open, then load | Base game | The card plays its way in again from the start, on time. |
| The two start-up sequences, 620 × 630 px, 2.5 s | Base game over the map; CWIC over the Finance Workbench (1980 start) | Pass, except the first play of each in CWIC: one long game frame near 2.1 s, pictures 58 and 67 ms late, then on time. Second plays pass. |
| [desk.ct](examples/desk.ct): six live texts and a live plot | Base game with known figures | Pass on the way in and on the way back through blinds: texts and plot match the expected values pixel for pixel. Figures changed while the card was open appeared in place (seen in a frame, not measured). |
| The start-up sequences opened by Finance through the shipped hook | CWIC, 1980 USA start | Plays on the first open and not on later opens. Plays once more for the 2.x look (forced by a test button). Plays when Finance is opened from the Venture terminal. No frame mixes two pictures. The first picture is held too long on first show: 75 ms on a quiet open, 225 ms from Venture, about 270 ms with the clock at top speed, where the second picture is never seen. The rest keeps time. |
| The clock at top speed during a sequence | CWIC, 1980 USA start | Four game days passed during and just after it, and it played to the end. The play flag was still set at three days and gone at thirteen. The seen flag stayed. |
| Save with Finance open, then load | CWIC, 1980 USA start | With a clear on `on_startup`, which never runs on loading, the sequence played again. With the shipped daily clear and the save made after it, nothing played (120 s recorded across the load). |
| The desk in CWIC | CWIC, 1980 USA start, day one | Date, treasury (1508.0), issues (9), weeks (0), the selected asset (NYSE basket) and its quote (723.755) match the game log and the Finance screen. The first show lost one early fade picture to a long game frame. The chart was empty: there are no weekly closes on day one. |

Not yet seen in the game: the desk's chart with CWIC's own price history (it needs weeks of game time), the 2.x look reached by date in a 1990 game rather than forced, and other UI scales.

### What to expect

| Behavior | Why |
| --- | --- |
| A step shorter than about 33 ms may not be seen. | The game draws a frame every 17 to 33 ms. The order never changes. |
| The first play of a package in CWIC holds its first picture too long, by 50 to 270 ms, longer when the game is busy. | Observed in CWIC only, cause unknown. Later plays were on time. |
| A covered button cannot be pressed. A shown button can be pressed at once. | Covers block clicks until they turn transparent. |
| A card that is open when a save is loaded plays its way in again. | The game shows the window anew. The Finance start-up sequence avoids this by putting itself away after three game days. |
| Base-game news pop-ups can open over the card while the clock runs. | Dismiss them before judging a recording. |

### Recording a play

The tools in [tools/](tools) need ffmpeg and the isolated game copy described in the repository's run scripts.

```sh
node tools/make_probe.js <folder>        # base-game test mod: engine probes and motion packages
node tools/make_cwic_run.js <folder>     # run-only mod for CWIC: the desk and the start-up sequences
node tools/measure_motion.js examples/effects.ct r3 <recording.mkv> --sheet <sheet.png>
```

`record_window.ps1` records the card area while it sends clicks to the game. `measure_motion.js` takes `--live source=text` and `--series name=v1,v2,...` to say what the live values should show.

## Multimedia publications (`hcp_*`)

Multimedia publications (`PUBLICATION id "Title"`) export read-only `hcp_<id>` interfaces with stable lexical numeric article IDs, optional photo/audio/movie-chapter assets, and verified `RECEIPT` flags (`cwic_museum_seen_*`). [examples/room/computer_room.ct](examples/room/computer_room.ct) is already shipped in the mod via [tools/ship-room.js](tools/ship-room.js).

```sh
node tools/ship-room.js --check
node cli.js check examples/room/computer_room.ct --target cwic
node cli.js publish examples/room/computer_room.ct room-cwic.zip --target cwic
node cli.js publish examples/room/computer_room.ct room-test.zip --target test
```

- `ship-room.js --check` compares text/binary files byte-for-byte and PNGs by decoded pixels (`IHDR`, `PLTE`, `tRNS`, inflated `IDAT`).
- `--target test` adds `events/hcp_<id>_debug.txt` with `hcp_<id>_debug.1` (open home) and `hcp_<id>_debug.2` (close). Keep debug event files out of shipped mod builds.
- Generated paths (relative to `Cold War Iron Curtain/`): `interface/hcp_<id>.gui`, `interface/hcp_<id>.gfx`, `common/scripted_guis/hcp_<id>.txt`, `common/scripted_effects/hcp_<id>.txt`, optional `common/scripted_localisation/hcp_<id>.txt`, optional `sound/hcp_<id>.asset` & `sound/events/hcp_<id>_a*.wav`, and `gfx/interface/hcp_<id>/s*.png`.
- Confirm in-game that revisiting articles never dispatches `cwic_museum.*` events or grants rewards, and that `RECEIPT` badges match each country's `cwic_museum_seen_*` flags.

## Dated reference publications (`.ctp`)

Dated reference publications export flat, un-nested per-edition windows driven by the game date, active bloc trigger, permanent numeric article IDs, and a 6-slot `back0..back5` history stack. Build fonts with `cli.js font` or automatically via `font.bdf` in `machines.json`.

```sh
node cli.js check examples/reference.ctp --target cwic --machines machines.json
node cli.js publish examples/reference.ctp ref-cwic.zip --target cwic --machines machines.json --include-fonts
node cli.js font ../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf out-fonts --face "Topaz Unicode KS13" --file cwic_topaz_16 --cell 8x16 --ascent 14
```

- Generated paths (relative to `Cold War Iron Curtain/`, with default `--prefix cwic_ref`): `interface/<prefix>.gui`, `common/scripted_guis/<prefix>.txt`, `common/scripted_effects/<prefix>.txt`, `common/scripted_localisation/<prefix>.txt`, `localisation/english/<prefix>_l_english.yml` (UTF-8 BOM), plus optional `interface/<prefix>_fonts.gfx` and `gfx/fonts/<font>.{fnt,dds}` (`--include-fonts`), and optional `interface/<prefix>.gfx` / `gfx/interface/<prefix>/` / `sound/<prefix>.asset` (`--media`).
- Offline Node verification covers syntax, balanced braces, CRLF endings, zero `$parameters$`, flat `containerWindowType`s, font metrics, and date-gated index/link/tour/back tables. **In-game HOI4 verification** of exported `.ctp` packages and the optional `mediaBase` FFmpeg transcoding path remains open.

## Troubleshooting and cleanup

| Symptom | Check |
| --- | --- |
| Unknown event | Confirm the debug file path, stack name, active local checkout and a full game restart after installation. |
| Blank panel or missing button | Check the texture paths in the generated .gfx file against the extracted PNGs. Check the game log for missing sprites. |
| Inactive market buttons | Verify both market conditions above. Test the museum to isolate a general GUI problem. |
| No motion in-game | The static package has none. Build a motion package with `node cli.js motion`. For individual timed PNGs run `node cli.js frames examples/market.ct market-frames.zip` from the tool directory and inspect `timeline.json`. |

Before cleanup, close the test panels and exit the game. Use the archive as the file list. Remove only files added by the test. Replace `<name>` with `market` or `museum` below. Paths are relative to the mod folder.

| Exported path | Purpose |
| --- | --- |
| `events/ct_<name>_debug.txt` | Manual test events |
| `common/scripted_effects/ct_<name>.txt` | Open and reset effects |
| `common/scripted_guis/ct_<name>.txt` | Visibility, guard conditions and button actions |
| `interface/ct_<name>.gui` and `interface/ct_<name>.gfx` | Window and sprite definitions |
| `gfx/interface/curtaintalk/<name>/` | Card and button textures |

Check `git status --short` from the repository root for leftover test files. The exporter leaves the existing Finance window, on-actions and stock scripts unchanged. The shipped start-up sequence is separate: [ship.js](README.md#the-finance-start-up-sequence) writes its files into the mod.
