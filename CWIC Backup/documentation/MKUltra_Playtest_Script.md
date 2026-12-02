# Play-test script: MKUltra, psychotronics, espionage and the computer events (for 0.5)

What to do in the game, in order, and what should happen. It covers the native
sign-off gates in `_tools/intelligence/MERGE_ACCEPTANCE.md`. Nothing here has been
run in the game unless that record says so.

## Before you start

- Playset: Cold War Iron Curtain alone. Launch with `-debug_mode` so the console
  (the key left of 1) is available.
- Use a throwaway game. The debug events overwrite program state.
- After each section, copy `logs/error.log` and `logs/game.log` from the game's
  user folder before launching again; the next launch overwrites them.
- In `error.log`, search for these words. Any hit is a finding:
  `MKUltra`, `mkultra`, `psych`, `Psychotronics`, `spionage`, `black_ops`,
  `case_file`, `cwic_museum`, `cwic_startup`, `Parent window`.

## 1. Load (gate 1)

| Step | Expected |
| --- | --- |
| Start a new game on each bookmark in turn (1949 and 1980; there are no others) as the United States | Reaches the map paused. No hit in `error.log` for the words above. (Seen on both on 1 December 2026) |
| After `development-branch` has been merged in (see "Merging `development-branch`" in the acceptance record), do the row above again on the merged head | The same. The merge was rehearsed with the test suites only; the merged game has never been loaded |
| Open the decisions screen | The MKUltra category, where the bookmark has it open, shows its picture, text and status bars |

## 2. Case files (gate 4)

As the United States, console:

| Console | Expected |
| --- | --- |
| `event cwic_psych_debug.1` | Sample values; every late file on the register; the folder opens. Typewriter text is dark on paper, nothing runs off a sheet |
| `event cwic_psych_debug.2` | The Litigation Docket (file 19) is out on the sheet |
| `event cwic_psych_debug.3` | The Tripartite File (file 20) |
| `event cwic_psych_debug.4` | The Personnel File (file 21) |
| `event cwic_psych_debug.5` | The folder closes |
| Open the WMD window from the top bar | A "Case Files" tab hangs on its edge; clicking it opens and closes the same folder |

Then `tag SOV` and:

| Console | Expected |
| --- | --- |
| `event cwic_psych_debug.10` | Directorate active with sample values; the Soviet folder opens |
| `event cwic_psych_debug.11` | The Czechoslovak file (file 2) |
| `event cwic_psych_debug.12` | The Western Threat Assessment (file 8) |
| `event cwic_psych_debug.15` | The folder closes |
| Decisions screen, Directorate category | Four status bars under the picture |

## 3. Rewritten event text and consequences (gate 7)

All 107 descriptions in these layers were rewritten at 130 to 178 words. Open each
of the events below from the console and check two things: the text is not cut off
at the bottom of the window, and the option tooltip names the spirit shown.

As the United States:

| Console | Look for |
| --- | --- |
| `event cwic_mkultra.500` | The longest text (178 words). All of it visible, or the window scrolls |
| `event cwic_mkultra.325` | Option 1: "Under Inquiry" for 365 days. Option 2: 730 days |
| `event cwic_mkultra.330` | Option 1: "A House Put in Order" for 365 days. Option 2: "Under Inquiry" |
| `event cwic_mkultra.760` | Disclose: "A House Put in Order". Stand on the 1973 order: "Under Inquiry" for 180 days |
| `event cwic_mkultra.605` | Contest: "Under Inquiry" for 180 days. The first option reads "apologize" |
| `event cwic_mkultra.390` | Coercive trials: the field-results spirit for 730 days |
| `event cwic_mkultra.600` | Text says the tenth floor |

As the Soviet Union (`tag SOV`):

| Console | Look for |
| --- | --- |
| `event cwic_sov_psych.8` | Third option: "Television Healers" for 365 days |
| `event cwic_wp_directorate.12` | "Directorate Under Review" for 180 days |
| `event cwic_wp_directorate.20` | Disclose: "The Record Disclosed" for 365 days, and "Directorate Under Review" is removed |
| `event cwic_wp_psych.2` | Opinion of Czechoslovakia rises ("A File Shared") |

As East Germany (`tag DDR`) `event cwic_wp_psych.25`: first option gives "Vetting in
the Institutes" for 730 days. As Poland (`tag POL`) `event cwic_wp_psych.27`: with the
rigorous disposition, publishing gives "A Published Test Procedure" for 365 days.

