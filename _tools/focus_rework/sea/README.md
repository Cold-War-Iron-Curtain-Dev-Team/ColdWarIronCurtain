# Southeast Asia focus rework

Branch `sea-focus-rework`. The method and the draft tools are the ones in `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md` and `_tools/focus_rework/drafts/` (copied from `focus-tree-experiments`).

## Hooks sweep

`python _tools/focus_rework/sea/hooks_sweep.py > _tools/focus_rework/sea/hooks.md` lists, for the six regions (Indochina, Burma, Malaya and Borneo, Indonesia, the Philippines, Thailand):

1. events sent into each region from outside it, with the sending focus, event or decision;
2. events Southeast Asian content sends to the rest of the world;
3. events between Southeast Asian regions;
4. global flags set on one side of a region boundary and read on the other, and flags set or read with no partner;
5. Southeast Asian focuses read by `has_completed_focus` elsewhere;
6. counts.

It is a static pass: the sender is the nearest preceding `id`, scopes come from `TAG = {` blocks, commented lines are skipped, parked focus folders are ignored. Calls made through `FROM`, `every_country` or scripted effects with a computed target are not seen.

## What it shows

| Region | Inbound from outside | Outbound to outside | Outside senders |
|---|---|---|---|
| Indochina | 56 | 121 | 23 |
| Burma | 6 | 13 | 6 |
| Malaya and Borneo | 18 | 15 | 9 |
| Indonesia | 14 | 33 | 10 |
| Philippines | 12 | 8 | 6 |
| Thailand | 15 | 2 | 9 |

- **Indochina is the only region wired both ways.** Most outbound calls go to FRA (54) and USA (43); Indonesia's go to the Netherlands (26).
- **Burma is isolated.** Six events reach it (JAP Colombo Plan, the Beria-Malenkov shipyards, the KMT-victory Burma event, three to YAN). Of its 13 outbound calls, 12 come from the YANSA tree; `MYR_50s` sends one (Rohingya.1 to Pakistan). China, Thailand, India and the USSR reach Burma only through opinion and state effects.
- **Thailand receives 15 and answers 2.** `SIA_50s` (251 focuses) is a sink: others ask, Bangkok never asks back.
- **Little traffic inside the region:** 11 calls between regions, none between Indochina and Malaya, and none from Burma's own tree.
- **Broken flags:** `huks_insurgency`, `SK_Jeju` and `SK_Samoa` are read by Southeast Asian content and set nowhere. Fourteen flags are set and never read, among them `vietnam_war_over`, `cambodian_civil_war`, `FRE_Victory_in_Indochina`, `VIE_Toan_Coup_Success` and `BUR_kmt_war`.

## Drafts

- `drafts/burma/`, `drafts/bcp/`, `drafts/bcp60/`, `drafts/yansa/`, `drafts/yanvic/`: the Burma family; how they fit together is in `burma.md`.
