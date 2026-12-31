# The American Technology Base (USA), 1949–2004

A USA minigame about Bell Labs, Silicon Valley and Microsoft. It is added beside the dated `USA_TECH` events and the alternate personal computer timelines and changes neither. A game rule, **The American Technology Base**, turns it off.

Status: the engine, the levers, the breakthroughs, the showdowns, the six blocs, Attention and the agencies' programs, the eight crises, the nine paths with their endings, the people, the firms' own decisions, Congress and the president, the focus branch, and a seven-page screen are written and pass the offline checks and the unit tests. The window has been opened in the game at the 1980 bookmark; no campaign has been played. The work follows a staged plan; the list at the end says which stages are done.

## How to play

Open the politics tab and press **Technology Base**. The window has seven pages: **The Board** (sites, meters, levers, ledger), **The Firms** (the six blocs), **The People** (twenty people, and on its other side the six decisions the firms made themselves), **Washington** (Attention, the six agencies and their programs), **The Crises** (the eight crises and their clocks), **The Forecast** (the nine paths, the era verdicts, the ending) and **The Docket** (the thirteen cases, and on its other side the nineteen technology bills before Congress). The levers are also decisions under **Decisions → The American Technology Base**; a button and its decision use the same triggers and effects.

- **Meters** (0 to 100): Talent, Capital, Demand and Openness. Each drifts two points a month toward what the levers support.
- **Sites**: Bell Labs from the start, Silicon Valley from 13 February 1956, Microsoft from 4 April 1975. Each has Momentum, which drifts one point a month toward its own mix of the meters. Microsoft also has a hold on the desktop, which builds from August 1981 while its Momentum is above 50.
- **Levers**: six, each with three settings. A lever moves one step for 1 Attention, at most once a year.

| Lever | Moves | Note |
| --- | --- | --- |
| Defense and space procurement | Demand | The top setting takes 1 Attention each January |
| University research grants | Talent | The top setting takes 1 Attention each January |
| Engineer immigration | Talent | The top setting costs 2% stability once |
| Antitrust posture | Openness | The top setting drags Bell Labs and Microsoft |
| Export controls | Openness, downward | |
| Trade stance toward Japan | Demand | From 1978. The 1986 showdown sets it |

A lever whose January Attention is not there falls back to the middle. Nothing on the board costs money. Capital has no lever. It follows the dates of the record's venture laws (1958, 1978, 1979, 1980) and the crash of 2000 to 2002.

- **Breakthroughs**: 29 dated cards. When a card's date arrives its site lands it if Momentum meets the card's bar: a one-use research bonus, five Momentum and sometimes an office park. If not, the card waits a year and tries again (12 months of waiting, then the try in the month after). The third failure loses it, and for most cards a named foreign country gets the bonus.
- **Showdowns**: 13 dated pages from the 1952 transistor symposium to the 2001 Microsoft remedy. The first answer is the record's. An answer moves a standing offset on a meter or a site, and some answers decide whether a later page comes at all.
- **Reward**: one national modifier, at most +3% research speed and +10% office park construction speed with all three sites at 100.

### Attention and the agencies

**Attention** is what the board is paid in: 3 to start, 3 more each January, never more than 6 held. A lever step, a program, a staffed case and a lever held at its top setting each take some.

Six agencies (ARPA, the Pentagon, NASA, the National Science Foundation, Justice, Commerce and State) offer 17 dated **programs**. A program takes 1 to 3 Attention to start and a stated number of months, and then gives a standing offset to a meter, and sometimes to a rival's strength.

- **The need.** A record program answers a need that arrives on its day whether Washington is ready or not: the first of the month after the record's program would have finished. On that day the same amounts are taken away. A country that finished the program in time is level; one that did not is behind until it does, and gets a page (`USA_SVP.200`). A program can still be started for five years after its need.
- **Refused on the record.** Two programs (High-Definition Displays, A Civilian Technology Agency) were proposed and refused. They have no need and are a plain gain for a player who spends the Attention. The AI never starts them.
- **Cases.** While one of the three antitrust cases is before the courts, Justice can staff it, 1 Attention a time, once a year, up to 3. If the case ends in the government's favour, Openness gains one point for each.
- An agency that does not exist yet (ARPA before February 1958) offers nothing. If the bill that founds ARPA, NASA or the National Science Foundation is defeated in Congress, that agency never opens.

