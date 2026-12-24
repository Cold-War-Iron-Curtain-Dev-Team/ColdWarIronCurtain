# Burmese Communist Party 1960s draft (BCP, `BCP_60s`)

Follows the BCP 1950s draft. Open `bcp60_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py bcp60 && python shape.py bcp60 && python build.py bcp60`.

## Sources

`common/national_focus/BCP_60s.txt` (122 focuses), `events/CommunistBurma.txt` (BCP.8 to BCP.15), `common/scripted_effects/Burma_Effects.txt`, and the partner trees that name the BCP (PRC_SOV_60s, TTM_70s, Shared_MLA_MQJ, INDIA_60s).

## The design

- **Still group 1 of the Burma struggle.** The struggle has no end date, so the 1960s party keeps the same levers. Thakin Soe's Red Flags (CPB) share index 1.
- **Objectives:** the People's Army (recruits, Chinese arms, base areas in the Yoma and the northeast, fronts, cadres) and the Liberated Areas (land, the rice and caravan levies, courts, schools, clinics). They replace 15 military focuses and most of the People's Republic economy.
- **The Line:** U Nu's last government, the coup (denounce or endorse the Burmese Way, as the NUF did), the 1963 peace parley (demand terms or accept, which can make the party legal), the Beijing returnees and the rectification campaign.
- **The Cultural Revolution:** the Red Terror or a softer line, the trial of Goshal and Yebaw Htay, the Red Guards, the army purge or not. Than Tun's death is an event whose odds read that fork. Thakin Zin follows, and the Red Flags are absorbed or left to Thakin Soe's capture.
- **The fronts:** the Karen Maoists, the Mon, the Kachin rising of 1961, Bo Mya's split, the NDUF programme, and off-history the National People's Liberation Army and a civil war that opens `BCP_Seize_Rangoon`.
- **The Northeast Command:** Beijing's backing after the 1967 riots, the 1968 crossing at Mong Ko, Kokang, the Chinese volunteers, the Wa hills, the opium question, Panghsang, and the loss of the Yoma in 1975.
- **Abroad:** the Sino-Soviet choice, Hanoi, the Thai and Malayan comrades, the Naxalites.
- **The People's Republic** stays off-history with the current gate (BRM gone, or the electoral win or Land to the Tillers ending) in 13 focuses.

## Checks

`sched.py bcp60`: 42 focuses on the historical path, every dated focus within 35 days, ending 43 days before the tree's end. `shape.py bcp60`: all six clicked branches pass.

## Open

- Accept the Council's Terms (a legal BCP) needs a way to dissolve group 1 that the struggle does not have yet (`BUR_resolve_integrate` is the nearest).
- Burma has no tree after 1962, so the Revolutionary Council side of the parley is an event, not a focus.

## Build report (BCP_60s built from this draft)

| # | Issue | Location | Fix | Status |
|---|---|---|---|---|
| 1 | 57 old focus ids deleted (11 merged into kept ids, 46 dropped); 43 new ids | `idmap.md` | Kept id is the first `was` id still free; loc keys of deleted ids removed in every language (BOM kept) | done |
| 2 | Draft placed C0 above R6 and N0 above X1a | `data.py`, `BCP_60s.txt` | The Cultural Revolution and Northeast Command branches pushed down until every prerequisite sits above (`rows=13`); N5 moved right half a column so it no longer touches N6 | done |
| 3 | New events `BCP_FP.25`–`.33`: R3 to BRM (the parley), N1 to PRC, D3 to KAC, each with accept/refuse results; `BCP_FP.34` hidden, rolls Than Tun's death from 24 Sep 1968 (90%, ×0.4 after Turn a Blind Eye) | `events/CommunistBurma.txt` | BCP.9 now fires from `BCP_FP.34`; Thakin Zin is promoted, and Ba Thein Tin after The Yoma Falls | done |
| 4 | New decision Tax the Caravans; the three 1950s decisions also open from the 1960s tree | `common/decisions/Burma_Conflicts.txt` | Collect the Rice Levy opens with The Liberated Areas root, because The Levy objective needs a levy before it completes; opening it at The Levy would deadlock | done |
| 5 | Open item "Accept the Council's Terms needs a way to dissolve group 1" | R4b, R6b | `BCP_go_legal`: group 1 integrated, a human BCP continues as Burma (decisions only after 1962) | done |
| 6 | Open item "the Revolutionary Council side of the parley is an event" | R3 | `BCP_FP.25` to BRM; the AI-only struggle gets hidden skeleton events `burma_struggle.27`–`.31` to 1975, and the struggle ends in 1976 | done |
| 7 | Draft fx without an existing lever (mountain attack, leader traits, supply, tech bonus) | AR2, AC, AB2, AW1, C1c, C5 and others | Army experience, political power, equipment or stability, per the build rules. "Friendliness up" for other groups is a front-level rise, as in BCP_50s | done |
| 8 | `focus_inspect` verdict is `revise` on fill ratio only (S4 0.14) | `BCP_60s.txt` | No prerequisite below its child; no overlaps. Left as drafted | open |
| 9 | New focuses reuse icons of deleted focuses and need art | the 43 ids marked `new` in `idmap.md` | Art pass | open |
| 10 | User layout pass: the Rectification Campaign checks the Students' Union in `available` instead of a prerequisite; the Cultural Revolution has no prerequisite and checks the Rectification Campaign in `available` | `BCP_60s.txt` | Kept; draft R6 pre is R5, C0 pre is empty | done |
| 11 | The People's Republic half assumed BRM gone and the Beijing Pact in place | `BCP_60s.txt`, `BCP_DRB.txt` | The 12 V focuses moved to `BCP_DRB` (x and y shifted to start at 0, ids kept); root no longer needs BRM gone; Join the Beijing Pact needs `beijing_pact` and a PRC faction leader; the Sino-Burmese pact takes either Join or Self-Reliance; rewards target ROOT so BRM can use the tree | done |
| 12 | Date gates that stood for nothing | `BCP_60s.txt` | Ten deleted; the Liberation of Burma checks `BCP_parley_offered`. Nine gates left for outside events. Draft floors mirrored; the path still ends 1975-04-19 (bound by the Yoma Falls gate) | done |
| 13 | Stay with Moscow led nowhere: the Beijing line opens the whole Northeast Command, the Moscow line nothing | `BCP_60s.txt` | Five-focus Moscow branch (M1–M5): the Embassy Channel, Moscow-Trained Cadres, the Legal Left, Arms by Way of Laos, Soviet Pressure for Talks; strength, de-escalation, political power and SOV opinion | done |
| 14 | `BCP_DRB` as its own tree would have dropped every completed BCP_50s/60s focus on load | `BCP_DRB.txt` | Made shared focuses (as `VIE_50s_Diplo.txt`), listed in BCP_50s, BCP_60s and MYR_50s with per-tree offsets; the root's `allow_branch` reads `BCP_drb_open`, set by `BCP_open_drb` (which no longer loads a tree) | done |
| 15 | The Democratic Republic had no economy or armed forces after the rebuild deleted ~30 such focuses | `BCP_DRB.txt` | Rebuilding the Economy (8) and The People's Armed Forces (9), shared like the rest of BCP_DRB; draft in `drafts/bcpdrb/` | done |
