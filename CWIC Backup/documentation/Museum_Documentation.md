# The Cultural and Technological Museum

Dated newspaper events about computing, video games, film, broadcasting, arts and public life, April 1962 to
July 2003. Each exhibit appears on its historical day as a newspaper page for its host country,
with a photograph, a researched report and a small effect; the larger ones go out two days later
as a world report to every other country.

The museum is integrated on `development-branch`.

## Overview

- **118 exhibits and 52 world reports**, in `events/CWIC_Museum_events.txt` (namespace
  `cwic_museum`).
- **Hosts:** USA, CAN, ENG, WGR, FRA, JAP, FIN, SOV, POL, SWE, CZE, ARG, SEN, PRC and RAJ. A host is added to the
  `on_monthly` hook's list in `common/on_actions/CWIC_Museum_on_actions.txt`; Poland and Sweden
  were added on 2 December 2026 for CD Projekt (204) and Paradox Entertainment (205).
- **Sections of the events file:**

  | Ids | Section |
  | --- | --- |
  | 1-9 | USA and Canada: computing and hardware (ATI, Matrox, Deep Blue, GeForce, Athlon, Google, the 1983 Atari slump and the sale of Atari) |
  | 10-17 | USA and Canada: games and popular culture (WrestleMania IV, DOOM, I Have No Mouth, Fallout, Baldur's Gate, Soul Reaver, Planescape, Myst) |
  | 18-19, 25 | USA: e-commerce and online payments (AuctionWeb / eBay, X.com and Confinity / PayPal merger, eBay acquires PayPal) |
  | 20-24 | UK and Europe: the CPC 464, Nick Land, Virtual Futures, Creatures, George Harrison |
  | 30-39 | Japan: Dragon Quest III, 3DO, PlayStation abroad, Silent Hill, Evangelion, Ghost in the Shell |
  | 40-48 | Engines and mods: Quake, Half-Life, Team Fortress Classic, Counter-Strike, Day of Defeat |
  | 50-59 | Personal computers: the Macintosh, Quadra 840AV, Windows 95 and 98, Steve Jobs's departure and return, System 7, Mac OS 8 and 9 |
  | 60-67 | Home computers, consoles and networks: Amiga, Amstrad and Sinclair, Super Mario Bros., Game Boy, Linux, .mp3, the Btx hack, Another World |
  | 70-73 | Canadian graphics: Matrox and ATI |
  | 80-88 | Japan: Clock Tower, Famicom Disk System, Mega Drive, Super Famicom, Saturn, Gundam Wing, Nintendo 64, Dreamcast, PlayStation |
  | 89-92 | Tetris and Elorg (SOV), the first Love Parade (WGR), Alone in the Dark (FRA) |
  | 93-99, 74-79, 68-69 | Japan: the MSX, Nausicaa, the PC Engine, Street Fighter II, Sailor Moon, Akira, the MiniDisc, PlayStation 2, Spirited Away, Hayabusa, Pokemon Red and Green, the Tamagotchi, the Prius, i-mode and AIBO |
  | 200-208 | More exhibits, from 200: Ape Escape, Metal Gear, Metal Gear 2 and Metal Gear Solid (JAP); the founding of CD Projekt (POL); the founding of Paradox Entertainment (SWE); the first Assembly party, Future Crew's Second Reality and the founding of Remedy (FIN) |
  | 209 | Japan, Ocarina of Time (1998) |
  | 210–215 | Spacewar!, Astro Boy, Ikarie XB 1, Mafalda, the Dakar arts festival and Engelbart’s mouse demonstration |
  | 216–219 | The Shibuya Puck Man test, the ZX Spectrum launch, CCTV’s Spring Festival Gala and Doordarshan’s Hum Log |
  | 220–222 | Sadhguru in India and New York, with the 1994 crossing, the 1999 public opening of the Dhyanalinga and the 2000 peace summit |
  | 223 | id Software releases the Linux DOOM engine source (1997) |

- **No game rule.** The museum is always on. Its whole cost is one monthly check, which leaves
  at once for any country that is not a host.

## How it starts

`common/on_actions/CWIC_Museum_on_actions.txt` runs `cwic_museum_monthly_pulse`
(`common/scripted_effects/CWIC_Museum_effects.txt`) on the first of each month. It runs only
for the hosts, and only between 1 April 1962 and 31 July 2003.

The pulse holds one block per exhibit, with a limited window around its day. Exhibits 210–223 use their calendar month:

- **Before the day:** the block sets its flag (`cwic_museum_<slug>_<year>`) and starts the
  exhibit's hidden waiter (`cwic_museum.1NNN`, the exhibit id plus 1000). The waiter checks the
  date every day and sends the exhibit on its day.
- **After the day (a later start):** the block sends the exhibit straight away.
- **Once the window has passed:** nothing happens, so a late bookmark never replays an old
  exhibit.

## Conventions

- **Ids:** exhibit N; world report N + 100; waiter N + 1000.
- **Newspaper window only.** Every exhibit is a `news_event` for its host alone (not `major`)
  and carries the effects. No exhibit uses the telegram or superevent window.
- **World reports.** A report is a `major` news event, shown to everyone who did not see the
  exhibit, and carries no effect.
  - It must **not** set `fire_only_once`: shown in game, a major news event with it reaches
    only the country it was fired for.
  - Each exhibit sends its report behind the global flag `cwic_museum_news_<id>_sent`, so it
    goes out once however many hosts receive the exhibit.
- **Dates.** A waiter tests `date > the exhibit's own day`, the same date its pulse block tests
  with `date <`. The engine compares hours, so testing the day before delivers a day early
  (seen in game).
- **Text.**
  - The newspaper column holds 23 lines of 365 pixels in `cwic_event_poynter_14`, about 110 to
    135 words.
  - Exhibits are written as a news report of that day, world reports as an agency report.
    Nothing is known after the day: no sales reached later, no reputations, no successors.
  - Every fact comes from a source that was read. The sources are listed in a `# Sources:`
    comment above the event, and quotation marks go only round words quoted verbatim.
  - Plain ASCII apart from `§` and `£`. `localisation/english/CWIC_Museum_l_english.yml` keeps
    its UTF-8 BOM and CRLF; the game refuses the file without the BOM.
  - Amounts are written in words: "400 million dollars", never a dollar sign. The game reads
    `$...$` as a reference to another key, so a text with two dollar signs loses everything
    between them (seen in game on 2 December 2026).
- **Headlines.** Every `news_event` title MUST begin with `[GetNewspaperHeader]` (defined in
  `common/scripted_localisation/EAW_newspaper_headers.txt`), which inserts the country's newspaper
  masthead graphic plus newlines so the headline itself renders in the full-width 590-pixel strip
  below the masthead boxes (`cwic_event_poynter_20`, kept within 560 pixels for margin).
- **Alternate-history PC branching.** In January 1984, `cwic_resolve_pc_timeline` (invoked from
  `IC_scripted_effects.txt` and `CWIC_Museum_on_actions.txt`) evaluates US and Soviet hardware
  tech (`hardware_XI` checked before `hardware_IX`) to lock one of the four `usa_flavor.5`--`8`
  timelines. On the three non-historical paths (`cwic_pc_timeline_apple_leap`,
  `cwic_pc_timeline_soviet_surge`, `cwic_pc_timeline_macrosoft`), historical exhibits 50--59 and
  `USA_TECH.8`--`9` step aside for the matching alternate-history exhibits in
  `events/CWIC_Tech_Alt_History_events.txt` (`cwic_tech_alt`).
- **Pictures.** Each picture is 185 x 460, the tall slot of this mod's news window: a
  photograph with caption and credit over a column of unreadable type.
  - Files are `gfx/event_pictures/cwic_news_<slug>.png`, with sprites in
    `interface/CWIC_Museum_news.gfx`.
  - They are made by `_tools/assets/museum_news/make_photo_cards.ps1` from the list in
    `_tools/assets/museum_news/pictures.tsv`.
  - Credits and licences are in `CWIC Backup/documentation/Museum_Picture_Credits.md`.
  - The base game's news pictures (397 x 153) lie across the first paragraph, so they are not
    used.
- **Effects.**
  - Every exhibit gives a little political power, and most give a one-use research bonus.
  - Since 2 December 2026, at the lead's instruction, every new exhibit also has an economic
    effect: 8, 9, 54-59 and 81-92. The exceptions are Tetris (89), which keeps a research
    bonus, and the Love Parade (91), which gives stability.
  - A product launch builds an office park, with an extra building slot, in the maker's home
    state; another core state gets it if that one is not owned and controlled. The home states
    are San Francisco Bay (378) for Apple and Atari, Keihanshin (1608) for Nintendo, the Tokyo
    Metropolitan Area (282) for Sega and Sony, Moskva (219) for Elorg and Rhone-Alpes (32) for
    Infogrames.
  - A slump or a recovery is a timed spirit in `common/ideas/CWIC_Museum_ideas.txt`.
  - World reports give nothing.
- **Sound.**
  - Cues are 44.1 kHz 16-bit stereo PCM in `sound/events/`, defined in
    `sound/cwic_museum_sounds.asset`, `cwic_startup_sounds.asset` and `cwic_windows_95.asset`.
  - An exhibit plays its cue and sets `cwic_heard_<cue>`, the cue's name without its `cwic_`
    prefix (`cwic_tetris_cue` sets `cwic_heard_tetris_cue`). The world report plays the same cue
    only to players who have not heard it.
  - The December 1993 DOOM exhibit and its world report share the supplied 22.26-second E1M1 cue. The US hears it again for the separate December 1997 source release. The Sadhguru pages have no recorded cue yet.
  - The George Harrison events are silent by design.
  - The museum radio station has three tracks (`music/cwic_museum_music.asset`,
    `cwic_museum_songs.txt`, `interface/music_station_cwic_museum.*`).

## Files

| Path | What |
| --- | --- |
| `events/CWIC_Museum_events.txt` | waiters, exhibits, world reports, with `# Sources:` comments |
| `common/scripted_effects/CWIC_Museum_effects.txt` | the monthly pulse, one block per exhibit |
| `common/on_actions/CWIC_Museum_on_actions.txt` | the monthly hook |
| `common/ideas/CWIC_Museum_ideas.txt` | the timed spirits |
| `localisation/english/CWIC_Museum_l_english.yml` | all text (UTF-8 BOM, CRLF) |
| `interface/CWIC_Museum_news.gfx`, `interface/CWIC_news_pictures.gfx`, `interface/CWIC_windows_95.gfx` | picture sprites |
| `gfx/event_pictures/cwic_news_*.png`, `cwic_report_*.png`, `news_event_windows_95.png`, `report_event_windows_95.png` | pictures |
| `sound/cwic_museum_sounds.asset`, `sound/cwic_startup_sounds.asset`, `sound/cwic_windows_95.asset`, `sound/events/cwic_*.wav` | event cues |
| `music/cwic_museum_music.asset`, `music/cwic_museum_songs.txt`, `music/cwic_*.ogg`, `interface/music_station_cwic_museum.*`, `gfx/interface/topbar/musicplayer/cwic_museum_radio_album_art.png` | the radio station |

The museum also changed six existing chains:

- **Pictures.** `events/CWIC_1990s_Flavor.txt`, `CWIC_France_Flavor.txt`,
  `CWIC_Japan_Flavor.txt`, `CWIC_Media_Flavor.txt`, `Europe_Commodore_Events.txt` and
  `USA_Silicon_Valley_Events.txt`: 20 events that showed the base game's landscape pictures now
  show cards of the right shape. Only their `picture =` lines changed.
- **The Windows 95 event.** `USA_TECH.10` (Windows 95) and its report `USA_TECH.110` left the
  Silicon Valley chain for exhibits 52 and 152, with their effects. Its dispatch left
  `common/scripted_effects/CWIC_Tech_Revolution_effects.txt` and its text left
  `CWIC_Silicon_Valley_Commodore_l_english.yml`.

## Adding an exhibit

1. **Choose an id** in a free slot of the right section, and confirm the day from a source of
   the time.
2. **Add the waiter, the exhibit and, if it mattered abroad, the world report** to the events
   file, copying an existing exhibit:
   - the exhibit's flag is `cwic_museum_seen_<slug>_<year>`;
   - the report is sent behind its `cwic_museum_news_<id>_sent` flag, two days later.
3. **Add the pulse block** for the host and the window to `CWIC_Museum_effects.txt`. If the
   day falls outside the hook's span, widen the dates in `CWIC_Museum_on_actions.txt`.
4. **Write the text.**
   - Researched and sourced, at most 23 lines, headline at most 332 pixels.
   - Put a `# Sources:` comment above the exhibit and above its report.
5. **Make the picture card** with `make_photo_cards.ps1`, add its sprite, its manifest row and
   its credit.
6. **Give it an effect.** A product gets an office park in the maker's home state; a cultural
   wave or a slump gets a timed spirit.
7. **Update the test lists** (`EXPECTED_EXHIBITS`, `EXPECTED_NEWS` in `check_museum.py`),
   rebuild the bibliography, and run the test.

## Tests

```powershell
python -I -B _tools/intelligence/check_museum.py      # 18 tests
python -I -B _tools/intelligence/sources_index.py     # rebuilds CWIC Backup/documentation/Bibliography.md
```

`check_museum.py` checks:

- encoding and syntax;
- that every exhibit has one waiter and the reports go out once;
- that sprites exist and every picture has the news window's shape;
- text completeness, colour codes and uniqueness;
- effects, including the Dragon Quest III week;
- audio and the radio station, including George Harrison's silence;
- unique names across the mod;
- that every headline begins with `[GetNewspaperHeader]` and fits cleanly in the headline strip;
- waiter and pulse dates;
- that every text fits its column;
- the four computer exhibits' startup sounds;
- a `# Sources:` comment on every shown event;
- that no event uses the replaced landscape pictures;
- that the bibliography is current;
- that shown text is ASCII and has no literal dollar sign;
- that every research bonus category has an English name.

The headline and text measurements read the game's fonts through
`_tools/gui_preview/guirender.py`. They skip when the game is not installed at the path in
`_tools/intelligence/pdx_parse.py`.

What has been checked and what is still open, with the dated record of the game runs:
`_tools/intelligence/MUSEUM_ACCEPTANCE.md`. What to do in the game:
`CWIC Backup/documentation/Museum_Playtest_Script.md`.

## Seen in the game

Seen in HOI4 1.19.5.0 on 1 December 2026, while the museum was part of `mkultra-dev`:

- **Arrival.** The Macintosh arrived for the United States on its day (02:00 on 24 January
  1984) and its report reached a non-host two days later, once.
- **Windows.** Exhibits 4, 13, 17, 50 and 80 and report 150 showed as newspaper pages, with
  their photographs and all of their text.
- **Sound.** Eight cues were audible for the length of their files, measured from the game's
  output level. A report's cue played for a player who had not heard it.
- **Fallout.** The Fallout cue was heard on exhibit 13.
- **Other chains.** Pictures from the other chains were seen in their windows.
- **Load.** No line in `error.log` named the museum on either bookmark.

The headline rule was found in game: before it, Clock Tower's headline ran over both
masthead boxes.

Seen in HOI4 1.19.5.0 on 2 December 2026, on this branch (1980 bookmark, at the console):

- **The later exhibits.** Exhibits 8, 9, 54-59 and 81-92 and their reports showed as newspaper
  pages, with their effects: the office parks in their states, the timed spirits, and the
  fallback state for a host without Moskva.
- **The Tetris recording.** It played on 89 and 90, and on 190 only for a player who had not
  heard it.
- **Found and fixed.** Dollar amounts lost text between two dollar signs, hence the rule
  under Text. The research category `consumer_electronics_tech` had no name, so its raw key
  showed in tooltips; it is now named in `localisation/english/research_l_english.yml`.
- **Load.** No line in `error.log` named the museum.

The details are in the acceptance record.

## Not yet established

- **The 1949 bookmark on this branch.** It has been loaded only while the museum was on
  `mkultra-dev`.
- **The crash chime on 54.** Not yet measured: the game's music was playing during the run.
- **Long options.** 33 of the 117 option texts wrap to a second line that sits on the button's
  lower edge (exhibit 90's, for example). They are readable; shortening them is a matter of
  wording.
- **Other arrivals unseen.** No other exhibit has been seen arriving by itself; console tests
  do not show whether a report reaches other countries, only a player of a non-host can.
- **The clock stall.** `development-branch` stopped the clock about a day into every game: an AI
  order for carrier aircraft repeated without end, from commit `3367be5d96`. The fix, one line
  on six units in `common/units/air.txt`, reached `development-branch` on 2 December 2026
  (`f9749b3c99`); this branch gets it when `development-branch` is merged in. Not yet seen in
  the game on `development-branch`.

## Merging

- **History.** This branch was merged into `development-branch` on 2 December 2026
  (`188fec7a4e`). The merge was reverted that evening at a team member's request
  (`f929cb006b`), and re-added later the same evening once the team approved: `04dc24546d`
  reverts the revert, and `0ccf497c6e` merges this branch at `2540c58e4f` (exhibits 93-99 and
  74-76). The museum is on `development-branch`.
- **From now on** this branch merges into `development-branch` normally, and
  `development-branch` can be merged into it.
- **`mkultra-dev` afterwards:** one conflict, in `CWIC Backup/documentation/Bibliography.md`,
  which both branches build from their own events. Take either side, run
  `python -I -B _tools/intelligence/sources_index.py`, and commit the result.

## Known gaps and decisions for the releaser

- **Pictures that are not free (decided 2 December 2026).** 18 pictures are covers, posters
  and screenshots under copyright (Museum_Picture_Credits.md). They are approved for the mod.
  3 more are drawn by the mod itself.
- **Recordings (decided 2 December 2026).** The event recordings are short clips, and the team
  treats them as fair use. Among them are excerpts of commercial game music, added on
  2 December 2026: the Tetris theme (89, 90, 190); music from Metal Gear (201); "Theme of Solid
  Snake" from Metal Gear 2 (202); and Metal Gear Solid's closing song, "The Best Is Yet to
  Come" (203, 303).
- **Weak sources.** These rest on a weaker source:
  - the Atari dump (8): later accounts of the 1983 reports;
  - the Mega Drive's price (82): a 2015 trade article;
  - the Saturn sell-out (84): one eyewitness, so the text says "reported".
- **Unconfirmed dates.** Days the research could not confirm are kept as scheduling choices,
  and their texts are worded to hold: the CPC 464, The Thirst for Annihilation, Creatures,
  GeForce 256, the 1 GHz Athlon, Another World, the Matrox G200, the two Day of Defeat
  exhibits, Planescape, Myst and Alone in the Dark. Metal Gear (201) arrives on 13 July 1987,
  the day in Konami's own record of 2012; Konami's page in the magazines of 8 July 1987 had
  announced 10 July, so its text says only "this month". CD Projekt (204) arrives on 31 May
  1994: the firm's own report of 2010 gives May 1994 and no day, and Gambler's May issue already
  names it, so its text says "this spring".
- **Headlines across the mod.** All Museum news titles (across English, French, Japanese, and
  Russian) and the Silicon Valley / Commodore news titles now begin with `[GetNewspaperHeader]` so
  every country's masthead prints above the headline in `EventWindow_News`.