An AI United States starts each record program on its first day at no cost, so its course is the record's. A player who keeps the levers and starts every record program lands all 29 cards; one who starts none lands 19 and loses three crises.

### The eight crises

| Opens | Crisis | The test | Washington can |
| --- | --- | --- | --- |
| October 1957 | Sputnik | Within a year: Science in the Schools under way, and research grants not low | Name a science adviser |
| May 1957 | The Eight Leave Shockley | Demand at 40 in September 1957 | Order silicon transistors |
| March 1971 | The Aerospace Bust | Talent at 52 in March 1973 | Retrain the engineers |
| September 1974 | The Capital Drought | Capital at 38 in November 1978 | Study the capital shortage |
| June 1985 | The Memory-Chip Collapse | Japan Inc.'s Share at 13 or less at the end of July 1986 | Open a dumping case |
| June 1987 | The Toshiba Affair | In August 1988: export controls not loose, Japan Inc. not hostile | Confine the penalty |
| December 1995 | The Browser War | Before November 1998: the Microsoft case before the courts, or its hold under 50 | (the case itself) |
| March 2000 | The Crash | Capital at 45 in October 2002 | A permanent research credit |

- A crisis opens with a newspaper page and puts a clock in the decision list and on The Crises. The monthly pulse judges it; the clock in the decision list only shows the time.
- A **response** is taken once, for Attention, and counts toward the test by a stated amount.
- **Weathered**: a player gets 1 Attention. No meter moves, so the record's course, which weathers all eight, is unchanged.
- **Lost**: standing offsets, a rival's strength or a bloc's Standing move for good, as the card says.
- While any crisis is open a player has 2 Attention each January and not 3.
- Each result is written to `USA_sv_ext_crisis_<key>` (1 weathered, 2 lost) for the scripts of the people and the presidency, and adds to a path score (`USA_sv_path_<path>`).
- A crisis that opened before the campaign began went as on the record.

### Paths and endings

| Ending | What counts toward it |
| --- | --- |
| The Open Valley (the record) | Crises weathered, an open field, the Valley's Momentum |
| The Computer Utility | The Bell cases dropped or never brought; closed once Bell is broken up |
| Big Blue's Century | No case against IBM, IBM's Share kept |
| The Eastern Establishment | The eight gone east, Route 128 larger than the Valley |
| The Rising Sun | The memory business lost, Japan Inc.'s Share, no Sematech |
| One Microsoft Way | No case against Microsoft, the browser war lost; closed if Microsoft is divided |
| The Baby Bills | Microsoft divided in 2001 |
| The Arsenal | Strict export controls, heavy procurement, a closed field |
| Rust and Sand | Breakthroughs lost, Talent low, crises lost |

- Each path has a **score**, counted afresh each month: a base, what crises have added, what the era verdicts have added, and the points of each mark that holds that day. The Why button beside a path on The Forecast lists its marks. The first path wins a tie.
- **Era verdicts** in January 1968, 1984 and 1995: the leading path is recorded, gets 2 points for good, and a player gets a page.
- **The ending**: on 1 January 2004 the leading path closes the board. The country keeps a national spirit; a player also gets a super event and an epilogue page. An AI United States keeps the record's course and ends in The Open Valley.
- A bill that passes or fails and a firm's decision against the record add to `USA_sv_ext_path_<path>`; the score reads it. A firm's decision that went as on the record adds nothing.
- One modelled course reaches each ending (`Paths.COURSES` in `test_board.py`).

### The technology branch

Every focus tree of the United States carries a small technology branch for its decade: five branches (1950s to 1990s) of five focuses each, 25 in all. A tree belongs to the decade of the election year in its name (1948 to 1956 the 1950s, 1960 to 1968 the 1960s, 1972 to 1976 the 1970s, 1980 to 1988 the 1980s, 1992 and 1996 the 1990s).

