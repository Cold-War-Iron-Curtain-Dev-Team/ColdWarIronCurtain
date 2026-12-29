# CurtainTalk implementation plan

**Baseline** · [0.1 prototype](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/commit/736c76f3efa06962138ff2d51e0dbe713d255223)

**Current preview** · At **0.6**, [CurtainTalk](LANGUAGE.md) supports three document types in one toolchain: **Stacks** (`STACK name`, `.ct`, with v1/v2 event handlers, commands, functions, bounded loops, and `motion.js` `readyEntry`/`padFilms`/`bindRoutes`), **Multimedia Publications** (`PUBLICATION id "Title"`, `.ct`, with shared templates, FFmpeg media, `hcp_*` native export, and the shipped **Computer Room** museum), and **Dated Reference Publications** (`PUBLICATION name`, `.ctp`, with West/East editions, revisions, citations, tours, optional media, `src/font.js` BDF-to-DDS fonts, and `src/reference_cwic.js`). All three open in [HyperCurtain.html](HyperCurtain.html), the Antigravity **HyperCurtain Studio** extension (`0.6.0`), and [cli.js](cli.js). Remaining live checks include desktop browser layout, running the packaged VSIX inside Antigravity/VS Code, `mediaBase` FFmpeg exports for `.ctp`, and in-game HOI4 verification of exported `.ctp` / `hcp_*` packages.

The historical sequence below still tracks the separate 0.2 visual editing work. Its proposed syntax is superseded by the language reference. Link editing in place (0.2A) is implemented. Dragging, linked-card creation, audio import and the live campaign museum remain separate work.

This plan is a sequence of independently testable changes. The milestone numbers express order, not release dates. Read [the handoff](CLAUDE.md) and [the design](DESIGN.md) before implementing a step.

