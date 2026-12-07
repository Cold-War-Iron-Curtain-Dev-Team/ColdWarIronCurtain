# The Cultural and Technological Museum: acceptance record

What has been checked, by script and in the game, and what is still open. The museum was built
on `mkultra-dev` from 30 November to 2 December 2026 and moved to this branch on 2 December, so
that it can be merged into `development-branch` on its own.

- **What the museum is and how it works:** `CWIC Backup/documentation/Museum_Documentation.md`.
- **What to do in the game:** `CWIC Backup/documentation/Museum_Playtest_Script.md`.
- **The dated entries under "Native evidence"** are copied from `mkultra-dev`'s
  `_tools/intelligence/MERGE_ACCEPTANCE.md` (commit `6be1a2dae4`). Each says what was true on
  its day: numbers, tests and file names may have changed since. Only gate numbers and one
  cross-reference were changed, to point at this branch's documents.
- **Gate numbers:** `mkultra-dev`'s gates 5 and 6 are gate 2 here, and its gate 9 is gate 3.

## Static checks

From the repository root:

```powershell
python -I -B _tools/intelligence/check_museum.py
python -I -B _tools/intelligence/sources_index.py --check
```

Result on 2 December 2026, on `development-branch` at `477eaa4973` with this branch on top:

- `check_museum.py` passed 18 of 18. Tests 17 (no literal dollar sign in shown text) and 18
  (every research bonus category has an English name) were added after the game run of
  2 December; both fail on the text as it was before that run's fixes.
- The bibliography is current.
- Every event the museum's scripts fire is defined (188 of them).
- Nothing in the mod still fires `USA_TECH.10` or `USA_TECH.110`, the two Silicon Valley
  events the museum replaced.

Result on the evening of 2 December 2026, on this branch at `37fc95a5f6` with ten Japan
exhibits added (93-99: the MSX, Nausicaa, the PC Engine, Street Fighter II, Sailor Moon, Akira,
the MiniDisc; 74-76: PlayStation 2, Spirited Away, Hayabusa) and their reports 193, 196, 199,
174, 175 and 176:

- `check_museum.py` passed 18 of 18, with the headline and column measurements run, not
  skipped.
- The bibliography is current.
- Every event the museum's scripts fire is defined (214 of them).

Result later that evening, on this branch at `2540c58e4f` (which has those ten) with five more
added (77: Pokemon Red and Green; 78: the Tamagotchi; 79: the Prius; 68: i-mode; 69: AIBO) and
the reports 179 and 169: `check_museum.py` passed 18 of 18, the bibliography is current, and
every event the museum's scripts fire is defined (226 of them).

Result after the first exhibit of the new block from 200 (200: Saru Getchu, sold abroad as Ape
Escape; report 300; waiter 1200): `check_museum.py` passed 18 of 18, the bibliography is
current, and every event the museum's scripts fire is defined (229 of them).

Result later, with the eBay and PayPal exhibits (18, 19, 25; reports 118, 119, 125) added by
another tool, and Metal Gear Solid (203; report 303; waiter 1203) with its closing song as a
cue: `check_museum.py` passed 18 of 18, the bibliography is current, and every event the
museum's scripts fire is defined (241 of them).

Result after Metal Gear (201) and Metal Gear 2 (202), each with its own recording and no world
report: `check_museum.py` passed 18 of 18, the bibliography is current, and every event the
museum's scripts fire is defined (245 of them).

Result after CD Projekt (204, Poland, a new host) and the Finnish demo scene (206: the first
Assembly party; 207: Second Reality; 208: the founding of Remedy), none with a world report:
`check_museum.py` passed 18 of 18, the bibliography is current, and every event the museum's
scripts fire is defined (253 of them).

Result after Paradox Entertainment (205, Sweden, a new host; no world report) and a cue for
Evangelion (36, report 136), the series' opening song: `check_museum.py` passed 18 of 18, the
bibliography is current, and every event the museum's scripts fire is defined (255 of them).

These checks do not run the game.

## Remaining native sign-off gates

1. **Load.** Start a new game on both bookmarks (1949 and 1980; there are no others) on
   `development-branch` with this branch merged. No line in `error.log` may name the museum's
   scripts, sounds, pictures or text. (Met on 1 December while the museum was on
   `mkultra-dev`. Met for the 1980 bookmark on this branch on 2 December, see below. Still
   open: the 1949 bookmark on this branch.)
