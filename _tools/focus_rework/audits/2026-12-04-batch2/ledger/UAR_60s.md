# UAR_60s ledger

## Shared-file edits

none

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `UAR_SOV_credit_accepted` / `UAR_SOV_credit_declined` (EGY) | `egypte.20` (SOV answers Soviet Aid) | none yet (SOV trees may read) | Moscow lent Egypt 1bn for the Five-Year Plan / refused |
| `EGY_SOV_ALIGNMENT_ACCEPTED` / `_DECLINED` (EGY) | `egy_elect.20`, now also sent by Strengthen Soviet Ties | EGY_50s | Egypt in the Soviet sphere |
| `UAR_pan_arab_partner` / `UAR_pan_arab_refused` (on each Arab state) | `egypte.21` (Revitalize the Pan-Arab Movement) | UAR_60s Encourage Arab Economic Cooperation; wanted: SYR/IRQ/JOR/LBA/YEM/ALG trees | State answered Nasser's 1967 call |
| `UAR_Amer_Vice_President` / `UAR_Assad_Vice_President` (EGY) | UAR_60s VP fork | wanted: SYR 60s tree, egypte.12 | Who is Nasser's VP after victory |
| `Sadat_Successor` / `Boghdadi_Successor` (EGY) | UAR_60s | wanted: egypte.12 (Death of Nasser) | Chosen successor (unread; needs Boghdadi portrait) |
| `syria_uar_final` (EGY) | Limit Economic Centralization in Syria | none (wanted: SYR content) | Syria stays in the UAR |
| `straits_of_tiran_closed` (EGY) | Close the Straits of Tiran | none (war trigger reads the focus id) | Tiran closed |
| focus `UAR_Close_the_Straits_of_Tiran` | UAR_60s | `IC_scripted_effects.txt:7424` (fires SIX_DAYS_WAR.0) | unchanged id |
| focuses `UAR_The_Six_Days_War`, `UAR_The_Partial_Liberation_of_Palestine`, `UAR_an_Naksah` | `events/Six_Days_War.txt` .207/.208, .24, .23/.27/.28 | | unchanged ids |
