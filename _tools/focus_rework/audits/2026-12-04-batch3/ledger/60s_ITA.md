# 60s_ITA ledger (shared-file edits not made)

## Edits

### common/scripted_effects/IC_scripted_effects.txt (ITA Golpe pulse, ~line 6450)
- Old: the December 1970 check fires `Golpe_Borghese.1` for ITA with no government check.
- New: wrap the event call in `limit = { NOT = { has_government = communism } NOT = { has_government = fascism } }` (or `NOT = { has_country_flag = Golpe_Borghese }` plus the same government check).
- Reason: a PCI, MSI or junta Italy gets a neo-fascist coup against the Republic it no longer is. The focus `The Golpe Borghese` already bypasses on the `Golpe_Borghese` flag, so the tree stays consistent either way.

## No edit needed
- common/national_focus/CWIC_focus_tree_transitions.txt: ITA loads `ITA_1960s` unconditionally in Jan-Feb 1960; it reads no 60s_ITA focus ids or flags. Focus ids are unchanged. Handover intact.
- 1950s Italy tree (ITALY_1950s) shares events/Italy.txt and ITA_focus_l_english.yml: no 1950s event or key was removed or renamed; ita_diplo.1 / ita_diplo.10 reused unchanged.

## Suggestions (not edits)
- `ITA_spread_socialism` decision category has no decisions; either add decisions or drop the category.
- Events itacw.1-6 and ITA_spread.1-9 are never called.

## Hooks
| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| ita_60s.1 (country event on SOV/USA) | Soviet/American aid focuses | patron AI | Italy asks for an aid package; patron sends from own stockpile |
| ITA_60s_req_{sov,usa}_{arms_1,arms_2,arms_3,fighters,bombers,missiles,motor,tanks,apc,credit,licences} | aid focuses | ita_60s.1 | which package was asked for |
| ita_60s.2 (country event on YUG) | Strengthen Ties with Yugoslavia | YUG AI | partnership offer |
| ITA_60s_yug_partner / ITA_60s_yug_refused | ita_60s.2 options | none yet (YUG tree could read) | Belgrade's answer |
| ITA_60s_american_line / ITA_60s_soviet_line / ITA_60s_armed_neutrality | alignment focuses | none yet | Italy's 1960s alignment |
| ITA_60s_piano_solo_shelved | Piano_Solo.1 option b | none yet | Carabinieri plan dropped |
| ITA_60s_1963_election_held / ITA_60s_1968_election_held | election focuses | none yet | elections happened |
| ITA_60s_centre_left / ITA_60s_centre_right / ITA_60s_opening_to_the_left / ITA_60s_tambroni_government | coalition focuses | none yet (70s tree hook) | coalition path |
