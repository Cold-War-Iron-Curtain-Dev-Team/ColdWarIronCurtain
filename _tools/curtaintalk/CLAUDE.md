# CurtainTalk (CT) · Claude handoff

**0.3 preview handoff.** Read [LANGUAGE.md](LANGUAGE.md) and [ENCYCLOPEDIA.md](ENCYCLOPEDIA.md) for the current implementation. The main editor starts with the CWIC Reference Encyclopedia. Its Script tool adds or selects click handlers. The old 0.1 baseline and proposed editor tasks below are historical. Selection and handler conversion are implemented. General visual retargeting and dragging remain in the study.

`node build.js` regenerates the editor and standalone reader. Rebuild the separate study with `node study/build.js`. Run `node --test`, `node ship.js --check` and `node cli.js check examples/encyclopedia.ct --target motion`. The CLI and browser use the same interpreter. Native validation of this new package remains open.

**CT means CurtainTalk.** It is the language that describes a stack of interactive cards. **HyperCurtain** is the offline application where a writer edits, runs and exports that stack. **CWIC** is Cold War Iron Curtain, the first game that can consume an export. HOI4 reads generated mod files. It does not interpret `.ct` source or run the browser editor.

A writer should be able to follow a button from one historical exhibit to another, decide the link should go somewhere else, change it on the same card and try it immediately. A programmer should be able to make that same edit in an ordinary text file. Both authors work on one document.

**Start with the [working card study](study/README.md).** Open [HyperCurtain-Card-Study.html](study/HyperCurtain-Card-Study.html) locally. On the HyperCard exhibit, change **Follow the link** from Quadra to Windows 95. Try it in Browse, then inspect Script. The edited button and the line of CurtainTalk are two views of the same object. The [design proposal](study/HyperCurtain-Design.md) explains where that interaction should lead.

## Start a session

1. Check `git status --short --branch` and the current task. The experimental branch is `curtaintalk-dev`, originally based on `stock-market-dev`. Preserve local work. For this experiment, the [root branch exception](../../CLAUDE.md#curtaintalk-experiments-on-curtaintalk-dev) applies. Keep any requested push on the selected experimental branch.
2. Read [DESIGN.md](DESIGN.md) for the authoring model and [README.md](README.md) for the commands that work today. [ROADMAP.md](ROADMAP.md) separates proposed work from the checked-in implementation. Use [CWIC_TESTING.md](CWIC_TESTING.md) when testing a game package.
3. Check the actual files before choosing the next unfinished step. The 0.1 starting point is [736c76f3](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/commit/736c76f3efa06962138ff2d51e0dbe713d255223). Later commits may have completed part of the plan.
4. Run the baseline below from the repository root. The tool runs offline with Node.js 18 or newer and no npm dependencies. A code-only checkout is enough for these tests.

```sh
cd _tools/curtaintalk
node build.js
node study/build.js --check
node --test
node cli.js check study/computer_room.ct
node cli.js check examples/blank.ct
node cli.js check examples/museum.ct
node cli.js check examples/market.ct
```

The study adds 10 tests to the original 33. Its Computer room stack has four cards and a 240 ms opening fade. The market stack has three cards and reaches its first interactive stop at 2,500 ms. The museum starts on a clickable card at 0 ms. The number of tests should grow as features land.

## What exists

| State | Contents |
| --- | --- |
| **In this branch at 0.1** | Source editing, compiler, raster preview, palette selector, card thumbnails, timing controls, command-line checks, JSON, timed PNG frames and an experimental static CWIC exporter. |
| **Working reference in [study/](study/)** | Visual selection, dragging, link editing, shared layer text, linked-card creation, undo and redo. The main 0.1 editor still uses source editing. |
| **Proposed** | True shared fields, named object handlers, image import, audio cues, a visual timeline, a card map, game-aware museum receipts and other game adapters. |
| **Measured in game** | Motion packages: native timing, visual effects, live values, save and reload, and the Finance start-up sequence that [ship.js](ship.js) puts in the mod. See [the testing guide](CWIC_TESTING.md#what-was-measured). |
| **Unverified in game** | The static CWIC package, which uses still cards and manual advancement. |

## Follow an edit through the code

- [studio/app.js](studio/app.js) owns source text, selection, compilation, playback, click overlays and downloads. Look at `compile`, `paint`, `navigate` and `selectCard`. A source edit can be waiting on a debounce timer.
- [src/language.js](src/language.js) turns source into serializable cards, operations, buttons and destinations. `route` follows automatic exits. `locate` resolves an elapsed time. A line number identifies a location in one parse only.
- [src/raster.js](src/raster.js) samples a card at a requested millisecond. [src/export.js](src/export.js) creates frame packs or CWIC files. [src/binary.js](src/binary.js) encodes PNGs and ZIPs. The CLI and studio share these modules.
- [build.js](build.js) assembles [HyperCurtain.html](HyperCurtain.html). Edit the source modules, templates or examples, rebuild, and include the regenerated HTML when its inputs change. Register a new browser module in the build before using it.
- [test/core.test.js](test/core.test.js) covers language, pixels and exports. [test/studio.test.js](test/studio.test.js) runs the embedded scripts with simulated controls. A passing DOM simulation does not establish browser layout, actual downloads or HOI4 behavior.

The study has its own [interface](study/ui.html), [interaction logic](study/runtime.js), [source edits](study/editing.js) and [tests](study/card-study.test.js). Both editors bundle the same four `src/` modules. After changing shared code, run `node build.js` and `node study/build.js` and review both outputs.

## First implementation assignment

When asked to begin 0.2, start with [0.2A](ROADMAP.md#02a-edit-a-link-in-place). Give the author a way to select an existing GO TO button, choose a destination, apply the edit, undo it and follow the new link. Preserve comments, whitespace, quoting, unrelated commands and the ability to open the file in 0.1.

Use the study as an interaction reference. Its patcher can rewrite the whole action and its loader normalizes line endings. For the main editor, target the destination token in the current source revision and test the [commented example](DESIGN.md#try-the-link-experiment) as well as the [full stack](study/computer_room.ct).

Keep this first change inside the tool. It needs no game assets, new language syntax, changes to Finance or changes to the museum events. Do not let an archive reader re-fire a gameplay event to display its content.

## Finish a task

Run the baseline again and exercise the specific acceptance case. Check `git diff --check` and review the changed paths. Keep generated test ZIPs, frame dumps and extracted mod files out of the commit. Update the relevant guide and milestone status with evidence. Report what ran in Node, what ran in a browser and what ran in HOI4 separately. Record any remaining failure with the affected stack, card and command.
