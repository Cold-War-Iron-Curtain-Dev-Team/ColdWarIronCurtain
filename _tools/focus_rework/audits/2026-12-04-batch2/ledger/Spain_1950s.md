# Ledger: Spain_1950s

## Shared-file edits

### 1. `Cold War Iron Curtain/common/ai_focuses/SPR.txt`
- old text: `		SPR_Return_Ifni`
- new text: `		SPR_Resist_Pressure_on_Ifni`
- reason: Spain kept Ifni until 1969; the historical list picks the ahistorical option. (Note: `common/ai_focuses/` may not be a folder the engine loads; the tree's own `ai_will_do` and `SPR_strategy_plan.txt` now agree.)

### 2. `Cold War Iron Curtain/common/national_focus/MOR_1950s.txt` (MOR_Begin_Negotiations_with_Spain, line ~2835)
- old text:
```
		id = MOR_Begin_Negotiations_with_Spain
		completion_reward = {
		}
```
- new text:
```
		id = MOR_Begin_Negotiations_with_Spain
		bypass = {
			290 = { is_owned_by = MOR }
		}
		completion_reward = {
		}
```
- reason: Spain's "Accept the End of the Moroccan Occupation" can now hand the Rif back first; Morocco should not then ask for it again.

### 3. `Cold War Iron Curtain/common/national_focus/MOR_1950s.txt` (MOR_Negotiate_with_the_Spanish, line ~2088)
- old text:
```
		id = MOR_Negotiate_with_the_Spanish
		completion_reward = {
		}
```
- new text:
```
		id = MOR_Negotiate_with_the_Spanish
		bypass = {
			290 = { is_owned_by = MOR }
		}
		completion_reward = {
		}
```
- reason: same as 2.

### 4. `Cold War Iron Curtain/localisation/english/SPR_events_l_english.yml` line 27
- old text: the whole `SPA_MOR.1.d:0 "The government of Spain announced it would hand over administration and sovereignty over the Rif ..."` line
- new text: ` SPA_MOR.1.d:0 "The government of Spain announced it would hand over the enclave of Ifni and the port of Sidi Ifni to Morocco. The territory had been ceded to Spain in 1860 and was the scene of fighting with Moroccan irregulars. The move was welcomed in Rabat and across the Arab League."`
- reason: the news fires from "Return Ifni" (title is already about Ifni) but the text describes the Rif.

## Optional (not required for correctness)

### 5. `Cold War Iron Curtain/common/synchronized_dynamic_tokens/tokens.txt`
- append lines: `edict_cpi_program_courts`, `paramilitarism_focus`, `SPR_navy_advisors`, `SPR_tve`, `SPR_pact_of_madrid`, `SPR_concordat`, `SPR_stabilization_plan`, `SPR_hispanidad`
- reason: lets these timed ideas show their timer. The Spain tree currently omits the `idea_len_@token` lines for them, so nothing breaks without this.

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `SPR_pact_of_madrid_signed` (SPR) | spr.11 option a (USA accepts) | Spain_1950s US aid focuses | Pact of Madrid signed; US bases and aid |
| `SPR_pact_of_madrid_refused` (SPR) | spr.11 option b | Spain_1950s US aid focuses (domestic fallback) | USA refused the pact |
| `USA_SPR_bases_agreement` (USA) | spr.11 option a | wanted: USA 1950s FP/MIL trees (Rota, Torrejón bases) | US holds Spanish bases |
| `SPR_exim_credit_granted` / `_refused` (SPR) | spr.12 | none yet | 1950 Export-Import Bank credit outcome |
| `SPR_concordat_signed` / `_refused` (SPR) | spr.13 / focus fallback | wanted: VTC content | Concordat of 1953 |
| `SPR_rif_returned` (SPR) | SPR_Accept_the_End_of_the_Morroccan_Occupation | wanted: MOR_1950s (ledger 2-3 use state ownership instead) | Spain gave the Rif to Morocco |
| `SPR_kept_northern_protectorate` (SPR) | SPR_Resist_Calls_From_Morocco | wanted: MOR_1950s war/escalation content | Spain refused to end the protectorate |
| `SPR_holds_ifni` (SPR) | SPR_Resist_Pressure_on_Ifni | wanted: MOR_Launch_the_Assault_on_Ifni / Ifni War events | Spain will fight for Ifni |
| `SPR_joined_IMF` (SPR) | SPR_Enlist_the_Support_of_the_IMF | none yet | Spain joined IMF/World Bank (1958) |
| UN admission vote (action 17, target SPR) | SPR_UN_Resolution_386 | UN system | Spain applies for UN membership |
