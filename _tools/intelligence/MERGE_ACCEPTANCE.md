# Intelligence merge implementation and acceptance

The source fixes and release-prep work for MKUltra, Warsaw Pact / Soviet Psychotronics,
LaR Cold War operations, Core Espionage, Operation Gladio, and Stage 9a/9b Black Ops
projects are implemented. **Native HOI4 acceptance on the final head remains required
before merging `mkultra-dev` into `development-branch`.**

## Implemented behavior

- **Branch & asset hygiene:** Removed the 812 files accidentally resurrected by
  `9afe0eae25`, relocated `_tools/intelligence/*` to repo root, removed dead test/joke
  sprites in `interface/_espionage_portraits.gfx`, declared `GFX_idea_USA_MKUltra` in
  `interface/USA_MKUltra.gfx`, fixed `.dds` -> `.tga` portrait paths, and repointed
  missing `CIA_ALBANIA_*.png` sprite entries to valid covert-ops textures (0 missing
  textures in feature `.gfx` files).
- **USA MKUltra:**
  - Versioned MKNAOMI/MKOFTEN migration restores archive and cancellation states
    without replaying costs or rewards.
  - 1970 MKNAOMI EO forecloses uncommissioned `state = 1` -> `10` silently without
    firing `cwic_mkultra.365`; `_comply`/`_conceal` preserve terminal states `8/9/10`,
    free review slots and missions, and guard `cache_retained`.
  - Restricted Artichoke finding application to active charter (`stage = 3`), replaced
    `always = no` Grill Flame timeout/cancel stubs with skeptical resolution, and fixed
    focus tooltips, archive default flags, AI second-slot/two-study triggers, mission
    reconcile, GUI dirty flags, and records-room / case-file presentation.
- **SOV & WP Psychotronics:**
  - Removed global `fire_only_once = yes` from multi-country events
    (`cwic_wp_directorate.23`, `cwic_wp_psych.21`) and added per-country archive notice
    guards.
  - Fixed `GetWPPsychSelectedStage` Active/Review branches (`stage = 2/3`), Card 1
    precedence, Card 9 cancelled state, Project X GUI reconcile/dirty flags,
    `original_tag = SOV` follow-up guards, member mission `cancel_trigger`, and loc
    formatting/color tags.
- **LaR Operations & Interplay:**
  - Added `remove_operation_token` across all 13 `outcome_extra_execute` blocks in
    `CWIC_cold_war_operations.txt`, wired `CWIC_interplay_defector_exfiltrated = yes` on
    `operation_exfiltrate_defector`, expanded `operation_sponsor_coup` to all 19 CWIC
    ideologies, removed nonexistent `has_tech = nuclear_reactor`, added self-target
    guards, and fixed typo'd operation sprites.
- **Core Espionage & UI:**
  - Economy & math: Catalogue costs remain in millions (`$1M-$125M`) and convert to
    billions (`× 0.001`) in `CWIC_espionage_calculate_selected_operation` (`$M` / `$B`
    display); Mission Type 5 casualty typo fixed (`0.05/0.08`); black-market cost boost (read at close-out, but its flag `CWIC_esp_black_market_boost` is set nowhere yet, so the discount never applies)
    and smoothed counter-intelligence curve wired; agency maintenance synced.
  - Multi-slot, MIA queues & Abort: Idempotent Slots 1–3 reconcile preserves Slots 2/3;
    per-seat MIA FIFO queues (`CWIC_esp_mia_q_page_1..5`, `CWIC_espionage_advance_mia_queue`)
    prevent overwriting captures across squads; Slot 1–3 Abort Operation decisions added;
    unwired `embeded_ongoing_tab` hidden; `wia_recovery_effect` and Gladio startup gated
    by `CWIC_espionage_enabled_trigger`.
  - Recruitment, names & UI: Fixed Replacement Agent re-use and KIA/WIA/MIA/XP reset on
    all 5 seats; added 40 Polish first/surnames (`POL.id`) + universal fallback; fixed
    loyalty tier scale; wired `urban_surveillance_density`, `insurgency_resilience`,
    differentiated Synergy 35, and opened Western Synergies 41–45; fixed estimate
    overlap, agency logos (`GetBlackOpsAgencyLogo`), and all tooltips (0 `MY_TOOLTIP2`).
- **Operation Gladio (`1000`, tokens `351–3518`):**
  - Added `LUX.id` at index 9 of `GLADIO_MEMBER` aligning all 15 nations and startup
    arrays; added `CWIC_espionage_resolve_gladio_index`, blackmail & coup preparation
    odds bonuses, ROOT-scope array clamping, `353` stay-behind activation, `3515/3516`
    non-softlock fixes, and activated Coup `3518` (`run_gladio_coup_script_effect` for
    ITA Piano Solo / Golpe Borghese + generic European pro-Western coups).
