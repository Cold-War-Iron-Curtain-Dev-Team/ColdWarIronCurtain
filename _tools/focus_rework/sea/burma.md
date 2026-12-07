# Burma: three trees, one struggle

The three drafts share one system: the Burma struggle (`Burma_Effects.txt`). BRM plays the government's levers (dialogue, amnesty, burmanize, sweep, frontier), the BCP plays group 1's (recruit, front, agitate, raid, aid), YANSA is group 11. Every clicked focus on the Union, fronts or hills branches moves the same meters; the endings (`BUR_ending_*`) are the shared scoreboard.

| Draft | Tree today | Focuses today | Clicked in the draft | Historical path | Objectives |
|---|---|---|---|---|---|
| `drafts/burma` | `MYR_50s` | 186 | 88 | 57 | 34 |
| `drafts/bcp` | `BCP_50s` | 122 | 59 | 31 | 34 |
| `drafts/yansa` | `KMT_Burma_50s` | 99 | 56 | 46 | 34 |

## Where the trees meet

| Moment | BRM | BCP | YANSA |
|---|---|---|---|
| 1950 | The KMT Crosses the Border (event) | Into the Pegu Yoma | The Battle of Tachileik |
| 1951-52 | Operation Bayinnaung | Talks with the KNDO | Operation Paper, Strike Yunnan, Ally with the Karen |
| 1953 | Complain to the United Nations | Against the Lost Army | Answer the Four Nations, The Evacuation Flights |
| 1956 | The 1956 Election (event) | A Clean Campaign / Intimidate the Voters | |
| 1958 | Govern with the NUF's Votes, Arms for Democracy | Prop Up U Nu, Refuse Arms for Democracy | |
| 1959 | The Sawbwas Renounce Their Powers | The NDUF | Mong Pa Liao |
| 1960-61 | The Boundary Treaty, Operation Mekong | Beijing Chooses Rangoon | The Second Evacuation / Across the Mekong |
| off-history | NUF government | People's Burma, War of Liberation | Shan State, Partition, Victory in Yunnan |

```mermaid
flowchart LR
  BRM[BRM: U Nu] -- Arms for Democracy --> BCP[BCP: Than Tun]
  BCP -- Prop Up U Nu --> BRM
  BRM -- UN complaint, Mekong --> YAN[YANSA: Li Mi]
  YAN -- Karen alliance --> KAY[Karen KNDO]
  BCP -- NDUF --> KAY
  YAN -- Phao's police --> SIA[Thailand]
  YAN -- supply --> CHI[Taipei]
  BRM -- boundary treaty --> PRC[Beijing]
  PRC -. picks Rangoon .-> BCP
```

## Decisions before building

- All three add new partner events (each draft's links table); they should be written once, by the receiving tree's owner, under the initiative rule.
- The three drafts propose new flags (`BRM_neutralist`, `BCP_nuf_backed_nu`, `YAN_dissolved_in_name` and others) and one new variable (the BRM coup record).
- `YANSA_50s_Victory` and `BCP_60s` are not drafted.