The [runnable study](study/README.md) demonstrates the authoring gestures for 0.2A–D. These milestones track implementation in the main editor. The [full study stack](study/computer_room.ct) and the [shorter commented example](DESIGN.md#try-the-link-experiment) exercise the same link change.

## Ready-to-use Claude task

> Work on `curtaintalk-dev` in `_tools/curtaintalk`. Read the local CLAUDE.md, DESIGN.md and this plan. Try dragging in study/HyperCurtain-Card-Study.html or run `node --test study/card-study.test.js` to see its expected behavior. Implement **0.2B only**. In Edit, select and drag local TEXT and BUTTON objects, with keyboard movement and direct entry. Preserve the source except for the moved coordinates, make one drag one undo entry, and test reloading the result. Keep the 0.1 language and CWIC export behavior compatible. Update the guide, rebuild HyperCurtain.html and report the tests you actually ran. Keep game files and other branches unchanged.

## 0.2A Edit a link in place

**Implemented 24 December 2026.** Choose **Edit**, select an outlined button and pick a card under **goes to**. Every row of the acceptance table is covered in [test/editing.test.js](test/editing.test.js) and [test/studio.test.js](test/studio.test.js). The edit, the downloaded CRLF file, reopening it, keyboard use and the layout at 1440, 1024 and 390 pixels were also checked in Chromium. It works for inline GO TO links in programmable stacks as well, including HOTSPOTs and controls shared by a BACKGROUND. Limits: a GO TO inside a click script, an automatic exit, OPEN and CLOSE are named in Edit and changed in Script. A manual source edit still starts a new undo history.

**User story.** A writer follows **HyperCard → Follow the link → Quadra**. On returning to HyperCard, the writer points the button at Windows 95 and immediately tries it. There is no need to locate a line or type a coordinate.

### Implementation sequence

1. **Pin the example.** Use the [Computer room stack](DESIGN.md#try-the-link-experiment) as a fixture. Capture the original source, both links to the Quadra and the expected one-token diff. Test with LF and CRLF.
2. **Expose the correct token.** In [src/language.js](src/language.js), reuse the parser’s knowledge of tokens, quotes and comments. Provide an editor-only way to locate the destination span for a specific button in a specific source revision. Keep compiled JSON compatible. Avoid global replacement or serializing the whole stack back to text.
3. **Write a pure edit function.** Given current text, a valid selection and a destination that exists, replace only that token and compile the proposed result. Return either accepted text and selection or a useful diagnostic. A changed document invalidates stale spans. Declining an edit must preserve the original text and undo history.
4. **Connect the inspector.** Add a Browse/Edit switch and an accessible destination picker in [studio/index.html](studio/index.html). In [studio/app.js](studio/app.js), route clicks according to mode. Stop playback and resolve pending source edits before selecting a button. Keep the current card visible. Recreate the overlay when mode changes, even if the card and time have stayed the same.
5. **Apply one transaction.** Apply updates the source, dirty state, preview and selected button together. Cancel changes nothing. Undo and redo restore source and card context. A newer manual source edit must never be overwritten by a stale inspector. On file replacement, clear the old document’s history.
6. **Rebuild and document.** If a new editor module is added, include it in [build.js](build.js). Document the interaction in the in-app guide and README. Run the tests below and review the generated HTML diff.

### Acceptance tests

| Check | Expected result |
| --- | --- |
| Browse before editing | The button navigates to `quadra` after the 320 ms fade. |
| Edit the same button | Its action is selected. No navigation, host call or timer starts. |
| Set destination to `windows` | Exactly the selected target changes. The label, trailing comment, whitespace and catalog link survive. |
| Select a target in a file with escaped quotes and a quoted # | Only the action token changes. Label text and real comments remain intact. |
| Apply or cancel without a change | No new undo entry. The current card stays visible. |
| Insert lines or change the source while the inspector is open | The editor re-resolves safely or asks for reselection. No other button changes. |
| Type a broken command | The last valid preview remains visible and stale. Applying a visual edit and exporting are blocked until recovery. |
| Undo, redo, save, reopen | Undo restores Quadra. Redo restores Windows 95. The reopened file compiles in 0.1 and follows the new link. |
| Try OPEN, CLOSE and a timed automatic card | The existing playback and game handoff behavior is preserved. Unsupported visual targets are clearly identified. |

**Stop point.** One successful end-to-end link edit was the milestone. Defer drag tools, new language constructs, media, game integration and the standalone design study’s other controls to later steps.

## Complete the 0.2 editor

| Step | Deliverable | Acceptance case |
| --- | --- | --- |
| 0.2B · Text and geometry | Select and drag local TEXT and BUTTON objects. Convert pointer coordinates to integer card pixels. Offer keyboard movement and direct entry. | The same drag at different zoom levels lands on the same logical pixel. A canceled or overlapping move leaves the document intact. One drag produces one undo entry. |
| 0.2C · Linked creation | Add a button or create a new card with an incoming link and a Back button. Pick a unique name and check available space before applying. | A writer adds a fifth exhibit to Computer room, edits its title, saves, reopens, follows the link and returns. Undo removes the entire insertion without orphan links. |
| 0.2D · Shared layer text | Select existing layer text separately from local objects. Count the cards where it is visible. Account for HIDE and CLEAR. | One masthead edit changes all four visible uses. A local headline changes only its own card. Repeated SHOW never counts a card twice. |

All 0.2 output should remain valid 0.1 source. The visual study informs these tasks. It is independent of the production editor, and copying a generated HTML document over the source would lose the existing build and tests.

## Longer-term proposals

| Milestone | Scope and dependencies | Evidence needed |
| --- | --- | --- |
| 0.3 · Document model | Add background layout, local field values, named objects and entry/click handlers. Keep simple one-line buttons. Specify grammar, scope and compatibility before implementation. | **Implemented** (`src/program.js`, `src/runtime.js`, `LANGUAGE.md`). Old v1 stacks remain compatible. |
| 0.4 · Multimedia | Import existing art and audio. Keep originals separate from palette conversion, nearest-neighbor resizing, ordered dithering, trim points and fades. Use a relative-path manifest. | **Implemented for publications** (`src/media.js`, `src/publication.js`, optional media slots in `src/reference.js`). FFmpeg transcodes WebP/Opus/VP9 proxies, ADPCM WAVs, and PNG filmstrips; v1/v2 raster stacks stay primitive-based. |
| 0.5 · Timeline and map | Add a cue timeline, silent scrubbing, deliberate audio audition, card links, incoming references and unreachable-card diagnostics. | **Implemented in Antigravity Studio** (`studio/workbench.js` Score playhead/timeline, Card Map, revision timeline, Cast waveforms) and `.ctp` date/bloc scrubbing (`src/reference_reader.js`). |
| 0.6 · CWIC museum pilot | Connect a small read-only archive to confirmed deliveries of two existing exhibits. Keep the original event logic responsible for campaign effects. | **Shipped & Node-verified** (`examples/room/computer_room.ct` via `tools/ship-room.js`, `RECEIPT` gates for `cwic_museum_seen_*`, zero event dispatch). In-game HOI4 verification remains open. |
| 0.7 · Native timing experiment | Evaluate one short dither sequence in an isolated game build. Retain an explicit static fallback if timing is unavailable. | Check pause, game speed, skip, close and reopen. Document observed behavior. Never infer engine timing from the browser preview. **Brought forward on the user's decision of 2026-12-16 and done, with visual effects and live values added:** the motion package plays in HOI4 as the offline player predicts, paused and at speed 5, closed mid-play and reopened, and after a save is loaded. Static packages stay as they were. On the user's word of 2026-12-17 the two Workbench start-up sequences ship in the mod through [ship.js](ship.js) and play the first time Finance opens in each look, checked in CWIC. `readyEntry`, `padFilms` and `bindRoutes` added in 0.6. Evidence and open points in [the testing guide](CWIC_TESTING.md#motion-packages). |
| 0.8 · Portable projects | Package source, media references and original assets for offline exchange. Isolate each host’s actions and capabilities. | **Implemented** (`publisher.js` `project`/`offline` for multimedia `.ct`, `reference_reader.js` `offlineHtml` with embedded `INCLUDE`s for `.ctp`, and `HyperCurtain.html` offline exports). |
| 1.0 · Stable authoring suite | Publish versioned syntax and project formats, migration notes, a compatibility corpus, tutorials and tested export profiles. | Open: consolidate live browser, IDE VSIX, and HOI4 verification across all three document formats. |

The 0.3+ syntax and implementation choices remain open. Candidate value types are integer, text and yes/no. Treat proposed commands such as FIELD, PLAY and ON CLICK as design ideas until the compiler, tests and help all support them.

## Verification for each change

From the tool directory, rebuild before testing the embedded editor. Run these exports in a clean temporary directory or use fresh output filenames. The CLI avoids overwriting existing files.

```sh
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
node cli.js json examples/market.ct ct-check.json
node cli.js frames examples/market.ct ct-frames.zip
node cli.js cwic examples/museum.ct ct-museum.zip
node cli.js cwic examples/market.ct ct-market.zip
```

- At 0.1 the market route takes 2,500 ms, with 35 frame PNGs across the full stack. The static market package has 13 PNG textures. If a fixture changes intentionally, explain the change in the test.
- Open the rebuilt HTML in a desktop browser when available. Check pointer and keyboard use, script edits, playback, downloads and reloading an actual saved file. Record any checks that were only simulated.
- For changes to game output, follow [CWIC_TESTING.md](CWIC_TESTING.md) in a separate test checkout. A successful ZIP build establishes packaging only.
- Record the completed step, tests, known limitations and next unfinished case in the handoff. Keep changes limited to the task the user assigned.
