# CurtainTalk 0.6 preview

**Three document types** share one toolchain: **Stacks** (`STACK name`, `.ct`), **Multimedia Publications** (`PUBLICATION id "Title"`, `.ct`), and **Dated Reference Publications** (`PUBLICATION name`, `.ctp`). All three open in [HyperCurtain](HyperCurtain.html), the Antigravity **HyperCurtain Studio** extension (`antigravity/`), and the unified command line (`cli.js`).

**[Open the CWIC Reference Encyclopedia](CWIC-Reference.html)** for the standalone Mac OS 8–style reader. [Read the source notes](ENCYCLOPEDIA.md) or [open HyperCurtain](HyperCurtain.html) to try stacks, **The Computer Room** multimedia publication, and the **Cold War Reference Library** dated `.ctp` publication.

**[Open the World Factbook](World-Factbook.html)** for the encyclopedia on a Windows 95 Packard Bell. [Read its notes](FACTBOOK.md).

**[Your First CurtainTalk Program and language reference](LANGUAGE.md)** covers events, objects, expressions, variables, loops, functions, commands, timing, execution limits, CLI replay and export compatibility. The original drawing and animation language remains available below.

**CurtainTalk (CT)** is a small, line-oriented language for interactive multimedia documents called stacks. **HyperCurtain** is the offline editor and player. Authors use the same `.ct` file to draw a low-resolution card, time a transition and link a button to another card. CWIC is the first export target.

**For Claude and contributors** · [Project handoff](CLAUDE.md) · [Working HyperCurtain study](study/README.md) · [Design and example stack](DESIGN.md) · [Implementation plan and acceptance tests](ROADMAP.md)