A console-fired event may show an option greyed out or a blank token where the
state it reads has not been set; that is the console, not a fault. Use the debug
events of section 2 first to give the events something to read.

## 4. Dates (no console shortcut)

These events now wait for the day they describe. On a normal run, note the date
each one appears: none should come earlier than the date given.

| Event | Not before |
| --- | --- |
| `cwic_mkultra.300` | 26 July 1963 |
| `cwic_mkultra.366` | 18 September 1975 |
| `cwic_mkultra.330` | 15 July 1977 |
| `cwic_mkultra.400` | 9 June 1983 |
| `cwic_mkultra.800` | 1 October 1994 |
| `cwic_mkultra.440`, `.441` | 29 September 1995 |
| `cwic_wp_psych.7` | 21 July 1981 |
| `cwic_sov_psych.5` | November 1973 |
| `cwic_sov_psych.8` | 15 October 1989 |
| `cwic_sov_psych.9` | between 1 May and 4 July 1991 |
| `cwic_sov_psych.10` | 16 July 1994 |
| `cwic_interplay.50`, `.51` | 11 June 1977, and a week later |

## 5. The computer events (gates 5 and 6)

As the United States:

| Console | Expected |
| --- | --- |
| `event cwic_museum.52` | Windows 95, as a newspaper page. The startup sound plays once; the picture stands in the tall slot beside the text |
| `event cwic_museum.152` | The world report |
| `event cwic_museum.50` | The Macintosh. Its chime plays once (under a second long) |
| `event cwic_museum.150` | The news event. No second chime for a country that already heard it |
| `event cwic_museum.51` | The Macintosh Quadra 840AV. Its chime plays once (about two seconds) |
| `event cwic_museum.151` | The news event. No second chime for a country that already heard it |
| `event cwic_museum.53` | Windows 98. Its sound plays once (about seven seconds) |
| `event cwic_museum.153` | The news event. No second sound for a country that already heard it |

On a normal run the four should appear on 24 January 1984, 29 July 1993,
24 August 1995 and 25 June 1998.

## 6. Operative names (gate 8)

Open the black operations window and recruit. For each of these backgrounds, keep
drawing recruits until ten have appeared and check that every one shows a first
name and a surname: Azeri, Belarusian, Soviet Jewish, Kalmyk, Mordvin, Aymara, Venda,
Pedi, Tutsi, Sardinian, Bengali Hindu. Before this change ten of the 72 Azeri
first-name rolls landed on a number with no name, and the Kalmyk and Mordvin rolls
had no list size to roll against.

## 7. Espionage (gates 2 and 3)

The smoke tests of gates 2 and 3 in the acceptance record are unchanged: recruit and
replace a five-man squad, check costs, run three slots at once, abort one, work the
missing-in-action queue, then Gladio and the project chains.

How the window is driven (learned in the game on 1 December 2026): Shift+W opens Black
Operations. Unit Builder: tick a candidate, Confirm Selection, five times, then Create
Group. Special Projects lists the projects and Generic Operations; a project or a target
country fills the Operations sheet; Details opens an operation; click the empty portrait
to assign a squad (tick it, Confirm Selection) before Commence, which otherwise does
nothing. `event cwic_esp_debug.5` gives the money and political power for all of it.

Seen that day as the United States on the 1980 bookmark: recruiting, creating a squad,
the Tibet panel, launching its first step, ending it with `cwic_esp_debug.1`, the
bulletin and after-action report, and the row marks; against the Soviet Union the generic
sheet, Establish Black Site and the Resistance Operations box. Row marks to look for: the
running step alone says "In progress...", a finished step alone carries the completed
stamp, and only steps whose prerequisite is done are lit. Before that day's fix every row
copied the first one.

Three things changed on 30 November 2026 and want a look:

| Check | Expected |
| --- | --- |
| As the Soviet Union, after the Baltic insurgency starts (states carry the Forest Brothers flag) | The Forest Brothers appear in the list of active insurgencies |
| Start a game with the espionage rule off, then take a focus that grants a service (Tibet, Yemen) | The country gets the vanilla agency; no squad window, no project |
| Run more than 25 operations with one squad, then open its history | The list holds the last 25; the page opens without a pause |
| Hover the three controls of the mission-type list | Plain sentences, no bracketed names |