- **Black Ops Campaigns — Stage 9a & Stage 9b (52 project tokens):**
  - Stage 9a polish (`1` Bay of Pigs `100–116`, `500` UIA `500–506`): concurrent-launch
    guards, BoP recount/aircraft fixes, Phase 1–3 titles/pictures, and campaign-completion
    removal from `black_ops_project_list`.
  - Stage 9b Baltics (`501`, tokens `510–516`): re-enabled on SOV startup with full
    7-operation chain, progressive unlocks, completion cleanup, and English loc.
  - Stage 9b CIA Tibet (`20000`, tokens `20000–20009`) & Operation Valuable (`20050`,
    tokens `20050–20054, 20056–20061`): fixed misplaced news sprites/titles, wired full
    builders/outcomes/progressive prerequisites (including `20056`/`20057` mutual
    exclusion), filled all empty reward entries, fixed `"PLA"` typos, and enabled
    campaign description panels.
- **Windows 95 Release Event:**
  - Wired `cwic_museum.52` (August 24, 1995) and global `cwic_museum.152` (`CWIC_news_world`)
    with custom Windows 95 startup chime (`sound/cwic_windows_95.asset` ->
    `sound/events/cwic_windows_95_startup.wav`) and bespoke event artwork
    (`interface/CWIC_windows_95.gfx`).

## Added on November 30, 2026

Release target: MKUltra, psychotronics and the espionage system are slated for CWIC 0.5.

- **Event text and sources:** all 107 descriptions of the six event groups (MKUltra
  core, projects and consequences; Warsaw Pact national files; the Soviet file and the
  Directorate; the East-West interplay) were rewritten from sources read for the
  purpose, 130 to 178 words each. Every described event of the research layers now
  carries a `# Sources:` comment (134 events); invented events say so.
  `CWIC Backup/documentation/Bibliography.md` indexes them and is
  rebuilt with `_tools/intelligence/sources_index.py`.
- **Events that could fire before the thing they describe** now wait for it:
  `cwic_mkultra.300` (26 July 1963), `.330` (15 July 1977), `.366` (18 September 1975,
  through the hidden relay `cwic_mkultra.3660`), `.400` (9 June 1983), `.440/.441`
  (29 September 1995), `.800` (1 October 1994); `cwic_wp_psych.7` (21 July 1981);
  `cwic_sov_psych.5` (October 1973), `.8` (15 October 1989), `.9` (1 May to 4 July
  1991), `.10` (16 July 1994); `cwic_interplay.50` (11 June 1977) and `.51` (a week
  later). Titles, option labels and case-file lines the sources contradict were
  corrected (the Statler's tenth floor, the Retired Records Center find, MKSEARCH
  named two years early, SUN STREAK already under DIA, and others).
- **Lasting consequences:** 15 American options now give an existing timed spirit
  (Under Inquiry, A House Put in Order, field results); 12 Warsaw Pact options give
  one of five new timed spirits or change Moscow's opinion of the member
  (`WP_Psychotronics_consequence_*`). None changes a Research Record.
- **Operative names:** rolls that printed no name are fixed. Azeri, Belarusian and
  Soviet Jewish lists had gaps or a repeated index; Kalmyk and Mordvin rolls used a
  size that was never set; the Aymara block rolled the portrait twice and no surname;
  the Venda and Pedi lists were misnamed; Tutsi and Sardinian surname sizes were
  missing; four Bengali Hindu name keys were in the wrong case.
- **Espionage fixes:** `fbk_target` is a state flag and is now read as one (the Forest
  Brothers join the list of active insurgencies); a service granted by a focus gives
  only the vanilla agency when the espionage rule is off; each squad's history is
  capped at 25 entries (`CWIC_espionage_trim_squad_history`); tooltips and phase texts
  that printed a raw name now print the technology or a plain sentence; the unloaded
  `localisation/english/Espionage Prompt.txt` is removed.
