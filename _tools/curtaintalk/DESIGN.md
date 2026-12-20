# What is CurtainTalk?

**0.6 preview update.** CurtainTalk now covers three formats in one toolchain — **Stacks** (`STACK name`, `.ct`), **Multimedia Publications** (`PUBLICATION id "Title"`, `.ct`, with FFmpeg media/native `hcp_*` export), and **Dated Reference Publications** (`PUBLICATION name`, `.ctp`, with West/East editions, revisions, citations, tours, and BDF-to-DDS fonts via `src/font.js`). See [LANGUAGE.md](LANGUAGE.md) and [README.md](README.md) for the current commands, [antigravity/](antigravity/) for the `0.6.0` HyperCurtain Studio extension, and [ENCYCLOPEDIA.md](ENCYCLOPEDIA.md) for the reference stack. The original design below records the 0.1 starting point and authoring goals.

CurtainTalk (CT) is a small scripting language for interactive, low-resolution multimedia documents. A document is a **stack**. You read it one **card** at a time, follow buttons to other cards and watch short sequences play. A stack can be a computer museum, a market terminal, an illustrated tutorial or a historical dossier.

**HyperCurtain** is the offline authoring environment and player. The long-term goal is to let a museum writer build an exhibit without hand-drawing interface components or writing HOI4 GUI code. An author who prefers code should be able to edit the same document in a text editor. The compiler can then produce a game-specific package.