| Decade | Root | Two focuses on the board | The choice (the record's first) |
| --- | --- | --- | --- |
| 1950s | Science, the Endless Frontier | Science in the Classroom; Transistors for the Services | A Decree for the Bell System, or The System Whole |
| 1960s | The Research Universities | Computer Science Departments; A Network of Computers | Software Sold Separately, or The National Champion |
| 1970s | The Entrepreneurs | Free the Pension Funds; Very Large Scale Integration | Break Up the Bell System, or The Regulated Monopoly |
| 1980s | The Competitiveness Debate | Patents for the Laboratories; A Consortium for Chips | Managed Trade, or Free Trade in Chips |
| 1990s | The Information Superhighway | Open the Network to Commerce; Visas for Engineers | Police the Desktop, or Leave Software Alone |

- Every focus gives one research bonus for computing, to any country.
- What a focus does on the board is given to a player only: Attention, a program started at no cost in Attention (or +1 Attention if that program cannot be started now), a meter moved for good, Standing with a bloc, or points toward a path.
- The two focuses of a choice exclude each other. The record's side adds 2 to The Open Valley; the other side adds 4 to another path and 15 Standing with the bloc it favours. An AI country never takes the other side.
- The branch is hidden when the game rule turns the board off.
- One existing focus is linked: `USA_FP84_Strengthen_Technological_Export_Controls` (`common/national_focus/USA_1984_Term_FP.txt`) also sets the export lever to Strict for a player.
- No focus queues a bill, and none repeats a law a president's own tree already has (NASA, ARPA, the National Defense Education Act and the rest stay where they are).

### People and the firms' decisions

- **Twenty people**, from Mervin Kelly to Marc Andreessen, each with a dated window. While active, a person adds 1 to the target of one meter or one site's Momentum. Some follow the board: the Intel three are held back while Capital is low, ARPA's Licklider needs ARPA, deButts goes when Bell is broken up, and Jobs and Thacker change firms.
- **Eight stories**, told in 21 dated pages, follow eleven of them: Shockley; Watson; Licklider; Noyce, Moore and Grove; deButts and Baxter; Jobs; Gates and Klein; Andreessen. A page asks what Washington does, never what the firm does. The first answer is the record's and changes nothing. The other usually costs Attention and changes the person: a second point, a point for another meter, or more years in the role. The card on The People tells the last thing that happened.
- **Six decisions** were the firms' own: Unix (1974), the Alto (1979), the IBM personal computer's service (1982), Intel's memories (1985), Mosaic (1994), the browser (1995). An allied firm sends a player its page. Any other decides by itself, more often as on the record while its market is good. The other choice gives strength and costs Standing, and moves a path 2 points.
- **Companies of the Finance tab** follow the board, and never the reverse: the American ones begin on their founding day, a suit halves what the firm invests for two years, the breakup costs AT&T half its cash, and a bloc's Share brings its companies cash each January.
- What people, firms, laws and policy add to one target is held within 6 either way.

### Congress and the president

- **Nineteen bills.** Seventeen are the country's own; two are new, the Cooperative Research Act and the Chip Protection Act, and enter the queue from their dates in 1984. A bill that passes raises one meter's target by 1 and moves a path by 1. A defeat lowers it by 1 and adds 1 to Rust and Sand.
- **Pressure**: each allied bloc with a stake adds 0.02 to a bill's House support, each hostile one takes 0.02.
- **Call in a favor** (The Firms): while a bill is short in the House, an ally with a stake brings up to 22 votes for 15 Standing, once a bill.
- **The president**: Kennedy or Johnson while Apollo runs, and Clinton, bring 1 more Attention each January; a war takes 1. Each showdown and crisis page ends with a line for the president or his party. Where the historical focus setting is off, an AI country's answers in the antitrust cases follow party and allies.
- From 1990 a case or a crisis moves the public mandate by 1.

### The six blocs

Ma Bell, the Valley and Redmond are the three sites. Big Blue (IBM), Route 128 and Japan Inc. (from 1970) are rivals with a strength of their own, built from the same four meters.

- **Share** of the field: the six always sum to 100. Each bloc's weight is its strength times the size of its trade in that era, and Share moves half a point a month toward the weights' proportions.
- **Standing** with Washington, from -100 to 100. It drifts half a point a month toward what the levers earn it. A showdown's answer moves it once.
- **Requests**: 17 dated requests, each open for a stated time. A request arrives as a page and can be left on the desk and answered on The Firms. Granting or refusing moves Standing and sometimes a standing offset. A request left to lapse costs 5 Standing.
- **Hostile** (Standing under -50, or three refusals within about eight years): a hostile site needs 5 more Momentum for its breakthroughs.
- **Allied** (Standing over 50, and not holding the government): it asks Washington before it makes its own decision, it adds to House support for a technology bill it has a stake in, and a player can call in a favor from it.
- **Hostile** also costs a technology bill House support where the bloc has a stake.
- **Holds the government** (Standing over 50 and Share over 50): the antitrust lever is set to Lenient and cannot be raised, and the Openness target falls by 10.

On the record's course no bloc becomes hostile or allied, and every request gets the record's answer.

An AI United States keeps every lever in the middle and takes the record's answers.

## Files

| File | Role |
| --- | --- |
| `common/scripted_effects/USA_Silicon_Valley_Board_effects.txt` | The hand-written engine: seating, the monthly pulse, meters, sites, yearly costs, the modifier |
| `common/scripted_effects/USA_Silicon_Valley_Board_showdowns.txt` | When each showdown page is sent, and what a late bookmark has already had |
| `events/USA_Silicon_Valley_Board_events.txt` | The showdown pages, with the source of each date |
| [breakthroughs.json](breakthroughs.json) | The cards: site, date, bar, research field, text, source |
| [levers.json](levers.json) | The six levers: cost, what the top setting costs each year, first date |
| [blocs.json](blocs.json) | The six blocs, what each showdown answer does to Standing, and the 17 requests with their sources |
| [programs.json](programs.json) | Attention, the six agencies, the 17 programs and the three cases, with their sources |
| [board_programs.py](board_programs.py) | The programs' part of the build, called by `build_board.py` |
| [crises.json](crises.json) | The eight crises: dates, test, responses, what a loss moves, text, sources |
| [board_crises.py](board_crises.py) | The crises' part of the build, called by `build_board.py` |
| [paths.json](paths.json) | The nine paths: marks and points, the era verdicts, the closing day, each ending's text and spirit |
| [board_paths.py](board_paths.py) | The paths' part of the build, and the endings' rows for the super event table |
| [focuses.json](focuses.json) | The technology branch: five decades of five focuses, where each root stands, what each focus does on the board |
| [board_focus.py](board_focus.py) | The focus branch's part of the build, and the code that finds each USA tree's decade |
| [attach_focus.py](attach_focus.py) | Writes one `shared_focus` line into every USA tree (`--check` reports, `--detach` takes the lines out) |
| [build_board.py](build_board.py) | Writes the generated script and text from the data files here and in [extensions/](extensions/) |
| [extensions/](extensions/) | The people, the firms' decisions, Congress and the president: their data, generators and tests; see its [README](extensions/README.md) |
| [build_screen.py](build_screen.py) | Writes the window: layout, scripted GUI, text and the drawn textures |
| `_tools/gui_preview/render_silicon_valley.py` | Draws each page of the window to a PNG from the interpreter's state |
| [script_sim.py](script_sim.py) | A small interpreter that runs the board's own script files offline, day by day, and a vote in Congress with the country's own bill files |
| [board_model.py](board_model.py) | Plays courses through the interpreter: what each lands and loses, the bars, the late-bookmark values |
| [pictures.json](pictures.json), [pictures.py](pictures.py) | Which picture stands on which page |
| [build_pictures.py](build_pictures.py) | Cuts report pictures out of the newspaper strips the mod has; writes their sprites and credits |
| [board_debug.py](board_debug.py) | The playtest kit's part of the build: decisions that show only in debug mode |
| [PLAYTEST.md](PLAYTEST.md) | What to do and look for in a playtest of about fifteen minutes |
| [read_log.py](read_log.py) | Reads the game's logs after a playtest: errors that name the board, and its numbers beside the interpreter's |
| [test_board.py](test_board.py) | Unit tests on the script: both bookmarks, the seeded pages, the levers, the blocs, the programs, the crises, the paths and endings, the screen's buttons, the game rule, text keys |

Generated, never edited by hand (all named `USA_Silicon_Valley_Board...`):

- by `build_board.py`: `_breakthroughs.txt` (effects), `_breakthrough_events.txt`, `_breakthroughs_l_english.yml`, `_levers.txt`, `_lever_triggers.txt`, `_decisions.txt`, `_blocs.txt` (effects), `_bloc_events.txt`, `_blocs_l_english.yml`, `_programs.txt` (effects), `_program_triggers.txt`, `_program_events.txt`, `_programs_scripted_localisation.txt`, `_programs_l_english.yml`, `_crises.txt` (effects), `_crisis_triggers.txt`, `_crisis_decisions.txt`, `_crisis_events.txt`, `_crises_l_english.yml`, `_paths.txt` (effects), `_ideas.txt`, `_path_events.txt`, `_paths_scripted_localisation.txt`, `_paths_l_english.yml`; the focus branch, `common/national_focus/USA_Silicon_Valley_Board_focus.txt` and `_focus_l_english.yml`; from `extensions/` every file with `_ext_` in its name; and the playtest kit, `_debug.txt` (decisions) and `_debug_l_english.yml`.
- by `build_screen.py`: `interface/USA_Silicon_Valley_Board.gfx` and `.gui`, `common/scripted_guis/USA_Silicon_Valley_Board.txt`, `_screen_scripted_localisation.txt`, `_screen_l_english.yml` and the PNG files in `gfx/interface/silicon_valley/`.

Three files of the mod carry a hand edit for the window's button on the politics tab (entry 53 of `country_politics_list`): `common/scripted_guis/Parliament.txt` (the click), `common/scripted_localisation/IC_localisation.txt` (the label, in `Pol_Button_Name`) and `common/scripted_effects/00_scripted_effects.txt` (`close_all_windows` also closes this window). Entry 52 is taken by Albania.

Three files of Congress carry the board's lines: `common/decisions/US_HOUSE.txt` (two calls in each of the nineteen bills, and the two new bills), `common/scripted_effects/USA_congress_bill_queue.txt` and `common/synchronized_dynamic_tokens/CWIC_US_Congress.txt` (the two new bills). `build_board.py` stops and names any of these lines that a merge has lost.

The nine endings are rows 217 to 225 of `_tools/super_events/super_events.csv`, with three lines each in `localisation/english/CWIC_Super_Events_l_english.yml`. Both come from `board_paths.super_rows` and `super_loc`; after changing an ending's name, option or banner in `paths.json`, change those lines to match and run `python _tools/super_events/build_super_events.py`. A test compares them. All nine use one placeholder picture (`GFX_Big_USA_Moon_Landing`).

## Changing things

To add or change a card, edit `breakthroughs.json` and rebuild. A card's `id` is its event number and must not change. A lost card's event is the id plus 100, so ids stay below 100.

To add or change a request, edit `blocs.json` and rebuild. A request's `id` is its event number (`USA_SVA.<id>`). Its time must contain the first day of a month, because the monthly pulse opens it, and two requests of one bloc must not overlap; the build stops if either rule is broken. To add or change a program, edit `programs.json` and rebuild. Its `id` is its event number (`USA_SVP.<id>`). `start` is the record's date and `months` the record's length; the need is worked out from them. A program with `"alternative": true` needs its own `closes` date.

To add or change a crisis, edit `crises.json` and rebuild. Its `id` is its opening page (`USA_SVC.<id>`; the reports are the id plus 100 and plus 200). A test is either a `measure` (one variable against `bar`) or `conditions` (how many hold, against `bar`). `when` is `any` (weathered on the first pulse the test holds) or `end` (judged once, when the clock ends). A pass may move no meter; the build stops if one does. After a change, run the tests: they check that the record's course still weathers every crisis.

To change a path, edit `paths.json` and rebuild. A mark is a trigger, its points and its words; `closed` is a trigger under which the path scores nothing. Keep the record's path first. After a change run the tests: the record's course must lead with the first path every month from both bookmarks, and each ending must still be reached by its course.

To change a focus, edit `focuses.json` and rebuild. A branch's root stands at `at`, in a block that is free in every tree of its decade (shared focuses in this mod stand at fixed places, so the place must be free in all of them); a focus's own `x` and `y` are counted from the root. After adding a USA tree, run `python -B _tools/silicon_valley/attach_focus.py`; it gives each tree the line for its decade once and touches nothing else. `attach_focus.py --check` and the unit tests fail if a tree is without its branch.

To change a person, a firm's decision, a bill or a president's line, edit the data in `extensions/` and rebuild with `build_board.py`; its README says what else each change needs.

To change the window, edit `build_screen.py` and rebuild; then check the text fit and look at the pictures.

The window has the mod's house look, taken from the Geneva Conference window: a flat dark shell, darker panels, light ink, and colour only where it says something. The numbers of that look are in `_tools/gui_kit/draw.py`. A stamp in the header says whether a showdown waits for an answer, a crisis is open, or neither. It is 1400 by 820 and is laid out for screens of 1600 by 900 or larger. `build_screen.py` draws every picture itself with `_tools/gui_kit/draw.py`, and takes the wires on the Board page from the engine's own effects, so do not edit the pictures by hand.

How the pages read:

- A status is a tag with one word, such as Open, Behind, Missed, Expected or Decided. The tag is drawn as a small stamp. It is grey; a red or amber status, which wants a decision, lays its own stamp over it.
- **The People** stand in runs by employer, each under a heading. A person who is not in the role at present is shaded. A person with no photograph the mod may use gets initials in a chip; set `portrait` in `extensions/people.json` to replace one.
- On **Washington**, Start appears only while a program is open: its agency stands, its day has come and it has not closed. A program that can no longer be started is written in grey.
- On **The Firms**, the white mark on the Standing bar is 0. On **The Forecast**, the path in front is lit. The Docket's tab carries a red mark while a showdown waits for an answer.
- Hover over a meter, a site's Momentum bar, a Share bar or a Standing bar to read what moves it.

Each page is a window of its own, a child of the main window, and so are the Docket's two sides, the People's two sides and the bill table. The game hides a text, a picture or a button by a trigger, but ignores a trigger on a box inside a window; a box that must come and go as a whole has to be a child window with its own scripted GUI entry (`parent_scripted_gui`) and a `visible` block. In `build_screen.py`, `Box.apart(condition)` makes a box such a window and `Box.gate(condition)` puts a condition on each element of a small box. A test fails if a trigger names a box.

The open page is stored on the country. In multiplayer, players who share the United States see the same page, and one player changing page does the same for the others.

```powershell
python -B _tools/silicon_valley/build_board.py
python -B _tools/silicon_valley/build_board.py --check
python -B _tools/silicon_valley/build_screen.py
python -B _tools/silicon_valley/build_screen.py --check
$env:HOI4_DIR = "<game folder>"
python -B _tools/gui_preview/lint_fit.py USA_Silicon_Valley_Board.gui
python -B _tools/gui_preview/render_silicon_valley.py <folder for the pictures> 1987.2.1
python -B -m unittest discover -s _tools/silicon_valley -p "test_*.py"
python -B _tools/silicon_valley/board_model.py
python -B _tools/silicon_valley/board_model.py --bars
python -B _tools/silicon_valley/board_model.py --tiers
```

`board_model.py` prints the record's course by year (meters, sites, each bloc's Share and Standing), what thirteen courses land and lose from 1949, and the record's course from the 1980 bookmark. `--bars` prints each card's bar beside its site's Momentum on the record's course and with three levers low. The bars were set about six points under the record's course, so that course lands all 29 cards. `--tiers` prints the late-bookmark values of `USA_sv_init` beside what the record's course reaches on that day.