Three ties from the MKUltra careers were wired on 1 December 2026 and have not been seen
in the game. Each is checked by comparing the estimate the operation window shows:

| Check | Expected |
| --- | --- |
| As the United States with Gottlieb's Technical Services spirit held, select an assassination-family operation; note the success estimate, then compare with a game where the spirit is not held (same squad, same target) | 2 points higher with the spirit (3 once he heads TSD), unless the squad's own bonuses already fill the pool of 30 |
| As another country, select any operation against the United States while Helms holds one of his posts there | Detection estimate 3 points higher than against a United States without him |
| As the United States, take the option of `cwic_mkultra.613` that issues the devices, then bring the Bay of Pigs project to its landing (token 116; the console helpers below) | The landing's success estimate is 5 points higher than without the option |

### Console helpers for the projects

`events/CWIC_Espionage_debug_events.txt` (namespace `cwic_esp_debug`). They were
written from the code and have not been run in the game; the first use is itself a
test. All of them act on the country you are playing.

Build a squad by hand first (Black Operations tab: pick five recruits, Create
Group). `event cwic_esp_debug.5` gives the funds and political power for it.

| Console | What it does |
| --- | --- |
| `event cwic_esp_debug.1` | Ends the operation in slot one now: success, not detected, nobody hurt |
| `event cwic_esp_debug.2` | Ends it as a failure, not detected |
| `event cwic_esp_debug.3` | Ends it as a failure, detected |
| `event cwic_esp_debug.4` | Ends it now on its own odds and casualty rolls |
| `event cwic_esp_debug.5` | Funds and 100 political power; clears the underfunded mark |
| `event cwic_esp_debug.90` | Puts this country's projects back to their first step |

As the United States:

| Console | Then |
| --- | --- |
| `event cwic_esp_debug.10`, then `.11` | Cuban Regime Change on the list; every step before the landing done. Launch the landing. `.1` cannot force it: the landing re-rolls itself afterwards, at 75% at best |
| `event cwic_esp_debug.20`, then `.21` | Gladio on the list; the coup ready in Italy under de Lorenzo (`.22` for Borghese). Select Italy in the Gladio list, switch Regime Change on, launch the coup |
| `event cwic_esp_debug.23`, `.24` | The coup ready in Greece, in Turkey. These take the generic branch |
| `event cwic_esp_debug.30`, then `.31` | Tibet on the list; every step before the uprising done |
| `event cwic_esp_debug.40`, then `.41` | Operation Valuable on the list; every step before the uprising done, monarchist faction (`.42` for the republican faction) |

As the Soviet Union (`tag SOV`):

| Console | Then |
| --- | --- |
| `event cwic_esp_debug.50`, then `.51` | Western Ukraine on the list; everything done but the Vinnytsia cells, whose operation ends the project |
| `event cwic_esp_debug.60`, then `.61` | The Baltics on the list with the Forest Brothers flag on the Baltic states; everything done but the Latvian and Estonian cells, whose operation ends the project |

For each project: fire the two events, open the project in the window, launch the
offered operation with your squad, then `event cwic_esp_debug.1` and read the result
window and the bulletin. Repeat with `.2` and `.3` after `event cwic_esp_debug.90`
and the two project events again.

## 8. The museum (gate 9)

Exhibits arrive by themselves on their historical day, each as a newspaper page for
its host; none opens in the telegram window. To look at any of them at once, as the
host country: `event cwic_museum.N` for the exhibit and `event cwic_museum.1NN` for its
world report. On December 1 a report entered at the console appeared for the tester
although the script was not delivering it to other countries, so the console cannot
tell you whether a world report reaches them: for that, play a country that is not a
host and let the day come (see below).

