# HyperCurtain · The card is the editor

**Design proposal · 16 December 2026**

For the [CurtainTalk 0.1 prototype](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/tree/736c76f3efa06962138ff2d51e0dbe713d255223/_tools/curtaintalk) on CWIC’s `curtaintalk-dev` branch.

**The first design test is a change of mind.** You open a museum exhibit, follow its link to the Quadra, then decide that Windows 95 would make a better comparison. Go back one card, select the same button, point it at Windows 95 and press it again. You should never have to leave that exhibit to do any of it.

HyperCurtain is the place where you do that. CurtainTalk is the readable language underneath it. A stack is a document you can open, use, change and pass to another contributor.

## 1. The experience to recover

The design draws on HyperCard and the Flash creation suite. A CWIC contributor should be able to turn a historical incident into an exhibit, give it a sound and connect it to the rest of the archive.

| Influence | What to carry into HyperCurtain |
| --- | --- |
| HyperCard | A stack you can browse, shared backgrounds, fields, buttons, and an editable script on an object. |
| Flash and ActionScript | A short timeline for an object or scene, with a playhead and immediate replay. |
| HolyC | A small vocabulary of values and direct access to the thing being edited. |
| DuckyScript | A timed sequence should read from top to bottom. One command per line. |
| CWIC museum | Dense history, dated discoveries, photographs, sound cues and meaningful campaign consequences. |
| Amiga Workbench | A second visual treatment for markets and finance, using the same underlying card mechanics. |

**Keep the roughness in the artwork.** Let a photograph break into dots, let a dissolve happen in eight visible steps, and keep the pixels square. Use crisp, resizable controls and legible diagnostics around that artwork.

## 2. Try the design study

Download [HyperCurtain-Card-Study.html](HyperCurtain-Card-Study.html) and open it locally with JavaScript enabled. It bundles the 0.1 compiler, renderer, exporter and [Computer room stack](computer_room.ct). No installation is required. See the [study guide](README.md) for source and build instructions.

1. Open **HyperCard** in the Computer room. Press **Follow the link** to visit the Quadra. Return to **HyperCard** from the card list.
2. Choose **Edit**, select **Follow the link**, set **On click** to **Go to · windows**, and press **Apply**. Choose **Browse** and follow it again.
3. Choose **Background** and change the shared title to `CWIC  /  SOUND ARCHIVE`. Press **Apply** and check another card. Undo should restore the original header everywhere.
4. Return to **Catalog** and choose **+ Linked card**. The study creates an incoming link, opens the new exhibit, and gives it a Back button. Change the title and apply it. The catalog button’s caption can be edited separately.
5. Choose **Script** to inspect the actual source. Use **Save .ct** to download it. Open that file in the original HyperCurtain editor to check compatibility.

The study edits text and buttons, exposes visible shared layer text, changes palettes, previews existing timing and exports static CWIC packages. It uses a simple placement heuristic for new objects. It has no autosave, media importer, sound player, arbitrary object handlers or live campaign access. Apply form edits before changing selection or saving. User-authored text in this version is limited to printable ASCII.

## 3. One work surface

Keep the card in exactly the same position when changing tools. Preserve the selected object and the current card when closing the script window. A new author should be able to complete an exhibit with the inspector alone.

| Tool | Click behavior | Author feedback |
| --- | --- | --- |
| Browse | Follow a link or run an action. | The card behaves as the reader will experience it. |
| Edit | Select a card object. Drag to move. | Show its label, bounds, action and corresponding source. Support keyboard movement as well as the pointer. |
| Background | Select a shared object. | Name the background and show how many cards will change. Offer **Make local** before changing only one exhibit. |
| Script | Open the definition of the selected object. | Show the exact source location. Keep the last successful preview when a line fails. |
| Timeline | Scrub or replay a card. | Show the active object, current time, audio start and stop, and the command being executed. |
| Map | Inspect incoming and outgoing links. | Find unreachable cards, missing targets, accidental loops and paths without a return. |

Timeline and Map are proposed extensions. In the study, Replay uses the existing card timing. Script opens the whole stack at the selected line.

### The gesture worth getting right

Drag a new button onto a card, choose **Link**, and click the destination in the card strip. If the destination does not exist, choose **New linked card**. The incoming button, new card and return button form one undo operation. An author can keep writing without first naming a file, drawing an icon or memorizing screen coordinates.

For a shared control, show **“Appears on 12 cards”** before applying the edit. For a local field, show **“This card only.”** That distinction prevents a contributor from replacing twelve headlines while trying to update one.

## 4. Document model

