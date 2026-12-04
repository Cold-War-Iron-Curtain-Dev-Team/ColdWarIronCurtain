# IRAN_1960s ledger

## Shared-file edits

None.

## Hooks created (setter: IRAN_1960s)

| Flag / event | Setter | Reader (wanted) | Meaning |
|---|---|---|---|
| country flag `PER_white_revolution_launched` | PER_The_White_Revolution | Iranian_Revolution events, USA 1960s trees | White Revolution under way |
| country flags `PER_1963_elections_held`, `PER_1967_elections_held`, `PER_1971_elections_held` | election marker focuses (via `Iranian_Elections.1/2/3`) | none yet | Majlis election held |
| country flags `PER_new_iran_government`, `PER_peoples_party_government`, `PER_national_front_government`, `PER_pan_iranist_government`, `PER_nip_pp_coalition` | party-victory focuses | USA/SOV trees, Iranian_Revolution events | who governs Iran (NF flag cleared by The Decline of the National Front) |
| country flag `Khomenei_Exiled` (kept) | PER_Exile_Khomenei | Iranian_Revolution events | Khomeini abroad |
| event `Iran60.20` (to USA) | PER_Purchase_American_Jets | USA answers | sale: `PER_us_jets_sold`; refusal: `PER_us_jets_refused` |
| event `Iran60.23` (to USA) | PER_Purchase_American_Naval_Aircraft | USA answers | sale: `PER_us_naval_jets_sold`; refusal: `PER_us_naval_jets_refused` |
| event `Iran60.30` (to SOV) | PER_Normalize_Relations_with_the_Soviets | SOV answers | accept: `PER_soviet_steel_deal`, Esfahan development; refuse: `PER_soviet_deal_refused` |
| event `Iran60.33` (to SOV) | PER_Purchase_Soviet_Arms | SOV answers | sale: `PER_soviet_arms_sold`; refusal: `PER_soviet_arms_refused` |
| event `Iran60.34` (to SOV) | PER_Reinvigorate_Soviet_Relations | SOV answers | accept: PER joins Soviet sphere, `PER_soviet_aligned_60s`; refuse: `PER_soviet_alignment_refused` |
| country flag `PER_ended_soviet_support` | PER_End_Soviet_Support | SOV trees | National Front Iran broke with Moscow |
| country flag `PER_released_kurdistan` | PER_A_Kurdish_State | KUR, IRQ, TUR trees | Iran released Kurdistan |
| country flag `PER_hormuz_secured` | PER_Secure_the_Straits_of_Hormuz | ENG/USA Gulf content | Iran fortified Hormuz |
| country flag `PER_azerbaijan_agitation` | PER_Cause_Unrest_in_Azerbaijain | SOV trees | Pan-Iranist agitation in Soviet Azerbaijan |

Read from other families: global `PER_shah_assassinated` (1950s_IRAN) bypasses PER_Coronation_of_Mohammed_Reza_Pahalvi.

## Hooks wanted (not applied)

1. `events/Iranian_1950s.txt` `iran_political.500` (Mossadegh executed): set a global flag `PER_mossadegh_executed` so `PER_Release_Mossadegh` can be bypassed with it.
2. `common/scripted_effects/CWIC_focus_tree_transitions.txt` PER block: same as batch-2 1950s_IRAN hook 4. Every Iran loads this Shah tree, including Tudeh Iran (`PER_tudeh_takeover`).
3. USA 1960s trees: a CENTO / arms-sale focus that reads `PER_us_jets_sold` or sends Iran an offer, so the American end is more than an event answer.