- **Macintosh, Quadra and Windows 98:** `cwic_museum.50` (24 January 1984, the original
  Macintosh's startup sound), `cwic_museum.51` (the Macintosh Quadra 840AV, 29 July 1993,
  with that machine's chime) and `cwic_museum.53` (25 June 1998), news events
  `cwic_museum.150`, `.151` and `.153`, and hidden relays `cwic_museum.1050-1053` that make all four
  computer events land on their day.
- **Espionage debug events:** `events/CWIC_Espionage_debug_events.txt` (namespace
  `cwic_esp_debug`, console only): end the slot-one operation as a success, a failure
  or a detected failure through the mission's own close-out; funds; and for each
  project a pair of events that lists it and marks every step before its finale done.
  Written from the code; not yet run in the game.

## The Cultural and Technological Museum (added December 1, 2026)

Design: `CWIC Museum Design.docx` (the author's document; not in the repository).

- **What it is:** 55 dated exhibits, 1984 to 2003, each a newspaper page for its host on
  the historical day and, for 26 of them, a world report two days later for every other
  country (`events/CWIC_Museum_events.txt`, namespace `cwic_museum`: exhibits 1-80,
  reports 100 higher, hidden daily waiters 1000 higher). Hosts: USA, CAN, ENG, WGR, FRA,
  JAP, FIN. One monthly pulse (`cwic_museum_monthly_pulse`) dispatches them inside
  two-month windows, so late bookmarks never replay a past exhibit.
- **Window (changed later on December 1, on the lead's instruction):** every exhibit is
  a `news_event` for its host alone, so it opens in the newspaper window and never in the
  telegram window; its effects are unchanged. The only country events left in the file
  are the hidden waiters. A world report is a `major` news event **without**
  `fire_only_once` (see the native evidence: with it, a broadcast reaches nobody but its
  sender); each exhibit sends its report behind the global flag
  `cwic_museum_news_<id>_sent`, so it goes out once however many hosts receive the
  exhibit.
- **Moved in:** the Macintosh, the Quadra 840AV, Windows 95 and Windows 98 left the
  Silicon Valley chain and are exhibits 50-53 with their effects and sounds unchanged.
  They are ordinary news events; none uses the superevent window.
- **Added:** exhibits 60-67 (the Amiga 1000 in New York, Amstrad buying Sinclair, Super
  Mario Bros., the Game Boy, Torvalds's announcement from Helsinki, the .mp3 extension,
  the Chaos Computer Club's Btx hack, Another World), 70-73 (Matrox G100/G200 and G400,
  ATI's Toronto listing and RAGE 128) and 80 (Clock Tower on the Super Famicom,
  14 September 1995, Japan only, no world report). Each gives a one-use research bonus
  and a little political power; world reports give nothing.
- **Research:** every one of the 81 shown texts was researched and rewritten (world
  reports in news-agency style) and carries a `# Sources:` comment. Titles and option
  lines that claimed what nobody could know on the day were replaced. Every text fits
  the 23 lines of the newspaper column; `check_museum.py` measures each one in the
  game's font.
- **Pictures:** every exhibit and report shows a photograph card of 185 x 460, the slot
  of this mod's news window (`gfx/event_pictures/cwic_news_*.png`, sprites in
  `interface/CWIC_Museum_news.gfx`), made by
  `_tools/assets/museum_news/make_photo_cards.ps1` from the list
  `_tools/assets/museum_news/pictures.tsv`. Sources, authors and licences are in
  `CWIC Backup/documentation/Museum_Picture_Credits.md`: 57 freely licensed pictures and
  17 covers, posters and screenshots that are **not** free, listed there for whoever
  releases the mod to decide on. The Windows 95 picture was in the repository before
  this work and its source is not recorded.
- **Dates:** the Matrox DigiSuite exhibit moved from 15 April to 5 August 1996, the
  earliest showing a primary source confirms, and Virtual Futures from 14 to 6 May 1994,
  the opening day the organisers give (the exhibit is now the conference, since Nick Land's
  talk there could not be confirmed). Days the research could not confirm, kept
  as scheduling choices and worded so the text holds: the Amstrad CPC 464 (June 1984),
  The Thirst for Annihilation (1992), Creatures (November
  1996), NVIDIA's GeForce 256 (11 October 1999), the 1 GHz Athlon (6 March 2000), Another
  World (November 1991), the Matrox G200 (one source), the Day of Defeat beta, Day of
  Defeat at retail (sources found give 6 May 2003; the design document gives 8 May),
  Planescape: Torment (an Interplay release of 10 December 1999 is cited against the
  12th) and Myst (one newspaper is cited for 30 September 1993 against the 24th).
- **Audio:** nine event cues (`sound/cwic_museum_sounds.asset`, `cwic_startup_sounds.asset`,
  `cwic_windows_95.asset`) are 44.1 kHz 16-bit stereo PCM, and three radio tracks are Ogg
  Vorbis; every cue an exhibit plays is defined and has its file. The George Harrison
  events are silent by design. Eight cues were measured in the game on December 1 (see
  the native evidence below). The ninth, `cwic_fallout_intro_cue` (the first two lines of
  Fallout's opening narration, 3.3 s, supplied by the lead that evening and converted from
  a 24 kHz mono MP3 with a fixed gain of 5.1 dB), plays on `cwic_museum.13` and has not
  been heard in the game yet. The redistribution status of the recordings is not
  documented in the repository.
- **Bibliography:** `CWIC Backup/documentation/Bibliography.md` is rebuilt from the
  `# Sources:` comments by `_tools/intelligence/sources_index.py`; the release test fails
  when it is out of date.
- **Tests:** `python -I -B _tools/intelligence/check_museum.py` (11 tests: encoding,
  the exhibit, waiter and report inventory with the once-only guard on every report,
  sprites, text, effects and the Dragon Quest III week, audio, unique names, the shape
  of news pictures, titles that fit their line, waiters that hold until the day itself,
  texts that fit the column).
- **Classic Mac OS and Steve Jobs (added on the evening of December 1):** exhibits 54-59
  for the United States, with world reports 154 and 156. Jobs resigns as Apple's chairman
  (17 September 1985; plays the Macintosh Quadra AV crash chime the lead supplied,
  `cwic_mac_crash_cue`, 1.27 s), System 7 (13 May 1991), Apple agrees to buy NeXT and Jobs
  returns (20 December 1996), Mac OS 8 (26 July 1997), Jobs named interim chief executive
  (16 September 1997) and Mac OS 9 (23 October 1999). The days were confirmed from Apple's
  releases and filings of the time (8-K exhibits on sec.gov) and from TIME and TidBITS; each
  event carries its `# Sources:` comment. Pictures: the 1984 Bernard Gotfryd portrait of Jobs
  (public domain), a Macintosh SE/30, a NeXTcube, a Power Macintosh 9600 and an iMac, all
  freely licensed. Not yet seen in the game.
- **Japan, Atari and economic effects (added December 2):** exhibits for Japan, the
  Famicom Disk System (81), the Mega Drive (82), the Super Famicom (83, report 183), the
  Sega Saturn (84, report 184), Gundam Wing on TV Asahi (85), the Nintendo 64 (86, report
  186), the Dreamcast (87, report 187) and the PlayStation (88, report 188); and for the
  United States, Atari's dumped unsold stock in Alamogordo (8, the home video game slump of
  1983) and Warner's sale of Atari to Jack Tramiel (9, report 109). The museum's monthly
  hook now starts in September 1983 for the Atari exhibit. At the lead's instruction every
  exhibit added on December 1 and 2 has an economic effect: products build an office park
  with an extra building slot in the maker's home state (San Francisco Bay for Apple and
  Atari, Keihanshin for Nintendo, the Tokyo Metropolitan Area for Sega and Sony), and four
  new one-year (Apple 1985: half-year) spirits carry the slumps and recoveries
  (`USA_video_game_slump_1983`, `USA_apple_turmoil_1985`, `USA_apple_turnaround_1997`,
  `JAP_gundam_wing_on_air`, in `common/ideas/CWIC_Museum_ideas.txt`). Pictures: Evan-Amos's
  console photographs (public domain, the Dreamcast and 800XL CC BY-SA 3.0) and TV Asahi's
  Gundam Wing poster (not free, listed). Not yet seen in the game.