| Object | What it owns | Example |
| --- | --- | --- |
| Stack | Entry card, size, palette, asset references and local defaults | Computer room |
| Background | Shared layout and default field positions | Newspaper masthead, date box, navigation |
| Card | Local objects, values for background fields and an opening sequence | Windows 95 |
| Field | Plain text or a reference to localized text, bounds and overflow behavior | Headline, body, source credit |
| Button or hotspot | Bounds, label, action and optional event handler | Open the related exhibit |
| Media | Project-relative asset reference, crop, palette treatment and timing | A scan or startup sound |
| Host action | An explicit request to a named game adapter | Open the existing portfolio view |

The central distinction is **shared layout versus local content**. The Quadra and Windows cards can inherit one headline field. Moving that field on the background moves both headlines. Editing the Windows headline changes only its value. The study approximates the split with shared `LAYER` text and local `TEXT` commands. Fields with per-card values are a proposed language extension.

## 5. CurtainTalk should stay small

The current shorthand is enough for a simple link. This is valid 0.1 source.

```text
STACK computer_room
PALETTE mono

LAYER header
  BOX 0 0 310 16 paper
  TEXT 8 4 1 ink "CWIC / COMPUTER ROOM"
END

CARD index
  SHOW header
  BUTTON 14 80 130 24 "Windows 95" GO TO windows

CARD windows
  SHOW header
  TEXT 14 38 2 paper "Windows 95"
  BUTTON 14 150 96 20 "Back" GO TO index
  FADE IN 320 8
```

A more involved exhibit needs names, shared fields and handlers. The following is **proposed syntax** for a later compiler. It is deliberately separate from the working example.

```text
STACK computer_room
PALETTE mono

BACKGROUND exhibit
  FIELD headline 14 36 282 20
  FIELD report 14 70 282 64
END

CARD windows USE exhibit
  SET headline "Windows 95"
  SET report "The desktop becomes the front page."
  BUTTON replay 14 152 120 24 "Replay sound"

  ON ENTER
    FADE IN 320 8
  END

  ON CLICK replay
    PLAY win95_startup
  END
END
```

Use integers, text and yes/no values. Coordinates, counts and milliseconds are integers. Media and card names resolve at compile time. Keep the ordinary one-line button as shorthand. Only open a handler when an action needs more than one command.

**Timing contract.** Drawing commands take zero time. WAIT advances the card clock. FADE advances it by its specified duration. PLAY starts a cue without blocking. A later WAIT FOR SOUND can explicitly block. Leaving a card cancels its pending commands and stops its card-owned audio. Scrubbing should stay silent unless the author auditions a cue. Each live preview starts with fresh local state.

**Input contract.** First visits can play a brief introduction. Escape or a visible Skip goes straight to the intended destination. Repeat visits can bypass the intro. A canceled sequence must never send a second OPEN action. A host can decline an unavailable action and leave the reader on a usable card.

## 6. One editable source

Use UTF-8 `.ct` as the authoritative document. Preserve comments, capitalization, quoting and unrelated whitespace when a visual edit changes one command. A text editor, a visual editor and an assistant should all be able to work on the same file without a conversion step.

1. Parse with source spans and retain comments. Keep the compiled instructions as a disposable preview.
2. Resolve a visual selection to an object and its source span. Use stable names for referenced objects. Never save a line number as a permanent identity.
3. Patch only the relevant tokens. Compile the prospective change before committing it. One drag produces one undo entry.
4. Rebuild the preview from the accepted text. If the edit is invalid, keep the working preview and show the exact line and reason.
5. For imported material, keep original files in a sibling assets directory. Use relative paths, stable IDs, and a manifest with crop, palette and sound settings. A portable ZIP can carry the source and assets together.

The study uses line references within one successful parse. It does not reconstruct the whole document when changing a button. A complete editor also needs safe renames across links, deletion checks and structured recovery after external edits.

## 7. A CWIC museum that remembers the campaign

The existing museum already handles date windows, host newspapers, later world reports, sound cues and gameplay effects. Let those events continue to own the historical moment. The archive owns the ability to come back to it.

| Situation | Proposed archive behavior |
| --- | --- |
| A host exhibit appears | Record that this country received the exhibit. Leave the existing sound and gameplay effects in their event. |
| A different country receives a world report | Record access to the report it received. Keep host-only gameplay effects out of that path. |
| The player browses the archive | Show unlocked entries by year, subject, country or related link. Opening an entry reads its presentation data. |
| The player selects Replay sound | Request the cue only. Leave campaign flags, bonuses and the automatic first-hearing rule intact. |
| A link points to an undiscovered exhibit | Show a locked destination or omit the link according to the stack’s spoiler setting. Never open a future event. |
| A campaign starts after an exhibit date | Label any curated pre-bookmark material as historical background. Keep the campaign discovery list accurate. |