A late bookmark is seated in two places that must agree with the record's course: the dated blocks of `USA_sv_init` (meters and sites) and `USA_sv_seed_showdowns` (pages already sent and the offsets their first answers left). After changing a formula, a bar or a first answer, run `--tiers`, copy the new values into `USA_sv_init`, and run the tests. The blocs seat themselves: `USA_sv_bloc_init` puts Share straight at its target, Standing at its resting value, and gives the record's answer to each request already closed. So do the programs: `USA_sv_program_init` marks a record program whose need has passed as done, and one still running as started on its day. Both also run from the monthly pulse, once, for a campaign that was seated before they were added.

## What the model assumes

`script_sim.py` runs the script itself, so there is no second copy of the formulas. It knows only the words the board uses and stops with an error on any other. It assumes this about the game, none of it confirmed in play:

- The monthly pulse runs on the first day of each month, and a campaign's first pulse is the month after its start day.
- `date > X` is true from the day after X.
- An event sent by the pulse is answered the same day, after the pulse ends. An AI country takes the answer with the highest `ai_chance`.
- A variable keeps three decimals. A variable never set reads as 0.
- A year has 365 days.
- A check on another country or on a state is true; an effect on one is recorded and not run.
- A player who has no answer listed for a page takes the answer with the highest `ai_chance`, as an AI country does.

