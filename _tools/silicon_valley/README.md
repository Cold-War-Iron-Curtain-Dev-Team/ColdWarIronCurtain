# The American Technology Base (USA), 1949–2004

A USA minigame about Bell Labs, Silicon Valley and Microsoft. It is added beside the dated `USA_TECH` events and the alternate personal computer timelines and changes neither. A game rule, **The American Technology Base**, turns it off.

Status: the engine, the levers, the breakthroughs and the showdowns are written and pass the offline checks and the unit tests. Nothing has been run in the game. The screen is not built; the player uses the decision category.

## How to play

Open **Decisions → The American Technology Base**. The header shows four national meters, the three sites and the lever settings.

- **Meters** (0 to 100): Talent, Capital, Demand and Openness. Each drifts two points a month toward what the levers support.
- **Sites**: Bell Labs from the start, Silicon Valley from 13 February 1956, Microsoft from 4 April 1975. Each has Momentum, which drifts one point a month toward its own mix of the meters. Microsoft also has a hold on the desktop, which builds from August 1981 while its Momentum is above 50.
- **Levers**: six, each with three settings. A lever moves one step for 25 political power, at most once a year.

| Lever | Moves | Note |
| --- | --- | --- |
| Defense and space procurement | Demand | The top setting costs $300 million each January |
| University research grants | Talent | The top setting costs $150 million each January |
| Engineer immigration | Talent | The top setting costs 2% stability once |
| Antitrust posture | Openness | The top setting drags Bell Labs and Microsoft |
| Export controls | Openness, downward | |
| Trade stance toward Japan | Demand | From 1978. The 1986 showdown sets it |

A lever the Treasury cannot pay for in January falls back to the middle. Capital has no lever. It follows the dates of the record's venture laws (1958, 1978, 1979, 1980) and the crash of 2000 to 2002.

- **Breakthroughs**: 29 dated cards. When a card's date arrives its site lands it if Momentum meets the card's bar: a one-use research bonus, five Momentum and sometimes an office park. If not, the card waits a year and tries again (12 months of waiting, then the try in the month after). The third failure loses it, and for most cards a named foreign country gets the bonus.
- **Showdowns**: 13 dated pages from the 1952 transistor symposium to the 2001 Microsoft remedy. The first answer is the record's. An answer moves a standing offset on a meter or a site, and some answers decide whether a later page comes at all.
- **Reward**: one national modifier, at most +3% research speed and +10% office park construction speed with all three sites at 100.

An AI United States keeps every lever in the middle and takes the record's answers.

## Files

| File | Role |
| --- | --- |
| `common/scripted_effects/USA_Silicon_Valley_Board_effects.txt` | The hand-written engine: seating, the monthly pulse, meters, sites, yearly costs, the modifier |
| `common/scripted_effects/USA_Silicon_Valley_Board_showdowns.txt` | When each showdown page is sent, and what a late bookmark has already had |
| `events/USA_Silicon_Valley_Board_events.txt` | The showdown pages, with the source of each date |
| [breakthroughs.json](breakthroughs.json) | The cards: site, date, bar, research field, text, source |
| [build_board.py](build_board.py) | Writes the three generated files from the cards |
| [script_sim.py](script_sim.py) | A small interpreter that runs the board's own script files offline, day by day |
| [board_model.py](board_model.py) | Plays courses through the interpreter: what each lands and loses, the bars, the late-bookmark values |
| [test_board.py](test_board.py) | Unit tests on the script: both bookmarks, the seeded pages, the levers, the game rule, text keys |
| `common/decisions/USA_Silicon_Valley_Board_decisions.txt` | The lever decisions |

Generated, never edited by hand: `USA_Silicon_Valley_Board_breakthroughs.txt` (effects), `USA_Silicon_Valley_Board_breakthrough_events.txt` and `USA_Silicon_Valley_Board_breakthroughs_l_english.yml`.

## Changing things

To add or change a card, edit `breakthroughs.json` and rebuild. A card's `id` is its event number and must not change. A lost card's event is the id plus 100, so ids stay below 100.

```powershell
python -B _tools/silicon_valley/build_board.py
python -B _tools/silicon_valley/build_board.py --check
python -B -m unittest discover -s _tools/silicon_valley -p "test_*.py"
python -B _tools/silicon_valley/board_model.py
python -B _tools/silicon_valley/board_model.py --bars
python -B _tools/silicon_valley/board_model.py --tiers
```

`board_model.py` prints what eleven courses land and lose from 1949, and the record's course from the 1980 bookmark. `--bars` prints each card's bar beside its site's Momentum on the record's course and with three levers low. The bars were set about six points under the record's course, so that course lands all 29 cards. `--tiers` prints the late-bookmark values of `USA_sv_init` beside what the record's course reaches on that day.

A late bookmark is seated in two places that must agree with the record's course: the dated blocks of `USA_sv_init` (meters and sites) and `USA_sv_seed_showdowns` (pages already sent and the offsets their first answers left). After changing a formula, a bar or a first answer, run `--tiers`, copy the new values into `USA_sv_init`, and run the tests.

## What the model assumes

`script_sim.py` runs the script itself, so there is no second copy of the formulas. It knows only the words the board uses and stops with an error on any other. It assumes this about the game, none of it confirmed in play:

- The monthly pulse runs on the first day of each month, and a campaign's first pulse is the month after its start day.
- `date > X` is true from the day after X.
- An event sent by the pulse is answered the same day, after the pulse ends. An AI country takes the answer with the highest `ai_chance`.
- A variable keeps three decimals. A variable never set reads as 0.
- A year has 365 days.
- A check on another country or on a state is true; an effect on one is recorded and not run.

## Design values and sources

Every number of play is a design value: the meter targets, the weights, the bars, the bonuses and what each answer moves. The dates are from the record and were checked on 2026-12-26. Each card's source and a note on its date are in `breakthroughs.json`. Each showdown's are in the comment above its event.

These dates rest on one source or a search summary and may be corrected:

- 14 January 1949 and 24 January 1956 for the first Bell case. The years and the terms are confirmed.
- 23 June 1969 for IBM's separate software prices.
- 4 April 1975 for Microsoft's founding. Microsoft's own page gives only the year.
- 15 July 1994 for the licensing decree. One timeline gives 16 July.
- 23 July 1979 for the pension prudence rule. It was not part of the check.

Some figures in the showdown texts were not part of the check either: IBM's seven tenths of the market, the hundred thousand pages of its trial record, and the fifth of the Japanese market in the 1986 arrangement.

## The other line

This branch does not have the Venture module, the Sponsor's Ledger or `CWIC_Finance_Cash.txt`. They are on `cwic-game-test`. The engine is written for both:

- **Capital** reads the Sponsor's Ledger and the venture hub where they exist, behind guards. Without them it follows the record's dates.
- **Money** is paid through `cwic_change_money`. On a line with the finance cash helpers, change the two payments in `USA_sv_yearly` and the one in `USA_sv_pay_or_ask` to `cwic_fin_cost` and `cwic_fin_charge`. The interpreter stands in for `cwic_change_money` with one line of Python.

## Still to do

1. **Play it.** Both bookmarks as the United States: one lever change, one landed card, one lost card, each showdown both ways. One observer game for the AI's answers. Check that the category header fits its box and that the modifier shows a value.
2. **The screen.** A window with the three sites, the meters, the levers and the open showdown.
3. **Tie-ins.** Showdown text for the alternate personal computer timelines, and links to the Soviet technology-theft content.
4. **Balance.** One spending lever at its low setting loses every Bell Labs card. Lenient antitrust and strict export controls cost almost nothing. Both want a playtest before the numbers move.