| As | Console | Look for |
| --- | --- | --- |
| United States | `event cwic_museum.50`, `.51`, `.52`, `.53` | The four computer exhibits of section 5 |
| United States | `event cwic_museum.54` then `.154` | Steve Jobs leaves Apple (1985): the Macintosh Quadra AV crash chime plays once, about a second and a quarter (added 1 December 2026) |
| United States | `event cwic_museum.55`, `.57`, `.59` | System 7, Mac OS 8 and Mac OS 9 (added 1 December 2026) |
| United States | `event cwic_museum.56` then `.156`, then `.58` | Apple buys NeXT and Jobs comes back (1996), then becomes interim chief executive (1997) (added 1 December 2026) |
| United States | `event cwic_museum.8`, then `event cwic_museum.9` and `.109` | Atari's dumped stock (1983) gives the one-year spirit "The Home Video Game Slump"; Warner's sale of Atari (1984) removes it if it is still running (added 2 December 2026) |
| Japan (`tag JAP`) | `event cwic_museum.81`, `.82`, `.83`, `.84`, `.86`, `.87`, `.88` | Famicom Disk System, Mega Drive, Super Famicom, Saturn, Nintendo 64, Dreamcast, PlayStation; each builds an office park in Keihanshin (Nintendo) or the Tokyo Metropolitan Area (Sega, Sony). Reports `.183`, `.184`, `.186`, `.187`, `.188` (added 2 December 2026) |
| Japan | `event cwic_museum.85` | Gundam Wing on TV Asahi: the one-year spirit "Gundam Wing on Television" (added 2 December 2026) |

Every exhibit added on 1 and 2 December carries an economic effect: an office park with an
extra building slot in the maker's home state (Apple and Atari: San Francisco Bay, state
378; Nintendo: Keihanshin, 1608; Sega and Sony: Tokyo Metropolitan Area, 282; another core
state if that one is not owned and controlled), or a timed spirit for a slump or a
recovery. Check that the building appears in the state and the spirit in the national
spirits.
| United States | `event cwic_museum.7` then `.107` | Google incorporated in California (4 September 1998); PageRank spirit & tech bonuses |
| United States | `event cwic_museum.11` then `.111` | DOOM. Text fits its window; the news text reads as an agency report |
| United States | `event cwic_museum.17` | Myst: its cue plays once |
| United States | `event cwic_museum.13` | Fallout: the first two lines of the opening narration play once, about three seconds (added 1 December 2026, not yet heard in the game) |
| United States | `event cwic_museum.60` then `.160` | The Amiga 1000 at Lincoln Center (new) |
| Canada (`tag CAN`) | `event cwic_museum.14` | Baldur's Gate: its cue plays once |
| Canada | `event cwic_museum.70`, `.71`, `.72`, `.73` | Matrox and ATI in the 1990s (new); each gives one research bonus |
| United Kingdom (`tag ENG`) | `event cwic_museum.24` then `.124` | George Harrison: no sound at all |
| United Kingdom | `event cwic_museum.61` | Amstrad buys Sinclair (new) |
| Japan (`tag JAP`) | `event cwic_museum.30` | Dragon Quest III: the spirit lasts 7 days; the text marks the 35% as satire |
| Japan | `event cwic_museum.62`, `.63` | Super Mario Bros. and the Game Boy (new) |
| Finland (`tag FIN`) | `event cwic_museum.64` then `.164` | Torvalds's announcement (new); Finland is a museum host |
| Germany (`tag WGR`) | `event cwic_museum.65`, `.66` | The .mp3 extension and the Btx hack (new) |
| France (`tag FRA`) | `event cwic_museum.67` | Another World (new) |
| Japan (`tag JAP`) | `event cwic_museum.80` | Clock Tower on the Super Famicom (new; Japan only, no world report) |

On a normal run, note the day each exhibit appears and compare it with the dated
comment above its event in `events/CWIC_Museum_events.txt`. The music player should
list the museum radio station with its three tracks.

### Letting time run (December 1, 2026)

Until December 1 the clock stopped about 26 hours into a new game on this branch while
`error.log` filled with `AI tried to post an invalid command: deploy_air_wing_command`.
That is fixed here (`common/units/air.txt`; the record has the cause), so time can be
run with the AI on and the console command `ai` is no longer needed. If that line ever
returns to `error.log`, it is a finding. `development-branch` still has the stall until
the fix is carried over.

An exhibit is due on the day in the comment above its event, a few hours after
midnight. Seen on December 1 from a start on 28 December 1983: the Macintosh on
24 January 1984 for the United States, and its world report on 26 January for the
Soviet Union, once each. For any other exhibit, note the day and the hour.

What to look for on a world report: play a country that is not a host (not USA, CAN,
ENG, WGR, FRA, JAP or FIN), let the exhibit's day pass, and the report should appear
two days later, once. A country that had the exhibit should never get the report.

Every exhibit and report shows a photograph in the tall picture slot with a caption
and a credit under it; the text beside it must be readable from its first word to its
last, with the option below. The headline must sit between the two boxes of the
masthead ("Local Weather" on the left, "International Edition" on the right) without
touching either; until 1 December 2026 most museum headlines ran over them.
