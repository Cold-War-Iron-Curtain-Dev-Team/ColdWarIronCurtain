# Burma: five trees, one struggle

The drafts share one system: the Burma struggle (`Burma_Effects.txt`). BRM plays the government's levers (dialogue, amnesty, burmanize, sweep, frontier), the BCP plays group 1's (recruit, front, agitate, raid, aid), YANSA is group 11. Every clicked focus on the Union, fronts or hills branches moves the same meters; the endings (`BUR_ending_*`) are the shared scoreboard. The struggle has no end date, so the BCP's 1960s tree still plays it.

| Draft | Tree today | Focuses today | Clicked in the draft | Historical path | Objectives |
|---|---|---|---|---|---|
| `drafts/burma` | `MYR_50s` | 186 | 109 | 68 | 17 |
| `drafts/bcp` | `BCP_50s` | 122 | 59 | 31 | 34 |
| `drafts/bcp60` | `BCP_60s` | 122 | 74 | 42 | 34 |
| `drafts/yansa` | `KMT_Burma_50s` | 99 | 56 | 46 | 34 |
| `drafts/yanvic` | `YANSA_50s_Victory` | 69 | 56 | off-history | 34 |

Team review so far: BCP and YANSA approved. Burma changed on request: the two socialist economy branches are back (Pyidawtha for the Educated Socialists, land-first for the Uneducated) and the Heckler & Koch focus returns as Licence the G3 (1960).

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
| 1962-63 | Ne Win's coup (event) | Denounce the Burmese Way, The Peace Parley | |
| 1967-68 | | Beijing's Voice, The Northeast Command, Than Tun killed (event) | |
| off-history | NUF government | People's Burma, War of Liberation, People's Republic | Shan State, Partition, Victory in Yunnan (the Provisional Republic) |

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

## Open questions to settle before building

Scope and size
1. Burma is at 109 clicked focuses after the economy branches came back. Keep all of it, or cut elsewhere (the NUF or caretaker branches) to make room?
2. The BCP's People's Republic half: keep it at 13 focuses, or drop it and end a BCP win with the struggle ending alone?
3. YANSA victory: keep the tree at all (56 focuses for a branch few games reach), or fold it into a short ending branch in the YANSA tree?

New mechanics (the method says invent none; each needs a yes or no)
4. Burma's coup record: a variable that sets the chance of Ne Win's coup in `burma.1`, instead of the fixed 70/30.
5. A legal BCP (Accept the Council's Terms, 1963): group 1 needs a way to leave the struggle; `BUR_resolve_integrate` is the nearest existing effect.
6. The PLA Returns: a counteroffensive event against a KMT Yunnan.
7. Victory in Yunnan gives no land today (`change_state_after_war = no`, YANSAb.0 missing). Should the victory event hand YAN state 1326?

Events to write and who owns them
8. New partner events: PRC, CHI, USA, SIA, SOV, LOS, KAY, KAC and WGR all get at least one. Who writes events that land in other regions' trees (China, USA, West Germany)?
9. The AFPFL split (1958) and the anti-Chinese riots (1967) become events. Who owns them: BRM, or a shared Burma events file?

Facts to confirm
10. Approximate dates: Li Mi's return (Feb 1951), Taipei's evacuation order (Jun 1953), Liu Yuan-lin's command (Aug 1954), the BCP rectification (1965), the Northeast Command's Wa hills (1970), Panghsang (1973).
11. Licence the G3 sends WGR an event. Does WGR's tree need an answering focus, or is an event with two options enough?

Building order
12. Build all five at once, or Burma first and then the partners?