2. **The computer exhibits.** Console-test `cwic_museum.50` to `.53` and the world reports
   `.150` to `.153`. Each sound should play once, and each picture should sit in the tall slot
   of the newspaper page. (Measured on 1 December, see below. Still open: a person has to
   listen to them.)
3. **Arrival on the day.** Start before a dated exhibit as its host and let it arrive by itself.
   Examples: the United States before 24 January 1984 and before 24 August 1995, Japan before
   10 February 1988, Canada before 5 August 1996, Finland before 25 August 1991. Confirm:
   - the day;
   - one delivery;
   - the sound, where there is one;
   - that the world report follows two days later, for other countries only.

   As Japan, confirm the Dragon Quest III spirit ends seven days after it starts and touches no
   other country. (Met for the Macintosh on 1 December. Still open: any other exhibit arriving
   by itself, Clock Tower as Japan on 14 September 1995, and the Dragon Quest III week.)
4. **The exhibits added after 1 December** (8, 9, 54-59 and 81-92). Check each in its window:
   - the headline sits between the masthead boxes;
   - the text ends above the option;
   - Steve Jobs's departure (54) plays the Quadra AV crash chime once;
   - its economic effect appears: the office park and its extra slot in the state, or the
     timed spirit among the national spirits. Tetris (89) gives a research bonus and the
     Love Parade (91) stability instead.
   - Tetris (89) and the Elorg contract (90) play the Tetris recording; their report (190)
     plays it only to a player who has not heard it.

   (Met on 2 December, see below, after two fixes to the text. Still open: the crash chime on
   54, which was not measured because the game's music was playing.)

   The same checks apply to the Japan exhibits added on the evening of 2 December (93-99,
   74-79, 68-69 and 200-203, with the reports 193, 196, 199, 174, 175, 176, 179, 169, 300 and
   303): the office parks in Tokyo (93, 95, 99, 74, 76, 78, 68, 69, 200, 203), Keihanshin
   (96, 77, 201, 202) and Chuo-Tokai (79, state 532), the research bonuses, the spirits of 94,
   97, 98 and 75, and the Metal Gear recordings on 201, 202 and 203 (303 plays its recording
   only to a player who has not heard it). (Open: not yet
   seen in the game.)
5. **Time on `development-branch`.** `development-branch` stopped the clock about 26 hours into
   every game; the cause is outside the museum (see the later runs below). The fix in
   `common/units/air.txt` reached `development-branch` on 2 December 2026 (`f9749b3c99`).
   (Open: a run on `development-branch` that lets time pass on the 1980 bookmark.)

## Merging into `development-branch`

**Merged, reverted, re-added (2 December 2026).** This branch was merged into
`development-branch` (`188fec7a4e`, pushed). That evening, at a team member's request, the merge
was reverted (`f929cb006b`, whose tree is the same as `70a09ee523`, the commit before the
merge). Later the same evening, with the team's approval, it was re-added:

- `04dc24546d` reverts the revert; its tree is the same as `188fec7a4e`'s;
- `f9749b3c99` and `309815f636` are the carrier-aircraft and bookmark fixes;
- `0ccf497c6e` merges this branch at `2540c58e4f` (exhibits 93-99 and 74-76). Checked before
  the push: no conflicts, and the merged files are byte for byte this branch's.

From now on the two branches merge both ways normally.

Before the merge, both merges were simulated with `git merge-tree` on 2 December 2026:

- **This branch into `development-branch`** at `c98f237b28` has no conflicts. The branch was cut
  at `477eaa4973`; the one commit since then touches three files outside the museum.
  Re-checked later that day against `70a09ee523`: `development-branch` had changed 11 files
  since the branch point, none of them a file this branch changes (including the game-run
  fixes and `localisation/english/research_l_english.yml`).
- **Nothing on `development-branch` is reverted.** `development-branch` has not changed any of
  the museum's files since `f19f9c587b`, the last merge into `mkultra-dev`.
- **`mkultra-dev` afterwards** meets one conflict, `CWIC Backup/documentation/Bibliography.md`:
  - Both branches add the file, each built by `_tools/intelligence/sources_index.py` from its
    own events.
  - To resolve it, take either side, run `python -I -B _tools/intelligence/sources_index.py`,
    and commit the result. The same applies if `mkultra-dev` merges first.
- **Shared tools.** `sources_index.py`, `_tools/gui_preview/` and
  `_tools/assets/event_pictures/` are the same on both branches.

## Native evidence collected on December 2, 2026 (on `museum`)

HOI4 1.19.5.0, CWIC alone in the playset, one launch of this branch's working tree (the
commits up to `677e4e9320` plus the Tetris cue). A new game on the 1980 bookmark as the United
States, kept paused throughout. The other hosts were reached with `tag JAP`, `tag SOV`,
`tag WGR` and `tag FRA`, and every exhibit was entered at the console. Each window was captured,
its option's tooltip read, and its option clicked.