## Design values and sources

Every number of play is a design value: the meter targets, the weights, the bars, the bonuses, what each answer moves, and every figure of the blocs (strength, the size of each trade by era, Standing, what a request is worth) and of the programs (Attention, what a program takes and gives) and of the crises (the bars, the lifts, the length of a clock where the record gives no end, what a loss moves) and of the paths (the points, the years of the verdicts, the closing day, the spirits). The endings other than the first are readings of how the record could have gone, not facts of it. The dates are from the record and were checked on 2026-12-26. Each card's source and a note on its date are in `breakthroughs.json`. Each showdown's are in the comment above its event. Each request's are in `blocs.json` and in the comment above its page. Each program's are in `programs.json` and each crisis's in `crises.json`.

These dates rest on one source or a search summary and may be corrected:

- 14 January 1949 and 24 January 1956 for the first Bell case. The years and the terms are confirmed.
- 23 June 1969 for IBM's separate software prices.
- 4 April 1975 for Microsoft's founding. Microsoft's own page gives only the year.
- 15 July 1994 for the licensing decree. One timeline gives 16 July.
- 23 July 1979 for the pension prudence rule. The check did not find that day; the rule was published on 26 June 1979.
- July 1953 for the Defense Secretary's letter (request 1). The letter is confirmed; its day is not, so the request opens on the first of the month.
- October 1995 for the opening of the securities bill request (request 16). The veto and the override are confirmed; the opening month is a design choice.

