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
- **Black Ops Campaigns — Stage 9a & Stage 9b (50 project tokens):**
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

- **What it is:** 54 dated exhibits, 1984 to 2003, each a country event for its host on
  the historical day and, for 26 of them, a plain world news event two days later
  (`events/CWIC_Museum_events.txt`, namespace `cwic_museum`: exhibits 1-73, news 100
  higher, hidden daily waiters 1000 higher). Hosts: USA, CAN, ENG, WGR, FRA, JAP, FIN.
  One monthly pulse (`cwic_museum_monthly_pulse`) dispatches them inside two-month
  windows, so late bookmarks never replay a past exhibit.
- **Moved in:** the Macintosh, the Quadra 840AV, Windows 95 and Windows 98 left the
  Silicon Valley chain and are exhibits 50-53 with their effects, pictures and sounds
  unchanged. They are ordinary country and news events; none uses the superevent window.
- **Added:** exhibits 60-67 (the Amiga 1000 in New York, Amstrad buying Sinclair, Super
  Mario Bros., the Game Boy, Torvalds's announcement from Helsinki, the .mp3 extension,
  the Chaos Computer Club's Btx hack, Another World) and 70-73 (Matrox G100/G200 and G400,
  ATI's Toronto listing and RAGE 128). Each gives a one-use research bonus and a little
  political power; news events give nothing.
- **Research:** every one of the 80 shown texts was researched and rewritten (country
  events at a median of 165 words, news at 135 in news-agency style) and carries a
  `# Sources:` comment. Titles and option lines that claimed what nobody could know on
  the day were replaced.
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
- **Audio:** eight event cues (`sound/cwic_museum_sounds.asset`, `cwic_startup_sounds.asset`,
  `cwic_windows_95.asset`) are 44.1 kHz 16-bit stereo PCM, and three radio tracks are Ogg
  Vorbis; every cue an exhibit plays is defined and has its file. The George Harrison
  events are silent by design. The cues were measured in the game on December 1 (see
  the native evidence below); the redistribution status of the recordings is not
  documented in the repository.
- **Bibliography:** `CWIC Backup/documentation/Bibliography.md` is rebuilt from the
  `# Sources:` comments by `_tools/intelligence/sources_index.py`; the release test fails
  when it is out of date.
- **Tests:** `python -I -B _tools/intelligence/check_museum.py` (10 tests: encoding,
  the exhibit, waiter and news inventory, sprites, text, effects and the Dragon Quest III
  week, audio, unique names, the shape of news pictures, titles that fit their line,
  waiters that hold until the day itself).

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
mission-family/risk bounds, recruitment & Polish/fallback names, all 50 project tokens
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
  The corrected dates have not been run in the game.
- **World news two days later (gate 9): not established.** The save lists
  `cwic_museum.150` among the events that have fired, and the option's research bonus
  is on the United States. The news did not appear for the United Kingdom, to which
  the tester had switched by console command in the meantime; a switch may drop the
  windows waiting for a country, so this shows nothing either way. Separately,
  `event cwic_museum.160 USA` entered as the United Kingdom did show the Amiga news to
  the United Kingdom, so a museum news event fired for one country reaches a player
  of another.
- **News pictures, found and fixed:** 23 of the 26 museum news events used the base
  game's news pictures, which are 397 x 153. This mod's news window has a tall slot
  (185 x 460), and there such a picture lies across the first paragraph of the
  report. They now use five section plates of the right shape
  (`interface/CWIC_Museum_news.gfx`, drawn by
  `_tools/assets/museum_news/make_museum_news_art.ps1`); the Amiga news was seen in
  game with its plate and all of its text. A photograph of 185 x 460 saved under a
  plate's file name replaces it. The same four base-game pictures are set on 20
  events outside the museum (`USA_TECH`, `EUR_COMMODORE` and others), which were
  not changed.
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

## Remaining native sign-off gates

1. Launch HOI4 on the final `mkultra-dev` head (1949, 1960, 1970, 1980 bookmarks) and
   verify `error.log` reports zero feature-owned parser, sprite, sound, or loc errors.
2. In-game USA & SOV smoke tests: recruit/replace a 5-man squad (including `POL`),
   verify `$M`/`$B` costs, launch parallel Slots 1–3, abort a slot, verify MIA
   exchange/disavow event & decision queue, and inspect Black Ops tooltips and logos.
3. Verify Operation Gladio (`LUX` index 9, blackmail tokens, Coup `3518` on `ITA` and
   a non-`ITA` NATO target) and Stage 9a/9b project chains (`1`, `500`, `501`, `20000`,
   `20050`) in the Black Ops panel.
4. Exercise MKUltra (case-file folder UI, 1970 MKNAOMI EO, Artichoke, Grill Flame) and
   WP/SOV Psychotronics (multi-country archive notices, Project X, Directorate stages).
5. Console-test `event cwic_museum.52` and `event cwic_museum.152` to confirm the Windows 95
   startup chime plays cleanly and both event pictures render inside their frames.
   (Measured and seen on December 1; a person has still to listen to it.)

6. Console-test `event cwic_museum.50`, `event cwic_museum.51` and `event cwic_museum.53` (and
   the news events `cwic_museum.150`, `.151`, `.153`): each sound plays once, each picture
   sits in its frame.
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
   (December 1: one exhibit arrived by itself a day early and the waiters were
   corrected; the corrected day, the news for other countries and Japan are still open.)
10. Find and fix the AI order that stops the clock about 26 hours into a new game
    (`deploy_air_wing_command`, see December 1), on this branch and on
    `development-branch`; until then run the gates above with the console command `ai`
    entered before unpausing.

The step-by-step script for these gates is
`CWIC Backup/documentation/MKUltra_Playtest_Script.md`.

The actual merge into `development-branch` is a separate action.