- **Load.** The game reached the map. `error.log` had no line naming the museum; the only lines
  added during the run were two missing national anthems, from the tag changes.
- **Windows.** All 29 events of gate 4 showed as newspaper pages: exhibits 8, 9, 54-59 and
  81-92, and reports 109, 154, 156, 183, 184, 186, 187, 188 and 190. Every headline sat between
  the masthead boxes, every picture filled its slot with its caption and credit, and every text
  ended above its option.
- **Effects.** Every option's tooltip matched its script, and a save made after the American
  exhibits and another made at the end showed the results:

  | Effect | Result |
  | --- | --- |
  | Office parks | San Francisco Bay 5 (1 from history and 4 from 55, 56, 57 and 59); Keihanshin 3 (81, 83, 86); Tokyo Metropolitan Area 5 (1 and 4 from 82, 84, 87, 88); Moskva 6 (5 and 1 from 90); Rhone-Alpes 2 (1 and 1 from 92). Each state had one extra building slot per exhibit |
  | Timed spirits | "The Home Video Game Slump" (8) was removed by Warner's sale of Atari (9), as designed; "Turmoil at Apple Computer" (54), "A New Start at Apple" (58) and "Gundam Wing on Television" (85) were present |
  | Other effects | Tetris (89) gave its research bonus and the Love Parade (91) +2% stability |
  | Fallback state | Exhibit 90, entered as France, built its office park in a French core state, the fallback for a host that does not hold Moskva |

- **The Tetris recording,** measured from the game's output level with the music paused:

  | Event | Played as | Result |
  | --- | --- | --- |
  | 89 | the Soviet Union | the recording played for 17.2 seconds (the file is 17.1) |
  | 90 | the Soviet Union | the recording played for 17.2 seconds |
  | 190 | the Soviet Union, which had heard it | the recording did not play |
  | 190 | West Germany, which had not | the recording played for 17.4 seconds |

- **Found and fixed: dollar amounts.** The game reads `$...$` in text as a reference to another
  key, so a text with two dollar signs lost everything between them:
  - Exhibit 9 read "put 240 million in notes".
  - Exhibits 56 and 156 said Apple would buy NeXT "for 50 million of NeXT debt", not
    400 million dollars.
  - 12 texts had two or more dollar signs: exhibits 9, 31, 32, 40, 51, 55, 56, 57 and 59, and
    reports 109, 151 and 156. Texts with a single dollar sign showed correctly (exhibit 8).

  Every amount in the museum's text is now written in words ("400 million dollars"), and test
  17 keeps it so. After the edit, `reload loc` at the console reloaded the text, and exhibits 9
  and 56 were entered again: both read correctly.
- **Found and fixed: a research category with no name.** The research bonus of 81-84, 86, 88 and
  90 showed the raw key `consumer_electronics_tech` in its tooltip. The category had no English
  name anywhere in the mod, so foci elsewhere in the mod that use it showed the same key. One
  line in `localisation/english/research_l_english.yml` names it "Consumer Electronics". After
  `reload loc`, exhibit 90's tooltip read "Consumer Electronics". Test 18 covers the museum's
  categories.
- **Seen, not changed.** 33 of the museum's 117 option texts are wider than the option's text
  box (299 pixels in `cwic_event_poynter_14`) and wrap to two lines. The second line sits on the
  button's lower edge but stays readable; exhibit 90's is an example. Shortening them is a
  matter of wording, left to the authors.