Some figures in the showdown texts were not part of the check either: IBM's seven tenths of the market, the hundred thousand pages of its trial record, and the fifth of the Japanese market in the 1986 arrangement.

## The other line

This branch does not have the Venture module, the Sponsor's Ledger or `CWIC_Finance_Cash.txt`. They are on `cwic-game-test`. The engine is written for both:

- **Capital** reads the Sponsor's Ledger and the venture hub where they exist, behind guards. Without them it follows the record's dates.
- **Money** is not used. The board's price is Attention, so nothing here needs the finance cash helpers.
- by `build_pictures.py` (needs the Pillow package; `--check` does not): `interface/USA_Silicon_Valley_Board_pictures.gfx`, `gfx/event_pictures/cwic_report_sv_*.png` and `cwic_report_sv_credits.md` beside them. The credits must stay with the pictures: most of the photographs are under Creative Commons licences.

## Still to do

Stages of the plan, in order. All are done offline.

| Stage | Delivers | State |
| --- | --- | --- |
| 0 | Review fixes; the interpreter and the tests | Done |
| 1 | The window: Board and Docket; levers on it | Done |
| 2 | Blocs: Share, Standing, requests; The Firms | Done |
| 3 | Attention, six agencies, programs; the money payments removed | Done |
| 4 | Eight crises with clocks; The Crises | Done |
| 5 | People and the firms' decisions; The People | Done |
| 6 | Path scores, The Forecast, era verdicts, nine endings with super events | Done |
| 7 | Congress, the president; the bills on The Docket, favors on The Firms | Done |
| 8 | Focus branch: five decade branches on all 167 USA trees | Done |
| 9 | The playtest kit; the people's stories; pictures; eight new companies and their ties | Done, not played |

