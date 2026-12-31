# China and Taiwan, 1980–1999

This campaign runs on `development-branch`. It adapts the China changes from `post-mao-content` at `cae8b284bb3`. It does not require the separate world-order or U.S. election work.

## Playing Beijing

In a 1949 campaign, the succession after Mao determines which routes reach the reform tree. The 1980 start opens under Hua Guofeng with Deng's reform programme underway. The Central Committee displays political offices separately from the informal power of elders. Check **State Council and Central Committee** before intervening. The coalition, trust, command loyalty and provincial allies all matter.

- **Keeping Hu** costs 15 political power with eight provincial allies or a Youth League alliance and a reform majority. Otherwise it costs 60 and three points of party unity. His death remains a separate event.
- **The spring crisis** uses popular grievances and the party's response. A quiet spring opens the route to a commission handover, Pudong and the stock exchange without requiring the crackdown focuses. Arresting the elders opens a confrontation. Civil war requires repeated escalation, weak military loyalty and collapsing authority. Mediation remains available at the ultimatum.
- **After 1992** investment policy, the tax settlement and factory benefits remain playable under several governments. A continuing party government can review its secretary. A constitutional conference can change the executive without dictating the territorial settlement.

### Provinces and votes

Open **Provincial conferences** to compare support and controlled output. An experiment costs 30 political power. The next annual review compares output with the baseline. Successful trials provide evidence once. When economic simulation is off, political trials still count. A provincial grant can only be used once in each region. The budget is replenished by political choices.

The register covers 31 mainland administrations. Hainan remains with Guangdong until April 1988 and Chongqing with Sichuan until June 1997. Shanghai is state 613. Southern Jiangsu is 598. Both 606 and 1785 belong to Anhui. A district needs both ownership and control to contribute. A fully autonomous province can retain different local investment rules.

Each map district carries one delegate in this gameplay model. This gives geographically large regions more weight than population-based apportionment would. Hong Kong and Macau each reserve one seat. Six seats are reserved for Taiwan and its administered islands. A mainland centrist list cannot activate them. A settled region joins through a supplementary election. A sitting district keeps its original vote until the next general election.

An exceptional opening needs a quiet spring, dialogue or round table, an investment or electoral reform mandate, six provincial allies, trust above four, command loyalty above one and stability above 39%. It can open after 11 October 1992. The ordinary route reopens in 1994. A congress or parliament can form a ministry with a majority of filled seats. A presidential ballot selects the executive separately. The semi-presidential system also needs a ministry with confidence. A 45-day preparation period precedes the first poll. A full term lasts 1,825 game days from the actual ballot. Civil war, capitulation, loss of the capital or stability at or below 19% delays certification.

## Playing Taipei

The island campaign uses `CHI`. A mainland government controlling Beijing does not inherit the island succession. Existing Formosan and other alternate administrations keep their incumbents unless they make a new choice.

The Hsinchu science park enables a dedicated foundry. Decisions on opposition parties, martial law, the presidency and the Wild Lily movement determine the path to a direct election. Organizing in the counties can strengthen the opposition. Lee, Lien, Peng and Chen have conditional election paths. A restricted government can decline direct elections. The announcement names the winner after the result.

## The Strait and the handovers

Family visits and indirect trade can proceed without a political treaty. During a confrontation Washington decides its response independently. After 1991 either government can propose terms through **Across the Taiwan Strait**.

| Terms | Administration and representation |
| --- | --- |
| Mutual recognition | Separate governments and electorates |
| Confederation | Joint shipping council and separate treasuries |
| Federation | Playable Taipei, 70% of local receipts and six national districts |
| Unitary settlement | National administration absorbs the island government after the player role is resolved |

The provincial accounts use recorded state output as a proxy for revenue. Under federation the accounts attribute 70% to Taipei and 30% to the national treasury. Under unitary rule the national share is 65% with central control and 50% with devolved control. A district under occupation contributes neither receipts nor delegates. These figures do not move money between national bank accounts.

Each side approves the same numbered proposal. A vote can fail even after both delegations agree on a text. A party-led Beijing needs military loyalty and party or provincial backing. A cabinet in Taipei still under emergency rule needs a mandate above two and stability above 34%. An elected presidency requires public support. Returning the text preserves existing commerce. A human in Taipei may assume an unoccupied national office. Two human players retain their governments and cannot approve a unitary merger.

Hong Kong and Macau negotiate separately. The administrators can decline or request a year’s delay. Residents can ask for guarantees and representation. The transfer checks the administration and control again on the due date. Local subject governments remain playable. A late Macau agreement can therefore conclude in December 2000.