## Native evidence collected on December 1, 2026 (on `mkultra-dev`)

HOI4 1.19.5.0, CWIC alone in the playset; three launches. A one-file overlay kept
outside the repository added a bookmark on 28 December 1983 (the 1980 bookmark with
its date changed), so that an exhibit could be reached in minutes. Music and ambience
were muted for the run, so the only sound the game made came from events.

- **Blocker, not part of this layer: time cannot be run.** On the 1980 bookmark as the
  United States the clock stops at 14:00 on 2 January 1980, 26 hours in. `error.log`
  fills with `AI tried to post an invalid command: deploy_air_wing_command` (1.18
  million lines in about five seconds, until the log reaches its 100 MB limit), and
  from then on the console no longer runs commands. The same happened at 16:00 on
  29 December 1983 on the test start. With the console command `ai` entered before
  that hour ("AI is now OFF") the same start ran 34 days in about a minute with no
  such line. Which country and which air wing was not looked into. Every gate below
  that needs time to pass waits on this, or has to be run with the AI off.
  **(Cause found and fixed later the same day; see the next section.)**
- **Load:** no line in `error.log` names the museum's scripts, sounds, pictures or
  text, or the case-file folders, in any of the three runs.
- **Sound (gate 2):** the game's own output level was read every 20 ms while
  events were fired from the console (the level only; nothing was recorded). An event
  with no cue (`cwic_museum.24`) is audible for 2.1 s, which is the stock sound of the
  event window. With a cue the game was audible for the length of the cue's file:

  | Event | Cue file | Heard |
  | --- | --- | --- |
  | `cwic_museum.52` Windows 95 | 6.74 s | 6.46 s |
  | `cwic_museum.53` Windows 98 | 7.50 s | 7.55 s |
  | `cwic_museum.51` Quadra 840AV | 2.30 s | 2.34 s |
  | `cwic_museum.14` Baldur's Gate | 9.21 s | 9.15 s |
  | `cwic_museum.15` Soul Reaver | 10.00 s | 10.01 s |
  | `cwic_museum.17` Myst | 26.15 s | 25.95 s |
  | `cwic_museum.34` Silent Hill | 30.42 s | 30.22 s |

  The Macintosh cue is 0.67 s, shorter than the stock sound, so its length proves
  nothing; over two firings each, the first 0.7 s of `cwic_museum.50` peaked at 0.77
  against 0.45 for the event with no cue, and the two matched afterwards. A news
  event does not repeat a cue for a player who heard it on the exhibit
  (`cwic_museum.152` after `.52` sounded exactly like a news event with no cue); that
  is the script's intention. A news cue for a player who had not heard it was not
  measured.
- **Arrival on the day (gate 3):** started on 28 December 1983 as the United States
  with the AI off. The save of 1 February 1984 dates the pulse's flag
  `cwic_museum_macintosh_1984` at 01:00 on 1 January and the flags the exhibit sets
  at **03:00 on 23 January**: delivered once, by itself, but a day early. A waiter
  tested "date > the day before", and the engine compares hours, so that was already
  true during the day before. All 54 waiters now test the exhibit's own day (the date
  their pulse block tests with "date <"), and `check_museum.py` holds the two equal.
  (The corrected day was seen in the later runs; see the next section.)
- **World news two days later (gate 3): not established.** The save lists
  `cwic_museum.150` among the events that have fired, and the option's research bonus
  is on the United States. The news did not appear for the United Kingdom, to which
  the tester had switched by console command in the meantime; a switch may drop the
  windows waiting for a country, so this shows nothing either way. Separately,
  `event cwic_museum.160 USA` entered as the United Kingdom did show the Amiga news to
  the United Kingdom, so a museum news event fired for one country reaches a player
  of another. (That held only for an event entered at the console. Sent by the script,
  the reports did not reach other countries; the cause and the fix are in the next
  section.)
