# The race for the White House, 1988–1996

[Phase 2 roadmap](02-powers.md) · [Campaign checks](checks.md)

Play the United States from 23 May 1949 or 1 January 1980. Stay independent with a conservative, Social Democratic or centrist government. The first filing event opens on **2 September 1987**. The next two filing seasons open in September 1991 and September 1995.

## Try a divided Democratic primary

1. File Trump as a Republican in 1987, let Biden withdraw and give Bush the organizing help. If Trump loses in the primaries, his contacts stay in the Republican Party.
2. In September 1991, have Trump break with the Republicans and sign the mayors’ compact. Enter Biden on the Democratic side. Clinton is also competing. Trump pays 15 political power and loses three blocs for crossing the aisle. Biden pays 10 power to face the press and brings three blocs from his withdrawal.
3. Save before the organizers commit. Back Biden in one run and Trump in another. After the early contests, decide who gets the industrial endorsement. Try giving it to the runner-up to force a floor fight.
4. Use the September decisions to help the opposing party in one run. Check the president on 19 January and again on 20 January. A national loss leaves a former nominee with two blocs for a comeback. Only an election victory counts against the term limit.

## Campaign calendar

| Window | What can change |
| --- | --- |
| 2 and 23 September of the preceding year | Trump can sit out or file with one party. A Democratic run starts with a jobs pledge. A Republican run starts with a demand for allied contributions. Biden can withdraw or enter as a Democrat. A sitting or former president answers for a different record. |
| 15 November through 24 February | In **The race for the White House** decisions, spend 15 political power per party to send organizers to one campaign. Each gains ten blocs. |
| 25 February | Iowa and New Hampshire give each leading candidate three blocs. Trailing Trump or Biden campaigns may withdraw and send three blocs to the leader. |
| 16 March | The Southern count adds two blocs apiece to active campaigns for Gore, Jackson, Robertson and Buchanan. Check the standings before committing the spring endorsement. |
| 25 February through 14 July | A jobs compact costs 25 power and delivers thirteen blocs to one candidate per party. It replaces a defense pledge. |
| 15 July | Each convention nominates its leader. A margin under six blocs lets the runner-up bargain for the ticket at a cost of 15 power and two autumn campaign points. An unsuccessful finalist in a close convention retains four blocs. |
| 10 September through Election Day | Spend 30 power on a turnout drive worth ten campaign points and 20 on a closing argument worth five. Each opportunity is available once nationwide. The two parties can split them. |
| 8 November 1988, 3 November 1992, 5 November 1996 | A late swing can give either ticket two points. The leading ticket wins. A tie goes to a toss-up. |
| 20 January of the following year | The winner takes office, gets the corresponding focus tree and answers for the campaign pledge. |

Blocs are an abstraction of delegate strength. Campaign points measure relative electoral strength. Neither scale represents a national percentage or a state-by-state electoral count. Perot competes for protest voters as an independent in 1992 and on the Reform ticket in 1996. His pressure depends on the deficit, trade, the incumbent’s record and the tickets. He cannot win the presidency in this installment. See the [1992 FEC returns](https://www.fec.gov/resources/news_releases/1993/19930114_ElectionResults.pdf) and [1996 FEC returns](https://www.fec.gov/resources/cms-content/documents/1996POPULARVOTESUMMARY_nOhmtpP.pdf) for the historical comparison.

## What follows a victory

Trump’s filing choices draw on his [1987 advertisements](https://www.washingtonpost.com/archive/politics/1987/09/02/between-the-lines-of-a-millionaires-ad/9c6db9c3-f7d6-4aa4-9ec4-a312feb2639e/). The Democratic break and all three alternative tickets are fictional. Newt Gingrich joins Republican Trump. Bill Bradley joins Democratic Trump or Biden. Biden’s first choice draws on [the withdrawal and Judiciary hearings](https://www.washingtonpost.com/archive/politics/1987/09/24/biden-ends-presidential-campaign/c0e07824-e9f9-4ca8-9cbe-5b1b63acc3b7/). The later contests draw on the record in the campaign, including the actual outcome of crime legislation.

An incumbent normally starts eleven blocs ahead of their baseline. War, a broken pledge, stability below 45 percent or a public mandate below 40 in the 1990s removes ten of those blocs. A strong incumbent who kept a promise gains three more. Trump’s two affiliations share one term count. Prior wins, including earlier alternate presidents, count when the next field forms.

A procurement pledge can go to Congress if the manufacturing bill is still available. A successful vote counts as delivery. Defeat or leaving it unresolved until the next filing season damages the incumbent. Direct procurement costs 35 political power. Defense negotiations cost 25. The 1996 winner revisits industrial commitments during the Asian crisis and allied contributions during the Kosovo debate. Those reviews leave military decisions to the existing foreign policy content.

## Automation and verification

Historical AI follows the Reagan succession through Bush–Dukakis, Clinton–Bush and Clinton–Dole when the preceding results support that path. An explicit AI election rule guides an eligible candidate through both stages. A human USA controls its own race. A third victory is barred even under an explicit rule. A save with a pending guided ballot from the earlier calendar keeps its president-elect. The 2000 centrist Trump option excludes a sitting Trump or a two-term winner. There is no new 2000 primary.

Run `python -B _tools/observer_1980/check_primaries.py` from the checkout. The test runner executes the [calendar](../../Cold%20War%20Iron%20Curtain/common/on_actions/CWIC_US_Primaries.txt), [effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_US_Primaries.txt), [events](../../Cold%20War%20Iron%20Curtain/events/CWIC_US_Primaries.txt) and [decisions](../../Cold%20War%20Iron%20Curtain/common/decisions/CWIC_US_Primaries.txt) with controlled choices and neutral polling swings. It cannot check the live user interface, engine scheduling or save serialization. For a game check, compare `CWIC US` lines in `game.log` at nominations, November and the oath. Inspect the vice president in Congress and verify the cabinet focus is reachable. Reload a save before each transition and check that it occurs once.
