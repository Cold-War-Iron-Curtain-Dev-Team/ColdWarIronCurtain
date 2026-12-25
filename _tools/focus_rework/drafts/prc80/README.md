# Post-Mao China draft (PRC, new tree `PRC_80s`)

China from the death of Mao to the Fourteenth Congress. Open `prc80_tree_draft.html`. The draft is built: see [Built](#built) for where the game differs from it. Rebuild from `drafts/`: `python sched.py prc80 && python shape.py prc80 && python build.py prc80`.

## Sources

`common/national_focus/PRC_70s.txt` (213 focuses) and its audit report, `events/PRC_Focus_Events.txt`, `events/PRC_provisional_events.txt`, `events/USA_1980s_ForPol.txt`, the USA 1980, 1984 and 1988 trees, `CWIC_1980_calendar_*.txt`, `CWIC_focus_tree_transitions.txt`, `history/countries/PRC - ComChina.txt`.

## The design

- **Events pick the winner.** Huairen Hall (6 October 1976), Deng's return (July 1977) and the Third Plenum (December 1978) set `PRC_post_mao_gang`, `_hua` or `_deng`. The AI follows history when historical focus is on. The tree loads in January 1977, or at once if the Gang wins.
- **Hua's interregnum, 1977 to 1978:** the Two Whatevers, the exams, the Ten-Year Plan. It ends on one fork, Defend the Two Whatevers or Practice Is the Sole Criterion of Truth, which decides the Plenum.
- **Deng, two branches.** Party and society: Democracy Wall, the Gang's trial, the verdict on Mao, one child, Strike Hard, Hu Yaobang's fall. The economy: Anhui, the zones, then Chen Yun's birdcage or the market, ending in the 1988 price panic.
- **Hua stays (off-history):** factories on foreign credit, Dazhai, and a debt crisis with three ways out (Tokyo, Chen Yun, Moscow).
- **The Gang (off-history):** the Shanghai militia, a revolt by the regional commanders sized by what the player did first, a second Cultural Revolution and three heirs. If stability falls below 25%, The Second Huairen Hall brings Deng back, so the branch is never a dead end.
- **1989, three endings to 1992.** Clear the Square (history: Jiang, sanctions, the Southern Tour), Zhao's dialogue (press law, unions, contested votes), or the 38th Army stays in barracks and the Party loses the capital. A count of things the game already tracks decides the size of the protests; it is in the panel under the Deng branches.
- **Foreign policy on every path:** two American stances answer the events Washington already sends; Tokyo, Taiwan, Hanoi, Cambodia, Moscow, the South-East Asian communist parties, Delhi, Seoul, Hong Kong and Macau.
- **Objectives:** the Four Modernisations (14) and the army with the 1985 million-man cut (14).
- **No new mechanic.** Factions are party popularity (`maoism` for the Whateverists and the Gang, `trotskyism` for the planners, `socialist` for the reformers, `Social_Democratic` for the democracy movement), reform is the existing economic axis, Moscow is the existing `PRC_Sino_Soviet_relations_bop`.

## Checks

`sched.py prc80`: 87 focuses on the historical path, all 68 dated ones within 35 days, ending 16 November 1992 (45 days of slack). The path waits on dates for 1,709 of 5,829 days (29%; the Burma draft is at 37%). `shape.py prc80`: all nine clicked branches pass. Checked in Chromium: no overlapping plates, no script errors. Nothing was tested in game.

## Open

1. **Tangshan at the swap.** Relief and rebuilding focuses in `PRC_70s` can be unfinished in January 1977. Proposal: an event finishes them for a player who started; the alternative is to carry the five over as shared focuses.
2. **Whose portrait, December 1978 to June 1981.** Hua was still Chairman and the 1980 start shows him; today the AI gets Deng at the Plenum. Proposal: Hua until Seventy Percent Right, with Deng as an advisor who has a leader's powers.
3. **Missing people.** Chen Yun, Li Xiannian and Yang Shangkun have portraits in the repository but no character. Zhang Chunqiao and Yao Wenyuan have neither; silhouettes until there is art.
4. **Size.** 154 clicked focuses, against about 120 in the plan: sixteen years at 35 to 75 days each left the 1980s empty at 120. First to cut if it is too many: Silkworms for Both Sides, The Beijing Asian Games, A Civil Code, Baghdad on Television, A Barefoot Doctor in Every Brigade.
5. **Numbers.** Costs, objective targets, popularity shifts and the 1989 score are proposals.

## Built

The tree is `common/national_focus/PRC_80s.txt` (182 focuses: 154 clicked, 28 objectives), with `events/PRC_post_mao.txt`, `common/ideas/PRC_80s.txt`, `common/scripted_effects/PRC_80s_scripted_effects.txt` and `common/on_actions/PRC_80s_on_actions.txt`. Every id, prerequisite, exclusive and cost was compared with `data.py`. Nothing was tested in game.

**Settled from the open list:** an event finishes Tangshan focuses that were started. Hua is shown until June 1981. Zhang Chunqiao and Yao Wenyuan have silhouettes. All 154 focuses stayed.

**Different from the draft:**

- *Twenty Seconds with Rajiv* is called *A Long Handshake with Rajiv*. The handshake lasted three minutes.
- *The war with Vietnam* is settled by events as a war of four weeks. A real war is one of the options, and no wargoal comes by itself.
- *The Cambodian Settlement* also opens from July 1989 if China backed the Prince.
- *Shoot the Commanders* and *Rotate the Commanders Again* need one of the three focuses before the revolt, and wait for the revolt to end.
- *The commanders' revolt* comes 110 days after the Gang wins, or 60 days later if the player waits. All three focuses fit in only if the player waits.
- *The Second Huairen Hall* can come again after eighteen months if the militia stops it. After *Shoot the Commanders* it needs stability below 15%.
- *Hua's path* has one event the draft did not: nine Politburo meetings in November 1980, unless Unit 8341 keeps watch.
- *Objective targets* come from the 1980 start: 77 levels of agriculture, 59 of industry and steel, 40 of power plants, 35 frigates and destroyers, 178 divisions. Goals the game cannot count (grain yield, months of consumer goods, universities) became technologies or spending levels.
- *Hong Kong and Macau* are handed over for human players too, if a declaration was signed.
- *`PRC_70s`*: eight focuses the new tree replaces close once the Gang is arrested or has won. Their ids stay.

**Not covered:** games where Mao does not rule in 1976 (Liu's line, the pro-Soviet line) stay on `PRC_70s`. If a rebel government wins a civil war it keeps its own tag. Its dated events then run weekly, and answers from other countries, which are sent to `PRC`, do not reach it.
