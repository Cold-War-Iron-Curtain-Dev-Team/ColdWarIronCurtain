# Burmese Communist Party 1960s draft (BCP, `BCP_60s`)

Follows the BCP 1950s draft. Open `bcp60_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py bcp60 && python shape.py bcp60 && python build.py bcp60`.

## Sources

`common/national_focus/BCP_60s.txt` (122 focuses), `events/CommunistBurma.txt` (BCP.8 to BCP.15), `common/scripted_effects/Burma_Effects.txt`, and the partner trees that name the BCP (PRC_SOV_60s, TTM_70s, Shared_MLA_MQJ, INDIA_60s).

## The design

- **Still group 1 of the Burma struggle.** The struggle has no end date, so the 1960s party keeps the same levers. Thakin Soe's Red Flags (CPB) share index 1.
- **Objectives:** the People's Army (recruits, Chinese arms, base areas in the Yoma and the northeast, fronts, cadres) and the Liberated Areas (land, the rice and caravan levies, courts, schools, clinics). They replace 15 military focuses and most of the People's Republic economy.
- **The Line:** U Nu's last government, the coup (denounce or endorse the Burmese Way, as the NUF did), the 1963 peace parley (demand terms or accept, which can make the party legal), the Beijing returnees and the rectification campaign.
- **The Cultural Revolution:** the Red Terror or a softer line, the trial of Goshal and Yebaw Htay, the Red Guards, the army purge or not. Than Tun's death is an event whose odds read that fork. Thakin Zin follows, and the Red Flags are absorbed or left to Thakin Soe's capture.
- **The fronts:** the Karen Maoists, the Mon, the Kachin rising of 1961, Bo Mya's split, the NDUF programme, and off-history the National People's Liberation Army and a civil war that opens `BCP_Seize_Rangoon`.
- **The Northeast Command:** Beijing's backing after the 1967 riots, the 1968 crossing at Mong Ko, Kokang, the Chinese volunteers, the Wa hills, the opium question, Panghsang, and the loss of the Yoma in 1975.
- **Abroad:** the Sino-Soviet choice, Hanoi, the Thai and Malayan comrades, the Naxalites.
- **The People's Republic** stays off-history with the current gate (BRM gone, or the electoral win or Land to the Tillers ending) in 13 focuses.

## Checks

`sched.py bcp60`: 42 focuses on the historical path, every dated focus within 35 days, ending 43 days before the tree's end. `shape.py bcp60`: all six clicked branches pass.

## Open

- Accept the Council's Terms (a legal BCP) needs a way to dissolve group 1 that the struggle does not have yet (`BUR_resolve_integrate` is the nearest).
- Burma has no tree after 1962, so the Revolutionary Council side of the parley is an event, not a focus.
