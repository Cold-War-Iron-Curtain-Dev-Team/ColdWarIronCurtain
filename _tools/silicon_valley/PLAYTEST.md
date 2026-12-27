# Playtest: The American Technology Base

About fifteen minutes. Nothing here has been run in the game before, so note anything that looks wrong, however small.

## Before you start

1. Start the game with `-debug` (launcher, game settings, or the Steam launch options).
2. Pick the United States. Leave the rule **The American Technology Base** on.
3. The test decisions are under **Decisions**, in the debug category; each begins with **DEBUG Technology Base**. They cost nothing and are not offered outside debug mode.

## 1. The 1949 start (five minutes)

| Do | Look for |
| --- | --- |
| Before unpausing, take **write the board to the log** | Nothing visible. This is the most useful line for checking the numbers |
| Open the politics tab and press **Technology Base** | The window opens; the bars of the meters and sites are filled to different lengths |
| Turn through all seven pages, and the second side of **The People** and of **The Docket** | No text runs out of its box; no button shows where a card says nothing can be done |
| Raise one lever | Attention falls by 1; the button then waits a year |
| **run one month**, twice | Nothing breaks; meters move by up to 2 |

## 2. Pages (four minutes)

| Do | Look for |
| --- | --- |
| **send the next court page**, five or six times | The last lines of each page speak of the president or his party. No square brackets or `$` signs in the text |
| **every firm an ally**, then **send the next firm decision** | A page with two answers |
| Send another and **do not answer it**. Unpause for three weeks | It answers itself. Then The People, second side, must not still say "Awaiting Washington's answer" |
| **open the next crisis**, then **weather the open crises** | A newspaper page, a clock in the decision list, then a report; the clock goes away |
| **open the next crisis**, then **lose the open crises** | The same, with the loss |

## 3. Congress (three minutes)

| Do | Look for |
| --- | --- |
| Let another bill reach the floor, then **queue the two new bills** | Each waits its turn; the second begins after the first is voted on |
| With one of them before Congress: **every firm an ally**, **too few House votes**, then **Call in a favor** on The Firms | House votes rise by 22, that firm's Standing falls by 15, and its button goes dead for this bill |
| **enough votes to pass**, and let the vote finish | The Docket, second side, says Passed |
| **too few House votes** on the next bill | The Docket says Defeated |

## 4. The ending and the 1980 start (three minutes)

| Do | Look for |
| --- | --- |
| Fill Attention, then **send the next story page**, a few times; take the second answer | The card on The People tells what happened; Attention falls |
| Save. **close the board on the next ending**, nine times | A super event and a page for each |
| Start a new game from the 1980 bookmark. Before unpausing, **write the board to the log** | The Docket shows the earlier laws as Passed |
| Play three months, then write it again | The meters have not jumped |
| Finance tab, foreign investment, Electronics | 18 companies in nine rows. After a month, the decisions to nationalize Hewlett-Packard, Texas Instruments, Digital Equipment and Intel are there |
| Open the national focus tree | The technology branch stands clear of the other branches. If you have time, look at one tree of each decade |

## Afterward

Close the game, then run

```powershell
python -B _tools/silicon_valley/read_log.py
```

or ask Claude to read the logs. Do it before starting the game again, because a new session overwrites them.
