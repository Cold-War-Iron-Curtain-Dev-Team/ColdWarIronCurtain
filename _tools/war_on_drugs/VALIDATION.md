# Drug Policy campaign checks

Tested the content in `ef7143a9ca` on 29 December 2026 with the Windows HOI4 executable at game revision `0f3f565d9`. The [observer instructions](README.md#isolated-engine-check) reproduce the checks. Each run used a fresh local profile, the CWIC mod from this branch and a disposable US observer overlay with a single bookmark. The two runs were sequential. The observer started with at least 24 GiB of available physical memory and commit headroom after allowing for other games still loading.

## Normal calendar

| US bookmark | First daily check | First monthly decision recorded by the AI | Result |
| --- | --- | --- | --- |
| 23 May 1949 | No Controlled Substances Act, $0m grant ceiling, 23 market slots | 1 June 1949, Letters from Lexington. Keep the teams at the two hospitals. | 12/12 checks and monthly decision passed |
| 1 January 1980 | Act and DEA active, $10m ceiling, first schedule entry set to I, 23 market slots | 1 February 1980, Who is missing from the hospital count? Keep the existing series comparable. | 12/12 checks and monthly decision passed |

Both starts recorded exactly one entry in the cabinet archive by the first monthly check. The test did not choose the response or call the historical dispatcher directly. Launch to the last check took about 14 minutes and 35 minutes respectively. Other games shared the machine, so these times do not measure the cost of this feature.

## Accelerated grant and reporting checks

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

## Limits and other checks

The final observer runs exited successfully with no failed checks and no error log matches for `CWIC_drug`, `cwicdrugs` or `wod_`. The wider game still logged diagnostics, including equipment, front and resource exchange assertions. Earlier attempts exposed invalid state-variable reads and a negative remainder. The final runs exercised the fixes. A preliminary 1980 load was stopped by the memory guard.

All 28 offline tests passed. They include both orders for all 31 additional historical decisions, the 1960 licensing prerequisite, Mexican consent and the effect of the 1986 and 1995 proposals on the legislative draft. All nine generated files matched their sources. The layout check found no fit failures in 743 text samples across 252 boxes. The 1980 script checker reported zero errors.

The in-game runs cover the opening month and the accelerated grant scenario. The remaining years, manual interface interactions, save and reload, ordinary legislative timing and long-term budget balance still need playtesting.