[Current commands](README.md#the-language) · [Claude handoff](CLAUDE.md) · [Implementation plan](ROADMAP.md) · [Game tests](CWIC_TESTING.md)

## The three parts

| Part | Input | Output |
| --- | --- | --- |
| CurtainTalk compiler | One human-readable UTF-8 `.ct` file | A validated stack with card-local cue times, drawing operations, links and diagnostics |
| HyperCurtain | The same source plus the author’s edits | An interactive preview, a saved `.ct` file and optional exports |
| CWIC exporter | The compiled stack and its source | A ZIP of doubled PNG textures, GUI definitions, sprites, scripted effects, scripted GUIs and manual test events |

The editor and command line use the same JavaScript modules. The browser can run a stack offline. A player who installs an exported package needs only the mod files. The game does not run Node, a Macintosh emulator or an embedded JavaScript interpreter.

## What should it feel like?

| Influence | Design consequence |
| --- | --- |
| HyperCard and HyperTalk | The card you are reading should also be the card you edit. Let a button own its action. Keep shared design separate from individual exhibit content. |
| Flash and ActionScript | Offer a short, scrubbable timeline alongside readable instructions. A sound or transition can be previewed where it happens. |
| HolyC | Keep value types and setup small. A writer can use the first card without a project scaffold or classes. |
| DuckyScript | One command per line. A reader can add the waits and fades to predict how long an introduction takes. |
| Macintosh and Amiga interfaces | Use bitmap type, limited palettes, visible dither patterns, stepped fades and integer coordinates. Keep the editing controls and error messages legible. |

The degraded raster look is intentional. In 0.1, the default surface is 310 × 210 logical pixels, with four palette entries and ordered 4 × 4 dithering. The names `ink`, `mid`, `paper` and `accent` describe roles. A stack can change palettes without rewriting each draw command. The market example uses Workbench colors. The museum uses amber.

## Try the link experiment

Open the [working study](study/README.md) to try this interaction with the full [Computer room stack](study/computer_room.ct). The [design proposal](study/HyperCurtain-Design.md) covers the other tools and longer-term goals.

The shorter **0.1** example below isolates the link edit and adds a trailing comment to test source preservation. Paste it into HyperCurtain or save it separately as `computer_room.ct`. It contains no original recordings, art files or live game state.

```ct
STACK computer_room
SIZE 310 210
PALETTE mono

LAYER cabinet
  BOX 0 0 310 210 paper
  BOX 0 0 310 18 ink
  TEXT 10 5 1 paper "CWIC / COMPUTER ROOM"
END

CARD catalog
  SHOW cabinet
  TEXT 14 36 2 ink "Computer room"
  BUTTON 14 76 128 24 "HyperCard" GO TO hypercard
  BUTTON 14 110 128 24 "Quadra 840AV" GO TO quadra
  BUTTON 14 144 128 24 "Windows 95" GO TO windows

CARD hypercard
  SHOW cabinet
  TEXT 14 36 2 ink "A card about cards"
  TEXT 14 72 1 ink "Where should the next button take us?"
  BUTTON 14 120 128 24 "Follow the link" GO TO quadra  # keep this comment
  BUTTON 14 156 90 20 "Catalog" GO TO catalog
  FADE IN 320 8

CARD quadra
  SHOW cabinet
  TEXT 14 36 2 ink "Macintosh Quadra 840AV"
  TEXT 14 72 1 ink "CWIC museum / exhibit 51"
  BUTTON 14 120 128 24 "HyperCard" GO TO hypercard
  BUTTON 14 156 90 20 "Catalog" GO TO catalog

CARD windows
  SHOW cabinet
  TEXT 14 36 2 ink "Windows 95"
  TEXT 14 72 1 ink "CWIC museum / exhibit 52"
  BUTTON 14 120 128 24 "HyperCard" GO TO hypercard
  BUTTON 14 156 90 20 "Catalog" GO TO catalog
```

Open **HyperCard**, wait for its short fade, then press **Follow the link**. You arrive at the Quadra. Return to HyperCard. In the 0.1 source pane, change the destination of that one button from `quadra` to `windows`. The next click should open Windows 95. The catalog’s Quadra link must still work.

**The 0.2 design goal** is to do this directly on the card. Choose Edit, click the same button, pick Windows 95, Apply, switch to Browse and click it again. The only change in the source should be the one destination token. The two spaces before the comment are deliberate.

## Object model

| Object | 0.1 behavior | Proposed extension |
| --- | --- | --- |
| Stack | Owns size, palette, ordered cards and layers. The first card is the entry point. | Owns a media manifest and local defaults. |
| Layer | Reusable drawings defined before cards. SHOW and HIDE change visibility. | Keep layers for artwork. Add backgrounds for shared controls and field positions. |
| Card | Owns its local drawing list, time, buttons and optional automatic exit. | Owns per-card field values and entry handlers. |
| Text | A printable ASCII string rendered into pixels. | A named field can reference localized text and report overflow. |
| Button | Has a rectangle, label and one GO TO, OPEN or CLOSE action. | Optional name and click handler for multi-step actions. |
| Media | Drawing primitives and a bitmap font are built in. | Import existing images and sound clips. Store source-relative paths and non-destructive processing settings. |

A **shared background** is a layout. For example, moving the newspaper headline box should move it on all twelve issues. Editing the Windows 95 headline should update only its own value. Current layers can share a title bar, but they cannot express two local values for one inherited field.

## Editing and playback rules

- **One source.** The saved document is the `.ct` text. JSON is a compiled representation. The inspector and script pane should see the same edit. Preserve unrelated characters when editing an object.
- **Browse and Edit.** Browse performs an action. Edit selects the same object without following it. Switching tools should preserve the card, zoom and selection. Keep overlays out of the rendered pixels and exports.
- **Background.** Show the number of affected cards before applying a shared edit. Offer an explicit local copy when that feature is implemented.
- **Script.** Jump to the selected definition. When a line is invalid, retain the last valid preview, label it stale and disable actions or exports that require valid source.
- **Timing.** The card starts at zero. Drawing costs no time. WAIT holds a frame and FADE advances the clock by its duration. Buttons become clickable at the end of the card. In 0.1, a card with buttons cannot also have an automatic exit. Reject automatic cycles. Permit a reader to go Back.
- **Future sound and skip behavior.** A sound cue starts without blocking the sequence. Scrubbing is silent unless the author auditions a clip. Leaving the card cancels its pending cues. Both Skip and natural completion must reach the intended destination at most once.

## CWIC boundaries

### The museum

The existing newspaper events own campaign consequences. An archive should display the related text, image and optional replay cue independently. Reopening an exhibit must never dispatch its original event.

| Existing event | Why replay needs a separate path |
| --- | --- |
| `cwic_museum.51` · Quadra 840AV | The host event can grant political power and a research bonus. Its world report is `.151`. |
| `cwic_museum.52` · Windows 95 | The host option can change national ideas, build office parks and schedule world report `.152`. |

For Windows 95, the country flag `cwic_museum_seen_windows_95_1995` records the host event. The global flag `cwic_museum_news_152_sent` records scheduling. The sound flag `cwic_heard_win95_chime` affects cue playback. None alone establishes that another country received a readable world report. A later archive needs a verified country-specific receipt for eligible readers.

Keep dense reports, dates, credits, photographs and sound references. Let players discover material as the campaign advances and revisit it through the catalog. Test the difference between a host, an eligible foreign reader and a player with world news disabled.

See the [museum events](../../Cold%20War%20Iron%20Curtain/events/CWIC_Museum_events.txt) and [museum documentation](../../CWIC%20Backup/documentation/Museum_Documentation.md) before touching the game integration.

### Markets

The sample chart uses demonstration values. In the editor, OPEN previews a handoff. In a generated game package, the named Finance actions are `quotes`, `portfolio` and `history`. [CWIC_TESTING.md](CWIC_TESTING.md) describes their guards and effects. Keep host bindings in the exporter. A stack should not contain arbitrary game commands.

The market introduction takes 2,150 ms on the boot card and 350 ms on the desk. Its timed preview therefore reaches the desk at 2,500 ms. The current game package substitutes static cards and a Continue button. Never equate a real-time wait with a number of campaign days.

### Portability

Keep the authoring tools usable independently of CWIC. A possible future Millennium Dawn adapter would need its own bindings and project approval. The proposed 2.5-second ThinkPad A31 opening would lead to International Systems. It is a separate concept from the current CWIC market demonstration.
