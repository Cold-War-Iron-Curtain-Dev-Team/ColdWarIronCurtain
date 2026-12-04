# 50s_GRE ledger

## Shared-file edits

None. All changes are in owned files.

## Hooks (flags and events other trees can read)

| Flag / event | Set by | Read by | Meaning |
|---|---|---|---|
| `GRE_applied_to_NATO` (GRE country flag) | Seek Admission to NATO (`GRE_closer_ties_USA`) | nobody yet (wanted: `USA_FP_50s.txt` `USA_50s_Invite_Greece` could skip its invite) | Greece put its own NATO motion to the council |
| `GRE_US_alignment_requested` / `_accepted` / `_refused` (GRE) | `GRE_Recognize_USA`, `GRE_fix_relations_USA`, event `greece.20` (USA answers) | 50s_GRE bypass reads `Sphere_Leader`; wanted: USA FP trees | Greece asked to join the US sphere; outcome |
| `GRE_US_bases_offered` / `_agreed` / `_refused` (GRE) | `GRE_USA_bases_1`, `GRE_USA_bases`, event `greece.23` (USA answers) | `GRE_USA_MRBM` reads `_agreed`; wanted: USA FP / NATO content | 1953 bases agreement |
| `GRE_korea_offer_sent` / `GRE_Sparta_Battalion_sent` / `GRE_korea_offer_refused` (GRE), `UNCOM_ground_done` | `GRE_Support_the_Korean_War`, event `greece.10` (KOR answers) | `UNCOM_decisions.txt` reads `UNCOM_ground_done` | Greek Korean contingent |
| `GRE_balkan_pact_backed` (GRE) | `GRE_dimotikes_1954` | nobody yet (wanted: `YUG_50sR.txt` Balkan Pact focuses) | Greece endorsed Belgrade's pact; the focus reads YUG flags `YUG_ANKARA_GRE_DECLINED`, `YUG_BLED_GRE_DECLINED` and global `balkan_pact_formed` |
| `GRE_EEC_association_requested` / `GRE_EEC_association` / `GRE_EEC_association_refused` (GRE) | `GRE_Gree_EEC`, event `greece.28` (an `EEC_Formed` member answers) | `GRE_Gree_notariff_agr` | 1961 Athens association agreement |
| `GRE_hosts_us_missiles` (GRE) | `GRE_USA_MRBM` | nobody yet | NATO missile hosting |
| `GRE_govt_<leader>` (GRE), `GRE_election_<year>_held` (GRE) | election and leader markers | nobody yet | which government the elections produced |

## Pending from other ledgers

- 50s_TUR ledger item 2 (`GRE_Cyprus_Question_50s.txt`, unowned): `eoka_insurgency` / `tmt_insurgency` set in GRE scope. Still open; not touched here.