Open points:

1. **Play it.** Only the window has been opened in the game (30 December 2026, the 1980 bookmark); nothing has been played. [PLAYTEST.md](PLAYTEST.md) is the list to follow, and [read_log.py](read_log.py) reads the result. Both bookmarks as the United States: open the window from the politics tab, move a lever, grant and refuse a request from the page and from The Firms, land a card, lose a card, answer each showdown both ways. One observer game for the AI's answers. Two things only the game can settle: whether the bars fill, and whether a hidden card's buttons stay hidden.
2. **Balance.** One spending lever at its low setting loses every Bell Labs card but one or two, and a course that is behind falls further with each crisis: procurement low alone lands 14 of 29, grants low alone 16. The modelled courses take no response to a crisis; whether a player who does can hold such a course is for play to show. Lenient antitrust and strict export controls cost almost nothing. Three refusals within eight years can be reached only by Japan Inc. with the present list of requests, so only its card and its pages mention the rule.
3. **Art.** 76 of the 169 pages show a picture of their own; the rest keep a general one, because the mod has nothing that shows their subject. Most wanted: twenty portraits (every person shows one silhouette), nine super event pictures for the endings, and report pictures of a chip factory, a memory chip, a supercomputer, the Apollo guidance computer and the Shuttle, a Japanese electronics works, a Xerox Alto, a cellular telephone, a trading floor, and the laboratories of Cambridge, Massachusetts. A new photograph needs a free licence and a line in the credits.
4. **The focus branch in the game.** The places of the five roots were chosen from a survey of the trees' coordinates, not seen in the game: open one tree of each decade and one alternate president's tree and look for an overlap. `focus_lint.py` was not run on the branch (its cache does not exist on this branch and takes long to build); the unit tests cover the branch instead.
5. **Congress in the game.** Pass one technology bill, defeat one, call in a favor, and see the next bill in the queue begin. Queue both 1984 bills behind another vote.
