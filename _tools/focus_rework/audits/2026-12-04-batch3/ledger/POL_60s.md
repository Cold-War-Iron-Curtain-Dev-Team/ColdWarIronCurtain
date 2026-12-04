# POL_60s ledger (shared-file edits not made)

## Edits (all optional cleanup)

### localisation/english/GRE_events_l_english.yml (lines ~72-86)
- Old: empty keys `POL.11.d:0 ""` ... `POL.26.d:0 ""` (one per POL news event).
- New: delete those lines.
- Reason: Polish_Events.txt now uses `POL.N.desc` keys defined in POL_events_l_english.yml; the empty `.d` keys are dead.

### localisation/english/events_l_english.yml
- Old: `POL.20.t:0 "Beatles tour Poland"`
- New: delete the line (POL.20 now uses `POL.20.title`, "The Rolling Stones Play Warsaw", in POL_events_l_english.yml).
- Reason: unused key; the Stones, not the Beatles, played the Palace of Culture in April 1967.

## No edit needed
- CWIC_focus_tree_transitions.txt: POL loads `60s_POL` date-only; focus ids unchanged, handover intact.
- SOV_Interventions_Molotov.txt: loads `60s_POL` with keep_completed; unaffected.
- IC_scripted_effects.txt:8895-8910: still sets `POL_assassination_attempt` and completes Trouble in Sosnowiec; ids unchanged.

## Hooks
| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| WGR_Warsaw_Accepted / WGR_Warsaw_Declined | POL.40 options (WGR scope) | POL_60s The Treaty of Warsaw / The Deal Falls Through; WGR_60s `WGR_The_Warsaw_Treaty`, WGR_Diplomacy.3 | Bonn answered Warsaw's border offer |
| POL_oder_neisse_recognised | The Treaty of Warsaw | none yet | Oder-Neisse border recognised |
| POL_gierek_in_power | Gierek Takes Over | none yet | Gierek era started (1970s tree hook) |
| POL_western_credits | Secure Loans From Abroad | none yet | Western loans taken (Gierek debt) |
| POL_60s_soviet_aid_granted | POL.30 yes (set on POL by SOV) | POL.31 | Moscow granted aid |
| POL_60s_chinese_aid_granted | POL.32 yes (set on POL by PRC) | POL.33 | Beijing granted aid |
| POL_60s_alb_nap_signed / POL_60s_alb_pact_signed | POL.34 / POL.36 yes (set on POL by ALB) | POL.35 / POL.37 | Albanian treaties |
| POL_60s_joined_prc_sphere | POL.38 yes (set on POL by PRC) | POL.39 | Poland entered PRC sphere |
| POL_60s_moscow_stood_aside | POL.25 option b (set on POL) | none yet | Moscow did not invade after the break |
| POL_Radical | Poland_1949 "Deny the Katyn Massacre" | Maintain Neutrality, Moczar Consolidates Poland, Trouble in Sosnowiec | now also cleared by Decrease the Influence of Radicals in the PZPR |
| POL_us_credit_granted | Poland_1949 | Import Grain From the West | picks USA loan over bank loan |
| POL_assassination_attempt | IC_scripted_effects (1961.12.03-1962.01.04) | Trouble in Sosnowiec | unchanged |
