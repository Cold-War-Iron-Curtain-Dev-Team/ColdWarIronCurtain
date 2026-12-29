# CurtainTalk 0.6 preview

CurtainTalk supports three document types in one toolchain: **Stacks** (`STACK name`, `.ct`), **Multimedia Publications** (`PUBLICATION id "Title"`, `.ct`), and **Dated Reference Publications** (`PUBLICATION name`, `.ctp`). The compiler, interpreter, and readers run in [HyperCurtain](HyperCurtain.html), the [encyclopedia reader](CWIC-Reference.html), the Antigravity **HyperCurtain Studio** extension (`antigravity/`), and the command line (`cli.js`).

## Your First CurtainTalk Program

Open HyperCurtain, choose the filename menu and select **Hello, world!**. Replace the source with this stack.

```text
STACK visits
PALETTE platinum
GLOBAL visits = 0

CARD home
  CLEAR paper
  FIELD greeting 14 42 282 26 2 ink
  SET greeting "Hello, world!"
  BUTTON greet 14 106 130 24 "Visit"

  ON CLICK greet
    PUT visits + 1 INTO visits
    IF visits = 1 THEN
      PUT "Welcome!" INTO FIELD greeting
    ELSE
      PUT "Visit " & visits INTO FIELD greeting
    END IF
  END CLICK
END CARD
```

1. Click **Visit** twice. The first click says “Welcome!” and the next says “Visit 2”.
2. Open **Variables & log** to find the count and the handler that ran. Close the inspector and press **Run** to reset the counter.
3. To change where a plain link goes, choose **Edit**, select the button and pick a card. This works on a `BUTTON` or `HOTSPOT` with an inline `GO TO`. A control on a `BACKGROUND` shows how many cards share it. Buttons that run a script, open Finance or close the stack are named there and changed in Script.
4. Choose **Script**, then select the button. The editor selects its handler in the source. Select a field without a handler and choose **Add handler**. Undo restores the source. A manual source change starts a new visual undo history.
5. Save the source and reopen it. The compiled program and running state are separate. A save includes the script and its initial values. The next run starts fresh.

An unlimited visit counter eventually exceeds the 32-state export limit. To try a portable example, open [Conditional navigation](examples/choice.ct), which has only two possible values for its power switch.

## Source and declarations

Use one instruction per line. Names ignore case, start with an ASCII letter and contain up to 32 letters, digits or underscores. Outside a quoted string, `#` starts a comment. Inside double quotes use `\"` and `\\` for a quote and backslash. The built-in font accepts printable ASCII. Use `""` to empty a field.

| Form | Meaning |
| --- | --- |
| `STACK name` | Required first line. The first card is the entry point. |
| `SIZE width height`, `PALETTE name` | Set once before layout. The new platinum palette joins workbench, workbench2, mono, amber and phosphor. |
| `GLOBAL name = value` | Initialize a variable for this execution. Declare globals in dependency order. |
| `CARDVAR name = value` | Initialize on the card's first visit and keep until restart. |
| `LOCAL name = expression` | A binding in the current block. Parameters and loop indices are local. Use distinct names across enclosing scopes. |
| `BACKGROUND name` … `END BACKGROUND` | Shared drawing primitives, fields, buttons and hotspots. Declare before cards. Its artwork shares the layer namespace. |
| `CARD name [USE background]` … `END CARD` | Inherit one layout. Controls and fields use unique names on the effective card. Plain cards can still end at the next card or end of source. |
| `FIELD name x y w h [scale [color]]` | Display-only wrapped text. Defaults to scale 1 and paper. Keep the text within its bounds. |
| `SET name "text"` | Per-card initial field text, including inherited fields. Object properties reset on entry. Use a variable to remember a change. |
| `BUTTON [name] x y w h "label" [action]` | Anonymous controls require an inline action. Named controls can use a click handler. |
| `HOTSPOT name x y w h [action]` | Invisible click area. Fields can also receive a named click handler. |
| `COMMAND name(a, b)` … `END COMMAND` | Reusable stack routine called with `CALL name(1, 2)`. Arguments are values. |
| `FUNCTION name(n)` … `END FUNCTION` | Use inside expressions. All paths must `RETURN expression`. Functions may read the current state and change their own locals only. |