### Two real exhibits make a useful test

The Quadra host event `cwic_museum.51` sets a seen flag, plays a chime and can grant political power and a research bonus. Its world report is `.151`. Windows 95 uses `.52` and `.152`. The host option can change national ideas and build office parks. **Reopening either exhibit must never fire its host event.**

For Windows 95, `cwic_museum_seen_windows_95_1995` records the host event. The global `cwic_museum_news_152_sent` flag says a report was scheduled. It cannot establish that a particular player saw it. The world report also checks the sound flag separately. Add a per-country archive receipt at a verified delivery or acknowledgement point for eligible recipients. Test with the host, an eligible reader and a country with world news disabled. A cue flag alone is insufficient evidence of readership.

Keep the full report, captions, source credits and period sound. Provide a short index entry and let the reader open as many linked pages as the material needs. A useful first collection would connect computer releases by the sounds people associate with them, with an explicit replay control for each available recording.

## 8. Use the same stack in different places

| Target | Working today | What still needs proof |
| --- | --- | --- |
| Offline HyperCurtain | Live navigation, bitmap text, ordered dithering, stepped fades and timed sequences | Imported pictures, sound mixing, shared fields and handlers |
| CWIC package | Static double-size textures, interactive scripted GUI definitions, debug events and named Finance actions | In-game validation, localized fields, archive receipts and timed playback while paused |
| Millennium Dawn | Design example only | Approval, a separate adapter and a verified International Systems entry point |

Use explicit export diagnostics. If a platform can only show the final still, tell the author which seconds of motion will be lost and offer **Continue**, a static alternative or cancel. Never translate real-time waits into campaign days. A build with missing resources or invalid destinations should name the card and object that caused the problem.

### A portable 2.5-second timing test

The proposed ThinkPad A31 sequence belongs to a possible Millennium Dawn port. Its destination is **International Systems**. The sequence below is a timing sketch for future media support. The machine, approximate duration and destination are the fixed parts of this example.

| Time | Frame or action |
| --- | --- |
| 0–450 ms | Closed case, then the first two lid positions |
| 450–1,300 ms | Stepped lid motion and a dark panel |
| 1,300–1,850 ms | Backlight comes up through a coarse dither |
| 1,850–2,500 ms | Workstation screen resolves, then control passes to International Systems |
| Skip at any point | Cancel the remaining cues and open the destination exactly once |

## 9. Build order and acceptance

These are design goals. The [implementation plan](../ROADMAP.md) breaks them into smaller tasks for the main editor, beginning with changing one link in place.

| Step | Deliverable | Pass condition |
| --- | --- | --- |
| 1. Visual editing | Link picking, text and button tools, linked cards, undo, source preservation | Create a fifth exhibit without entering coordinates. Save, reopen in 0.1, follow its link and return. |
| 2. Shared fields | Background editor, per-card field values, text-fit diagnostics | Change one headline on one card. Move its shared field on every card. Both operations undo cleanly. |
| 3. Multimedia | Original asset import, nearest-neighbor resize, palette conversion, 4×4 dithering, cue trimming and fades | Rebuild the same frame sequence on Windows and Linux. A missing sound reports its path. Leaving the card cancels playback. |
| 4. CWIC pilot | Two existing museum entries and one Finance handoff in an isolated test | Reopen each entry ten times. No repeated reward, extra report, automatic replay or new building. Verify save and reload. |
| 5. Native timing experiment | One short sequence with skip and a declared static fallback | Verify pause, speed changes, repeated opening, cancellation and exactly one destination action in-game. |

**The first milestone is complete when a museum writer can make and test a linked exhibit without asking anyone to draw a button or write a GUI file.** The study demonstrates that interaction on a small stack. Full browser testing, media support and game integration remain separate milestones.

## Project references

The implementation references below are pinned to the prototype commit. Future features in this document are proposals.

- [CurtainTalk language reference and examples](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/blob/736c76f3efa06962138ff2d51e0dbe713d255223/_tools/curtaintalk/README.md)
- [CWIC export and testing guide](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/blob/736c76f3efa06962138ff2d51e0dbe713d255223/_tools/curtaintalk/CWIC_TESTING.md)
- [Museum documentation](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/blob/736c76f3efa06962138ff2d51e0dbe713d255223/CWIC%20Backup/documentation/Museum_Documentation.md)
- [Museum events, sounds and gameplay effects](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/blob/736c76f3efa06962138ff2d51e0dbe713d255223/Cold%20War%20Iron%20Curtain/events/CWIC_Museum_events.txt)