## Historical reference points

The historical sequence draws on the [U.S. Office of the Historian account of the 1989 crisis](https://history.state.gov/milestones/1989-1992/tiananmen-square), [the Southern Tour chronology](https://english.scio.gov.cn/featured/chinakeywords/2022-07/13/content_78321925.htm), [Taiwan's presidential archive](https://english.president.gov.tw/Page/86), [the 1996 election record](https://web.cec.gov.tw/english/article/21785), [Hong Kong's Basic Law preamble](https://www.basiclaw.gov.hk/en/basiclaw/preamble.html) and [the Macau Joint Declaration](https://bo.dsaj.gov.mo/bo/i/88/23/out01.asp?printer=1). The alternative constitutions, district weights, political thresholds and negotiated outcomes are game design choices.

## Maintaining the scripts

Run the following from the repository root.

```powershell
python -B _tools/observer_1980/build_china.py --check
python -B _tools/observer_1980/check_china.py
python -B _tools/observer_1980/check_scripts.py
python -B _tools/observer_1980/check_choices.py
python -B skills/cwic-prc-reform-validation/scripts/check_hooks.py . --allow-content
```

The engine requires named effects. Edit the shared logic in `_tools/observer_1980/China_effects.in` and run `build_china.py` without `--check` to refresh the generated section. The handwritten part of `common/scripted_effects/CWIC_China.txt` controls geography, timing and transitions.

Set `CWIC_PHASE1` to the root of a compatible world-order checkout to test its Beijing choice flags. The simulation reads the actual options in `cwic92.2`. The standalone campaign provides its own choice when the earlier briefing is absent.

### In-game scenarios

Run `_tools/observer_1980/native_china.py YEAR OVERLAY` with a fresh disposable mod overlay and the matching default bookmark. The helper writes test scripts only. Use a separate game profile for each run, historical AI and hands-off observation. Read every result in the game log. The completion marker alone does not indicate success.

| Arguments | How to reproduce |
| --- | --- |
| `1949 OVERLAY` | Start on 23 May. Check the inherited UN seat, force the Hua transition and inspect both outcomes of retaining Hu, the majority threshold, asymmetric powers and election preparation. |
| `1980 OVERLAY --transfers` | Enable monthly autosaves. Check the opening, map, parliament, Anhui trial and treaty. Move the two handover deadlines to 11 January in the overlay only. Compare local parties before and after the transfers. Keep the 1 February save. |
| `1980 NEW_OVERLAY --reload` | Resume a copy of that save with the matching default bookmark. Check the saved government, offices, trial and vote count. The test then releases Taipei, brings forward the second election, tries two treaty revisions, restores the federation and fills the new seats. |
| `1980 NEW_OVERLAY --reload --decade` | Continue the reload test. Restore an independent Taipei, move selected China calendar dates into February, seed the direct vote and check the succession, election, boundary changes and financial crisis. This does not accelerate other countries or the national focus timers. |

### Verification record

- The 1949 run passed all seven `CNTEST` checks. The 1980 transfer run passed all ten. After federation the government in Taipei remained under Chiang Ching-kuo. Hong Kong and Macau retained their own administrations. The electoral roll after the supplementary vote had 130 filled seats out of 130 eligible.
- All six `CNRELOAD` checks passed using a February save from an earlier test build. Zhao Ziyang, the trial and one ballot were present on load. The second election, rejection of a mismatched revision and the restored treaty completed with 130 filled seats and a majority of 66. The engine also reported errors in saved British aircraft upgrades.
- All six `CNLATE` checks passed. The accelerated calendar reached the Lee succession, Hainan and Chongqing changes, reform milestones, direct election and financial crisis. Lee won the seeded direct vote. Calling the crisis again left reserves and credit unchanged. The calendar exercise used the existing autonomous ports. The separate transfer run checked both handovers.
- The 20 campaign checks, 253 AI choice cases, four leadership integration checks and focus review passed. The final changes to island receipts and protection against obsolete parliamentary authority were verified in simulation after the game profile was prepared.
- The simulation covers term timing through 1999, lost and regained districts, federal and unitary remittances, a disabled economy, delayed handovers and two-human eligibility. The Phase 1 compatibility check reads the Beijing choices from a separate checkout.
- Outstanding checks include a continuous campaign to 1999, human interface and portrait review, a live two-player session, long-run AI balance and a game with all Phase 1 content enabled. Other game errors involving graphics, equipment, music and unrelated countries remain outside this campaign.