Declare routines and stack handlers outside cards. A routine can use globals, parameters and active objects. Card variables belong to their card's handlers. An inherited button has a separate handler on each using card. Objects without an action or handler are inert.

## Events and time

`ON START` and `ON CLOSE` belong to the stack. `ON ENTER`, `ON LEAVE` and `ON CLICK objectName` belong to a card. Finish with `END START`, `END CLOSE`, `END ENTER`, `END LEAVE` or `END CLICK`. Bare `END` also closes a block.

Run initializes the first card and executes START. The card's declarative drawing timeline runs before ENTER. A click is accepted when execution settles. A transfer ends the handler and its callers. LEAVE runs before a transfer. OPEN and CLOSE also run the stack's CLOSE handler. Do not issue another transfer inside LEAVE or CLOSE. Clicks are inactive during a timed sequence. Pause and inspection freeze the virtual clock. Stop cancels the pending interaction. Run and recompile start fresh sessions.

### Statements

| Form | Behavior |
| --- | --- |
| `PUT expression INTO name` | Assign a declared variable. |
| `PUT expression INTO FIELD name` or `INTO BUTTON name` | Change displayed text or label. Read a field with `FIELD name` in an expression. |
| `SHOW`, `HIDE`, `ENABLE`, `DISABLE` | Follow with FIELD, BUTTON or HOTSPOT and its name. SHOW and HIDE also accept a layer, with optional LAYER. |
| `MOVE BUTTON b TO 40, 80` | Move a button, field or hotspot within the card. |
| `IF expression THEN` … `ELSE` … `END IF` | Branch on YES or NO. ELSE is optional. |
| `REPEAT n TIMES` … `END REPEAT` | Evaluate the count once. NEXT REPEAT skips to the next pass. EXIT REPEAT leaves the innermost loop. |
| `REPEAT WITH i = first TO last` | Ascending integer range including both endpoints. |
| `WAIT ms`, `FADE IN ms steps`, `FADE OUT ms steps` | Suspend for the given number of milliseconds. Each fade has 1–16 steps. |
| `VISUAL effect ms [steps]` | Apply a transition to the next GO TO or CLOSE. Effect parameters are literals. |
| `GO TO card`, `OPEN destination`, `CLOSE` | Navigate, request a named host action or end execution. The offline host previews quotes, portfolio and history. |