- **News pictures, found and fixed:** 23 of the 26 museum news events used the base
  game's news pictures, which are 397 x 153. This mod's news window has a tall slot
  (185 x 460), and there such a picture lies across the first paragraph of the
  report. They now use five section plates of the right shape
  (`interface/CWIC_Museum_news.gfx`, drawn by
  `_tools/assets/museum_news/make_museum_news_art.ps1`); the Amiga news was seen in
  game with its plate and all of its text. A photograph of 185 x 460 saved under a
  plate's file name replaces it. The same four base-game pictures are set on 20
  events outside the museum (`USA_TECH`, `EUR_COMMODORE` and others), which were
  not changed. (Later the same day the plates gave way to photograph cards and the
  20 other events were given pictures of the right shape; see the next section.)
- **Titles, found and fixed:** an exhibit title has one line of 551 pixels; three
  were wider and ran into the first line of the text (`cwic_museum.10`, `.47`, `.64`).
  They are shortened, and `check_museum.py` measures every title in the game's font.
  A news headline may run to two lines across the masthead, as elsewhere in the mod.
- **Seen in their windows:** `cwic_museum.24`, `.50`, `.52`, `.60`, `.64`, `.70` and the
  news events `.152`, `.160`, `.166`: ordinary event and newspaper windows (none is a
  superevent), text complete, option in place.
- **Left as it was found:** the mod list (28 mods), `settings.txt` and the autosave
  were restored and compared byte for byte; nothing was added to the saves folder.

## Native evidence collected on December 1, 2026: the later runs (on `mkultra-dev`)

HOI4 1.19.5.0, CWIC alone in the playset with the same one-file overlay (the start on
28 December 1983, and test events that only the console can fire); the AI was left on
in every run described here.