- **Eastern Bloc and Europe (added December 2, later):** the USSR becomes a host. Tetris on
  the Elektronika 60 (89, 6 June 1984; no world report, since nobody outside Moscow knew)
  and Elorg signing the Tetris console rights to Nintendo in Moscow (90, 22 March 1989,
  report 190; office park in Moskva). West Germany gets the first Love Parade on the
  Kurfuerstendamm (91, 1 July 1989; stability, no report) and France gets Alone in the Dark
  (92, September 1992, the day a scheduling choice; office park in Rhone-Alpes). Every text
  carries a `# Sources:` block. Pictures: three cards drawn by script as placeholders
  (listed in the credits under "Drawn for the mod"); 90 and 190 reuse the Game Boy card.
  `check_museum.py` passes. Not yet seen in the game.
- **Headlines (December 1, evening):** the news window centres its headline on a 590 pixel
  line, but the masthead art has a box at each end, and a centred headline wider than 344
  pixels runs over them (measured from `gfx/interface/event_news_bg.dds`; seen in game on
  Clock Tower). 59 of the 91 museum headlines did; they were shortened to at most 332 pixels
  in `cwic_event_poynter_20`, and `check_museum.py` (test 09) now holds exhibits and world
  reports to that. Across the mod about 2,700 of 3,500 news headlines run over the same
  boxes; fixing those would mean changing the shared `interface/eventwindow.gui` (a
  narrower title box that wraps to two lines between the boxes), which is the lead's call.
- **Other chains:** 20 events outside the museum that showed the base game's landscape
  news pictures (in `CWIC_1990s_Flavor`, `CWIC_France_Flavor`, `CWIC_Japan_Flavor`,
  `CWIC_Media_Flavor`, `Europe_Commodore_Events` and `USA_Silicon_Valley_Events`) now
  show photograph cards of the right shape (`interface/CWIC_news_pictures.gfx`); only
  their `picture =` lines changed.

