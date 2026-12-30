# Drug Policy campaign checks

## Manual US playthroughs, 30 December 2026

Tested the working tree on `feature/war-on-drugs` based on `dbf18b37fd`. Open both US bookmarks separately in the Windows game at 1440 × 900. Use an isolated profile, allow at least 24 GiB of available RAM and commit headroom per launch, and leave the game speed unchanged. The only additional mod for this pass was a passive daily logger. All choices were made through the interface.

| Bookmark | Steps to repeat | Observed result |
| --- | --- | --- |
| 23 May 1949 | Inspect Congress, try drafting both bills, then choose community visits in Letters from Lexington. | 96 seats (55 D, 41 R). Neither territory has senators. Both bills stayed locked. The June 3 save has five clinics, $2m in prevention, $0m in treatment grants and file 2000. |
| 1 January 1980 | Check statehood, fund Miami with $1m, draft reform, propose $12m, select diversion, accept the $10m cap and call the House. Skip lobbying and amendments. | 100 seats (58 D, 42 R). Alaska split, Hawaii Democratic. No statehood bill or legacy request in 33 daily readings. The prior run lost 50 days to statehood. |

In 1980 the House counted down from 15 to 1 on January 1–15. January 16 was the regular queue interval. The Senate counted down from 15 to 1 on January 17–31. Both versions specified $10m. The President had the bill on February 1 and signed on February 2. The February 3 save recorded 253 House and 58 Senate supporters, zero lobbying, two enacted measures, eight Miami admissions, zero elsewhere and hospital file 2090.

Checked all seven tabs in each start, the office tooltips, the Politics summary and the centered chamber map. On the first pass Congress could show one fewer day than Laws. After correcting its display, reloading the January 21 Senate save showed 12 days on both panels. They agreed at 11 and 10 over the next two daily updates. The earlier full vote used the same legislative timers. The correction changes only the displayed time.

After fixing the missing partisan-lean label, I also reloaded the January 21 and June 3 saves in the same session. Both state panels agreed with their tooltips. Alaska and Hawaii had no Senate delegation in 1949. The June cabinet record retained the Lexington response.

These checks cover fresh bookmark initialization and reloads of both campaigns. Existing saves with an active statehood bill have no migration. The 1949 campaign did not run through 1959. The 1980 vote did not exercise conference, veto or override. A logging expression for senator slots produced warnings in the original 1980 test profile. Direct save inspection independently verified both delegations. The logger omitted those expressions on subsequent runs.

## Earlier observer runs, 29 December 2026

Tested the content in `ef7143a9ca` on 29 December 2026 with the Windows HOI4 executable at game revision `0f3f565d9`. The [observer instructions](README.md#isolated-engine-check) reproduce the checks. Each run used a fresh local profile, the CWIC mod from this branch and a disposable US observer overlay with a single bookmark. The two runs were sequential. The observer started with at least 24 GiB of available physical memory and commit headroom after allowing for other games still loading.

### Normal calendar

| US bookmark | First daily check | First monthly decision recorded by the AI | Result |
| --- | --- | --- | --- |
| 23 May 1949 | No Controlled Substances Act, $0m grant ceiling, 23 market slots | 1 June 1949, Letters from Lexington. Keep the teams at the two hospitals. | 12/12 checks and monthly decision passed |
| 1 January 1980 | Act and DEA active, $10m ceiling, first schedule entry set to I, 23 market slots | 1 February 1980, Who is missing from the hospital count? Keep the existing series comparable. | 12/12 checks and monthly decision passed |

Both starts recorded exactly one entry in the cabinet archive by the first monthly check. The test did not choose the response or call the historical dispatcher directly. Launch to the last check took about 14 minutes and 35 minutes respectively. Other games shared the machine, so these times do not measure the cost of this feature.

### Accelerated grant and reporting checks

Only after the historical choice did the overlay take control. In 1980 the ordinary congressional floor was occupied. The test released it in the disposable profile and logged `FLOOR`. Both profiles then used fixed support and accelerated voting timers. A simulated competing bill held up the Senate request for four daily calls. This tests the pause and resumption of a vote, without measuring a regular bill's full duration.

Both tests verified that a second initialization preserved the ceiling, the House and Senate stages advanced correctly, and the bill took effect. The grant test isolated prevention and research spending. The fixture produced 239 House and 54 Senate votes, $6m reallocated out of a $10m grant, and $4m in new charges. Admissions were 48 in the south and 32 in the rest of Florida. Cutting staff to one reduced service capacity to two. The Miami comparison used a separately read state sample plus the metro adjustment. Both tests found a positive metro population and a national total greater than the sum of the listed cities.

Selected game log markers, with clock prefixes omitted, follow. `METRO` gives expected and observed index, then the city and national population estimates in thousands. These are model outputs.

```text
CWIC_WOD|MONTH|PASS|1949|2001
CWIC_WOD|METRO|18|18|325.18274|151081.065
CWIC_WOD|STATE|12|10|239|54|2|0.004|6|48|32

CWIC_WOD|MONTH|PASS|1980|2091
CWIC_WOD|FLOOR|722750
CWIC_WOD|METRO|37|37|2521.15612|239437.105
CWIC_WOD|STATE|12|10|239|54|2|0.004|6|48|32
```

### Limits and other checks

The final observer runs exited successfully with no failed checks and no error log matches for `CWIC_drug`, `cwicdrugs` or `wod_`. The wider game still logged diagnostics, including equipment, front and resource exchange assertions. Earlier attempts exposed invalid state-variable reads and a negative remainder. The final runs exercised the fixes. A preliminary 1980 load was stopped by the memory guard.

All 28 offline tests passed. They include both orders for all 31 additional historical decisions, the 1960 licensing prerequisite, Mexican consent and the effect of the 1986 and 1995 proposals on the legislative draft. All nine generated files matched their sources. The layout check found no fit failures in 743 text samples across 252 boxes. The 1980 script checker reported zero errors.

These observer runs covered the opening month and an accelerated grant scenario. The later manual runs above cover the interface and ordinary legislative timing. The remaining years and long-term budget balance still need playtesting.