- **The clock stall: cause found, fixed, seen fixed.** A unit that has
  `carrier_air_wing_size` but no `submarine_carrier_air_wing_size` cannot be put on a
  ship that has `submarine_carrier_size`. The AI offers its reserve carrier aircraft to
  such a ship all the same, the order is refused, and the AI repeats it without end
  (`AI tried to post an invalid command: deploy_air_wing_command`). The ships came with
  commit `3367be5d96` of 9 November 2026 ("Missiles: base ballistic missiles in rocket
  sites; fix SLBM subs and WMD launch cost"), which gave the SLBM-tube modules and
  the missile submarine hulls `submarine_carrier_size`; that commit is also on
  `development-branch`. Two other
  explanations were tried in game first and ruled out (the ballistic missile
  stockpiles; the tube module's equipment type). The fix is one line on each of the six
  carrier-capable units in `common/units/air.txt` (`cv_fighter`, `cv_cas`, `jump_jet`,
  `cas_uav`, `naval_uav`, `naval_helicopter`), as the base game has on its own carrier
  aircraft. With it the 1980 bookmark ran from 1 January to 4 March 1980 and the test
  start from 28 December 1983 to 1 February 1984, AI on, with no such line in
  `error.log`; a third run to 26 January 1984 had none either. **What the fix costs:**
  carrier aircraft can now be based on SLBM-tube submarines as well as SLBMs. The
  author of the missile work should decide whether that stands or the module should
  change; `check_release_hygiene.py` holds the rule meanwhile. The same fix is needed
  on `development-branch`.
- **Arrival on the day (gate 3):** with the corrected waiters, as the United States
  from 28 December 1983, the save dates the flags the Macintosh exhibit sets at
  **02:00 on 24 January 1984**: its own day, one delivery.
- **World reports never reached another country: cause found, fixed, seen fixed.**
  Five test broadcasts were sent by script from an AI country an hour apart while the
  tester played another country. The three without `fire_only_once = yes` appeared
  (`major` alone; with `show_major`; with `show_major` excluding the sender); the two
  with it did not, one of them in exactly the museum's form. So a `major` news event
  with `fire_only_once` is delivered to the country it was fired for and to nobody
  else. The 26 world reports lost the line, and each exhibit now sends its report
  behind a global flag (see Conventions in `Museum_Documentation.md`). Confirmed on the real events: playing
  the Soviet Union, which is not a host, from 28 December 1983, "Apple Unveils the
  Macintosh" (`cwic_museum.150`) was on screen at 08:00 on 26 January 1984, two days
  after the exhibit, once, as a newspaper page with its photograph and all of its text.
- **Newspaper windows:** the exhibits `cwic_museum.4`, `.17`, `.50` and `.80` and the
  report `.150` were seen as newspaper pages with their photograph cards; in each the
  text ends above the option and nothing lies across it.
- **Pictures on other chains:** `cwic_flavorjap.10` and `USA_TECH.106` were seen with
  tall cards in the news window, `EUR_COMMODORE.2` and `USA_TECH.4` with framed
  pictures in the telegram window.
- **Sound:** the Windows 98 report, fired for a player who had not had the exhibit,
  was audible for 7.58 s against a file of 7.50 s, which settles the case left open
  above (a report's cue for a player who has not heard it).
- **Load and play logs:** no line in `error.log` names the museum's scripts, sounds,
  pictures or text in any of these runs.
- **Not established:** the other dated exhibits (only the Macintosh was reached by
  letting time run); the Dragon Quest III week as Japan; Clock Tower arriving by
  itself on 14 September 1995 (it was fired from the console only); the 1949, 1960 and
  1970 bookmarks.
- **Found in other people's files and left alone:** (1) 504 of the mod's 2,927 `major`
  news events also set `fire_only_once = yes`, so by the finding above they reach
  nobody but their sender (`USA_1980s_ForPol` 146, `GDR_1950s_Events` 48,
  `Angolan_Civil_War` 24, `CWIC_Japan_Flavor` 15, among others). (2) About 130 other
  news events show landscape pictures in the tall slot (47 at 397 x 153, 71 at
  210 x 176); for about 620 more the scan could not find the sprite, which may be a
  gap in the scan and was not checked. (3) `common/scripted_triggers/
  CWIC_News_Relevance_Triggers.txt` lines 65 and 73 log "from: Invalid Scope" at the
  start of a game.
- **Left as it was found:** the mod list (28 mods), `settings.txt` and the autosave
  were restored after the last run and compared byte for byte; nothing was added to
  the saves folder.

## Native evidence collected on December 1, 2026: the espionage runs (on `mkultra-dev`, evening)

HOI4 1.19.5.0, CWIC alone in the playset plus, from the second launch, a one-file overlay
kept outside the repository with console-only events that write variables to `game.log`.
Seven launches. The first ended before the menu when the graphics driver removed the
device (`DXGI_ERROR_DRIVER_INTERNAL_ERROR`, nothing to do with the mod; the system
reported one of its three display adapters in an error state), the third stopped when the
session driving it was interrupted, and the other five were clean.

- **Load (gate 1).** There are two bookmarks, 23 May 1949 and 1 January 1980; the 1960 and
  1970 bookmarks this record named do not exist. Both were started as the United States on
  the working tree of that evening (`db73b84c75`, the loop fix below, and the Google
  exhibit another tool was adding to the museum). No line in `error.log` names MKUltra,
  psychotronics, espionage, the case files, Gladio, the interplay or the museum on either.
  One did on the way: the museum's text file had lost its byte-order mark with the Google
  exhibit, the game refused it ("should be in utf-8-bom encoding"), and the mark was put
  back.
- **Also seen:** the Fallout exhibit (`cwic_museum.13`) opens as a newspaper and the game is
  audible for 4.2 s against 2.1 s for an event with no cue.
- **Left as it was found:** the mod list (28 mods) and `settings.txt` were restored and
  compared byte for byte, the autosave was never touched, and nothing was added to the
  saves folder.

## 6 December 2026 expansion

The inventory contains 118 local exhibits and 52 world reports. All 20 museum checks passed, including the date waiters, the host dispatch, the four localisation files and the supplied E1M1 recording.

HOI4 1.19.5 loaded the development mod and a private test overlay. With the USA on 22 December 1997, the fixture invoked the production monthly dispatch. It queued the DOOM waiter. The game recorded delivery on 23 December. The supplied stereo PCM file lasts 22.258 seconds. The isolated game process produced a sustained signal matching the excerpt during delivery, with music, voice and ambience disabled. The 1993 launch page was also opened from the console.

All 14 new exhibits and both world reports were opened individually in a disposable campaign. The three Sadhguru reports displayed under The Hindu masthead. The Dakar local layout was previewed in the US player scope. Its Senegalese masthead and historical date bounds were checked in the script. Console previews exercise the page layout independently of the calendar. Multiplayer audio, French, Japanese and Russian rendering, and a continuous campaign across the full schedule were not tested.