## Close-out of the MKUltra and espionage work (December 1, 2026, evening)

Static work only; none of it has been run in the game.

- **Career ties into espionage, as the careers design approved them.** The numbers the
  MKUltra careers layer keeps were read by nothing. Now: `CWIC_esp_people_tss` (0.02 with
  Gottlieb at TSS, 0.03 at TSD) joins the success pool of assassination-family operations
  (mission type 7, inside the pool's clamp of 0.30); `CWIC_esp_people_ci` (0.03 while
  Helms holds a post) is added to the counter-intelligence penalty of whoever operates
  against the United States; `USA_mkultra_castro_devices_issued` adds 5% to the Bay of
  Pigs landing (token 116). All three are 0 or absent for every other country.
- **Shown text is ASCII.** Twelve curly apostrophes and seventeen accented letters in the
  Tibet and Valuable phase texts are replaced (90 and 40 of the mod's 170 fonts lack
  them); the en and em dashes listed earlier were already gone.
- **Comments and documents brought in line with the code:** the money comment in
  `IC_Espionage_effects.txt` (prices are in millions, converted at calculation), the
  careers event range, the project token count (52), and the known-gaps lists of the
  three system documents (entries the code had already fixed are removed; the read of
  the old `_cancelled` flags is explained as the save migration it is).
- **The four projects were audited against the approved design** (the Gladio coup, the
  Forest Brothers, Tibet, Valuable). None can get stuck. Defects found and fixed: the
  Italian coup leader being overwritten by a later leader selection elsewhere; operations
  run at home (Forest Brothers, UIA) counting the sponsor's own service as the opposing
  counter-intelligence and giving it an opinion modifier and an alert against itself;
  the Tibet project targeting Tibet when the People's Republic is gone; a finished row
  keeping its in-progress mark; eight rows that stayed launchable when they should not;
  seven wrong bulletin texts, two of them reading "PLACEHOLDER IGNORE". Two defects are
  recorded and not fixed (a queued bulletin can name the wrong target; a branch of the
  Valuable finale cannot run), and the differences from the approved tables are listed
  for the espionage author, all in `Black_Operations_Documentation.md`.
- **Left as they are, on purpose:**
  - *`dirty` on the espionage windows.* 26 of the 28 scripted GUIs redraw every tick. The
    game's own documentation says a window with `dirty` is updated only when its variable
    changes, so anything that changes outside a click (an operation's progress and
    close-out, money, casualties) would stay stale until the next click unless every such
    path bumps the variable. That cannot be proved without playing every window, and the
    saving only matters while the window is open. Not done; revisit with a profile.
  - *The black-market cost boost* and the other squad statistics the operation
    calculation resets but never reads (see `Black_Operations_Documentation.md`): a
    balance decision for the espionage author.
  - *The allied events 710, 712, 714 and `cwic_tripartite.1`/`.2`:* their text waits on
    the Cooper opinion (1986), which would not open and has to be supplied by hand.

## Source regression checks

Run from the repository root:

```powershell
python "_tools/intelligence/check_merge.py"
python -I "_tools/intelligence/check_projects.py"
python "_tools/test_espionage_recruitment.py"
python "_tools/intelligence/check_release_hygiene.py"
git diff --check $(git merge-base origin/development-branch HEAD)
```

The automated suites validate effect/trigger ASTs for MKNAOMI migration & 1970 EO
guards, operation preview/launch/closeout/abort/reconcile/MIA FIFO queues, all 156
mission-family/risk bounds, recruitment & Polish/fallback names, all 52 project tokens
across Bay of Pigs, UIA, Baltics, Tibet, and Valuable, Operation Gladio alignment and
Coup `3518`, engine-documented command coverage, BOM/encoding/brace hygiene, PNG bit
depth, sprite/texture integrity, and English localisation completeness. Since
November 30, 2026 `check_release_hygiene.py` also checks that every operative name
roll has a size and six complete lists numbered without gaps, that text the
espionage windows can show calls only functions that exist, that every described
event of the research layers has a `# Sources:` comment, and that the Macintosh and
Windows 98 events, sounds and text are in place (13 tests). **These tests
are not an HOI4 engine simulation or a substitute for native in-game verification.**

Result on November 30, 2026, working tree on top of `64ae3292e3`: `check_merge.py`
16 of 16, `check_projects.py` 12 of 12, `test_espionage_recruitment.py` 15 of 15,
`check_release_hygiene.py` 13 of 13.

Result on December 1, 2026, working tree on top of `f9898fafbd`: `check_merge.py`
16 of 16, `check_projects.py` 12 of 12, `test_espionage_recruitment.py` 15 of 15,
`check_release_hygiene.py` 16 of 16, `check_museum.py` 11 of 11. Since the count of 13
above the release test has gained three checks: the bibliography matches the
`# Sources:` comments, every unit with `carrier_air_wing_size` also has
`submarine_carrier_air_wing_size` (the clock stall below), and the 20 replaced
landscape news pictures stay replaced.

