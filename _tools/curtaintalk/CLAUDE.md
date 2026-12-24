# CurtainTalk (CT) · Claude handoff

**0.6 preview handoff.** Read [LANGUAGE.md](LANGUAGE.md), [README.md](README.md), and [ENCYCLOPEDIA.md](ENCYCLOPEDIA.md) for the current implementation. CurtainTalk now supports three mutually exclusive document types in one toolchain: **Stacks** (`STACK name`, `.ct`), **Multimedia Publications** (`PUBLICATION id "Title"`, `.ct`), and **Dated Reference Publications** (`PUBLICATION name`, `.ctp`). All three work in [HyperCurtain.html](HyperCurtain.html), the Antigravity **HyperCurtain Studio** extension ([antigravity/](antigravity/)), and [cli.js](cli.js).

`node build.js` regenerates `HyperCurtain.html` and `CWIC-Reference.html`. Rebuild the separate study with `node study/build.js`. Run `node --test`, `node ship.js --check`, `node tools/ship-room.js --check`, `node cli.js check examples/encyclopedia.ct --target motion`, `node cli.js check examples/room/computer_room.ct`, and `node cli.js check examples/reference.ctp` from `_tools/curtaintalk/`. Preserve sibling worktrees (such as `encyclopedia-dev` in `CWIC Dev-SEA`) and avoid touching files outside `_tools/curtaintalk/` unless requested.

**CT means CurtainTalk.** It is the language that describes a stack of interactive cards. **HyperCurtain** is the offline application where a writer edits, runs and exports that stack. **CWIC** is Cold War Iron Curtain, the first game that can consume an export. HOI4 reads generated mod files. It does not interpret `.ct` source or run the browser editor.

A writer should be able to follow a button from one historical exhibit to another, decide the link should go somewhere else, change it on the same card and try it immediately. A programmer should be able to make that same edit in an ordinary text file. Both authors work on one document.

**Start with the [working card study](study/README.md).** Open [HyperCurtain-Card-Study.html](study/HyperCurtain-Card-Study.html) locally. On the HyperCard exhibit, change **Follow the link** from Quadra to Windows 95. Try it in Browse, then inspect Script. The edited button and the line of CurtainTalk are two views of the same object. The [design proposal](study/HyperCurtain-Design.md) explains where that interaction should lead.

## Start a session

