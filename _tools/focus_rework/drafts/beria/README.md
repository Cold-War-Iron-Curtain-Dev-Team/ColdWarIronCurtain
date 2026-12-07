# Beria tree refactor draft (alternate history, 1953 to 1966)

Beria in power from Stalin's death (5 March 1953) to the XXIII Congress. Open `beria_tree_draft.html`.

## Sources

- The team's outline `Beria Tree.drawio` (Google Drive), both pages: 160 nodes on page 1 with the Four Forces mechanic notes, the clean tree on page 2. Its clicked focuses keep their names, links and layout here.
- `SOV_Troika.txt`: the pro-Beria path (amnesty, Korenizatsiya, Delay the Presidium's Countermeasures ... Declare State of Emergency) was the entry; it is now shelved (unchanged, no longer reachable). Its ideas and `russian_opinion` are reused.
- `SOV_Beria_Malenkov.txt`: economic and détente content folded into the plans and the 1953-59 foreign branch.
- `SOV_Beria_New.txt`: the debug-only skeleton of the same outline; superseded.

## The design

- **Two chapters, two trees.** Chapter 1, the power struggle (March 1953 to the XXI Congress, January 1959); chapter 2, Beria's Union (to the XXIII Congress, spring 1966). The swap happens at the XXI Congress.
- **The Four Forces drive the clicked tree.** MVD power (four levels) and the irritation of the Army, the People and the Party. Each clicked focus states how it moves them. At End State of Emergency and at the XXI Congress, two or more irritated forces bring Zhukov's coup, which loads a new coup tree (the outline's four revert focuses). Analyze and Fund Son's Projects become decisions.
- **Three objective plans with the Five-Year Plan's shape:** the Armed Forces 1953-65 (ground forces, rocket forces, air defence, ocean fleet, MVD troops: the Army is calmed by the first four, the MVD theme raises MVD power), the Sixth Five-Year Plan and the Second Seven-Year Plan, made from the outline's 28 economic focuses.
- **Foreign policy 1953-59 added** (the outline's foreign branch starts in 1959): the Korean armistice, the German question (sell the GDR or stand by Ulbricht), the letter to Ranković, Geneva, Beijing, Austria, the Warsaw Treaty, Japan. Linked to the GDR, Yugoslav, Korean and Chinese trees, the Malenkov tree's détente flags and the Stalin and Romania drafts.
- **No historical path:** the timing check walks the AI's default path (`from_drawio/autoorder.py`): 93 focuses, every dated focus within 35 days, ending at the XXIII Congress.

## Rebuilding

`from_drawio/` turns the outline into nodes: `parse_drawio.py <file> parsed.json`, then `gen.py parsed.json ann.json` prints the clicked nodes (`ann.json` holds this draft's costs, choices and force changes per focus), and `autoorder.py data.py START END` prints the default path. Then, from `drafts/`: `python sched.py beria && python build.py beria`.

## In game (first pass)

`to_game.py` writes the game files from `data.py` (run from `drafts/`: `python beria/to_game.py "../../../Cold War Iron Curtain"`; it overwrites its own files only):

- `SOV_Beria_Struggle.txt` (chapter 1), `SOV_Beria_Union.txt` (chapter 2), `SOV_Beria_Plans.txt` (the three plans as shared focuses), `SOV_Zhukov_Coup.txt`.
- The Four Forces: variables `SOV_beria_mvd` (1-4) and `SOV_beria_army`, `_people`, `_party` (0-3), effects in `SOV_Beria_Forces_Effects.txt`, the check trigger in `SOV_Beria_Forces_Triggers.txt`, the Four Forces decision category (Analyze, Fund Sergo's Projects).
- Events `sov_beria.1` (housing), `.2` (Zhukov's coup, loads the coup tree), `.3` (XXI Congress, loads chapter 2); localisation in `SOV_Beria_l_english.yml`.
- `events/SovietUnion_Historical_Events.txt`: Stalin's death (`soviet_leader_change.1`, first option) now makes Beria leader with State of Emergency, starts the Four Forces and loads `SOV_Beria_Struggle`.
- `SOV_Stalin_tree.txt`: the Troika shared focus is commented out, so the old Troika tree is shelved. `SOV_Troika.txt` is back to its original text.
- The Austrian State Treaty focus now opens with the Moscow Memorandum (15 Apr 1955), so it no longer collides with the Warsaw Treaty.

## Not done or not checked
- Descriptions are draft text (the focus's effects), partner events are flags and opinion only (no answers in other trees yet), objective rewards are modest placeholders, and the Four Forces have no GUI meter (the Analyze decision shows them).
- Force changes per focus, objective targets and the 1953-59 foreign branch are this draft's proposals on top of the outline. Progress numbers are samples. Nothing was tested in game.