**Start here** · [Run the editor](#try-it-in-a-minute) · [Language reference](#the-language) · [Build and test](#build-and-test) · [CWIC testing guide](CWIC_TESTING.md)

The authoring tools live under `_tools/curtaintalk/`. The branch also ships the World Factbook, the older Macintosh encyclopedia, the 1987 reference library and the Finance startup sequences. The book by News opens them. To try another stack in HOI4, export and install it using the [testing guide](CWIC_TESTING.md).

| Example | What to try |
| --- | --- |
| [encyclopedia.ct](examples/encyclopedia.ct) | Follow an article link and use Resume to reopen the last page. |
| [reference.ctp](examples/reference.ctp) | Dated reference publication with West/East editions, chronological revisions, citations, `RETIRED` IDs, and a guided tour. |
| [room/computer_room.ct](examples/room/computer_room.ct) | Multimedia publication with templates, cast photos/audio/movie chapters, receipts, and unlockable rooms. |
| [computer_museum.ct](examples/computer_museum.ct) | Visit two different exhibits to unlock the special collection. |
| [calculator.ct](examples/calculator.ct) | Enter an integer calculation with the keypad. |
| [hello.ct](examples/hello.ct), [counter.ct](examples/counter.ct), [choice.ct](examples/choice.ct) | Practice click handlers, persistent variables and conditions. |
| [functions.ct](examples/functions.ct), [blink.ct](examples/blink.ct), [background.ct](examples/background.ct) | Try functions, timed loops and shared layouts. |
| [blank.ct](examples/blank.ct) | Change the greeting on one card and save a new stack. |
| [museum.ct](examples/museum.ct) | Navigate between cards and compare six dither levels without using the market system. |
| [market.ct](examples/market.ct) | Run the 2.5-second intro, then preview the Finance actions. |
| [effects.ct](examples/effects.ct) | Change cards with HyperCard's visual effects: dissolve, wipe, iris, checkerboard, venetian blinds and barn door. |
| [desk.ct](examples/desk.ct) | Put the game's own figures on a card: six live texts and a live chart, with sample values in the editor. |
| [wbboot1.ct](examples/wbboot1.ct), [wbboot2.ct](examples/wbboot2.ct) | Two screen-sized start-up sequences, one for each Workbench look of the Finance screen. They ship in the mod and play the first time Finance opens in each look ([see below](#the-finance-start-up-sequence)). Open them from a file. |

**Try editing a card visually** · Open [HyperCurtain-Card-Study.html](study/HyperCurtain-Card-Study.html) locally to change a link on the card itself. The [study guide](study/README.md) walks through the gesture and explains how to open your saved stack in the main editor below.

## Try it in a minute

Open [HyperCurtain.html](HyperCurtain.html) from your local checkout in a current desktop browser with JavaScript enabled. On GitHub, download the raw HTML file first. It contains the compiler, raster renderer, player, guide and examples. No installation, server, network connection or HOI4 installation is needed for the editor.

1. The editor opens on the encyclopedia index. Choose **Factions**, follow **See: Treaties**, then click **< Index** and **Resume: Treaties**. For the older market tour below, choose **Market Workbench** in the filename menu and press **Run**.
2. Choose **Archive >**, then **Weekly record**. The player shows the Finance effects this action would invoke. Use **Back to preview** to continue.
3. Select **boot** in Cards. Change the last `WAIT 460` to `WAIT 960`. Press Ctrl+Enter. The total should change from 2.50 to 3.00 seconds.
4. Choose **Edit** and select **Archive >** on the desk card. Pick `boot` under **goes to** and press **Apply**. One word changes in the source. **Undo** puts it back. **Browse** follows the link as a reader would.
5. Change the palette to Phosphor. This edits the source. Try a typo in a command to see the line diagnostic, then fix it.
6. **Save .ct** downloads your source. Use the filename menu to load **Museum terminal**, **New stack**, **The Computer Room** (multimedia `.ct` with templates, tours and offline HTML export), or **Cold War Reference Library** (dated `.ctp` with Date and West/East bloc controls and offline HTML export). **Open** reads a saved `.ct` or `.ctp` file (up to 512 KiB). Keep the source file for future edits. The editor has no autosave.

The chart uses sample data. Nothing in the browser reads campaign state.

## HyperCurtain Studio (Antigravity extension)

The desktop extension in [antigravity/](antigravity/) (`0.6.0`) registers the `curtaintalk` language for `.ct` and `.ctp`, syntax highlighting ([syntax.json](antigravity/syntax.json), including `[[links]]`, `^citations` and `YYYY-MM-DD` dates), keyword completions, diagnostics, and the `cwic.hypercurtain` custom editor with four commands: **Open Studio**, **New Publication**, **Open Computer Room Sample**, and **New Reference Publication (.ctp)**.

Inside the docked workbench ([studio/workbench.js](studio/workbench.js)):
- **Project, Cast, Stage, Score, Inspector, Script, Card Map, Message Box, Player and Publisher** panes share one VS Code `WorkspaceEdit` undo/redo history.
- **Multimedia publications (`.ct`)**: manage shared `TEMPLATE` layouts (`+ Template`), edit `THEME`, `RECEIPT` and `REQUIRE` in the Inspector, nudge selected objects with arrow keys (`Shift` = 8 px) and delete with `Delete`/`Backspace`, inspect the Score playhead and delete cues, and view Cast kind tags, usage counts and movie chapters.
- **Dated reference publications (`.ctp`)**: scrub dates and West/East blocs on the Stage (`ReferenceReader`), see articles dimmed before their first revision, add entries via `+ Article` (auto-allocating `nextArticleId`), `+ Revision`, `+ Source` and `+ Edition`, jump revisions from the timeline Score, issue `DATE`/`BLOC`/`OPEN`/`INDEX`/`BACK`/`NEXT`/`PREV`/`TOUR` commands in the Message Box, and export self-contained Offline HTML or JSON from Publisher via the worker thread ([antigravity/worker.js](antigravity/worker.js)).

Package offline VSIXs with Python 3.12+:

```sh
python antigravity/package.py win32-x64   # or linux-x64
```

`extension.js` and `worker.js` resolve `./src/*` assuming the packaged layout produced by `package.py` (which bundles `src/*.js`, `studio/player.*`, `studio/workbench.*`, `examples/room/**/*`, `examples/reference.ctp`, and LGPL FFmpeg/FFprobe binaries).

## The language

This section describes the 0.1 drawing language. See the [programmable language](LANGUAGE.md) for all extensions and the platinum palette.

A stack is a named set of cards. The first card is the entry point. Time advances only on WAIT and FADE. A card either ends with an automatic action, waits for a button, or holds its last frame. Each card begins on an empty ink-colored surface.

```text
STACK bulletin
SIZE 310 210
PALETTE amber

LAYER masthead
  BOX 0 0 310 16 accent
  TEXT 6 4 1 ink "EVENING BULLETIN"
END

CARD opening
  SHOW masthead
  TEXT 16 60 2 paper "Loading archive"
  FADE IN 400 8
  WAIT 800
  FADE OUT 300 6
  GO TO index

CARD index
  SHOW masthead
  TEXT 16 52 2 paper "Archive ready"
  BUTTON 16 100 96 20 "Replay" GO TO opening
  BUTTON 124 100 72 20 "Exit" CLOSE
  FADE IN 200 4
```

Use one instruction per line. The parser ignores case outside quotes. Names begin with a letter and contain up to 32 ASCII letters, digits or underscores. A # outside a string begins a comment. Escape a quote or a backslash with a backslash. Numbers are decimal integers. The language has no arbitrary expression evaluation or embedded JavaScript.

| Command | Behavior |
| --- | --- |
| `STACK name` | Required first instruction. Also names the output files and scripted effects. |
| `SIZE w h` | Optional. Default 310 × 210. Width 120–310 and height 64–315. |
| `PALETTE name` | workbench, amber, phosphor, mono or workbench2. Workbench is the default. |
| `LAYER name` … `END` | Define a reusable group of drawing commands before the first CARD. |
| `CARD name` | Start a new scene. Its clock begins at zero. The next CARD or end of file ends the scene. |
| `SHOW name` / `HIDE name` | Show a layer on top, or remove it to reveal the content beneath. |
| `CLEAR color` | Clear drawing commands and layers to a solid color. Buttons are a separate overlay. |
| `TEXT x y size color "label"` | Print an ASCII string with the built-in 5 × 7 bitmap glyphs. Scale 1–4. |
| `BOX x y w h color [density]` | Fill a rectangle. Optional density draws 0–16 dots per 4 × 4 tile. |
| `FRAME x y w h color` | Outline a rectangle. |
| `LINE x1 y1 x2 y2 color` | Draw a line inclusive of both endpoints. |
| `PLOT x y w h color values…` | Graph two or more evenly spaced samples, each between 0 and 100. |
| `WAIT ms` | Hold the scene for 1–60,000 ms. |
| `FADE IN ms steps` / `FADE OUT ms steps` | Reveal or cover the composition with ink using 1–16 ordered dither steps. Draw the scene before fading it in. |
| `BUTTON x y w h "label" action` | Visible from its cue time, clickable after all timed commands on this card. |
| `GO TO name` | Enter the named card. Forward references are allowed. |
| `OPEN target` | Preview or export a named CWIC market action. Targets are quotes, portfolio and history. |
| `CLOSE` | End playback or clear the active game panel. |
| `VISUAL effect ms [steps]` | Change the card with a visual effect. Applies to the BUTTON, GO TO or CLOSE that follows it. See below. |
| `LIVE TEXT x y size color source chars "sample"` | A text the game prints as the campaign stands. The editor shows the sample. See below. |
| `LIVE PLOT x y w h color series values…` | A stepped line the game draws from a series. The values, 0–100, are the editor's sample. |

The four colors are **ink**, **mid**, **paper** and **accent**. Coordinates start at the upper left. Use GO TO, OPEN or CLOSE after a button label or as a standalone final command. A card cannot mix buttons and an automatic exit. Click-driven loops are valid. Automatic cycles are rejected. Unreachable cards generate a warning.

### Visual effects

`VISUAL` works as HyperTalk's `visual effect` did: it waits for the next way out of the card and belongs to that one action. The old card gives way to the new one in 1–24 equal steps over 1–10,000 ms. The time must be a whole multiple of the steps. Without a step count the compiler takes the largest number up to 16 that divides the time.

```text
CARD index
  SHOW masthead
  VISUAL iris open 480 16
  BUTTON 16 100 96 20 "Reading room" GO TO room
  VISUAL dissolve 640 8
  BUTTON 124 100 72 20 "Exit" CLOSE
```

| Effect | What it does |
| --- | --- |
| `dissolve` | The new card arrives dot by dot in an ordered pattern. |
| `checkerboard` | Every other 16-pixel square fills from the top, then the squares between. |
| `venetian blinds` | 16-line slats open together. 16 steps at most. |
| `wipe left` / `right` / `up` / `down` | A straight edge crosses the card in that direction. |
| `iris open` / `iris close` | A window grows from the middle, or closes onto it. |
| `barn door open` / `barn door close` | Two doors part at the middle, or shut. |

Before `CLOSE` the card gives way to whatever lies under the panel: the game screen, or a checked ground in the editor. `OPEN` hands over to the host at once and takes no effect. A card's buttons are inactive while an effect runs.

### Live values

Everything else on a card is a drawing. A `LIVE` line marks a place where the game shows a figure of its own, in the card's type and colors.

```text
CARD desk
  SHOW plate
  LIVE TEXT 118 30 1 paper date 24 "12:00, 1 January, 1980"
  LIVE PLOT 17 107 260 56 accent selected 20 22 21 25 28 27 30 34 33 31 36 40 44
  BUTTON 246 180 48 22 "Close" CLOSE
```

| Name | Kind | What CWIC shows |
| --- | --- | --- |
| `date` | text | The game date. |
| `treasury` | text | The country's money, one decimal. |
| `issues` | text | The number of listed assets. |
| `weeks` | text | The weeks of price history on record. |
| `asset` | text | The name of the asset selected on the Finance screen. |
| `quote` | text | That asset's quote, three decimals. |
| `selected` | series | That asset's weekly closes as the Finance chart samples them, 52 at most. |

- `chars` sets aside room for the longest value, up to 48 characters. The sample must fit in it.
- A plot has one cell to a value, so its width is a multiple of the number of values, 64 at most. The game scales the series to the box: the lowest value on the bottom row, the highest on the top row. It shows the last values when there are more than cells, and fills from the left when there are fewer. A value of zero or less is a gap.
- Live values belong on a card that has a button. Write the line after the last change to the picture beneath it.
- A live value appears at its place in the card's timing, lies under a fade like the rest of the card, and leaves at once when a visual effect takes the card.
- The names are a closed list. A stack still holds no game commands and no expressions.
- Only the motion package shows live values in the game. The static package leaves them out.

Version 0.1 limits each stack to 128 KiB, 1,500 instructions, 32 cards, 16 buttons and 16 live values per card. A card can last up to two minutes. The frame pack supports up to 512 cue points per stack. There are no imported bitmaps, custom fonts, audio tracks or general-purpose variables yet. A stack reads the game only through the named live values.

## Choose an output

| Export | Included | Timing |
| --- | --- | --- |
| Compiled stack | JSON with operations, source lines, layer definitions, buttons and resolved action names | Integer milliseconds from the start of each card |
| Animation frames | Indexed PNGs at logical resolution, original source and timeline.json | Hold each frame until the next cue. For an automatic exit, transition at the card duration. Otherwise hold the last frame until input. |
| CWIC package | Doubled RGBA PNG textures, interface files, scripted GUIs, scripted effects, test events, source and instructions | Static final composition with **Continue** for a timed GO TO or OPEN. The footer always has **Close**. |
| CWIC motion package | The same kinds of file, with the stack's timing as frame strips, a font and a text file for live values, and motion.json | `WAIT`, `FADE` and `VISUAL` play in the game in real time. A timed OPEN still waits for **Continue**. Command line only. |
| Multimedia publication (`publish`) | `project` (source + media ZIP), `offline` (self-contained HTML reader with proxies), `cwic` (native `hcp_*` mod files), or `test` (adds debug events) | Cut transitions and immediate entry `AUDIO` in native export; full transitions and VP9/Opus playback in offline HTML |
| Dated reference publication (`.ctp`) | `json`, `offline` (self-contained HTML reader with `INCLUDE`s embedded), or `cwic` (flat per-edition GUIs, index/section/source localisation, 6-slot back history, tours, optional media/fonts) | Edition and revision selected dynamically from the game date and bloc |
| Bitmap font (`cli.js font`) | AngelCode `.fnt` and uncompressed A8R8G8B8 `.dds` atlas built from a BDF source (`--proportional` optional) | Used by `reference_cwic.js` for build-time text measurement and optional mod emission |

### The motion package

The game has no script timer. What it can do on a clock is play a strip of frames once, from the moment a window is shown, at one fixed rate. [src/motion.js](src/motion.js) therefore compiles every way into a waiting card (the start, and each button) into a pile of pictures that lie there from the first moment. The earliest is on top. Each vanishes when its time is over and uncovers the next. The last one stays, with the real buttons on it. A fade is a small tiled strip of ink patterns over the card. A visual effect is the old card cut into the parts that leave at each step.

The same file holds an offline player for these piles. The tests hold it to the editor's own pictures, pixel for pixel, at every moment something changes. [The testing guide](CWIC_TESTING.md#motion-packages) records how the game itself was measured against it.

```sh
node cli.js motion examples/effects.ct effects-motion.zip
```

| Limit | Reason |
| --- | --- |
| A card's fades must share a time unit that gives 256 frames or fewer. | One strip carries all the ink of a card. Times in multiples of 50 ms are safe. The compiler names the card and the unit when it refuses. |
| A step shorter than about 33 ms may not be seen. | The game draws a frame every 17 to 33 ms. The picture still arrives in order. |
| A button can be pressed as soon as it shows. | The 0.1 editor waits for the card's last timed command. The game has no way to wait. |
| A timed `OPEN` waits for **Continue**. | An effect cannot run on a clock. |
| An open card plays its way in again after a save is loaded. | The game shows the window anew. |
| The picture may not change under a live value once it shows. | The value is the game's and is in no picture. |

### The Finance start-up sequence

[wbboot1.ct](examples/wbboot1.ct) and [wbboot2.ct](examples/wbboot2.ct) ship in the mod as motion packages mounted on the two Workbench windows. [ship.js](ship.js) writes every one of their files from the stacks. Do not edit those files by hand: change a stack and run it again.

```sh
node ship.js           # write the files into the mod folder
node ship.js --check   # compare the mod with the stacks: text byte for byte, textures by pixel
node ship.js --list    # print the shipped paths
```

| Shipped file, under `Cold War Iron Curtain/` | Purpose |
| --- | --- |
| `common/scripted_effects/CWIC_Stock_Market_Workbench_boot.txt` | `ct_wbboot_on_open`: stops both sequences, then plays the current look's sequence if this country has not seen it. |
| `common/on_actions/CWIC_Stock_Market_Workbench_boot.txt` | Puts a sequence away once it is more than three game days old. |
| `ctm_wbboot1` and `ctm_wbboot2` files in `common/scripted_effects`, `common/scripted_localisation` and `interface`; `common/scripted_guis/zz_ctm_wbboot1.txt` and `zz_ctm_wbboot2.txt`; `gfx/interface/curtaintalk/wbboot1_motion/` and `wbboot2_motion/` | The two motion packages. The scripted GUI files sort after the Workbench's own. |

The one line written by hand is `ct_wbboot_on_open = yes` in `cwic_stock_open_screen` ([CWIC_Stock_Market_Screen.txt](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Stock_Market_Screen.txt)). Every way into Finance passes through it: the Finance button, the decisions and the Venture terminal.

| Behavior | Why |
| --- | --- |
| A player sees each sequence once per game: the 1.x look on the first open from 23 September 1974, the 2.x look on the first open from 24 April 1990. AI countries never play it. | The country flags `ct_wbboot1_seen` and `ct_wbboot2_seen`. |
| A daily tick puts a sequence away once it is more than three game days old. | The game has no on-action for loading a save (`on_startup` runs for new games only). A finished sequence left in a shown window would play again when a save made with Finance open is loaded. A game day can pass in 1.3 s at top speed, less than the 2.5 s sequence, so clearing it on the next day would cut it short. |
| A save made with Finance open within three game days of the sequence plays it once more when loaded. | The gap left by the rule above. |

### The Computer Room museum

[examples/room/computer_room.ct](examples/room/computer_room.ct) ships as the `hcp_computer_room` native multimedia museum via [tools/ship-room.js](tools/ship-room.js). Text and binary assets are compared byte-for-byte; PNG textures are compared by decoded pixels (`IHDR`, `PLTE`, `tRNS`, and inflated `IDAT`) so FFmpeg deflate differences across builds do not cause false positives.

```sh
node tools/ship-room.js --check   # verify shipped hcp_computer_room files in the mod
node tools/ship-room.js           # regenerate shipped files and local test archives in _local/hypercurtain/
```

## Testing in CWIC

The static package uses clickable stills. The motion package plays the stack's timing and visual effects in the game and shows live values. The [CWIC testing guide](CWIC_TESTING.md) covers the example packages, installation, console events, the Finance effects, cleanup, and what has been measured in the game.

## Build and test

Use Node.js 18 or newer for development. There are no npm dependencies for stacks or `.ctp` publications; FFmpeg/FFprobe are only needed when transcoding multimedia assets (`src/media.js`). Start at the repository root and change into `_tools/curtaintalk` before running commands (including `node --test`, because test fixtures use paths relative to that directory). The CLI refuses to overwrite an existing output.

```sh
cd _tools/curtaintalk
node build.js
node study/build.js --check
node --test
node cli.js check study/computer_room.ct
node cli.js check examples/market.ct
node cli.js check examples/reference.ctp
node cli.js check examples/room/computer_room.ct
node cli.js json examples/market.ct market.json
node cli.js frames examples/market.ct market-frames.zip
node cli.js cwic examples/market.ct market-cwic.zip
node cli.js motion examples/effects.ct effects-motion.zip
node cli.js font ../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf out-fonts --face "Topaz Unicode KS13" --file cwic_topaz_16 --cell 8x16 --ascent 14
node ship.js --check
node tools/ship-room.js --check
```

The compiler accepts a stack when `check` exits with code 0. The market example reports three cards and 2500 ms to the first stop. If you get a line diagnostic, fix the indicated command and run the check again. Pick a fresh output filename for each export.

### Where to make changes

| File | Responsibility |
| --- | --- |
| [src/language.js](src/language.js) | Parse commands, check destinations and follow automatic transitions. |
| [src/program.js](src/program.js) | Tokenize extended source, parse scripts and validate references. |
| [src/runtime.js](src/runtime.js) | Dispatch events and advance the virtual clock. |
| [src/targets.js](src/targets.js) | Explore finite interactions and prepare ordinary cards for export. |
| [src/editing.js](src/editing.js) | Convert inline actions into source-preserving click handlers. Find the destination of a GO TO link in the source and point it at another card. |
| [src/raster.js](src/raster.js) | Draw the bitmap font, layers, buttons and dithered fades at a given millisecond. |
| [src/export.js](src/export.js) | Translate compiled cards into frame sequences or static CWIC files. This is where the Finance effects and the live values' names are mapped. |
| [src/motion.js](src/motion.js) | Compile each way into a card into a pile of strips, play the pile offline, and write the CWIC motion package (`readyEntry`, `padFilms`, `bindRoutes`). Not part of the editor bundle. |
| [src/font.js](src/font.js) | Convert BDF fonts to AngelCode `.fnt` and uncompressed A8R8G8B8 `.dds` atlases; `parseFnt` and `measure` power build-time pagination. |
| [src/publication.js](src/publication.js) | Parse, validate, patch and run 800 × 476 multimedia publications (`PUBLICATION id "Title"`). |
| [src/media.js](src/media.js) | Probe and transcode `PHOTO`/`AUDIO`/`MOVIE` assets via FFmpeg/FFprobe (WebP/Opus/VP9 proxies, ADPCM WAVs, PNG filmstrips). |
| [src/native.js](src/native.js) | Preflight and export multimedia publications to native `hcp_*` HOI4 files with stable lexical numeric IDs and read-only receipt gates. |
| [src/publisher.js](src/publisher.js) | Assemble portable project ZIPs, self-contained offline HTML readers, and native CWIC/test archives for multimedia publications. |
| [src/publication-cli.js](src/publication-cli.js) | CLI handler for multimedia publications (`check`, `run`, `publish`). |
| [src/reference.js](src/reference.js) | Parse, validate, patch and run dated reference publications (`.ctp`, `PUBLICATION name`) with editions, revisions, citations, tours, and optional media. |
| [src/reference_cwic.js](src/reference_cwic.js) | Export `.ctp` publications to flat per-edition HOI4 GUIs, scripted localisation, 6-slot back history, tours, sections, citations, optional media, and fonts. |
| [src/reference_reader.js](src/reference_reader.js) | Shared browser reader and self-contained offline HTML exporter for `.ctp` publications. |
| [src/reference_cli.js](src/reference_cli.js) | CLI handlers for `.ctp` (`check`, `run`, `json`, `publish`) and BDF-to-DDS font builds (`font`). |
| [src/binary.js](src/binary.js) | Encode PNG and ZIP files locally. |
| [ship.js](ship.js) | Write the Finance start-up sequences into the mod, and check that the mod still matches the stacks. |
| [tools/ship-room.js](tools/ship-room.js) | Write and verify the `hcp_computer_room` multimedia museum files in the mod (pixel-based PNG checks). |
| [studio](studio) | Standalone browser editor (`index.html`, `app.js`, `style.css`), shared publication player (`player.js`, `player.css`), and Antigravity workbench UI (`workbench.js`, `workbench.css`). |
| [antigravity](antigravity) | Antigravity/VS Code extension (`0.6.0`), TextMate grammar, worker thread, and offline VSIX packager (`package.py`). |
| [build.js](build.js) | Bundle the source and examples into a single HTML file. |
| [study](study/) | Run or rebuild the separate visual authoring reference from the same core modules. |
| [test](test) | Check the language, rendering, exports and editor controls. [trial.ct](test/trial.ct) holds every kind of route for the motion tests. |
| [tools](tools) | Game test tools: write the engine test mod and the CWIC run mod, record the game window, and hold a recording against the offline player. |

Edit the source or examples and rebuild with `node build.js` before running the tests. If you change a shared `src/` module or the study inputs, rebuild the study with `node study/build.js` as well. Commit refreshed HTML with its source. Keep local test exports outside the commit.

The tests cover syntax, errors, timing boundaries, click paths, raster samples, export references, debug events and the embedded editor scripts. The editor tests simulate DOM controls in Node. Browser layout, native downloads and the HOI4 runtime still need a live check.

## Next work

Stack editing in `HyperCurtain.html` supports changing a link in place, script selection and handler insertion. Dragging, label edits and linked-card creation for v1 stacks remain in the [visual study](study/README.md) and are [next in the plan](ROADMAP.md#complete-the-02-editor). Multimedia publications and `.ctp` reference publications are verified in Node (including CLI, worker and DOM-simulated studio tests). Remaining live checks include interactive desktop browser rendering, running the packaged VSIX inside Antigravity/VS Code, running `package.py` end-to-end, testing `reference_cwic.build(..., {mediaBase})` against real media files, and loading exported `.ctp` / `hcp_*` packages in HOI4 ([CWIC_TESTING.md](CWIC_TESTING.md)).
