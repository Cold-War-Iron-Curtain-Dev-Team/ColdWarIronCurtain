# Ledger: FRE_50s_Indochina

## Shared-file edits

### 1. `Cold War Iron Curtain/localisation/english/FRE_events_l_english.yml` (line 7)
- old text: ` FRE_Metropole.1.a:0 "Approve the full manifest and cash advance."`
- new text: ` FRE_Metropole.1.a:0 "Approve the full manifest."`
- reason: FRE_Metropole.1 option a no longer transfers money from France to the corps (flat-money removal); the option text should not promise a cash advance.

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `FRE_ECO_Postwar_Reforms_Drafted` (country flag, FRE) | FRE focus Draft Postwar Economic Reforms | none yet (wanted: VIE 50s tree / FRE dissolution handover) | The corps chose to hand a civilian economy to the Associated States. |
| `FRE_ECO_War_Loot_Shipped` (country flag, FRE) | FRE focus Transport War Loot back to the Metropole | none yet (wanted: FRA_1950s / VIE opinion) | The corps stripped stores and shipped them to France. |
| `FRE_Allies.10` (event, existing) | `fre_gcma_expand_network` now also called by focus Montagnard Loyalty | FRE | Trinquier dilemma can now fire from the focus path, not only from GCMA decisions. |
| `FRE_US_Mission_Courted` (existing flag) | FRE focus Court the American Mission | events/FRE_Dien_Bien_Response_Events.txt, FRE_Events.txt | Wanted: a USA-side accept/decline aid event (not built). |
