# Stalin tree refactor draft (focus-tree-experiments)

A design draft, not game code. It shows how `SOV_Stalin` (1949-05-23 to Stalin's death on 1953-03-05) would look under the rules in `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md`. Open `stalin_tree_draft.html` in a browser: it mimics the focus screen, and every node has a tooltip.

## Files

| File | What it is |
|---|---|
| `data.py` | Every node: position, cost in days, prerequisites, exclusives, date floor (`f`) or deadline (`u`), effects, the current focuses it replaces (`w`), objectives with sample progress (`obj`), links to other countries' content (`lk`). |
| `sched.py` | Walks the historical path (`ORDER`) day by day, fails if a dated focus starts more than 35 days late, misses a deadline or runs past Stalin's death; writes `data.json`. |
| `build.py` | Builds the page from `template.html`, `data.json` and `tables.js`. |
| `tables.js` | The page's tables: history turned into events, focuses moved after 1953, defects found. |

Rebuild: `python sched.py && python build.py` (Python 3, no packages).

## The design

- **Objectives, not clicks, for the plan and the army.** The existing Five-Year Plan (`SOV_50s_Industry.txt`, 13 objectives) is kept as it is. The military becomes the Arsenal of Socialism with the same shape: a root, five themes (army, air force, air defence, navy, the People's Democracies' armies), two objectives each, and a capstone (A Joint Command) that sets the flag the Warsaw Pact focus reads after 1953. Objectives cost no focus time.
- **Readable progress.** Each objective condition shows current against target in its tooltip (scripted localisation fed by one monthly counter), a Plan Fulfilment inlay (same technology as the Presidium panel) lists every open objective, and a met target sends the player a local news event.
- **A full clicked tree for politics and foreign policy: 73 focuses**, about 32 on one playthrough. Politics: Court and Succession (Presidium factions), Ideology, The Organs. Foreign: Germany, East Asia, the bloc and Yugoslavia, the southern flank, the West and the UN.
- **Foreign policy answers other countries' content.** 16 focuses in other families already send the USSR an event (GDR reparations, the PRC treaty proposal, Kim's request for war support, the Viet Minh journey, Polish credits, Yugoslav overtures, KMT and Tudeh off-history requests...). They stay events; Soviet stance focuses decide the answers. Situational focuses open on flags other content sets (`korean_war`, `korean_war_north_victory`, `ROC_Victory`, `Germany_Unified_Neutral`, the Iranian flags, France loading `FRA_SOV_50s`).
- **History stays on its dates.** Fixed-date history (RDS-1, the Khabarovsk trials, Operation North, Turkey in NATO, the Note's rejection, the Don-Volga Canal, Rokossovsky to Warsaw...) fires as events. The historical path of 32 clicked focuses reaches all 18 dated focuses on time and ends 66 days before Stalin dies.

## What the audit of the current files found

- 113 focuses in the Stalin tree and its three shared branches, averaging 25 days; 26 of the tree's 65 focuses cost 6 days or less, the 19th Congress costs 0.
- About 15 focuses dated after March 1953 (Warsaw Pact, Austria, 20th Congress, Belgrade Declaration...).
- Three Turkey focuses with empty rewards; flat money in four focuses; `Volunteer_Allowance` (removed system) in the 64th Corps; Finland put in the sphere with `set_variable` instead of the sphere effect; 20 of 65 focuses with `ai_will_do`.
- In the plan, World Peace Council is the only focus without a bypass (moved to foreign policy in the draft); the plan's objectives hide their progress behind `hidden_trigger = { always = no }`.

## Not done or not checked

- No game files changed. Building it means: the Arsenal objectives, the bloc objectives, the progress counter and inlay, and the partner events reading the Soviet stance flags (shared-file changes in other families).
- Objective trigger names are proposals; check them against the engine. Progress numbers are samples.
- Event names come from localisation; their current options were not read.
- Nothing was tested in game.