1. Check `git status --short --branch` and the current task. The experimental branch is `curtaintalk-dev`, originally based on `stock-market-dev`. Preserve local work. For this experiment, the [root branch exception](../../CLAUDE.md#curtaintalk-experiments-on-curtaintalk-dev) applies. Keep any requested push on the selected experimental branch.
2. Read [DESIGN.md](DESIGN.md) for the authoring model and [README.md](README.md) for the commands that work today. [ROADMAP.md](ROADMAP.md) separates proposed work from the checked-in implementation. Use [CWIC_TESTING.md](CWIC_TESTING.md) when testing a game package.
3. Check the actual files before choosing the next unfinished step. The 0.1 starting point is [736c76f3](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/commit/736c76f3efa06962138ff2d51e0dbe713d255223). Later commits may have completed part of the plan.
4. Run the baseline below from the repository root. The tool runs offline with Node.js 18 or newer and no npm dependencies. A code-only checkout also needs the few binaries that the ship and font checks read:

```sh
git sparse-checkout add '/_tools/curtaintalk/**' '/Cold War Iron Curtain/gfx/interface/curtaintalk/**' '/Cold War Iron Curtain/gfx/interface/hcp_computer_room/**' '/Cold War Iron Curtain/sound/events/hcp_computer_room*' '/Cold War Iron Curtain/gfx/fonts/cwic_topaz_16.dds'
```

`tools/ship-room.js --check` and its test depend on the FFmpeg build. With 6.1.1 they report `s2.png` as stale on an untouched checkout. The photographs decode to the same pixels, but the check compares filtered PNG rows. Two film strips and two sound clips decode differently. Do not republish the museum to clear this.

```sh
cd _tools/curtaintalk
node build.js
node study/build.js --check
node ship.js --check
node tools/ship-room.js --check
node --test
node cli.js check study/computer_room.ct
node cli.js check examples/blank.ct
node cli.js check examples/museum.ct
node cli.js check examples/market.ct
node cli.js check examples/encyclopedia.ct --target motion
node cli.js check examples/room/computer_room.ct
node cli.js check examples/reference.ctp
```

The suite currently runs **146 tests** in Node (run from `_tools/curtaintalk/` because test fixtures resolve relative to that directory). Its Computer room study stack has four cards and a 240 ms opening fade. The market stack has three cards and reaches its first interactive stop at 2,500 ms. The museum starts on a clickable card at 0 ms. The number of tests should grow as features land.

## What exists

| State | Contents |
| --- | --- |
| **Stacks (0.1–0.3) & Motion** | v1/v2 compilers, interpreter, raster preview, `HyperCurtain.html` link editing (**Edit**) and script selection/handler conversion (**Script**), static & motion exports (`readyEntry`, `padFilms`, `bindRoutes`), and Finance start-up sequences shipped via [ship.js](ship.js). |
| **Multimedia Publications (`hcp_*`)** | 800 × 476 `PUBLICATION id "Title"` format (`src/publication.js`), FFmpeg/FFprobe media pipeline (`src/media.js`), native read-only receipt exporter (`src/native.js`), portable/offline publisher (`src/publisher.js`), and the **Computer Room** museum shipped via [tools/ship-room.js](tools/ship-room.js) (pixel-based PNG verification). |
| **Dated Reference Publications (`.ctp`)** | `PUBLICATION name` grammar (`src/reference.js`) with `INCLUDE`, West/East `EDITION` spans, chronological `REVISION`s, anti-anachronism link checks, `^source` citations, `RETIRED` permanent IDs, optional `PHOTO`/`AUDIO`/`MOVIE`/`CHAPTER`/`MEDIA`, `src/reference_reader.js`, `src/reference_cwic.js` (flat per-edition GUIs, index/section/source localisation, 6-slot back history, tours, `TAG` quick-open, optional media/fonts), `src/font.js` (BDF-to-DDS + `parseFnt`), and `src/reference_cli.js` (`check`, `run`, `json`, `publish`, `font`). |
| **Authoring Surfaces** | Standalone `HyperCurtain.html` (all 3 document types + offline HTML/JSON export) and Antigravity **HyperCurtain Studio** extension `0.6.0` (`antigravity/` + `studio/workbench.js`, `.ct`/`.ctp` custom editor, Templates, `THEME`/`RECEIPT`/`REQUIRE`, keyboard nudging, Score playhead/timeline, Message Box, worker `publishRef`). |
| **Working reference in [study/](study/)** | Visual selection, dragging, link editing, shared layer text, linked-card creation, undo and redo for v1 stacks. |
| **Measured in game** | Motion packages: native timing, visual effects, live values, save and reload, and the Finance start-up sequence that [ship.js](ship.js) puts in the mod. See [the testing guide](CWIC_TESTING.md#what-was-measured). |
| **Unverified in game / live UI** | Static CWIC stack packages, `hcp_computer_room` museum, exported `.ctp` CWIC packages, `reference_cwic.build(..., {mediaBase})` FFmpeg path, interactive browser layout, and running the packaged VSIX inside Antigravity/VS Code. |

## Follow an edit through the code

- [studio/app.js](studio/app.js) owns standalone `HyperCurtain.html` source text, document-kind dispatch (`stack` / `reference` / `publication`), compilation, playback, click overlays, `#pubStage` switching, and downloads. [studio/workbench.js](studio/workbench.js) implements the docked Antigravity Studio UI backed by [antigravity/extension.js](antigravity/extension.js) and [antigravity/worker.js](antigravity/worker.js).
- [src/language.js](src/language.js), [src/program.js](src/program.js), [src/runtime.js](src/runtime.js), [src/targets.js](src/targets.js), [src/editing.js](src/editing.js), [src/raster.js](src/raster.js), [src/export.js](src/export.js), [src/motion.js](src/motion.js), and [src/binary.js](src/binary.js) handle v1/v2 stacks and motion packages.
- [src/publication.js](src/publication.js), [src/media.js](src/media.js), [src/native.js](src/native.js), [src/publisher.js](src/publisher.js), and [src/publication-cli.js](src/publication-cli.js) handle multimedia publications (`PUBLICATION id "Title"`) and the `hcp_*` exporter.
- [src/reference.js](src/reference.js), [src/reference_reader.js](src/reference_reader.js), [src/reference_cwic.js](src/reference_cwic.js), [src/reference_cli.js](src/reference_cli.js), and [src/font.js](src/font.js) handle dated `.ctp` publications, offline HTML readers, flat per-edition HOI4 exports, and BDF-to-DDS bitmap fonts.
- [build.js](build.js) assembles [HyperCurtain.html](HyperCurtain.html) (embedding `Publication`, `Reference`, `ReferenceReader`, `Reader`, and `OFFLINE_CORE`) and [CWIC-Reference.html](CWIC-Reference.html).
- [test/core.test.js](test/core.test.js), [test/program.test.js](test/program.test.js), [test/editing.test.js](test/editing.test.js), [test/motion.test.js](test/motion.test.js), [test/publication.test.js](test/publication.test.js), [test/font.test.js](test/font.test.js), [test/reference.test.js](test/reference.test.js), [test/reference_cwic.test.js](test/reference_cwic.test.js), [test/cli_reference.test.js](test/cli_reference.test.js), and [test/studio.test.js](test/studio.test.js) cover compilers, exports, CLI, fonts, and DOM-simulated studio behavior. A passing DOM simulation does not establish browser layout, live IDE webview UX, actual downloads, or HOI4 behavior.

The study has its own [interface](study/ui.html), [interaction logic](study/runtime.js), [source edits](study/editing.js) and [tests](study/card-study.test.js). Both editors bundle the same four `src/` modules. After changing shared code, run `node build.js` and `node study/build.js` and review both outputs.

## Next implementation assignment

[0.2A](ROADMAP.md#02a-edit-a-link-in-place) is done. **Edit** in the main editor selects a GO TO button, changes its destination and nothing else, and supports undo and redo. `ScriptEdit.link` and `ScriptEdit.retarget` in [src/editing.js](src/editing.js) are the pure functions. `links`, `linkBar`, `pickLink` and `cancelLink` in [studio/app.js](studio/app.js) are the controls.

Continue with [0.2B](ROADMAP.md#complete-the-02-editor): select and drag local TEXT and BUTTON objects. Use the study as an interaction reference. Its patcher can rewrite a whole action and its loader normalizes line endings, so follow `retarget` instead: find the tokens in the current source revision, replace only those and compile the result before accepting it.

Keep these changes inside the tool. It needs no game assets, new language syntax, changes to Finance or changes to the museum events. Do not let an archive reader re-fire a gameplay event to display its content.

## Finish a task

Run the baseline again and exercise the specific acceptance case. Check `git diff --check` and review the changed paths. Keep generated test ZIPs, frame dumps and extracted mod files out of the commit. Update the relevant guide and milestone status with evidence. Report what ran in Node, what ran in a browser and what ran in HOI4 separately. Record any remaining failure with the affected stack, card and command.
