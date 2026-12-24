# YANSA draft (YAN, `KMT_Burma_50s`)

Partner to the Burma pilot. Open `yansa_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py yansa && python shape.py yansa && python build.py yansa`.

## Sources

`common/national_focus/KMT_Burma_50s.txt` (99 focuses, none localised), `YAN_50s_Victory.txt` (69 focuses, loaded by `YAN_Victory_In_Yunnan`), `common/scripted_effects/Burma_Effects.txt` (`BUR_kmt_pulse`, `BUR_war_kmt`, `BUR_ending_orphaned_no_more`), `events/YANSA_Events.txt`, and `sea/hooks.md`.

## The design

- **Central mechanic: group 11 of the Burma struggle.** Strength and the Orphaned No More ending (YAN holding states 787 and 788 after June 1954 with strength 500 or more) are the scoreboard. Focuses on the hills move other groups' meters toward or away from YAN.
- **Objectives:** the Lost Army (recruits, arms, Mong Hsat, officers, hill forts) and the Opium Economy (caravans, Thai police, Hong Kong money, the Laos route, refineries). The opium objectives replace eight flat-money focuses with modifiers that carry a stability and American-opinion price.
- **The Command:** stragglers to Tachileik, Li Mi, Mong Hsat and the National Salvation Army, obeying or resisting Taipei, Liu Yuan-lin, and Mong Pa Liao.
- **Back to Yunnan:** Operation Paper, the two incursions of 1951 and 1952, and a result event that can open Victory in Yunnan (`YANSA_50s_Victory`).
- **The Shan Hills:** warlords, levies, the caravans, rice bought or seized, the KNDO alliance, the sawbwas, and off-history a Shan State and the partition of Burma.
- **The evacuations:** the Four-Nation committee (comply in name, in full or refuse), the 1953-54 flights, dissolving in name, rebuilding, and the 1961 fork between the second evacuation and crossing the Mekong.
- **Abroad:** Taipei, Phao's police, the Sea Supply Company, Washington's retreat, Laos, Hong Kong money, the APACL.

## Checks

`sched.py yansa`: 46 focuses on the historical path, every dated focus within 35 days, ending 10 days before the tree's end. `shape.py yansa`: all five clicked branches pass.

## Open

- `YANSA_50s_Victory` needs its own draft: 59 of its events do not exist.
- Dates for Li Mi's return (Feb 1951), Liu Yuan-lin's command (Aug 1954) and the Taipei order (Jun 1953) are approximate floors.
