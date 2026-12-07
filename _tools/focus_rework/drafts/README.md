# Focus tree drafts

Design drafts made with the method in `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md`. Each folder is one tree; open its `*_tree_draft.html` in a browser (it mimics the focus screen, every node has a tooltip). No game files are changed by these.

| Draft | Period | Clicked focuses | Objectives |
|---|---|---|---|
| `stalin/` | 23 May 1949 to 5 Mar 1953 | 73 | 30 |
| `romania/` | 23 May 1949 to 5 Mar 1953 | 45 | 34 |
| `quadrumvirate/` | May 1966 to Nov 1987 (alternate history, two chapters) | 96 | 34 |
| `zhukov/` | Mar 1959 to Jun 1974 (alternate history: coup against Beria, two chapters) | 65 | 34 |
| `ustinov/` | Jun 1974 to Dec 1984 (alternate history, after Zhukov) | 53 | 34 |
| `andropov/` | Jun 1974 to Feb 1984 (alternate history, after Zhukov) | 52 | 34 |
| `zhemchuzhina/` | Nov 1961 to Apr 1970 (alternate history: neo-Stalinist coup after Zhukov) | 62 | 34 |
| `troika/` | Mar 1953 to Feb 1956 (historical succession: Beria arrested, Khrushchev against Malenkov; replaces SOV_Troika) | 69 | 34 |
| `malenkov/` | Feb 1956 to Jan 1988 (alternate history: the European Socialist Union, replaces SOV_Beria_Malenkov) | 142 | 34 |
| `beria/` | Jul 1953 to the XXIII Congress (alternate history, two chapters) | 118 | 51 |

## Making a draft

1. Audit the current tree: focus count and days, cost spread, `ai_will_do`, empty rewards, dated focuses, defects (`../focus_lint.py` helps).
2. List what other content asks of the country (`grep -rnE "<TAG> = \{ country_event" common events`) and the world flags it should react to, including the other drafts' focuses that reach it.
3. Copy a draft folder. In `data.py`, one `n(...)` per node: objectives (`cost 0`, `obj=[[label, sample, target]]`) for the plan and the army, clicked focuses for politics and foreign policy, `lk` for links to other content, `was` for the current focuses each replaces. At the end set `START`, `END`, the AI's historical `ORDER` and the page text in `META`.
4. `python sched.py <draft>` walks the historical path and fails if a dated focus starts more than 35 days late, a deadline is missed or the path runs past `END`. Fix the order or costs until it passes.
5. Fill `tables.js` (history turned into events, focuses moved later, defects, partner requests, world flags), then `python build.py <draft>`.

Python 3, no packages. `template.html` is shared by every draft.

## Shape check

`python shape.py <draft>` fails any clicked branch that is a straight line: longest run of only-children above 2, fewer than 2 focuses per row, or no merge (a focus needing two parents). The rule is "Wide, not long" in the swarm prompt. All drafts pass.
