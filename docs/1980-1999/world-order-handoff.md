# The 1992 diplomatic register

[Phase 1](01-world-order.md) · [Union Treaty](union-treaty.md) · [Observer guide](../../_tools/observer_1980/README.md) · [Phase 2](02-powers.md)

Open **Diplomatic register** under Decisions after the first monthly review from January 1992 onward. Hover over a government to read the current leader, party, constitutional position, faction, account claims, treaty votes and economic policy. A confederate can conduct diplomacy independently while retaining a vote in the Union.

The review waits for negotiations and the Soviet player's choice of successor to finish. If a surviving Union later breaks up, foreign governments decide whether to send a delegation to Russia. The change of address grants no second industrial programme.

## Four traces for both campaigns

The 1949 campaign needs its own sequence from Solidarity to Russian sovereignty. The 1980 campaign uses its dated administrations and campaign rules. Both enter the same review. The results below come from running the treaty and handoff scripts against controlled inputs. The exercise starts at the treaty vote. It does not establish how often either campaign will reach it.

| Treaty input | Constitutional result | What to inspect in 1992 |
| --- | --- | --- |
| Russia gives a final refusal | Russia receives the residual command and Moscow. The other independent governments retain their own mandates. | Alma-Ata participation, temporary staff service, the Tashkent signature and Lisbon succession are separate. Kyiv can refuse one and accept the others. |
| All administrations accept a federal or confederal text | Each participating republic keeps its government. Federal members share defence. Confederates retain independent diplomacy. | Check the assessment in the Union Treaty panel and compare it with the membership shown here. A confederate receives no invitation as a former member. |
| Russia, Kazakhstan and Belarus sign while Ukraine exits | A three-member Union survives. Ukraine can keep Sevastopol and settle its accounts and freight terms separately. | Kyiv can accept through freight, decline basing and retain its election. A later breakup excludes the earlier departure from the inheritance table. |
| A centralized text wins three or more signatures including Russia, or earlier policy stops the crisis | The review records a centralized settlement or an intact government respectively. | Check for a Warsaw command with an actual external partner. A host may reject support. Loss of faction leadership alone never establishes Russian succession. |

The accelerated 1949 run checked the dissolution route and the votes on its successor agreements. The 1980 run checked a three-member federation, partial exit, a rescue ballot and later dissolution. The 1980 register showed Boris Yeltsin in both Russian governments and independent Ukraine retaining Crimea and Sevastopol through the handover. The centralized and confederal cases above remain script tests.

## Who pays and who consents

- **Washington** can convert defence plants for two years, trading military output for civilian construction, or retain procurement. Conversion costs additional public support if a functioning Warsaw command still links Moscow to outside allies.
- **Beijing** can authorize provincial trials or insist on delivery quotas. A surviving Soviet government with retained enterprise earnings strengthens the case for trials. This choice leaves party leadership and national focus progression alone.
- **Warsaw and the German government in Bonn** can fund a common freight office. Either may decline and return later. Two approvals activate the benefit. A confirmed frontier, withdrawal obligations and a continuing Warsaw command influence the two AI decisions differently.
- **Moscow and the hosts** can negotiate a maintenance grant under a continuing Warsaw Treaty command. Each offer costs 15 political power. A host that accepts receives three treasury units from Moscow and a year of exercises. A scheduled departure, withdrawal or loss of the common command prevents payment.
- **Independent republics** can accept a two-year freight agreement whatever their defence position. A government that exits later can use a standing offer in Decisions. War, readmission or the disappearance of the partner ends the benefit on the next monthly check.

## Agreements after dissolution

| Window | Authority and consequence |
| --- | --- |
| January–May 1992 | Commonwealth participants can second officers. Russia and at least one willing partner must cooperate. The staff benefit lasts a year. |
| From 15 May 1992 | Russia, Armenia, Kazakhstan, Kyrgyzstan, Tajikistan and Uzbekistan can sign the Tashkent agreement if they joined the Commonwealth. Mutual guarantees require both signatures, peace and compatible faction membership. The game represents the commitments as bilateral guarantees with Russia. Nobody is transferred into a new faction. |
| From 23 May 1992 | At Lisbon, the United States and four participating successors must all consent. Any delegation may reserve its signature and later lift the reservation for 25 political power before 5 December 1994. A missing or ineligible successor prevents the five-party agreement. |
| Autumn 1993 | Georgia can consider Commonwealth participation. Georgia, Azerbaijan and Belarus can then consider Tashkent under the same eligibility rules. |
| 1994–95 | Independent Belarus holds a presidential election and a referendum under its own authority. A historical transfer already recorded in July prevents a second election. London, Washington and Moscow must all authorize the Budapest offer after Lisbon. Each of the three eligible recipients may sign separately. The assurances grant a national spirit and no automatic military intervention. |
| April–May 1999 | Each signatory decides on extension. Only mutually renewed pairs keep the treaty guarantees. Earlier guarantees outside this system are preserved. |
| December 1999 | A positive Belarusian referendum permits negotiations with an independent Russia. Both governments must approve the Union State. Neither is annexed. |

Opening dates follow the [Collective Security Treaty chronology](https://en.odkb-csto.org/30-let-odkb/istoriya/) and [START succession record](https://1997-2001.state.gov/global/arms/factsheets/wmd/nuclear/start1/starteif.html). The [Lisbon text](https://1997-2001.state.gov/global/arms/starthtm/start/lisbon.html) identifies the five parties. The UN registers separate Budapest instruments for [Ukraine](https://treaties.un.org/Pages/showDetails.aspx?objid=0800000280401fbb) and [Belarus](https://treaties.un.org/Pages/showDetails.aspx?objid=0800000280338ba9). Conference windows, the staff vote, the funding terms and the AI weights are gameplay choices. The arms agreements model diplomatic obligations. They do not transfer weapons or edit stockpiles.

## Handoff to later content

Read the [live conditions](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_World_Order.txt) before using the [conference effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_World_Order.txt). The flags recorded at the first review describe that moment. Membership, diplomatic independence and the existence of a common command can change later.

- Use `cwic92_russian_succession` for a completed Russian handover, `cwic_ut_member_now` for a Union vote, `cwic92_separate_republic` for an independent former partner and `cwic92_external_command` for a Warsaw Treaty command with a partner outside the republics.
- The global Lisbon flag means all five agreed. The global Budapest flag records the first signed memorandum. Check `cwic92_assured` on the particular government. Check current bilateral guarantees as well as the original Tashkent signature.
- For replays, save before the fifth Lisbon reply, between the Budapest offers and answers, and before expiry in May 1999. Compare political power, treasury balances, national spirits, control, command membership and the country played by each person after reload.