## Native evidence collected on November 5, 2026

- HOI4 1.19.4.2, isolated CWIC candidate plus a disposable fixture overlay.
- Revision `60dad913125bf05c4b4a5fcffd1911c8ec5f07e7` reached the main menu and
  a fresh, paused USA campaign on May 23, 1949.
- Diagnostic files and the frozen source snapshot are retained under
  `G:\CWIC-Merge-Acceptance-20261105`.

## Native evidence collected on November 30, 2026

- HOI4 1.19.5.0, CWIC alone in the playset, 1980 bookmark, paused; two launches.
- Seen in game: the MKUltra folder (register, cover, the Litigation Docket taken out,
  a row tooltip) and the Directorate folder (register, cover, the Czechoslovak file),
  each with its tab on the WMD window; the status bars in the MKUltra decision
  category. Nine screenshots were taken and are kept outside the repository.
- Found and fixed in that run: a child scripted GUI whose file is read before its
  parent's is not attached (`error.log`: "Parent window for ... is not found"). The
  two tab GUIs therefore live in `WMD_Tab_case_files.txt`, read after `WMD_Tab.txt`;
  the line was gone from `error.log` on the second run.
- Not seen in game: everything added later that day (the section above), and the
  1949, 1960 and 1970 bookmarks.

## Native evidence collected on December 1, 2026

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
- **Sound (gates 5 and 6):** the game's own output level was read every 20 ms while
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
- **Arrival on the day (gate 9):** started on 28 December 1983 as the United States
  with the AI off. The save of 1 February 1984 dates the pulse's flag
  `cwic_museum_macintosh_1984` at 01:00 on 1 January and the flags the exhibit sets
  at **03:00 on 23 January**: delivered once, by itself, but a day early. A waiter
  tested "date > the day before", and the engine compares hours, so that was already
  true during the day before. All 54 waiters now test the exhibit's own day (the date
  their pulse block tests with "date <"), and `check_museum.py` holds the two equal.
  (The corrected day was seen in the later runs; see the next section.)
- **World news two days later (gate 9): not established.** The save lists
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
- **Case-file folders:** the weathered textures were seen in game on both folders, on
  a file sheet in each and on both tabs of the WMD window.
- **Left as it was found:** the mod list (28 mods), `settings.txt` and the autosave
  were restored and compared byte for byte; nothing was added to the saves folder.

## Native evidence collected on December 1, 2026: the later runs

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
- **Arrival on the day (gate 9):** with the corrected waiters, as the United States
  from 28 December 1983, the save dates the flags the Macintosh exhibit sets at
  **02:00 on 24 January 1984**: its own day, one delivery.
- **World reports never reached another country: cause found, fixed, seen fixed.**
  Five test broadcasts were sent by script from an AI country an hour apart while the
  tester played another country. The three without `fire_only_once = yes` appeared
  (`major` alone; with `show_major`; with `show_major` excluding the sender); the two
  with it did not, one of them in exactly the museum's form. So a `major` news event
  with `fire_only_once` is delivered to the country it was fired for and to nobody
  else. The 26 world reports lost the line, and each exhibit now sends its report
  behind a global flag (see the museum section). Confirmed on the real events: playing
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

## Native evidence collected on December 1, 2026: the espionage runs (evening)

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
- **Black operations, seen working on the 1980 bookmark (gate 2, in part).** The window
  opens with Shift+W and draws its agency, its three tabs and its operations sheet. Five
  recruits were chosen one by one (each stamped ACTIVE, the header counting 1/5 to 5/5,
  every name with a first name and a surname) and Create Group took 25 political power
  and showed one unit at $2M a month. An operation's overview shows its target, risk,
  duration, cost, the success, detection and casualty estimates, three phase pictures
  with their texts and the reward; a squad has to be assigned before Commence does
  anything. Ended through `cwic_esp_debug.1`, it produced the bulletin with its picture,
  text and an after-action line for each of the five operatives, and the campaign status
  moved on.
- **Generic operations.** The country sheet (network status and strength,
  counter-intelligence, insurgents, budget) and the one operation open without a network,
  Establish Black Site, were seen against the Soviet Union; completing it set the network
  to Active at 15% and offered Expand Intelligence Network and the Resistance Operations
  box.
