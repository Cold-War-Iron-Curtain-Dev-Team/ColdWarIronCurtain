# Burmese Communist Party draft (BCP, `BCP_50s`)

Partner to the Burma pilot. Open `bcp_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py bcp && python shape.py bcp && python build.py bcp`.

## Sources

`common/national_focus/BCP_50s.txt` (122 focuses), `BCP_60s.txt` (loaded 1 Jan 1960 by `CWIC_focus_tree_transitions`), `common/scripted_effects/Burma_Effects.txt` (the `BUR_bcp_action_*` levers and `BUR_front_recruit`), `common/decisions/Burma_Conflicts.txt` (`BCP_Seize_Rangoon`, `BUR_front_group_N`), `events/Burma_1950s_Focus.txt`, and `sea/hooks.md`.

## The design

- **Central mechanic: group 1 of the Burma struggle.** The party already has five levers in the struggle GUI (recruit, front, agitate, raid, aid) and front decisions with every group. Focuses change what those levers do or raise front levels; no new system.
- **Objectives:** the People's Army (recruits, arms, base areas, fronts, cells) and the Liberated Areas (land, rice levy, courts, schools, clinics). They replace the three military columns and the land-reform column.
- **The Line:** the retreat to the Pegu Yoma, the Red Flag question, a three-way fork on the revolution (peace and unity, protracted war, war of liberation), the answer to the Secret Speech, and the answer to Arms for Democracy.
- **Above ground:** the NUF, the BWPP, students and unions, the peace movement, the 1956 campaign, the peace letter, and propping up U Nu in June 1958 (the BRM draft reads it).
- **The fronts:** the Karen, Mon, PVO and Karenni, ending in the NDUF (1959).
- **Abroad:** comrades who mostly say no. Beijing trains cadres and then picks Rangoon, Moscow preaches the parliamentary road, and the CPI, Viet Minh and Malayan party give example and couriers.
- **Off-history:** People's Burma (the NUF win) and a War of Liberation that opens `BCP_Seize_Rangoon` early.

## Checks

`sched.py bcp`: 31 focuses on the historical path, every dated focus on time, ending 57 days before BCP_60s loads. `shape.py bcp`: all six clicked branches pass.

## Open

- The historical path has long gaps (1951 to 1953, 1956 to 1958). They are meant to be filled by the struggle levers and decisions; check that they are enough in play.
- BCP_60s is not drafted.