See [drawing commands and effects](README.md#the-language) for CLEAR, TEXT, LINE, BOX, FRAME, PLOT, layers, VISUAL and the existing LIVE declarations. Handler drawing arguments accept expressions. Parenthesize calculations used as individual coordinates. Colors, object names and card destinations are literal identifiers.

### Expressions

From highest to lowest precedence, use parentheses and function calls, unary minus, `* / MOD`, `+ -`, text concatenation `&`, comparisons `= <> < > <= >=`, `NOT`, `AND`, `OR`. Logical operators short-circuit. Compare like types for equality, and use integers for ordering. Variables can hold signed 32-bit integers, printable text or YES/NO. Integer division truncates toward zero. A zero divisor and overflow stop the handler with a diagnostic. Concatenation converts values to display text.

## Running and exporting

Run from this directory. The CLI never overwrites an existing output file.

```sh
node cli.js check examples/encyclopedia.ct
node cli.js run examples/encyclopedia.ct --click factions --click related --click index --click resume --trace --json
node cli.js check examples/encyclopedia.ct --target motion
node cli.js json examples/encyclopedia.ct program.json
node cli.js frames examples/encyclopedia.ct frames.zip
node cli.js cwic examples/encyclopedia.ct static.zip
node cli.js motion examples/encyclopedia.ct motion.zip
```

Plain check compiles source. Use run for an execution path. Each click advances through waits to the next stop. The report lists available control names, anonymous controls as `@line`, fields, variables and host requests. Use `--trace` for recent events and `--json` for machine output. Target check performs the corresponding package build in memory. Errors exit nonzero.

The exporter starts from a fresh run and visits every reachable button. Identical resting states reuse one generated card. A timed edge becomes a noninteractive sequence followed by a resting card. Static CWIC skips those sequences and warns. Frame and motion output preserve supported clock changes. A timed host handoff in a motion package requires Continue.

A changing counter, too many distinct values, invisible click areas, scripted LIVE values or a closing transition requiring transparent frames can prevent export. Read the diagnostic before changing the source. Native game verification remains a separate step. [CWIC testing guide](CWIC_TESTING.md)

### Mounted CWIC applications

The Node motion exporter accepts optional `readyEntry`, `padFilms` and `bindRoutes(routes)` mount settings. `readyEntry` adds a direct route to the initial settled card, keeping its links and skipping the timed introduction. `padFilms` expands transparent-ending strips horizontally with a zero-alpha RGB-bleed gutter so fractional UI scales never sample adjacent frames. `bindRoutes(routes)` receives the compiled graph before buttons lose their names and returns extra effect lines by route name. Only trusted build code supplies this callback; a stack cannot insert raw HOI4 script.

## Multimedia publications

A multimedia publication is an 800 × 476 interactive collection with shared templates, cast media, guided tours, prerequisite gating, and optional CWIC receipt checks. Its first non-blank, non-comment line is `PUBLICATION id "Title"` (with a quoted title) and uses the `.ct` extension. [src/publication.js](src/publication.js) parses and runs publications, [src/media.js](src/media.js) probes and transcodes assets via FFmpeg/FFprobe, [src/native.js](src/native.js) builds HOI4 packages, [src/publisher.js](src/publisher.js) creates portable/offline bundles, and [src/publication-cli.js](src/publication-cli.js) wires the CLI.

| Form | Meaning |
| --- | --- |
| `PUBLICATION id "Title"` | Required first declaration (lowercase identifier + quoted title). |
| `THEME name` | Names the visual theme recorded on the publication. |
| `SOURCE id "citation"` | Declares a bibliographic or repository source note. |
| `SECTION "label"` | Sets the active section heading applied to following articles. |
| `TOUR id "Title" a b …` | Defines a guided tour route over existing article IDs. |
| `VISUAL effect ms` | Sets transition effect (`cut`, `dissolve`, `wipe`, `iris`, `blinds`, `checkerboard`, `barn`, `push`, `slide`, `crossfade`, `zoom`, `page`, `filmstrip`) and duration (0–10,000 ms). |
| `PHOTO\|AUDIO\|MOVIE key "file" "credit" "rights" [startMs [endMs]]` | Declares a cast asset using a project-relative path (no `:`, `\`, or `..`) and optional millisecond trim range. |
| `CHAPTER movieKey ms "Title" "Caption"` | Adds a chapter marker to a declared `MOVIE`; times must increase strictly from `0` ms. |
| `TEMPLATE name` … `END TEMPLATE` | Reusable layout of shared objects inherited by articles via `USE`. |
| `ARTICLE id "Title" [USE template]` … `END ARTICLE` | Defines one page; optional `REQUIRE a b …` gates access on visited articles and `RECEIPT flag` attaches a CWIC campaign receipt check. |
| `TEXT\|HEADING\|CAPTION id x y w h "text"` | Positioned text within the 800 × 352 content area (`y >= 62`). `TEXT "text"` auto-positions below prior objects. Supports inline `[[target\|label]]` links. |
| `BOX id x y w h "#rrggbb"` | Filled rectangle with a six-digit hex color. |
| `PLACE id x y w h castKey` | Places a declared `PHOTO`, `AUDIO`, or `MOVIE` asset on the page. |
| `BUTTON id x y w h "label" target` | Clickable button navigating to `target`. |
| `HOTSPOT id x y w h target` | Invisible click region navigating to `target`. |
| `SEE id "label"` | Auto-positioned related-article button pointing to `id`. |
| `PLAY target` / `AT ms OP target [args…]` / `ON ENDED\|CHAPTER\|LINK\|VISIT OP target [args…]` | Schedules or binds cues (`PLAY`, `GO`, `SHOW`, `HIDE`, `MOVE x y ms`, `OPACITY pct ms`). Automatic `GO` cycles are rejected. |

```sh
node cli.js check examples/room/computer_room.ct [--target offline|project|cwic|test]
node cli.js run examples/room/computer_room.ct [--click id] [--next] [--back] [--go id] [--json]
node cli.js publish examples/room/computer_room.ct out.zip --target project|offline|cwic|test [maximum|balanced|quality]
```

Native CWIC preflight (`src/native.js`) enforces:
- **Stable numeric IDs**: collisions are resolved in lexical article-ID order so reordering articles never renumbers saved bookmarks.
- **Supported receipts**: only `cwic_museum_seen_macintosh_1984`, `cwic_museum_seen_quadra_1993`, `cwic_museum_seen_windows_95_1995`, and `cwic_museum_seen_windows_98_1998` are accepted; read-only archives cannot dispatch events or grant rewards.
- **Media rules**: at most one `MOVIE` per native article, with at least 40 px clearance beneath it for chapter/playback controls.
- **Cue rules**: native export supports immediate `PLAY` of `AUDIO` on article entry; delayed or non-audio scheduled cues fail preflight, and non-`cut` transitions warn that they become cuts in-game.

## Reference publications

A reference publication is a library of dated articles read through period machines. It is a separate document type: its main file starts with `PUBLICATION name` (no quoted title) and uses the extension `.ctp`. Multimedia publications start with `PUBLICATION id "Title"` (quoted title) and use `.ct`. [src/reference.js](src/reference.js) reads dated reference publications, [src/reference_reader.js](src/reference_reader.js) renders them in HyperCurtain and standalone HTML, and [src/reference_cwic.js](src/reference_cwic.js) exports them to Hearts of Iron IV.

```text
PUBLICATION reference
EDITION print1949 FROM 1949-01-01 UNTIL 1973-01-31 ON bound_set BLOC west
SOURCE treaty "The North Atlantic Treaty" | https://www.nato.int/... | Article 5
PHOTO nato_sign "media/nato.webp" "NARA" "Public domain"
RETIRED 5
ARTICLE 17 history.nato "A treaty across the Atlantic"
  SECTION History
  TAG USA
  REVISION 1949-04-04
    TEXT Twelve governments signed the treaty in Washington. ^treaty
    MEDIA nato_sign "Signing ceremony, 4 April 1949"
    SEE country.usa
END ARTICLE
TOUR main history.nato history.korea
```

| Form | Meaning |
| --- | --- |
| `PUBLICATION name` | The first command of the main file (no quoted title). |
| `INCLUDE file.ctp` | Reads another file beside or below this one, between articles. A file is read once. |
| `EDITION key FROM date UNTIL date ON machine [BLOC west\|east]` | The machine a reader uses between two dates. Editions of one bloc follow each other with no gap and no overlap. The bloc defaults to west. |
| `SOURCE key "Title" \| where \| detail` | A citation: a URL, an archive reference or a repository path, with a page or detail. |
| `PHOTO key "path" "credit" "rights"` | Optional cast photo with a project-relative path. |
| `AUDIO`/`MOVIE key "path" "credit" "rights" [start [end]]` | Optional cast audio or video clip with millisecond trim bounds. |
| `CHAPTER movieKey ms "Title" "Caption"` | Increasing chapter marker starting at 0 ms for a declared `MOVIE`. |
| `RETIRED n n …` | Article numbers no longer in use. They can never be given out again. |
| `ARTICLE n name "Title"` … `END ARTICLE` | One article. The number is permanent: saves keep it, so never renumber or reuse it. Names are lower case, for example `history.nato`. |
| `SECTION words`, `TAG XXX` | The article's section and its country tag. They go before the first revision. |
| `REVISION date` | What the article says from that date on. Revisions come in date order. A reader sees the latest revision on or before the game date. An article with no revision yet is absent. |
| `TEXT words ^key …` | A paragraph. It ends with one or more citations. `[[name]]` or `[[name\|words]]` links to another article. |
| `MEDIA key ["Caption"]` / `PLAY key` | Attaches a declared cast asset to a revision (`PLAY` requires `AUDIO` or `MOVIE`). |
| `SEE name …` | Related articles, listed beside the text. |
| `TOUR key name name …` | A guided tour through articles, in order. |

Dates are written `YYYY-MM-DD` and must exist. Text, titles, sections and captions are printable ASCII. A revision may link to, or list under `SEE`, only an article that already has a revision on or before its own date. Every diagnostic names the file and line, including inside included files.

### Reference publication & font CLI

```sh
node cli.js check examples/reference.ctp [--target offline|cwic] [--machines machines.json]
node cli.js run examples/reference.ctp --date 1951-06-01 --bloc west --click open:history.nato --click link:0 --click back --json
node cli.js json examples/reference.ctp reference.json
node cli.js publish examples/reference.ctp reader.html --target offline
node cli.js publish examples/reference.ctp ref-cwic.zip --target cwic --machines machines.json [--prefix cwic_ref] [--bloc-trigger trig] [--include-fonts] [--media]
node cli.js font path/to/font.bdf outDir --face "Topaz" --file cwic_topaz_16 --cell 8x16 --ascent 14 [--atlas 256] [--proportional] [--force]
```

Supported `run --click` actions for `.ctp` are `open:<id|name>`, `link:<index>`, `next`, `prev`, `back`, `forward`, `index`, `tour:<key>`, `tour-next`, `tour-prev`, `bookmark`, `date:<YYYY-MM-DD>`, and `bloc:<west|east>`.

A `machines.json` file maps each edition's `machine` name to a window profile:
- Required: `font` (`{name, fnt, dds?}` with a `.fnt` file path, or `{name, bdf, face?, file?, cell:[w,h], ascent, atlas?, proportional?}` to build from BDF), `size:[w,h]`, `background`, `link`, `text:{x,y,w,lines,lineHeight}`, `title:{x,y,w}`, `page:{x,y,w}`, `links:{x,y,dy,slots,sprite}`, `index:{x,y,dy,rows,sprite}`, and `buttons:{prev, next, index, close}`.
- Optional: `section:{x,y,w}`, `sources:{x,y,w,lines}`, `media:{x,y,w,h,playSprite?}`, and optional buttons `back`, `sources`, `tour_prev`, `tour_next`.

The CWIC exporter (`src/reference_cwic.js`) emits flat per-edition windows with no nested `containerWindowType`s and zero `$parameters$`, pre-parsed bitmap font measurement (`src/font.js`), alphabetical date-gated index tables, `SECTION` and `SOURCE` citation scripted localisation, a 6-slot `back0..back5` history stack, date-aware `TOUR` navigation, a country `TAG` quick-open helper (`<prefix>_open_country`), optional `MEDIA` sprites/audio (`--media` / `mediaBase`), and optional `.fnt`/`.dds` font emission (`--include-fonts` / `includeFonts: true`).

### Limits and migration

The legacy stack limits of 128 KiB, 1,500 instructions, 32 source cards and 16 controls per card still apply. Programmable cards allow 64 objects. The runtime caps calls at 64, loops at 10,000 iterations, work at 10,000 instructions between waits and 100,000 per interaction, and automatic navigation at 64 transfers. Use short expressions and split long sequences into interactions. Export permits 32 reachable interactive states and up to 512 timed pictures, with the existing frame and native texture limits applied afterward.

Old stacks keep their original compiled JSON version 1, direct link syntax and export path. New declarations or handlers select version 2. Keep the `.ct` source for editing. Version 2 JSON is a compiler representation, not a saved session. The separate card study accepts version 1 only. Imported media (`PHOTO`/`AUDIO`/`MOVIE`) is supported in multimedia publications (`.ct`) and dated reference publications (`.ctp`), while staying outside v1/v2 raster stacks. Persistent storage across campaigns, editable text inputs, general message passing and arbitrary host code remain outside this preview.

For small exercises try [counter](examples/counter.ct), [functions](examples/functions.ct), [shared fields](examples/background.ct) and [counted animation](examples/blink.ct). The [museum](examples/computer_museum.ct) and [calculator](examples/calculator.ct) combine these techniques.