- **Found by playing and fixed: every project row carried the first row's status.** With
  one Tibet step running, every row was marked in progress; once it was done, every row
  was stamped completed and none could be opened. The variables, written to the log,
  read `1 1 1 1 1` and then `2 2 2 2 2`. Cause, isolated with test loops: **a
  `for_each_loop` whose `index =` or `value =` name has an upper-case letter reads that
  variable as 0 on every pass**; a lower-case name and the defaults `i` and `v` work.
  Four loops had such names. Besides the row status, Operation Gladio never found which
  member an outcome belonged to, the generic list's category boxes all acted on the first
  box, and an operation restored from a save got its mission type back only if it was the
  first row. All four now use `v` and `i`. Seen after the fix: `1 0 0 0 0` while the step runs and `2 0 0 0 0`
  when it is done, the finished row stamped, the two steps it unlocks open and the rest
  greyed; the Gladio lookup returning 6 for Italy, 14 for Turkey and 0 for Austria; the
  Resistance Operations box adding its two operations. The test interpreters had
  simulated a named index the way the documentation reads, so they passed throughout;
  they now give `v` its default too, and `check_release_hygiene.py` (17 tests) refuses an
  upper-case loop variable anywhere in the mod.
- **Also seen:** the close-out refreshes the rows at once (the fix of that morning); the
  Tibet project targets the People's Republic; the Fallout exhibit (`cwic_museum.13`)
  opens as a newspaper and the game is audible for 4.2 s against 2.1 s for an event with
  no cue.
- **Log lines that are not ours to fix:** ten lines `Token USA_Operative_N is a dynamic
  token, this can cause OOS` when a squad is created (a multiplayer warning about the
  operative tokens), and `MLA_scripted_effects.txt:435` uses an upper-case name for a
  loop's `break`, which was not tested.
- **Not done in these runs:** replacing a recruit, three slots at once, Abort, the
  missing-in-action queue, the Gladio coup itself, the Soviet projects, Cuba and
  Operation Valuable, the MKUltra and psychotronics chains, and the career ties.
- **Left as it was found:** the mod list (28 mods) and `settings.txt` were restored and
  compared byte for byte, the autosave was never touched, and nothing was added to the
  saves folder.

Result on December 2, 2026, after `development-branch` at `f19f9c587b` was merged in
(no conflicts): `check_merge.py` 16 of 16 (25 of 25 once the Content API and its nine tests
were added the same evening), `check_projects.py` 12 of 12 (the
engine-documentation test skipped: no game install), `test_espionage_recruitment.py` 15 of
15, `check_museum.py` 11 of 11, `check_release_hygiene.py` 14 of 17. The three it fails
need the base game, which the machine that ran them did not have: the vanilla `CLOSE` key,
21 vanilla textures named in `countryintelligenceagencyview.gfx`, and 30 vanilla sprites
used by `CWIC_Espionage.gui`. Run it again where HOI4 is installed. `git diff --check`
against the merge base is clean except `pictures.tsv`, whose trailing tab is its empty last
column. The trailing spaces in eight espionage files were removed; every one of them
parses to the same tree as before.

## Remaining native sign-off gates

1. Launch HOI4 on the final `mkultra-dev` head on both bookmarks (1949 and 1980; there
   are no others) and verify `error.log` reports zero feature-owned parser, sprite,
   sound, or loc errors. (Met on December 1 for the head of that evening; to be repeated
   after `development-branch` is merged in.)
2. In-game USA & SOV smoke tests: recruit/replace a 5-man squad (including `POL`),
   verify `$M`/`$B` costs, launch parallel Slots 1–3, abort a slot, verify MIA
   exchange/disavow event & decision queue, and inspect Black Ops tooltips and logos.
   (December 1: recruiting, creating a squad, launching, the close-out, the bulletin and
   the row marks were seen as the United States. Still open: replacement, a Polish
   recruit, three slots, Abort, the MIA queue, tooltips, and everything as the USSR.)
3. Verify Operation Gladio (`LUX` index 9, blackmail tokens, Coup `3518` on `ITA` and
   a non-`ITA` NATO target) and Stage 9a/9b project chains (`1`, `500`, `501`, `20000`,
   `20050`) in the Black Ops panel. (December 1: the member lookup and the first Tibet
   step were seen. Still open: the coup and the other chains.)
4. Exercise MKUltra (case-file folder UI, 1970 MKNAOMI EO, Artichoke, Grill Flame) and
   WP/SOV Psychotronics (multi-country archive notices, Project X, Directorate stages).
5. Console-test `event cwic_museum.52` and `event cwic_museum.152` to confirm the Windows 95
   startup chime plays cleanly and both newspaper pages show their picture beside the
   text. (Measured and seen on December 1; a person has still to listen to it.)

6. Console-test `event cwic_museum.50`, `event cwic_museum.51` and `event cwic_museum.53` (and
   the world reports `cwic_museum.150`, `.151`, `.153`): each sound plays once, each
   picture sits in the tall slot of the newspaper page.
