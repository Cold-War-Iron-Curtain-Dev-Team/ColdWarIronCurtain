# YANSA victory draft (YAN, `YANSA_50s_Victory`)

Off-history follow-on to the YANSA draft, loaded when the Yunnan raid succeeds. Open `yanvic_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py yanvic && python shape.py yanvic && python build.py yanvic`.

## Sources

`common/national_focus/YAN_50s_Victory.txt` (69 focuses, none localised, 59 calls to events that do not exist), `common/dynamic_modifiers/KMT_dynamic_modifiers.txt`, `events/Indochina_War.txt` (KMT_BURMA.2 completes the victory focus).

## The design

- **The story is the current file's:** the Provisional Republic, Li Mi's republic, the drought, Sun Du against the loyalists, the invasion of Burma, the neighbours. It is cut to 56 focuses in six branches that each pass the shape check.
- **Objectives:** the Lost Army No More (recruits, arms, air, officers, the Salween forts) and the Opium Economy (fields, routes, the Thai market, the Laos route, and its price in American opinion). The two current header focuses with those names become the objective headers.
- **The drought is an event,** not a focus: it applies the existing famine modifier, and the relief branch removes it. The army split (Sun Du's coup or his arrest) needs the drought and Sun Du at the head of the army.
- **The PLA** answers through a proposed event after the Korean armistice. Hold the Salween Line or go back into the hills.
- **Burma** is an optional invasion that ends in the Orphaned No More ending.

## Checks

`sched.py yanvic`: the default path (32 focuses) fits by 21 Jul 1961. `shape.py yanvic`: all six branches pass. The dates are floors for an off-history run, not history.

## Open

- What the victory gives: today nothing. Strike Yunnan's border war has `change_state_after_war = no` and the follow-up YANSAb.0 does not exist, so YAN never gets state 1326. The draft assumes Victory in Yunnan transfers 1326 (and maybe Kunming) and that the PRC can come back; that event has to be written. The flag `Enable_Opium_Drug_Running_Special_Project` is set but its effect was never defined.
- Into the Hills Again reloading `KMT_Burma_50s` is a proposal.
