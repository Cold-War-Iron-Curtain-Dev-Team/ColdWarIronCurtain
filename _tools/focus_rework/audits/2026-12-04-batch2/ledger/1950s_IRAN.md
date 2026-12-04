# Ledger: 1950s_IRAN

## Shared-file edits

None. All edits are in owned files (`50s_PER.txt`, `Iranian_1950s.txt`, `persia.txt`, `PER_focus_l_english.yml`). `events/_Generic.txt` is untouched (`generic.8` is still sent to YUG from the non-aligned focus).

## Hooks created (setter: 1950s_IRAN)

| Flag / event | Setter | Reader (wanted) | Meaning |
|---|---|---|---|
| global `PER_oil_nationalisation_movement` | PER_The_Movement_to_Nationalize_Iranian_Oil | UK_50, USA_CIA_50s | Iranian oil nationalisation campaign under way |
| global `PER_AIOC_nationalized` | PER_Nationalize_the_AIOC | UK_50 `UK50_Help_British_Petroleum_Iran` | AIOC nationalised |
| event `iran_oil.2` (to ENG) | PER_Nationalize_the_AIOC | ENG answers | boycott (global `PER_abadan_boycott`) or compensation (global `PER_aioc_compensation_talks`) |
| event `iran_oil.3` (to ENG) | PER_The_End_of_the_British_Boycott, PER_Return_of_the_Shah, PER_Allow_BP_Monopoloy, PER_Western_Thaw | ENG answers | accept sets global `PER_oil_consortium`, clears boycott |
| global `PER_majlis_dissolved` | PER_Parliament_Dissolved | USA_CIA_50s `USA_50s_Work_with_MI6` | Mossadegh dissolved the Majlis; coup window open |
| global `PER_ajax_launched`, `PER_ajax_us_backed` | AJAX.1 | UK_50, USA_CIA_50s | coup launched; US took part (USA had not chosen Ignore MI6) |
| global `PER_ajax_succeeded` | PER_Return_of_the_Shah | UK_50, USA trees, IRAN_1960s | Shah restored by the coup |
| global `PER_ajax_failed` | PER_Crush_the_Protests, PER_Tudeh_Hijacking | USA_CIA_50s | coup failed |
| global `PER_tudeh_takeover` | PER_Tudeh_Hijacking, PER_The_Fall_of_Tehran | SOV trees, transitions | communist Iran |
| global `PER_shah_assassinated` | PER_Assasination_of_the_Shah | IRAN_1960s | Shah killed |
| event `iran_political.1600` (to USA) | six alignment focuses | USA answers | accept: PER joins US sphere, country flag `PER_us_aligned`; refuse: `PER_us_alignment_refused` |
| event `tudeh.2` (to SOV) | PER_Join_the_Warsaw_Pact, PER_Join_the_Warsaw_Pact2 | SOV answers | accept: Soviet sphere, COMECON, faction; country flag `PER_soviet_bloc_member`; refuse: `PER_soviet_bloc_refused` |

Existing US-side link kept: AJAX.1 / AJAX.20 / AJAX.100 / AJAX.300 complete `USA_50s_Operation_Ajax`, `USA_50s_A_Successful_Coup`, `USA_50s_Ajax_Fails` (now only when `PER_ajax_us_backed`).

## Hooks wanted (proposed edits for other families, not applied)

1. `common/national_focus/UK_50.txt` `UK50_Foudn_Bagdad_Pact`: the block
   ```
   			PER = {
   				add_ideas = CENTO_member
   			}
   ```
   should become
   ```
   			if = {
   				limit = { PER = { OR = { has_country_flag = PER_us_aligned has_global_flag = PER_ajax_succeeded check_variable = { Sphere_Leader = ENG.id } } NOT = { has_global_flag = PER_tudeh_takeover } } }
   				PER = { add_ideas = CENTO_member }
   			}
   ```
   Reason: today a communist, clerical or republican Iran joins CENTO.
2. `UK_50.txt` `UK50_Help_British_Petroleum_Iran`: gate `available` on `has_global_flag = PER_AIOC_nationalized`; the reward should read `PER_abadan_boycott` / `PER_oil_consortium` instead of flat 100 PP.
3. `USA_CIA_50s.txt` `USA_50s_Work_with_MI6`: AI availability `OR = { is_ai = no date > 1953.08.01 has_global_flag = PER_majlis_dissolved }`.
4. `CWIC_focus_tree_transitions.txt` PER block: every Iran loads `IRAN_1960s` (a Shah tree) in 1960, including Tudeh or Islamic Iran. Needs alternative 1960s trees first; read `PER_tudeh_takeover`.
