# CurtainTalk 0.1.0

**CurtainTalk (CT)** is a small, line-oriented language for interactive multimedia documents called stacks. **HyperCurtain** is the offline editor and player. Authors use the same `.ct` file to draw a low-resolution card, time a transition and link a button to another card. CWIC is the first export target.

**For Claude and contributors** · [Project handoff](CLAUDE.md) · [Working HyperCurtain study](study/README.md) · [Design and example stack](DESIGN.md) · [Implementation plan and acceptance tests](ROADMAP.md)

**Start here** · [Run the editor](#try-it-in-a-minute) · [Language reference](#the-language) · [Build and test](#build-and-test) · [CWIC testing guide](CWIC_TESTING.md)

Everything here lives under `_tools/curtaintalk/`. Checking out this branch leaves the game unchanged. To try a stack in HOI4, export and install it using the [testing guide](CWIC_TESTING.md).

| Example | What to try |
| --- | --- |
| [blank.ct](examples/blank.ct) | Change the greeting on one card and save a new stack. |
| [museum.ct](examples/museum.ct) | Navigate between cards and compare six dither levels without using the market system. |
| [market.ct](examples/market.ct) | Run the 2.5-second intro, then preview the Finance actions. |

**Try editing a card visually** · Open [HyperCurtain-Card-Study.html](study/HyperCurtain-Card-Study.html) locally to change a link on the card itself. The [study guide](study/README.md) walks through the gesture and explains how to open your saved stack in the main editor below.

## Try it in a minute

Open [HyperCurtain.html](HyperCurtain.html) from your local checkout in a current desktop browser with JavaScript enabled. On GitHub, download the raw HTML file first. It contains the compiler, raster renderer, player, guide and examples. No installation, server, network connection or HOI4 installation is needed for the editor.

1. Press **Run** to play the market intro. The editor starts on the completed desk so you can also click it immediately.
2. Choose **Archive >**, then **Weekly record**. The player shows the Finance effects this action would invoke. Use **Back to preview** to continue.
3. Select **boot** in Cards. Change the last `WAIT 460` to `WAIT 960`. Press Ctrl+Enter. The total should change from 2.50 to 3.00 seconds.
4. Change the palette to Phosphor. This edits the source. Try a typo in a command to see the line diagnostic, then fix it.
5. **Save .ct** downloads your source. Use the filename menu to load **Museum terminal** or **New stack**. **Open** reads a saved file. Keep the source file for future edits. The editor has no autosave.

The chart uses sample data. Nothing in the browser reads campaign state.

## The language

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
| `SIZE w h` | Optional. Default 310 × 210. Width 120–310 and height 64–290. |
| `PALETTE name` | workbench, amber, phosphor or mono. Workbench is the default. |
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

The four colors are **ink**, **mid**, **paper** and **accent**. Coordinates start at the upper left. Use GO TO, OPEN or CLOSE after a button label or as a standalone final command. A card cannot mix buttons and an automatic exit. Click-driven loops are valid. Automatic cycles are rejected. Unreachable cards generate a warning.

Version 0.1 limits each stack to 128 KiB, 1,500 instructions, 32 cards and 16 buttons per card. A card can last up to two minutes. The frame pack supports up to 512 cue points per stack. There are no imported bitmaps, custom fonts, audio tracks, game-variable reads, or general-purpose variables yet.

## Choose an output

| Export | Included | Timing |
| --- | --- | --- |
| Compiled stack | JSON with operations, source lines, layer definitions, buttons and resolved action names | Integer milliseconds from the start of each card |
| Animation frames | Indexed PNGs at logical resolution, original source and timeline.json | Hold each frame until the next cue. For an automatic exit, transition at the card duration. Otherwise hold the last frame until input. |
| CWIC package | Doubled RGBA PNG textures, interface files, scripted GUIs, scripted effects, test events, source and instructions | Static final composition with **Continue** for a timed GO TO or OPEN. The footer always has **Close**. |

## Testing in CWIC

The game export uses clickable stills. HyperCurtain plays the timed fades. The [CWIC testing guide](CWIC_TESTING.md) covers both example packages, installation, console events, the Finance effects and cleanup.

## Build and test

Use Node.js 18 or newer for development. There are no npm dependencies. Start at the repository root and change into the tool directory as shown below. The CLI refuses to overwrite an existing output.

```sh
cd _tools/curtaintalk
node build.js
node study/build.js --check
node --test
node cli.js check study/computer_room.ct
node cli.js check examples/market.ct
node cli.js json examples/market.ct market.json
node cli.js frames examples/market.ct market-frames.zip
node cli.js cwic examples/market.ct market-cwic.zip
```

The compiler accepts a stack when `check` exits with code 0. The market example reports three cards and 2500 ms to the first stop. If you get a line diagnostic, fix the indicated command and run the check again. Pick a fresh output filename for each export.

### Where to make changes

| File | Responsibility |
| --- | --- |
| [src/language.js](src/language.js) | Parse commands, check destinations and follow automatic transitions. |
| [src/raster.js](src/raster.js) | Draw the bitmap font, layers, buttons and dithered fades at a given millisecond. |
| [src/export.js](src/export.js) | Translate compiled cards into frame sequences or CWIC files. This is where the Finance effects are mapped. |
| [src/binary.js](src/binary.js) | Encode PNG and ZIP files locally. |
| [studio](studio) | Edit the interface, playback controls and in-editor guide. |
| [build.js](build.js) | Bundle the source and examples into a single HTML file. |
| [study](study/) | Run or rebuild the separate visual authoring reference from the same core modules. |
| [test](test) | Check the language, rendering, exports and editor controls. |

Edit the source or examples and rebuild with `node build.js` before running the tests. If you change a shared `src/` module or the study inputs, rebuild the study with `node study/build.js` as well. Commit refreshed HTML with its source. Keep local test exports outside the commit.

The tests cover syntax, errors, timing boundaries, click paths, raster samples, export references, debug events and the embedded editor scripts. The editor tests simulate DOM controls in Node. Browser layout, native downloads and the HOI4 runtime still need a live check.

## Next work

The [first proposed editor task](ROADMAP.md#02a-edit-a-link-in-place) is to retarget a button on the card itself, preserving the rest of the source. The [game test](CWIC_TESTING.md) is independent. It starts with the museum, then exercises the Finance handoff. Visual editing currently lives in the study. The 0.1 CWIC export uses static cards with manual advancement.
