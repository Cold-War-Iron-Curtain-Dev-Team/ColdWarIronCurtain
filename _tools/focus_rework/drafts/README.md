# Focus tree drafts

Design drafts made with the method in `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md`. Each folder is one tree; open its `*_tree_draft.html` in a browser (it mimics the focus screen, every node has a tooltip). No game files are changed by these.

| Draft | Period | Clicked focuses | Objectives |
|---|---|---|---|
| `burma/` | 23 May 1949 to 2 Mar 1962 (BRM, U Nu) | 109 | 17 |
| `bcp/` | 23 May 1949 to 1 Jan 1960 (Burmese Communist Party) | 59 | 34 |
| `bcp60/` | 1 Jan 1960 to 1975 (Burmese Communist Party) | 74 | 34 |
| `yansa/` | 23 May 1949 to spring 1961 (KMT remnants in Burma) | 56 | 34 |
| `yanvic/` | 1951 to 1962 (off-history: a KMT Yunnan) | 56 | 34 |
| `vin/` | 23 May 1949 to 1960 (VIN, political half and VIN_FORPOL moves) | 118 | 0 |
| `prc80/` | January 1977 to October 1992 (PRC, new tree after PRC_70s and at the 1980 start) | 154 | 28 |

The Soviet and Romanian drafts this method came from are on branch `focus-tree-experiments`.

## Making a draft

1. Audit the current tree: focus count and days, cost spread, `ai_will_do`, empty rewards, dated focuses, defects (`../focus_lint.py` helps).
2. List what other content asks of the country (`grep -rnE "<TAG> = \{ country_event" common events`) and the world flags it should react to, including the other drafts' focuses that reach it.
3. Copy a draft folder. In `data.py`, one `n(...)` per node: objectives (`cost 0`, `obj=[[label, sample, target]]`) for the plan and the army, clicked focuses for politics and foreign policy, `lk` for links to other content, `was` for the current focuses each replaces. At the end set `START`, `END`, the AI's historical `ORDER` and the page text in `META`.
4. `python sched.py <draft>` walks the historical path and fails if a dated focus starts more than 35 days late, a deadline is missed or the path runs past `END`. Fix the order or costs until it passes.
5. Fill `tables.js` (history turned into events, focuses moved later, defects, partner requests, world flags), then `python build.py <draft>`.

Python 3, no packages. `template.html` is shared by every draft.

## Shape check

`python shape.py <draft>` fails any clicked branch that is a straight line: longest run of only-children above 2, fewer than 2 focuses per row, or no merge (a focus needing two parents). The rule is "Wide, not long" in the swarm prompt. All drafts pass.