7. Read ten of the rewritten event descriptions in their windows, the longest among
   them (`cwic_mkultra.500`, 178 words), and confirm none is cut off; confirm the timed
   spirits from the consequences show in the option tooltips.
8. Recruit operatives of the repaired cultures (Azeri, Belarusian, Kalmyk, Mordvin,
   Aymara, Venda, Pedi, Tutsi, Sardinian, Bengali Hindu) until each shows a first name
   and a surname.

9. Museum: start before a dated exhibit as its host and let it arrive by itself (for
   example the United States before 24 January 1984 and before 24 August 1995, Japan
   before 10 February 1988, Canada before 5 August 1996, Finland before 25 August 1991);
   confirm the day, one delivery, the sound where there is one, and that the world news
   follows two days later for other countries only. As Japan, confirm the Dragon Quest
   III spirit ends seven days after it starts and touches no other country.
   (December 1: met for the Macintosh. It arrived on its day, once, and its world
   report reached a non-host two days later, once. Still open: any other exhibit
   arriving by itself, Clock Tower as Japan on 14 September 1995, and the Dragon Quest
   III week.)
10. ~~Find and fix the AI order that stops the clock about 26 hours into a new game.~~
    Met on this branch on December 1 (see the later runs): the gates above no longer
    need the console command `ai`. Still to do: carry the fix in
    `common/units/air.txt` to `development-branch`, where the same stall is present,
    and have the author of the missile work confirm that carrier aircraft on
    SLBM-tube submarines are acceptable.

The step-by-step script for these gates is
`CWIC Backup/documentation/MKUltra_Playtest_Script.md`.

## Merging `development-branch` (rehearsed December 1, 2026)

`mkultra-dev` (`43cea60ba8` plus that evening's working tree) was merged with
`origin/development-branch` at `ab5d534971` in a scratch copy, without touching the
repository. The main branch is 794 commits ahead of the fork point and changed 6,915
files; this branch changed 412; eleven files changed on both sides.

- **Three files conflict:** `common/on_actions/on_startup_defines.txt`,
  `localisation/english/IC_Gladio_l_english.yml` and
  `localisation/english/lar_operations_l_english.yml`. The other eight merge by
  themselves (`TIB_1950s.txt`, `USA_CIA_50s.txt`, `USA_CIA_Shared_60s.txt`,
  `on_startup.txt`, `IC_scripted_effects.txt`, `Region_Triggers.txt`,
  `history/countries/USA - United States.txt`, `operatives_l_english.yml`).
- **The trap in the two text files.** The main branch's "loc rework" reordered them
  without changing a key or a text. Git therefore sees each line this branch corrected as
  deleted there and changed here, and keeps the main branch's moved copy with the old
  text. Taking this branch's side of the hunks defines 110 keys twice; taking the main
  branch's side loses 35 corrected texts, among them the three tooltips that call
  functions defined nowhere.
- **The resolution** is `_tools/intelligence/resolve_dev_merge.py`: the main branch's
  layout, this branch's text for the keys it changed (34 and 1), its new keys appended
  (9 and 2), its removed keys removed (5). In the startup file this branch only wrapped
  the Gladio member list in the espionage rule, so its side of the one hunk is taken.
  The tool checks its own result and writes nothing if a key would be lost or doubled.
- **Result:** with that resolution, in the scratch copy, `check_merge.py` 16 of 16,
  `check_projects.py` 12 of 12, `test_espionage_recruitment.py` 15 of 15,
  `check_museum.py` 11 of 11, `check_release_hygiene.py` 16 of 16. One test needed a
  correction first: four of the 812 paths removed as resurrected
  (`ai_strategy_plans/WGR_strategy_plan.txt`, `characters/CAR.txt`, `HAS.txt`,
  `MLD.txt`) now exist on the main branch in their own right, so the test no longer
  counts a path the main branch has.
- **Not covered by the rehearsal:** the game itself. The merged tree has not been loaded,
  and 6,915 changed files on the other side can break a feature in ways no test here
  looks for. Gate 1 has to be run again on the merged head.

Procedure, from the repository root, with a clean working tree:

```powershell
git fetch origin
git merge origin/development-branch            # stops on the three files
python -I -B _tools/intelligence/resolve_dev_merge.py           # report
python -I -B _tools/intelligence/resolve_dev_merge.py --write   # resolve
git diff                                       # read what it did
python "_tools/intelligence/check_merge.py"
python -I "_tools/intelligence/check_projects.py"
python "_tools/test_espionage_recruitment.py"
python "_tools/intelligence/check_museum.py"
python "_tools/intelligence/check_release_hygiene.py"
git add -A; git commit
```

If the main branch has moved on since `ab5d534971` and a fourth file conflicts, the tool
leaves it alone; resolve it by hand. The merge of `mkultra-dev` into
`development-branch` after that is a separate action.
