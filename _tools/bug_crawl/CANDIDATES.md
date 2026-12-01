# Bug crawl findings

Reviewed all 1,264 findings. Open entries record the missing gameplay decision, implementation, or evidence needed to resolve them.


## common/achievements/IC_achievements.txt

- [ ] `common/achievements/IC_achievements.txt:12` (always-false) Several achievements check flags that are never set anywhere, so they are unobtainable: CWIC_Achievement_USA_Won_WW3 (12), PRC_Win_CCW (36), Soviet_Moon_Landing (49), Yeltisn_Shell_Supreme_Soviet (62), Kennedy_Trio (75), PMR_Restore_SOV (88), country flags Liberal_Indonesia (127,155) and Pax_Americana (197). **Deferred:** Award By Dawn's Early Light when the Soviets capitulate to the surviving US-led side during WW3. The five earlier milestone fixes remain in place. PMR has no scripted restoration route, and Liberal Indonesia's entry option is disabled.
- [x] `common/achievements/IC_achievements.txt:129` (other) dream_of_liberal_indonesia requires NOT = { country_exists = DAR ... BUT } which is NOT(all exist), so it passes as soon as any one of the four is gone instead of requiring all to be gone. **Refuted:** HOI4 NOT negates each child. The four country_exists checks already require all four countries to be absent.  
  Fix: `Wrap in NOT = { OR = { ... } } or list four separate NOT blocks.`

## common/ai_strategy/Africa.txt

- [x] `common/ai_strategy/Africa.txt:34` (copy-paste) SOV_Support_DOC sends lend-lease to COG (the enemy) instead of DOC. **Fixed:** Send the Soviet Congo Crisis lend-lease to DOC, the intended beneficiary.  
  Fix: `id = DOC`

## common/ai_strategy/CWIC_building_strategies.txt

- [x] `common/ai_strategy/CWIC_building_strategies.txt:20` (other) food_deficit_better enables at rubber < 60 but aborts at rubber > 30, so it never runs in its intended 30-60 band (only <=30, overlapping food_deficit). **Fixed:** Keep the mild food-deficit construction strategy active below its recovery threshold of 75, clearing the overlap between activation and cancellation thresholds.  
  Fix: `abort = { check_variable = { resource@rubber > 75 } } (or another threshold above 60)`

## common/ai_strategy/GRE.txt

- [x] `common/ai_strategy/GRE.txt:44` (copy-paste) Greece_avoid_korea_war applies 'support' to GRE itself (self-target, no effect); name implies KOR volunteers. **Fixed:** Reduce Greek AI volunteer interest in South Korea while Greece fights the PDG, following other Korean War volunteer strategies.

## common/ai_strategy/INO.txt

- [x] `common/ai_strategy/INO.txt:40` (copy-paste) HOL_support_WPA is allowed only for WPA, so WPA lend-leases to itself; HOL never gets the strategy. **Fixed:** Apply the WPA lend-lease strategy to the Netherlands while preserving WPA as the recipient.  
  Fix: `allowed = { original_tag = HOL }`

## common/characters/GHA.txt

- [x] `common/characters/GHA.txt:75` (copy-paste) GHA_Emmanuel_Kotoka is given the name of an unrelated person (Hermann Langbein), so the Ghanaian field marshal shows the wrong name in game. **Fixed:** Display Emmanuel Kotoka’s own name on his Ghanaian field marshal record.  
  Fix: `name="Emmanuel Kotoka"`

## common/characters/SIA.txt

- [x] `common/characters/SIA.txt:14` (typo) Undefined trait 'artillery_specialist'. **Fixed:** Remove the undefined artillery_specialist token from the Thai commander, which has no existing unit-leader equivalent.
- [x] `common/characters/SIA.txt:35` (typo) Trait 'infantry_officer' split into two undefined tokens 'infantry officer'. **Fixed:** Restore the infantry_officer trait on the Thai commander by using its single identifier.  
  Fix: `replace 'infantry officer' with 'infantry_officer'`
- [x] `common/characters/SIA.txt:157` (typo) Undefined trait 'reckless' (vanilla id is trait_reckless); also at line 234. **Fixed:** Use trait_reckless for the two Thai commanders who had the undefined reckless token.  
  Fix: `reckless -> trait_reckless (lines 157, 234)`

## common/characters/SLU.txt

- [x] `common/characters/SLU.txt:13` (typo) Undefined trait 'militia_officer'. **Fixed:** Use the mod’s militias_officer trait for the Sulu and Moro militia commanders.

## common/characters/USA.txt

- [x] `common/characters/USA.txt:16` (typo) Undefined traits armor_leader/armor_expert (vanilla ids are panzer_leader/panzer_expert); lines 16,17,73,74,102. **Fixed:** Use panzer_leader and panzer_expert for American commanders with armor traits.  
  Fix: `armor_leader -> panzer_leader, armor_expert -> panzer_expert`
- [x] `common/characters/USA.txt:123` (typo) Undefined trait 'mountaineer' (vanilla is trait_mountaineer). **Fixed:** Use trait_mountaineer for the American commander’s mountain trait.  
  Fix: `mountaineer -> trait_mountaineer`
- [x] `common/characters/USA.txt:395` (typo) Undefined trait 'cautious' (should be trait_cautious); same in VIE.txt:307 and VIE.txt:925. **Fixed:** Use trait_cautious for the affected American and South Vietnamese commanders.  
  Fix: `cautious -> trait_cautious (USA.txt:395, VIE.txt:307, VIE.txt:925)`

## common/characters/USA_Naval_Leaders.txt

- [x] `common/characters/USA_Naval_Leaders.txt:17` (typo) Undefined naval traits 'sea_wolf' (vanilla 'seawolf') and 'cold_water_expert'; lines 17,25,62,68,104,112. **Fixed:** Use the existing seawolf and arctic_water_expert traits on the three American admirals.  
  Fix: `sea_wolf -> seawolf; cold_water_expert has no equivalent - remove or define`

## common/characters/VIN.txt

- [x] `common/characters/VIN.txt:438` (typo) Undefined traits 'invader' and 'amphibious' (vanilla naval_invader). **Fixed:** Use the army’s naval_invader trait on Tạ Xuân Thu in place of two undefined amphibious tokens.  
  Fix: `replace 'invader amphibious' with 'naval_invader'`

## common/characters/YUG.txt

- [x] `common/characters/YUG.txt:306` (typo) Undefined country leader trait 'HOS_only_in_name'. **Fixed:** Define Ivan Ribar’s localized ceremonial head-of-state trait without adding gameplay modifiers.

## common/decisions/Angola_Decisions.txt

- [x] `common/decisions/Angola_Decisions.txt:341` (copy-paste) NGA_Reform_the_Armed_Forces_vs_HAS complete_effect adds the province modifiers to cost_modifier_reform (the trigger temp var) instead of cost_modifier_reform_effect, so they have no effect on the cost. **Fixed:** Calculate the same reform cost at eligibility and on purchase using Hausa-controlled Sokoto, Kano, and the three province checks; apply province costs to the actual XP charge.  
  Fix: `cost_modifier_reform_effect at 341/351/361; align the available block's state checks with the effect`
- [x] `common/decisions/Angola_Decisions.txt:510` (always-false) Secure_Our_Independence_BFR activation checks NGA flag biafra_war, but the flag that is actually set is biafran_war, so the mission never activates. **Fixed:** Use Nigeria’s biafran_war flag to activate and clear Biafra’s independence mission.  
  Fix: `use biafran_war at lines 510 and 530`
- [x] `common/decisions/Angola_Decisions.txt:1035` (scope) Raid_The_FNLA and Raid_The_MPLA (line 1373) check CARNATION_REV_SUCCESS on the decision taker instead of POR, unlike every sibling decision. **Refuted:** The existing OR exempts all non-Portuguese raiders, and Portugal reads the flag in its own scope, matching the sibling anti-insurgent bombing gates.  
  Fix: `NOT = { POR = { has_country_flag = CARNATION_REV_SUCCESS } }`
- [x] `common/decisions/Angola_Decisions.txt:1176` (copy-paste) Raid_UNITA targets Portuguese states and has border-war branches for UNT (not allowed) but none for POR (allowed). It is a copy of Raid_The_Portuguese_Angola and never raids UNITA. **Fixed:** Target adjacent UNITA-held states and divisions in Raid_UNITA, and use the Portuguese attacker branch matching the existing raid events.  
  Fix: `target UNT states (is_owned_by/controlled_by UNT, UNT divisions, is_neighbor_of = UNT) and replace the UNT branch with a POR branch`
- [x] `common/decisions/Angola_Decisions.txt:1981` (other) MPLA/UNITA/FNLA_External_Support timeouts apply army_experience and add_manpower twice. **Fixed:** Remove the duplicate army experience and manpower grants from the MPLA, UNITA and FNLA support missions.  
  Fix: `delete the second pair (1981-1982, 2121-2122, 2595-2596)`
- [x] `common/decisions/Angola_Decisions.txt:2030` (always-true) The UNITA/FNLA funding decisions use NOT = { war_end OR{communist} }, which is a NAND, so they stay visible after the war ends and to communist countries. **Refuted:** HOI4 NOT is NOR. These blocks already hide the decisions if the war has ended or the donor government is excluded.  
  Fix: `split into NOT = { has_global_flag = ANGOLAN_WAR_END } and NOT = { OR = { ... } }`

## common/decisions/Beijing_pact_decisions.txt

- [x] `common/decisions/Beijing_pact_decisions.txt:17` (always-false) PRC_Integrate_Back_Into_the_Eastern_Bloc needs the PRC_SOV_faction_leader flag, which nothing in the mod sets, so the decision is never visible. **Fixed:** Mark PRC when it forms the Peoples Liberation Front of Asia, and dissolve its coalition before transferring PRC and its allies back into the Eastern Bloc.
- [x] `common/decisions/Beijing_pact_decisions.txt:197` (always-false) PRC_Integrate_Cambodia requires KMP to have both the maoism and communism governments. **Fixed:** Allow either a Maoist or a communist KMP government to meet the Cambodian integration condition.  
  Fix: `OR = { has_government = maoism has_government = communism }`
- [x] `common/decisions/Beijing_pact_decisions.txt:352` (always-false) The PRC_Develope_Vietnam visible block requires PRC to be a subject of itself. **Fixed:** Gate Vietnamese development on PRC victory and Vietnamese subject status.  
  Fix: `replace is_subject_of = PRC with has_country_flag = PRC_SOV_Victory`
- [x] `common/decisions/Beijing_pact_decisions.txt:550` (copy-paste) PRC_Develope_Thailand is allowed only for TTM and checks VIN subject status, so PRC can never take it. **Fixed:** Make the Thailand development decision available to PRC and check Thailand’s subject status.  
  Fix: `allowed = { tag = PRC }; line 562 TTM = { is_subject_of = PRC }`

## common/decisions/CAM.txt

- [x] `common/decisions/CAM.txt:217` (copy-paste) The Recruit Lon Nol decision gives the commander role to Lon Non instead of Lon Nol. **Fixed:** Grant the corps commander role to Lon Nol when his recruitment decision finishes.  
  Fix: `CAM_lon_nol = { ... }`

## common/decisions/CWIC_Capital_Controls.txt

- [x] `common/decisions/CWIC_Capital_Controls.txt:484` (dead-end) CWIC_challenge_petrodollar fires CWIC_OIL_ORDER.1, which is not defined anywhere. **Fixed:** Apply the Petrodollar challenge’s US reserve-trust hit directly and require US oil pricing to be in force before the switch.

## common/decisions/Cambodian_Civil_War.txt

- [x] `common/decisions/Cambodian_Civil_War.txt:67` (copy-paste) KMP_External_Support reads VIN.kmp_funding for manpower and XP instead of KMP's own camp or funding value. **Fixed:** Use the aggregated Khmer Rouge funding total for the Khmer Rouge mission’s manpower and army experience.  
  Fix: `use global_kmp_funding (computed below) or KMP's own variable`
- [x] `common/decisions/Cambodian_Civil_War.txt:134` (always-true) The Increase/Decrease_CAM_Funding visible block uses OR of NOT government checks, which is always true, so communist countries see the anti-communist funding decisions too. **Fixed:** Hide anti-communist Cambodian funding decisions from communist, Maoist and Trotskyist donors.  
  Fix: `NOT = { OR = { has_government = communism has_government = maoism has_government = trotskyism } }`
- [x] `common/decisions/Cambodian_Civil_War.txt:193` (var-unset) CAM_External_Support never resets global_cam_funding before summing, so the total grows every 30-day cycle. **Fixed:** Reset the Cambodian external support total before each monthly funding aggregation.  
  Fix: `add set_variable = { global_cam_funding = 0 } before every_country`

## common/decisions/Contra_Insurgency.txt

- [x] `common/decisions/Contra_Insurgency.txt:314` (copy-paste) The The_Contras mission re-activates The_SSNP instead of itself. **Fixed:** Reactivate the Contra mission from its own completion effect.  
  Fix: `activate_mission = The_Contras`

## common/decisions/Cuban_Insurgency.txt

- [x] `common/decisions/Cuban_Insurgency.txt:43` (copy-paste) crush_batista_loyalists was copied from the Croatian Crusader insurgency: checks crusader_insurgency and state 163 (Osijek) instead of anti_castro_insurgency and Cuban state 1769. **Fixed:** Use the anti-Castro counter and Matanzas in Batista loyalist suppression, initialize that counter in the Cuban uprising, and resolve the revolt on mission timeout.  
  Fix: `Replace crusader_insurgency with anti_castro_insurgency (lines 43-44) and state 163 with 1769 (lines 49, 65).`
- [x] `common/decisions/Cuban_Insurgency.txt:105` (dead-end) CUB_bomb_insurgents fires events CUB_insurgency_bombing.0/.1 which do not exist (no namespace defined anywhere). **Fixed:** Define and localize both missing Cuban bombing outcomes, using the insurgency effects of the closely matched Crusader decision.

## common/decisions/Cyprus_Emergency.txt

- [x] `common/decisions/Cyprus_Emergency.txt:103` (copy-paste) EOKA cleanup scopes state 163 (Osijek, Croatia) instead of a Cyprus state (183 Greek Cyprus); same in Liquidate_The_EOKA at line 178. **Fixed:** Move the EOKA event setup and both cleanup effects from Osijek to Greek Cyprus and resolve British withdrawal on mission timeout.  
  Fix: `Change 163 to 183 at lines 103 and 178.`
- [x] `common/decisions/Cyprus_Emergency.txt:128` (copy-paste) Liquidate_The_EOKA requires >4 divisions in Ukrainian states 89, 243, 73, 80, 91 (copied from a UPA decision) instead of Cyprus states. **Fixed:** Use the three Cypriot states for the EOKA liquidation garrison requirements.  
  Fix: `Use Cyprus states 183, 912, 915 (as in The_EOKA).`

## common/decisions/DMC_Insurgency.txt

- [x] `common/decisions/DMC_Insurgency.txt:13` (copy-paste) caamano_insurgency activation uses pro_bosch_insurgency < 99 (inverted vs the sibling pattern > 99), so the Bosch victory mission activates while the insurgency is low; cancel_trigger only = 100. **Fixed:** Start the Bosch victory countdown only at high insurgency strength, cancel it below the threshold, and apply its outcome on timeout.  
  Fix: `activation: check_variable = { pro_bosch_insurgency > 99 }; cancel_trigger: check_variable = { pro_bosch_insurgency < 100 }.`
- [x] `common/decisions/DMC_Insurgency.txt:72` (copy-paste) crush_caamano_rebels clears variable/flag caamano_insurgency (the decision name) instead of pro_bosch_insurgency, so the insurgency is never ended. **Fixed:** Clear the actual pro-Bosch variable and country flag, and clear the insurgency target state flag on either outcome.  
  Fix: `clear_variable = pro_bosch_insurgency; clr_country_flag = pro_bosch_insurgency.`

## common/decisions/ECSC.txt

- [x] `common/decisions/ECSC.txt:221` (copy-paste) FRA gets country flag EPC_Formed while the other five members get EPC_formed, and IC_FRA scripted loc checks EPC_formed. **Fixed:** Set the same EPC membership flag for France as for the other members and French scripted localization.  
  Fix: `set_country_flag = EPC_formed at line 221.`
- [x] `common/decisions/ECSC.txt:490` (always-false) ECSC miners decisions check global flag ECSC_formed which is never set; the vote sets ECSC_Formed_Global. **Fixed:** Show the two miners decisions after the ECSC formation vote sets ECSC_Formed_Global.  
  Fix: `has_global_flag = ECSC_Formed_Global at lines 490 and 517.`
- [x] `common/decisions/ECSC.txt:878` (other) eu_political_power_stored and eu_military_training are never reset after their three-year missions, so once a threshold is reached every later rerolled mission auto-succeeds. **Fixed:** Reset the French political contribution and military exercise counters after their respective missions resolve and before the next mission is activated.  
  Fix: `In each timeout_effect add FRA = { set_variable = { eu_political_power_stored = 0 } } / set_variable = { eu_military_training = 0 }.`
- [x] `common/decisions/ECSC.txt:937` (copy-paste) ECSC_Launch_Military_Excercise is gated on eu_political_power_stored < 2500 (copied from Contribute_Political_Power) instead of the military training counter. **Fixed:** Gate the military exercise decision on the military training target of six exercises.  
  Fix: `Replace with check_variable = { FRA.eu_military_training < 6 } (or remove).`

## common/decisions/ENG.txt

- [x] `common/decisions/ENG.txt:1849` (always-false) H_Bomb_UK requires NOT atomic_weapons_armament_0, but A_Bomb_UK grants that tech, so the H-bomb is unavailable once the A-bomb is built; it should require it. **Fixed:** Require the UK atomic weapons armament technology before the next-stage H-bomb decision.  
  Fix: `Replace NOT = { has_tech = atomic_weapons_armament_0 } with has_tech = atomic_weapons_armament_0.`

## common/decisions/Eritrean_War.txt

- [x] `common/decisions/Eritrean_War.txt:13` (always-false) The_End_of_the_ELF and The_Liberation_of_Eritrea activation require tag = ERI AND tag = ETH, so they can never activate. **Fixed:** Run each Eritrean War countdown for the side that would lose, and apply the outcome when that mission times out.  
  Fix: `Use OR = { tag = ERI tag = ETH } (or the single owning tag).`
- [x] `common/decisions/Eritrean_War.txt:532` (copy-paste) ETH_External_Support timeout re-activates ERI_External_Support instead of itself, so the Ethiopian support loop stops after one cycle. **Fixed:** Re-arm the Ethiopian external support mission from its own timeout effect.  
  Fix: `activate_mission = ETH_External_Support.`

## common/decisions/Ethiopia_60s.txt

- [x] `common/decisions/Ethiopia_60s.txt:103` (always-false) crown_asfaw_wossen is visible only with country flag negus_amha_selassie, which is never set anywhere. **Fixed:** Unlock the Asfaw Wossen coronation decision from his existing focus and set the coronation flag when the decision installs him.
- [x] `common/decisions/Ethiopia_60s.txt:205` (always-false) provide_famine_relief_1 is only visible with the famine idea but its available needs NOT has_idea famine, so it can never be taken. **Fixed:** Allow prepared famine relief while the famine idea is active.  
  Fix: `Remove the NOT = { has_idea = famine } block from available.`

## common/decisions/First_Iraqi_Kurdish_War.txt

- [x] `common/decisions/First_Iraqi_Kurdish_War.txt:15` (always-false) All three Kurdish war end missions require tag = KUR AND tag = IRQ in activation, which can never hold. **Fixed:** Assign each Iraqi–Kurdish War mission to its allowed country, resolve it on timeout, and cancel a victory countdown when its conditions cease or the war ends.  
  Fix: `Use the single tag from allowed (IRQ, IRQ, KUR respectively).`
- [x] `common/decisions/First_Iraqi_Kurdish_War.txt:19` (copy-paste) Kurdish_Autonomy_Treaty checks YEM.YEMEN_insurgency vs CSA.YEMEN_insurgency, copied from the Yemen war. **Fixed:** Start the long Iraqi autonomy-treaty countdown with the Kurdish war flag so the treaty can end a stalemate if neither side wins.
- [x] `common/decisions/First_Iraqi_Kurdish_War.txt:206` (always-false) Strike_Al_Hasasakh requires global flag Six_Days_War_Ongoing, which is never set. **Fixed:** Gate the Kurdish decision on the active Syrian–Israeli Six-Day War border conflict and verify both target states remain in the correct hands.
- [x] `common/decisions/First_Iraqi_Kurdish_War.txt:299` (scope) Bomb_The_Iraqis (KUR only) requires kurd_funding > 0 on KUR, but kurd_funding is only added by third-party funders (Increase_KUR_Funding excludes KUR), so it is effectively always false. **Fixed:** Check Kurdistan’s summed foreign funding, which is updated by its external support mission.  
  Fix: `Check check_variable = { global_kurd_funding > 0 } or remove the condition.`

## common/decisions/GRE.txt

- [ ] `common/decisions/GRE.txt:274` (always-false) GRE_Kill_Communists is allowed only for PDG but requires has_war_with = PDG (itself), so it is never visible or available. **Deferred:** The civil-war category belongs to Greece, but the decision is a PDG-only stub with an empty outcome. Enabling it requires a design for what it should do.  
  Fix: `Use has_war_with = GRE (or allow tag GRE).`

## common/decisions/Huks_Insurgency.txt

- [x] `common/decisions/Huks_Insurgency.txt:24` (other) huks_surrender removes all HUK cores first, then tries to clear huk_barrios on states that are core of HUK, so nothing gets cleared. **Fixed:** Clear Huk barrio strength in each Huk core state before removing its core.  
  Fix: `Move the clear_variable loop before the remove_core_of loop (or merge them).`

## common/decisions/IC_Influence.txt

- [x] `common/decisions/IC_Influence.txt:2599` (copy-paste) FACTORY_Investment_Slot_2..10 build office_park instead of industrial_complex. **Fixed:** Build civilian factories in foreign factory investment slots 2–10.  
  Fix: `Change `type = office_park` to `type = industrial_complex` in FACTORY_Investment_Slot_2 through _10.`
- [x] `common/decisions/IC_Influence.txt:4376` (other) Renewable investment tech/qualifier ladder is inconsistent: tech III-VII branches use `= N` while tech II uses `< 2`, and tech VI is skipped. **Fixed:** Check renewable investment capacity against each technology’s unlocked building level. Renewables VI grants no additional level, and VII grants level six.  
  Fix: `Likely `< 3`, `< 4`, `< 5`, `< 6` (and check renewables_VI vs VII); confirm intent.`
- [x] `common/decisions/IC_Influence.txt:4423` (var-unset) Foreign investment slot flags (RENEWABLE/FOSSIL/OFFICE/FACTORY/ARMS/AIR/ANTI_AIR/DOCK/AGRI/SI/WI/INFRA_Investment_N) are checked and cleared but never set, so every investment always picks slot 1 and the 10-slot system collapses to one. **Fixed:** Use active missions to track occupied slots across all 12 investment types so the decisions can find the next free slot and recognize active investments in existing saves.  
  Fix: `Add `set_country_flag = <TYPE>_Investment_N` next to each `activate_mission = <TYPE>_Investment_Slot_N` in all 12 Invest_in_* decisions (lines ~4419-5990).`
- [x] `common/decisions/IC_Influence.txt:5995` (dead-end) join_the_naval_treaty costs 100 PP but has no complete_effect, so it never adds the idea/flag that leave_the_naval_treaty checks. **Fixed:** Grant both the naval treaty idea and the signatory flag when a country joins.  
  Fix: `Add `complete_effect = { add_ideas = pacific_naval_treaty_adherent set_country_flag = pacific_naval_treaty_adherent }`.`
- [x] `common/decisions/IC_Influence.txt:6125` (copy-paste) target_influencer_3 clamps influence_array_val^2 instead of ^3. **Fixed:** Clamp the fourth influencer’s value after subtracting from it.  
  Fix: `Change `var = influence_array_val^2` to `var = influence_array_val^3` at line 6125.`

## common/decisions/IC_Insurgency_Decisions.txt

- [ ] `common/decisions/IC_Insurgency_Decisions.txt:9` (always-false) suppress_insurgents checks a state flag active_insurgency that is never set (it exists only as a country flag), so the decision never shows and its effect never applies. **Deferred:** The state-level strength has no setter. Malaya and Laos use separate country-level systems with incompatible counters.

## common/decisions/IMF_Decisions.txt

- [x] `common/decisions/IMF_Decisions.txt:423` (always-true) Weaken_Union_Protections availability uses NOT with two children (NAND), so it is available at temp_0 or temp_1, where the effect does nothing to the union level. **Fixed:** Allow the union decision at the three policy levels for which it has a downgrade effect.  
  Fix: ``NOT = { OR = { has_idea = policy_union_temp_0 has_idea = policy_union_temp_1 } }`.`
- [x] `common/decisions/IMF_Decisions.txt:461` (cancel-out) Weaken_Union_Protections: the temp_3 branch removes and re-adds policy_union_temp_3, and the next branch (also temp_3) is unreachable. **Fixed:** Remove the no-op level-three branch from both the decision and its automated counterpart so level three falls to level two.  
  Fix: `Delete the first temp_3 branch (lines 460-470) so temp_3 goes to temp_2.`
- [x] `common/decisions/IMF_Decisions.txt:621` (copy-paste) Cut_Healthcare_Benefits availability checks education_level_value instead of healthcare_level_value. **Fixed:** Check the healthcare policy level before cutting healthcare benefits.  
  Fix: `Change to `check_variable = { healthcare_level_value = 0 }`.`
- [x] `common/decisions/IMF_Decisions.txt:860` (copy-paste) Relax_Working_Hours_Limits visibility checks has_idea free_trade instead of increase_working_hours. **Fixed:** Match the working-hours decision’s visibility to its own increased-hours idea.  
  Fix: `Change visible to `NOT = { has_idea = increase_working_hours }`.`

## common/decisions/Indochina_War.txt

- [x] `common/decisions/Indochina_War.txt:762` (other) Indochina_Struggle_Border_Conflict_Anti_Commie target_root_trigger leaves out ProFrance nations, so its ProFrance branches (.5/.6, .13/.14) are dead and ProFrance has no border-war decision. **Fixed:** Include pro-France countries in the anti-communist Indochina border conflict decision so the existing pro-France outcome branches can run.  
  Fix: `Add `is_in_array = { FRA.StruggleInvolvedNationsIndochinaProFrance = ROOT.id }` to the OR at line 762.`

## common/decisions/Indonesia.txt

- [x] `common/decisions/Indonesia.txt:111` (other) Indonesia_War_3 charges 25 political power twice: once through `cost = 25` and again in complete_effect. **Fixed:** Removed the duplicate 25 political power deduction from Indonesia_War_3.  
  Fix: `Remove `add_political_power = -25` from complete_effect (or set cost = 0).`
- [x] `common/decisions/Indonesia.txt:296` (typo) Indonesia_3/5/6 deduct -0.50 money for a 5-unit cost (10x), unlike siblings, which use -0.100 for 10 and -0.150 for 15. **Fixed:** Charged five treasury units in Indonesia_3, Indonesia_5, and Indonesia_6, matching eligibility and the displayed cost. The money effect takes the same billion-dollar units as currentMoney.  
  Fix: `Use `money_change_temp = -0.050` at lines 296, 429 and 491.`
- [x] `common/decisions/Indonesia.txt:547` (always-false) darul_islam_0 cancel_trigger ANDs both conditions, so the mission only cancels when DAR has collapsed and di_tii is gone at the same time. **Fixed:** Made loss of Darul Islam legitimacy or removal of both rebellion modifiers sufficient to cancel the mission.  
  Fix: `Wrap the two children in `OR = { ... }`.`
- [x] `common/decisions/Indonesia.txt:632` (typo) Malformed number `0.0.5` in darul_islam_0 timeout else branch, so the stability gain is broken. **Fixed:** Corrected the malformed Darul Islam stability gain to 0.05.  
  Fix: ``add_stability = 0.05``
- [x] `common/decisions/Indonesia.txt:753` (scope) darul_islam_2: the `else` sits inside the `if` body instead of after it, so the low-legitimacy branch (remove di_tii, set DAR_Fucked_in_Ass) never runs as an else. **Fixed:** Moved the Darul Islam low-legitimacy outcome outside the preceding if block.  
  Fix: `Close the `if` block before `else = {` (move one `}` from line 759 to before line 753).`
- [ ] `common/decisions/Indonesia.txt:982` (dead-end) Flags gating Indonesian content are never set anywhere: INO_Aceh_Rebellion (aceh_rebellion_0), INO_Army_Reform (Indonesia_Reform_Army, line 2539, which also has an empty remove_effect), INO_Soekarno_Decree (Indonesia_Politics_7, line 1521), and Liberal_Indonesia (Indonesia_Politics_2 visible, line 1322; its only setter at events/Indonesia.txt:624 is commented out). **Deferred:** The July Decree has a localisation key but no event or focus that enacts it. Aceh and Liberal Indonesia are disabled, and the army reform has an empty outcome.
- [x] `common/decisions/Indonesia.txt:1165` (always-false) south_maluku_0: the `casualties_k > 25` branch is unreachable because `> 10` is checked first. **Fixed:** Evaluated the higher South Maluku casualty threshold before the lower one.  
  Fix: `Swap the order: check `casualties_k > 25` before `> 10`.`
- [ ] `common/decisions/Indonesia.txt:1662` (always-false) Indonesia_Politics_8: the Ali Sastroamidjojo + INO_Second_Sostroamidjojo_Cabinet branch (Kabinet Djuanda) is unreachable because the plain Ali branch at line 1620 matches first (and the flag is never set anyway). **Deferred:** The second-cabinet branch now has priority. The only scripted Ali appointment is his first cabinet, so a second-cabinet transition still needs implementation.  
  Fix: `Move the AND branch above the plain Ali branch.`
- [x] `common/decisions/Indonesia.txt:1862` (always-false) Indonesia_Politics_12 cancel_trigger ANDs approval > 0.70 with Natsir no longer leading, so the mission is not cancelled when Natsir leaves at low approval and still fires the Natsir event indonesia.8. **Fixed:** Cancelled the Natsir mission on a change of government while leaving approval as the success condition.  
  Fix: ``cancel_trigger = { NOT = { has_country_leader = { character = INO_Mohammad_Natsir ruling_only = yes } } }` (approval > 0.70 already completes the mission through available).`
- [x] `common/decisions/Indonesia.txt:2230` (other) Indonesia_Politics_17 remove_effect and Indonesia_Politics_18 complete_effect (line 2295) set INO_Approval_factor_var_temp but never call Add_INO_Approval_factor_var, so the approval change does nothing. **Fixed:** Applied the scripted approval adjustments for Indonesia_Politics_17 and Indonesia_Politics_18.  
  Fix: `Add `Add_INO_Approval_factor_var = yes` after lines 2233 and 2298.`

## common/decisions/JAP_decisions.txt

- [x] `common/decisions/JAP_decisions.txt:910` (copy-paste) JAP_Reintegrate_MHI_Decision shows a 25 money cost and checks currentMoney > 25, but only takes 20. **Fixed:** Charged 25 for Mitsubishi Heavy Industries reintegration, matching its tooltip and eligibility.  
  Fix: `money_change_temp = -25`
- [x] `common/decisions/JAP_decisions.txt:1356` (dead-end) JAP_Encourage_Farmers_Buying_Machines_From_Shosha keeps its whole effect in remove_effect, but days_remove is commented out, so the effect never runs. **Fixed:** Restored the 24-day timer for the Shosha farm machinery decision so its agricultural development effect runs.  
  Fix: `Uncomment days_remove = 24 (or move the effect into complete_effect).`
- [x] `common/decisions/JAP_decisions.txt:2258` (always-false) All four Maeo LDP post decisions need country flag LDP_Kishi_Retires, but nothing in the mod sets that flag, so these decisions can never be seen. **Fixed:** Set the LDP retirement flag when Kishi’s resignation becomes effective, unlocking Maeo for all four posts.  
  Fix: `Set LDP_Kishi_Retires when Kishi retires (e.g. in the relevant jap_kishi event), or drop the requirement.`

## common/decisions/JSD_Insurgency.txt

- [x] `common/decisions/JSD_Insurgency.txt:57` (copy-paste) Crush_the_JSD sets ssnp_crushed (copied from SSNP_Insurgency) instead of JSD_crushed, so The_JSD mission is never cancelled and keeps re-activating. **Fixed:** Set JSD_crushed when the insurgency is defeated.  
  Fix: `set_country_flag = JSD_crushed`
- [x] `common/decisions/JSD_Insurgency.txt:270` (copy-paste) In The_JSD timeout all four random_list branches lower JSD_Strength, although two of them show the positive tooltips 1_ins_tt/2_ins_tt (the KLFA version adds +1/+2). **Fixed:** Made both positive JSD strength rolls increase strength by the tooltip amount.  
  Fix: `Use JSD_Strength = 1 and = 2 in the first two branches.`

## common/decisions/Jebel_Adkhar_War.txt

- [x] `common/decisions/Jebel_Adkhar_War.txt:53` (scope) In SAU_Help_the_Immamate the aided country gives equipment to the helper instead of the other way round. ENG_Help_the_Sultanate (line 138) has the same inversion. **Fixed:** Sent equipment from Saudi Arabia and Britain to the Immamate and Sultanate, respectively.  
  Fix: `Run send_equipment from ROOT with target = SMI (SAU) and target = OMA (ENG).`
- [x] `common/decisions/Jebel_Adkhar_War.txt:106` (scope) create_unit is a country-scope effect, but here it is called in state scope (1102 = { ... }) with owner = PREV, so the spawned division probably fails. The same happens at line 191. **Refuted:** Installed engine documentation lists create_unit as supporting any scope, including the state scope used here.  
  Fix: `Move create_unit into the SMI/OMA country scope and use prioritize_location for a province in state 1102.`

## common/decisions/KMT_China_decisions.txt

- [x] `common/decisions/KMT_China_decisions.txt:583` (always-true) CHI_Rebellious_Troops activation checks CCW_Over as a country flag, but it is only ever set as a global flag, so NOT always passes. **Fixed:** Checked the global CCW_Over flag when activating the rebellious troops mission.  
  Fix: `NOT = { has_global_flag = CCW_Over }`
- [x] `common/decisions/KMT_China_decisions.txt:2209` (always-false) Eight Sino-American Taiwan decisions check global flag ROC_Taiwan, but the mod only sets ROC_taiwan (lowercase t), so they never show. **Fixed:** Matched all eight Taiwan decisions to the ROC_taiwan setter.  
  Fix: `Change to has_global_flag = ROC_taiwan`
- [x] `common/decisions/KMT_China_decisions.txt:3040` (dead-end) The Bribe_the_*_Clique and *_replace_*_as_governor decisions put their loyalty gain in remove_effect but have no days_remove, so remove_effect never fires and the player pays command power for nothing. **Fixed:** Applied loyalty changes immediately when paying for clique bribes or replacing governors.  
  Fix: `Add days_remove (e.g. days_remove = 30) or move the effects into complete_effect.`
- [x] `common/decisions/KMT_China_decisions.txt:3237` (typo) Bribe_the_Xikang_Clique has a second complete_effect block where its siblings use remove_effect, so the decision has duplicate keys. **Fixed:** Combined Xikang’s command power charge and loyalty reward in one complete effect.  
  Fix: `Rename the second block to remove_effect, matching the other Bribe_ decisions (and add days_remove).`

## common/decisions/KOR_Ministry_of_National_Defense.txt

- [x] `common/decisions/KOR_Ministry_of_National_Defense.txt:11` (always-false) Reform_Capital_Guard_Command needs date < 1950.1.1, which is never true in a 1950+ mod. Reform_Capital_Guard_Command2 (line 1624) requires this decision, so that one is unreachable too. **Fixed:** Kept the valid 1949 formation window and made the later reform check for the template created by the original decision.  
  Fix: `Widen the window (e.g. date < 1959.12.31).`
- [x] `common/decisions/KOR_Ministry_of_National_Defense.txt:1150` (copy-paste) Form_36th_Infantry_Division swaps the state and province ids: it uses province 7121 as a state and state 1127 as prioritize_location. **Fixed:** Corrected the 36th Infantry Division’s state and spawn province to 1127 and 7121.  
  Fix: `has_full_control_of_state = 1127; 1127 = { create_unit = { ... prioritize_location = 7121 } }`

## common/decisions/KOR_National_Assembly.txt

- [x] `common/decisions/KOR_National_Assembly.txt:64` (dead-end) In every bill, clr_country_flag = law_passing runs only if naseat > 100 when the bill is removed. A failed vote leaves law_passing set forever, which hides and blocks every other bill. **Fixed:** Cleared the voting lock and support state when any of the 69 bills ends, including after failed votes.  
  Fix: `Move clr_country_flag = law_passing and clear_support_types = yes outside the if in every bill.`
- [x] `common/decisions/KOR_National_Assembly.txt:156` (copy-paste) labor_standards_act copies the military-training variable changes and the KOR_improve_force_situation_TT tooltip from the_military_service_act. **Fixed:** Removed military training effects and their tooltip from the Labor Standards Act.
- [x] `common/decisions/KOR_National_Assembly.txt:576` (always-false) the_anticommunism_education_act and the_cultural_interactions_and_development_act check *_enabled flags, but the focuses set the flags without the _enabled suffix, so these bills never show. **Fixed:** Matched both National Assembly bill visibility checks to the flags set by their North Korea focuses, including on existing saves.  
  Fix: `Set the *_enabled flags in KOR_50s_North_Korea.txt lines 148 and 182.`

## common/decisions/MD4_NATO.txt

- [x] `common/decisions/MD4_NATO.txt:136` (dead-end) join_NATO needs every NATO member to hold NATO_Ratified_@ROOT, but the only decision that set it (ratify_country_accession) is commented out, so no country can join while any member exists. **Fixed:** Restored the existing targeted NATO ratification decision so members can approve candidates’ accession.  
  Fix: `Restore ratify_country_accession, or set the ratification flags in the NATO.7 event response.`

## common/decisions/PHI_Decisions.txt

- [x] `common/decisions/PHI_Decisions.txt:500` (scope) PHI_Invest_in_Manila_Bay_Fisheries checks that a neighbouring state of 327 is PHI-owned and has free slots, but the effect picks any random neighbour with no limit, so the factories can go to a state that is not owned or has no slots. Lines 536 and 582 have the same gap. **Fixed:** Limited Manila Bay projects to eligible Philippine neighbors and placed the Cebu dockyard in the state checked by its decision.  
  Fix: `Add limit = { is_owned_by = PHI free_building_slots = { building = industrial_complex size > 1 } } to random_neighbor_state (and similar limits at 536/582).`

## common/decisions/PRC_50s.txt

- [x] `common/decisions/PRC_50s.txt:894` (typo) Six land-reform decisions call undefined scripted effect PRC_socialist_transformation_update (lowercase s/t); only PRC_Socialist_Transformation_update exists, so the call is silently ignored. **Fixed:** Called the defined socialist transformation update effect in all six land reform decisions.

## common/decisions/PRC_Cultural_Revolution.txt

- [x] `common/decisions/PRC_Cultural_Revolution.txt:27` (other) The_Excesses_of_the_Red_Guards has two visible blocks; the second, empty one may override tag = PRC. Its complete_effect also has no anarchy4->anarchy5 branch, unlike timeout_effect. **Fixed:** Removed the duplicate visibility block and advanced anarchy from stage four on completion as on timeout.  
  Fix: `Delete the empty visible block at line 27; add the anarchy4 branch to complete_effect if intended.`

## common/decisions/PRC_GLF_decisions.txt

- [x] `common/decisions/PRC_GLF_decisions.txt:1439` (always-false) PRC_GLF_Train_the_Militia_decision is visible only with flag PRC_50s_People_s_Commune_Movement_flag, which is never set anywhere. **Fixed:** Unlock militia training after the People's Commune Movement focus and grant five army experience on completion. This also works in saves that already completed the focus.  
  Fix: `Add set_country_flag = PRC_50s_People_s_Commune_Movement_flag to the PRC_50s_People_s_Commune_Movement focus reward.`
- [x] `common/decisions/PRC_GLF_decisions.txt:1879` (always-false) PRC_GLF_Return_to_the_Production_Team_System_decision is gated on a country flag that is never set (the name is a focus id), so the decision can never be visible. **Fixed:** Unlocked the one-time production team decision directly from its prerequisite focus, including for existing saves.  
  Fix: `Set the flag in the focus completion_reward, or use has_completed_focus = PRC_50s_Half_Wage_And_Half_Supply_System (and drop the clr_country_flag).`

## common/decisions/Portugese_Colonial_Wars.txt

- [x] `common/decisions/Portugese_Colonial_Wars.txt:285` (copy-paste) NLF_External_Support computes manpower/army XP from VIN.nlf_funding (a single donor's variable) instead of the summed global_nlf_funding computed a few lines later. **Fixed:** Calculated NLF manpower and army experience after aggregating all donors’ funding.  
  Fix: `Move the manpower/xp lines after the every_country sum and use global_nlf_funding.`
- [x] `common/decisions/Portugese_Colonial_Wars.txt:351` (always-true) OR of three NOT has_government checks is always true, so communist countries see (and, with no government check in available, can take) Increase/Decrease_VIE_Funding; same pattern in LOS funding visible blocks. **Fixed:** Restricted the decisions to fund the Vietnamese and Laotian governments to non-communist donors.  
  Fix: `Replace the OR with NOT = { OR = { has_government = communism has_government = maoism has_government = trotskyism } }.`
- [x] `common/decisions/Portugese_Colonial_Wars.txt:407` (always-true) GNB_Established_State is checked in 13 places but never set by any file, so all NOT checks are always true and the PAIGC decisions/missions never shut off after independence. **Fixed:** Marked Guinea-Bissau established on liberation, scoped expulsion checks to Guinea-Bissau, and ended recurring PAIGC support.  
  Fix: `Set GNB_Established_State on GNB in the independence outcome (e.g. gbn_colonial_war.301) and scope lines 481/499 as GNB = { ... }.`
- [x] `common/decisions/Portugese_Colonial_Wars.txt:912` (copy-paste) Attack_Bissau_from_the_South is an exact copy of the North attack and uses state 1282 instead of the southern base state 1284. **Fixed:** Launched the southern Bissau attack from the same state targeted by the Portuguese southern-base raid.  
  Fix: `Replace 1282 with 1284 at lines 912, 913 and 926.`

## common/decisions/Religious_Decisions.txt

- [x] `common/decisions/Religious_Decisions.txt:156` (copy-paste) Shia_Missionaries caps radical_shiaism growth using islamism popularity instead of radical_shiaism. **Fixed:** Capped Shia missionary popularity growth using radical_shiaism’s own popularity.  
  Fix: `Change the limit to radical_shiaism < 0.25.`

## common/decisions/SGP.txt

- [x] `common/decisions/SGP.txt:4` (dead-end) SGP_Modernize_Port_dec activates on SGP_Modernize_Port_flag and swaps out idea SGP_Modernizing_Port, but nothing in the mod sets the flag or adds that idea. **Fixed:** Start Singapore's 725-day port modernization when the Economic Development Board is established. Complete the project for existing saves with the EDB flag and use the defined idea and decision names.

## common/decisions/SIA.txt

- [x] `common/decisions/SIA.txt:205` (copy-paste) SIA_Triangle_Minus_Support_Sarit sets SIA_Sakdina_Support_temp but calls SIA_Phibunsongkram_Support_effect, so it changes Phibun support (with an unset temp) instead of Sarit's. **Fixed:** Call the Sakdina support effect when Sarit's support decreases.  
  Fix: `Replace with SIA_Sakdina_Support_effect = yes.`
- [x] `common/decisions/SIA.txt:309` (copy-paste) SIA_Triangle_Minus_Support_Phao sets SIA_Diamond_Ring_Support_temp but calls SIA_Phibunsongkram_Support_effect. **Fixed:** Call the Diamond Ring support effect when Phao's support decreases.  
  Fix: `Replace with SIA_Diamond_Ring_Support_effect = yes.`
- [x] `common/decisions/SIA.txt:1012` (copy-paste) SIA_Triangle_Use_Police_to_Clamp_Down_Phibun_Phao_Phase_II requires Sarit_Selected_flag (copied from the Sarit variant) though it reduces Phibun support. **Fixed:** Gate Phao's police clampdown against Phibun on the Phibun path flag.  
  Fix: `Change line 1012 to has_country_flag = SIA_Triangle_Phibun_Selected_flag.`
- [x] `common/decisions/SIA.txt:1299` (copy-paste) SIA_1957_Election_Decision_Hide is visible only when the toggle flag is NOT set, identical to Show, so Hide appears when nothing is shown and disappears after Show. **Fixed:** Make Show clear the flag and Hide set it so both agree with the election decisions' visibility checks.  
  Fix: `Change line 1299 to has_country_flag = SIA_1957_Election_Decision_Toggle_flag.`
- [x] `common/decisions/SIA.txt:1462` (always-true) Allow/Reject Freedom of Speech are meant to be exclusive but check SIA_1957_Election_Freedom_of_Speech_Chosen, which is never set; each sets a different flag, so both can be taken. **Fixed:** Make the two freedom of speech choices exclusive by checking the other decision's outcome flag.  
  Fix: `Have Allow check NOT Rejected_flag and Reject check NOT Allowed_flag (mirroring the Pridi pair).`
- [x] `common/decisions/SIA.txt:2019` (copy-paste) SIA_Invest_in_Thai_Tourism checks for a free office_park slot in state 883 but builds the office park in state 882. **Fixed:** Build the Thai tourism office park and tourism infrastructure in Bangkok, the state checked for a free slot.  
  Fix: `Use the same state in both (likely 883).`
- [x] `common/decisions/SIA.txt:2476` (other) Isan irrigation mission requires two new water_infrastructure levels: req is set to current level + 1 and then compared with strict >. **Fixed:** Complete the Isan irrigation mission as soon as the selected state reaches its required water infrastructure level.  
  Fix: `Use > the unincremented level, or compare with >= (NOT < req).`

## common/decisions/SOV.txt

- [x] `common/decisions/SOV.txt:907` (dead-end) Khrushchev Ukraine mission fires Khrushchev_Ukraine.2 (line 907) and Khrushchev_Ukraine.1 (line 966), but neither event nor the namespace exists anywhere in the mod. **Fixed:** Remove the two undefined Khrushchev in Ukraine event calls while retaining the reconstruction milestones and Khrushchev replacement flag.

## common/decisions/SSNP_Insurgency.txt

- [x] `common/decisions/SSNP_Insurgency.txt:28` (always-false) The SSNP_Coup mission puts all of its effects (the coup news event, LEB turning fascist, state cleanup) in complete_effect, but available = { always = no } means it can never complete. There is also no timeout_effect, so the coup never happens. **Fixed:** Resolve the SSNP coup when the mission timer expires and cancel it if the insurgency ends first.  
  Fix: `Rename complete_effect to timeout_effect`

## common/decisions/Somalia.txt

- [x] `common/decisions/Somalia.txt:6` (always-false) Onwards_to_Mogadishu requires tag = ETH AND tag = SOM in both allowed and visible (lines 21-24), so the decision can never be shown. **Fixed:** Make Onwards to Mogadishu available to Ethiopia during its war with Somalia by removing the conflicting Somali gates.  
  Fix: `allowed = { tag = ETH }; in visible keep tag = ETH and has_war_with = SOM, and remove tag = SOM and has_war_with = ETH`

## common/decisions/Swf_decisions.txt

- [x] `common/decisions/Swf_decisions.txt:20` (dead-end) The ENG fleet-mobilisation decision fires eng_mobilization.1, which does not exist. Only eng_mobilization.2 is defined, in events/Recommission_the_Fleets.txt. **Fixed:** Fire the defined Royal Navy reserve mobilization news event, eng_mobilization.2.  
  Fix: `news_event = eng_mobilization.2`

## common/decisions/UN_Kashmir_Refferendum.txt

- [x] `common/decisions/UN_Kashmir_Refferendum.txt:130` (always-false) PAK_Kashmir_Refferendum_AI and RAJ_Kashmir_Refferendum_AI re-arm themselves in complete_effect (lines 130-132 and 186-188), but available is always = no. The loop therefore never repeats, and AI support rises only once per activation instead of every 15 days. **Fixed:** Rearm both AI Kashmir campaigns from their 15-day timeout callbacks until the referendum ends.  
  Fix: `Move activate_mission = <self> into timeout_effect in both missions; cancel_trigger already stops them when the referendum ends`

## common/decisions/US_HOUSE.txt

- [x] `common/decisions/US_HOUSE.txt:2632` (other) Food_Stamp_Act idea applied in complete_effect when the vote starts, so it is granted even if the bill fails. **Fixed:** Grant the food stamp program only after the Food Stamp Act passes.  
  Fix: `Move add_ideas = food_stamp_program into the usa_last_bill_result = 1 branch`
- [x] `common/decisions/US_HOUSE.txt:2749` (other) Fair_Tax_Act tax_increase timed idea applied in complete_effect when the vote starts, so it is granted even if the bill fails. **Fixed:** Apply the Fair Tax Act's timed tax increase and record its duration only after passage.  
  Fix: `Move lines 2749-2751 into the success branch`
- [x] `common/decisions/US_HOUSE.txt:2790` (copy-paste) Coal_Act grants Drug_Efficacy_Amendment at vote start (copied from The_Drug_Efficacy_Amendment). **Fixed:** Remove the copied Drug Efficacy Amendment from the Coal Act.  
  Fix: `Remove line 2790`
- [x] `common/decisions/US_HOUSE.txt:2911` (copy-paste) Crime_Control_and_Safe_Streets_Act grants Drug_Efficacy_Amendment at vote start (copy-paste). **Fixed:** Remove the copied Drug Efficacy Amendment from the Crime Control and Safe Streets Act.  
  Fix: `Remove line 2911`
- [x] `common/decisions/US_HOUSE.txt:4043` (other) Occupational_Safety_and_Health_Act adds safety_regulations at vote start and again on success. **Fixed:** Grant safety regulations only after the Occupational Safety and Health Act passes.  
  Fix: `Remove line 4043`
- [x] `common/decisions/US_HOUSE.txt:4084` (copy-paste) Consumer_Product_Safety_Act applies consumer-protection ideas at vote start and its success branch grants equal_pay_act/foreign power projection copied from another bill. **Fixed:** Enact or strengthen consumer protections on passage, with mutually exclusive upgrades and without the unrelated equal-pay and foreign-power rewards.  
  Fix: `Move lines 4084-4085 into the success branch and remove the equal_pay_act/foreign power lines`
- [x] `common/decisions/US_HOUSE.txt:4126` (other) Foreign_Assistance_Act adds foriegn_assistance_act at vote start and again on success. **Fixed:** Grant the foreign assistance spirit only after the Foreign Assistance Act passes.  
  Fix: `Remove line 4126`
- [x] `common/decisions/US_HOUSE.txt:4166` (other) Equal_Pay_Act adds equal_pay_act at vote start and again on success. **Fixed:** Grant the Equal Pay Act spirit only after passage.  
  Fix: `Remove line 4166`
- [x] `common/decisions/US_HOUSE.txt:4204` (copy-paste) Public_Broadcasting_Act grants war_on_poverty (both at vote start and on success), copied from the War on Poverty bill. **Fixed:** Grant the existing public media spirit for the existing 2250-day duration on passage of the Public Broadcasting Act.
- [x] `common/decisions/US_HOUSE.txt:4249` (other) Revenue_and_Expenditure_Control_Act adds war_taxes at vote start and again on success. **Fixed:** Apply war taxes and track their duration only after the Revenue and Expenditure Control Act passes.  
  Fix: `Remove lines 4249-4251`
- [x] `common/decisions/US_HOUSE.txt:4292` (other) Economic_Stabilization_Act adds economic_gradualism at vote start and again on success. **Fixed:** Apply economic gradualism and track its duration only after the Economic Stabilization Act passes.  
  Fix: `Remove lines 4292-4294`
- [x] `common/decisions/US_HOUSE.txt:4352` (dead-end) Metric_Conversion_Act fires undefined event US_METRIC.1. **Fixed:** Remove the undefined Metric Conversion event call. The bill retains its spirit, political power and existing Congress notification.  
  Fix: `Define the event or remove the call`
- [x] `common/decisions/US_HOUSE.txt:7565` (other) add_ideas = State_Education_Autonomy_Act references an idea not defined anywhere, so the bill has no effect. **Fixed:** Define the State Education Autonomy Act spirit with a small education gain modifier. Both passage and repeal now resolve to an existing spirit.  
  Fix: `Define the idea or point to an existing one`
- [x] `common/decisions/US_HOUSE.txt:8338` (other) add_ideas = Student_Freedom_of_Choice_Act references an idea not defined anywhere, so the bill has no effect. **Fixed:** Define the Student Freedom of Choice Act spirit with the same research-rate bonus as the existing school-choice legislation.  
  Fix: `Define the idea or point to an existing one`
- [x] `common/decisions/US_HOUSE.txt:8977` (other) add_ideas = Balanced_Budget_Amendment_Act references an idea not defined anywhere, so the bill has no effect. **Fixed:** Grant the existing balanced_budget_amendment spirit used by the US balanced-budget focus.  
  Fix: `Define the idea or point to an existing one`
- [x] `common/decisions/US_HOUSE.txt:9454` (other) add_ideas = Abolished_Agricultural_Subsidies references an idea not defined anywhere, so the bill has no effect. **Fixed:** Remove agricultural price controls on passage, as the existing Cut Farm Subsidies bill does.  
  Fix: `Define the idea or point to an existing one`
- [x] `common/decisions/US_HOUSE.txt:12616` (other) add_ideas = Universal_Childcare_Benefits_Act references an idea not defined anywhere, so the bill has no effect. **Fixed:** Grant the existing Universal Child Care spirit on passage of Universal Childcare Benefits.  
  Fix: `Define the idea or point to an existing one`
- [x] `common/decisions/US_HOUSE.txt:16202` (copy-paste) Enviromental_Protection_Act84_Vote tooltip promises Strengthened_EPA but the pass branch adds EPA_Expanded. **Fixed:** Align the 1984 Environmental Protection Act preview with its enacted EPA Expanded spirit and Congress summary.  
  Fix: `Make tooltip and effect use the same idea`
- [x] `common/decisions/US_HOUSE.txt:16246` (copy-paste) Enviromental_Protection_Act88_Vote has the same Strengthened_EPA (tooltip) vs EPA_Expanded (effect) mismatch. **Fixed:** Align the 1988 Environmental Protection Act preview with its enacted EPA Expanded spirit and Congress summary.
- [x] `common/decisions/US_HOUSE.txt:17428` (copy-paste) Drug_Addiction_Treatment_Act_Vote tooltip shows decrease_war_on_drugs x2 but the pass branch runs increase_war_on_drugs x2 (opposite effect). **Fixed:** Make the Drug Addiction Treatment Act ease the war on drugs twice, matching the bill preview.  
  Fix: `Change hidden lines to decrease_war_on_drugs = yes`
- [x] `common/decisions/US_HOUSE.txt:18554` (copy-paste) Chaffee_Gephardt_Tax_Reform_Act_Vote tooltip shows increase_tax_rate x2 + decrease_corporate_tax_rate, but effect applies increase_tax_rate x1 + increase_corporate_tax_rate. **Fixed:** Make Chaffee–Gephardt tax reform raise the general tax rate twice and lower the corporate tax rate, matching the preview.
- [x] `common/decisions/US_HOUSE.txt:18882` (other) Phase 1 confirmed: undefined ideas added on bill pass in this range (Fostercare_and_Adoption_Reform_Act 18882/18891, Abolished_FEC 18927/18935, American_Manufacturing_Modernization_Act 19141/19149, Federal_Energy_Reorganization_Act 19673/19684, Alternative_Energy_Development_Fund_Act 20220/20231, Government_Guaranteed_Jobs_Program 21142/21154, Peace_Corps_Expansion_Act 21320/21328, Consumer_Protection_Act 21640); the bill's main effect silently does nothing. **Fixed:** Add +1% stability for foster care reform, an FEC abolition marker, +5% industry research for manufacturing modernization, +5% in the relevant energy research categories for each energy act, +1% workforce ratio for guaranteed jobs, and +5% foreign influence for Peace Corps expansion. The earlier batch restored the Consumer Protection idea.  
  Fix: `Define the ideas or point to existing ones`
- [x] `common/decisions/US_HOUSE.txt:19962` (copy-paste) National_Oil_Import_Authority_Act_Vote pass branch adds add_political_power = 30 twice while tooltip shows once. **Fixed:** Award political power once when the National Oil Import Authority Act passes.  
  Fix: `Remove duplicated add_political_power line`
- [x] `common/decisions/US_HOUSE.txt:20051` (copy-paste) Federal_Energy_Corporation_Act_Vote pass branch is copied from National_Oil_Import_Authority: double PP and hidden Clear_USA_Oil_Prices_Controls not in tooltip. **Fixed:** Award political power once and remove the copied oil-price-control effect from the Federal Energy Corporation Act.  
  Fix: `Remove duplicate PP line and Clear_USA_Oil_Prices_Controls (or add to tooltip)`
- [x] `common/decisions/US_HOUSE.txt:20230` (copy-paste) Alternative_Energy_Development_Fund_Act_Vote pass branch adds step_towards_private alongside step_towards_planned; not in tooltip and contradicts the bill. **Fixed:** Remove the unadvertised private-ownership shift from the Alternative Energy Development Fund Act.  
  Fix: `Remove step_towards_private = yes`
- [x] `common/decisions/US_HOUSE.txt:21640` (copy-paste) Consumer_Protection_Act84_Vote tooltip adds Consumer_Protection_Act_of_1984 and removes two ideas, but the effect adds undefined idea Consumer_Protection_Act and removes nothing. **Fixed:** Grant the defined 1984 Consumer Protection Act spirit and remove both earlier consumer protection spirits on passage.  
  Fix: `Copy the tooltip effects into the hidden pass branch`
- [x] `common/decisions/US_HOUSE.txt:21767` (copy-paste) Energy_Modernization_Act_Vote tooltip adds Energy_Modernization_Act but effect adds Future_Energy_Research_Act. **Fixed:** Grant Energy Modernization when its bill passes and identify it correctly in the Congress summary.  
  Fix: `Use add_ideas = Energy_Modernization_Act`
- [x] `common/decisions/US_HOUSE.txt:22524` (copy-paste) Civil_and_Voting_Rights_Restoration_and_Enforcement_Act_Vote applies focus_adjustment_USA +0.01 while tooltip says +0.005. **Fixed:** Match the voting-rights restoration preview to the enacted national election adjustment of 0.01 and the existing political power reward.
- [x] `common/decisions/US_HOUSE.txt:22673` (other) Civil_Rights_Act91_Vote tooltip promises usa_civil_rights_1991 idea and +30 PP but pass branch only runs decrease_later_day_racial_modifier. **Fixed:** Grant the Civil Rights Act of 1991 spirit and 30 political power on passage, matching the bill preview.  
  Fix: `Add add_ideas = usa_civil_rights_1991 and add_political_power = 30 to the pass branch`
- [x] `common/decisions/US_HOUSE.txt:23710` (dead-end) McCarran_Walter_Act_Override fires news events McCarran_Walter_Act.1/.2 which are not defined anywhere (Phase 1 confirmed). **Fixed:** Use defined Congress outcome notifications for the McCarran–Walter override vote.  
  Fix: `Define the events or remove the calls`

## common/decisions/VIE.txt

- [x] `common/decisions/VIE.txt:1439` (copy-paste) VIE_Huu_Weapon_Shipment_FRA sets influence_target = FRA.id, so France gains influence in France instead of in Vietnam. **Fixed:** Apply the French arms shipment's French influence gain to Vietnam.  
  Fix: `influence_target = THIS.id`
- [x] `common/decisions/VIE.txt:1512` (copy-paste) VIE_Huu_Weapon_Shipment_ENG is copied from the FRA version: it raises French influence in France rather than British influence in Vietnam. **Fixed:** Apply the British arms shipment's influence gain to Vietnam and attribute it to Britain.  
  Fix: `tag_index = ENG.id and influence_target = THIS.id`
- [x] `common/decisions/VIE.txt:1591` (copy-paste) VIE_Huu_Weapon_Shipment_ROC sets influence_target = CHI.id, so China gains influence in China instead of in Vietnam. **Fixed:** Apply the Chinese arms shipment's Chinese influence gain to Vietnam.  
  Fix: `influence_target = THIS.id`
- [x] `common/decisions/VIE.txt:2997` (copy-paste) VIE_Cadre_1768 checks and modifies state 881 instead of 1768, so it duplicates VIE_Cadre_881 and state 1768 never gets cadres. **Fixed:** Check ownership and add the civil action cadres modifier in state 1768.  
  Fix: `Replace 881 with 1768 at lines 2997 and 3010`
- [x] `common/decisions/VIE.txt:4475` (copy-paste) VIE_VinhHao_Soda_Factory needs state 1759, but its remove_effect builds in state 1289 (Phan Rang/Phan Ri) instead. **Fixed:** Require the player to own state 1289, which contains Phanri-Port near the Vinh Hao factory and receives the construction.  
  Fix: `1759 = { ... } in remove_effect`

## common/decisions/Yugosslavia_Influence_Decisions.txt

- [x] `common/decisions/Yugosslavia_Influence_Decisions.txt:699` (dead-end) informbiro_the_Crusaders complete_effect activates a mission The_Crusaders that does not exist. **Fixed:** Remove the call to an undefined Crusaders mission when Informbiro meets the garrison requirement. The separate Croatian uprising category is disabled.
- [x] `common/decisions/Yugosslavia_Influence_Decisions.txt:783` (copy-paste) Two else_if branches both test yug_cominformistplot = 6, so the YUG_brand_rankovic_a_traitor branch can never run. **Fixed:** Route stage seven of the Cominformist plot to the focus that brands Rankovic a traitor.  
  Fix: `line 783: check_variable = { yug_cominformistplot = 7 }`

## common/decisions/_generic_decisions.txt

- [x] `common/decisions/_generic_decisions.txt:636` (copy-paste) In The_Media_Cycle_RUS, the April branch sets the month to 7 instead of 4 (the same error is repeated for next and second_next at lines 796 and 956). **Fixed:** Use month four for the April branches of all three Russian media-cycle dates.  
  Fix: `Set ..._month = 4 at lines 636, 796, 956`
- [x] `common/decisions/_generic_decisions.txt:1206` (copy-paste) The Modernization mission compares MLA's GDP with CAM twice, and a rival is missing (likely INO, which the success effect destabilises). **Fixed:** Compare Malaysia's GDP with Indonesia instead of checking Cambodia twice.  
  Fix: `line 1206: MLA.grossdomesticproduct > INO.grossdomesticproduct`
- [x] `common/decisions/_generic_decisions.txt:2436` (copy-paste) UN_CEASEFIRE_RAJ_1962 has allowed = { tag = PRC }, but it is only activated in RAJ scope, so the RAJ ceasefire mission never starts. **Fixed:** Allow the India-side 1962 ceasefire mission in Indian scope, matching its event caller.  
  Fix: `allowed = { tag = RAJ }`
- [x] `common/decisions/_generic_decisions.txt:2690` (scope) The_Lhasa_Uprising mission (allowed tag = PRC) runs white_peace = PRC in PRC scope, so PRC makes peace with itself and the war with TIB continues. **Fixed:** Have PRC end the Lhasa Uprising by making peace with Tibet when the annexation threshold is unmet.  
  Fix: `white_peace = TIB`

## common/decisions/arab_league_decisions.txt

- [x] `common/decisions/arab_league_decisions.txt:867` (typo) Peacekeeping send_equipment uses unbracketed TARGET_TAG so meta_effect never substitutes the tag. **Fixed:** Substitute the selected country tag in the peacekeeping equipment transfer.  
  Fix: `target = [TARGET_TAG]`
- [x] `common/decisions/arab_league_decisions.txt:903` (scope) Intervention call-to-arms excludes countries at war with ROOT (UNS) instead of the intervention target. **Fixed:** Exclude Arab League countries at war with the intervention beneficiary from the call to arms.  
  Fix: `has_war_with = PREV`
- [x] `common/decisions/arab_league_decisions.txt:1004` (other) tag = UNS.arab_league_nation_target compares a tag to a variable, which tag does not support; the target is not excluded from paying aid. **Fixed:** Compare member country IDs with the stored aid recipient so the recipient is exempt from its own levy.  
  Fix: `NOT = { check_variable = { THIS.id = UNS.arab_league_nation_target } }`
- [x] `common/decisions/arab_league_decisions.txt:1127` (copy-paste) Increase Session Length resolution fires the Release Nation news event (.25). **Fixed:** Show a dedicated news event when the Arab League extends its sessions to eight months.
- [x] `common/decisions/arab_league_decisions.txt:1152` (copy-paste) Reset Session resolution fires ARAB_LEAGUE_RESOLUTION.26, the release-nation demand event. **Fixed:** Show a dedicated news event when the Arab League restores four-month sessions.
- [x] `common/decisions/arab_league_decisions.txt:1190` (dead-end) Unification resolutions (actions 19-28) fire ARAB_LEAGUE_RESOLUTION.200, which is not defined. **Fixed:** Define and localise the member notification used by Arab League unification resolutions 19–28.

## common/decisions/categories/00_decision_categories.txt

- [x] `common/decisions/categories/00_decision_categories.txt:307` (always-false) North Yemen Civil War category checks a country flag that is only set as a global flag. **Fixed:** Use the global North Yemen Civil War flag that the event sets and that war cleanup clears.  
  Fix: `has_global_flag = North_Yemen_Civil_War`

## common/decisions/categories/ITA_decision_categories.txt

- [x] `common/decisions/categories/ITA_decision_categories.txt:13` (always-false) allowed requires both alternative socialism flags (visible uses OR), and allowed is evaluated at game start before either exists. **Fixed:** Allow original Italy to see the socialism category once either existing path flag is set.  
  Fix: `allowed = { original_tag = ITA }`

## common/decisions/categories/KMT_decision_categories.txt

- [x] `common/decisions/categories/KMT_decision_categories.txt:13` (always-true) OR of NOT ROC_Victory / NOT PRC_Victory is true unless both are set, so the civil war category never hides after one side wins. **Fixed:** Hide the Chinese Civil War missions category after either side's victory flag is set.  
  Fix: `NOT = { OR = { has_global_flag = ROC_Victory has_global_flag = PRC_Victory } }`

## common/decisions/categories/PRC_decision_categories.txt

- [x] `common/decisions/categories/PRC_decision_categories.txt:198` (always-false) Great Leap Forward category visible on a flag that is never set. **Fixed:** Show the Great Leap Forward decision category using the flag set by its launch event and effect.

## common/decisions/cuba_uprising.txt

- [x] `common/decisions/cuba_uprising.txt:6` (dead-end) Uprising mission has available = always no and only a complete_effect (no timeout_effect), so its effects never run. **Fixed:** Run the Cuban uprising on timeout after insurgency reaches 100, avoiding forced activation and a retry of the event that starts the insurgency.  
  Fix: `Move the complete_effect body into timeout_effect`
- [x] `common/decisions/cuba_uprising.txt:98` (copy-paste) Cuban decisions check Kenyan states 966/1061/1292 instead of Cuban states 1111-1113. **Fixed:** Check Cuban states 1111–1113 for garrisons in the liquidation decision and the recurring uprising mission.  
  Fix: `Replace 966/1061/1292 with 1111/1112/1113`
- [x] `common/decisions/cuba_uprising.txt:110` (always-true) Liquidate availability OR includes is_subject = no, so it is available to any independent Cuba regardless of insurgency/garrisons. **Fixed:** Require Cuban independence, low insurgency, and all three garrisons for liquidation. Clear the actual insurgency state markers on success.  
  Fix: `Move is_subject = no out of the OR`

## common/decisions/debug_decisions.txt

- [x] `common/decisions/debug_decisions.txt:857` (copy-paste) WGR_load_tree_WGR_60s loads the Adenauer_49 tree (duplicate of WGR_load_tree_Adenauer_49). **Fixed:** Load the defined WGR_60s focus tree from the corresponding debug decision.

## common/decisions/korean_war.txt

- [x] `common/decisions/korean_war.txt:156` (dead-end) PRC reinforcement chain requires KPA_INTERVENTION_1 / sent_reinforcements_to_korea1, only set by the commented-out cross_the_yalu_river decision. **Fixed:** Gate the first follow-up Chinese reinforcement decision on the active Yalu intervention event's flag and China's war with South Korea.
- [x] `common/decisions/korean_war.txt:196` (always-false) Checks global flags sent_reinforcements_to_korea2/3 but they are set as PRC country flags. **Fixed:** Check the second- and third-wave reinforcement flags in PRC country scope, matching the effects that set them.  
  Fix: `has_country_flag = sent_reinforcements_to_korea2 / 3`
- [x] `common/decisions/korean_war.txt:256` (scope) operation_ripper (KOR) checks KPA_INTERVENTION_1 on KOR, but it is a PRC flag (and never set). **Fixed:** Gate South Korea's Operation Ripper on the active Yalu intervention and South Korea's war with China.  
  Fix: `PRC = { has_country_flag = KPA_INTERVENTION_1 }`
- [x] `common/decisions/korean_war.txt:271` (always-false) Korean_War_Ceasefire has allowed = always no, so USA activate_mission (line 421) cannot activate it. **Fixed:** Allow the USA to start the Korean War ceasefire mission, matching both mission activation callers.  
  Fix: `allowed = { tag = USA }`

## common/decisions/rgo_development_indevalpha.txt

- [x] `common/decisions/rgo_development_indevalpha.txt:108` (typo) Chukotka highlight state id is 192644 (paste of 192+644). **Fixed:** Highlight Chukotka state 644 in its first aluminium development decision.  
  Fix: `state = 644`

## common/decisions/rgo_development_northamerica.txt

- [x] `common/decisions/rgo_development_northamerica.txt:119` (typo) remove_effect increments a variable missing the _duration suffix, so the days_remove duration never grows. **Fixed:** Advance the actual construction-duration variables for six Arizona and Magma steel decisions.  
  Fix: `var = <name>_develop_duration`
- [x] `common/decisions/rgo_development_northamerica.txt:353` (copy-paste) steel_arizona_IV requires the tier II flag, and its has_state_flag check has no flag name. **Fixed:** Require stage III before Arizona steel stage IV and check the named stage-IV completion flag.  
  Fix: `has_state_flag = steel_arizona_III_developed; add flag = steel_arizona_IV_developed`
- [x] `common/decisions/rgo_development_northamerica.txt:510` (copy-paste) steel_magma_I (state 376) checks infrastructure and its own completion flag on state 377. **Fixed:** Check Magma's infrastructure and its own completion flag in state 376. Keep the separate Arizona stage-III prerequisite in state 377.  
  Fix: `Use 376 for these checks`

## common/decisions/soviet_international_detente_category.txt

- [x] `common/decisions/soviet_international_detente_category.txt:41` (always-false) Demilitarizing_Germany requires Demilitarize_Germany_yes_1/2/3 global flags that are never set. **Fixed:** Unlock the demilitarization proposal after the Beria–Malenkov focus. West Germany can accept or reject it, and acceptance only changes the designated states it owns.

## common/decisions/trieste_crisis.txt

- [x] `common/decisions/trieste_crisis.txt:65` (copy-paste) Defender on_cancel uses YUG_koper.2 (Italy annexes Koper) though comment says Yugoslavia keeps Koper. **Fixed:** Fire Yugoslavia’s Koper-retention event when the Koper border war is cancelled.  
  Fix: `on_cancel = YUG_koper.1`
- [x] `common/decisions/trieste_crisis.txt:68` (other) ita_annexed_koper is set as soon as the border war starts, before any outcome. **Fixed:** Set `ita_annexed_koper` in the Italian victory event after transferring Koper to Italy.  
  Fix: `Set it in the Italian-win event instead`

## common/decisions/west_african_federation.txt

- [x] `common/decisions/west_african_federation.txt:466` (copy-paste) Sierra Leone integration installs Ivory Coast's Houphouet-Boigny as leader. **Fixed:** Remove the copied Ivorian leader from Sierra Leone’s partial integration so Sierra Leone retains its own nationalist leader from country history.
- [x] `common/decisions/west_african_federation.txt:832` (copy-paste) Aligning the Gambia gives NGA opinion toward Senegal. **Fixed:** Target the Gambia with Nigeria’s opinion gain when the Gambia aligns.  
  Fix: `target = GAM`
- [x] `common/decisions/west_african_federation.txt:867` (copy-paste) Partially integrating the Gambia puppets Senegal. **Fixed:** Make partial Gambian integration puppet the Gambia.  
  Fix: `puppet = GAM`

## common/ideas/CHI_Ideas.txt

- [x] `common/ideas/CHI_Ideas.txt:1941` (always-false) CSBC_Corporation available requires BOTH KMT_Republic_of_China_Navy and CHI_Develop_Taiwanese_Shipyards because they sit inside one CHI = { } scope under the OR; these focuses are in different trees (KMT_1950s_Victory vs ROC_50s), so it can never be available. **Fixed:** Allow CSBC Corporation after either `KMT_Republic_of_China_Navy` or `CHI_Develop_Taiwanese_Shipyards`.  
  Fix: `OR = { has_completed_focus = KMT_Republic_of_China_Navy has_completed_focus = CHI_Develop_Taiwanese_Shipyards }`
- [x] `common/ideas/CHI_Ideas.txt:1988` (always-false) gongxian_arsenal available requires both CHI_American_Arms (ROC_50s) and KMT_Reform_the_Kiangnan_Arsenal (KMT_1950s_Victory) because both are inside one CHI = { } scope; never available. **Fixed:** Allow Gongxian Arsenal after either `CHI_American_Arms` or `KMT_Reform_the_Kiangnan_Arsenal`.  
  Fix: `OR = { has_completed_focus = CHI_American_Arms has_completed_focus = KMT_Reform_the_Kiangnan_Arsenal }`
- [x] `common/ideas/CHI_Ideas.txt:2005` (always-false) taiyuan_arsenal available requires both CHI_American_Arms (ROC_50s) and KMT_Restore_the_Taiyuan_Arsenal (KMT_1950s_Victory) because both are inside one CHI = { } scope; never available. **Fixed:** Allow Taiyuan Arsenal after either `CHI_American_Arms` or `KMT_Restore_the_Taiyuan_Arsenal`.  
  Fix: `OR = { has_completed_focus = CHI_American_Arms has_completed_focus = KMT_Restore_the_Taiyuan_Arsenal }`

## common/ideas/IC_Manufactorers.txt

- [x] `common/ideas/IC_Manufactorers.txt:580` (always-false) Minsk_Tractors_Works puts has_completed_focus = BERMAL_Ramp_Up_Tractors in allowed, which is only evaluated at game start, so the designer is never allowed. **Fixed:** Move the Minsk Tractors Works focus requirement into `available` so the Soviet designer can unlock during play.  
  Fix: `Move has_completed_focus = BERMAL_Ramp_Up_Tractors into an available = { } block, leaving allowed = { original_tag = SOV }`
- [x] `common/ideas/IC_Manufactorers.txt:1253` (always-false) Eni puts date > 1960.1.1 / has_country_flag = founded_eni in allowed (start-only check), so in a 1950 start it is never allowed. **Fixed:** Move the Eni date and founding flag checks into `available` so Italy can unlock the designer during play.  
  Fix: `Move the OR block into available = { }, leaving allowed = { original_tag = ITA }`

## common/ideas/Indonesia.txt

- [x] `common/ideas/Indonesia.txt:283` (other) INO_Indonesian_Economic_Boom on_add sets temp variable money_to_gain but never calls the money effect, so it does nothing. **Fixed:** Apply the Indonesian Economic Boom’s configured cash grant through the existing money effect when the idea is added.  
  Fix: `Add add_money_with_tooltip_effect = yes after the set_temp_variable line`

## common/ideas/KOR.txt

- [x] `common/ideas/KOR.txt:21` (other) KOR_national_security_act occupied-state modifiers have inverted signs, making the security act help resistance in occupied territory. **Fixed:** Make the National Security Act increase occupied-state compliance growth and reduce resistance, matching the direction of the 1957 revision.  
  Fix: `Flip signs: compliance_growth_on_our_occupied_states = 0.1, and resistance_damage_to_garrison/resistance_growth/resistance_target _on_our_occupied_states = -0.1`

## common/ideas/MNC_Effects.txt

- [x] `common/ideas/MNC_Effects.txt:299` (copy-paste) cwic_mnc_elite_capture_t5 consumer_goods_factor breaks the tier progression (t3 0.06, t4 0.08, t5 0.01). **Fixed:** Raise tier-five elite capture’s consumer goods factor to `0.10` to continue the tier progression.  
  Fix: `consumer_goods_factor = 0.10`

## common/ideas/New_Ideologies_Ideas.txt

- [x] `common/ideas/New_Ideologies_Ideas.txt:658` (copy-paste) Turkish_Reperations targets HOL, copied from Dutch_Corporations (934). **Fixed:** Direct Yugoslavia’s Turkish reparations modifiers to Turkey.
- [x] `common/ideas/New_Ideologies_Ideas.txt:3319` (copy-paste) TUR_Peripheral_Pact targets TUR (itself) instead of ISR; copied from ISR_Peripheral_Pact. **Fixed:** Target Israel with Turkey’s Peripheral Pact trade modifier.  
  Fix: `Change line 3319 to `tag = ISR`.`
- [x] `common/ideas/New_Ideologies_Ideas.txt:7450` (other) cultural_rev_anarchy4 is 10x off the series (stability_weekly -0.08 / war_support_weekly 0.08) between tier 3 (-0.006) and tier 5 (-0.01). **Fixed:** Correct tier-four Cultural Revolution anarchy to `-0.008` weekly stability and `0.008` weekly war support.  
  Fix: `Set lines 7450-7451 to -0.008 / 0.008.`
- [x] `common/ideas/New_Ideologies_Ideas.txt:11676` (copy-paste) US ideas Office_of_Minority_Business_Enterprise, ERA_Amendment and War_Powers_Resolution keep `allowed_civil_war = { has_government = communism }`, copied from Expert_Guerilla_Fighters. **Fixed:** Remove the copied communist civil-war eligibility requirement from the Office of Minority Business Enterprise, ERA Amendment, and War Powers Resolution.  
  Fix: `Empty the allowed_civil_war blocks (`allowed_civil_war = { }`) as the neighbouring US ideas do.`
- [x] `common/ideas/New_Ideologies_Ideas.txt:12870` (copy-paste) french_advisors cancels on war with YUG instead of FRA. **Fixed:** Cancel French advisors when at war with France.  
  Fix: `Change `has_war_with = YUG` to `has_war_with = FRA` at 12870.`
- [x] `common/ideas/New_Ideologies_Ideas.txt:12910` (copy-paste) cuban_advisors cancels on war with YUG instead of CUB. **Fixed:** Cancel Cuban advisors when at war with Cuba.  
  Fix: `Change `has_war_with = YUG` to `has_war_with = CUB` at 12910.`
- [x] `common/ideas/New_Ideologies_Ideas.txt:12995` (copy-paste) thai_advisors cancels on war with BRD (Burundi) instead of SIA (Siam). **Fixed:** Cancel Thai advisors when at war with Siam.  
  Fix: `Change `BRD` to `SIA` at 12995.`

## common/ideas/PRC_50s.txt

- [x] `common/ideas/PRC_50s.txt:74` (typo) PRC_50s_People_s_War_of_Liberation_1 uses army_attack_factor/army_defence_factor inside targeted_modifier, which only accepts targeted modifiers, so the bonus vs CHI does nothing. **Fixed:** Use supported targeted attack and defense bonus modifiers for the downgraded People’s War of Liberation spirit against CHI.  
  Fix: `Replace with attack_bonus_against = 0.35 and defense_bonus_against = 0.1`
- [x] `common/ideas/PRC_50s.txt:525` (typo) PRC_50s_attack_kmt (and _2, _2_t, _3 at lines 541, 557-558, 574-575) put army_attack_factor / intel_network_gain_factor inside targeted_modifier, where they are not valid targeted modifiers and are ignored. **Fixed:** Use the supported attack bonus against CHI in all four spirits and apply intelligence network gain in the country modifier.  
  Fix: `Use attack_bonus_against = 0.2 in each targeted_modifier; move intel_network_gain_factor to the regular modifier block (or drop it)`

## common/ideas/SMK.txt

- [x] `common/ideas/SMK.txt:15` (typo) SMK_APRMS puts compliance_growth, ai_focus_aggressive_factor and ai_focus_naval_factor inside a targeted_modifier, where they are ignored. **Fixed:** Apply compliance growth and the two AI priorities through the national spirit’s country modifier.  
  Fix: `Move compliance_growth / ai_focus_* into the modifier block`

## common/ideas/SWK_ideas.txt

- [x] `common/ideas/SWK_ideas.txt:88` (typo) An inline comment swallows `instant = yes` in SWK_Brooke_Dockyard equipment_bonus, so the bonus is not instant unlike every sibling. **Fixed:** Move the Brooke Dockyard instant equipment bonus out of its inline comment.  
  Fix: `Move instant = yes onto its own line before the comment`

## common/ideas/Tibet.txt

- [x] `common/ideas/Tibet.txt:187` (other) research_speed_factor = -10 (-1000%) in Chinese_Opposiiton_and_Threatened_Existence and TIB_Illiterate_Population (line 242); almost certainly meant -0.10, effectively halts research. **Fixed:** Set both Tibetan research penalties to −10%.  
  Fix: `research_speed_factor = -0.10`

## common/ideas/Various_Scripted_GUI_Hidden_Ideas.txt

- [x] `common/ideas/Various_Scripted_GUI_Hidden_Ideas.txt:170` (copy-paste) DDR_trade_penalties_idea_2 targets SOV twice; idea_1 targets SOV and POL, so POL penalty is missing (and SOV is doubled). **Fixed:** Target Poland with the second DDR trade penalty.  
  Fix: `Change second targeted_modifier at line 171 to tag = POL`
- [x] `common/ideas/Various_Scripted_GUI_Hidden_Ideas.txt:181` (copy-paste) DDR_trade_penalties_idea_3 also targets SOV twice instead of SOV and POL. **Fixed:** Target Poland with the second DDR trade penalty.  
  Fix: `Change second targeted_modifier at line 182 to tag = POL`
- [x] `common/ideas/Various_Scripted_GUI_Hidden_Ideas.txt:631` (copy-paste) CAP_exploit_idea targets SEE instead of CAP; every other <TAG>_exploit_idea targets its own tag (and trade_treaty_CAP/trade_treaty_SEE are separate). **Fixed:** Target CAP with its own exploitation modifier.  
  Fix: `tag = CAP`

## common/ideas/british_focus.txt

- [x] `common/ideas/british_focus.txt:1608` (other) de_havilland_improved has a second visible = { always = yes } that overrides the focus-gated visible block above it. **Fixed:** Keep the focus-gated de Havilland visibility by removing the duplicate always-visible block.  
  Fix: `Delete the duplicate visible = { always = yes } block at lines 1608-1610.`

## common/ideas/east_germany_ideas.txt

- [x] `common/ideas/east_germany_ideas.txt:243` (copy-paste) DDR_The_Defense_Law is allowed only for POL but is added by the GDR focus tree. **Fixed:** Allow the Defense Law spirit for East Germany.  
  Fix: `allowed = { original_tag = DDR }`
- [x] `common/ideas/east_germany_ideas.txt:261` (copy-paste) DDR_idea_first_two_year_plan is allowed only for POL but is granted by the GDR economy focus tree. **Fixed:** Allow the First Two-Year Plan spirit for East Germany.  
  Fix: `allowed = { original_tag = DDR }`
- [x] `common/ideas/east_germany_ideas.txt:1148` (other) Economic_Isolation1/2/3 national spirits are defined inside the materiel_manufacturer category, so they occupy the DDR materiel designer slot instead of acting as national spirits. **Fixed:** Move the three East German economic isolation levels into the country spirit category.  
  Fix: `Move the three Economic_Isolation ideas into the country = { } block.`

## common/ideas/engine_list_space_project_unlocks.txt

- [ ] `common/ideas/engine_list_space_project_unlocks.txt:463` (typo) Sea_Dragon booster checks a misspelled flag (double 'd') that nothing sets, so it can never become available. **Deferred:** Confirmed Sea Dragon has no project or unlock setter. Its only project comment duplicates Atlas III, which already unlocks Atlas III hardware. The intended release condition is unresolved.  
  Fix: `Rename to cwic_space_module_sea_dragon_unlocked and add a setter (comment references sp_lv_usa_atlas_iii, likely also a copy-paste from Atlas_3).`

## common/ideas/finland.txt

- [x] `common/ideas/finland.txt:531` (always-false) sisu is allowed only when date > 1981.01.01, but allowed is evaluated at game start (1950s), so the designer is never available. **Fixed:** Keep Finland as the company’s eligible country and evaluate the unlock during play.  
  Fix: `allowed = { original_tag = FIN } and put date > 1981.01.01 in available/visible.`
- [x] `common/ideas/finland.txt:585` (always-false) Nokia's allowed block requires has_country_flag = nokia, but allowed is only evaluated at game start and the flag is set later by focus, so Nokia can never be hired. **Fixed:** Keep Finland as the company’s eligible country and evaluate the unlock during play.  
  Fix: `Keep allowed = { original_tag = FIN } and move has_country_flag = nokia into available (and visible).`

## common/ideas/israel_ideas.txt

- [x] `common/ideas/israel_ideas.txt:227` (typo) idea_ISR_The_Rabbinates sets consumer_goods_factor = 4 (+400%), almost certainly a missing decimal. **Fixed:** Correct the Rabbinate consumer goods modifier to 4%.  
  Fix: `consumer_goods_factor = 0.04`

## common/ideas/italy.txt

- [x] `common/ideas/italy.txt:344` (typo) Italcementi gives +500% state infrastructure build speed: 05 instead of 0.05. **Fixed:** Match the Italcementi state infrastructure speed bonus to its other 5% bonuses.  
  Fix: `production_speed_state_infrastructure_factor = 0.05`

## common/ideas/penutbrittle.txt

- [x] `common/ideas/penutbrittle.txt:218` (copy-paste) unions_negative gives +5% war support, the same sign as unions_positive. **Fixed:** Apply the same negative sign to the negative unions spirit’s war support as its other penalties.  
  Fix: `war_support_factor = -0.05`

## common/ideas/soviet.txt

- [x] `common/ideas/soviet.txt:3774` (copy-paste) egyptian_advisors is cancelled when at war with SOV instead of EGY (copied from soviet_advisors). **Fixed:** Cancel the Egyptian advisors spirit on war with Egypt.  
  Fix: `has_war_with = EGY`

## common/ideas/sweden.txt

- [x] `common/ideas/sweden.txt:22` (copy-paste) Swedish king Gustaf_V is allowed only for ENG, so Sweden can never use it. **Fixed:** Make Sweden eligible for Gustaf V’s spirit.  
  Fix: `original_tag = SWE`

## common/ideas/uk_focus_tree.txt

- [ ] `common/ideas/uk_focus_tree.txt:56` (copy-paste) lowmilitarism has the same +1% conscription as HighMilitarism; the 'low' version was likely meant to reduce it. **Deferred:** The two spirits share a conscription bonus even though their names suggest different policies. Neither spirit has an active scripted grant, and the localization does not establish the balance values.

## common/ideas/usa.txt

- [x] `common/ideas/usa.txt:1401` (typo) In brooklyn_naval_yard, a trailing comment swallows 'instant = yes', so the screen_hull_heavy bonus never applies to existing designs. **Fixed:** Restore Brooklyn Naval Yard’s instant heavy screen production bonus.  
  Fix: `Move 'instant = yes' onto its own line after the '{'.`

## common/ideas/zim_ideas.txt

- [x] `common/ideas/zim_ideas.txt:369` (dead-end) zim_democratic/fascist/communist_influence on_add fire political.13 / political.7 / political.1, which do not exist (political namespace only defines 29+). **Fixed:** Drop the three undefined event hooks while keeping the Zimbabwe influence modifiers.

## common/ideas/zz_econ_laws.txt

- [x] `common/ideas/zz_econ_laws.txt:323` (copy-paste) volunteers_law_0 (default) has level = 5, same as volunteers_law_1; every sibling law group gives the default level 6. **Fixed:** Set the default volunteer law’s progression level to 6.  
  Fix: `volunteers_law_0: level = 6`
- [x] `common/ideas/zz_econ_laws.txt:347` (copy-paste) volunteers_law_1 send_volunteer_divisions_required = -0.5 breaks the -0.05/-0.10/-0.15/-0.20/-0.25 progression (tier 1 stronger than tier 5). **Fixed:** Restore the first volunteer law’s five-point reduction in required divisions.  
  Fix: `send_volunteer_divisions_required = -0.05`

## common/national_focus/1950s_Afghanistan.txt

- [x] `common/national_focus/1950s_Afghanistan.txt:778` (other) AFG_Liberalize_Womens_Dress_Codes removes women policy temp_0/1/2/4/4a but not policy_women_temp_3 before adding temp_2, so a country holding temp_3 ends up with two women policies. **Fixed:** Remove all incompatible women’s policy levels before applying the dress code reform.  
  Fix: `Add remove_ideas = policy_women_temp_3 to the hidden_effect.`

## common/national_focus/1950s_BUL.txt

- [x] `common/national_focus/1950s_BUL.txt:381` (other) Sequential ifs: first adds gulag_politic, second then sees it and immediately adds gulag_politic_expanded too. **Fixed:** Advance one gulag level at a time and replace the old spirit on upgrade.  
  Fix: `Change second if to else_if and swap gulag_politic for gulag_politic_expanded (remove_ideas = gulag_politic).`
- [x] `common/national_focus/1950s_BUL.txt:791` (other) Same sequential-if gulag bug in BUL_Arrest_The_Resisters. **Fixed:** Advance one gulag level at a time and replace the old spirit on upgrade.  
  Fix: `Use else_if and remove gulag_politic when upgrading.`

## common/national_focus/1950s_CAN.txt

- [x] `common/national_focus/1950s_CAN.txt:1738` (copy-paste) CAN_Preserve_our_Naval_Heritage has two identical if blocks; the second should be the 'existing dockyard' branch (as in CAN_expand_the_sea_ways), so it can build twice or never in the dockyard>0 case. **Fixed:** Add two dockyards once, prioritizing a controlled state with an existing yard and falling back to any eligible controlled coast.  
  Fix: `Make second if limit/scope use dockyard > 0 as in lines 2053-2081.`
- [x] `common/national_focus/1950s_CAN.txt:3101` (typo) Stray backtick after cost value. **Fixed:** Remove the stray character from the economic independence focus cost.  
  Fix: `cost = 10`
- [x] `common/national_focus/1950s_CAN.txt:3134` (other) add_ideas Central_Planning is a no-op: prerequisite CAN_Create_A_National_Investment_Board already adds Central_Planning as a 2250-day timed idea. **Fixed:** Convert the temporary Central Planning spirit to the permanent version and clear its timed-idea tracking.

## common/national_focus/1950s_CZE.txt

- [x] `common/national_focus/1950s_CZE.txt:1829` (copy-paste) CZE_Prevent_Student_Protests changes SOV<->HUN opinions instead of involving CZE. **Fixed:** Apply the protest crackdown opinion changes between Czechoslovakia and the Soviet Union.  
  Fix: `Replace HUN with CZE in both blocks.`

## common/national_focus/1950s_ROM.txt

- [x] `common/national_focus/1950s_ROM.txt:1774` (cancel-out) Sequential ifs: after first removes banditry, second (NOT has_idea banditry) always also fires, so both branches apply. **Fixed:** Grant the alternate reward only if Romania had already eliminated banditry.  
  Fix: `Change second if to else.`

## common/national_focus/1960s_BUL.txt

- [x] `common/national_focus/1960s_BUL.txt:194` (copy-paste) Gulag increase blocks omit gulag_factor += 0.01 though they adjust the other three gulag vars and show the increase tooltip (also 1505, 2076, 2204, 2564). **Fixed:** Increase the primary gulag variable with the three companion variables in all five matching focuses.  
  Fix: `Add add_to_variable = { gulag_factor = 0.01 } to each block.`
- [x] `common/national_focus/1960s_BUL.txt:306` (cancel-out) policy_religion_temp_2 is added then immediately removed by the hidden_effect below it. **Fixed:** Clear Bulgaria’s prior religion policies before granting the new clergy policy.  
  Fix: `Move add_ideas = policy_religion_temp_2 after the hidden_effect.`
- [x] `common/national_focus/1960s_BUL.txt:1763` (copy-paste) country_event Zhivkov.1 fired twice in BUL_60s_Prime_Minister_Zhivkov. **Fixed:** Fire Zhivkov’s appointment event once.  
  Fix: `Remove one of the two calls.`
- [x] `common/national_focus/1960s_BUL.txt:3527` (copy-paste) BTR-60 and BMP foci give swapped equipment: Import_Soviet_BTR-60s gives BMP-1 IFV, Purchase_Soviet_BMPs gives BTR-60PB APC. **Fixed:** Award the BTR-60 and BMP-1 to their corresponding focuses with or without the DLC.  
  Fix: `Swap the completion_reward blocks of the two foci.`

## common/national_focus/50s_ETH.txt

- [x] `common/national_focus/50s_ETH.txt:1306` (scope) ETH_50s_shelter_the_mau_mau changes kenyan_insurgency in Ethiopia's scope, but that variable belongs to Kenya, so the insurgency is not affected. **Fixed:** Increase the insurgency variable in Kenya’s country scope.  
  Fix: `Wrap it in KEN = { add_to_variable = { kenyan_insurgency = 1 } }`
- [x] `common/national_focus/50s_ETH.txt:2426` (other) In ETH_50s_purchase_american_submarine_chaser the inner `else` sits inside the `if has_subject = ERI` block, so if Ethiopia does not have Eritrea as a subject it gets no ship when it owns Man the Guns. **Fixed:** Keep Ethiopia as the recipient if there is no Eritrean subject, including with Man the Guns.  
  Fix: `Move the `}` that closes the if (line 2434) so it comes before `else = {` at line 2426.`

## common/national_focus/50s_FIN.txt

- [x] `common/national_focus/50s_FIN.txt:958` (other) Confirms Phase 1: the idea nordic_union is added here and at line 1269, but it is not defined anywhere under common/ (only the SWE tree also uses it). **Fixed:** Define the existing localized Nordic Council membership spirit, which the Finnish reward grants and Swedish focuses check.

## common/national_focus/50s_Formosa.txt

- [x] `common/national_focus/50s_Formosa.txt:303` (other) CHI_Abandon_Hope has two separate `available` blocks, so one condition may override the other instead of both being required. **Fixed:** Require both availability conditions in a single focus trigger.  
  Fix: `Merge into one block: available = { has_global_flag = ROC_taiwan is_ai = no }`

## common/national_focus/50s_GRE.txt

- [x] `common/national_focus/50s_GRE.txt:1549` (other) GRE_Degrade_Drachma has two separate `available` blocks, so one condition may override the other. **Fixed:** Require both availability conditions in a single focus trigger.  
  Fix: `Merge into one block: available = { has_completed_focus = GRE_Papagos_1952 date > 1953.4.1 }`

## common/national_focus/50s_IRQ.txt

- [x] `common/national_focus/50s_IRQ.txt:1098` (scope) IRQ_Integrate_Hashemite_Arabia_into_the_Federation checks for Abd al-Ilah on SAU and targets SAU, but IRQ_inspire_revolt_in_hejaz creates him in the breakaway civil-war country (original_tag SAU, NOT tag SAU), so the focus can never become available. **Fixed:** Find the country ruled by Abd al-Ilah after the Hejaz war and make that country Iraq’s associated state.  
  Fix: `Use var:ARABIA (set at line 1073) in place of SAU in both the available check and the set_autonomy target, e.g. var:ARABIA = { has_country_leader = ... } and target = var:ARABIA.`

## common/national_focus/50s_JOR.txt

- [x] `common/national_focus/50s_JOR.txt:1246` (typo) Lower-case ideology `social_liberalism` is used, while every other tree uses `Social_Liberalism`; the popularity change probably fails to apply. **Fixed:** Use the defined Social_Liberalism ideology in both Jordanian popularity effects.  
  Fix: `Change to ideology = Social_Liberalism at lines 1246 and 1306.`

## common/national_focus/50s_LAO.txt

- [x] `common/national_focus/50s_LAO.txt:134` (copy-paste) LAO_50s_Secure_Support_Abroad lists the same focus twice in its OR prerequisite, so it is only reachable via the Good_Defense route; the sibling Secure_Support_at_Home uses Defense OR Offense. **Fixed:** Allow either defense doctrine as a prerequisite for securing support abroad.  
  Fix: `Change the second entry to focus = LAO_50s_The_Best_Defense_is_a_Good_Offense.`

## common/national_focus/50s_NGA.txt

- [x] `common/national_focus/50s_NGA.txt:408` (copy-paste) NGA_1950_lyttleton_constitution always swaps NGA_macpherson_constitution_4, but Kano riots can also be reached via the Richards branch (invite_foreign_companies_to_kaduna/kano), where the country holds NGA_richards_constitution; that idea is then never removed. The sibling Robertson focus handles both cases with ifs. **Fixed:** Replace whichever of the Richards or Macpherson constitutions is active when adopting Lyttelton.  
  Fix: `Wrap in if/else like Robertson: if has_idea NGA_macpherson_constitution_4 swap it, else_if has_idea NGA_richards_constitution swap that to NGA_lyttleton_constitution.`
- [x] `common/national_focus/50s_NGA.txt:1526` (dead-end) NGA_1950_a_unitary_nigeria requires country flag colony_won, which is never set anywhere in the mod, so the whole unitary branch (centralize_the_north, blend_sharia_law, unitary_civil_service) is unreachable. **Fixed:** Unlock unitary Nigeria after both wars end and all five territories ceded to the rebel countries return to colonial control.  
  Fix: `Set colony_won in the event/effect that resolves the rebellion in the colony's favour (e.g. the nga50s_rebellion outcome), or change the trigger to a flag that is actually set.`

## common/national_focus/50s_NIC.txt

- [x] `common/national_focus/50s_NIC.txt:1636` (other) NIC_nsp adds popularity = 55 where add_popularity expects a fraction (0-1), so it is a ~5500% swing, not 55%. **Fixed:** Set the Nicaraguan communist popularity change to the intended 55%.  
  Fix: `popularity = 0.55`

## common/national_focus/50s_PAK.txt

- [x] `common/national_focus/50s_PAK.txt:1269` (scope) PAK_Discuss_Gwadar transfers state 1169 to Pakistan and then removes ROOT's (Pakistan's) core from it instead of Oman's. **Fixed:** Remove Oman’s core after the Gwadar purchase and retain the existing Pakistani core.  
  Fix: `1169 = { remove_core_of = OMA add_core_of = ROOT } (or at least remove_core_of = OMA).`

## common/national_focus/50s_PAR.txt

- [ ] `common/national_focus/50s_PAR.txt:3003` (other) PAR_purge_remaining_stroessnerists adds idea PAR_civilian_supremacy_secured, which is not defined anywhere (confirms Phase 1). **Deferred:** No civilian supremacy spirit or equivalent reward is defined. The focus already charges political power and stability, and the intended balance for its reward is unspecified.
- [x] `common/national_focus/50s_PAR.txt:3308` (copy-paste) PAR_oas_cooperation applies the PRU opinion modifier twice; the second block was probably meant for another OAS member. **Fixed:** Apply the Paraguay–Peru cooperation opinion modifier only once.  
  Fix: `Change the second PRU to the intended tag (e.g. URG or VEN), or remove it.`
- [x] `common/national_focus/50s_PAR.txt:3408` (typo) PAR_ynsfarn puts long_name/name inside set_politics, which does not accept those keys, so the junta name is ignored. **Fixed:** Set the junta’s short and long party names with the party-name effect.  
  Fix: `Move long_name/name into a separate set_party_name = { ideology = fascism long_name = ... name = ... } block.`

## common/national_focus/50s_PER.txt

- [x] `common/national_focus/50s_PER.txt:3422` (copy-paste) PER_Condemn_Soviet_Aggression changes ISR<->SOV opinion instead of PER<->SOV. **Fixed:** Apply the Soviet aggression opinion penalties between Iran and the Soviet Union.  
  Fix: `Replace ISR with PER in both blocks (lines 3422 and 3430).`
- [x] `common/national_focus/50s_PER.txt:4518` (scope) reverse_add_opinion_modifier in PER scope targets PER itself, so the trade embargo is applied PER->PER instead of ENG->PER. **Fixed:** Use Britain as the embargo source when Iran nationalizes its oil.  
  Fix: `Use target = ENG (or ENG = { add_opinion_modifier = { target = PER modifier = trade_embargo } }).`

## common/national_focus/50s_SRT.txt

- [x] `common/national_focus/50s_SRT.txt:1526` (other) SRT_Formally_Establish_the_Socialist_Republic_of_Turkey has five separate available blocks; duplicate keys mean only one is honored instead of all five requirements. **Fixed:** Require all five Socialist Republic founding conditions in a single availability block.  
  Fix: `Merge into a single available = { ... } block containing all five has_completed_focus checks.`
- [x] `common/national_focus/50s_SRT.txt:3143` (dead-end) SRT_General_Secritary_Husnu_Steps_Down requires country flag SRT_Resign1, which is never set anywhere in the mod, locking the entire late SRT tree. **Refuted:** The historical monthly country pulse already sets SRT_Resign1 in March 1957 and completes the resignation focus.  
  Fix: `Set SRT_Resign1 in the intended event/focus (e.g. SRT_Build_the_Suphi_Hydroelectric_Dam) or replace the condition with has_completed_focus = SRT_Build_the_Suphi_Hydroelectric_Dam.`
- [x] `common/national_focus/50s_SRT.txt:3612` (copy-paste) SRT_Join_the_Non_Aligned_Movement raises PDG<->YUG opinion instead of SRT<->YUG. **Fixed:** Improve relations between socialist Turkey and Yugoslavia when Turkey joins the Non-Aligned Movement.  
  Fix: `Replace PDG with SRT in both blocks.`
- [x] `common/national_focus/50s_SRT.txt:3682` (typo) add_popularity uses ideology = Maoism; the ideology is defined as lowercase maoism, so the effect is invalid. **Fixed:** Use the defined maoism ideology for the popularity reduction.  
  Fix: `ideology = maoism`
- [x] `common/national_focus/50s_SRT.txt:3797` (copy-paste) SRT_Condemn_the_Anti_Revisionist_Movement gives large opinion INCREASES with PRC and ALB (the anti-revisionists), copied from SRT_Open_Talks_With_Mao_and_Hoxha. **Fixed:** Apply four diplomatic penalties for condemning the Anti-Revisionist Movement.  
  Fix: `Change modifier to large_decrease in all four blocks (3797-3820).`

## common/national_focus/50s_TUR.txt

- [x] `common/national_focus/50s_TUR.txt:1085` (copy-paste) TUR_Rebuild_Ottoman_Sites applies the same tourism boost to state 341 twice; second block likely meant another state. **Fixed:** Apply the Ottoman sites tourism boost once to Istanbul.

## common/national_focus/50s_ZIM.txt

- [x] `common/national_focus/50s_ZIM.txt:381` (copy-paste) ZIM_Encourage_British_Immigration_srho adds manpower to state 545 twice; the sixth block likely meant a different state. **Fixed:** Distribute the same six immigration grants across Southern Rhodesian states. Replace the duplicate Mashonaland East grant and the Aru Islands and Galmudug targets.
- [ ] `common/national_focus/50s_ZIM.txt:960` (dead-end) ZIM_Push_for_Dominion_Status fires SRHO.1 on ENG, but no event SRHO.1 exists. **Deferred:** SRHO.1 is absent. The following focuses model both closer Commonwealth ties and deteriorating British relations, so forcing a generic grant or refusal would resolve an undefined diplomatic choice.

## common/national_focus/60s_BUL.txt

- [x] `common/national_focus/60s_BUL.txt:740` (scope) Bulgaria sets its own autonomy (set_autonomy target = BUL from BUL scope) instead of the overlord freeing it; repeated in every independence focus. **Fixed:** Have the current overlord release Bulgaria in all eight independence focuses, with a guard for already independent runs.  
  Fix: `Wrap in the overlord scope, e.g. if = { limit = { is_subject = yes } overlord = { set_autonomy = { target = BUL autonomy_state = autonomy_free } } }.`
- [x] `common/national_focus/60s_BUL.txt:1944` (scope) BUL_60s_Stage_monarchist_coup_in_Romania starts a monarchist civil war in Bulgaria, not Romania. **Fixed:** Start the monarchist civil war in Romania if it exists.  
  Fix: `ROM = { start_civil_war = { ideology = monarchism size = 0.65 } }`
- [x] `common/national_focus/60s_BUL.txt:2446` (other) random_owned_controlled_state blocks in BUL_60s_Join_EEU and BUL_60s_Blessings_of_democracy contain only a limit and no effect, so no factory is built. **Fixed:** Build one civilian factory in the eligible controlled state selected by each focus.  
  Fix: `Add add_extra_state_shared_building_slots + add_building_construction = { type = industrial_complex level = N instant_build = yes } inside each block.`
- [x] `common/national_focus/60s_BUL.txt:3445` (always-false) BUL_60s_Status_Quo2 requires both Absolute_monarchy_michael and Constitutional_monarchy_michael, which descend from mutually exclusive foci, so it can never be taken. **Fixed:** Make either of Michael’s mutually exclusive monarchy paths sufficient for the status quo focus.  
  Fix: `Merge into one prerequisite block (OR): prerequisite = { focus = BUL_60s_Absolute_monarchy_michael focus = BUL_60s_Constitutional_monarchy_michael }`

## common/national_focus/60s_ETH.txt

- [x] `common/national_focus/60s_ETH.txt:2236` (always-true) ETH_60s_Germame_Neway_solidifes_control requires NOT has_country_flag negus_amha_selassie, but that flag is never set anywhere in the mod. **Refuted:** The Ethiopian crown_asfaw_wossen decision sets negus_amha_selassie when it actually crowns Amha Selassie. The earlier invitation focus only makes that decision visible.  
  Fix: `Set the flag where Amha Selassie is crowned (e.g. eth60.14 fired by ETH_60s_emperor_asfaw_wossen, or that focus's completion_reward): set_country_flag = negus_amha_selassie`
- [x] `common/national_focus/60s_ETH.txt:3087` (always-false) ETH_60s_Negusa_Nagast_ina_Seyoume_Igziabeher can never be taken because its available flag negus_amha_selassie is never set, dead-ending the monarchist branch (wossen_university, elect_of_god, rule_by_decree, federal_state, ...). **Refuted:** The Ethiopian crown_asfaw_wossen decision sets negus_amha_selassie when it actually crowns Amha Selassie. The earlier invitation focus only makes that decision visible.  
  Fix: `Add set_country_flag = negus_amha_selassie to eth60.14 or to ETH_60s_emperor_asfaw_wossen completion_reward`

## common/national_focus/60s_FIN.txt

- [x] `common/national_focus/60s_FIN.txt:810` (scope) FIN_join_efta adds FROM.id to the EFTA array, but a focus completion_reward has no FROM, so the wrong/invalid value is stored instead of Finland. **Fixed:** Register Finland’s own country ID in the existing EFTA array when it joins through a focus.  
  Fix: `value = ROOT.id (and use global.EFTA if the events' array is meant to be the shared one)`

## common/national_focus/60s_GHA.txt

- [x] `common/national_focus/60s_GHA.txt:2133` (copy-paste) GHA_60s_Relations_with_Liberia improves opinion with China (PRC) instead of Liberia. **Fixed:** Improve relations between Ghana and Liberia in both directions.  
  Fix: `Replace PRC with LBR (Liberia tag) in both opinion modifiers`

## common/national_focus/60s_Generic.txt

- [x] `common/national_focus/60s_Generic.txt:8018` (copy-paste) BRA_american_bombers grants the jet_strat_bomber_equipment_2 license twice and never the tactical bomber license, despite checking jet_tactical_bomber2 and giving tac bombers. **Fixed:** License one tactical bomber type and one strategic bomber type in the American bomber reward.  
  Fix: `Change the second license (line 8021) to type = jet_tac_bomber_equipment_2`
- [x] `common/national_focus/60s_Generic.txt:8932` (copy-paste) BRA_soviet_mechanized_equipment gates its mechanized license on SOV having motorised_infantry_2 instead of mechanized_infantry2 (the tech its available block checks). **Fixed:** Check the same Soviet mechanized technology when unlocking the focus and granting the production license.  
  Fix: `limit = { SOV = { has_tech = mechanized_infantry2 } }`

## common/national_focus/60s_ITA.txt

- [x] `common/national_focus/60s_ITA.txt:4449` (copy-paste) nationalism_idea timed for 750 days but the tracking variable says 700. **Fixed:** Display the correct 750-day nationalism spirit duration.  
  Fix: `Set idea_len to 750.`
- [x] `common/national_focus/60s_ITA.txt:4516` (copy-paste) Italian_Traditionalist_Influence timed for 700 days but the tracking variable says 1200. **Fixed:** Display the correct 700-day Italian Traditionalist Influence duration.  
  Fix: `Make days and idea_len match (both 700).`
- [x] `common/national_focus/60s_ITA.txt:5608` (dead-end) ITA_60s_Join_Warsaw_Pact is mutually exclusive with ITA_60s_Pro_Soviet_Faction, which is its own required ancestor (via Five_Year_Plan and Soviet_Advisors), so it can never be taken; the whole Warsaw Pact/Aid/Cultural Changes/Red Belt branch is unreachable. **Fixed:** Keep the Warsaw Pact focus compatible with its required pro-Soviet ancestor.  
  Fix: `Remove ITA_60s_Join_Warsaw_Pact from both mutually_exclusive blocks (5439 and 5608-5610).`
- [ ] `common/national_focus/60s_ITA.txt:7428` (other) Phase 1 confirmed: add_ideas foreign_investment, middle_class_support (7532) and rural_support (7619) reference ideas that are not defined in common/ideas, so these focuses give nothing. **Deferred:** Restored the existing ITA_foreign_investment spirit to Attract Western Investment. No defined middle-class or family-farm counterpart establishes either remaining reward.  
  Fix: `Define the ideas or replace with existing ones.`

## common/national_focus/60s_KEN.txt

- [x] `common/national_focus/60s_KEN.txt:1807` (always-false) Uhuru War available check requires ZIM to have two governments at once inside NOT, so the ZIM part never matches and only the SAF check applies. **Fixed:** Enforce the Uhuru War exclusions for either Zimbabwean government and use the defined social-liberal ideology key.  
  Fix: `Wrap the ZIM checks in OR = { ... } inside ZIM scope.`
- [x] `common/national_focus/60s_KEN.txt:1842` (scope) Kenya's Uhuru War focus makes Ghana add Zambia to Ghana's faction, which has nothing to do with Kenya's war on ZIM/SAF; it looks like a wrong-scope or copy-paste effect. **Fixed:** Remove the unrelated forced Ghana–Zambia faction change from Kenya’s declaration of war.
- [x] `common/national_focus/60s_KEN.txt:2048` (always-false) KEN_60s_denounce_african_right_wingers requires CAR to have both neutrality and monarchism governments, which can never be true, so the focus is never available. **Fixed:** Allow a non-subject Central African Republic to qualify under either government condition.  
  Fix: `CAR = { OR = { has_government = neutrality has_government = monarchism } is_subject = no }`
- [x] `common/national_focus/60s_KEN.txt:4238` (copy-paste) KEN_60s_kikuyu_youth lists the same prerequisite twice; the second one was probably meant to be kikuyu_death_squads, like its siblings. **Fixed:** Require the neighboring Kikuyu death squads focus as well as the state religion focus before forming the youth organization.  
  Fix: `Change the second prerequisite to KEN_60s_kikuyu_death_squads.`

## common/national_focus/60s_LBA.txt

- [x] `common/national_focus/60s_LBA.txt:286` (typo) add_country_leader_role uses capitalised keys (Character, Promote_leader, Country_leader) and two traits blocks, unlike the engine's lowercase character/promote_leader/country_leader; Gaddafi's leader role may not be applied. **Fixed:** Use valid keys for Gaddafi’s leadership and combine the two trait lists.  
  Fix: `Use character =, promote_leader = yes, country_leader = { ... } with a single merged traits block.`
- [x] `common/national_focus/60s_LBA.txt:1092` (always-true) LBA_60s_the_six_day_war has a bypass identical to its available trigger, so whenever it can be taken it is bypassed instead and its reward (threat, +50 PP) never fires. **Fixed:** Allow the Libyan Six-Day War focus to grant its reward while Egypt and Israel are at war.  
  Fix: `Remove the bypass block or change it to the opposite condition.`

## common/national_focus/60s_MOR.txt

- [x] `common/national_focus/60s_MOR.txt:566` (scope) Phase 1 confirmed: MOR_60s_PRINCE_ASSASSINATION checks has_global_flag hassan_assassination, but events/Morocco.txt:1575 sets it as a country flag, so the focus is never available or bypassed. **Fixed:** Read Morocco’s country flag for the prince assassination focus and its event-driven bypass.  
  Fix: `Use has_country_flag = hassan_assassination.`
- [x] `common/national_focus/60s_MOR.txt:1422` (other) every_country has only a limit and no effects, so nothing happens to the Arab League countries; add_to_tech_sharing_group then applies only to ROOT. The same applies at lines 2477 and 3198. **Fixed:** Add Morocco and the Arab League members to the research group in the three cooperation focuses.
- [x] `common/national_focus/60s_MOR.txt:1595` (scope) RIF = { set_autonomy = { target = RIF ... } } runs in RIF's own scope, so RIF sets autonomy on itself instead of the overlord freeing it. **Fixed:** Release Rif through Morocco when it is a Moroccan subject, then apply the existing Rif political effects in Rif scope.  
  Fix: `Move set_autonomy out of the RIF block, into ROOT/overlord scope.`
- [x] `common/national_focus/60s_MOR.txt:2218` (scope) In MOR_60s_SUPPORT_OUFKIR, every_country (NATO, not FRA) has no effects, and the following add_opinion_modifier target = MOR runs in MOR's own scope, so Morocco gets an opinion modifier towards itself. **Fixed:** Apply the Oufkir opinion penalty from each eligible NATO country toward Morocco.  
  Fix: `Move the add_opinion_modifier block inside the every_country block.`
- [x] `common/national_focus/60s_MOR.txt:4181` (copy-paste) MOR_60s_PROCLAIM_SOCIALIST_REPUBLIC sets communism as the ruling party but sets popularities to islamism = 100, which was copied from the Islamic Republic sibling; the new communist government has 0% support. **Fixed:** Give the communist government the starting popularity when Morocco proclaims the Socialist Republic.  
  Fix: `set_popularities = { communism = 100 }`

## common/national_focus/60s_NGA.txt

- [x] `common/national_focus/60s_NGA.txt:251` (other) NGA_expand_northern_islamic_schools cascades: illiteracy_2 is swapped to illiteracy_1, then the next if immediately removes illiteracy_1, so level 2 loses both tiers at once. **Fixed:** Reduce illiteracy by one tier when expanding northern Islamic schools.  
  Fix: `Change the second if to else_if`
- [x] `common/national_focus/60s_NGA.txt:2427` (other) NGA_found_the_port_of_harcourt_university education ifs are ordered 1,0,2 without else, so a country at level 1 is set to 2 and then the level-2 check fires and sets 3 (double increase). **Fixed:** Advance the education law by one level when founding the university.  
  Fix: `Use if/else_if chain (or order 2,1,0)`
- [x] `common/national_focus/60s_NGA.txt:2961` (copy-paste) In NGA_african_socialist_bloc, MZB guarantees itself instead of RCG. **Fixed:** Have Mozambique guarantee Congo-Brazzaville rather than itself in the African Socialist Bloc.  
  Fix: `MZB = { give_guarantee = NGA give_guarantee = RCG give_guarantee = ANG }`
- [x] `common/national_focus/60s_NGA.txt:3614` (other) NGA_attract_foreign_business_in_lagos tax ifs cascade (5->4, then 4->3, 3->2, 2->1), so any tax level 2-5 drops all the way to 1 instead of one step. **Fixed:** Lower the top tax band by only one level when attracting foreign business to Lagos.  
  Fix: `Convert to if/else_if chain`
- [x] `common/national_focus/60s_NGA.txt:4916` (typo) NGA_reconstruction records idea timer variables under token FRA_reconstruction while the idea added is FRA_Reconstruction (case mismatch), so the timer variables don't match the idea. **Fixed:** Track the reconstruction spirit’s timer under its actual idea token.  
  Fix: `Use @token:FRA_Reconstruction`

## common/national_focus/60s_NGR.txt

- [x] `common/national_focus/60s_NGR.txt:1192` (copy-paste) NGR_Strengthen_ties_to_America adds opinion between USA and FRA instead of between NGR and USA. **Fixed:** Improve relations between Niger and the United States in both directions.  
  Fix: `NGR = { add_opinion_modifier = { target = USA modifier = large_increase } } USA = { add_opinion_modifier = { target = NGR modifier = large_increase } }`

## common/national_focus/60s_NIC_COM.txt

- [x] `common/national_focus/60s_NIC_COM.txt:454` (copy-paste) NICC_forceful_integration adds a 270-day timed idea but records idea_len as 1460, so the idea timer display is wrong. **Fixed:** Display the widespread protests spirit’s actual 270-day duration.  
  Fix: `set idea_len to 270`

## common/national_focus/60s_PAK_Ayub_Khan_1965.txt

- [x] `common/national_focus/60s_PAK_Ayub_Khan_1965.txt:91` (dead-end) PAK_Protests_Over_Civil_Rights fires Bengal_Issue_Ayub.3, which is not defined (only .1 and .2 exist). **Fixed:** Define the missing civil rights protests event as a notification for the focus without adding unspecified balance effects.
- [x] `common/national_focus/60s_PAK_Ayub_Khan_1965.txt:107` (dead-end) PAK_Six_Points_Unveiled fires undefined event Bengal_Issue_Ayub.4. **Fixed:** Define the missing Six Points event as a notification ahead of the existing Awami League talks.
- [x] `common/national_focus/60s_PAK_Ayub_Khan_1965.txt:139` (always-false) PAK_Agartala_Conspiracy requires flag Agartala_Conspiracy_Selected, which is never set, so the focus can never be taken (and the mutually-exclusive sibling is always the only option). **Fixed:** Record the prosecution choice before completing the corresponding Agartala focus.  
  Fix: `Set Agartala_Conspiracy_Selected in the relevant option of event Agartala_Conspiracy.1`
- [x] `common/national_focus/60s_PAK_Ayub_Khan_1965.txt:199` (always-false) PAK_Discuss_Continued_Foreign_Financing requires flag No_1965_War, which is never set, so the focus and its child PAK_Adjust_Interest_Rate (which also needs it as a prerequisite) are unreachable. **Fixed:** Record the no-war outcome in Pakistan when India selects a peaceful resolution in either branch of the 1965 crisis.
- [x] `common/national_focus/60s_PAK_Ayub_Khan_1965.txt:364` (other) PAK_Reduce_Restrictions_On_Frontier_Tribes has two separate available blocks; the duplicate key means only one is honoured, so either the Hardline_Afghanistan_Stance check or the money check is dropped. **Fixed:** Require both the moderate Afghanistan stance and sufficient money for the frontier policy change.  
  Fix: `Merge both into a single available = { ... } block`

## common/national_focus/60s_PAK_CML_Bhutto.txt

- [ ] `common/national_focus/60s_PAK_CML_Bhutto.txt:146` (dead-end) PAK_Sack_Senior_Generals fires undefined event CML_Bhutto.2 (only CML_Bhutto.1 exists). **Deferred:** The senior generals purge has no event, localization, character targets, or replacement appointments. The existing Bhutto cabinet event represents a different focus.

## common/national_focus/60s_PAK_Democratic_Ayub.txt

- [x] `common/national_focus/60s_PAK_Democratic_Ayub.txt:154` (copy-paste) PAK_Federal_Quotas fires non-existent event Dem_s.2; sibling foci use Dem_Ayub.1/.3 and Dem_Ayub.2 exists unused here. **Fixed:** Fire the existing Democratic Ayub Federal Quotas event.  
  Fix: `country_event = Dem_Ayub.2`

## common/national_focus/60s_PAK_Shared.txt

- [x] `common/national_focus/60s_PAK_Shared.txt:547` (always-false) PAK_Distribute_Land_To_Cultivators requires flag PAK_Land_Reform_2, which is never set (PAK_Land_Reform.1 does not set it), so the focus is unreachable. **Fixed:** Record the land reform choice before completing the cultivators focus.  
  Fix: `Set PAK_Land_Reform_2 / PAK_Land_Reform_3 in the options of event PAK_Land_Reform.1, mirroring PAK_Financial.1`
- [x] `common/national_focus/60s_PAK_Shared.txt:897` (always-false) PAK_Distribute_Land_To_Officers requires flag PAK_Land_Reform_3, which is never set, so both branches after PAK_Land_Reform are dead. **Fixed:** Record the land reform choice before completing the officers focus.  
  Fix: `Set PAK_Land_Reform_3 in the corresponding option of PAK_Land_Reform.1`
- [x] `common/national_focus/60s_PAK_Shared.txt:1480` (always-false) PAK_South_Asian_Unity requires global flag India_Lost_PRC, which is never set anywhere, so it and PAK_American_Security_Offer are unreachable. **Fixed:** Record India’s defeat in the existing China victory option to unlock Pakistan’s South Asian Unity branch.
- [ ] `common/national_focus/60s_PAK_Shared.txt:1756` (dead-end) PAK_East_Pakistan_Discontent fires undefined event Treaty_of_Delhi.3. **Deferred:** Treaty_of_Delhi.3 is undefined and has no localization or associated effect. The intended East Pakistan response beyond the focus title is unspecified.

## common/national_focus/60s_SOM.txt

- [x] `common/national_focus/60s_SOM.txt:2686` (copy-paste) SOM_60s_steel_industry adds 50 oil instead of steel, and the next focus, SOM_60s_oil_development, also adds oil. **Fixed:** Develop steel deposits in the steel industry focus.  
  Fix: `Change the resource type to steel: add_resource = { type = steel amount = 50 }`
- [x] `common/national_focus/60s_SOM.txt:3678` (copy-paste) SOM_60s_american_mechanized_equipment gives motorized equipment with producer = CUM (the Soviet-bloc producer) on the American branch, where every other grant uses CAP. **Fixed:** Use the Western equipment producer for the American motorized delivery.  
  Fix: `producer = CAP`
- [x] `common/national_focus/60s_SOM.txt:3919` (dead-end) SOM_60s_october_21st requires country flag abdirashid_dead, which is never set anywhere, so the whole Barre coup / coup avoided subtree (barre_coup, coup_avoided, strong_leader, stick_to_democracy and everything below them) can never be reached. **Fixed:** Make the October 21 milestone available from October 21, 1969 after the existing Abdirashid government route.  
  Fix: `Set abdirashid_dead somewhere (e.g. in an Abdirashid assassination event fired by SOM_60s_make_relations_with_nonaligned), or replace the trigger with a date check such as date > 1969.10.15.`

## common/national_focus/60s_SRT.txt

- [ ] `common/national_focus/60s_SRT.txt:1192` (dead-end) SRT_60s_The_September_6th_Coup requires country flag September_6th_Coup, which is never set, so the coup focus and both branches after it (Sovietification and Kaypakkaya, plus their subtrees) can never be reached. **Deferred:** No event represents the fictional September 6 coup and the reward block is empty. The year and alternate-history conditions for the coup are unspecified.  
  Fix: `Add set_country_flag = September_6th_Coup to the event or effect that represents the coup, or replace the trigger with a date check.`

## common/national_focus/60s_VIE.txt

- [x] `common/national_focus/60s_VIE.txt:1766` (copy-paste) VIE_1960s_soviet_fighters checks for SOV jet_CAS5 in available but for jet_CAS1 in the reward limit, and licenses jet_CAS_equipment_1 while the stockpile grant is jet_CAS_equipment_5. **Fixed:** Use the same Soviet CAS technology, license and stockpile tier in the fighter deal.  
  Fix: `Use jet_CAS5 in the limit and jet_CAS_equipment_5 in the license.`
- [x] `common/national_focus/60s_VIE.txt:3178` (copy-paste) VIE_1960s_american_mechanized_equipment gives motorized equipment with producer = CUM on the American branch (same copy-paste as SOM). **Fixed:** Use the Western equipment producer for the American motorized delivery.  
  Fix: `producer = CAP`
- [x] `common/national_focus/60s_VIE.txt:4297` (copy-paste) VIE_60s_Intervene_in_the_Laotian_Civil_War adds LOS to a war against LOS itself, so Laos is set to fight itself and the intervention does nothing useful. **Fixed:** Have Vietnam join the Kingdom of Laos against the Pathet Lao, with war checks at selection and completion.  
  Fix: `Set enemy to the Laotian rebel tag (the Pathet Lao tag counterpart of CAM).`

## common/national_focus/60sgeneric.txt

- [x] `common/national_focus/60sgeneric.txt:2387` (copy-paste) gen60_natreporters fires news event icgensixty.17, the same event as its mutually-exclusive-path predecessor gen60_realnews, so its own news event is never shown. **Fixed:** Give the foreign reporting ban a dedicated news notification instead of repeating the launch of the Military News Network.
- [x] `common/national_focus/60sgeneric.txt:3193` (other) gen60_civilian_industrialize checks for a free civilian-factory slot with an if inside random_owned_controlled_state instead of a limit, so a state with no free slot can be picked and the focus then builds nothing. **Fixed:** Select a controlled state with room for a civilian factory before applying the construction reward.  
  Fix: `Replace the inner if with limit = { free_building_slots = { building = industrial_complex size > 0 include_locked = yes } } and put the effects directly in the scope.`

## common/national_focus/ADR.60s.txt

- [x] `common/national_focus/ADR.60s.txt:1186` (copy-paste) Allow_Private_Plots adds permanent idea PDG_Mixed_Economy but writes timed-idea tracking variables for a different token (Mixed_Economy). **Fixed:** Keep Private Plots as a permanent idea and remove the stray timer for an unrelated spirit.  
  Fix: `Either add_timed_idea = { idea = PDG_Mixed_Economy days = 2250 } with @token:PDG_Mixed_Economy, or drop the two set_variable lines.`
- [x] `common/national_focus/ADR.60s.txt:3711` (copy-paste) ADR_60s_Allow_Deployment_of_R-12_Dvinas is gated on is_subject_of = var:Soviet_Agriculture_Export, a numeric food-export rate (e.g. 0.1), not a country. **Fixed:** Check Soviet subject status through the Soviet country tag in the Dvina deployment focus.  
  Fix: `is_subject_of = SOV`

## common/national_focus/ADR_50s.txt

- [x] `common/national_focus/ADR_50s.txt:1178` (copy-paste) ADR_Economic_cooperation_with_our_former_allies pairs DDR->ADR opinion with ADR->PRC instead of ADR->DDR. **Fixed:** Make Austria’s opinion reward reciprocal with East Germany.  
  Fix: `target = DDR`
- [x] `common/national_focus/ADR_50s.txt:1301` (typo) Timed-idea tracking token is lowercase 'wiretapping' while the idea added is 'Wiretapping', so the duration tracking variables do not match the idea. **Fixed:** Track the Wiretapping timer using the capitalized idea token.  
  Fix: `Use @token:Wiretapping in both set_variable lines.`
- [x] `common/national_focus/ADR_50s.txt:1440` (other) ADR_Make_Dissidents_disappear has two completion_reward blocks; the engine only uses one, so either the deathsquads/cpsu effects or the gulag_factor effects are lost. **Fixed:** Combine the two nonempty reward blocks in the Austrian dissidents focus.  
  Fix: `Merge the second block's contents into the first completion_reward and delete the duplicate key.`

## common/national_focus/BAH_1950s.txt

- [x] `common/national_focus/BAH_1950s.txt:613` (copy-paste) Air Wing focus grants navy experience instead of air experience. **Fixed:** Grant air experience to Bahrain’s Air Wing.  
  Fix: `air_experience = 25`

## common/national_focus/BAN_70s_First_General_Election.txt

- [x] `common/national_focus/BAN_70s_First_General_Election.txt:224` (dead-end) BAN_Respond_To_Famine and BAN_Responding_To_Famine (line 390) require country flag Bangladesh_Famine, which is never set anywhere in the mod, so both focuses and their follow-ups BAN_Form_BaKSAL / BAN_Empower_BakSAL are unreachable. **Fixed:** Connect both Awami League famine response focuses to the relief window set by the existing famine event.

## common/national_focus/BAN_East_Pakistan_Cofederation.txt

- [x] `common/national_focus/BAN_East_Pakistan_Cofederation.txt:246` (scope) load_focus_tree = BAN_70s_First_General_Election is placed inside the PAK = { } scope, so it loads the Bangladesh tree onto Pakistan instead of BAN. **Fixed:** Load the Bangladesh election focus tree for Bangladesh after forming the defense pact.  
  Fix: `Move load_focus_tree = BAN_70s_First_General_Election out of the PAK block to BAN (ROOT) scope, next to drop_cosmetic_tag = yes.`

## common/national_focus/BCP_60s.txt

- [x] `common/national_focus/BCP_60s.txt:1178` (copy-paste) Mon negotiation foci make MNL like BRM instead of having BCP like MNL. **Fixed:** Make the Communist Party of Burma reciprocate Mon opinion bonuses in all five negotiations.  
  Fix: `In all five blocks, change `MNL = { add_opinion_modifier = { target = BRM` to `BCP = { add_opinion_modifier = { target = MNL`.`

## common/national_focus/BEL_50s.txt

- [x] `common/national_focus/BEL_50s.txt:865` (scope) Build_the_Atomium adds tourism to state 516, but 516 is the Brussels province id, not a Belgian state. **Fixed:** Place the Atomium’s tourism benefit in the Brussels state containing the cited Brussels province.  
  Fix: `Change `516 = {` to `6 = {`.`
- [x] `common/national_focus/BEL_50s.txt:3187` (typo) Bunker construction for province 6598 has no level, so it builds nothing or errors. **Fixed:** Construct a level-one bunker in province 6598 alongside South Brabant’s other bunkers.  
  Fix: `Add `level = 1`.`
- [x] `common/national_focus/BEL_50s.txt:4543` (scope) Hydroelectric focus uses province IDs as state scopes. **Fixed:** Build in the actual Belgian states for the five target provinces. Combine the three Wallonie orders without changing the total construction.  
  Fix: `Use Belgian state ids such as 6, 34, 57, 958 and 1507.`

## common/national_focus/BHU_1950s.txt

- [ ] `common/national_focus/BHU_1950s.txt:934` (other) BHU_Abolish_Slavery removes an Ethiopian idea that Bhutan never has, so the focus does nothing. **Deferred:** Bhutan has no domestic slavery spirit or effect to remove. The Ethiopian reference is the only reward, and the intended replacement for this policy focus is unspecified.
- [x] `common/national_focus/BHU_1950s.txt:1088` (copy-paste) Granting Nepalis citizenship gives NEP/BHU the same medium_decrease opinion as rejecting it. **Fixed:** Improve Bhutanese and Nepalese relations in both directions when Bhutan grants citizenship.  
  Fix: `Change both modifiers in BHU_Grant_Nepalis_Citizenship to medium_increase.`

## common/national_focus/BRA_50s.txt

- [x] `common/national_focus/BRA_50s.txt:1913` (copy-paste) Gomes_Navy creates a 'President-class' variant for VTC but spawns ships with the 'River-class' variant from CAN. **Fixed:** Create the President-class design in Brazil and use that design for both ships. Keep the legacy Canadian-supplied ships unchanged.
- [x] `common/national_focus/BRA_50s.txt:1962` (other) Gomes_Education sets the literacy_campaign_underway flag and the literacy_campaign_duration variable, but nothing in the mod reads either, so the focus does nothing. **Fixed:** Run the existing literacy campaign idea for the originally scripted 60 days and record its timer.
- [x] `common/national_focus/BRA_50s.txt:2019` (always-true) BRA_Gomes_Support_ROK has identical available and bypass conditions, so it is always bypassed and its rewards never fire. **Fixed:** Award Brazilian support during the Korean War and bypass the focus only after a scripted war outcome, preserving the follow-up focuses.  
  Fix: `Change bypass to `NOT = { KOR = { has_war_with = KPA } }` (or remove it), with a date or war-ended condition if needed.`
- [x] `common/national_focus/BRA_50s.txt:2376` (typo) Anti_Getulism adds -40.0 popularity (a fraction is expected) to a lowercase ideology name that differs from the mod's 'Social_Liberalism'. **Fixed:** Apply the Anti-Getulism popularity penalty to the defined Social Liberalism ideology using a valid 40-point fraction.  
  Fix: `ideology = Social_Liberalism popularity = -0.40 (or -0.04)`
- [x] `common/national_focus/BRA_50s.txt:3447` (scope) Machado_Independent's diplomatic_relation uses THIS inside every_country, so each country targets itself instead of Brazil. **Fixed:** Apply the two diplomatic relations with Brazil and skip Brazil’s own country scope.  
  Fix: `Change `country = THIS` to `country = ROOT` in both blocks.`
- [x] `common/national_focus/BRA_50s.txt:3936` (typo) The Minas Gerais carrier variant name has a trailing tab, so the variant lookup fails. **Fixed:** Load the Minas Gerais ship design using its exact variant name.  
  Fix: `equipment_variant = "Colossus-class"`

## common/national_focus/BRU_60s.txt

- [x] `common/national_focus/BRU_60s.txt:297` (scope) BRU_Malaya_Coup makes Malaya puppet Brunei, the reverse of the focus's apparent intent. **Refuted:** The localized focus is Coup of the Communist Party of Malaya and is the Malay takeover route. The effect putting Brunei under Malaya matches that route.  
  Fix: `puppet = MLA (at ROOT scope), or confirm the intent`

## common/national_focus/Brunei.txt

- [x] `common/national_focus/Brunei.txt:737` (scope) BRU_Beg_Brittish every_country limit uses an `if` with no inner limit, and the opinion targets FROM, which is unset in a focus. **Fixed:** Limit the Brunei appeal to Britain and North Borneo and apply the opinion changes toward Brunei.  
  Fix: `limit = { OR = { tag = NBO tag = ENG } } and target = ROOT in both opinion effects`
- [x] `common/national_focus/Brunei.txt:1054` (typo) add_popularity uses lowercase ideology `salafism`; the ideology is defined as `Salafism`. **Fixed:** Use the defined Salafism ideology for the popularity gain.  
  Fix: `ideology = Salafism`
- [x] `common/national_focus/Brunei.txt:1537` (copy-paste) BRU_Get_Rid_MacBryan makes SWK add an opinion modifier toward itself instead of toward Brunei. **Fixed:** Make Sarawak and Brunei receive the reciprocal MacBryan opinion modifiers.  
  Fix: `target = ROOT (or BRU) in both effects`

## common/national_focus/CAM_50s.txt

- [x] `common/national_focus/CAM_50s.txt:4277` (scope) CAM_ReachOut_PRCChina/ROCChina give offsite factories to CZE and PRC/CHI rather than to Cambodia. **Fixed:** Keep the two Cambodian investment factories in each route and remove the unrelated offsite grants to investor countries.

## common/national_focus/CHI_Fangong_Dalu.txt

- [x] `common/national_focus/CHI_Fangong_Dalu.txt:7` (always-false) The Fangong Dalu shared-focus branch is gated on country flag `fangong_dalu`, which nothing in the mod sets, so the whole branch can never appear. **Fixed:** Show Fangong Dalu in the ROC tree when the existing Taiwanese exile flag is active.

## common/national_focus/COG_60s.txt

- [x] `common/national_focus/COG_60s.txt:840` (other) The three-way economy choice is only exclusive from DOC_Planned_Economy's side; DOC_African_Socialism and DOC_The_Path_of_Kadar_and_Tito do not exclude each other, so both can be taken. **Fixed:** Make the Congo’s African Socialism and Kádár–Tito economy focuses mutually exclusive with one another.  
  Fix: `add mutually_exclusive between DOC_African_Socialism and DOC_The_Path_of_Kadar_and_Tito`
- [x] `common/national_focus/COG_60s.txt:2143` (copy-paste) DOC_American_Outreach changes relations with Belgium instead of the USA. **Fixed:** Improve Congolese–American relations in the American outreach focus.  
  Fix: `replace BEL with USA in both opinion blocks`

## common/national_focus/COG_70s_Communism.txt

- [x] `common/national_focus/COG_70s_Communism.txt:36` (typo) add_popularity uses `Maoism`; the ideology is defined lowercase as `maoism`. **Fixed:** Use the defined maoism ideology for the popularity increase.  
  Fix: `ideology = maoism`
- [x] `common/national_focus/COG_70s_Communism.txt:1337` (copy-paste) DRC_70s_Export_Rare_Minerals_to_the_Second_World has the Eastern Bloc countries raise their opinion of PDG (Communist Greece) instead of DOC. **Fixed:** Have the six trading partners improve their opinion of Congo in the mineral exports focus.  
  Fix: `target = ROOT in the six reverse opinion blocks`
- [x] `common/national_focus/COG_70s_Communism.txt:1490` (typo) set_autonomy uses key `autonomy_state` instead of `autonomous_state`, so the subject level is not set (same at 1621 and 1804). **Refuted:** Installed engine effect documentation specifies autonomy_state for set_autonomy; the three blocks already use that key.  
  Fix: `autonomous_state = autonomy_easternbloc at lines 1490, 1621, 1804`
- [x] `common/national_focus/COG_70s_Communism.txt:1551` (copy-paste) The tracking variable for the timed idea length does not match the idea duration. **Fixed:** Track the Orientale fortification idea using its actual 1000-day duration.  
  Fix: `idea_len_@token:fortification_build_up = 1000`
- [x] `common/national_focus/COG_70s_Communism.txt:2102` (typo) add_popularity uses lowercase `social_democratic`; the ideology is `Social_Democratic` everywhere else. **Fixed:** Use the defined Social_Democratic ideology for the popularity effect.  
  Fix: `ideology = Social_Democratic`
- [x] `common/national_focus/COG_70s_Communism.txt:2864` (always-false) After annexing FNL, the core-adding loop limits on is_controlled_by = FNL, which no state can match once FNL is gone, so no cores are added. **Fixed:** Core former FNL territory now owned by Congo after annexation.  
  Fix: `use limit = { is_core_of = FNL } (as the RWA/BRD focuses do) or run the loop before annex_country`
- [x] `common/national_focus/COG_70s_Communism.txt:3268` (copy-paste) DRC_70s_Brazzavile-Bolomba_Rail_Line builds the exact same railway as the Jadotville-Bakwanga-Bakavu focus. **Fixed:** Build the named railway between the verified Brazzaville and Bolomba map provinces.
- [x] `common/national_focus/COG_70s_Communism.txt:3516` (always-false) every_country limit requires has_government = communism AND has_government = socialist, which can never both be true, so no country gets the effect; it also sets influence temp vars without calling change_influence_percentage. **Fixed:** Apply the influence gain for every eligible African recipient. The baseline already groups the government choices as alternatives.  
  Fix: `wrap the two has_government checks in OR = { }, and add change_influence_percentage = yes after the temp variables`

## common/national_focus/Colombia_1949_1953_National_Focus.txt

- [x] `common/national_focus/Colombia_1949_1953_National_Focus.txt:150` (other) remove_ideas targets COL_Coffee_Crisis, which is not defined anywhere, so the removal does nothing. **Fixed:** Remove the undefined Coffee Crisis reference while keeping Colombia’s existing financial and agricultural rewards.

## common/national_focus/Congo_50s.txt

- [x] `common/national_focus/Congo_50s.txt:1188` (copy-paste) COG_Align_with_Portugal (in DOC's tree) changes relations between French Congo (COG) and Portugal instead of DOC. **Fixed:** Improve relations between the Congo completing the focus and Portugal.  
  Fix: `replace COG with ROOT in both opinion blocks`

## common/national_focus/Cuba_50s.txt

- [x] `common/national_focus/Cuba_50s.txt:810` (copy-paste) CUB_50s_degrading_nationalism lists the same prerequisite twice; the second probably should be a sibling focus. **Fixed:** Remove the repeated Cuban police state prerequisite.

## common/national_focus/DOM_49.txt

- [x] `common/national_focus/DOM_49.txt:633` (copy-paste) DOM_Enforce_Fishing_Rights adds a resource to state 1130 (Gorontalo, Indonesia) instead of the DOM state 1160 (Cibao). **Fixed:** Place the fishing rights resource grant in the Dominican Cibao state.  
  Fix: `state = 1160`
- [x] `common/national_focus/DOM_49.txt:1635` (copy-paste) MEX opinion modifier targets MEX itself instead of DOM in DOM_Attempt_Rappoachment_with_the_OAS. **Fixed:** Make Mexico’s OAS opinion reward target the Dominican Republic.  
  Fix: `target = DOM`
- [x] `common/national_focus/DOM_49.txt:2448` (copy-paste) DOM_Consolidate_Rural_Exports repeats the same wrong state 1130 (Indonesian Gorontalo) instead of 1160. **Fixed:** Place the rural export resource grant in the Dominican Cibao state.  
  Fix: `state = 1160`
- [x] `common/national_focus/DOM_49.txt:2505` (cancel-out) DOM_Curtail_Foriegn_Subversive_Projects swaps International_Pariah for itself, so the focus does nothing. **Fixed:** Remove the International Pariah penalty when the Dominican Republic curtails foreign subversion.  
  Fix: `remove_ideas = International_Pariah (or swap to the intended milder idea)`

## common/national_focus/DOM_60s_Democratic.txt

- [x] `common/national_focus/DOM_60s_Democratic.txt:1616` (typo) Unit leader trait misspelled `beaer_of_artillery`; the defined trait is bearer_of_artillery. **Fixed:** Drop the invalid reference to the Wojtek-only artillery trait from Fernández Domínguez’s corps commander role.  
  Fix: `traits = { bearer_of_artillery } (note it is reserved for Wojtek; a different trait may be intended)`
- [x] `common/national_focus/DOM_60s_Democratic.txt:1977` (typo) DOM_60s_Start_Militization grants 21 extra building slots to build a single level-1 arms factory; every sibling uses 1-2. **Fixed:** Provide one extra slot for the single arms factory in the Dominican mobilization focus.  
  Fix: `add_extra_state_shared_building_slots = 1`
- [x] `common/national_focus/DOM_60s_Democratic.txt:2738` (copy-paste) Same MEX self-target copy-paste in DOM_60s_Support_OAS. **Fixed:** Make Mexico’s OAS opinion reward target the Dominican Republic.  
  Fix: `target = DOM`
- [x] `common/national_focus/DOM_60s_Democratic.txt:3121` (other) set_political_party sets communist popularity to an absolute -0.10, which is invalid; the intent is a reduction. **Fixed:** Reduce communist popularity by ten points instead of setting it to a negative absolute value.  
  Fix: `add_popularity = { ideology = communism popularity = -0.10 }`

## common/national_focus/DOM_Balaguer.txt

- [x] `common/national_focus/DOM_Balaguer.txt:572` (other) Embrace_Detente has two completion_reward blocks (USA then SOV); only one is applied by the engine, so half the reward is lost. **Fixed:** Apply both the American and Soviet opinion rewards from the same détente focus block.  
  Fix: `Merge both into a single completion_reward block.`
- [x] `common/national_focus/DOM_Balaguer.txt:739` (typo) idea_date variable set to the bare token `global` instead of global.num_days, so the timed-idea date tracker is wrong. **Fixed:** Record the idea’s start date using the game day counter.  
  Fix: `= global.num_days }`
- [x] `common/national_focus/DOM_Balaguer.txt:776` (typo) Same truncated `global` value for military_boost_general idea_date in Increase_Loyalist_Benefits. **Fixed:** Record the idea’s start date using the game day counter.  
  Fix: `= global.num_days }`

## common/national_focus/EBM_1950s.txt

- [x] `common/national_focus/EBM_1950s.txt:316` (dead-end) EBM_Fidels_Return_to_Mexico_City is only available/bypassed with country flag Castro_Returned, which is never set anywhere in the mod, so the whole EBM tree below y=7 is unreachable. **Fixed:** Let Castro return to Mexico City after the three existing fundraising trip prerequisites.  
  Fix: `Set Castro_Returned in the EBM_Exile chain event (once it exists) or remove the available/bypass gate.`

## common/national_focus/EGY_50s.txt

- [x] `common/national_focus/EGY_50s.txt:2590` (cancel-out) EGY_improve_worker_rights adds policy_union_temp_3 and then the hidden_effect immediately removes all union policy ideas including temp_3. **Fixed:** Apply Egypt’s new union policy after clearing the previous levels.  
  Fix: `Move add_ideas = policy_union_temp_3 after the hidden_effect block.`

## common/national_focus/ETR_1950s_soviet.txt

- [x] `common/national_focus/ETR_1950s_soviet.txt:1655` (always-true) ETR_Prepare_for_Integration_into_the_PRC cancel trigger is an if-block with a limit but no body, which evaluates true, so the focus cancels itself while in progress. **Fixed:** Cancel integration only when the PRC has the stated Soviet-alignment flag.  
  Fix: `cancel = { PRC = { has_country_flag = PRC_Soviet_Aligned } }`

## common/national_focus/FRA_1950s.txt

- [x] `common/national_focus/FRA_1950s.txt:2630` (cancel-out) FRA_Freedom_of_French_Algeria adds ALG's FLN_insurgency to FRA.FLN_insurgency and then immediately clears FRA's FLN_insurgency, so the transfer is lost and ALE never gets the value. **Fixed:** Transfer the Algerian and French FLN insurgency values to newly independent French Algeria before clearing the French variable.  
  Fix: `add_to_variable = { FLN_insurgency = FRA.FLN_insurgency } (inside ALE scope) before FRA clears it`
- [x] `common/national_focus/FRA_1950s.txt:4096` (copy-paste) FRA_new_national_loan takes the same 50bn loan twice (the tooltip and loan block are duplicated verbatim), doubling the debt versus the shown tooltip. **Fixed:** Take the 50-billion national loan once.  
  Fix: `Delete the duplicate block at lines 4096-4101.`
- [x] `common/national_focus/FRA_1950s.txt:4696` (copy-paste) FRA_ask_for_american_financial_help runs the USA influence +5% block twice, giving 10% instead of 5%. **Fixed:** Apply the five-point American influence change once while keeping the financial aid reward.  
  Fix: `Delete the duplicate block at lines 4696-4699.`
- [x] `common/national_focus/FRA_1950s.txt:5255` (scope) FRA_less_ambitious_plan has its else block nested inside the if block, so without Man the Guns no legacy OOB is loaded. **Fixed:** Load the legacy naval order of battle when Man the Guns is inactive.  
  Fix: `Close the if before else: if = { limit = {...} load_oob = "FRA_barjot_2_naval_mtg" } else = { load_oob = "FRA_barjot_2_naval_legacy" }`
- [x] `common/national_focus/FRA_1950s.txt:5297` (scope) FRA_Build_New_Destroyers has the same else-inside-if nesting, so the legacy destroyer OOB never loads without Man the Guns. **Fixed:** Load the legacy naval order of battle when Man the Guns is inactive.  
  Fix: `Move else = { load_oob = "FRA_barjot_3_naval_legacy" } out of the if block to follow it.`

## common/national_focus/FRA_1960s.txt

- [ ] `common/national_focus/FRA_1960s.txt:2669` (other) FRA_60s_Stabilization_Plan adds idea VGE_Econ_minister, which is not defined anywhere in common/ (only localisation exists), so the reward does nothing. **Deferred:** The named Giscard minister spirit has English localization but no advisor role or modifier definition. The existing 100 political power reward is functional, and the intended minister effects are not established.

## common/national_focus/FRA_1960s_Maoist.txt

- [x] `common/national_focus/FRA_1960s_Maoist.txt:3922` (copy-paste) Expel_Sartre_From_the_PCF lowers Trotskyist popularity in ENG instead of France. **Fixed:** Apply the Trotskyist popularity penalty in France when the PCF expels Sartre.  
  Fix: `Replace ENG = { add_popularity ... } with add_popularity at ROOT scope`

## common/national_focus/FRA_1970s.txt

- [x] `common/national_focus/FRA_1970s.txt:1687` (always-false) FRA_70s_Pompidou_death requires country flag Pompidou_Death, which is never set anywhere in the mod, so the focus can never be taken. **Fixed:** Unlock the Pompidou death milestone on the existing Pompidou route from 2 April 1974.

## common/national_focus/FRA_SOV_50s.txt

- [x] `common/national_focus/FRA_SOV_50s.txt:3305` (scope) Empower_the_PCA scopes into ALG (set_politics, on_independence_run, resource.1250) before ALG is released by the follow-up focus, so the effects hit a non-existent tag. **Fixed:** Apply the Algerian political transition after Algeria is released, rather than in the predecessor focus.  
  Fix: `Move the ALG politics/popularity block to after release = ALG in FRA_SOV_50s_Organize_a_Friendly_Independend_Algerian_Government and drop on_independence_run/resource.1250 here`
- [x] `common/national_focus/FRA_SOV_50s.txt:3342` (scope) Organize_a_Friendly_Independend_Algerian_Government runs on_independence_run and resource.1250 on FRA instead of the released ALG. **Fixed:** Run the independence and resource initialization once in the released Algerian country scope.  
  Fix: `Wrap lines 3342-3343 in ALG = { ... }`

## common/national_focus/GDR_1953_Dahlem.txt

- [x] `common/national_focus/GDR_1953_Dahlem.txt:499` (dead-end) GDR_The_New_International_Brigades fires news_event Dahlem.25, which is not defined (Dahlem events stop at .23). **Fixed:** Use the existing International Brigades event and remove the undefined duplicate news hook.

## common/national_focus/GDR_1953_Niekisch.txt

- [x] `common/national_focus/GDR_1953_Niekisch.txt:674` (copy-paste) GDR_The_Eurasian_Revolutionary_Line gives SOV an opinion boost toward SRT (Communist Turkey) instead of DDR. **Fixed:** Direct the Soviet opinion reward toward East Germany.  
  Fix: `target = DDR`

## common/national_focus/GDR_1953_Reimann.txt

- [x] `common/national_focus/GDR_1953_Reimann.txt:318` (copy-paste) GDR_Offer_Weapon_Exchange_to_Soviets fires GDR_Reimann53.12 on SOV, the same event GDR_The_End_of_Republikflucht fires on DDR. **Fixed:** Removed the duplicate Soviet exchange event from the DDR refugee-crisis finale. The exchange focus retains the Soviet recipient.

## common/national_focus/GDR_1953_Schirdewan.txt

- [x] `common/national_focus/GDR_1953_Schirdewan.txt:199` (copy-paste) GDR_Reform_the_Stasi fires Schirdewan.1 ('Ending the New Inquisition'), already fired by GDR_Ending_the_New_Inquisition. **Fixed:** Fires the existing Reforming the Stasi news event rather than replaying the earlier inquisition event.

## common/national_focus/GDR_1953_Wirth.txt

- [x] `common/national_focus/GDR_1953_Wirth.txt:138` (copy-paste) GDR_Found_the_Party_for_Unity_Peace_and_Freedom fires news_event Wirth.7, which is the 'Correcting the Economy' event also fired by GDR_Correcting_the_Economy. **Fixed:** Removed the duplicate economy event from the party foundation, which already fires its own event.
- [x] `common/national_focus/GDR_1953_Wirth.txt:299` (dead-end) The final focuses require global flags WGR_Refused_Elections / WGR_Accepted_Elections, which are never set, so the tree cannot be finished. **Fixed:** WGR acceptance and refusal set their corresponding global flags. The joint election announcement fires only after acceptance.  
  Fix: `set the matching global flag in each option of the WGR response event (Wirth.15)`

## common/national_focus/GDR_1955_Adam.txt

- [x] `common/national_focus/GDR_1955_Adam.txt:204` (dead-end) GDR_The_Polish_Opportunity requires global flag COMECON_Poland_1956_Crisis, which is never set. This locks it and its children (the Seydlitz chain and GDR_For_the_Preservation_of_Germany). **Fixed:** The existing Polish Thaw news event records the 1956 crisis for Adam's Polish Opportunity branch.

## common/national_focus/GDR_1955_Nuschke.txt

- [x] `common/national_focus/GDR_1955_Nuschke.txt:228` (dead-end) GDR_The_Death_of_Nuschke is never available and nothing completes it, so Steidle/Bach, GDR_Launch_Party_Reforms and GDR_Condemn_the_Crusaders_of_Capital cannot be reached. **Fixed:** Opens the existing Nuschke death event and succession focuses at the historical December 1957 date.

## common/national_focus/GDR_1955_Oelsner.txt

- [x] `common/national_focus/GDR_1955_Oelsner.txt:349` (copy-paste) GDR_The_Financing_Question fires Oelsner.6 on DDR. That event is the Poland-targeted 'East Germany Requests Revised Trade Deal', already fired at POL by GDR_Seek_Revised_Polish_Trade_Treaty. **Fixed:** The financing focus calls the existing financing event and leaves the Polish trade request on its own focus.

## common/national_focus/GDR_1957_Neumann.txt

- [x] `common/national_focus/GDR_1957_Neumann.txt:33` (other) GDR_Re_Appoint_Hoenecker_to_FDJ_Leadership has no prerequisite, so it can be taken at the start, unlike its mutually exclusive sibling. **Fixed:** The Honecker reappointment branch now follows Undoing the Damage, like its exclusive sibling.  
  Fix: `add prerequisite = { focus = GDR_Undoing_the_Damage }`

## common/national_focus/GDR_1960s.txt

- [x] `common/national_focus/GDR_1960s.txt:80` (other) DDR_60s_The_Neues_Okonomisches_System has no prerequisite or available block, so it can be taken immediately. DDR_60s_Prepare_the_Neues_Okonomisches_System sits right above it and leads to no other focus. **Fixed:** The New Economic System requires its preparation focus.  
  Fix: `add prerequisite = { focus = DDR_60s_Prepare_the_Neues_Okonomisches_System }`
- [x] `common/national_focus/GDR_1960s.txt:560` (copy-paste) DDR_60s_The_Failure_of_the_FDJ_Program shows gulag_factor_decrease_TT but raises the gulag factor. **Fixed:** The tooltip now shows increased repression, matching the focus event's restoration of strict party controls and its effects.
- [x] `common/national_focus/GDR_1960s.txt:1639` (other) DDR_60s_Increase_Consumer_Prices swaps out inflation_3, but its prerequisite DDR_60s_Implement_Flexible_Pricing adds inflation_4. inflation_4 therefore stays and inflation_5 is added on top of it. **Fixed:** The consumer-price increase upgrades the inflation tier installed by Flexible Pricing.  
  Fix: `remove_idea = inflation_4`

## common/national_focus/GDR_50s_ECON.txt

- [x] `common/national_focus/GDR_50s_ECON.txt:179` (typo) GDR_Expand_Steel_Production passes a building name as the resource in modify_building_resources, so the effect is invalid. **Fixed:** Uses the same steel factory and steel resource identifiers as the industry technology effects.  
  Fix: `resource = steel (or the intended resource)`

## common/national_focus/GDR_Initial_Political.txt

- [x] `common/national_focus/GDR_Initial_Political.txt:1220` (copy-paste) GDR_Silence_Coalition_Member_Voices fires Ulbricht_Starting.3 ('Establishing a New Penal Code'), the same event GDR_Delegate_Penal_Code_Drafting_to_Hilde_Benjamin fires. **Fixed:** Removed the unrelated penal-code event while retaining the coalition focus's SED and discontent changes.
- [x] `common/national_focus/GDR_Initial_Political.txt:1979` (dead-end) GDR_The_National_Front_of_Democratic_Germany_Program is gated behind the WIP flag but is a hard prerequisite of both GDR_Ratify_the_Treaty_of_Zgorzelec and GDR_Seek_Concessions. Without the WIP flag, GDR_Join_COMECON and GDR_The_Issue_of_Unrest (which loads the 1953 trees) can never be reached. **Fixed:** Keeps the optional Bloc List reward gated while making Germany's progression focus available.  
  Fix: `remove the WIP gate, or wrap only add_ideas = Bloc_List in if = { limit = { cwic_wip_content_enabled = yes } }`

## common/national_focus/GPLA_1950s.txt

- [x] `common/national_focus/GPLA_1950s.txt:1356` (other) The resistance step-down chains fall through to add_ideas = Resistance_Level_Regional_Civil_War when the country has no resistance idea or already has Regional_Civil_War. A pacification focus can therefore create or keep the worst level. **Fixed:** All five pacification chains lower the civil-war tier and leave countries with no resistance spirit unchanged.  
  Fix: `replace the else with else_if = { limit = { has_idea = Resistance_Level_Regional_Civil_War } remove_ideas = Resistance_Level_Regional_Civil_War add_ideas = Resistance_Level_Well_Organized_Insurrection }`
- [x] `common/national_focus/GPLA_1950s.txt:2008` (typo) PDG_Backstab_the_EOKA uses autonomy_state instead of autonomous_state in set_autonomy, so Cyprus is not made a subject. **Refuted:** The installed engine's set_autonomy documentation explicitly uses autonomy_state, so the stated spelling is valid.  
  Fix: `autonomous_state = autonomy_easternbloc`
- [x] `common/national_focus/GPLA_1950s.txt:2029` (scope) PDG_Achieve_Enosis checks eoka_insurgency on PDG, but the variable is stored on ENG, so the focus is never available. **Fixed:** Reads the Cyprus Emergency insurgency counter owned by England.  
  Fix: `check_variable = { var = ENG.eoka_insurgency value = 1000 compare = greater_than_or_equals }`
- [x] `common/national_focus/GPLA_1950s.txt:2806` (copy-paste) PDG_Stability_in_Greece subtracts cpsu_strength_pp while showing cpsu_strength_increase_TT. **Fixed:** The CPSU stability bonus now increases political-power strength as shown in the tooltip.  
  Fix: `cpsu_strength_pp = 0.05`
- [x] `common/national_focus/GPLA_1950s.txt:3055` (other) PDG_Force_Markos_Vafeiadis_to_Leave_the_Part removes unit leader 123456 before that leader exists. The leader is only created later by PDG_KKE_Reformist_Takeover (after the XX Congress), so the removal does nothing. **Refuted:** PDG recruits Markos in country history with field-marshal legacy_id 123456. The documented remove_unit_leader effect accepts the ID.
- [x] `common/national_focus/GPLA_1950s.txt:3288` (copy-paste) The Romanian-model church foci raise clergy_persecution_factor while showing the decrease tooltip. **Fixed:** The four Romanian-model clergy focuses reduce persecution to match their tooltips.  
  Fix: `clergy_persecution_factor = -0.05 in those four foci`
- [x] `common/national_focus/GPLA_1950s.txt:4012` (copy-paste) PDG_The_Second_Five_Year_Plan adds the first five-year plan idea again. **Fixed:** Awards the existing Second Five-Year Plan idea.  
  Fix: `idea = DDR_idea_second_five_year_plan`
- [x] `common/national_focus/GPLA_1950s.txt:4143` (typo) PDG_Increase_Wages adds to CG_Efficiency, but the mod's variable is CG_Effiency, so the bonus goes to an unused variable. **Fixed:** Writes the consumer efficiency variable read by the existing economic dynamic modifier.  
  Fix: `CG_Effiency = 0.05`
- [x] `common/national_focus/GPLA_1950s.txt:4293` (typo) PDG_Distance_Ourselves_from_Moscow uses autonomy_state instead of autonomous_state, so independence is not granted. **Refuted:** The installed engine's set_autonomy documentation explicitly uses autonomy_state, so the stated spelling is valid.  
  Fix: `autonomous_state = autonomy_free`

## common/national_focus/GPLA_60s.txt

- [ ] `common/national_focus/GPLA_60s.txt:3130` (dead-end) PDG_60s_Release_the_L-69A_Rig_Platform has available = { always = no } and is never completed by any effect, so it can never be taken. **Deferred:** The platform focus is deliberately disabled and its only rewards are the copied Soviet independence effects. It needs an actual platform reward before it can be enabled.

## common/national_focus/GRE_Cyprus_Question_50s.txt

- [ ] `common/national_focus/GRE_Cyprus_Question_50s.txt:45` (always-false) GRE_resort_UN requires flag UK_rejects_enosis_1, which is never set anywhere, so the whole UN/London/Zurich branch is unreachable. **Deferred:** Corrected both English response flags to reach Greece. The Cyprus Question root remains explicitly disabled with no scripted unlock, so activating the legacy branch needs a content decision.  
  Fix: `Set UK_rejects_enosis_1 in the rejecting option of the UK enosis event (cyprus.4 chain), or change the trigger to NOT = { has_country_flag = UK_accept_enosis_1 }.`

## common/national_focus/HUM_1950s.txt

- [x] `common/national_focus/HUM_1950s.txt:472` (typo) add_popularity uses popularity = 5 (500%) instead of a fraction like 0.05. **Fixed:** Applies the intended five-point liberal-conservative popularity shift.  
  Fix: `popularity = 0.05`
- [x] `common/national_focus/HUM_1950s.txt:1026` (scope) add_resource is used directly in country scope; it is a state-scoped effect and does nothing here. **Fixed:** Adds seven oil to Southwark through the capital state scope.  
  Fix: `Wrap in capital_scope = { add_resource = { type = oil amount = 7 } }.`

## common/national_focus/HUN_60s_Kadar.txt

- [x] `common/national_focus/HUN_60s_Kadar.txt:336` (dead-end) Reinvigorate_Soviet_Trade fires event HUN_60s_Kadar.5 which is not defined. **Fixed:** Replaces the missing Soviet trade event with the mod's bilateral trade-opinion modifier.
- [ ] `common/national_focus/HUN_60s_Kadar.txt:2145` (other) add_ideas = Childrens_Railway references an idea that is not defined (only localisation exists). **Deferred:** The sole reward references an undefined idea with only a name in localisation. Its effects and duration are not specified.  
  Fix: `Define the Childrens_Railway idea or replace with an existing one.`
- [ ] `common/national_focus/HUN_60s_Kadar.txt:2284` (other) add_ideas = HUN_Expanding_our_Infrasutructure references an undefined idea (only localisation exists). **Deferred:** The sole reward references an undefined idea with only a name in localisation. Its effects and duration are not specified.  
  Fix: `Define the idea in common/ideas.`
- [x] `common/national_focus/HUN_60s_Kadar.txt:2730` (dead-end) Denounce_Capitalist_Consumerism fires HUN_KADAR_ECON.5, which is commented out in events. **Fixed:** Removes the call to the commented-out event while retaining the denunciation's existing effects.  
  Fix: `Remove the call or restore the event definition.`
- [x] `common/national_focus/HUN_60s_Kadar.txt:3008` (dead-end) activate_mission HUN_Agrarian_Decisions_ATL_Mission references an undefined mission, so the agrarian decision path (and hun_agri_decisions_complete checked at line 3534) never progresses. **Fixed:** Removes invocation of the undefined ATL mission. The category already opens on the focus flag, and its existing decisions count their own completions.
- [x] `common/national_focus/HUN_60s_Kadar.txt:3370` (typo) custom_effect_tooltip is placed inside add_to_variable, where it is not a valid key; the tooltip is ignored. **Fixed:** Moves the office-park income tooltip to effect scope.  
  Fix: `Move custom_effect_tooltip = Office_Park_Income_Increase_TT outside the add_to_variable block (or use tooltip = ...).`
- [x] `common/national_focus/HUN_60s_Kadar.txt:3411` (dead-end) activate_mission HUN_Agrarian_Decisions_OTL_Mission references an undefined mission. **Fixed:** Removes invocation of the undefined OTL mission. The category already opens on the focus flag and its decisions count completions.

## common/national_focus/INDIA_60s.txt

- [x] `common/national_focus/INDIA_60s.txt:1847` (always-false) Bypass checks PAK flag Requsted_UN_Ceasefire, which is never set anywhere, so the bypass never fires. **Fixed:** Bypasses India's duplicate ceasefire request once Pakistan completes its own existing UN request focus.
- [x] `common/national_focus/INDIA_60s.txt:4603` (copy-paste) Hold Talks With Western Leaders (comment: improve relations with US/UK/Fra) gives a large opinion increase with PRC instead of ENG. **Fixed:** Western talks improve India's relations with Britain in both directions.  
  Fix: `Replace PRC with ENG in the two blocks at lines 4601-4612.`
- [x] `common/national_focus/INDIA_60s.txt:5248` (copy-paste) Indira Doctrine gives BHU an opinion modifier toward itself instead of toward RAJ. **Fixed:** Bhutan's Indira Doctrine opinion modifier targets India.  
  Fix: `Change target = BHU to target = RAJ at line 5248.`

## common/national_focus/INDIA_70s.txt

- [x] `common/national_focus/INDIA_70s.txt:568` (copy-paste) Reapproachment With Iran gives RAJ a trade opinion modifier toward itself instead of toward PER. **Fixed:** India's trade opinion bonus targets Iran.  
  Fix: `Change target = RAJ to target = PER at line 568.`
- [x] `common/national_focus/INDIA_70s.txt:1229` (always-false) Post_Simla requires global flag Simla_Agreement, which is never set (PAK trees check it as a country flag, also never set), so the Post-Simla branch is unreachable and Assessing_The_Situation's NOT check is always true. **Fixed:** The existing Simla Agreement Signed event now unlocks India's post-agreement progression.

## common/national_focus/INO_50s.txt

- [x] `common/national_focus/INO_50s.txt:135` (typo) Air/Navy capability changes set temp vars INO_Air_TNI / INO_Navy_TNI instead of INO_Air_TNI_Temp / INO_Navy_TNI_Temp, so INO_Armed_Forces_Capability_Change_Effect ignores them. **Fixed:** Sends the air and naval capability adjustments through the temp variables read by the armed forces effect.  
  Fix: `Rename to INO_Air_TNI_Temp and INO_Navy_TNI_Temp at lines 135, 139, 358, 362.`

## common/national_focus/INO_Hatta_50s.txt

- [x] `common/national_focus/INO_Hatta_50s.txt:93` (typo) Scripted effects wrapped inside set_temp_variable are never executed (service/welfare policy changes silently dropped). **Fixed:** Invokes Hatta's public service and welfare policy effects directly and shows their tooltips.  
  Fix: `Replace each block with a plain `increase_service_policy = yes` / `increase_welfare_rate = yes` call.`
- [x] `common/national_focus/INO_Hatta_50s.txt:348` (var-unset) Party-support changes use set_temp_variable in state scope, so they vanish and never change INO_Party_SUPPORT_LOCAL (other INO trees use add_to_variable). **Fixed:** Applies all eight Hatta support changes to persistent state party support on the established percentage-point scale.  
  Fix: `Use add_to_variable (with the same scale as INO_50s, e.g. 5) instead of set_temp_variable.`

## common/national_focus/INO_LIB_50s.txt

- [x] `common/national_focus/INO_LIB_50s.txt:260` (always-false) Same unreachable else_if in INO_Maluku_Issue: casualty branch never fires. **Fixed:** The Maluku resolution applies the approval penalty above 10,000 casualties and always fires the existing resolution event.  
  Fix: `Put the casualties_k > 10 check first.`
- [x] `common/national_focus/INO_LIB_50s.txt:338` (other) Approval change is lost: temp var is set but INO_Approval_Increase_Rating is called instead of Add_INO_Approval_factor_var, and it just zeroes the temp. **Fixed:** Applies both focus approval changes via the effect that consumes their temporary values.  
  Fix: `Call Add_INO_Approval_factor_var = yes at lines 338 and 895.`

## common/national_focus/INO_Military_50s.txt

- [x] `common/national_focus/INO_Military_50s.txt:939` (dead-end) INO_Military_Demobilize_the_Army requires flag INO_October_Coup_Fails, which is never set, making it and INO_Territorial_Armies / INO_Appoint_Nasution unreachable. **Fixed:** Demobilization follows completion of the scripted October Coup resolution rather than an unused flag.
- [x] `common/national_focus/INO_Military_50s.txt:945` (typo) decrease_military_policy scripted effect wrapped in add_to_variable is never executed. **Fixed:** Calls the military spending decrease and displays its tooltip as separate effects.  
  Fix: `Replace with `decrease_military_policy = yes`.`
- [x] `common/national_focus/INO_Military_50s.txt:987` (copy-paste) INO_Bambang_Soegeng block is duplicated in Territorial_Armies, giving him the bonus twice (likely meant a different officer). **Fixed:** Removes the duplicate officer reward so Bambang receives the intended experience and skills once.

## common/national_focus/INO_Natsir_50s.txt

- [x] `common/national_focus/INO_Natsir_50s.txt:57` (var-unset) Party-support changes use set_temp_variable in state scope and therefore have no effect. **Fixed:** Applies all seven Natsir support changes to persistent state party support on the established percentage-point scale.  
  Fix: `Use add_to_variable on INO_Party_SUPPORT_LOCAL^N with the scale used in INO_50s.`
- [x] `common/national_focus/INO_Natsir_50s.txt:482` (always-false) else_if (war with SMK and casualties > 10k) is unreachable because the preceding if already matches has_war_with = SMK; the approval penalty never applies. **Fixed:** The Maluku resolution applies the approval penalty above 10,000 casualties and always fires the existing resolution event.  
  Fix: `Swap the order: test the casualties_k branch first.`
- [x] `common/national_focus/INO_Natsir_50s.txt:611` (typo) step_towards_market scripted effect wrapped in set_temp_variable is never executed. **Fixed:** Calls the market shifts directly and shows the intended tooltips.  
  Fix: `Replace with `step_towards_market = yes`.`

## common/national_focus/INO_Soekiman_50s.txt

- [x] `common/national_focus/INO_Soekiman_50s.txt:130` (always-true) Approval check uses 80 but INO_Approval_factor_var is clamped to 0-1, so the condition is always true. **Fixed:** Checks the intended 80% approval threshold on the normalized zero-to-one scale.  
  Fix: `Change 80 to 0.80.`
- [x] `common/national_focus/INO_Soekiman_50s.txt:151` (typo) Tax scripted effects wrapped inside add_to_variable are never executed. **Fixed:** Executes all three policy changes and shows their separate tax tooltips.  
  Fix: `Replace with plain `increase_corporate_tax_rate = yes`, `increase_tax_rate = yes`, `decrease_lower_tax_rate = yes`.`

## common/national_focus/INO_Wilopo_50s.txt

- [x] `common/national_focus/INO_Wilopo_50s.txt:271` (dead-end) INO_Centralize_The_Armed_Forces_Structure and INO_Demobilize_The_Army require INO_Sophiaan_Letters, and INO_The_Attempted_Coup requires INO_October_Coup; neither flag is ever set, so the whole lower Wilopo tree (Attempted Coup, Simplify Government, Tanjung Morawa, and everything after) is unreachable. **Fixed:** Opens both military reform focuses after their existing autonomy prerequisite, and the existing coup-resolution event records the coup before completing the follow-up.
- [x] `common/national_focus/INO_Wilopo_50s.txt:310` (var-unset) PKI support change uses set_temp_variable in state scope and has no effect. **Fixed:** Persists the 10-point local PKI support gains on both Wilopo military reform focuses.  
  Fix: `Use add_to_variable on INO_Party_SUPPORT_LOCAL^1.`

## common/national_focus/IRAN_1960s.txt

- [x] `common/national_focus/IRAN_1960s.txt:1638` (copy-paste) PER_Subjugate_the_Pakistanis gives Pakistan cores on every Afghan state instead of giving Iran cores. **Fixed:** The Pakistan subjugation focus now cores Pakistani states for Iran, like the adjacent Afghan subjugation focus targets its own opposing country.

## common/national_focus/IRQ_Qasim.txt

- [x] `common/national_focus/IRQ_Qasim.txt:103` (copy-paste) IRQ_Nationalize_the_Iraq_Petroleum_Company removes ENG resource rights on state 291 twice, so some other state is likely missed. **Fixed:** Revokes the existing Iraqi resource concessions once each, removing the duplicate state 291 operation.

## common/national_focus/ITALY_1950s.txt

- [x] `common/national_focus/ITALY_1950s.txt:183` (always-true) ITA_Dominate_the_Adriatic has an empty if (only a limit), so the slots and dockyard are always added without the check. **Fixed:** Moves the state slots and construction inside the focus's existing state conditions.  
  Fix: `Move the add_extra_state_shared_building_slots/add_building_construction lines inside the if block after limit.`
- [x] `common/national_focus/ITALY_1950s.txt:1919` (always-true) ITA_Invest_in_Naples has the same empty if: the limit gates nothing. **Fixed:** Moves the state slots and construction inside the focus's existing state conditions.  
  Fix: `Move the effects inside the if block.`
- [x] `common/national_focus/ITALY_1950s.txt:3355` (always-true) ITA_Appeal_to_the_Southern_Working_Class has the same empty if: the limit gates nothing. **Fixed:** Moves the state slots and construction inside the focus's existing state conditions.  
  Fix: `Move the effects inside the if block.`
- [x] `common/national_focus/ITALY_1950s.txt:3841` (always-true) ITA_Develop_Umbria has the same empty if: the limit gates nothing. **Fixed:** Moves the state slots and construction inside the focus's existing state conditions.  
  Fix: `Move the effects inside the if block.`
- [x] `common/national_focus/ITALY_1950s.txt:4102` (always-true) ITA_Invest_in_the_Piedmont has the same empty if: the limit gates nothing. **Fixed:** Moves the state slots and construction inside the focus's existing state conditions.  
  Fix: `Move the effects inside the if block.`

## common/national_focus/JAP_alt_his_national_focus.txt

- [x] `common/national_focus/JAP_alt_his_national_focus.txt:533` (copy-paste) JAP_Revert_Centralization_Reforms adds the centralization idea instead of removing it. **Fixed:** Reverting centralization removes the centralization idea.  
  Fix: `remove_ideas = centralization`
- [x] `common/national_focus/JAP_alt_his_national_focus.txt:653` (typo) JAP_Strengthen_Trade_Relations_with_China adds the undefined ideas trade_treaty_PRC_0 and trade_treaty_JAP_0. **Fixed:** Applies both countries' existing bilateral trade treaty ideas.  
  Fix: `Use trade_treaty_PRC and trade_treaty_JAP.`

## common/national_focus/JAP_national_focus.txt

- [x] `common/national_focus/JAP_national_focus.txt:856` (var-unset) JAP_Establishment_of_National_Police_Reserve calls Add_JAP_Peace_Deal_Mission_support_USA_var before it sets the temp variable that effect reads. **Fixed:** Passes support to the peace-deal effect before it executes.  
  Fix: `Move the set_temp_variable out of hidden_effect and place it before line 856.`
- [x] `common/national_focus/JAP_national_focus.txt:3128` (dead-end) The Ikeda tree fires the events jap_ikeda.3 through jap_ikeda.34, but only jap_ikeda.1 and .2 exist. **Fixed:** Removed calls to the 32 undefined Ikeda events while retaining the existing transition events and focus rewards.

## common/national_focus/KMT_1950s_Victory.txt

- [x] `common/national_focus/KMT_1950s_Victory.txt:1530` (other) Focus KMT_establish_embassies_in_indochina defines two available blocks; one silently overrides the other. **Fixed:** Keeps both Indochina embassy requirements in one availability block.  
  Fix: `Merge both conditions into one available block.`
- [x] `common/national_focus/KMT_1950s_Victory.txt:2640` (other) Focus KMT_recognise_saigon_authority_in_vietnam defines two available blocks; one silently overrides the other. **Fixed:** Keeps both Saigon recognition conditions in one availability block.  
  Fix: `Merge into one available block.`
- [x] `common/national_focus/KMT_1950s_Victory.txt:2733` (always-false) Condition appears inverted: the preceding every_possible_country moves PQC_Vu_Hong_Khanh to CHI, so NOT has_character is false and the leader/commander roles are never added. **Fixed:** Adds the leader and commander roles when China has received VÃ…Â© HÃ¡Â»â€œng Khanh.  
  Fix: `limit = { has_character = PQC_Vu_Hong_Khanh }`
- [x] `common/national_focus/KMT_1950s_Victory.txt:5011` (scope) else nested inside if; without MtG the legacy IJN OOB never loads. **Fixed:** Loads the existing legacy naval OOB in the non-Man the Guns branch.  
  Fix: `Move else block after the if's closing brace.`
- [x] `common/national_focus/KMT_1950s_Victory.txt:5039` (scope) else nested inside if; without MtG the legacy US-ship OOB never loads. **Fixed:** Loads the existing legacy naval OOB in the non-Man the Guns branch.  
  Fix: `Move else block after the if's closing brace.`
- [x] `common/national_focus/KMT_1950s_Victory.txt:5369` (copy-paste) Branch checking has_idea KMT_land_reform_backlash_1 removes backlash_2 instead, so backlash_1 is never cleared here. **Fixed:** Removes the low backlash tier when that tier is present.  
  Fix: `remove_ideas = KMT_land_reform_backlash_1`

## common/national_focus/KMT_Burma_50s.txt

- [x] `common/national_focus/KMT_Burma_50s.txt:1613` (copy-paste) YAN_American_Recognition adds opinion with SIA instead of USA. **Fixed:** Applies both opinion changes to United States, the named diplomatic partner.  
  Fix: `Replace SIA with USA in both opinion blocks.`
- [x] `common/national_focus/KMT_Burma_50s.txt:2179` (copy-paste) YAN_Laotian_Cooperation adds opinion with SIA instead of LOS (copied from Thai foci). **Fixed:** Applies both opinion changes to Laos, the named diplomatic partner.  
  Fix: `Replace SIA with LOS in both opinion blocks.`

## common/national_focus/KMT_Chinese_Civil_War.txt

- [x] `common/national_focus/KMT_Chinese_Civil_War.txt:1036` (other) CHI_CIVILWAR_seize_bund_concessions defines two available blocks; the controls_state = 613 requirement may be dropped. **Fixed:** Requires Shanghai control along with the ongoing civil-war condition.  
  Fix: `Merge into one available block with both conditions.`

## common/national_focus/KOR_50s_Economy.txt

- [x] `common/national_focus/KOR_50s_Economy.txt:189` (typo) add_ideas references undefined idea korean_stock_market; the defined idea is KOR_korean_stock_market. **Fixed:** Awards the existing Korean Stock Market national spirit.  
  Fix: `add_ideas = KOR_korean_stock_market`
- [ ] `common/national_focus/KOR_50s_Economy.txt:282` (other) Focus reward adds idea expand_cultural_facilities which is not defined anywhere, so the focus does nothing. **Deferred:** The only effect refers to an undefined spirit, and the focus supplies no description or modifiers for the intended cultural-exchange reward.

## common/national_focus/KOR_50s_Korean_War.txt

- [ ] `common/national_focus/KOR_50s_Korean_War.txt:289` (dead-end) KOR_50s_retreat_to_jeju_island (and children fall_of_jeju / battle_toward_the_ridge) have available always = no and are never force-completed, making the entire Jeju subtree (~15 foci) unreachable. **Deferred:** Jeju contains three explicitly disabled branches, two empty outcome focuses, and a retreat that ends the war and transfers Jeju. The scripted split and defeat conditions need design before the branch can be enabled safely.

## common/national_focus/KOR_50s_diplomacy.txt

- [x] `common/national_focus/KOR_50s_diplomacy.txt:264` (dead-end) Fires undefined event KOR_50s_diplo50s.3 to USA; the proposal-accepted/refused branch has no event to drive it. **Fixed:** Calls the existing American and French decision chain, which now controls the mutually exclusive acceptance and refusal focuses.

## common/national_focus/KOR_50s_military.txt

- [x] `common/national_focus/KOR_50s_military.txt:264` (scope) else is nested inside the if block instead of following it, so without Man the Guns the legacy OOB never loads. **Fixed:** Loads the legacy South Korean naval OOB when Man the Guns is disabled.  
  Fix: `Move else = { ... } outside the closing brace of the if.`

## common/national_focus/KOR_60s.txt

- [x] `common/national_focus/KOR_60s.txt:35` (dead-end) April Revolution fires undefined news event kor.47. **Fixed:** Uses the defined April Revolution news event.
- [x] `common/national_focus/KOR_60s.txt:2213` (dead-end) KOR_60s_Failure_of_the_Raid has available = { always = no } and nothing completes it, so it and its children Diplomatic_Protests / Execute_a_Counter_Raid are unreachable. **Fixed:** Defines both existing Blue House raid event calls and makes each exclusive focus available only on its corresponding outcome.
- [x] `common/national_focus/KOR_60s.txt:2468` (dead-end) Counter-raid fires undefined events KPA_RAID.1 / KPA_RAID.2 (only localisation exists), so both random outcomes do nothing for KPA. **Fixed:** Defines both counter-raid outcomes and ties Kim Il Sung's succession effect to the success outcome while he remains in office.

## common/national_focus/KOR_Chang_Myon_1952.txt

- [x] `common/national_focus/KOR_Chang_Myon_1952.txt:157` (typo) add_trait targets character Chang_Myon, which is not defined in common/characters, so the trait is never added. **Fixed:** Adds the defined Christian Democratic reformer trait to Chang Myon while he is the active legacy leader.

## common/national_focus/KOR_Kim_Seong-su_1952.txt

- [x] `common/national_focus/KOR_Kim_Seong-su_1952.txt:177` (copy-paste) 'Reemphasize anticommunism' raises communism and maoism popularity (+0.1) while lowering other left ideologies; signs look flipped. **Fixed:** Anticommunism decreases both communist and Maoist popularity.  
  Fix: `popularity = -0.1 for communism and maoism`

## common/national_focus/KOR_Lee_Beom-seok_1956.txt

- [x] `common/national_focus/KOR_Lee_Beom-seok_1956.txt:63` (other) Focus adds undefined idea 'ilminism'. **Fixed:** Awards the existing national spirit KOR_ilminism.

## common/national_focus/KOR_Syngman_Rhee_1952.txt

- [x] `common/national_focus/KOR_Syngman_Rhee_1952.txt:271` (other) Focus adds undefined idea 'KOR_free_market_economy'. **Fixed:** Awards the existing national spirit Free_Market_Economy.

## common/national_focus/KOR_Syngman_Rhee_1956.txt

- [x] `common/national_focus/KOR_Syngman_Rhee_1956.txt:73` (other) Focus adds undefined idea 'enlarged_police_force'. **Fixed:** Awards the existing national spirit KOR_enlarged_police_force.

## common/national_focus/KPA_50s_Domestic.txt

- [x] `common/national_focus/KPA_50s_Domestic.txt:165` (copy-paste) War-orphan education focus removes Traitorous_Bureacracy, duplicating the purge focus reward. **Fixed:** War-orphan education increases the education budget rather than replaying the unrelated bureaucratic purge.
- [x] `common/national_focus/KPA_50s_Domestic.txt:265` (var-unset) Focus modifies kwp_strength_stability/kwp_strength_pp which no modifier reads; the KWP modifier uses kwp_party_strength_*. **Fixed:** Writes the active Workers' Party stability and political power modifier variables.  
  Fix: `Rename to kwp_party_strength_sf / kwp_party_strength_pp (as KPA_50s_Political.txt:414-421 does).`
- [x] `common/national_focus/KPA_50s_Domestic.txt:330` (copy-paste) Post-war reconstruction focus re-adds Korean_Pioneers, already granted by its prerequisite. **Fixed:** Starts reconstruction by improving capital infrastructure, using the same construction effect used by the economy branch.

## common/national_focus/KPA_50s_Economy.txt

- [x] `common/national_focus/KPA_50s_Economy.txt:433` (copy-paste) Educational reforms focus removes Inflation_Crisis, duplicating its prerequisite currency reform. **Fixed:** Educational reform increases the education budget rather than replaying the preceding currency reform.

## common/national_focus/KPA_50s_Political.txt

- [x] `common/national_focus/KPA_50s_Political.txt:260` (var-unset) Foci change KPA_KPA_DPA_sf but the dynamic modifier reads KPA_DPA_sf, so the stability part never applies. **Fixed:** Reads the stability variable used by all nine focus effects and already initialized in save history.  
  Fix: `Use one name consistently (rename modifier var or the focus/history var).`
- [x] `common/national_focus/KPA_50s_Political.txt:657` (dead-end) August Faction Incident focus has available = { always = no } and nothing completes it, locking both follow-up branches. **Fixed:** The August Faction Incident and its branches unlock at the historical 1956 date after the Eastern Bloc tour.
- [x] `common/national_focus/KPA_50s_Political.txt:1296` (other) Embrace Destalinization increases gulag factors while showing a decrease tooltip. **Fixed:** De-Stalinization now decreases repression as stated in its tooltip.  
  Fix: `Flip signs: gulag_factor_neg = 0.02, gulag_factor_five = -0.1.`

## common/national_focus/KPA_60s.txt

- [x] `common/national_focus/KPA_60s.txt:1106` (typo) add_tech_bonus has two bonus keys (0.15 and 1); also in KPA_1960s_NAV_effort. **Fixed:** Keeps the existing final 100% research bonus for both aviation focuses and removes the duplicate keys.  
  Fix: `Remove one of the duplicate bonus lines.`
- [x] `common/national_focus/KPA_60s.txt:2377` (dead-end) Anti-Juche Coup fires undefined event KPA_Coup.2. **Fixed:** Defines the already localized Anti-Juche Coup news event while leaving the existing focus succession effects intact.
- [x] `common/national_focus/KPA_60s.txt:3123` (copy-paste) Restore Ties to the Eastern Bloc applies the POL opinion pair twice; another bloc member was likely intended. **Fixed:** Applies each existing Eastern Bloc relationship pair once, removing the duplicate Polish pair.
- [x] `common/national_focus/KPA_60s.txt:3584` (dead-end) Blue House Raid fires undefined events KOR_RAID.1/.2, so the focus does nothing. **Fixed:** The attack now calls the two Blue House response events restored in the KOR_60s heading (459).

## common/national_focus/KRD_60s.txt

- [x] `common/national_focus/KRD_60s.txt:2450` (other) KGB Advisors adds undefined idea SPR_soviet_military_advisors. **Fixed:** Uses the existing Soviet advisors national spirit for the KGB-advisor focus.
- [x] `common/national_focus/KRD_60s.txt:2894` (copy-paste) 'Improve Relations with Romania and Albania' gives large_decrease opinion with Romania. **Fixed:** Improves Romanian relations in both directions alongside the existing Albanian bonuses.  
  Fix: `Change both ROM modifiers to large_increase.`
- [x] `common/national_focus/KRD_60s.txt:3089` (copy-paste) Creates a Yak-18 variant of CAS_equipment_3 but stockpiles CAS_equipment_4 from POL (copied from KPA Yak-18 focus). **Fixed:** Stockpiles the Yak-18's equipment tier from the Soviet producer rather than a Polish aircraft from the next tier.

## common/national_focus/LIB_50s.txt

- [x] `common/national_focus/LIB_50s.txt:191` (typo) add_tech_bonus has no category/technology, so it applies to nothing. **Fixed:** Applies the otherwise unused bonus to the mod's existing resource technology category, which includes every excavation tier.  
  Fix: `Add the intended category (e.g. excavation_tech).`
- [x] `common/national_focus/LIB_50s.txt:821` (copy-paste) Higher_Education_For_Americo-Liberians_Only requires Open_Positions (the inclusive choice) instead of Monopolize_The_TWP. **Fixed:** Moves the exclusive higher-education focus to the corresponding TWP exclusivity branch.  
  Fix: `prerequisite = { focus = Monopolize_The_TWP_Into_All_Government_Positions }`
- [x] `common/national_focus/LIB_50s.txt:882` (dead-end) Ellen_Mills_Scarbough (always = no) is never completed because the event uses a wrong focus id, so its whole branch is dead. **Fixed:** Completes the actual Ellen Mills Scarbough focus ID when she wins the 1955 election.  
  Fix: `In Liberian_Events.txt:711 use complete_national_focus = Ellen_Mills_Scarbough.`

## common/national_focus/Liberia_Hist_80s.txt

- [x] `common/national_focus/Liberia_Hist_80s.txt:302` (other) Focus adds undefined idea Industrial_Compensation. **Fixed:** Awards the existing Liberian national spirit LIB_Industrial_Compensation.
- [x] `common/national_focus/Liberia_Hist_80s.txt:573` (other) Focus adds undefined idea Military_Boost. **Fixed:** Awards the existing Liberian national spirit LIB_Military_Boost.

## common/national_focus/MAL_1950s.txt

- [x] `common/national_focus/MAL_1950s.txt:954` (dead-end) MAL_Alliance_Party_Coalition_Victory fires undefined event MAL_1952_Elections.21 when MAL_Accept_Multiracialism is completed. **Fixed:** Both paths to Alliance coalition victory now fire its defined event.  
  Fix: `Create event MAL_1952_Elections.21 or point to an existing one (e.g. MAL_1952_Elections.2).`
- [x] `common/national_focus/MAL_1950s.txt:2034` (other) MAL_Winning_the_Hearts_and_Minds_of_All_Races fires MAL_Temple.1 as a country_event, but it is a news_event (fire_only_once) already fired by MAL_Embrace_Iban_Headhunting (line 1710). **Fixed:** Removes the duplicate, mistyped temple event call from the unrelated Hearts and Minds focus.  
  Fix: `Point to the intended follow-up event (new MAL_Temple.2?) or remove the line.`

## common/national_focus/MEO_50s.txt

- [x] `common/national_focus/MEO_50s.txt:169` (scope) reverse_add_opinion_modifier inside VIN scope targeting MEO gives MEO opinion of VIN (duplicating line 164) instead of VIN opinion of MEO. **Fixed:** North Vietnam gains the matching opinion of MEO instead of making MEO's existing opinion change twice.  
  Fix: `Change line 169 to add_opinion_modifier inside VIN = { }.`

## common/national_focus/MLA_50s.txt

- [x] `common/national_focus/MLA_50s.txt:407` (always-false) every_country limit requires tag = MAL AND tag = SWK, so MLA_Syndies.2 is never sent. **Fixed:** Sends the existing syndicalism event to Malaysia and Sarawak independently.  
  Fix: `Wrap in OR = { tag = MAL tag = SWK }.`
- [x] `common/national_focus/MLA_50s.txt:784` (always-true) MLA_Demaoistization_of_NPLA random_army_leader exclusion uses NOT{a b c} (NAND), which is always true, so Chin Peng/Fakeh/Abdullah CD can be retired. **Fixed:** Makes exclusion of the three named leaders explicit with a negated OR.  
  Fix: `NOT = { OR = { is_character = ... } }.`
- [x] `common/national_focus/MLA_50s.txt:1011` (scope) MLA_Our_Place_in_the_Socialist_World adds an opinion modifier from MLA targeting MLA itself (self-opinion), so it does nothing. **Fixed:** Socialist foreign governments now receive the opinion modifier toward MLA.  
  Fix: `Apply via every_country = { limit = { has_government = communism NOT = { tag = MLA } } add_opinion_modifier = { target = MLA ... } } or intended target.`
- [x] `common/national_focus/MLA_50s.txt:1096` (always-false) MLA_Chinese_Alignment every_state limit requires a state to be core of NBO AND SWK AND BRU, so no Borneo cores are added. **Fixed:** Adds cores on states belonging to any of the three listed Bornean countries.  
  Fix: `Wrap in OR = { ... }.`
- [x] `common/national_focus/MLA_50s.txt:1126` (always-false) every_country limit requires original_tag ENG AND SWK AND NBO AND BRU, so MLA_PRC.2 is never sent. **Fixed:** Each of the four affected countries receives the Chinese alignment event.  
  Fix: `Wrap in OR = { ... }.`

## common/national_focus/MLA_60s.txt

- [x] `common/national_focus/MLA_60s.txt:351` (other) MLA_Purge_Shamsiah_Fakeh adds maoism popularity = 100 (popularity is a 0-1 fraction), then another 0.25 at line 384. **Fixed:** Retains the existing 25-point Maoist increase and removes the invalid duplicate 100 addition.
- [x] `common/national_focus/MLA_60s.txt:1805` (other) else_if for the Great Leap Forward branch is nested inside the preceding if block, so it never pairs with the if and prc_great_leap_forward is never granted. **Fixed:** The Great Leap Forward reward is now an alternative to the Seven-Year Plan reward.  
  Fix: `Move the if's closing brace to before else_if (after line 1804).`

## common/national_focus/MLA_Initial_Emergency.txt

- [x] `common/national_focus/MLA_Initial_Emergency.txt:471` (var-unset) MLA_Expand_Non-Chinese_Supporter_Bases sets MLA_Main_Support_temp but calls add_Alt_Support, which reads MLA_Alt_Support_temp (unset), so no support is added. **Fixed:** Passes the intended support to the effect that reads the alternate-group variable.  
  Fix: `Change to set_temp_variable = { MLA_Alt_Support_temp = 5 } (or call add_Main_Support).`

## common/national_focus/MON_1950s.txt

- [x] `common/national_focus/MON_1950s.txt:1914` (copy-paste) MON_Condemn_the_PRC lowers mutual opinion with SOV instead of PRC. **Fixed:** Applies the reciprocal opinion rewards between Mongolia and PRC.  
  Fix: `Replace SOV with PRC on lines 1916 and 1921.`

## common/national_focus/MZB_60s.txt

- [x] `common/national_focus/MZB_60s.txt:481` (copy-paste) MZB_Acknowledge_Scandinavian_Aid gives mutual opinion with SOV instead of the Scandinavian countries. **Fixed:** Applies the reciprocal opinion rewards between Mozambique and SWE.  
  Fix: `Use SWE (and/or NOR/DEN) instead of SOV, matching MZB_Appeal_For_Diplomatic_Condemnations which uses SWE.`
- [x] `common/national_focus/MZB_60s.txt:830` (other) MZB_Attack_Infrastructure only damages infrastructure in states MZB fully controls, so the sabotage hits FRELIMO's own territory rather than Portuguese-held states. **Fixed:** Restricts the sabotage targets to Portuguese-controlled states.  
  Fix: `Invert each limit to NOT = { 5xx = { is_fully_controlled_by = MZB } } (or check is_controlled_by = POR).`

## common/national_focus/NBO_50s.txt

- [x] `common/national_focus/NBO_50s.txt:1281` (always-false) NBO_50s_Sabah_Maju_Jaya requires one focus from the SPP/Sulu branch AND one from the Islamization branch, but those branches come from mutually exclusive foci, so it can never be taken. **Fixed:** Merges the two opposing branch groups so Sabah Maju Jaya opens from either branch after Parliament.  
  Fix: `Merge the two OR prerequisite blocks into one: prerequisite = { focus = NBO_50s_Expanding_the_SPP focus = NBO_50s_Solving_Sulu_Disputes focus = NBO_50s_Support_Filipino_Muslim focus = NBO_50s_Emulate_UMNO_Polciies }`

## common/national_focus/NGR_Marxist_60s_70s.txt

- [x] `common/national_focus/NGR_Marxist_60s_70s.txt:414` (copy-paste) NGR_Ties_with_Ghana changes Ghana-Algeria opinions instead of Niger-Ghana, copied from the Algeria focus. **Fixed:** Applies both bonuses to Niger and Ghana rather than Ghana and Algeria.  
  Fix: `Change to NGR = { add_opinion_modifier = { target = GHA ... } } and GHA = { add_opinion_modifier = { target = NGR ... } }.`
- [x] `common/national_focus/NGR_Marxist_60s_70s.txt:1722` (copy-paste) NGR_Ties_With_North_Korea improves relations with NGA (Nigeria) instead of KPA, copied from Reduce Tensions With Nigeria. **Fixed:** Applies the reciprocal opinion rewards between Niger and KPA.  
  Fix: `Replace NGA with KPA in both opinion blocks (lines 1722 and 1726).`

## common/national_focus/PAK_70s_Shared.txt

- [x] `common/national_focus/PAK_70s_Shared.txt:192` (always-false) Simla_Agreement is never set as a country or global flag, so PAK_70s_Post_Simla_Agreement (and its Delhi/LOC/UN children) is never available, while Revamp_Kashmir_Office's NOT check at 1651 is always true. **Fixed:** Uses the global agreement set by the existing signing event to choose the correct Pakistani Kashmir branch.  
  Fix: `Set the flag where the Simla Agreement fires (e.g. set_global_flag = Simla_Agreement in the Bangladesh war outcome) and switch both checks to has_global_flag.`
- [x] `common/national_focus/PAK_70s_Shared.txt:618` (dead-end) PAK_70s_Iraqi_Embassy_Sting fires Baluchistan_Uprising.7, which is not defined anywhere in events/ (only in the FOR HOTFIX reference notes). **Fixed:** Calls the defined Iraqi Embassy Sting news event, including its existing Iraqi response.

## common/national_focus/PER_70s_oil_crisis.txt

- [x] `common/national_focus/PER_70s_oil_crisis.txt:409` (scope) In PER_save_the_western_block, PREV inside every_other_country is PER, so PER adds an opinion modifier toward itself once per NATO country instead of each NATO country gaining opinion of PER. **Fixed:** Each NATO country gains the intended opinion of Iran.  
  Fix: `Remove the PREV = { } wrapper so add_opinion_modifier runs in the NATO country scope.`
- [x] `common/national_focus/PER_70s_oil_crisis.txt:591` (copy-paste) PER_embargo_the_UK makes WGR lower its opinion of ENG instead of ENG lowering its opinion of PER (copied from the West Germany embargo). **Fixed:** The UK embargo changes British opinion of Iran, not German opinion of Britain.  
  Fix: `ENG = { add_opinion_modifier = { target = PER modifier = sanctions } }`
- [x] `common/national_focus/PER_70s_oil_crisis.txt:729` (scope) In PER_make_opec_invalid, PREV is PER, so PER itself gets the PER_weak_opec timed idea (repeatedly, once per NATO member) instead of the NATO countries. **Fixed:** The existing weakened-OPEC idea and duration tracking apply to the NATO recipients.  
  Fix: `Drop the PREV = { } wrapper so the timed idea and its idea_len/idea_date variables are applied to each NATO country.`

## common/national_focus/PER_73.txt

- [x] `common/national_focus/PER_73.txt:1097` (copy-paste) PER_treaty_of_algiers gives PER an opinion modifier targeting itself instead of IRQ. **Fixed:** The Algiers treaty improves Iranian opinion of Iraq, matching the existing reciprocal change.  
  Fix: `Change target = PER to target = IRQ at line 1098.`

## common/national_focus/PHI_1950s.txt

- [x] `common/national_focus/PHI_1950s.txt:1362` (other) The antiquated_agricultural_sector step-down uses sequential if blocks instead of else_if, so having _3 cascades to _2, then _1, then removed, then the factory bonus, all in one completion. The same pattern appears at 1457 (PHI_Expand_ACCFA) and 1713 (PHI_Establish_ACCFA). **Fixed:** The three agricultural reform focuses each remove only one tier, with the existing factory reward reserved for cases with no tier.  
  Fix: `Change the 2nd-4th if blocks to else_if (and the last to else) in all three foci.`
- [x] `common/national_focus/PHI_1950s.txt:1794` (other) PHI_Ensure_American_Military_Access sets docking_rights with active = no, which revokes docking rights instead of granting them; the sibling focus at 2227-2232 uses active = yes. **Fixed:** Grants the United States docking rights in the Philippines using the existing alliance focus's direction.  
  Fix: `USA = { diplomatic_relation = { country = PHI relation = docking_rights active = yes } }`
- [x] `common/national_focus/PHI_1950s.txt:1831` (other) The corruption step-down uses sequential ifs, so SOV_government_corruption_endemic is downgraded and then the new SOV_government_corruption is removed, and the no-corruption bonus is also paid, all in one go. The same pattern is at 2255, 2851, 2976 and 3215. **Fixed:** All five anti-corruption focuses lower one tier per completion. The fallback political power and stability require no corruption tier.  
  Fix: `Use else_if for the second block and else for the third in each copy.`
- [x] `common/national_focus/PHI_1950s.txt:3969` (scope) PHI_Sign_SEA_Trade_Agreements sets tag_index = FROM inside every_country in a focus completion_reward, where FROM is not PHI, so influence is credited to the wrong or an undefined country. **Fixed:** Credits Philippines influence to the focus country rather than the undefined FROM scope.  
  Fix: `set_temp_variable = { tag_index = ROOT }`
- [ ] `common/national_focus/PHI_1950s.txt:4837` (dead-end) PHI_FP.0, PHI_FP.1 (4881) and PHI_FP.2 (5133) are fired, but no PHI_FP namespace or events exist. **Deferred:** Removed the missing event from the first focus while preserving its rewards. The Vietnam and Korea focuses rely on their undefined events for their entire reward and no outcomes are specified.
- [x] `common/national_focus/PHI_1950s.txt:5059` (copy-paste) PHI_Issue_Amnesty_for_Communist_Guerilas weakens MLA (Malaya) instead of HUK (the Hukbalahap tag), apparently copied from the Malaya tree. **Fixed:** The amnesty reduces the active Hukbalahap's strength instead of affecting unrelated Malayan insurgents.  
  Fix: `Replace MLA with HUK (optionally wrapped in if = { limit = { country_exists = HUK } }).`

## common/national_focus/PMR_1990s.txt

- [x] `common/national_focus/PMR_1990s.txt:158` (always-false) PMR_GLORY_TRANSNISTRIA requires both PMR_RUS_GRAIN and PMR_RUS_SUPPORT (separate prerequisite blocks = AND), but those sit under the mutually exclusive PMR_RUS_ARMY_DEFENSES and PMR_RECRUITMENT_DRIVE, so it can never be taken. **Fixed:** Allows Glory to Transnistria from either exclusive Russian support route.  
  Fix: `Merge into one block: prerequisite = { focus = PMR_RUS_GRAIN focus = PMR_RUS_SUPPORT }`

## common/national_focus/POL_60s.txt

- [x] `common/national_focus/POL_60s.txt:825` (copy-paste) POL_60s_Temporarily_Allow_Limited_Private_Activity adds the permanent idea PDG_Mixed_Economy but sets the timed-idea tracking variables for a different idea token (mixed_economy). **Fixed:** The existing private-activity spirit lasts 2,000 days, and the tracking variables identify the actual spirit.
- [x] `common/national_focus/POL_60s.txt:1067` (always-false) POL_60s_The_Polish_Great_Leap_Forward needs BOTH Begin_Elementary_Collectivization (Mijal branch under Attempt_to_Quell_Chaos_in_the_PZPR) AND Moczar_Consolidates_Poland (under The_Failure_of_Jaros); those two branches are mutually exclusive, so the focus can never be taken. The one-child OR suggests an OR of both was intended. **Fixed:** The Polish Great Leap Forward works through either exclusive leadership branch.  
  Fix: `available = { OR = { has_completed_focus = POL_60s_Begin_Elementary_Collectivization has_completed_focus = POL_60s_Moczar_Consolidates_Poland } }`

## common/national_focus/POR_1950s.txt

- [x] `common/national_focus/POR_1950s.txt:253` (dead-end) activate_mission targets POR_Raising_10_Divisions, which is not defined in common/decisions. **Fixed:** Removed the reference to a nonexistent mission while keeping the existing ten-division focus event.  
  Fix: `Create the POR_Raising_10_Divisions mission or remove the activate_mission line.`
- [x] `common/national_focus/POR_1950s.txt:406` (dead-end) POR_Integrate_the_European_Fleet_with_NATO_Command fires POR_MIL.3 on NAT, but no such event exists. **Fixed:** Drops the undefined NATO notification while retaining the focus's existing NATO integration rewards.  
  Fix: `Define POR_MIL.3 or remove the NAT event call.`
- [x] `common/national_focus/POR_1950s.txt:1153` (dead-end) POR_Cooperate_with_Spanish_Border_Security fires POR_Emmigration.5 on SPR, but the event is undefined, so the focus's only effect does nothing. **Fixed:** Replaces the unimplemented border-cooperation event chain with the existing bilateral diplomatic effect.  
  Fix: `Define POR_Emmigration.5 (and the commented .6/.7 follow-ups) or replace with a direct effect.`
- [x] `common/national_focus/POR_1950s.txt:1482` (copy-paste) POR_Coffee_Exports sits in the Angola branch but builds farms in Guinea-Bissau (GNB) states, duplicating the Cashew focus block. **Fixed:** Both coffee investments select Angolan rather than Guinea-Bissau states.  
  Fix: `Change both `is_core_of = GNB` in POR_Coffee_Exports to `is_core_of = ANG`.`

## common/national_focus/PQC_1950s.txt

- [x] `common/national_focus/PQC_1950s.txt:605` (dead-end) PQC_Militarization_Decisions flag is set with a tooltip promising decisions, but nothing in the mod checks the flag. **Fixed:** Removes the unused decision flag and false unlock promise while preserving the existing militarization rewards.

## common/national_focus/PRC_50s_Interim.txt

- [x] `common/national_focus/PRC_50s_Interim.txt:323` (copy-paste) PRC_50s_The_Three_District_Revolution (Xinjiang) bypass checks the Yunnan/Kunming state list copied from PRC_50s_Liberate_Kunming, so it bypasses on unrelated conditions. **Fixed:** Only bypasses the Three District Revolution if China holds its three historical districts, Ili, Tacheng and Altay.
- [x] `common/national_focus/PRC_50s_Interim.txt:763` (copy-paste) PRC_50s_Consolidate_Support_Of_Country sets temp_v/temp_influence but never calls PRC_CCCPC_leaders_influence_update, so they do nothing. **Fixed:** Applies the configured Central Committee leader influence.  
  Fix: `Add `PRC_CCCPC_leaders_influence_update = yes` after line 763.`
- [x] `common/national_focus/PRC_50s_Interim.txt:987` (copy-paste) PRC_50s_Trust_in_Kashgar sets Tibet's popularities to the Xinjiang (SIK) set including islamism/Salafism/radical_shiaism. **Fixed:** Stops the Tibet agreement from replacing Tibet's political composition with the copied Xinjiang distribution.

## common/national_focus/PRC_50s_Shared_Focuses.txt

- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:1390` (var-unset) PRC_class_status_change is called with no temp_class, temp_weight or temp_opinion set, so it does nothing. **Fixed:** Removes the unparameterized class adjustment. The focus still runs the existing suppression-campaign setup.
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:1744` (var-unset) PRC_CCCPC_leaders_influence_update is fed temp_y instead of temp_influence, so the leader influence change is 0 (or a stale value from an earlier call). **Fixed:** Routes all eleven configured changes through the temporary influence input read by the Central Committee update.  
  Fix: `Rename temp_y to temp_influence at all listed lines (values probably need rescaling, since siblings use 0.5-2).`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:1746` (other) PRC_class_status_change is called with temp_class = -2, which is not a valid array index. **Fixed:** Applies the local-official change to the existing lower cadre class instead of a negative array index.
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:4503` (copy-paste) The PLAGF (ground force) focus adds to PLAN_-prefixed variables that no dynamic modifier reads, so it has no effect. **Fixed:** Applies the experience gain and land doctrine reduction to the ground forces modifier.  
  Fix: `Rename to PLAGF_experience_gain_army and PLAGF_land_doctrine_cost_factor.`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:4784` (copy-paste) Artillery attack is added twice and artillery defence not at all; the second line should be the defence factor, as in the sibling focuses. **Fixed:** Awards the artillery attack and defence bonuses once each.  
  Fix: `Line 4784: PLAGF_army_artillery_defence_factor = 0.025`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:4831` (typo) The variable name has a doubled prefix, so the morale malus never reaches the dynamic modifier. **Fixed:** Writes the morale penalty to the existing ground forces modifier variable.  
  Fix: `PLAGF_army_morale_factor = -0.075`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:5483` (typo) Writes temp_x = 0 where temp_v = 0 was meant, so the second influence change goes to the previous leader index again instead of leader 0. **Fixed:** Targets Central Committee leader index zero in the nine influence effects that used the wrong temp variable.  
  Fix: `Replace set_temp_variable = { temp_x = 0 } with set_temp_variable = { temp_v = 0 } at 4040, 4074, 4150, 5483, 6045, 6359, 6584, 7014, 7119.`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:7344` (other) Adapt_to_The_Korean_Battlefield adds to the bare variables equipment_capture_factor and supply_consumption_factor, which no dynamic modifier reads, so the reward does nothing. **Fixed:** Korean battlefield adaptation updates the live ground forces capture and supply modifiers.  
  Fix: `Use PLAGF_equipment_capture_factor and PLAGF_supply_consumption_factor, then force_update_dynamic_modifier = yes.`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:7490` (typo) Uses country_exists = yes inside KOR scope; country_exists expects a tag, so the 'ROK no longer exists' check does not work as intended. **Fixed:** Uses the tag-based trigger to detect whether South Korea is gone.  
  Fix: `NOT = { country_exists = KOR }`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:7639` (typo) Sets temp_v before PRC_50s_gain_money_tt, which reads temp_x, so KOR gets the stale temp_x (5, from the PRC spend) instead of the intended amount. **Fixed:** Passes the intended amount to both Korean reconstruction payments.  
  Fix: `set_temp_variable = { temp_x = 1 } at 7639 and 7725.`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:8076` (dead-end) The 1st FYP focuses unlock decisions that are commented out in common/decisions/PRC_50s.txt (lines 4095, 4138, 4181, 4224), so the promised decisions never exist. **Fixed:** Removes four promises of commented-out decisions. The focuses retain their direct construction rewards.
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:8196` (always-false) The available block requires the flag to be both set and not set, so the focus can never be taken and blocks the 1st FYP finale focuses that require it. **Fixed:** Removes the contradictory positive progress-flag check from the focus's availability gate.  
  Fix: `Delete the has_country_flag block at 8196-8198 (keep the NOT check, like the sibling focuses).`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:8741` (var-unset) Improve_The_Treatment_of_Workers sets the class temp vars but never calls PRC_class_status_change, so the worker class changes are silently dropped. **Fixed:** Updates both senior and other worker classes with the configured worker weight and opinion change.  
  Fix: `Add PRC_class_status_change = yes after line 8743 and after line 8746 (and set temp_opinion for class 12).`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:9243` (copy-paste) Let_The_National_People_s_Congress_Go adds 11450 to the Two Hundred Policy openness variable, when sibling focuses add 5 or 10 and gates check > 20 and > 100. **Fixed:** Uses the established ten-point openness effect instead of the out-of-range value.  
  Fix: `set_temp_variable = { temp_x = 10 }`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:11669` (var-unset) Sets a temp variable named PRC_party_unity, which only shadows the real variable and is never applied. **Fixed:** Applies the party-unity loss via its existing scripted effect rather than shadowing the persistent variable.  
  Fix: `set_temp_variable = { temp_party_unity = -1 } then PRC_CCCPC_party_unity_update = yes`
- [x] `common/national_focus/PRC_50s_Shared_Focuses.txt:12332` (other) PRC_Another_face_of_New_China has two available blocks; the second (empty) one at 12349 overrides the 'fixed' PRC_new_democracy_focus_var check. Same at PRC_G_Young_factions_take_over_government 12557/12583 and the GLF commune focuses 12056/12059 and 12097/12100, where the decision-flag requirement is shadowed. **Fixed:** Merges all four duplicate availability blocks, retaining each gate including the unfinished Young Factions focus's explicit disable.  
  Fix: `Merge each pair into a single available block.`

## common/national_focus/PRC_60s_Shared_Focuses.txt

- [x] `common/national_focus/PRC_60s_Shared_Focuses.txt:1827` (always-true) Zhenbao follow-up focuses (Settle_the_Issue, Escalate_to_Global_Conflict, Issue_a_Ceasefire) check has_war_with = PRC inside PRC's own tree, so the bypass never fires and NOT has_war_with = PRC is always true. **Fixed:** All three border-crisis responses recognize a conflict with the Soviet Union.  
  Fix: `Replace has_war_with = PRC with has_war_with = SOV in the three focuses.`

## common/national_focus/PRC_70s.txt

- [x] `common/national_focus/PRC_70s.txt:396` (var-unset) cpc_bar_e is set from LinBiao_influence while the variable being incremented is Linbiao_influence (different case), so the bar reads an unset variable. **Fixed:** Reads the persistent Lin Biao influence variable consistently in the focus and shared event updates.  
  Fix: `Use one spelling, e.g. set_variable = { cpc_bar_e = Linbiao_influence }.`
- [x] `common/national_focus/PRC_70s.txt:2093` (copy-paste) construction_of_sanmenxia_dam builds its 5-level renewable powerplant in state 620 (Hubei, the Gezhouba state) instead of 607 (North Henan) where its other effect goes. **Fixed:** Builds the Sanmenxia generation capacity in North Henan alongside the dam's other construction.  
  Fix: `Change 620 to 607 on line 2093.`
- [x] `common/national_focus/PRC_70s.txt:2117` (typo) add_resource uses state = random_owned_state, which is not a valid state id, so the rubber is not added. **Fixed:** Adds both rubber deposits through valid owned-state scopes.  
  Fix: `Wrap in random_owned_state = { add_resource = { type = rubber amount = 15 } }.`
- [x] `common/national_focus/PRC_70s.txt:2613` (scope) support_the_afghan_maoist calls release_autonomy on AFG when AFG is a Soviet puppet, but ROOT (PRC) is not AFG's overlord, so it does nothing. **Fixed:** Changes the Afghan subject's autonomy through the Soviet overlord scope.  
  Fix: `Run it as SOV = { release_autonomy = { target = AFG ... } } or use AFG = { set_autonomy ... } from SOV scope.`
- [x] `common/national_focus/PRC_70s.txt:2650` (always-true) send_advisors_to_the_republic_of_afghanistan available blocks only if AFG is both a SOV puppet and at war with SOV, which cannot happen, so it is always true. **Fixed:** The advisory mission requires an existing Afghanistan that is neither a Soviet subject nor at war with the USSR.  
  Fix: `null`
- [x] `common/national_focus/PRC_70s.txt:3090` (copy-paste) import_power_station_equipment builds a fossil powerplant in state 88 (Rzeszowskie, Poland) twice, inside random_owned_state. **Fixed:** Removes the two copied Polish construction effects and keeps the domestic power stations.  
  Fix: `Remove the 88 = {...} lines or replace with a Chinese state id.`
- [x] `common/national_focus/PRC_70s.txt:4169` (scope) prc_70s_national_symposium_on_steel_industry uses random_state with no limit, so factories can be built in any state in the world. **Fixed:** The steel symposium builds only in owned and controlled Chinese territory.  
  Fix: `Use random_owned_controlled_state.`
- [x] `common/national_focus/PRC_70s.txt:4316` (copy-paste) prc_70s_rual_economic_mangement_reform_rejected and _adopted have their effects swapped relative to the industry pair: 'rejected' shows revolutionary_gain_influence_tt but lowers pie_popularity_2 by 6. **Fixed:** Matches both rural policy outcomes and faction tooltips to their equivalent industrial policy choices.  
  Fix: `Swap the add_to_variable values between the two rural reform focuses (and use revolutionary_lose_influence_tt on adopted).`

## common/national_focus/PRC_SOV_50s.txt

- [x] `common/national_focus/PRC_SOV_50s.txt:1957` (always-false) PRC_SOV_Begin_Modernization requires Clamp_Down_on_Anti-Soviet_Retoric, which is exclusive with Mao_Zedong_Returns_to_Power, so the Great Leap Forward branch can never fire. **Fixed:** The modernization focus accepts either political path and reaches the matching existing economic reward.  
  Fix: `null`
- [x] `common/national_focus/PRC_SOV_50s.txt:2260` (scope) PRC_SOV_Tackle_the_Housing_Crisis uses every_state with no limit, adding 2 building slots to every state in the world. **Fixed:** Housing construction adds the slots only to Chinese-owned states.  
  Fix: `Use every_owned_state.`

## common/national_focus/PRC_SOV_60s.txt

- [x] `common/national_focus/PRC_SOV_60s.txt:440` (always-false) Comecon integration loops limit to countries that are both is_subject_of = SOV and tag = SOV, which is impossible, so no country's non_prc_eastern_bloc idea is upgraded. **Fixed:** All seven integration loops upgrade Soviet and Soviet-subject spirits without requiring an impossible simultaneous tag and subject status.  
  Fix: `Wrap the first two conditions in OR = { is_subject_of = SOV tag = SOV }.`
- [x] `common/national_focus/PRC_SOV_60s.txt:3275` (copy-paste) PRC_SOV_Heavily_Support_North_Vietnam gives equipment and opinion to INO (Indonesia) instead of North Vietnam. **Fixed:** Military aid and opinion go to North Vietnam rather than Indonesia.  
  Fix: `Replace INO with VIN.`

## common/national_focus/QAT_1950s.txt

- [x] `common/national_focus/QAT_1950s.txt:437` (copy-paste) QAT_Publically_Back_Nasser changes Bahrain-Egypt opinions instead of Qatar's (copied from the BHR tree). **Fixed:** Applies the diplomatic change between Qatar and Egypt.  
  Fix: `Replace BHR with QAT in both blocks (lines 437 and 445).`
- [x] `common/national_focus/QAT_1950s.txt:466` (copy-paste) QAT_Condemn_The_Treaty lowers Bahrain-Britain opinions instead of Qatar's. **Fixed:** Applies the diplomatic change between Qatar and Britain.  
  Fix: `Replace BHR with QAT in both blocks (lines 466 and 474).`

## common/national_focus/ROC_50s.txt

- [x] `common/national_focus/ROC_50s.txt:351` (always-true) CHI_listen_to_Sun_li_jen checks the flag sun_lijen_arrested, which nothing sets, so the check always passes. **Fixed:** Checks completion of the real Sun Li-jen arrest focus, including in older saves.
- [x] `common/national_focus/ROC_50s.txt:1376` (copy-paste) CHI_the_Korean_War grants volunteer allowance for Singapore (SGP) instead of Korea. **Fixed:** Allows volunteer support for South Korea instead of Singapore.  
  Fix: `Volunteer_Allowance^KOR = 1`
- [x] `common/national_focus/ROC_50s.txt:4127` (typo) add_country_leader_role uses the character id CHI_sun_fo, but the defined character is CHI_Sun_Fo. **Fixed:** Promotes Sun Fo using his defined character token.  
  Fix: `character = CHI_Sun_Fo`
- [x] `common/national_focus/ROC_50s.txt:6349` (other) On the chen_cheng_removed path the light-industry idea only reaches CHI_growing_light_industry2, but CHI_50s_manufacturing_hub_of_the_east swaps out CHI_growing_light_industry3, so the old idea stays alongside CHI_growing_tiger. **Fixed:** The manufacturing hub replaces any preceding light-industry tier with Growing Tiger exactly once.  
  Fix: `Remove all of CHI_growing_light_industry/2/3 before adding CHI_growing_tiger, or make the removed branch reach level 3.`

## common/national_focus/RUS_90s_Yeltsin_1991.txt

- [ ] `common/national_focus/RUS_90s_Yeltsin_1991.txt:136` (dead-end) RUS_Massacre_in_Sukhumi needs the global flag Sukhumi_Massacre, which is never set. RUS_The_Oslo_I_Accord requires that focus AND RUS_War_in_Abkhazia (separate prerequisite blocks), so it can never be taken. **Deferred:** The Oslo Accord now accepts either Abkhazia predecessor. The Sukhumi Massacre focus still needs a producer for its global flag; its only named event is the focus reward itself.  
  Fix: `Set the flag from the relevant Abkhazia event, or merge Oslo's prerequisites into one OR block.`
- [x] `common/national_focus/RUS_90s_Yeltsin_1991.txt:164` (copy-paste) RUS_The_Oslo_I_Accord makes Israel and Palestine like SOV instead of the Russian tag RUS that owns this tree. **Fixed:** Israel and Palestine now direct the Oslo Accord opinion bonuses to the country that completes the focus.  
  Fix: `target = ROOT (or RUS) at lines 164 and 170.`

## common/national_focus/SAF_1950s.txt

- [ ] `common/national_focus/SAF_1950s.txt:309` (other) SAF_Dominate_the_Ore_Market's only reward is the flag Mining_Bonus_Modifier, which nothing checks, so the focus does nothing. **Deferred:** Mining_Bonus_Modifier has no consumer or specified mining bonus. The reward needs a defined gameplay effect.

## common/national_focus/SAF_1960s.txt

- [x] `common/national_focus/SAF_1960s.txt:78` (dead-end) SAF_60s_The_Six_Days_War needs the global flag Six_Days_War, which is never set, so it and its children (Encourage_Israeli_Trade, French_Connection, Military_Cooperation_with_Israel) can never be taken. **Fixed:** Check the Israeli Six Days War start marker already written for both paths and existing saves.  
  Fix: `Set the global flag in the Six Days War start event.`
- [x] `common/national_focus/SAF_1960s.txt:128` (dead-end) SAF_60s_Leaving_the_Commonwealth needs the global flag SAF_Refferendum_Yes, which is never set, so the republic branch is unreachable even with WIP content enabled. **Fixed:** Record the result of the scripted South African referendum so its WIP Commonwealth withdrawal branch can unlock.  
  Fix: `Set the global flag in the referendum's 'yes' outcome event.`
- [x] `common/national_focus/SAF_1960s.txt:1864` (dead-end) SAF_60s_The_Rhodesian_Crisis needs the global flag Rhodesia_UDI_Declared, which is never set. That blocks the whole Rhodesia branch and SAF_60s_The_Alcora_Exercise, which needs Safeguard_Rhodesian_Economic_Investments. **Fixed:** Unlock South Africa’s Rhodesia branch after Rhodesia’s Unilateral Declaration of Independence focus, including existing saves.  
  Fix: `Set the global flag in the Rhodesian UDI event.`
- [x] `common/national_focus/SAF_1960s.txt:1909` (scope) SAF Rhodesia foci set influence_target = THIS.id in SAF's own scope, so SAF gains influence over itself instead of over ZIM. **Fixed:** Direct the four Rhodesia recognition and investment influence rewards to Rhodesia.  
  Fix: `influence_target = ZIM.id at lines 1909, 1935, 1959 and 1992.`

## common/national_focus/SAU_1950s.txt

- [x] `common/national_focus/SAU_1950s.txt:917` (other) SAU_Decrease_Royal_Allowances uses three separate if blocks instead of else_if, so fiscal_collapse_3 cascades through 2 and 1 and is removed entirely in one go. **Fixed:** Lower fiscal collapse by one level when royal allowances are reduced.  
  Fix: `Change the 2nd and 3rd if to else_if.`
- [ ] `common/national_focus/SAU_1950s.txt:1502` (dead-end) SAU_Purchase_American_Weaponry has a hard prerequisite on SAU_Seek_A_Middle_Path, which is mutually exclusive with the Purge and Egyptian paths, making its OR prerequisite (Air_Trainers / Politicize) pointless and locking those paths out of the branch. **Deferred:** Both diplomatic prerequisites are scriptable. The purchase route intentionally requires a US-aligned or middle-path opening in the current layout, and its intended availability on the explicitly rival path needs a design decision.

## common/national_focus/SIA_50s.txt

- [x] `common/national_focus/SIA_50s.txt:1023` (scope) Inside every_country, add_opinion_modifier/reverse_add_opinion_modifier target THIS, which is the iterated country itself, so no opinion toward Siam is created. **Fixed:** Apply the bilateral opinion changes between Siam and its Asian anti-communist partners.  
  Fix: `Use target = ROOT in both.`
- [x] `common/national_focus/SIA_50s.txt:2980` (copy-paste) SIA_Recognize_Kims_regime improves relations with KOR (South Korea) instead of Kim's North Korea (KPA). **Fixed:** Improve relations with North Korea when Siam recognizes Kim's government.  
  Fix: `target = KPA`
- [x] `common/national_focus/SIA_50s.txt:5973` (other) SIA_Reverse_Isan_Genocide appends cultures without clear_array, so culture^0 stays 245 (Thai) and the reversal has no effect, unlike SIA_Tolerate_the_Isan_Culture which clears first. **Fixed:** Restore Isan as the primary culture of the affected states before rebuilding the culture array.  
  Fix: `Add clear_array = culture before the add_to_array lines.`
- [x] `common/national_focus/SIA_50s.txt:6652` (copy-paste) SIA_Found_the_Police_National_Security_Council renames parties to '2nd National Military Council', copied from SIA_Re_Form_the_National_Military_Council. **Fixed:** Rename the ruling party to the Police National Security Council in both supported ideologies.  
  Fix: `Use a Police National Security Council party name.`

## common/national_focus/SIK_50s.txt

- [x] `common/national_focus/SIK_50s.txt:350` (copy-paste) ETR_Denounce_KMT adds the denounce opinion toward CHI but the reverse opinion targets SIK instead of CHI. **Fixed:** Apply reciprocal KMT condemnation between East Turkestan and Nationalist China.  
  Fix: `Change the reverse_add_opinion_modifier target to CHI.`

## common/national_focus/SMK_50s.txt

- [x] `common/national_focus/SMK_50s.txt:38` (typo) Scripted effects increase_welfare_rate / increase_service_policy are wrapped in add_to_variable, so they never run (also lines 106 and 143). **Fixed:** Run the welfare and service spending effects in their three intended rewards and show the existing policy tooltips.  
  Fix: `Replace each block with increase_welfare_rate = yes (resp. increase_service_policy = yes), optionally in custom_effect_tooltip for the tooltip.`

## common/national_focus/SOV_Andropov.txt

- [ ] `common/national_focus/SOV_Andropov.txt:246` (dead-end) SOV_Continue_Normalization_Talks_with_PRC requires flag Normalization_with_PRC that is never set, blocking it and its two children. **Deferred:** Normalization_with_PRC has no producer. Andropov's events contain no matching PRC normalization event, so the intended starting milestone is unspecified.
- [ ] `common/national_focus/SOV_Andropov.txt:368` (dead-end) SOV_Replace_Fedorchuk_with_Chebrikov_as_Head_of_KGB requires flag Murder_on_Zhdanovskaya_happened that is never set; it is also a hard prerequisite of SOV_Deepen_Investigation_in_MVD, so the whole anti-corruption chain below is unreachable. **Deferred:** The murder flag has no producer. The only similarly named content belongs to the alternate Brezhnev-survival tree, which cannot establish the intended trigger for Andropov's branch.
- [x] `common/national_focus/SOV_Andropov.txt:845` (dead-end) SOV_Acceleration_of_Scientific_and_Technical_Progress requires flags Adopted_Decrees_No_744/745 that nothing sets, so it is never available and blocks SOV_Send_Romanov_to_Hungary, SOV_Send_Gorbachev_to_Hungary and SOV_Address_Andropov_Failing_Health. **Fixed:** Record both decrees at the end of their decisions and check their matching flags in Andropov’s Scientific and Technical Progress focus.  
  Fix: `Have SOV_Decree_No_744 remove_effect set a flag (e.g. set_country_flag = Decree_No_744) and check has_country_flag = Decree_No_744 / Decree_No_745 here.`
- [ ] `common/national_focus/SOV_Andropov.txt:1018` (dead-end) SOV_Address_Andropov_Failing_Health requires flag Andropov_Failing_Health that is never set, so it can never be taken. **Deferred:** The focus already starts the falling-health event. No preceding event or scripted timing defines when the unsupplied health flag should be set.

## common/national_focus/SOV_Beria_Malenkov.txt

- [ ] `common/national_focus/SOV_Beria_Malenkov.txt:1167` (copy-paste) BERMAL_Encourage_Synthetic_Fabric_Innovations builds in state 232 twice; the second block was presumably meant for another state. **Deferred:** The duplicate target is confirmed. The focus and localisation do not specify another state, and removing the second block would change its construction reward.
- [x] `common/national_focus/SOV_Beria_Malenkov.txt:2914` (scope) BERMAL_Transform_Reparations_Into_FDI uses FROM inside a focus completion_reward, where FROM is not a valid country; the first reparations block never fires (the HUN/DDR siblings use explicit tags, likely ROM was meant). **Fixed:** Apply the Galați reparations and investment branch to Romania, recognizing current and legacy reparations.  
  Fix: `Replace FROM with the intended tag (likely ROM) and the matching reparations idea.`
- [x] `common/national_focus/SOV_Beria_Malenkov.txt:3017` (always-false) every_country limit requires tag = FRA AND tag = ITA at once, so it never matches and global.EU_acceptance_factor is never increased. **Fixed:** Apply the Mediterranean port acceptance bonus for France or Italy.  
  Fix: `Wrap the tags in OR = { tag = FRA tag = ITA }.`

## common/national_focus/SOV_Brezhnev.txt

- [ ] `common/national_focus/SOV_Brezhnev.txt:1040` (other) Follow_the_KGBs_Lead adds idea Vladimir_Semichastny, which is not defined anywhere, so the focus reward does nothing. **Deferred:** No active idea or character role named Vladimir_Semichastny was defined. This branch needs a defined advisor or replacement reward.
- [ ] `common/national_focus/SOV_Brezhnev.txt:1276` (other) Let_Schleolokov_Handle_Repression adds idea Nikolai_Shchelokov, which is not defined anywhere, so the focus reward does nothing. **Deferred:** No active idea or character role named Nikolai_Shchelokov was defined. This branch needs a defined advisor or replacement reward.
- [x] `common/national_focus/SOV_Brezhnev.txt:2236` (other) Integrate_Illegal_Traders_into_the_Party uses a chain of independent `if` blocks to step black_market up one level, so a country at black_market1 cascades 1->2->3->4->5 in one completion. **Fixed:** Advance the black-market spirit by one tier without cascading into later rewards.  
  Fix: `Change the `if` at lines 2242, 2248 and 2254 to `else_if`.`
- [x] `common/national_focus/SOV_Brezhnev.txt:2286` (copy-paste) Use_the_Black_Market_as_a_Security_Valve has the same `if`-chain cascade, jumping black_market1 straight to black_market5. **Fixed:** Advance the black-market spirit by one tier without cascading into later rewards.  
  Fix: `Change the `if` at lines 2292, 2298 and 2304 to `else_if`.`

## common/national_focus/SOV_Kaganovich.txt

- [x] `common/national_focus/SOV_Kaganovich.txt:853` (var-unset) Strengthen_High_Level_Party_Disciplines lowers variable sov_corruption, which nothing in the mod reads, so the anti-corruption reward has no effect. **Fixed:** Apply the anti-corruption focus reward through the active corruption system and refresh its spirit.  
  Fix: `Replace with `set_temp_variable = { corruption_change_temp = -0.1 } cwic_change_corruption = yes corruption_idea_calc = yes` (scale to intent).`

## common/national_focus/SOV_Khruschev.txt

- [x] `common/national_focus/SOV_Khruschev.txt:105` (cancel-out) Replace Molotov as Foreign Minister adds liberalism +0.05 and then liberalism -0.05, so the net effect is zero; the second block was meant to lower stalinism (its tooltip is stalinism_influence_tt). **Fixed:** Reduce Stalinist influence by five points, as the focus tooltip promises.  
  Fix: `Line 105: `liberalism = -0.05` -> `stalinism = -0.05`.`
- [x] `common/national_focus/SOV_Khruschev.txt:140` (copy-paste) Cancel Criminal Registration lowers liberalism although its tooltip (and the tree's de-Stalinisation theme) say it lowers stalinism. **Fixed:** Reduce Stalinist influence by five points, as the focus tooltip promises.  
  Fix: ``liberalism = -0.05` -> `stalinism = -0.05`.`
- [x] `common/national_focus/SOV_Khruschev.txt:974` (other) Seventh Five Year Plan calls modify_timed_idea on five_year_plan, but this tree's Sixth plan starts the plan with the SOV_sotu flag system (SOV_sotu_add_five_year_plan, line 156) and never adds a five_year_plan timed idea, so the reward does nothing. **Fixed:** Start the seventh plan through the existing State of the Union plan system and schedule its expiration.  
  Fix: `Replace with `SOV_sotu_add_five_year_plan = yes`, `set_variable = { SOV_sotu_end_five_year_plan = global.num_days }`, `add_to_variable = { SOV_sotu_end_five_year_plan = 1825 }`, `country_event = { id = SOV_sotu.14 days = 1825 }`.`

## common/national_focus/SOV_Mid_Foriegn_Policy.txt

- [x] `common/national_focus/SOV_Mid_Foriegn_Policy.txt:83` (copy-paste) Fund Mengistu's Regime gives its rewards to Somalia (SOM) instead of Ethiopia (ETH); it was copied from the Somalia focus above it. **Fixed:** Fund Mengistu’s government in Ethiopia, including the capital building slots.  
  Fix: `Line 83: `SOM = {` -> `ETH = {`.`

## common/national_focus/SOV_Stalin_Lives.txt

- [x] `common/national_focus/SOV_Stalin_Lives.txt:17` (always-false) Root shared focus checks country flags stalin_dead and StalinLive, neither of which is ever set as a country flag, so the entire Stalin-Lives shared tree is unreachable. **Fixed:** Use the succession event’s global flag and the existing Stalin path selector for the root focus.  
  Fix: `Use has_global_flag = stalin_dead (or NOT if Stalin should be alive) and replace StalinLive with the actual path flag, e.g. rely on allow_branch SOV_Stalin_Path.`
- [x] `common/national_focus/SOV_Stalin_Lives.txt:870` (cancel-out) SOV_Deport_Chechens_to_Tajikistan accumulates the Chechen population from states 265/404 into SOV.rel_transfer/pop_transfer_total, then immediately resets both to 0 before adding them to state 804, so the deported population just vanishes. **Fixed:** Clear transfer totals before collecting the population from the source states, so the destination receives the full scripted transfer.  
  Fix: `Move the two set_variable = 0 resets before the 265/404 blocks.`
- [x] `common/national_focus/SOV_Stalin_Lives.txt:1257` (always-false) every_owned_state limit requires region = 136 AND region = 251 simultaneously, which no state satisfies, so the Ukrainian transfer does nothing. **Fixed:** Allow the Ukrainian transfer to select states from either eligible Central Asian region.  
  Fix: `Wrap the region checks in OR = { region = 136 region = 251 }.`

## common/national_focus/SOV_Troika.txt

- [x] `common/national_focus/SOV_Troika.txt:14` (always-false) Troika root focus requires country flag StalinDie, which is never set anywhere, so the Troika shared tree can never be started. **Fixed:** Use the established global succession flag and the Troika path’s existing branch gate.  
  Fix: `Remove has_country_flag = StalinDie (allow_branch already gates on SOV_Troika_Path) or set the flag where the Troika path is chosen.`

## common/national_focus/SOV_Ustinov.txt

- [x] `common/national_focus/SOV_Ustinov.txt:1158` (copy-paste) SOV_doublepurpose_computer_production grants the Computerized Logistics Monitoring idea, which is the reward of its child focus SOV_computerized_logistics_monitoring (line 1220), so the child re-adds an idea already held. **Fixed:** Grant logistics monitoring at its dedicated child focus and leave the parent’s electronics and cybernetics bonuses intact.
- [x] `common/national_focus/SOV_Ustinov.txt:1839` (other) Five-year-plan evaluation uses exact equality on Networks_Completed (=9, =6), so completing 7 or 8 networks (or more than 9) yields SOV_UST_Failure. **Fixed:** Use minimum network totals for both Eighth Plan evaluation tiers.  
  Fix: `Use check_variable = { Networks_Completed > 8 } and check_variable = { Networks_Completed > 5 }.`
- [x] `common/national_focus/SOV_Ustinov.txt:2655` (always-false) SOV_study_western_consumer_oriented_personal_computer_products requires foci from both mutually exclusive EGSVT branches, so it and SOV_begins_experimental_applications_of_neural_networks_in_planning / SOV_analyse_the_ninth_five_year_plan can never be taken. **Fixed:** Allow the western consumer computer study after either mutually exclusive EGSVT predecessor.  
  Fix: `Merge into one OR prerequisite: prerequisite = { focus = SOV_redirect_logistics_ressources_toward_army_benefits focus = SOV_first_soviet_general_purpose_home_automation_networks }.`

## common/national_focus/SOV_WW3_1950s.txt

- [x] `common/national_focus/SOV_WW3_1950s.txt:56` (scope) send_equipment uses target = FROM inside a focus completion_reward, where FROM is undefined; each faction member is told to send equipment to nothing. **Fixed:** Send the support equipment from Soviet faction members to the country completing Wartime Diplomacy.  
  Fix: `If SOV should send aid: replace with every_country { limit {...} PREV = { send_equipment = { ... target = PREV } } } or use target = ROOT-reversed equivalent so SOV sends to THIS.`
- [ ] `common/national_focus/SOV_WW3_1950s.txt:343` (always-false) SOVw_Launch_the_Korean_Offensive requires country flag DPRK_Letter_Join_War, which is never set anywhere, so the focus is never available. **Deferred:** The candidate’s DPRK letter flag has no producer and no matching WW3 Korean letter event is defined. The intended condition for Soviet intervention must be supplied.  
  Fix: `Set the flag in the KPA letter event option, or remove the check.`
- [x] `common/national_focus/SOV_WW3_1950s.txt:623` (always-false) SOVw_Force_Western_Communist_Parties_to_Revolt requires LUX_Capped, which is never set (BEL_Capped/HOL_Capped are set in WW3_Europe_Scripted_Effects), blocking this focus and the chain down to SOVw_The_Union_Marches_West. **Fixed:** Record Luxembourg’s Soviet capitulation and accept the equivalent Soviet subject state for existing saves.  
  Fix: `Set LUX_Capped on SOV in the Luxembourg capitulation effect, or drop the LUX check.`
- [x] `common/national_focus/SOV_WW3_1950s.txt:649` (always-false) else_if branch requires HOL/BEL/LUX in faction plus FRA, but the preceding if already fires whenever HOL/BEL/LUX are in faction, so the FRA branch (event .9 to France, larger exhaustion reduction) is unreachable. **Fixed:** Evaluate the France-inclusive revolt first so its event and larger exhaustion relief can run.  
  Fix: `Swap the order so the FRA-inclusive condition is checked first.`

## common/national_focus/SWE_50s.txt

- [x] `common/national_focus/SWE_50s.txt:724` (other) add_ideas = nordic_union (also has_idea/add_ideas at 1397/1400) references an idea that is not defined anywhere in the mod, so the reward silently does nothing. **Already fixed:** The shared nordic_union spirit is defined by the Nordic path fix under candidate 239, so Sweden’s existing reward and follow-up checks now resolve.  
  Fix: `Define nordic_union in common/ideas or point to the existing intended idea.`
- [ ] `common/national_focus/SWE_50s.txt:920` (copy-paste) SWE_Subsidize_Vocational_Schools adds more_escuelas, but its prerequisite chain (Combat_Communist_Influence <- Increase_Child_Care_Funding, line 801) already granted that same idea, so the reward is a no-op. **Deferred:** The childcare and vocational paths grant the same education spirit. No upgraded vocational spirit or alternative reward is defined.

## common/national_focus/SWK_RAJ_50s.txt

- [x] `common/national_focus/SWK_RAJ_50s.txt:58` (copy-paste) Influence change sets influence_target to the influencer (ENG.id; NBO.id at line 82) instead of SWK, so Britain/Borneo Company gains influence over itself rather than over Sarawak. **Fixed:** Send influence from each lender to Sarawak when it takes a British or North Borneo Company loan.  
  Fix: `Use influence_target = THIS.id at lines 58 and 82.`
- [x] `common/national_focus/SWK_RAJ_50s.txt:2146` (other) SWK_Send_DaiHan_Expeditionary_Force wraps its whole reward in effect_tooltip, so the volunteer rule, experience, command power and stability change are only displayed, never applied. **Fixed:** Apply the Dai Han expeditionary force’s volunteer rule and resource changes when completed.  
  Fix: `Remove the effect_tooltip wrapper (as in SWK_VIE_Send_Expeditionary_Forces).`

## common/national_focus/Saudi_60s.txt

- [x] `common/national_focus/Saudi_60s.txt:410` (other) SAU_combat_desertification adds idea SAU_desertification which is not defined anywhere in common/ideas, so the focus has no effect. **Fixed:** Grant Saudi Arabia’s existing anti-desertification national spirit.  
  Fix: `Define SAU_desertification in common/ideas/saudi_arabia.txt or point to an existing idea.`
- [x] `common/national_focus/Saudi_60s.txt:475` (copy-paste) KUW gets SAU_KUW_trade, whose targeted_modifier targets KUW itself; KUW should get SAU_KUW_SAU, which targets SAU (see the Jordan pattern at line 2442). **Fixed:** Give Kuwait the Saudi-targeted trading spirit when the railway link opens.  
  Fix: `Line 475: add_ideas = SAU_KUW_SAU`
- [x] `common/national_focus/Saudi_60s.txt:2332` (typo) modify_building_resources uses resource = steel_factory, which is a building, not a resource, so the effect is invalid. **Fixed:** Use the defined steel resource for the generator investment’s refinery effect.  
  Fix: `Use a real resource key (e.g. resource = steel) or remove the block.`

## common/national_focus/Shared_MLA_MQJ.txt

- [x] `common/national_focus/Shared_MLA_MQJ.txt:352` (other) MLA_The_Cambodian_Civil_War has a second empty available = { } that overrides the real available block (KMP exists + money > 25), removing the requirement. **Fixed:** Keep the Cambodian intervention’s substantive availability requirements in a single block.  
  Fix: `Delete the empty available = { } at line 352.`
- [x] `common/national_focus/Shared_MLA_MQJ.txt:1527` (copy-paste) MLA_Send_Portable_Anti-Aircraft_Equipment gives MLA +100 AA guns and sends LAO 100, in the North Vietnam branch; every sibling transfer subtracts from MLA and the branch targets VIN. **Fixed:** Send 100 anti-aircraft guns from Malaya to North Vietnam.  
  Fix: `amount = -100 for MLA and change LAO = { to VIN = {.`

## common/national_focus/Shared_PRC_Military.txt

- [x] `common/national_focus/Shared_PRC_Military.txt:680` (always-false) PRC_Oppose_the_Imperialist_Oppression reuses the naval_effort_built dockyard block; the flag was already set by PRC_Establish_the_Peoples_Liberation_Navy, so its 2nd and 3rd branches (NOT has_country_flag = naval_effort_built) never fire and no dockyards are built when PRC already has a dockyard. **Fixed:** Reset the earlier naval focus’s build marker before choosing the dockyard site.  
  Fix: `Add clr_country_flag = naval_effort_built at the start (or end) of each focus's completion_reward, or use if/else_if chaining instead of the flag.`

## common/national_focus/Simba_60s.txt

- [x] `common/national_focus/Simba_60s.txt:989` (copy-paste) SIM_Solidfy_Soviet_Relations adds opinion with PRC (China) instead of the Soviet Union, duplicating SIM_Solidfy_Relations_with_Mao. **Fixed:** Improve bilateral relations with the Soviet Union in the Soviet diplomacy focus.  
  Fix: `Replace PRC with the Soviet tag (SOV, or CUM as used for Soviet producer elsewhere in this file) at lines 989 and 993.`

## common/national_focus/Sov_Five_Year_Plan_Nine.txt

- [x] `common/national_focus/Sov_Five_Year_Plan_Nine.txt:615` (copy-paste) SOV_ECON_Use_the_Gossplan_Funds_for_Reform adds +200 money while showing the minus-200 tooltip, so either sign or tooltip is wrong. **Fixed:** Spend 200 billion from the funds as the reform tooltip promises.  
  Fix: `money_change_temp = -200 (or use a plus-200 tooltip if the gain is intended).`

## common/national_focus/TIB_1950s.txt

- [x] `common/national_focus/TIB_1950s.txt:2325` (copy-paste) TIB_Preserve_Tibetan_Traditions adds the trait to a non-existent character 'Conservative_Lama' and grants Reformist_Lama instead of Conservative_Lama. **Fixed:** Give Tenzin Gyatso the Conservative Lama trait when he preserves Tibetan traditions.  
  Fix: `character = TIB_Tenzin_Gyatso / trait = Conservative_Lama`
- [x] `common/national_focus/TIB_1950s.txt:3361` (always-false) Nepal/India/Bhutan follow-up focuses require *_Diplo_Yes flags that are never set anywhere, so six focuses can never be taken. **Fixed:** Set Tibet’s diplomatic acceptance flags when the Nepalese, Indian and Bhutanese acceptance events resolve.  
  Fix: `In the accept events TIB_NEP.2 / TIB_RAJ.2 / TIB_BHU.2 (fired to TIB), add set_country_flag = Nepal_Diplo_Yes / India_Diplo_Yes / Bhutan_Diplo_Yes respectively.`
- [x] `common/national_focus/TIB_1950s.txt:3554` (dead-end) TIB_Indian_Cultural_Exchange fires country_event TIB_RAJ.4, which is not defined (Tibet_Events.txt defines RAJ.1-3 and 5-10). **Fixed:** Remove the undefined Tibetan-side cultural exchange event. India’s existing cultural-exchange event and the focus’s stability reward still run.
- [x] `common/national_focus/TIB_1950s.txt:4804` (other) Treaty-chance logic is inverted: a higher Tibet_Treaty_Chance makes TIB_Failed_Negotiations more likely, so 'Keep the Negotiations Going' (+0.25) raises failure odds and 'Stall' (-0.1) lowers them. **Fixed:** Make both treaty decisions reach compromise when their negotiated chance beats the random roll.  
  Fix: `Swap the branches in both foci: if chance > random -> complete TIB_Compromise_Reached, else TIB_Failed_Negotiations.`

## common/national_focus/UAR_60s.txt

- [x] `common/national_focus/UAR_60s.txt:2043` (copy-paste) UAR_Nasserism_Triumphant applies the SAU popularity/influence block twice (2003 and 2043), likely meant for a different Arab country. **Fixed:** Remove the identical second Saudi Arabia reward, so Saudi popularity and influence change once.

## common/national_focus/UK_50.txt

- [ ] `common/national_focus/UK_50.txt:3426` (dead-end) UK50_Inaugurate_Premium_Bonds promises to unlock Premium Bonds but the flag Premium_Bonds is never checked anywhere, so the focus does nothing. **Deferred:** The focus has no Premium Bonds consumer. Its description mentions 100 billion per year but the mechanics of the lottery, borrowing and repayment are unspecified.
- [x] `common/national_focus/UK_50.txt:4205` (copy-paste) UK50_Foudn_Bagdad_Pact gives CENTO_member to ENG twice and never to Iraq, a founding member of the Baghdad Pact. **Fixed:** Give Iraq the Baghdad Pact membership spirit while Britain retains its own reward.  
  Fix: `Replace the ENG = { add_ideas = CENTO_member } block with IRQ = { add_ideas = CENTO_member }.`

## common/national_focus/USA_1950s_WW3.txt

- [x] `common/national_focus/USA_1950s_WW3.txt:1079` (other) Round Up Suspected Soviet Agents is meant to reduce Soviet spy network strength in the USA, but it adds +0.75 instead. **Fixed:** Reduce the Soviet espionage network in the US and keep the existing minimum clamp.  
  Fix: `SOV.network_strength^USA = -0.75`
- [x] `common/national_focus/USA_1950s_WW3.txt:1349` (copy-paste) Compel Franco fires USAww.7, the same news event fired by Withdraw from Korea (line 1323), instead of an event in its own chain. **Fixed:** Remove the unrelated Korean withdrawal announcement from Compel Franco and retain Spain’s existing event call.

## common/national_focus/USA_1980_Term_FP.txt

- [x] `common/national_focus/USA_1980_Term_FP.txt:141` (other) Bear Spares Program and Share Intelligence Reports (line 166) set the influence temp variables but never call change_influence_percentage, so they give no influence. **Fixed:** Apply each Iraq influence change after setting its variables.  
  Fix: `Add change_influence_percentage = yes after line 143 and after line 168`
- [x] `common/national_focus/USA_1980_Term_FP.txt:1123` (copy-paste) Support Israeli UN Arms Sanctions gives the USA a large opinion increase toward Israel and +10 influence there, while Israel's opinion of the USA gets a large decrease. The signs contradict each other. **Fixed:** Make the arms sanctions worsen US–Israeli relations and reduce US influence in Israel.
- [x] `common/national_focus/USA_1980_Term_FP.txt:1730` (copy-paste) Stick to Diplomatic and Propaganda Support fires USA_SOL_CRACKDOWN.3 as a country event. That id is the news event of the mutually exclusive Announce Sanctions on Poland (line 1703). **Fixed:** Show the diplomatic-support country event in the non-sanctions response.
- [x] `common/national_focus/USA_1980_Term_FP.txt:1755` (copy-paste) Ramp Up Aid for El Salvador sends the financing idea and weapons to CHI (Taiwan) instead of ELS. **Fixed:** Send El Salvador the promised financing and equipment.  
  Fix: `CHI = { -> ELS = {`
- [x] `common/national_focus/USA_1980_Term_FP.txt:2619` (copy-paste) The Grenada rescue outcomes have their domestic-support effects swapped: Mission Succeeds gives a major decrease and Mission Failure (line 2758) gives a major increase. **Fixed:** Raise domestic support on Grenada rescue success and lower it on failure.  
  Fix: `Swap the two effects`
- [x] `common/national_focus/USA_1980_Term_FP.txt:2924` (scope) A State Visit to Beijing gives the PRC an opinion modifier toward itself instead of toward the USA. **Fixed:** Give China the opinion bonus toward the country undertaking the Beijing visit.  
  Fix: `target = USA inside the PRC scope`
- [x] `common/national_focus/USA_1980_Term_FP.txt:4146` (always-false) The Fate of Grenada checks country flag Grenada_Mission_Succeeds, which nothing in the mod sets, so the success event Grenada_Rescue.5 can never fire. **Fixed:** Select Grenada’s outcome event from the completed mission-resolution focus.  
  Fix: `has_completed_focus = USA_FP80_Mission_Suceeds`

## common/national_focus/USA_1984_Term_FP.txt

- [x] `common/national_focus/USA_1984_Term_FP.txt:19` (other) Push for Democratic Reforms has no prerequisite, so it can be taken from the start of the tree. Its siblings Cut Off Pinochet and Continue Uncompromising Support both require USA_FP84_Pinochets_Regime. **Fixed:** Require Pinochet’s regime focus before choosing democratic reforms.  
  Fix: `Add prerequisite = { focus = USA_FP84_Pinochets_Regime }`
- [x] `common/national_focus/USA_1984_Term_FP.txt:783` (copy-paste) Establish Relations with the PLO gives the USA a small opinion increase toward Israel while Israel's opinion of the USA decreases. The sign is likely copied from the Ignore branch. **Fixed:** Make relations with Israel decline in both directions after US recognition of the PLO.  
  Fix: `modifier = small_decrease`
- [x] `common/national_focus/USA_1984_Term_FP.txt:1795` (other) Cut Off Pinochet and Continue Uncompromising Support are not mutually exclusive with each other, so both opposing choices can be taken. **Fixed:** Make ending and unconditionally continuing US support for Pinochet mutually exclusive.  
  Fix: `Add each to the other's mutually_exclusive block`
- [x] `common/national_focus/USA_1984_Term_FP.txt:4067` (scope) A Coalition of the Willing fires the Libya event and the news event inside every_country, so each coalition member triggers them again. **Fixed:** Notify coalition partners individually and notify Libya and issue the coalition news only once, when at least one partner participates.  
  Fix: `Move the LBA = {...} and news_event lines outside the every_country block`
- [ ] `common/national_focus/USA_1984_Term_FP.txt:4180` (copy-paste) Launch an Intervention fires news_event Mobutu84.21, which is the DOC country event used by Hide Our Involvement (line 3229). **Deferred:** Mobutu84.21 is a country event for the covert-involvement branch. The overt intervention already fires Mobutu84.19 and .20, and no matching news event has been defined.

## common/national_focus/USA_1988_Term_FP.txt

- [x] `common/national_focus/USA_1988_Term_FP.txt:13` (other) Seek a Peaceful Resolution has no prerequisite, so it can be taken from the start of the tree. Its siblings Support Israeli Actions and Decry Israeli Oppression both require The First Intifadah. **Fixed:** Require the First Intifadah before selecting the peaceful response.  
  Fix: `Add prerequisite = { focus = USA_FP88_The_First_Intifadah }`
- [x] `common/national_focus/USA_1988_Term_FP.txt:655` (copy-paste) Decry Israeli Oppression applies a USA opinion increase toward ISR (instead of PAL) and then a decrease toward ISR in the same block. **Fixed:** Give the positive opinion reward to Palestine when the USA decries Israeli oppression.  
  Fix: `line 655: target = PAL`
- [x] `common/national_focus/USA_1988_Term_FP.txt:718` (copy-paste) Call for a Free Palestine has the same mistake: it gives a large opinion increase toward ISR instead of PAL, cancelling the large decrease just before it. **Fixed:** Give the positive opinion reward to Palestine when the USA calls for a Free Palestine.  
  Fix: `line 718: target = PAL`
- [x] `common/national_focus/USA_1988_Term_FP.txt:849` (scope) Sanction Israel removes the American_Financing ideas from the USA (ROOT) instead of from Israel. **Fixed:** Remove current and expanded American financing from Israel when sanctions are imposed.  
  Fix: `Move both remove_ideas lines inside ISR = { }`
- [x] `common/national_focus/USA_1988_Term_FP.txt:1229` (copy-paste) Rally International Support, Recognize the Secessionist Republics (line 1293) and Recognize Croatia (line 1427) set the YUG and CRO influence temp variables but overwrite them before the single change_influence_percentage call, so only SLO is applied. **Fixed:** Apply the Yugoslav and Croatian influence changes before the Slovenian one overwrites their targets.  
  Fix: `Add change_influence_percentage = yes after the YUG and CRO blocks in all three focuses`

## common/national_focus/USA_1990s_Shared.txt

- [x] `common/national_focus/USA_1990s_Shared.txt:588` (other) Peacekeeping Readiness adds USA90_peacekeeping_force, which Smaller Expeditionary Force (line 533) has already added on that path, so the reward does nothing there. **Refuted:** Peacekeeping Readiness already grants 75 political power even when the earlier focus has already enabled the peacekeeping spirit.

## common/national_focus/USA_60s_Diplomatic.txt

- [x] `common/national_focus/USA_60s_Diplomatic.txt:1354` (copy-paste) Deploy Advisors to the Alcora Exercise gives american_advisors to SAF twice and never to Rhodesia (ZIM). **Fixed:** Send advisors to Rhodesia as well as South Africa and Portugal during the Alcora exercise.  
  Fix: `Change the second `SAF = {` (line 1354) to `ZIM = {`.`

## common/national_focus/USA_70s_Diplomacy.txt

- [ ] `common/national_focus/USA_70s_Diplomacy.txt:1588` (always-false) SOV joining the Iranian War is gated on global flag soviet_intervention_iran, which is never set anywhere. **Deferred:** No event or focus produces the Iranian intervention flag. The Soviet decision to enter a US-led war needs a defined diplomatic condition.

## common/national_focus/USA_80s_CIA.txt

- [x] `common/national_focus/USA_80s_CIA.txt:224` (always-false) USA80_The_Boland_Amendment requires country flag Boland_Amendment, which is never set (only cleared in US_HOUSE.txt), blocking the whole Boland/Iran-Contra sub-branch. **Fixed:** Enact and record the Boland Amendment when its own focus completes, allowing its existing repeal sequence.
- [x] `common/national_focus/USA_80s_CIA.txt:651` (copy-paste) After the SIA block USA adds opinion toward VIN instead of SIA, so VIN gets the modifier twice and SIA never does. **Fixed:** Improve US opinion of Siam in the Siamese aid block.  
  Fix: `Change `target = VIN` on line 652 to `target = SIA`.`
- [x] `common/national_focus/USA_80s_CIA.txt:1419` (copy-paste) else_if branches re-check Back_Hekmatyar (already covered by the preceding if), so the AGN/Massoud equipment branch can never fire. **Fixed:** Send the Afghanistan arms transfer to Massoud’s side when his branch is selected.  
  Fix: `In each else_if limit (lines 1419, 1479, 1538, 1630, 1859, 1923) use has_completed_focus = USA80_Back_Massoud.`
- [x] `common/national_focus/USA_80s_CIA.txt:2305` (always-false) USA80_Execute_the_Operation requires flag Operation_Prep_Work_Completed, which is never set, dead-ending the Iraqi coup chain. **Fixed:** Use the existing Operational Security Maintained prerequisite to gate the Iraqi operation once preparation succeeds.
- [x] `common/national_focus/USA_80s_CIA.txt:2791` (dead-end) Provide Air Support fires undefined news event CIA_KUR80.20. **Fixed:** Remove the undefined air-support news announcement while retaining the scripted Iraqi and Kurdish country events.
- [ ] `common/national_focus/USA_80s_CIA.txt:2890` (dead-end) activate_mission references undefined decisions USA80s_Regime_Change_Syria, US_Intervention_in_Somalia (5737) and USA_Operation_Cabindan_Freedom (7973). **Deferred:** None of the three intervention missions is defined. Their objectives, success and failure resolution are unspecified, so removing activations would leave the outcome paths unfinished.
- [x] `common/national_focus/USA_80s_CIA.txt:3081` (typo) Damascus Holds fires CIA_KUR.29, a namespace that doesn't exist (siblings use CIA_KUR80). **Fixed:** Trigger the existing Damascus Holds country event in the correct namespace.
- [x] `common/national_focus/USA_80s_CIA.txt:3329` (typo) Influence target uses nonexistent tag IRK; the equipment in the same focus goes to IRQ. **Fixed:** Apply the southern insurgency influence changes to the existing Iraqi tag.  
  Fix: `Change IRK.id to IRQ.id (or the intended southern-rebel tag).`
- [ ] `common/national_focus/USA_80s_CIA.txt:7869` (dead-end) The Reconstruction Question and The Reconstruction of Angola fire undefined event CIA_ANG.38. **Deferred:** Neither reconstruction focus has a matching CIA_ANG.38 event. The main effects or replacement event for these outcomes are unspecified.
- [x] `common/national_focus/USA_80s_CIA.txt:7974` (other) Operation Cabindan Freedom has an empty declare_war_on block, so no war is declared. **Fixed:** Declare the operation’s intended war on the Angolan MPLA government.  
  Fix: `declare_war_on = { target = ANG type = annex_everything } (or the intended target).`
- [x] `common/national_focus/USA_80s_CIA.txt:8881` (typo) Tajik opposition target TJK is not a defined tag, so influence, event and equipment do nothing. **Fixed:** Send the Tajik opposition event, influence and equipment to the valid TAJ tag.
- [x] `common/national_focus/USA_80s_CIA.txt:9155` (copy-paste) Undermine Russian Influence in Azerbaijan gives influence to and fires event on ARM (Armenia) instead of AZR, copied from the Armenia sibling. **Fixed:** Target Azerbaijan with its own influence and event effects.  
  Fix: `Use AZR.id and AZR = { ... } on lines 9156 and 9158.`

## common/national_focus/USA_Agnew_1976.txt

- [x] `common/national_focus/USA_Agnew_1976.txt:115` (typo) Idea timer variables use token Law_and_Order but the idea added is law_and_order, so the timed-idea display variables never match the idea. **Fixed:** Track the timer of the enacted law_and_order spirit under its actual token.  
  Fix: `Use @token:law_and_order on lines 115 and 116.`

## common/national_focus/USA_Agnew_1980.txt

- [x] `common/national_focus/USA_Agnew_1980.txt:55` (other) Stabilize Oil Prices adds 50 stability (5000%) - stability is a 0-1 fraction everywhere else in these trees. **Fixed:** Express the Stabilize Oil Prices reward as 50 percentage points on the game’s fractional stability scale.  
  Fix: `Use `add_stability = 0.05`.`

## common/national_focus/USA_Askew_1984_First_Term.txt

- [x] `common/national_focus/USA_Askew_1984_First_Term.txt:158` (copy-paste) Bradley-Gephardt Tax Reform focus shows the Worker Displacement Relief Act tooltip. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `Change tooltip to `Bradley_Gephardt_Tax_Reform_Act_Vote_TT` (both files).`

## common/national_focus/USA_Askew_1988_First_Term.txt

- [x] `common/national_focus/USA_Askew_1988_First_Term.txt:230` (typo) Lift the Nuclear Freeze uses remove_ideas on Nuclear_Freeze, which is a country flag (not an idea), so the freeze is never lifted. **Fixed:** Clear the existing US nuclear freeze flag when the focus lifts it.  
  Fix: `Replace with `clr_country_flag = Nuclear_Freeze`.`

## common/national_focus/USA_Brown_1980_First_Term.txt

- [ ] `common/national_focus/USA_Brown_1980_First_Term.txt:283` (dead-end) Propose Second Constitutional Convention activates a mission that is not defined anywhere. **Deferred:** The constitutional convention mission referenced here has no definition. Its requirements and outcome logic need to be designed together with the second-term focus.

## common/national_focus/USA_Brown_1984_Second_Term.txt

- [ ] `common/national_focus/USA_Brown_1984_Second_Term.txt:263` (always-false) Second Constitutional Convention always takes the failure branch: the success flag is never set and the referenced mission does not exist. **Deferred:** The constitutional convention campaign mission and its success producer are missing. The successful convention branch needs a defined campaign outcome.

## common/national_focus/USA_CIA_50s.txt

- [x] `common/national_focus/USA_CIA_50s.txt:291` (dead-end) Exposure branch of Discreet Civilian Bombing never completes USA_50s_Exposed (available = always = no), so Exposed/Back_Away are unreachable. **Fixed:** Complete the exposed outcome when the CIA bombing campaign is discovered.  
  Fix: `Add `complete_national_focus = USA_50s_Exposed` inside the else block at line 291.`
- [x] `common/national_focus/USA_CIA_50s.txt:1780` (copy-paste) Invade Guatemala sets PBSUCCESS_Invasion_Outcome on EGY instead of GUA, so the war-end handler never fires. **Fixed:** Set the invasion-resolution flag on Guatemala so the existing capitulation handler can find it.  
  Fix: `Change `EGY = {` to `GUA = {` at line 1779.`
- [x] `common/national_focus/USA_CIA_50s.txt:2790` (dead-end) Invade Egypt fires news_event FF.10 which does not exist. **Fixed:** Remove the undefined Egyptian invasion news call while retaining the war and its existing outcome flag.
- [x] `common/national_focus/USA_CIA_50s.txt:3086` (dead-end) USA_50s_Establish_A_Pro_Western_Regime is available = always = no and never completed; Syria_Invasion_Outcome (line 3057) is never checked, so the Invade Syria path has no resolution. **Fixed:** Complete the pro-Western Syrian government focus on the existing US invasion’s successful capitulation, and remove a mismatched covert bribery event.

## common/national_focus/USA_CIA_Shared_60s.txt

- [x] `common/national_focus/USA_CIA_Shared_60s.txt:895` (copy-paste) Covert Rhodesian Aid gives the aid to South Africa (SAF), identical to the Covert South African Aid sibling. **Fixed:** Send covert Rhodesian aid to Rhodesia.  
  Fix: `Change `SAF = {` at line 895 to the Rhodesia tag (ZIM in this mod).`

## common/national_focus/USA_Carey_First_Term_1988.txt

- [ ] `common/national_focus/USA_Carey_First_Term_1988.txt:249` (copy-paste) Congressional Spending Review and Accountability Act focus sets the High Performance Computing bill flag, duplicating its own prerequisite focus. **Deferred:** The focus copies the computing bill and no spending-review bill or intended effect is defined.

## common/national_focus/USA_Clinton_1984_First_Term.txt

- [x] `common/national_focus/USA_Clinton_1984_First_Term.txt:157` (copy-paste) Bradley-Gephardt Tax Reform focus shows the Worker Displacement Relief Act tooltip instead of its own. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `custom_effect_tooltip = Bradley_Gephardt_Tax_Reform_Act_Vote_TT`
- [ ] `common/national_focus/USA_Clinton_1984_First_Term.txt:281` (copy-paste) National Service Trust Fund focus sets the Childhood Healthcare Access bill flag, duplicating the sibling focus, so its own bill is never queued. **Deferred:** The focus copies the childcare bill. No National Service Trust Fund bill or replacement reward is defined.

## common/national_focus/USA_Connally_1980.txt

- [x] `common/national_focus/USA_Connally_1980.txt:73` (other) add_ideas references undefined idea USA_Trade_Sanctions (WIP-gated focus), so the focus's main effect does nothing. **Fixed:** Apply the existing matching US and Japanese trade sanctions national spirits.

## common/national_focus/USA_Dole_1980.txt

- [x] `common/national_focus/USA_Dole_1980.txt:251` (copy-paste) COS listed twice in the Latin America aid list (also at line 379 in the trade-barriers focus), so Costa Rica gets double influence and the intended country gets nothing. **Fixed:** Apply Costa Rica’s aid and trade rewards once in each focus.
- [x] `common/national_focus/USA_Dole_1980.txt:266` (copy-paste) BOL in the foreign-aid focus gets Reduced_Barriers_to_American_Market instead of moderate_foreign_economic_aid like every sibling. **Fixed:** Grant Bolivia the same aid spirit as the other recipients of this foreign-aid focus.  
  Fix: `add_ideas = moderate_foreign_economic_aid`
- [x] `common/national_focus/USA_Dole_1980.txt:454` (copy-paste) Vietnam Veterans Benefits bill can never be queued: the bill queue checks the Gramm-Rudman flag instead of this focus's flag. **Fixed:** Queue and show the Vietnam Veterans Benefits bill under its own focus flag.  
  Fix: `In USA_congress_bill_queue.txt:336 change has_country_flag = Gramm_Rudman_Hollings_Balanced_Budget_Act_Vote to has_country_flag = Vietnam_Veterans_Benefits_Act_Vote`

## common/national_focus/USA_Dole_1988.txt

- [ ] `common/national_focus/USA_Dole_1988.txt:198` (dead-end) Focus fires undefined event SDI88.0 (WIP-gated). **Deferred:** The WIP Strategic Defense Initiative focus only calls SDI88.0, which has no defined event or gameplay outcome.

## common/national_focus/USA_Du_Pont_1988.txt

- [ ] `common/national_focus/USA_Du_Pont_1988.txt:246` (dead-end) Focus fires undefined event SDI88.1 (WIP-gated). **Deferred:** The WIP Strategic Defense Initiative focus only calls SDI88.1, which has no defined event or gameplay outcome.

## common/national_focus/USA_FP_50s.txt

- [x] `common/national_focus/USA_FP_50s.txt:2504` (copy-paste) POR repeated as the fourth colonial power in Continue_the_Eurocentric_African_Policy (and again at 2566 in Warn_of_the_Dangers), so Portugal gets double opinion/influence and the intended power (likely FRA) gets none. **Fixed:** Apply the fourth colonial-power reward to France in both African policy focuses, alongside Britain, Portugal, and Belgium.
- [x] `common/national_focus/USA_FP_50s.txt:3606` (copy-paste) JAP appears in the Middle East Technical Assistance expansion list (already flagged in the Asian focus at 3550), so the intended Middle Eastern country is missing. **Fixed:** Remove Japan from the Middle Eastern aid branch. Its Asian aid focus already grants the same eligibility flag.
- [x] `common/national_focus/USA_FP_50s.txt:5119` (copy-paste) Asian focus Reaffirm_Local_Alliances targets African countries. **Fixed:** Apply the local Asian alliance rewards to countries in Asia.  
  Fix: `is_on_continent = asia`
- [x] `common/national_focus/USA_FP_50s.txt:6348` (scope) FROM used in a focus completion_reward (no FROM scope), so the whole peace block (white peaces, KPA annexation, core changes) may not run. **Fixed:** Resolve the Unified Korea peace and state effects in the country scope where the focus runs.  
  Fix: `Remove the FROM = { } wrapper and run its contents directly.`
- [x] `common/national_focus/USA_FP_50s.txt:7702` (typo) custom_effect_tooltip is nested inside the set_variable block, so the tooltip never shows. **Fixed:** Display the East Turkestan volunteer unlock outside its variable-setting block.  
  Fix: `Move custom_effect_tooltip out of the set_variable block.`
- [x] `common/national_focus/USA_FP_50s.txt:7738` (copy-paste) Expand the China Aid Act to East Turkestan gives money and rifles to CHI instead of SIK. **Fixed:** Send the East Turkestan aid package to its intended recipient.  
  Fix: `Change CHI = { to SIK = {`

## common/national_focus/USA_Glenn_1984.txt

- [x] `common/national_focus/USA_Glenn_1984.txt:162` (copy-paste) Bradley-Gephardt focus shows the Worker Displacement Relief Act tooltip instead of its own bill. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `Change the tooltip to `custom_effect_tooltip = Bradley_Gephardt_Tax_Reform_Act_Vote_TT` in all three files.`

## common/national_focus/USA_Goldwater_1968.txt

- [x] `common/national_focus/USA_Goldwater_1968.txt:39` (typo) Flag case mismatch: focus sets Tax_Reform_Act_Vote but the bill queue/decision check Tax_Reform_Act_vote. **Fixed:** Accept both focus-flag spellings for Tax Reform Act in the Congress queue and decision, including existing saves.  
  Fix: `Set `Tax_Reform_Act_vote` (or add an OR for both cases in the queue/decision).`
- [x] `common/national_focus/USA_Goldwater_1968.txt:441` (typo) Flag case mismatch: Consumer_Product_Safety_Act_Vote set, Consumer_Product_Safety_Act_vote checked. **Fixed:** Accept both focus-flag spellings for Consumer Product Safety Act in the Congress queue and decision, including existing saves.  
  Fix: `Set `Consumer_Product_Safety_Act_vote` or check both cases.`

## common/national_focus/USA_Gore_First_Term_1988.txt

- [x] `common/national_focus/USA_Gore_First_Term_1988.txt:263` (copy-paste) Medicare_Part_L_Act_Vote flag set by the Gore focus never triggers the bill because the queue and decision check the wrong flag. **Fixed:** Queue and show Medicare Part L under its own focus flag.  
  Fix: `In USA_congress_bill_queue.txt:246 and US_HOUSE.txt:12336 replace `has_country_flag = Repeal_the_Domestic_Automanufacturing_Content_Act_Vote` with `has_country_flag = Medicare_Part_L_Act_Vote`.`

## common/national_focus/USA_Humphrey_1960.txt

- [x] `common/national_focus/USA_Humphrey_1960.txt:406` (typo) Flag case mismatch: Fair_Tax_Act_Vote set, Fair_Tax_Act_vote checked. **Fixed:** Accept both focus-flag spellings for Fair Tax Act in the Congress queue and decision, including existing saves.  
  Fix: `Set `Fair_Tax_Act_vote` or check both cases.`

## common/national_focus/USA_Humphrey_1964.txt

- [x] `common/national_focus/USA_Humphrey_1964.txt:93` (typo) Flag case mismatch: Voting_Rights_Act_Vote set, voting_rights_act_vote checked. **Fixed:** Accept both focus-flag spellings for Voting Rights Act in the Congress queue and decision, including existing saves.  
  Fix: `Add `has_country_flag = Voting_Rights_Act_Vote` to the OR in queue line 65 and US_HOUSE.txt:3132.`

## common/national_focus/USA_Johnson_1964.txt

- [x] `common/national_focus/USA_Johnson_1964.txt:338` (typo) Flag case mismatch: Gun_Control_Act_Vote set, Gun_Control_Act_vote checked. **Fixed:** Accept both focus-flag spellings for Gun Control Act in the Congress queue and decision, including existing saves.  
  Fix: `Set `Gun_Control_Act_vote` or check both cases.`

## common/national_focus/USA_Landgrebe_1980_First_Term.txt

- [ ] `common/national_focus/USA_Landgrebe_1980_First_Term.txt:94` (dead-end) Propose Abolishing the Estate Tax sets a flag no decision/queue reads, so the focus does nothing. **Deferred:** Neither the Landgrebe focus flag nor tooltip has a scripted estate-tax bill. The bill’s gameplay effects are unspecified.

## common/national_focus/USA_Martin_1960.txt

- [x] `common/national_focus/USA_Martin_1960.txt:375` (copy-paste) The Voting Rights Act focus sets Revenue_Act_of_1964_Vote (same as the Revenue Act focus at line 411) instead of a voting-rights flag. **Fixed:** Queue the Voting Rights Act when this focus completes.  
  Fix: `set_country_flag = voting_rights_act_vote`

## common/national_focus/USA_McDonald_1988.txt

- [x] `common/national_focus/USA_McDonald_1988.txt:143` (typo) Speed Limit Freedom Act focus sets the wrong flag, so the congress vote never queues. **Fixed:** Queue the Speed Limit Freedom act under the flag its decision expects.  
  Fix: `set_country_flag = Speed_Limit_Freedom_Act_Vote`
- [ ] `common/national_focus/USA_McDonald_1988.txt:313` (copy-paste) Nullification Amendment capstone re-sets Overturn_the_Equal_Rights_Amendment_Vote, the same flag already set by its prerequisite chain at line 405, so it introduces no new bill. **Deferred:** The focus repeats its prerequisite’s existing Equal Rights Amendment repeal vote. No Nullification Amendment bill or implementation is defined.

## common/national_focus/USA_Nixon_1960.txt

- [x] `common/national_focus/USA_Nixon_1960.txt:397` (copy-paste) Abolish the Electoral College focus sets Revenue_Act_of_1964_Vote (duplicate of line 439) so no electoral-college vote happens. **Fixed:** Queue the existing Electoral College amendment instead of duplicating the revenue vote.  
  Fix: `set_country_flag = Electoral_College_Abolition_Constitutional_Amendment_Vote`

## common/national_focus/USA_Nixon_1964.txt

- [x] `common/national_focus/USA_Nixon_1964.txt:178` (typo) Voting_Rights_Act_Vote flag case differs from the checked voting_rights_act_vote (same in Rockefeller_1964:178). **Already fixed:** Candidate 686 adds both Voting Rights Act flag spellings to Congress, covering Nixon and Rockefeller.  
  Fix: `set_country_flag = voting_rights_act_vote`
- [x] `common/national_focus/USA_Nixon_1964.txt:410` (typo) Gun_Control_Act_Vote flag case differs from the checked Gun_Control_Act_vote (same in Rockefeller_1964:408). **Already fixed:** Candidate 687 adds both Gun Control Act flag spellings to Congress, covering Nixon and Rockefeller.  
  Fix: `set_country_flag = Gun_Control_Act_vote`

## common/national_focus/USA_Nixon_1968.txt

- [x] `common/national_focus/USA_Nixon_1968.txt:39` (typo) Tax_Reform_Act_Vote flag case differs from the checked Tax_Reform_Act_vote, so the Tax Reform Act vote likely never queues (same in Reagen_1968:39, Rockefeller_1968:39). **Already fixed:** Candidate 682 adds both Tax Reform Act flag spellings to Congress, covering Nixon, Reagan, and Rockefeller.  
  Fix: `set_country_flag = Tax_Reform_Act_vote (in Nixon_1968:39, Reagen_1968:39, Rockefeller_1968:39), or add the _Vote casing to the queue/decision checks`

## common/national_focus/USA_Robertson_1988.txt

- [ ] `common/national_focus/USA_Robertson_1988.txt:102` (other) Purge Liberal Bureaucrats adds a timed idea that is not defined anywhere (WIP-gated focus). **Deferred:** The WIP focus’s purged bureaucrats timed idea has no definition or matching existing reward.

## common/national_focus/USA_Rockefeller_1976.txt

- [ ] `common/national_focus/USA_Rockefeller_1976.txt:117` (other) Expand Infrastructure Funding adds an undefined timed idea (WIP-gated focus). **Deferred:** The WIP focus’s expanded infrastructure funds timed idea has no definition or matching existing reward.

## common/national_focus/USA_Shriver_1984_Second_Term.txt

- [x] `common/national_focus/USA_Shriver_1984_Second_Term.txt:163` (copy-paste) The Bradley-Gephardt Tax Reform focus shows the Worker Displacement Relief Act tooltip instead of its own. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `custom_effect_tooltip = Bradley_Gephardt_Tax_Reform_Act_Vote_TT`

## common/national_focus/USA_Stevenson_1984_First_Term.txt

- [x] `common/national_focus/USA_Stevenson_1984_First_Term.txt:166` (copy-paste) The Bradley-Gephardt Tax Reform focus shows the Worker Displacement Relief Act tooltip. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `custom_effect_tooltip = Bradley_Gephardt_Tax_Reform_Act_Vote_TT`

## common/national_focus/USA_Udall_1984_First_Term.txt

- [x] `common/national_focus/USA_Udall_1984_First_Term.txt:163` (copy-paste) The Bradley-Gephardt Tax Reform focus shows the Worker Displacement Relief Act tooltip. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `custom_effect_tooltip = Bradley_Gephardt_Tax_Reform_Act_Vote_TT`
- [x] `common/national_focus/USA_Udall_1984_First_Term.txt:284` (copy-paste) Campaign_Reform_Act_of_1988 has the same reward as its prerequisite Fight_for_the_ERA (ERA news event plus ERA_Time_Extension_Act_Vote flag), so it does nothing new and fires ERA80s.2 a second time. **Fixed:** Queue the existing Campaign Finance Reform Act and stop repeating the prior ERA announcement.

## common/national_focus/USA_Udall_1988_Second_Term.txt

- [x] `common/national_focus/USA_Udall_1988_Second_Term.txt:360` (typo) Clean_Energy_Promotion_Act uses the tooltip key Clean_Energy_Promotion_Act_TT, which does not exist. Its sibling foci use the _Vote_TT form, which does exist. **Fixed:** Display the existing Clean Energy Promotion Act vote tooltip.  
  Fix: `custom_effect_tooltip = Clean_Energy_Promotion_Act_Vote_TT`

## common/national_focus/USA_Wallace_1976.txt

- [x] `common/national_focus/USA_Wallace_1976.txt:427` (cancel-out) Strengthen_Unions adds policy_union_temp_4 and then the hidden_effect immediately removes temp_0..temp_4, including the idea just added, so the focus nets no union policy. **Fixed:** Install the strongest union policy after clearing the old policy ideas.  
  Fix: `Move add_ideas = policy_union_temp_4 below the hidden_effect block.`

## common/national_focus/USA_Wilson_1980_First_Term.txt

- [x] `common/national_focus/USA_Wilson_1980_First_Term.txt:383` (dead-end) Amtrak_Restoration_Act sets Amtrak_Restoration_Act_Vote, but nothing checks that flag. The Amtrak decision is unlocked by School_Voucher_Choice_Act_Vote instead, so this focus never makes the bill available. **Fixed:** Queue and show the Amtrak Restoration Act under its own focus flag.  
  Fix: `In US_HOUSE.txt:13934 and USA_congress_bill_queue.txt:277, change has_country_flag = School_Voucher_Choice_Act_Vote to has_country_flag = Amtrak_Restoration_Act_Vote.`

## common/national_focus/USA_Wilson_1984_Second_Term.txt

- [x] `common/national_focus/USA_Wilson_1984_Second_Term.txt:161` (copy-paste) The Bradley-Gephardt Tax Reform focus shows the Worker Displacement Relief Act tooltip. **Fixed:** Show the tax reform bill’s own vote tooltip.  
  Fix: `custom_effect_tooltip = Bradley_Gephardt_Tax_Reform_Act_Vote_TT`

## common/national_focus/VIE_50s_Bao_Dai.txt

- [x] `common/national_focus/VIE_50s_Bao_Dai.txt:2890` (typo) VIE_Vinh_Push_CuongDe_Repatriation puts `else` inside the `if` body instead of after it, so the after-1951.04.05 branch (VIE_Vinh.11) never fires and the focus does nothing after that date. **Fixed:** Fire the post-April 1951 repatriation event from the properly paired alternative branch.  
  Fix: `Close the if before the else: if = { limit = { date < 1951.04.05 } JAP = { country_event = { id = VIE_Vinh.8 hours = 12 } } } else = { JAP = { country_event = { id = VIE_Vinh.11 hours = 12 } } }`

## common/national_focus/VIE_50s_CuongDe.txt

- [x] `common/national_focus/VIE_50s_CuongDe.txt:1863` (copy-paste) VIE_NH_Vinh_PM calls set_nationality = FRE without checking that FRE exists, while the matching Bao-Dai focus guards it and falls back to FRA. This late-game branch can fire after FRE is gone. **Fixed:** Use the Free French tag only while it exists and otherwise match the Bao Dai path’s French nationality fallback.  
  Fix: `VIE_Nguyen_Van_Hinh = { if = { limit = { country_exists = FRE } set_nationality = FRE } else = { set_nationality = FRA } }`
- [x] `common/national_focus/VIE_50s_CuongDe.txt:3232` (copy-paste) VIE_NH_Diem_Mobilize_Syndicates adds VIE_National_Reconstruction for 365 days but records its length as 900, so the duration display is wrong. **Fixed:** Match the reconstruction idea’s timer display to its 365-day duration.  
  Fix: `Make the two values match: change 900 to 365, or change days to 900 if 900 was intended.`

## common/national_focus/VIE_50s_Diplo.txt

- [x] `common/national_focus/VIE_50s_Diplo.txt:1043` (other) VIE_Korea_Send_Advisory_Mission wraps its entire completion_reward in effect_tooltip, and nothing else fires an event, so completing the focus by hand applies no effects. **Fixed:** Apply the Korean advisory mission’s scripted equipment, experience, command power, and domestic influence rewards.  
  Fix: `Move the effects out of effect_tooltip, or fire an event (e.g. KOR = { country_event = ... }) that applies them.`
- [x] `common/national_focus/VIE_50s_Diplo.txt:1186` (always-false) VIE_Korean_Intervention is meant to open after a UN ceasefire or a southern victory, but it requires VIE_Congratulate_SK_Reunification, whose branch only shows on korean_war_south_victory, so it can never be taken after a ceasefire. **Fixed:** Open Korean intervention on a UN ceasefire or after Vietnam congratulates a victorious South Korea.  
  Fix: `Accept the ceasefire without the congratulation focus, e.g. OR = { has_completed_focus = VIE_Congratulate_SK_Reunification has_global_flag = KOREA_CEASEFIRE_UN }, or drop the KOREA_CEASEFIRE_UN alternatives.`
- [ ] `common/national_focus/VIE_50s_Diplo.txt:1338` (dead-end) VIE_Recognize_Jeju_Republic and VIE_Recognize_Samoa_Republic are gated on global flags SK_Jeju and SK_Samoa, which nothing in the mod sets, so both foci are permanently hidden. **Deferred:** No event establishes either Jeju or Samoa government-in-exile flag or sets up the corresponding post-war republic. The alternate Korean outcomes need such a producer.

## common/national_focus/VIE_50s_Economy.txt

- [x] `common/national_focus/VIE_50s_Economy.txt:450` (copy-paste) VIE_TongTruong_CongChanh_GiaoThong adds VIE_Poor_Infrastructure for 350 days but records its length as 180, so the duration display is wrong. **Fixed:** Show the actual 350-day infrastructure idea duration.  
  Fix: `set_variable = { THIS.idea_len_@token:VIE_Poor_Infrastructure = 350 }`

## common/national_focus/VIE_50s_Economy_CD.txt

- [x] `common/national_focus/VIE_50s_Economy_CD.txt:549` (copy-paste) VIE_CD_Mimic_Northerns_Economic_Reforms does not set VIE_Mimic_Northern_Land_Reforms, unlike its Bao-Dai twin, so the ~28 land-reform decisions in common/decisions/VIE.txt that require that flag never unlock on the Cuong-De tree. **Fixed:** Unlock the existing northern land reform decisions on the Cuong De economy path.  
  Fix: `Add `custom_effect_tooltip = VIE_Mimic_Northern_Land_Reforms_tt` and `set_country_flag = VIE_Mimic_Northern_Land_Reforms` to the completion_reward of VIE_CD_Mimic_Northerns_Economic_Reforms.`

## common/national_focus/VIE_French_Hinh.txt

- [x] `common/national_focus/VIE_French_Hinh.txt:168` (copy-paste) VIE_French_Investment applies the same VIE->FRA opinion modifier twice instead of add + reverse_add like every sibling focus. **Fixed:** Make France reciprocate the investment opinion bonus.  
  Fix: `Change the second add_opinion_modifier (line 168) to reverse_add_opinion_modifier.`

## common/national_focus/VIN_50s.txt

- [x] `common/national_focus/VIN_50s.txt:3955` (other) VIN_Expand_Bo_Ho_Electricity_Plant unconditionally adds 2 more power plant levels to state 1760 after the owner-guarded block already built one there. **Fixed:** Keep the owner-guarded construction in each eligible state and remove the unguarded duplicate in Hanoi.  
  Fix: `Remove line 3955, or fold its level into the guarded block at 3935.`

## common/national_focus/WGR_60s.txt

- [x] `common/national_focus/WGR_60s.txt:278` (other) WGR_Establish_the_German_Development_Institute scopes to state 6521, which does not exist (no history/states/6521*), so the office park and slot are never granted. **Fixed:** Build in West Berlin, the state that contains province 6521.  
  Fix: `Replace 6521 with the intended state id (the state containing province 6521).`

## common/national_focus/WGR_Adenauer_49.txt

- [x] `common/national_focus/WGR_Adenauer_49.txt:1014` (copy-paste) WGR_Adenauer_49_Sign_the_Agreement_and_Appease_the_Allies fires news_event Adenauer49.20 twice. **Fixed:** Fire the Petersberg Agreement news announcement once.  
  Fix: `Delete line 1014.`
- [x] `common/national_focus/WGR_Adenauer_49.txt:1715` (typo) add_popularity uses ideology = Fascism (capitalised); the ideology is defined as lowercase 'fascism', so the popularity change is not applied. **Fixed:** Use the defined fascist ideology group for the amnesty’s popularity change.  
  Fix: `ideology = fascism`

## common/national_focus/WGR_Adenauer_53.txt

- [x] `common/national_focus/WGR_Adenauer_53.txt:54` (always-false) EDC_Fate bypass can never fire: EDC_Failed is never set anywhere and edc_formed is a global flag, not a country flag. **Fixed:** Bypass the EDC debate once the EDC is formed or France has taken the Western European Union alternative.  
  Fix: `has_global_flag = edc_formed (and set or drop the EDC_Failed check)`
- [x] `common/national_focus/WGR_Adenauer_53.txt:84` (always-false) EDC_Passes is only available with country flag edc_formed, but edc_formed is only ever set as a global flag, so this branch (and its two children) can never be taken. **Fixed:** Unlock the successful EDC branch when either existing producer sets its global flag.  
  Fix: `has_global_flag = edc_formed`
- [x] `common/national_focus/WGR_Adenauer_53.txt:1322` (typo) add_popularity uses ideology `Fascism`, but the mod's ideology is lowercase `fascism` (00_ideologies.txt:597); same in lines 1586 and 1918. **Fixed:** Use the defined lowercase ideology keys in the affected popularity effects.  
  Fix: `ideology = fascism`

## common/national_focus/WGR_Adenauer_57.txt

- [x] `common/national_focus/WGR_Adenauer_57.txt:274` (typo) Form_the_Z_Commission reduces popularity of nonexistent ideology `Fascism` (should be `fascism`). **Fixed:** Apply the commission’s popularity effect to the defined fascist ideology group.  
  Fix: `ideology = fascism`

## common/national_focus/WGR_Franke_53.txt

- [x] `common/national_focus/WGR_Franke_53.txt:952` (other) Debate_Response_to_Suez has two separate `available` blocks; the duplicate key means one condition (date > 1956.11.5 or the ENG/FRA-at-war-with-EGY check) is likely ignored. **Fixed:** Keep the historical date and active Suez war requirements in one availability block.  
  Fix: `Merge into one available = { date > 1956.11.5 OR = { ... } }`
- [x] `common/national_focus/WGR_Franke_53.txt:1061` (other) Allow_Limited_NATO_Exercises_in_Germany sets USA/ENG/FRA military_access with active = no, which revokes access instead of allowing exercises. **Fixed:** Grant the three allies access from West Germany’s country scope so they can conduct exercises there.  
  Fix: `WGR = { diplomatic_relation = { country = USA/ENG/FRA relation = military_access active = yes } } if granting access is intended`

## common/national_focus/WGR_Junta_Gehlen.txt

- [x] `common/national_focus/WGR_Junta_Gehlen.txt:371` (copy-paste) Abolish_Allied_Control_Initiative_34 shows the 'decrease NATO trust' tooltip but never changes Nato_Trust; it lowers WGR_Gehlen_Unrest instead with no tooltip. **Fixed:** Apply the advertised decrease in NATO trust and display the existing unrest reduction.  
  Fix: `Add add_to_variable = { var = Nato_Trust value = -X } (and WGR_Gehlen_Decrease_Unrest_tt if the unrest change is intended)`

## common/national_focus/WGR_Junta_Speidel.txt

- [x] `common/national_focus/WGR_Junta_Speidel.txt:199` (typo) add_popularity uses ideology = Fascism (capitalised); the ideology group is lowercase fascism, so the popularity change is invalid/ignored. **Fixed:** Use the defined lowercase ideology keys in the affected popularity effects.  
  Fix: `Lowercase to `ideology = fascism` / `ideology = communism` at all five lines.`
- [x] `common/national_focus/WGR_Junta_Speidel.txt:1689` (always-true) NOT with two has_idea children is NOT(A AND B), so the focus is only blocked when the country has both restriction ideas, not either. **Refuted:** The engine treats multiple children inside NOT as a NOR. The existing availability block already excludes either active NATO restriction.  
  Fix: `Use two separate NOT blocks (or NOT = { OR = { ... } }).`
- [x] `common/national_focus/WGR_Junta_Speidel.txt:2354` (dead-end) Invite_UN_To_Observe_Elections fires Junta_Dem.5, which Make_Speech_to_German_People (line 2333) already fires for Speidel; Junta_Dem.5 is fire_only_once so the second focus reward does nothing. **Fixed:** Show the existing UN election observer event instead of repeating Speidel’s speech.

## common/national_focus/WGR_Ollenhauer_53.txt

- [x] `common/national_focus/WGR_Ollenhauer_53.txt:1292` (other) React_to_Suez has two available blocks; duplicate keys mean one (the date > 1956.11.5 check) is likely overridden/ignored. **Fixed:** Keep the historical date and active Suez war requirements in one availability block.  
  Fix: `Merge into a single available block containing both conditions.`
- [x] `common/national_focus/WGR_Ollenhauer_53.txt:1620` (typo) Scripted effect increase_welfare_rate is wrapped inside add_to_variable, so it is parsed as a variable op and the welfare increase never applies. **Fixed:** Apply the Volks Economy Program’s existing welfare policy effect with its intended tooltip.  
  Fix: `Replace the block with `increase_welfare_rate = yes` (both files).`
- [x] `common/national_focus/WGR_Ollenhauer_53.txt:1858` (other) Face_Protest_for_Banning_Religious_Schools is bypassed exactly when the Federal Education Standardization Act (the law being protested, which Repeal_FESA follows) has been passed; condition looks inverted. **Fixed:** Require the education standardization law before its religious-school protest and repeal branch can start.  
  Fix: `bypass = { NOT = { has_completed_focus = WGR_Ollenhauer_53_Pass_Federal_Education_Standardization_Act } } (if the protest should only happen after FESA).`

## common/national_focus/WGR_Reimann_49.txt

- [x] `common/national_focus/WGR_Reimann_49.txt:905` (copy-paste) Condemn_NATO applies WGR_Decrease_Ex_Nazi_Influence but shows the Increase tooltip. **Fixed:** Display the actual decrease in ex-Nazi influence when condemning NATO.
- [x] `common/national_focus/WGR_Reimann_49.txt:1473` (copy-paste) Ban_Religion_in_Schools effects and tooltips are inverted: increases KPD approval/decreases state control but tooltips say the opposite. **Fixed:** Make the school and church policies lower KPD approval and increase state control as displayed.  
  Fix: `Swap effects to WGR_Decrease_KPD_Approval = yes and WGR_Increase_KPD_State_Control = yes (matching tooltips and siblings).`

## common/national_focus/YAN_50s_Victory.txt

- [ ] `common/national_focus/YAN_50s_Victory.txt:869` (copy-paste) Mutually exclusive foci YAN_Sun_Du_Coup and YAN_Arrest_Sun_Du both require the same flag Sun_Du_Coup_Yes (which is never set), so neither branch is ever available. **Deferred:** The two WIP branches have no Sun Du coup producer and their outcome events are also undefined. The scripted circumstances for coup success and arrest need a design decision.
- [ ] `common/national_focus/YAN_50s_Victory.txt:1177` (copy-paste) YAN_Meet_American_Diplomats fires YANSAb.2, the same event as YAN_The_Manpower_Issue (line 629); likewise YANSAb.7 is fired by both YAN_Li_Mi_Republic (789) and Announce_the_Burmese_Wing (821). None of the YANSA* events exist (Phase 1). **Deferred:** No YANSAb namespace or replacement event exists for these WIP decisions. The intended diplomacy and Burmese-wing event outcomes are unspecified.

## common/national_focus/YEM_50s.txt

- [x] `common/national_focus/YEM_50s.txt:528` (copy-paste) Invest_in_Al_Hudaydah builds in state 293 (Sanaa), same as Invest_in_Sanaa, instead of Al Hudaydah (state 1874). **Fixed:** Build Al Hudaydah’s investment in its own state.  
  Fix: `Change `293 = {` to `1874 = {` at line 528.`
- [x] `common/national_focus/YEM_50s.txt:883` (copy-paste) Expand_Ties_with_the_Socialist_Bloc adds CZE<->SOV opinion instead of YEM<->CZE like the other pairs. **Fixed:** Improve Yemen’s bilateral relations with Czechoslovakia in the socialist bloc focus.  
  Fix: `YEM = { add_opinion_modifier = { target = CZE modifier = large_increase } } CZE = { add_opinion_modifier = { target = YEM modifier = large_increase } }`

## common/national_focus/YUG_50sR.txt

- [x] `common/national_focus/YUG_50sR.txt:46` (always-false) The whole Cominformist-plot branch (9 focuses) is gated on country flag YUG_localisation_focus_informbiro_intsecinfo, which is only a loc key and is never set anywhere, so these focuses can never be taken. **Fixed:** Removed nine checks for a localisation key used as an unset flag. The existing prerequisite and mutual-exclusion chain controls the Cominformist route.
- [x] `common/national_focus/YUG_50sR.txt:380` (copy-paste) 'Everyone opinion' blocks apply the yug_macedonian_opinion change twice (8th entry duplicates the 5th), double-counting Macedonia; same copy-pasted block recurs many times. **Fixed:** Removed duplicate Macedonian opinion updates and clamps from the all-republics focus rewards.  
  Fix: `Delete the second yug_macedonian_opinion add/subtract + clamp pair in each block.`
- [x] `common/national_focus/YUG_50sR.txt:1062` (copy-paste) YUG_a_greco_yugoslavian_union (annexes PDG) checks Albania's influence array instead of PDG's. **Fixed:** Changed the Greco-Yugoslavian union influence threshold to read the Greek partisan government’s country arrays.  
  Fix: `Replace ALB with PDG on lines 1062-1063.`
- [x] `common/national_focus/YUG_50sR.txt:1150` (scope) In YUG_a_message_from_soviets, the every_country (SOV puppets) loop sets ROOT.trade_embargo_check^YUG, i.e. on Yugoslavia itself, so the puppets' embargo on YUG is never lifted. **Fixed:** Cleared the Yugoslav trade embargo entry on each Soviet puppet in the loop.  
  Fix: `Use THIS.trade_embargo_check^YUG = 0 (or drop the ROOT. prefix).`
- [x] `common/national_focus/YUG_50sR.txt:1334` (copy-paste) YUG_unite_the_albanians_under_one_banner bypass checks whether BUL exists instead of ALB (copied from YUG_the_real_yugoslavia). **Fixed:** Used Albania’s existence in the Albania unification bypass.  
  Fix: `NOT = { country_exists = ALB }`
- [x] `common/national_focus/YUG_50sR.txt:1494` (typo) YUG_subsidize_drought-striken_soes uses a malformed value '-' for Macedonian opinion (twice), so the change is broken/ignored instead of +5 like the other nations. **Fixed:** Gave Macedonia the same five-point drought relief opinion increase as the other republics.  
  Fix: `Change the first to add_to_variable = { yug_macedonian_opinion = 5 } and delete the duplicate at 1506.`
- [x] `common/national_focus/YUG_50sR.txt:2580` (copy-paste) YUG_found_universities_of_novisad_and_skopje adds to Serbian opinion but clamps Macedonian opinion, leaving yug_serbian_opinion unclamped. **Fixed:** Clamped Serbian opinion after the university focus increased it.  
  Fix: `var = yug_serbian_opinion on line 2580.`
- [x] `common/national_focus/YUG_50sR.txt:3127` (typo) YUG_establish_pharmaceutical_soes clamps misspelled variable yugslovene_opinion, so yug_slovene_opinion is never clamped. **Fixed:** Corrected the Slovene opinion variable used by the pharmaceutical focus clamp.  
  Fix: `var = yug_slovene_opinion`
- [x] `common/national_focus/YUG_50sR.txt:5182` (copy-paste) YUG_take_care_of_party_nepotism adds timed idea political_crackdown but writes the timer variables for american_loans, corrupting that idea's timer and leaving political_crackdown untracked. **Fixed:** Recorded Political Crackdown’s duration and start date under its own idea token.  
  Fix: `Use @token:political_crackdown on lines 5182-5183.`

## common/national_focus/YUG_60s.txt

- [x] `common/national_focus/YUG_60s.txt:1134` (copy-paste) YUG_60s_Begin_Liberalization adds permanent idea PDG_Mixed_Economy but sets timed-idea tracking variables for a different token (mixed_economy). **Fixed:** Removed copied timer bookkeeping for Mixed Economy while keeping the permanent PDG Mixed Economy reward.
- [x] `common/national_focus/YUG_60s.txt:2071` (always-false) YUG_60s_Return_to_Hardline_Orthodoxy and YUG_60s_Strengthen_the_Communist_World require flag YUGO_hardline, which is never set anywhere; YUG_60s_Embrace_Anti-Soviet_Diplomacy likewise needs never-set YUGO_lib. **Fixed:** Unlocked the hardline choice through existing prerequisites and used the completed hardline and market-socialist route focuses for their respective diplomatic rewards. Kept legacy flags valid for existing saves.
- [x] `common/national_focus/YUG_60s.txt:2944` (copy-paste) YUG_60s_Strengthen_the_Communist_World gives communist countries opinion toward SRT instead of Yugoslavia. **Fixed:** Applied the socialist-unity opinion modifier toward the focus owner, Yugoslavia.  
  Fix: `target = ROOT`

## common/national_focus/YUG_70s.txt

- [ ] `common/national_focus/YUG_70s.txt:297` (always-false) YUG_oil_crisis requires flag YUG_oil_crisis_happened, which is never set, so the entire 70s oil-crisis economy branch below it is unreachable. **Deferred:** No active oil-crisis effect sets the Yugoslav flag. The only clearly linked USA embargo content is the separate 1979 crisis, so this branch lacks an identified start event.
- [x] `common/national_focus/YUG_70s.txt:3054` (other) Brace error in YUG_establish_jubmes_banka: the if block is not closed before else, so else is nested inside the if body and the Belgrade (107) office park branch never fires correctly. **Fixed:** Put the fallback Belgrade office park in the banking focus’s sibling else block and kept focus coordinates in focus scope.  
  Fix: `Add a closing } after line 3054 for the if, and remove one } at 3066/3067 so completion_reward closes before x = 7.`

## common/on_actions/CWIC_Struggle_on_actions.txt

- [x] `common/on_actions/CWIC_Struggle_on_actions.txt:340` (var-unset) The startup every_country loop filters on the StruggleInvolvedNations arrays before they are filled (lines 529-567), so indochina_struggle_update_phase_transitions runs for no country. **Fixed:** Updated starting Indochina phase transitions after France populated its participation arrays, using the same FRA scope for the membership checks.  
  Fix: `Move the every_country loop after the FRA block and prefix the arrays with FRA.`

## common/on_actions/DOM_on_actions.txt

- [x] `common/on_actions/DOM_on_actions.txt:6` (scope) Civil-war end checks read has_country_flag = dominican_civil_war on ROOT (the capitulating DML/DMC), but the flag is only ever set on DOM, so neither end event can fire. **Fixed:** Looked up the Dominican civil-war flag on DOM before resolving either rebel capitulation.  
  Fix: `Replace `has_country_flag = dominican_civil_war` with `DOM = { has_country_flag = dominican_civil_war }` at lines 6 and 25`

## common/on_actions/IC_Failsafe_on_actions.txt

- [x] `common/on_actions/IC_Failsafe_on_actions.txt:119` (scope) on_annex is written as if ROOT were the annexed country, but in vanilla ROOT is the winner and FROM is the one annexed, so the VIN/VIE/FRE check and FRE cleanup test the annexer. **Fixed:** Checked the annexed country in FROM for Indochina cleanup, as defined by vanilla on_annex.  
  Fix: `Use FROM in place of ROOT in the on_annex limits (lines 123-133)`

## common/on_actions/INO_on_actions.txt

- [x] `common/on_actions/INO_on_actions.txt:39` (always-false) The else_if (INS annexes SMK) repeats the first if's whole limit plus country_exists = INS, so it can never be reached. **Fixed:** Consolidated the two South Maluku capitulation branches and assigned annexation to INS when it exists, or to Indonesia otherwise.  
  Fix: `Move the INS branch first (if with country_exists = INS, else for the INO annex) or add NOT = { country_exists = INS } to the first if`
- [x] `common/on_actions/INO_on_actions.txt:133` (scope) on_paradrop scopes are reversed: ROOT is the paradropping country and THIS the target state, so ROOT = { state = 668 } and FROM = { original_tag = INO } never match; the fired unit_leader_event smk.13 also does not exist. **Fixed:** Used vanilla’s paradrop scopes to detect an Indonesian landing in Seram, then notified Indonesia with the previously undefined event.

## common/on_actions/SDI_on_actions.txt

- [x] `common/on_actions/SDI_on_actions.txt:65` (other) SDI_project_failed is set the first month the final report is done whenever progress is still under 100, and is never cleared, so a later finish fires both the success (USA80.13) and failure (USA80.14) events. **Fixed:** Resolved the final SDI report once after all monthly progress updates, with mutually exclusive success and failure at the 100-point threshold.

## common/on_actions/VIE_on_actions.txt

- [x] `common/on_actions/VIE_on_actions.txt:97` (scope) on_annex CCC branches check ROOT = CCC and FROM = VIE, but ROOT is the annexer and FROM the annexed, so VIE annexing CCC never triggers VIE_Vinh.4 or VIE_finish_the_binh_xuyen. **Fixed:** Checked the annexing Vietnam in ROOT and the annexed Binh Xuyen state in FROM for both outcomes.  
  Fix: `Swap ROOT and FROM in the limits at lines 97-101 and 109-113`

## common/on_actions/WW3_on_actions.txt

- [x] `common/on_actions/WW3_on_actions.txt:983` (always-false) The ALG and WPA capitulation blocks are nested inside the TAR block (brace misplacement), so they need ROOT to be TAR and ALG/WPA at once and never fire. **Fixed:** Made the Algerian and Western Papua capitulation outcomes sibling cases of the Saharan capitulation, so each can trigger.  
  Fix: `Close the TAR if after line 981 and remove one closing brace at line 1054`

## common/on_actions/on_startup_defines.txt

- [x] `common/on_actions/on_startup_defines.txt:810` (copy-paste) State 561 gets Local_Region_Leader = 16, which duplicates state 232's leader (Magomedali Magomedov); the sequence and loc show it should be 5. **Fixed:** Restored state 561’s region leader identifier 5 instead of duplicating identifier 16.  
  Fix: `set_variable = { 561.Local_Region_Leader = 5 }`
- [x] `common/on_actions/on_startup_defines.txt:1851` (copy-paste) The GLADIO strength arrays include a LUX entry, but GLADIO_MEMBER has no LUX (14 members, 15 strengths), so from index 9 every strength belongs to the wrong country. **Fixed:** Added Luxembourg to the Gladio country array at its existing strength-table position.  
  Fix: `Add add_to_array = { GLADIO_MEMBER = LUX.id } after HOL (line 1818)`

## common/on_actions/wars_end_on_actions.txt

- [x] `common/on_actions/wars_end_on_actions.txt:214` (copy-paste) The Suez EGY-retakes-1296 block is duplicated verbatim, so ISR gets country_event suez.30 twice for the same control change. **Fixed:** Removed the duplicate Suez state-control branch that sent the same retaking event to Israel.  
  Fix: `Delete lines 214-231`
- [x] `common/on_actions/wars_end_on_actions.txt:259` (always-true) CCW_Over is checked as a country flag, but it is only ever set and checked as a global flag, so NOT = { has_country_flag = CCW_Over } is always true and the CCW events keep firing after the war ends. **Fixed:** Read the global CCW_Over flag when suppressing repeat Chinese Civil War state-control outcomes.  
  Fix: `Change to NOT = { has_global_flag = CCW_Over } at lines 259 and 277`

## common/on_actions/wars_on_actions.txt

- [x] `common/on_actions/wars_on_actions.txt:399` (dead-end) Greek Civil War (Red Army wins) fires country_event TUR_SOV.102 which does not exist. **Fixed:** Implemented the existing Soviet Greece player-switch prompt using the neighboring Soviet player switches as the model, and sent it to the human victor rather than the annexed country.
- [x] `common/on_actions/wars_on_actions.txt:1042` (dead-end) UN coalition war ending fires UN_RESOLUTION.31, which is undefined (gated behind cwic_wip_content_enabled). **Fixed:** Defined the UN coalition victory news event using its existing title and description. The WIP content gate remains intact.
- [x] `common/on_actions/wars_on_actions.txt:1064` (scope) Biafra-wins branch: ROOT is NGA, so `white_peace = NGA` is NGA peacing itself (same at line 1088 for Hausaland). **Fixed:** Concluded white peace from the victorious Biafran or Hausaland country’s scope.  
  Fix: `Use FROM = { white_peace = NGA } (BFR / HAS) or `white_peace = FROM`.`
- [x] `common/on_actions/wars_on_actions.txt:1103` (scope) Iran-Iraq war ending (IRQ wins) runs transfer_state/white_peace in ROOT (=capitulated PER) scope, so PER transfers states to itself and white-peaces itself; Iraq gains nothing. **Fixed:** Transfer states 413 and 1328 to the victorious Iraq and conclude peace with Iran from the Iraqi scope.  
  Fix: `Wrap the transfer_state lines and white_peace in FROM = { ... } (or IRQ = { ... }).`
- [x] `common/on_actions/wars_on_actions.txt:1122` (scope) Iran-Iraq war ending (PER wins) runs white_peace/puppet in ROOT (=capitulated IRQ) scope, so IRQ white-peaces and puppets itself. **Fixed:** Made victorious Iran conclude peace and puppet Iraq.  
  Fix: `Wrap `white_peace = IRQ` and `puppet = IRQ` in FROM = { ... } (PER).`
- [x] `common/on_actions/wars_on_actions.txt:1199` (dead-end) news_event Biafra_War.3 is fired but no such event is defined anywhere. **Fixed:** Removed the undefined redundant Biafra defeat notification. The existing Nigerian victory event already sends news event nga60.46.  
  Fix: `Remove the call or point it to the existing Biafra news event (e.g. BFR.* news).`
- [x] `common/on_actions/wars_on_actions.txt:1217` (scope) PRC-Tibet capitulation: ROOT is TIB, so `white_peace = TIB` is self-referential; likewise line 1235 `annex_country = { target = TIB }` runs in TIB scope so PRC never annexes Tibet. **Fixed:** Applied the Tibet campaign peace terms and later annexation from victorious PRC scope.  
  Fix: `Wrap in FROM = { ... } / PRC = { ... }.`
- [x] `common/on_actions/wars_on_actions.txt:2179` (other) NGA-beats-BFR capitulation fires nga60.43 twice (line 1049 block with biafra_war flag, and this unconditioned duplicate) plus Biafra_War.3; same duplication for nga60.44 at 2143 vs 1073. **Fixed:** Removed the two duplicate unguarded Nigerian victory calls and used the existing biafran_war flag for the remaining Biafra outcomes.  
  Fix: `Delete the duplicate blocks at 2143-2151 and 2179-2187 (or add NOT = { has_country_flag } guards).`
- [x] `common/on_actions/wars_on_actions.txt:2387` (copy-paste) Tengku Mahmud block for FROM = SIA has ROOT = MLA and then SRM annexes MLA, identical to the FROM = SRM block below; likely meant ROOT = SRM (rebels capitulating to Siam). **Refuted:** MLA_Victory.8 explicitly makes SRM a Siamese subject and places Siamese leadership in SRM. Either Siam or its subject can capitulate the Malayan enemy, and both paths award the victory to SRM.
- [x] `common/on_actions/wars_on_actions.txt:2400` (typo) `set_state_owner = <state>` is not a valid effect in country scope; states 1891/1892 are never given to SIA (also lines 2401, 2423, 2424). **Fixed:** Transferred the two border states to Siam with the documented country-scope transfer_state effect.  
  Fix: `SIA = { transfer_state = 1891 transfer_state = 1892 }`

## common/scripted_effects/00_influence_scripted_effects.txt

- [x] `common/scripted_effects/00_influence_scripted_effects.txt:163` (copy-paste) check_uar_influence compares egypt_id against influence_array_val (the percentage array) for indices 3-7 instead of influence_array (tag ids); repeated in every tag block (ALG..YEM) and in the IMF section (1274-1349). **Fixed:** Compared Egypt and IMF influence slots against the influencer-ID array at all affected indices.  
  Fix: `Replace influence_array_val^N with influence_array^N in all egypt_id and IMF_id checks.`
- [x] `common/scripted_effects/00_influence_scripted_effects.txt:1543` (copy-paste) radical_shiaism branch checks has_government = democratic, so it is unreachable (democratic is caught at 1475) and radical_shiaism influence is never counted. **Fixed:** Counted Radical Shiaism in its own government branch.  
  Fix: `has_government = radical_shiaism`
- [ ] `common/scripted_effects/00_influence_scripted_effects.txt:1625` (dead-end) economic_exploitation_action adds [TAG]_tribute_idea and make_puppet_action (1603) removes it, but no *_tribute_idea idea exists anywhere in the mod. **Deferred:** The tribute idea family has no definitions, and economic_exploitation_action has no active call site. The intended tribute rate and recipient bookkeeping are unspecified.
- [x] `common/scripted_effects/00_influence_scripted_effects.txt:1939` (other) Country flag `found` set on the target at 1939 is only cleared in the else branch (2076); when the `influence_array_val^6 > 0` branch is taken it persists, so later calls never add a new influencer. **Fixed:** Cleared the found marker at the end of every target update, including the full-influence-array path.  
  Fix: `Move clr_country_flag = found to the end of the var:influence_target block (after line 2107).`
- [x] `common/scripted_effects/00_influence_scripted_effects.txt:1981` (copy-paste) Duplicate-influencer guard skips index 4: list checks ^0,^1,^2,^3,^5,^6 but not ^4. **Fixed:** Included influence slot four in the full-array duplicate guard.  
  Fix: `Add NOT = { check_variable = { influence_array^4 = var:tag_index } }`
- [x] `common/scripted_effects/00_influence_scripted_effects.txt:2101` (other) Rescaling loop excludes index 0 instead of the influencer just changed, so the changed influencer's new value is rescaled and the top influencer is not; same at 1912 and 2013. **Fixed:** Preserved the updated influencer’s new share in all three scaling loops by excluding its actual index.  
  Fix: `NOT = { check_variable = { i = influencer_index } }`
- [x] `common/scripted_effects/00_influence_scripted_effects.txt:2629` (var-unset) coup_influence_change_success/failure (2629-2711) multiply influencer1_amount..influencer7_amount, which the array-based influence system never sets, so coups do not change influence. **Fixed:** Applied the existing coup influence multipliers to the live influence array and kept the existing recalculation.  
  Fix: `Rewrite to scale influence_array_val entries (e.g. via change_influence_percentage).`
- [x] `common/scripted_effects/00_influence_scripted_effects.txt:2729` (copy-paste) Compares influence_array entries (country ids) to the bare tag AND instead of AND.id, unlike line 2737 which stores AND.id. **Fixed:** Compared Andorra’s country ID against influencer IDs.  
  Fix: `check_variable = { influence_array^v = AND.id }`

## common/scripted_effects/Algerian_war_Scripted_Effects.txt

- [ ] `common/scripted_effects/Algerian_war_Scripted_Effects.txt:59` (always-false) Oran_Operation and Constatine_Operation flags are checked (59, 67) but never set anywhere, so state_target_algeria is always 1587. **Deferred:** The Oran and Constantine flags appear only in checks and clears. No decision or event specifies when either regional operation should start.
- [x] `common/scripted_effects/Algerian_war_Scripted_Effects.txt:123` (other) When ALE exists, FRA's casualties-inflicted value is overwritten by ALE's instead of combined, discarding FRA's contribution for the comparisons below. **Fixed:** Used the existing combined French and pied-noir casualty count for outcome comparisons, Algerian experience loss, and the display amount.  
  Fix: `add_to_variable instead of set_variable`
- [x] `common/scripted_effects/Algerian_war_Scripted_Effects.txt:147` (always-true) Clamp is inverted: deployed manpower is reset to 0 whenever it is still positive; same at 169 for FRA_deployed_manpower. **Fixed:** Clamped negative, rather than positive, Algerian and French deployed manpower to zero.  
  Fix: `Use `< 0` in both checks (lines 147 and 169).`
- [x] `common/scripted_effects/Algerian_war_Scripted_Effects.txt:220` (copy-paste) FRA manpower loss uses the raw casualty value instead of the x1000 display variable used in the first branch (164); same at 254. **Fixed:** Subtracted Algerian casualties from French deployed manpower in display units consistently across outcomes.  
  Fix: `ALG.Algerian_Casualties_Algerian_Strength_Display`

## common/scripted_effects/American_Primary_Effects.txt

- [x] `common/scripted_effects/American_Primary_Effects.txt:2964` (typo) Brown New England branch indexes with ^var:ROOT.Brown_Position while every sibling uses ^ROOT.Brown_Position. **Fixed:** Read the Brown support slot with the same indexed variable syntax as the other regions.  
  Fix: `Canidate_Support^ROOT.Brown_Position`
- [x] `common/scripted_effects/American_Primary_Effects.txt:3254` (var-unset) Weekly_Primary_Stat_Updates uses index i inside a for_loop_effect whose loop variable is v; i is unset, so candidates get fundraising from the wrong index. **Fixed:** Used the weekly primary fundraiser loop’s own v index.  
  Fix: `Dem_Fundraising_Score^v`
- [x] `common/scripted_effects/American_Primary_Effects.txt:3262` (other) Kerr/Barkley/Harriman/Russell launches append to Dem_Canidates and score arrays but not Dem_Campaign_Funds (Kefauver at 4028 and setup at 4669/4700 do), so Dem_Campaign_Funds indices drift from Dem_Canidates. **Fixed:** Initialized the aligned campaign-funds entry when Kerr, Barkley, Harriman, or Russell joins the 1952 primary.  
  Fix: `Add the same #Fundraising Setup block to the other four launches.`
- [x] `common/scripted_effects/American_Primary_Effects.txt:4811` (copy-paste) Montana (388) CurrentDemStateLeader is set twice: 22 at 4784, then overwritten with 34 at 4811 (both commented James Murray). **Fixed:** Kept Montana’s first assignment to James Murray and removed its duplicate overwrite.  
  Fix: `Delete line 4811 (or correct the state id if another state was intended).`

## common/scripted_effects/Authoriatian_GUI.txt

- [ ] `common/scripted_effects/Authoriatian_GUI.txt:9` (always-false) latam_authoritarian_ideas_update is gated on country flag latam_authoritarian, which is never set anywhere in the mod, so the faction ideas are never applied. **Deferred:** No country sets latam_authoritarian. The authoritarian GUI is also used outside Latin America, and the repo provides no explicit list of countries or governments that should gain these faction ideas.

## common/scripted_effects/COMECON_Effects.txt

- [x] `common/scripted_effects/COMECON_Effects.txt:1209` (other) AI-resolved exit request removes the member from SOV.COMECON_MEMBERSHIP while COMECON_monthly_tick is still iterating that array. **Fixed:** Queued granted exits while the monthly membership loop is active. Manual approvals drain the queue after the event resolves.  
  Fix: `In COMECON_grant_request replace `COMECON_member_leave = yes` with `COMECON_queue_leave = yes` (COMECON_process_leave_queue already runs at the end of COMECON_monthly_tick; for the human COMECON.510 path ensure the queue is processed or keep a direct leave there).`

## common/scripted_effects/CWIC_Demography_State_Display_Effects.txt

- [x] `common/scripted_effects/CWIC_Demography_State_Display_Effects.txt:1284` (always-false) Bahai branch requires culture^0 to equal 191, 518, 517 and 516 all at once, so it can never be true. **Fixed:** Recognized each eligible culture as a distinct alternative in both Baha’i minority display cases.  
  Fix: `Wrap the four culture^0 checks in OR = { }.`

## common/scripted_effects/CWIC_Enviroment.txt

- [x] `common/scripted_effects/CWIC_Enviroment.txt:26` (copy-paste) renewables_IV is checked twice (-0.20 and -0.25), so renewables_II is probably missing. The same duplicate is in the startup version. **Fixed:** Gave Renewables II the missing pollution reduction in both calculations, using the neighboring reduction tier and preserving Renewables IV’s stronger bonus.  
  Fix: `Change the second renewables_IV (lines 26 and 377) to renewables_II.`
- [ ] `common/scripted_effects/CWIC_Enviroment.txt:253` (always-false) Recovery campaign checks has_country_flag in state scope, and the flags global_enviro_treaty and green_funding_program are never set, so the 1.5x multipliers never apply. **Deferred:** The recovery effects check country flags from state scope, but neither flag has any producer. The environmental treaty and funding campaign rules are absent.  
  Fix: `Wrap the checks in owner = { has_country_flag = ... } and add the code that sets these flags, or remove the checks.`
- [x] `common/scripted_effects/CWIC_Enviroment.txt:381` (typo) clamp_variable is used on the temp variable tech_factor, so it acts on a different, permanent variable and the temp value is never clamped. **Fixed:** Used temporary-variable effects for the state technology clamp and microstate land and water pollution divisors.  
  Fix: `Use clamp_temp_variable at line 381 and divide_temp_variable at lines 149 and 226.`

## common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt

- [ ] `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:813` (dead-end) Card decisions 18, 66 and 67 have no effect branch in gdr_card_state_pseudo_decision_effect, so picking them does nothing. **Deferred:** Options 18, 66 and 67 are listed for Agriculture and Industrial Policy but have no effect branches. Existing sibling outcomes differ sharply and do not specify the missing choices’ values or mechanics.
- [x] `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:4505` (copy-paste) increase/decrease_faction_influence_WESTERN_KPD match faction id 26, but Western KPD is id 6, so both effects never do anything. **Fixed:** Used Western KPD’s faction identifier 6 for both influence effects.  
  Fix: `Change 26 to 6 at lines 4505 and 4815.`

## common/scripted_effects/CWIC_MNC_Effects.txt

- [x] `common/scripted_effects/CWIC_MNC_Effects.txt:422` (other) A leftover else_if chain on the tier-change cache check re-adds the governance stress idea every tick when the tier has not changed, so the cache does nothing for tiers 2 to 5. **Fixed:** Removed the stale fallback that re-added stress ideas on every pulse despite the tier-change cache.  
  Fix: `Delete lines 422-438 (the else_if chain and the trailing `else = { }` after the cache-guarded `if`).`

## common/scripted_effects/CWIC_MNC_Generated_Effects.txt

- [ ] `common/scripted_effects/CWIC_MNC_Generated_Effects.txt:1293` (scope) cwic_finalize_corp_<corp> (all 67 generated copies) reads country-scoped CWIC_corporate_risk_index and CWIC_global_budget_risk_factor, but runs from cwic_global_monthly_tick hosted in VTC's country scope (or whichever country triggers the on_monthly fallback), so every corp's world-wide haircut/budget uses the Vatican's local risk values. **Deferred:** The generator reads the host’s country risk in its world rollup. No published world-risk aggregation exists, and the correct weighting of national risk for repatriation and investment budgets requires economic design.

## common/scripted_effects/CWIC_MNC_Seed_1949_Presence.txt

- [x] `common/scripted_effects/CWIC_MNC_Seed_1949_Presence.txt:69` (copy-paste) Rio Tinto level-5 presence is seeded in Austria (AUS) instead of Australia (AST). **Fixed:** Seeded Rio Tinto’s home presence in Australia instead of Austria.  
  Fix: `limit = { tag = AST }`
- [x] `common/scripted_effects/CWIC_MNC_Seed_1949_Presence.txt:216` (typo) Japan seeds Mitsui Bussan under a variable name no other code reads, so the presence is lost. **Fixed:** Used the Mitsui Bussan agriculture corporation’s full identifier in Japan’s startup seed.  
  Fix: `set_variable = { corp_mitsui_bussan_agri_presence_agri = 4 }`
- [x] `common/scripted_effects/CWIC_MNC_Seed_1949_Presence.txt:397` (copy-paste) Gecamines (Katanga copper) is seeded in ZAR, which is Transvaal in this mod, not Zaire/Congo. **Fixed:** Removed the erroneous Gécamines seed in Transvaal. Its existing level-five Congo presence is the home seed.

## common/scripted_effects/CWIC_Religion_GUI.txt

- [x] `common/scripted_effects/CWIC_Religion_GUI.txt:110` (scope) Shinto missionary option checks PREV = { is_owned_by = JAP } in a country-scoped effect, so the state trigger is evaluated in a wrong/undefined scope. **Fixed:** Applied the Japan ownership and Shinto demographic tests in the same capital-state scope.  
  Fix: `replace PREV = { is_owned_by = JAP } with capital_scope = { is_owned_by = JAP } (or original_tag = JAP)`

## common/scripted_effects/CWIC_focus_tree_transitions.txt

- [ ] `common/scripted_effects/CWIC_focus_tree_transitions.txt:209` (always-true) MOR 1960s tree swap is gated on global flag krim_won, which is never set anywhere in the mod, so the NOT check is always true. **Deferred:** The two existing reads of krim_won imply a distinct Moroccan outcome. No setter or outcome identifying which victory should activate it was found.

## common/scripted_effects/DDR_Map_Effects.txt

- [x] `common/scripted_effects/DDR_Map_Effects.txt:390` (copy-paste) The per-capita sorting array german_gdp_capita_levels is filled with state_gdp (copied from the GDP block) instead of state_gdp_capita, so the capita cutoffs are total-GDP values while ger_state_level_gdp_sorting compares state_gdp_capita against them. **Fixed:** Built the German GDP-per-capita cutoff array from the per-capita state values.  
  Fix: `In lines 390-433 replace `.state_gdp }` with `.state_gdp_capita }``

## common/scripted_effects/French_Scripted_Effects.txt

- [x] `common/scripted_effects/French_Scripted_Effects.txt:88` (copy-paste) eu_gdp_goal_calc assigns eu_gdp_goal to itself instead of to the freshly summed eu_gdp, so the goal is never derived from GDP (stays 0 / stale) and ECSC.txt's `eu_gdp > eu_gdp_goal` checks are effectively always true. **Fixed:** Set Europe’s GDP growth goal from the fresh GDP sum before multiplying by the target growth factor.  
  Fix: `set_variable = { eu_gdp_goal = eu_gdp }`
- [ ] `common/scripted_effects/French_Scripted_Effects.txt:145` (always-false) refresh_french_gui branches on country flags Gaullist_Coalition (line 145) and Communist_Coalition (line 154), but no file in the mod ever sets these flags, so those parliamentary_support branches never run. **Deferred:** No coalition flag setters exist in the French election and Parliament chains. Governing ideologies and coalitions are distinct, so substituting party ideology would change the coalition rules.

## common/scripted_effects/IC_Consumer_Goods.txt

- [x] `common/scripted_effects/IC_Consumer_Goods.txt:326` (cancel-out) cwic_apply_consumer_goods_pressure_master computes all CWIC_DM_CG_* modifier values from severity (lines 192-270) and then resets every one to 0 and rewrites them from tier tables, so the first computation is dead. **Fixed:** Removed the overwritten modifier calculations while preserving the active tier model, inflation input, and black-market penalty bounds.  
  Fix: `Remove one of the two passes (keep whichever model is intended).`

## common/scripted_effects/IC_Econ_2024.txt

- [ ] `common/scripted_effects/IC_Econ_2024.txt:248` (var-unset) Policing expenditure adds a misspelled variable that is never set anywhere, so the black-ops cost is always 0. **Deferred:** Neither the misspelled black-ops cost nor a corrected expenditure variable has a producer. The black-ops agency’s current costs and whether they belong in recurring policing remain undefined.
- [ ] `common/scripted_effects/IC_Econ_2024.txt:611` (always-false) calc_space_expenditure is gated on a country flag that is never set, so space expenditure/space_budget never accrue. **Deferred:** The retired Space_Program_Active flag has no producer. The current space special projects provide no existing budget eligibility trigger, so making this cost active requires an explicit spending rule.

## common/scripted_effects/IC_Economic_Scripted_Effects.txt

- [x] `common/scripted_effects/IC_Economic_Scripted_Effects.txt:1511` (var-unset) In cwic_change_money's partial-debt branch, currentMoney is zeroed before it is copied for the tooltip, so the tooltip always shows 0 money spent from reserves. **Fixed:** Reported the reserves spent in the debt-funded purchase tooltip before zeroing cash.  
  Fix: `Move the currentMoney_temp_mil assignment (and multiply) above line 1490.`
- [x] `common/scripted_effects/IC_Economic_Scripted_Effects.txt:1948` (other) automatic_loan_setting_spending clamps loan length to at least 10 years, overriding the 1-7 year terms the callers put in purchase_length (reserve 5/7, all banks 5, GER 1-4). **Fixed:** Respected one-through-seven-year configured loan terms and kept a one-year floor before converting to months.

## common/scripted_effects/IC_Indonesia_Effects.txt

- [x] `common/scripted_effects/IC_Indonesia_Effects.txt:358` (copy-paste) StateChristianTotal omits Catholics, so Catholic-majority states never map as Christian. **Fixed:** Included Catholic population when totaling Christianity in Indonesian state statistics.  
  Fix: `add_to_variable = { StateChristianTotal = StateChristianityCatholic }`

## common/scripted_effects/IC_Industrial_Pulse.txt

- [x] `common/scripted_effects/IC_Industrial_Pulse.txt:169` (always-false) Puppet/discrepancy food block requires food_negative_in_capital to be absent, but lines 135-142 always add it just before. **Fixed:** Removed an unreachable food-accounting branch that would double count the delivered resource balance while leaving the authoritative stockpile figure in place.
- [x] `common/scripted_effects/IC_Industrial_Pulse.txt:199` (typo) food_deficit is a temp variable but is negated with multiply_variable, so food_penalty stays negative and famine/shortage flags are never set. **Fixed:** Negated food deficit in temporary scope so shortage severity uses a positive value.  
  Fix: `multiply_temp_variable = { food_deficit = -1 }`
- [x] `common/scripted_effects/IC_Industrial_Pulse.txt:298` (always-false) Biome check uses state flag 'tundra', which is never set (biome flags use 'cold', as in IC_Econ_2024.txt:770). **Fixed:** Matched the tundra farm adjustment to the existing cold biome flag.  
  Fix: `has_state_flag = cold`
- [x] `common/scripted_effects/IC_Industrial_Pulse.txt:300` (always-false) Biome check uses state flag 'arid_mountains', which is never set (biome flags use 'mountainshot', as in IC_Econ_2024.txt:768); it is also after the 'mountains' branch. **Fixed:** Checked the actual hot-mountain biome flag ahead of generic mountains so its food modifier applies.  
  Fix: `has_state_flag = mountainshot`
- [x] `common/scripted_effects/IC_Industrial_Pulse.txt:377` (scope) Colonial/rentier farm penalty reads country variable economic_x_axis from state scope (inside every_owned_state), so it never applies. **Fixed:** Read the owning country’s colonial or rentier economic axis while updating its state farm output.  
  Fix: `check_variable = { PREV.economic_x_axis = 26 } / { PREV.economic_x_axis = 24 }`

## common/scripted_effects/IC_Inflation_Effect.txt

- [x] `common/scripted_effects/IC_Inflation_Effect.txt:620` (other) Safety reset triggers whenever last-month CPI is below 1 (not <= 0 as commented), so after deflation or a currency reform (CPI x0.5) the rate is forced to 0 and inflation pressure index stays 0. **Fixed:** Retained valid deflated CPI values as the prior-month reference and reset only missing or nonpositive values.  
  Fix: `check_variable = { CWIC_cpi_index_last < 0.01 }`

## common/scripted_effects/IC_Loans_and_Interest_Rate_Effects.txt

- [x] `common/scripted_effects/IC_Loans_and_Interest_Rate_Effects.txt:570` (always-false) Credit-recovery bonus for tier-3 countries requires Credit_Rating to be 2 or 3 AND greater than 5 at the same time, so it can never fire. **Fixed:** Removed the contradictory above-five credit threshold from the low-rated tier-three recovery branch.  
  Fix: `Remove the `check_variable = { Credit_Rating > 5 }` at lines 578-580 so low-rated tier-3 countries get the +1 progress.`
- [x] `common/scripted_effects/IC_Loans_and_Interest_Rate_Effects.txt:1293` (copy-paste) Soviet oil-pricing interest discount checks global flag CWIC_oil_pricing_SOV, but the flag actually set is CWIC_oil_pricing_USSR, so the SOV discount never applies. **Fixed:** Used the Soviet oil pricing flag set by the capital-control decision.  
  Fix: `Change line 1293 to `limit = { has_global_flag = CWIC_oil_pricing_USSR }`.`

## common/scripted_effects/IC_scripted_effects.txt

- [x] `common/scripted_effects/IC_scripted_effects.txt:827` (copy-paste) Decree 745 OR lists SOV_Campaign_on_Strengthening_Labour_Discipline_Improved twice and omits _Improved_again, unlike the sibling block at 846-850. **Fixed:** Recognized the second upgraded labor-discipline idea when applying Decree 745.  
  Fix: `has_idea = SOV_Campaign_on_Strengthening_Labour_Discipline_Improved_again`
- [x] `common/scripted_effects/IC_scripted_effects.txt:851` (always-false) Decree_No_744 is checked (851, 869) but the SOV_Decree_No_744 decision (common/decisions/SOV.txt:2990) never sets it, unlike Decree_No_745, so both labour-discipline bonuses never apply. **Fixed:** Set Decree 744’s completion flag so both existing labor-discipline checks can recognize it.  
  Fix: `Add complete_effect = { set_country_flag = Decree_No_744 } to SOV_Decree_No_744`
- [x] `common/scripted_effects/IC_scripted_effects.txt:1740` (copy-paste) 2002 Winter Olympics guard checks wintergames02 but winterolympics.14 sets wintergames52 (events/Winter_Olympics.txt:293), so the news event refires every pulse in the window. **Fixed:** Set the 2002 Winter Olympics recurrence guard from its own news event.  
  Fix: `In events/Winter_Olympics.txt:293 use flag = wintergames02`
- [x] `common/scripted_effects/IC_scripted_effects.txt:2565` (copy-paste) Radiation manpower tier uses NOT < 5000 instead of NOT > 5000: states 2000k-5000k lose nothing and every state >=5000k takes the -20000 tier, making the 5000-10000 tier (2566) unreachable. **Fixed:** Restored the radiation manpower tier for 2,001–5,000 thousand residents, leaving higher tiers reachable.  
  Fix: `NOT = { state_population_k > 5000 }`
- [x] `common/scripted_effects/IC_scripted_effects.txt:4855` (scope) Austria skeleton events aus.1-aus.9 (4855-4917) have no original_tag/tag = AUS gate, so whichever country pulses first in each window gets the event; aus.1 (fire_only_once, no trigger) retires that country's leader and installs Alfons Gorbach. **Fixed:** Restricted all nine Austria skeleton events to Austria’s own country pulse.  
  Fix: `Wrap 4855-4917 in if = { limit = { original_tag = AUS tag = AUS } ... }`
- [x] `common/scripted_effects/IC_scripted_effects.txt:5856` (always-true) NOT has_global_flag = truman_assasinated is always true; events/USA.txt:8549 sets it as a country flag (truman_assasination_attempt at 5855 is never set at all). **Fixed:** Read Truman’s assassination marker from the United States’ country flag.  
  Fix: `NOT = { has_country_flag = truman_assasinated } (scope tag = USA)`
- [ ] `common/scripted_effects/IC_scripted_effects.txt:7285` (dead-end) ISR Mapai leader chains (7258-7412) start from LavonLeadsMapai/EshkolLeadsMapai/GoldaLeadsMapai/SharettLeadsMapai which are never set anywhere in the mod, so no chain can start. **Deferred:** The four Mapai flags have no active setter and are checked by different leader chains. Their assignment dates and required election or party outcomes are unspecified.
- [x] `common/scripted_effects/IC_scripted_effects.txt:8270` (copy-paste) Stalin Notes window uses date > twice, so it has no upper bound and fires any time after 1952.3.30 while Stalin rules. **Fixed:** Restored the March 1952 upper bound of the Stalin Note offer.  
  Fix: `date < 1952.3.30`
- [x] `common/scripted_effects/IC_scripted_effects.txt:12833` (always-false) Congo name-change limits require original_tag = DOC AND original_tag = COG (and KAG at 12845) simultaneously, which is impossible, so congo_name_change.1/.2 never fire. **Fixed:** Accepted the eligible Congo country tags as alternatives in both name-change events.  
  Fix: `Wrap tag checks in OR = { original_tag = DOC original_tag = COG } (plus KAG for .2)`
- [x] `common/scripted_effects/IC_scripted_effects.txt:13181` (copy-paste) Guard flag IRAN_REV_59 is checked but IRAN_REV_51 is set, so news_event Iranian_Revolution.59 fires every tick in the date window. **Fixed:** Recorded the Iranian Revolution.59 guard when firing that news event.  
  Fix: `set_country_flag = IRAN_REV_59`
- [x] `common/scripted_effects/IC_scripted_effects.txt:14848` (copy-paste) Pakistan election setup writes the Sindh values to state 444 (Balochistan) instead of 443, so Balochistan's block overwrites them and Sindh is never initialised; repeated at 14895, 14966 and 15012. **Fixed:** Wrote Sindh election support to its own state in all four initialization paths.  
  Fix: `Use 443. in each '#443 #Sindh' block`
- [x] `common/scripted_effects/IC_scripted_effects.txt:15515` (copy-paste) Asian liberation revolt guards check XSM_Revolt/GXC_Revolt/YUN_Revolt but set XSM_revolt/GXC_revolt/YUN_revolt (15523, 15750, 15909); if flag names are case-sensitive each revolt re-spawns units and re-declares war every pulse. **Fixed:** Matched the three Asian liberation revolt flags to the casing already used by their guards.  
  Fix: `Make the set flag match the checked flag (XSM_Revolt, GXC_Revolt, YUN_Revolt)`
- [x] `common/scripted_effects/IC_scripted_effects.txt:17568` (always-false) has_global_flag = no_joh / joh_for_pm (17568, 17577) but events/AustraliaSkeleton.txt:2327/2338 set them as country flags, so ASTElection.19/.20 never fire. **Fixed:** Read both Joh election decision flags in Australia’s country scope.  
  Fix: `use has_country_flag (scope is tag = AST)`
- [x] `common/scripted_effects/IC_scripted_effects.txt:19270` (copy-paste) Verwoerd portrait guard checks SAF_Verwoerd_Portrait_60s but sets SAF__Portrait_60s, so the block reruns every pulse and clobbers the 70s portrait. **Fixed:** Recorded the correct one-time flag after applying Verwoerd’s 1960s portrait.  
  Fix: `set_country_flag = SAF_Verwoerd_Portrait_60s`
- [x] `common/scripted_effects/IC_scripted_effects.txt:19499` (copy-paste) Malan 90s portrait uses date > 1980.1.1 (same as 80s), so the 90s portrait applies in 1980 immediately after the 80s one. **Fixed:** Applied Malan’s 1990s portrait from 1990 rather than in the 1980s.  
  Fix: `date > 1990.1.1`

## common/scripted_effects/IMF_effects.txt

- [x] `common/scripted_effects/IMF_effects.txt:280` (copy-paste) IMF union pulse: policy_union_temp_3 branch removes and re-adds temp_3 (no-op), and the next branch with the identical limit (line 290) is unreachable, so unions never step down from level 3. **Already fixed:** The branch now has a single tier-three union downgrade that correctly applies tier two.  
  Fix: `Delete the 280-289 else_if block so the temp_3 -> temp_2 branch at 290 is reached.`

## common/scripted_effects/INO_Parliament.txt

- [x] `common/scripted_effects/INO_Parliament.txt:40` (copy-paste) Party 13 seat count is replaced by party 14's in indonesia_party_seats array. **Fixed:** Used the National People’s Party seat count for the thirteenth Indonesian parliament entry.  
  Fix: `Change to indonesia_party13_seats.`

## common/scripted_effects/INO_scripted_effects.txt

- [x] `common/scripted_effects/INO_scripted_effects.txt:1207` (var-unset) INO_Armed_Forces_Change sets persistent vars with set_variable_to_random but then divides temp vars of the same name, so the /10 never applies and the persistent *_TNI_Temp vars linger. **Fixed:** Generated four temporary TNI opinion rolls so their existing temporary divisions update the same variables.  
  Fix: `Use set_temp_variable_to_random for the four *_TNI_Temp variables (lines 1207-1222).`

## common/scripted_effects/IncomeGenerator.txt

- [ ] `common/scripted_effects/IncomeGenerator.txt:1637` (always-false) Space spending is gated on country flag Space_Program_Active, which is never set anywhere in the mod, so space expenditure/slider cost is always zero. **Deferred:** The only Space_Program_Active consumers are the budget and its preview. Space-project participation has no agreed equivalent flag or eligibility trigger.

## common/scripted_effects/IncomeGenerator_ideas_and_flags.txt

- [x] `common/scripted_effects/IncomeGenerator_ideas_and_flags.txt:192` (typo) Efficiency caps put `else` inside the `if` body instead of after it, so the 0.2 cap branch never runs (six occurrences). **Fixed:** Made all six spending-efficiency cap alternatives siblings of the primary checks.  
  Fix: `Move each `else = { ... }` block outside the closing brace of its preceding `if`.`

## common/scripted_effects/Indochina_Test_Effects.txt

- [x] `common/scripted_effects/Indochina_Test_Effects.txt:5051` (scope) Phase-setting test effects read the struggle membership arrays from each iterated country instead of FRA, so the every_country limit is always false and no country gets its phase idea refreshed. **Fixed:** Read the five Indochina membership arrays from their FRA owner in the phase test effects.  
  Fix: `Prefix all five arrays with FRA. in each block, e.g. is_in_array = { FRA.StruggleInvolvedNationsIndochinaCommunist = THIS.id } (and the same for ProFrance, ProIndependence, Kuomintang and ProEthnic).`
- [x] `common/scripted_effects/Indochina_Test_Effects.txt:6338` (scope) The southern-victory setup tries to hand 1761 to VIE but runs transfer_state inside VIN scope, so VIN transfers a state it already owns to itself and nothing changes. **Fixed:** Transferred state 1761 into South Vietnam’s scope in the southern-victory test.  
  Fix: `Replace `VIN = { transfer_state = 1761 }` with `transfer_state = 1761` so it runs in VIE scope.`
- [x] `common/scripted_effects/Indochina_Test_Effects.txt:6354` (scope) test_indochina_bypass_liberator_focus checks has_focus_tree in the caller's scope instead of VIE's, so it does nothing unless the console runs it as VIE. **Fixed:** Checked South Vietnam’s focus tree from VIE scope so the test is callable from any tag.  
  Fix: `Change the limit to: country_exists = VIE VIE = { has_focus_tree = VIE_50s_Bao_Dai }`

## common/scripted_effects/Initialization.txt

- [x] `common/scripted_effects/Initialization.txt:774` (typo) Misspelled variable ReligionChristianityOthodoxTotal is never set, so the Catholic branch never compares against Orthodox. **Fixed:** Compared Catholic and Orthodox population using the defined Orthodox variable.  
  Fix: `ReligionChristianityOthodoxTotal -> ReligionChristianityOrthodoxTotal`
- [x] `common/scripted_effects/Initialization.txt:803` (copy-paste) major_religion_placeholder compares against ReligionNautralistTotal (never set anywhere) instead of ReligionChineseSalvationistTotal in 27 branches. **Fixed:** Compared majority religions with the real Chinese Salvationist population variable.  
  Fix: `Replace every ReligionNautralistTotal in major_religion_placeholder with ReligionChineseSalvationistTotal (and drop the self-comparison in the Chinese Salvationist branch).`
- [x] `common/scripted_effects/Initialization.txt:8812` (typo) add_to_array targets 'country_politics_list^i' (an element ref with an unset index) instead of the array, so SWK/NBO never get politics tab 28. **Fixed:** Appended the politics view entry to the array rather than an unset indexed slot.  
  Fix: `add_to_array = { country_politics_list = 28 }`

## common/scripted_effects/JAP_GetJapanesePercentages.txt

- [x] `common/scripted_effects/JAP_GetJapanesePercentages.txt:189` (typo) add_to_variable has a bare '-' as its value, a malformed statement in GetJapaneseApprovalPercentages. **Fixed:** Removed the malformed no-op add in the Japanese approval total.  
  Fix: `Delete the line (or replace '-' with 0 like its neighbours).`

## common/scripted_effects/JAP_scripted_effects.txt

- [x] `common/scripted_effects/JAP_scripted_effects.txt:302` (copy-paste) JAP_Infrastructure_Development's tech-bonus tier checks the Agricultural variable instead of the Infrastructure one. **Fixed:** Used the infrastructure development score for the infrastructure research bonus.  
  Fix: `check_variable = { JAP_Infrastructure_Development > 0.7 }`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:311` (typo) Political power reward is written as a variable add, so it creates a variable named add_political_power and gives no PP. **Fixed:** Granted the infrastructure reward as political power rather than writing an unrelated variable.  
  Fix: `add_political_power = 50`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:618` (other) In the top four JAP_Economic_Development tiers (=1, >0.9, >0.8, >0.7), money_to_gain is set but add_money_with_tooltip_effect is never called, so the best tiers pay nothing while the lower tiers do pay. **Fixed:** Paid the existing cash amounts for all four top Japanese economic development tiers.  
  Fix: `Add add_money_with_tooltip_effect = yes to the branches at lines 618, 622, 626 and 630.`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:968` (var-unset) LDP_fac_balancer_for_BOP_var is only ever added to and never reset, so the balance-of-power value grows on every call. **Fixed:** Recomputed the LDP balance-of-power value from its first faction each time.  
  Fix: `Change line 968 to set_variable = { LDP_fac_balancer_for_BOP_var = LDP_fac_support_Tokakai_var }`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:992` (copy-paste) Add_LDP_fac_support_Kochikai/Shuzankai/Bancho/Shunjukai_var all set target = 1, so LDP_fac_var_balancer always runs the Tokakai branch and rebalances using the wrong (zero) temp variable. **Fixed:** Sent each LDP faction update to its own balance target.  
  Fix: `Set target = 2 (Kochikai, l.992), 3 (Shuzankai, l.1003), 4 (Bancho, l.1014), 5 (Shunjukai, l.1025).`
- [ ] `common/scripted_effects/JAP_scripted_effects.txt:1586` (dead-end) JAP_LDP_faction_swap_effect needs JAP_HONRYU_NEW_LEADER or JAP_BORYU_NEW_LEADER, but no file sets either flag, so neither branch can ever run. **Deferred:** The Honryū and Boryū new-leader flags have no active setter, and no Japanese leadership transition identifies which event should set either flag.
- [x] `common/scripted_effects/JAP_scripted_effects.txt:9555` (other) In JAP_cabinet_approval_increase_0/_1, the raw 1.5-5 roll is passed into add_popularity without the 0.1 scaling that the decrease effects use, so popularity jumps by 150-500%. **Fixed:** Scaled both Japanese approval-derived popularity increases to match the existing decrease effects.  
  Fix: `Add multiply_variable = { JAP_Party_Popularity_Balance_var = 0.1 } after lines 9561 and 9581.`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:9662` (typo) Misspelled variable name in the nationalist branch, so a nationalist government gets 0 popularity change. **Fixed:** Used the valid popularity variable in the Japanese nationalist branch.  
  Fix: `popularity = JAP_Party_Popularity_Balance_var`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:10191` (scope) The percent values are divided with divide_temp_variable on names that are permanent variables, so the permanent value is never divided. The line graph then gets 0-100 instead of 0-1, and y_position (x80+10) goes off the chart. **Fixed:** Converted persistent Japanese election chart series to fractions before drawing them.  
  Fix: `Use divide_variable instead of divide_temp_variable for all 30 JAP_line_graph_N_percent_var lines.`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:11548` (copy-paste) JAP_Rightist_Unrest_01_increase clamps the Leftist unrest level instead of the Rightist one, so Rightist unrest can go above 5. **Fixed:** Clamped the rightist unrest variable after increasing rightist unrest.  
  Fix: `var = JAP_Rightist_Unrest_Level`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:11889` (copy-paste) Add_JAP_Peace_Deal_Mission_support_SOV_var and _JAP_var both set target = 1, so the calculator always runs the USA branch and the SOV/JAP rebalancing branches never run. **Fixed:** Selected the Soviet and Japanese balance targets for their own peace mission updates.  
  Fix: `target = 2 at line 11889 (SOV), target = 3 at line 11900 (JAP).`
- [x] `common/scripted_effects/JAP_scripted_effects.txt:12025` (typo) The ideology is capitalised 'Socialist', but the ideology is 'socialist' everywhere else (e.g. set_party_name ideology = socialist at line 12040), so these lines miss the socialist party. **Fixed:** Used the defined lowercase socialist ideology key when consolidating Japan’s socialist parties.  
  Fix: `Replace 'Socialist' with 'socialist' on lines 12025, 12031 and 12032.`

## common/scripted_effects/KMT_China_scripted_effects.txt

- [x] `common/scripted_effects/KMT_China_scripted_effects.txt:64` (other) In CHI_new_major_defense the else_if chain sits inside the first if's body instead of after it, so only the CHI_disorganized_military tier ever changes. The same mistake appears in CHI_new_minor_defense (140), CHI_new_minor_loss (216), CHI_new_major_loss (292), minor_CCW_KMT_defense (366) and major_CCW_KMT_defense (420). **Fixed:** Made all six Chinese Civil War military-tier chains resolve as sibling if and else-if branches.  
  Fix: `Close the if right after its swap_ideas block (move the '}' at 127/203/279/355/408/459 up to just after the first swap_ideas) so the else_ifs are siblings of the if.`

## common/scripted_effects/MLA_scripted_effects.txt

- [x] `common/scripted_effects/MLA_scripted_effects.txt:50` (other) The else for loading the legacy naval OOB is nested inside the if body, so SWK gets no naval OOB without Man the Guns. **Fixed:** Loaded Sarawak’s legacy naval order of battle from a valid else branch when Man the Guns is unavailable.  
  Fix: `Move else = { load_oob = "SWK_1949_naval_legacy" } outside the closing brace of the if.`
- [x] `common/scripted_effects/MLA_scripted_effects.txt:761` (other) Fall_Of_Malaya makes MLA annex MAL first, then scopes into MAL (796) and every_country original_tag = MAL (815) after MAL no longer exists. **Fixed:** Transferred Malayan leaders and sent the existing Malaya defeat event before the annexation removes MAL’s country scope.  
  Fix: `Move the MAL = { ... } block and the MLA_Victory.2 every_country loop before the MLA annex_country.`

## common/scripted_effects/Morrocco_Faction_UI.txt

- [x] `common/scripted_effects/Morrocco_Faction_UI.txt:277` (always-true) The warlord civil-war guards use NOT = { A B } (NAND), so a warlord that is integrated or rebelled (only one flag set) still spawns a civil war. Repeats at 300, 323, 346, 369, 392 and 415. **Refuted:** In Hearts of Iron IV a multi-trigger NOT is NOR. The warlord guard already fails if either integration or rebellion is present.  
  Fix: `Split into NOT = { has_country_flag = X_INTEGRATED } NOT = { has_country_flag = X_REBELLION } (or NOT = { OR = { ... } }).`

## common/scripted_effects/PRC_49_66_scripted_effects.txt

- [x] `common/scripted_effects/PRC_49_66_scripted_effects.txt:142` (always-true) The NAND NOT block means that at PRC_50s_Administration_Integration_5 the fallback adds Integration_1 alongside _5. The same bug is at 1081 (eastern_bloc_integration_7 gets _1 added) and 1161 (Economic_cooperation_8 gets the base idea added). **Refuted:** In Hearts of Iron IV a multi-trigger NOT is NOR. Each fallback already requires the absence of all prior integration ideas.  
  Fix: `Use NOT = { OR = { has_idea = ..._1 ... has_idea = ..._5 } } (and the same at 1081 and 1161).`
- [x] `common/scripted_effects/PRC_49_66_scripted_effects.txt:848` (always-false) PRC_transitional_period_policy_preference is clamped to 0..100 but the level checks expect -100..100, so levels 1-3 can never be reached and focus subtractions (Shared_Focuses 1422) are wiped out. **Fixed:** Allowed negative PRC transition scores to reach the three negative preference tiers.  
  Fix: `Change min = 0 to min = -100.`

## common/scripted_effects/PRC_70s_scripted_effects.txt

- [x] `common/scripted_effects/PRC_70s_scripted_effects.txt:345` (copy-paste) xinan_contribute checks whether PRC owns state 1132 but then applies the modifier to 434 instead of 1132. **Fixed:** Applied the Xinan contribution to state 1132, matching the ownership condition.  
  Fix: `Change 434 = { to 1132 = { at line 345.`
- [x] `common/scripted_effects/PRC_70s_scripted_effects.txt:542` (var-unset) chinese_five_year_plan_finish overwrites its computed remainder with FYP_progress_full, which is never set anywhere, then subtracts that unset variable, so SPC_workcapacity is never reduced. **Fixed:** Reduced PRC work capacity by the computed unfinished portion of the Five-Year Plan.  
  Fix: `Delete line 542 and subtract FYP_progress_full_temp: subtract_from_variable = { SPC_workcapacity = FYP_progress_full_temp }.`

## common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt

- [x] `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1298` (typo) Officer initiative is added to PRC_class_Officer_einitiative_factor, but the dynamic modifier reads PRC_class_initiative_factor, so the bonus never applies. **Fixed:** Applied officer initiative through the class initiative variable used by the dynamic modifier.  
  Fix: `add_to_variable = { PRC_class_initiative_factor = PRC_Military_Officer_einitiative_factor }`
- [x] `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1317` (typo) Soldier attrition is added to PRC_class_army_attrition, but the dynamic modifier reads PRC_class_attrition. **Fixed:** Applied soldier attrition through the class attrition variable used by the dynamic modifier.  
  Fix: `add_to_variable = { PRC_class_attrition = PRC_Soldier_attrition }`
- [x] `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1436` (copy-paste) The Petty Bourgeoisie branch (v = 9) adds the National Bourgeoisie variables instead of its own, so its computed office_park, research_speed and start_efficiency values are never used and the National Bourgeoisie bonuses are counted twice. **Fixed:** Applied the three computed petty-bourgeois class bonuses and stopped adding national-bourgeois industry modifiers twice.  
  Fix: `Replace 1436-1440 with add_to_variable lines for PRC_class_office_park_income_bonus = PRC_Petty_Bourgeoisie_office_park_income_bonus, PRC_class_research_speed_factor = PRC_Petty_Bourgeoisie_research_speed_factor and PRC_class_production_factory_start_efficiency_factor = PRC_Petty_Bourgeoisie_production_factory_start_efficiency_factor.`

## common/scripted_effects/PRC_scripted_effects.txt

- [x] `common/scripted_effects/PRC_scripted_effects.txt:37` (copy-paste) PRC_Lose_CCW removes CHI_Inflation_small2 twice and never removes CHI_Inflation_small4. **Fixed:** Removed the fourth Chinese inflation idea when the PRC loses the civil war.  
  Fix: `Change the second remove_ideas = CHI_Inflation_small2 (line 37) to CHI_Inflation_small4.`
- [x] `common/scripted_effects/PRC_scripted_effects.txt:296` (always-true) NOT = { tag = GRE tag = TUR tag = YUG } is a NAND and is always true, so the white peace hits every enemy, including the three tags it is meant to exclude. **Refuted:** Hearts of Iron IV’s NOT already excludes any matching GRE, TUR or YUG tag. Multiple children have NOR semantics.  
  Fix: `NOT = { OR = { tag = GRE tag = TUR tag = YUG } }, or three separate NOT tag blocks.`
- [x] `common/scripted_effects/PRC_scripted_effects.txt:577` (always-false) Inside CHI every_owned_state the limit is_owned_by = PRC is never true, so no state gets CHI as a contested owner. **Fixed:** Marked transferred Chinese Civil War states as contested by the ROC after transfer to the PRC.  
  Fix: `Probably intended PRC = { every_owned_state = { add_contested_owner = CHI } }, or run it after the transfer_state_to = PRC block below and iterate every_state with is_owned_by = PRC.`

## common/scripted_effects/Pensions.txt

- [x] `common/scripted_effects/Pensions.txt:16` (always-true) At the top tier (increased_pensions_3), increase_pensions falls into 'NOT has increased_pensions' and adds increased_pensions alongside _3, so the else (+100 PP) can never run. **Fixed:** Granted political power at maximum pensions instead of stacking the base pension idea.  
  Fix: `Add a first branch: if = { limit = { has_idea = increased_pensions_3 } add_political_power = 100 }, and turn the rest into else_ifs.`

## common/scripted_effects/RUS_Election_Effects.txt

- [x] `common/scripted_effects/RUS_Election_Effects.txt:25` (other) Initial fundraising reads Rus_Fundraising_Score^<Name>_Position_Slot where the slot is Rus_Canidates^num (1-based), one past the candidate's own entry, so it reads out of range (0) or the wrong candidate's score. This affects every *_Campaign_Launch and *_Runoff_1991 effect. **Fixed:** Read each Russian candidate’s initial fundraising score from its zero-based array position while preserving the existing support slot indexing.  
  Fix: `After setting <Name>_Position_Slot, add add_to_variable = { <Name>_Position_Slot = -1 } (Position, which indexes Canidate_Support, is intentionally 1-based).`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:169` (always-true) Confirms Phase 1: rus_election_map_generated is never set, so the NOT guard is always true and the full map regenerates on every candidate launch after the first. **Fixed:** Recorded initial Russian campaign-map generation and cleared the flag when starting the next election round.
- [x] `common/scripted_effects/RUS_Election_Effects.txt:993` (var-unset) Regional_total_rus_election_support is never reset to 0, so it keeps growing across calls and later polls/results divide by an inflated total. **Fixed:** Reset each region’s total Russian candidate support before summing the current poll or result.  
  Fix: `Add set_variable = { Regional_total_rus_election_support = 0 } at the top of the every_owned_state body at lines 982 and 2319.`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:1582` (copy-paste) April branch sets month to 7 instead of 4 in Calender_Function_Test_RUS (same at 1744 and 1904). **Fixed:** Set the April month number correctly in all three Russian media calendar branches.  
  Fix: `Change the value to 4 at lines 1582, 1744 and 1904.`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:2200` (var-unset) Weekly fundraising reads Rus_Fundraising_Score^i inside a for_loop_effect whose loop variable is v, so i is unset and every candidate uses the wrong score. **Fixed:** Read the weekly fundraising score at the Russian candidate loop’s v index.  
  Fix: `Use Rus_Fundraising_Score^v.`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:2575` (copy-paste) RUS_First_Place_Value is read with RUS_Winner_Index (stale or unset, it is only set later in the >0.499 branch) instead of the RUS_First_Place_Index computed just above. **Fixed:** Read the first-place candidate from the index just computed for first place.  
  Fix: `Rus_Canidates^RUS_First_Place_Index`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:3435` (copy-paste) Zhirinovsky runoff launch multiplies Ryzhkov's support slot instead of Zhirinovsky's. **Fixed:** Applied the 2.75 multiplier to Zhirinovsky’s own runoff support slot.  
  Fix: `Canidate_Support^ROOT.Zhirinovsky_Position`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:3516` (cancel-out) Tuleyev runoff deviation-2 branch multiplies support by 2.5, then immediately overwrites it with set_variable, so the multiplier has no effect (the other branches set first, then multiply). **Fixed:** Applied Tuleyev’s deviation-two multiplier after setting his state runoff support.  
  Fix: `Swap the order: set_variable first, then multiply_variable.`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:3823` (cancel-out) Bakatin runoff launch ends with set_variable Canidate_Support = 2 for every state, overwriting all of the per-deviation randomisation and bonuses above. Also, in deviation branches 4-8 (3734-3814) the add_to_variable bonus comes before set_variable, so it is lost. **Fixed:** Preserved Bakatin’s randomized runoff support by applying deviation bonuses after the base values and removing the final overwrite.  
  Fix: `Remove the set_variable at 3823-3825 and move each add_to_variable after its set_variable in branches 4-8.`
- [x] `common/scripted_effects/RUS_Election_Effects.txt:4044` (other) The clear effect resets Canidate_Support^0-5 and ^7-9 but skips ^6, and never clears Rus_Charsima_Score, Rus_Stamina_Score, Rus_Fundraising_Score or Rus_Campaign_Funds, so the runoff relaunch appends to stale arrays and the indices no longer line up with Rus_Canidates. **Fixed:** Reset all candidate-stat arrays and the omitted sixth state support slot before the Russian runoff.  
  Fix: `Add set_variable = { Canidate_Support^6 = 0 } and clear_array the Rus_Charsima_Score, Rus_Stamina_Score, Rus_Fundraising_Score and Rus_Campaign_Funds arrays.`

## common/scripted_effects/SIA_scripted_effects.txt

- [x] `common/scripted_effects/SIA_scripted_effects.txt:237` (always-false) Phibun/Phao/Sarit_Action_Count are checked against 10 and reset, but nothing in the mod ever increments them, so the reset branch never fires. **Fixed:** Counted each resolved Phibun, Phao and Sarit action so that the existing tenth-action reset can run.
- [x] `common/scripted_effects/SIA_scripted_effects.txt:1036` (other) The separatist pulse passes each culture's current Thaification progress as the change amount, so SIA_Change_Thaificiation_Progress doubles progress every pulse instead of adding the rate. **Fixed:** Advanced Thaification by each culture’s existing rate rather than adding its accumulated progress.  
  Fix: `Use THIS.SIA_Separatist_Culture_Group_Thaification_Rate^v as the change amount.`

## common/scripted_effects/SOV_scripted_effects.txt

- [x] `common/scripted_effects/SOV_scripted_effects.txt:35` (other) improve_healthcare at level 20 adds PP, then falls through the separate if/else_if chain into the final else, which sets healthcare to 0. **Fixed:** Kept top-tier Soviet healthcare intact after awarding political power.  
  Fix: `Change the second `if` at line 41 to `else_if` so it chains onto the level-20 check.`

## common/scripted_effects/Space_Equipment_Effects.txt

- [x] `common/scripted_effects/Space_Equipment_Effects.txt:230` (copy-paste) Solid Core Nuclear propulsion reuses propulsion_id 23, which Nuclear Pulse Sail already uses (line 222); id 22 is never used and Inertial Confinement Fusion Pulse jumps to 33. **Fixed:** Assigned the unused option ID 22 to Solid Core propulsion and kept the existing pulse sail ID. The later upstream space-system redesign removes this legacy script; the final integration preserves that removal.  
  Fix: `line 216 propulsion_id = 22; line 222 propulsion_id = 23 (unchanged); renumber the nuclear-thermal block so it has no duplicates, or ICF = 22 and Pulse Sail = 23 with Solid Core given a free id such as 33`

## common/scripted_effects/UN_Scripted_Effects.txt

- [x] `common/scripted_effects/UN_Scripted_Effects.txt:528` (dead-end) Membership resolution (action 17) fires news_event UN_RESOLUTION.50, which is not defined, when the WIP content rule is on. **Fixed:** Defined and localized the membership vote news event that fires when WIP UN content is enabled.

## common/scripted_effects/UN_Voting.txt

- [x] `common/scripted_effects/UN_Voting.txt:312` (other) The monthly infamy 'decay' subtracts -0.25, which adds 0.25 badboy every month to every country instead of decaying it. **Fixed:** Decayed UN infamy by a quarter point each update and kept the resulting score nonnegative.  
  Fix: `subtract_from_variable = { badboy = 0.25 } (and clamp after the additions)`

## common/scripted_effects/USA_1980s_scripted_effects.txt

- [x] `common/scripted_effects/USA_1980s_scripted_effects.txt:292` (copy-paste) setup_USA_Modern_Racial_Discrimination adds War_on_Drugs_Modifier instead of the racism modifier, so the RACISM_* variables it sets are never applied. **Fixed:** Applied the modern racial discrimination dynamic modifier to its own setup variables.  
  Fix: `modifier = USA_racial_discrimination_dynamic_modifier`

## common/scripted_effects/USA_Indochina_Effects.txt

- [ ] `common/scripted_effects/USA_Indochina_Effects.txt:111` (copy-paste) USA_indochina_negotiating_table_push gives 175 points in every branch, so the phase-based tiering the comment describes does nothing. **Deferred:** The comment describes stronger support in later negotiation phases, but the only implemented values are 175 throughout. The thresholds and intended alternative amounts are unspecified.

## common/scripted_effects/USA_congress_bill_queue.txt

- [x] `common/scripted_effects/USA_congress_bill_queue.txt:235` (copy-paste) Food_Security_Act_Vote bill is gated on the previous line's Desalinization flag instead of its own flag. **Fixed:** Use the Food Security Act flag for both decision visibility and automatic introduction.  
  Fix: `has_country_flag = Food_Security_Act_Vote`
- [x] `common/scripted_effects/USA_congress_bill_queue.txt:246` (copy-paste) Medicare_Part_L_Act_Vote bill is gated on the previous line's Repeal_the_Domestic_Automanufacturing_Content_Act_Vote flag. **Fixed:** Queued Medicare Part L Act from its own activation flag.  
  Fix: `has_country_flag = Medicare_Part_L_Act_Vote`
- [x] `common/scripted_effects/USA_congress_bill_queue.txt:277` (copy-paste) Amtrak_Restoration_Act_Vote bill is gated on the previous line's School_Voucher_Choice_Act_Vote flag. **Fixed:** Queued Amtrak Restoration Act from its own activation flag.  
  Fix: `has_country_flag = Amtrak_Restoration_Act_Vote`
- [x] `common/scripted_effects/USA_congress_bill_queue.txt:336` (copy-paste) Vietnam_Veterans_Benefits_Act_Vote bill is gated on Gramm_Rudman_Hollings_Balanced_Budget_Act_Vote (copied from line 330). **Fixed:** Queued Vietnam Veterans Benefits Act from its own activation flag.  
  Fix: `has_country_flag = Vietnam_Veterans_Benefits_Act_Vote`

## common/scripted_effects/VIE_Effects.txt

- [x] `common/scripted_effects/VIE_Effects.txt:711` (copy-paste) The currentMoney > 15 check clears Ten_Money_Requirement_NOT_MET instead of Fifteen_Money_Requirement_NOT_MET, so the Fifteen flag can never be cleared once set. **Fixed:** Cleared the fifteen-money requirement flag once the treasury threshold is met and put its failure branch in the right scope.  
  Fix: `Change line 711 to clr_country_flag = Fifteen_Money_Requirement_NOT_MET`
- [x] `common/scripted_effects/VIE_Effects.txt:1287` (always-false) The second OR branch of VIE_fulro_uprising_tick requires FUL to have country flag rise_furlo, which is never set anywhere in the mod, so the existing-FUL path to the FULRO uprising can never fire. **Fixed:** Used the existing FULRO placeholder checks to recover the already-created uprising, removing the stale flag with no setter.

## common/scripted_effects/VIN_Effects.txt

- [x] `common/scripted_effects/VIN_Effects.txt:410` (other) VIN_release_ho_chi_minh_party_role never removes Ho's ho_chi_minh_thought_socdem leader role, though VIN_party_role_ho_chi_minh grants it under a Social_Democratic government. **Fixed:** Removed Ho Chi Minh’s Social Democratic leader role alongside his other roles when replacing him.  
  Fix: `Add `if = { limit = { has_ideology = ho_chi_minh_thought_socdem } remove_country_leader_role = { ideology = ho_chi_minh_thought_socdem } }` inside VIN_Ho_Chi_Minh = { } in VIN_release_ho_chi_minh_party_role.`
- [x] `common/scripted_effects/VIN_Effects.txt:1289` (other) Xiangqi horse 'leg' (blocking) square is computed and assigned to the check vars, then immediately overwritten by the target square, so horse moves are never blocked (same in all 8 directions, government and reformist). **Fixed:** Checked every government and reformist Xiangqi horse’s leg square before evaluating its destination.  
  Fix: `Wrap each direction like the elephant: after setting check vars to the leg square, `if = { limit = { NOT = { xiangqi_is_square_occupied = yes } } <set check vars to target; existing bounds/friendly check; add_legal_move> }`.`

## common/scripted_effects/WAR_on_actions_scripted_effects.txt

- [x] `common/scripted_effects/WAR_on_actions_scripted_effects.txt:121` (typo) set_autonomy uses `autonomous_state` instead of `autonomy_state` throughout the file, so AZK/KUR/PER/IRQ subject status is never set as intended. **Refuted:** The installed vanilla game uses autonomous_state directly inside live set_autonomy effects, including Japan’s imperial protectorate decisions.  
  Fix: `Rename `autonomous_state` to `autonomy_state` at lines 121, 126, 207, 273, 345.`

## common/scripted_effects/WGR_scripted_effects.txt

- [x] `common/scripted_effects/WGR_scripted_effects.txt:228` (other) normalize_spd_faction_support divides each influence by the total (giving a 0-1 share) and then rounds, so both values collapse to 0 or 1. **Fixed:** Rounded the normalized SPD faction influences in percentage units expected by the UI.  
  Fix: `Add `multiply_variable = { Ollenhauer_Influence = 100 }` and `multiply_variable = { Franke_Influence = 100 }` before the round_variable lines.`

## common/scripted_effects/WW3_Europe_Scripted_Effects.txt

- [x] `common/scripted_effects/WW3_Europe_Scripted_Effects.txt:58` (copy-paste) poland_killed (American spoils) puts Poland into the Soviet sphere while also adding it to the US faction and NATO. **Fixed:** Placed American-aligned postwar Poland in the US sphere alongside its NATO membership.  
  Fix: `Change `New_sphere_leader = SOV` to `New_sphere_leader = USA` at line 58.`
- [x] `common/scripted_effects/WW3_Europe_Scripted_Effects.txt:263` (typo) set_autonomy uses `autonomous_state` instead of `autonomy_state`, so the SUR/ALE/BRA colony and protectorate setups do not apply. **Refuted:** The installed vanilla game uses autonomous_state inside live set_autonomy effects, including Japan’s protectorate and Slovakia’s autonomy outcomes.  
  Fix: `Rename `autonomous_state` to `autonomy_state` at all listed lines.`
- [x] `common/scripted_effects/WW3_Europe_Scripted_Effects.txt:327` (copy-paste) luxembourg_killed sets BEL_Capped instead of LUX_Capped, so the LUX_Capped check in SOV_WW3_1950s.txt:623 is never met by Luxembourg. **Fixed:** Set Luxembourg’s own capitulation flag for the Soviet World War III focus checks.  
  Fix: `Change to `set_country_flag = LUX_Capped`.`
- [x] `common/scripted_effects/WW3_Europe_Scripted_Effects.txt:1156` (cancel-out) andorra_killed sets the pre-1953 MGB party name and then always overwrites it with the KGB name. **Fixed:** Kept Andorra’s pre-1953 MGB party name and used the KGB name in the alternative branch.  
  Fix: `Wrap the KGB set_party_name in an `else = { }` after the date-limited if.`

## common/scripted_effects/YUG_scripted_effects.txt

- [x] `common/scripted_effects/YUG_scripted_effects.txt:390` (var-unset) In YUG_calculate_ethnic_opinion_factor, the below-50 branch computes yug_<ethnic>_opinion2 but never uses it, and instead multiplies a factor variable that has not been set yet. **Fixed:** Initialized every below-50 Yugoslav opinion factor from its computed low-opinion value before applying the existing impact.  
  Fix: `In each below-50 branch, add `set_temp_variable = { YUG_<x>_opinion_factor = yug_<x>_opinion2 }` before the multiply by impact2.`

## common/scripted_effects/Yugoslavia_Regional_Economic_Funding.txt

- [x] `common/scripted_effects/Yugoslavia_Regional_Economic_Funding.txt:144` (copy-paste) agriculture_I and logistics_XII are each counted twice in every regional GDP block, which double-applies their bonus. **Fixed:** Counted duplicated farm and logistics technologies only once in each affected Yugoslav regional GDP calculation.  
  Fix: `Remove the duplicate agriculture_I check (lines 142-147) and the duplicate logistics_XII check (213-218 or 273-278) in each block; replace them with the intended next tiers if those exist.`
- [x] `common/scripted_effects/Yugoslavia_Regional_Economic_Funding.txt:1408` (copy-paste) gdp_calculation_montenegro reads state 106 (Skopje), the same state as gdp_calculation_macedonia, instead of a Montenegrin state. **Fixed:** Calculated Montenegrin regional GDP from Boka Kotorska and Zeta instead of Skopje.  
  Fix: `Replace state 106 with the Montenegrin state(s), e.g. 105 and/or 1485.`

## common/scripted_effects/arab_league_voting_scripted_effects.txt

- [x] `common/scripted_effects/arab_league_voting_scripted_effects.txt:99` (other) Monthly infamy calc subtracts a negative number, so it adds 0.25 badboy every month instead of decaying it. **Fixed:** Decayed Arab League infamy rather than increasing it and kept the score nonnegative.  
  Fix: `Change to `subtract_from_variable = { badboy = 0.25 }` (or `add_to_variable = { badboy = -0.25 }`).`

## common/scripted_effects/czecho.txt

- [x] `common/scripted_effects/czecho.txt:37` (var-unset) global_statistics resets every global total except global.resource_oil_total, which therefore keeps growing on every call. **Fixed:** Reset the global oil total alongside the other world statistics before summing current production.  
  Fix: `Add `set_variable = { global.resource_oil_total = 0 }` with the other resets.`

## common/scripted_effects/decolonization_scripted_effects.txt

- [x] `common/scripted_effects/decolonization_scripted_effects.txt:72` (dead-end) Cyprus (debug_decolon.20) is fired in fire_decolonization_immediate but is missing from fire_decolonization_historical, so it never fires in a normal game. **Fixed:** Scheduled Cyprus’s existing historical decolonization event for its August 1960 slot.  
  Fix: `Add `country_event = { id = debug_decolon.20 days = 4103 }  # Cyprus 1960-08-16` to the ENG block of fire_decolonization_historical.`

## common/scripted_effects/ic_senate_scripted_effects.txt

- [x] `common/scripted_effects/ic_senate_scripted_effects.txt:263` (copy-paste) The parliament_election_fptp meta_effect weights do not match their seat blocks, so several parties win seats weighted by another party's popularity. **Fixed:** Weighted every FPTP seat outcome by the party that actually receives its seat.  
  Fix: `Set ADD_SEAT_3 = Social_Democratic_pop, ADD_SEAT_4 = democratic_pop, ADD_SEAT_8 = islamism_pop, ADD_SEAT_10 = neutrality_pop, ADD_SEAT_11 = nationalism_pop, ADD_SEAT_12 = fascism_pop.`
- [x] `common/scripted_effects/ic_senate_scripted_effects.txt:446` (other) set_parliament_graphics appends to parliament_array but nothing ever clears it, so seats from every earlier election pile up. **Fixed:** Rebuilt the parliament graphics seat array from empty after each election.  
  Fix: `Add `clear_array = parliament_array` before the for_each_loop at line 440.`

## common/scripted_effects/operation_strat_effects.txt

- [x] `common/scripted_effects/operation_strat_effects.txt:116` (var-unset) The air infiltration score adds to temp var t without resetting it, so it inherits t = min_needed_operative_for_operations - 2 from line 70. **Fixed:** Initialize the temporary air-infiltration score from deployed aircraft before dividing it by ten.  
  Fix: `set_temp_variable = { t = num_deployed_planes }`
- [x] `common/scripted_effects/operation_strat_effects.txt:215` (scope) The score-lowering effects (multiply/set temp var) are placed inside limit blocks, where effects do not run, so finished operations are never penalised or cancelled. **Fixed:** Execute the score penalties after the completed-operation checks, and clear the selected operation when no positive score remains.  
  Fix: `Close each limit after num_finished_operations and move the multiply/set effects into the if body.`

## common/scripted_effects/parliament_sample_scripted_effects.txt

- [x] `common/scripted_effects/parliament_sample_scripted_effects.txt:36` (copy-paste) The partial sums are wrong: t2 starts from party1 (giving 2*P1) and t3 from party3, so the seat array is filled incorrectly. **Fixed:** Include the second party’s own seats in the cumulative array boundary.  
  Fix: `set_temp_variable = { t2 = SAMPLE_party2_seats } (keep t3 = SAMPLE_party3_seats)`

## common/scripted_effects/pie_chart_scripted_effects.txt

- [x] `common/scripted_effects/pie_chart_scripted_effects.txt:20` (typo) A stray backtick after the variable name makes the round target an invalid token, so tax_pop is never rounded. **Fixed:** Remove the stray backtick so rounding applies to tax_pop.  
  Fix: `round_temp_variable = tax_pop`

## common/scripted_effects/policy_focus_effects.txt

- [x] `common/scripted_effects/policy_focus_effects.txt:536` (cancel-out) increase_union_policy has a duplicate policy_union_temp_3 branch that can never be reached and would add and then remove the same idea. Union levels 4-6 cannot be increased. **Fixed:** Restore one-step union policy increases from levels 4, 5 and 6 and remove the duplicate level-3 branch.  
  Fix: `Make the first branch check policy_union_temp_6 -> 7 and add branches for 5 -> 6 and 4 -> 5, replacing the dead duplicate.`
- [x] `common/scripted_effects/policy_focus_effects.txt:574` (copy-paste) decrease_law_and_order_crisis level-6 branch removes level 4 instead of level 6, leaving both 6 and 5 active. **Fixed:** Remove PAK_Law_and_Order_Crisis_6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = PAK_Law_and_Order_Crisis_6`
- [x] `common/scripted_effects/policy_focus_effects.txt:620` (copy-paste) decrease_street_protests level-6 branch removes level 4 instead of 6. **Fixed:** Remove PAK_Street_Protests_6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = PAK_Street_Protests_6`
- [x] `common/scripted_effects/policy_focus_effects.txt:750` (copy-paste) decrease_Military_Unease level-6 branch removes Military_Unease4 instead of 6. **Fixed:** Remove Military_Unease6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = Military_Unease6`
- [x] `common/scripted_effects/policy_focus_effects.txt:780` (copy-paste) decrease_Military_Unease has no branch for the base Military_Unease level, and its Unease0 branch raises the level instead of lowering it. **Fixed:** Step from the base Military Unease idea down to level 0 instead of promoting level 0 back to the base idea.  
  Fix: `Change the limit to has_idea = Military_Unease, add_ideas = Military_Unease0, remove_ideas = Military_Unease`
- [x] `common/scripted_effects/policy_focus_effects.txt:798` (copy-paste) decrease_Free_Market_Economy level-6 branch removes level 4 instead of 6. **Fixed:** Remove Free_Market_Economy6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = Free_Market_Economy6`
- [x] `common/scripted_effects/policy_focus_effects.txt:894` (copy-paste) decrease_Inflation level-6 branch removes inflation_4 instead of inflation_6. **Fixed:** Remove inflation_6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = inflation_6`
- [x] `common/scripted_effects/policy_focus_effects.txt:941` (copy-paste) decrease_State_Directed_Economy level-6 branch removes level 4 instead of 6. **Fixed:** Remove State_Directed_Economy6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = State_Directed_Economy6`
- [x] `common/scripted_effects/policy_focus_effects.txt:1050` (copy-paste) decrease_Religous_Upheaval level-6 branch removes level 4 instead of 6. **Fixed:** Remove Religous_Upheaval6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = Religous_Upheaval6`
- [x] `common/scripted_effects/policy_focus_effects.txt:1160` (copy-paste) decrease_Weak_Coalition level-6 branch removes level 4 instead of 6. **Fixed:** Remove Weak_Coalition6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = Weak_Coalition6`
- [x] `common/scripted_effects/policy_focus_effects.txt:1254` (copy-paste) decrease_TUR_Bloated_Military_Bureaucracy level-6 branch removes level 4 instead of 6. **Fixed:** Remove TUR_Bloated_Military_Bureaucracy6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = TUR_Bloated_Military_Bureaucracy6`
- [x] `common/scripted_effects/policy_focus_effects.txt:1541` (copy-paste) decrease_divided_national_assembly level-6 branch removes level 4 instead of 6. **Fixed:** Remove Divided_National_Assembly6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = Divided_National_Assembly6`
- [x] `common/scripted_effects/policy_focus_effects.txt:1679` (copy-paste) decrease_national_strikes level-6 branch removes level 4 instead of 6. **Fixed:** Remove PAK_National_Strikes_6 when it is replaced by level 5, leaving a single active tier.  
  Fix: `remove_ideas = PAK_National_Strikes_6`
- [x] `common/scripted_effects/policy_focus_effects.txt:2361` (typo) normalize_pakistan_election_information uses '>' in add_to_variable, so PPP_Support is never added to the total (repeated in all six state blocks). **Fixed:** Include PPP support in the calculated total for each of the six election states.  
  Fix: `add_to_variable = { total_party_support = PPP_Support }`
- [x] `common/scripted_effects/policy_focus_effects.txt:2368` (other) The normalization divides total_party_support by itself and then by each party, instead of dividing each party's support by the total. No party share is ever normalized (repeated in all six state blocks). **Fixed:** Divide each of the six party shares by the total in its state. Skip normalization when the total is zero.  
  Fix: `Remove the self-divide and change each line to divide_variable = { <Party>_Support = total_party_support }`

## common/scripted_effects/pvi_rework.txt

- [x] `common/scripted_effects/pvi_rework.txt:63` (typo) The averaging divides nonexistent variables (current_pvi_dem etc.) instead of the current_pvi_*_share vars it just summed. **Fixed:** Average the four accumulated PVI share variables rather than similarly named unused variables.  
  Fix: `divide_variable = { 371.current_pvi_dem_share = 2 } (and likewise for gop/aip/pro)`

## common/scripted_effects/yard_casualty_script.txt

- [x] `common/scripted_effects/yard_casualty_script.txt:54` (typo) The digit-search loop sets temp var 'break', but the loop's break variable is 'b' and the inner for_loop_effect has no break, so the loop never stops at the matching digit and later iterations overwrite it. **Fixed:** Connect the inner digit-search loop to its break variable so later iterations cannot overwrite the matched digit.  
  Fix: `Add break = break to the inner for_loop_effect (or set_temp_variable = { b = 1 } with break = b on that loop).`

## common/scripted_guis/Arab_League_gui.txt

- [x] `common/scripted_guis/Arab_League_gui.txt:393` (always-false) Denounce action checks has_variable = arab_league_member, but membership is a country flag; the variable is never set, so members never get the opinion penalty. **Fixed:** Apply denouncement opinion penalties to members identified by the league’s membership flag.  
  Fix: `has_country_flag = arab_league_member (and move it into every_country limit)`
- [x] `common/scripted_guis/Arab_League_gui.txt:1724` (dead-end) 'Embargo arab state' (option 12) only sets the action when the player meets war/badboy conditions, and never populates arab_league_option_country_list, so no target can ever be chosen and the proposal can't be submitted. **Fixed:** Populate the embargo resolution’s country picker with other league members after the proposer meets the existing eligibility checks.

## common/scripted_guis/COMECON.txt

- [x] `common/scripted_guis/COMECON.txt:69` (copy-paste) Dockyard decrease_rental multiplies cost by 1.2 while increase uses 1, so price display diverges after +/- clicks (factory uses 1/1, arms 1.2/1.2). **Fixed:** Use the same dockyard rental price multiplier in both quantity controls.  
  Fix: `make both multipliers the same`
- [x] `common/scripted_guis/COMECON.txt:429` (typo) Build_Farm enabled check uses Soviet_building_Farms but the flag set is Soviet_Building_Farms, so the farm investment can be spammed. **Fixed:** Check the exact cooldown flag set by the farm investment.  
  Fix: `has_country_flag = Soviet_Building_Farms`
- [x] `common/scripted_guis/COMECON.txt:448` (always-true) Emphasis buttons use NOT = { has_idea A has_idea B has_idea C has_idea D } (NAND), true unless the target has all four ideas, so emphases can be stacked; same at 494, 540, 586. **Fixed:** Disable each emphasis button when the target already has any of the four development emphases.  
  Fix: `wrap the has_idea lines in OR = { ... } inside the NOT (lines 448, 494, 540, 586)`
- [x] `common/scripted_guis/COMECON.txt:531` (copy-paste) Seize_Factory enabled check tests Seized_Arms_Factory instead of Seized_Factory (copied from Seize_Arms), so the factory seize cooldown is ignored. **Fixed:** Use the civilian-factory seizure cooldown for the civilian-factory button.  
  Fix: `NOT = { has_country_flag = Seized_Factory }`
- [x] `common/scripted_guis/COMECON.txt:1233` (var-unset) In comecon_nation_target_list_entry_button2_click, var:ROOT.COMECON1 is used to compute totalexp before ROOT.COMECON1 is set to THIS.id (sibling button sets it first), so the stale/previous target is updated. **Fixed:** Set the selected COMECON member before computing its expenditure.  
  Fix: `move the set_variable ROOT.COMECON1 = THIS.id block above the var:ROOT.COMECON1 block`

## common/scripted_guis/CWIC_Insurgency.txt

- [ ] `common/scripted_guis/CWIC_Insurgency.txt:104` (dead-end) Algeria start prompt goto_state branches check Oran_Operation/Constatine_Operation/Bouira_Operation, which are only cleared, never set anywhere. **Deferred:** The Algeria start prompt has no producer for algeria_check_alt or for any of its three operation flags. Its intended activation is missing.

## common/scripted_guis/CWIC_Russia.txt

- [x] `common/scripted_guis/CWIC_Russia.txt:268` (typo) Fundraise/campaign enable triggers and campaign click use RUS_Activity_Points, but the points are set/decremented as Rus_Activity_Points (election effects, line 415), so buttons are always disabled. **Fixed:** Use the same activity-point array as the Russian election effects for checks and spending.  
  Fix: `rename RUS_Activity_Points to Rus_Activity_Points at lines 268, 273, 432`
- [x] `common/scripted_guis/CWIC_Russia.txt:1310` (var-unset) PURCHASE_AD_click stores RUS_election_MEDIA_DETAILS as the ad state, but the ad buttons set RUS_MEDIA_DETAILS; the stored state is always unset/0 and the ad-cycle decision then scopes var:RUS_election_ad_cycle_state^i to nothing. **Fixed:** Store and reset the same state selection variable as the Russian media buttons.  
  Fix: `add_to_array = { RUS_election_ad_cycle_state = RUS_MEDIA_DETAILS } (and reset RUS_MEDIA_DETAILS at 1320)`
- [x] `common/scripted_guis/CWIC_Russia.txt:1398` (typo) Negative-ad target list loops array RUS_Canidates, which is never built (the candidate array is Rus_Canidates), so no negative-ad targets appear. **Fixed:** Read the initialized Russian candidate array when building negative advertising targets.  
  Fix: `use Rus_Canidates at lines 1398, 1403, 1408, 1413`

## common/scripted_guis/CWIC_politics_gui.txt

- [x] `common/scripted_guis/CWIC_politics_gui.txt:2` (copy-paste) Scripted GUI name CWIC_faction_icons is defined twice (also CWIC_faction_icon_gui.txt:2); one definition overrides the other, so either the diplomacy faction icon or the politics-tab economy/sphere icons is lost. **Fixed:** Give the politics status icons a distinct scripted GUI name so the diplomacy definition can coexist.  
  Fix: `rename the politics one, e.g. CWIC_politics_status_icons`

## common/scripted_guis/JAP_National_Diet.txt

- [x] `common/scripted_guis/JAP_National_Diet.txt:48` (copy-paste) Chiba prefecture support/neutral/against icons read ehime_approval instead of chiba_approval. **Fixed:** Read Chiba’s own approval for each of its parliamentary map states.  
  Fix: `Replace ehime_approval with chiba_approval on lines 48, 104 and 160.`
- [ ] `common/scripted_guis/JAP_National_Diet.txt:314` (copy-paste) Overstate-accomplishments cooldown shade checks the revise-budget cooldown flag. **Deferred:** The script contains no overstate-accomplishments effect or cooldown setter, and the interface contains no matching control. Its timing and effect are undefined.

## common/scripted_guis/Korea_gui.txt

- [x] `common/scripted_guis/Korea_gui.txt:63` (copy-paste) Campaign_Action_2 enable condition requires KOR_Region_Selected > 49 and has_political_power > PLACEHOLDER, so the button is effectively never enabled. **Fixed:** Enable the propaganda action once a region is selected and its 50 political-power cost is available.  
  Fix: `Use check_variable = { KOR_Region_Selected > 0 } and has_political_power > 49.`
- [x] `common/scripted_guis/Korea_gui.txt:648` (copy-paste) Selecting Region 5 shows Region 4's vote shares. **Fixed:** Show the selected fifth region’s vote shares in the campaign panel.  
  Fix: `Change Region_4_ to Region_5_ on lines 648-650.`

## common/scripted_guis/PRC_Generic_GUI.txt

- [x] `common/scripted_guis/PRC_Generic_GUI.txt:104` (copy-paste) Influence pie slices 1 and 2 test array index 0 instead of 1 and 2. **Fixed:** Use the matching influence-array index for each of the first three pie slices.  
  Fix: `Use ^1 on line 104 and ^2 on line 105.`
- [x] `common/scripted_guis/PRC_Generic_GUI.txt:369` (copy-paste) General and marginal class next-page buttons count PRC_major_class_array instead of their own arrays. **Fixed:** Use each class’s own array to decide whether its next page exists.  
  Fix: `Use PRC_general_class_array at 369 and PRC_marginal_class_array at 383.`
- [x] `common/scripted_guis/PRC_Generic_GUI.txt:394` (typo) Major/general class page-button effects are named *_click_enabled, so clicking them never changes the page. **Fixed:** Bind the four pagination effects to their click events while retaining the separate enable triggers.  
  Fix: `Rename the four effect keys to major_class_previous_page_click, major_class_next_page_click, general_class_previous_page_click, general_class_next_page_click.`

## common/scripted_guis/ROC_50s_Warlord_scripted_gui.txt

- [x] `common/scripted_guis/ROC_50s_Warlord_scripted_gui.txt:2107` (copy-paste) Xibei (Ma clique) integration clears XIK_PRESENT on state 1928 instead of QMC_PRESENT. **Fixed:** Clear Ma clique presence in state 1928, consistent with the other integrated Ma clique states.  
  Fix: `Change line 2107 to clr_state_flag = QMC_PRESENT`
- [x] `common/scripted_guis/ROC_50s_Warlord_scripted_gui.txt:3760` (other) NOT = { A B } is NAND, so the 'soviet' Inner Mongolia status/alignment text still shows when only one MEN focus is done, overlapping the mongolian/chinese variants. **Refuted:** A multi-entry NOT block in HOI4 negates each trigger, so either completed focus already suppresses the Soviet text.  
  Fix: `Replace with NOT = { OR = { has_completed_focus = MEN_50s_The_Path_to_Ulaanbaatar has_completed_focus = MEN_50s_Bow_to_the_CCP } } at 3760 and 3779`

## common/scripted_guis/Secret_Swf_Project.txt

- [x] `common/scripted_guis/Secret_Swf_Project.txt:793` (scope) Andorra's tag AND is parsed as the AND logical operator, so these lines check the viewing player's country instead of Andorra. **Fixed:** Select Andorra with an original-tag trigger instead of using its tag as the reserved AND key.  
  Fix: `Use a scope that is not ambiguous, e.g. ANR/actual Andorra tag via var or remove the AND entries`
- [x] `common/scripted_guis/Secret_Swf_Project.txt:1668` (copy-paste) East Africa insurgency-only and war-only triggers require every country to be at war or in insurgency (yes) instead of none (no), so they are effectively never true. **Fixed:** Show the East Africa single-status indicators when no conflict of the other kind is present.  
  Fix: `Change those 28 lines to war_check = no / insurgency_check = no`

## common/scripted_guis/UN_Tab.txt

- [x] `common/scripted_guis/UN_Tab.txt:21` (typo) The veto click adds to a misspelled array UNS.un_vote_, and the every_country loop re-adds the voter that was already added on line 20, so it appears twice in the veto list. **Fixed:** Build the veto list only once from countries with the veto flag and remove the obsolete array write.  
  Fix: `Delete line 20 and line 21 (and 1324-1325)`
- [ ] `common/scripted_guis/UN_Tab.txt:101` (always-false) Global flag un_sec_reform is never set anywhere in the mod, so the vote indicators for temporary seats 1, 2, 14 and 15 never show. **Deferred:** The UN country history initializes six temporary seats and no reform mechanism adds seats or sets un_sec_reform. The four extra UI slots are reserved for an unimplemented reform.

## common/scripted_guis/US_CONGRESS.txt

- [x] `common/scripted_guis/US_CONGRESS.txt:1262` (always-false) state_primary_delegate_victory_title_visible requires state flag Dem_Primary_Held, which is never set anywhere in the mod, so the title can never show. **Fixed:** Mark a state when its Democratic primary resolves so the GUI can show the winning-delegate title, and clear old flags when initializing the primary.  
  Fix: `Set Dem_Primary_Held on the state when its Democratic primary resolves (primary result effect), or switch the check to the flag/variable that effect actually sets.`
- [x] `common/scripted_guis/US_CONGRESS.txt:2785` (copy-paste) AIP_Alaska_visible and AIP_Hawaii_visible lack the has_country_flag = ak_hi_state gate that every GOP/DEM/SPLIT sibling for those states has, so AIP colouring can show before statehood. **Fixed:** Match the other Alaska and Hawaii map overlays by requiring statehood before displaying American Independent Party coloring.  
  Fix: `Add has_country_flag = ak_hi_state to AIP_Alaska_visible and AIP_Hawaii_visible.`
- [x] `common/scripted_guis/US_CONGRESS.txt:3566` (always-false) Dem_Primary_Negotiations GUI is only visible with country flag Dem_Negotiations, which is never set; it also reuses window_name "Dem_Primary_Negotiations" already used by Dem_Primary_Negotiation_Window (line 230). **Fixed:** Remove the obsolete second scripted GUI that points to the existing Democratic negotiation window.  
  Fix: `Remove the dead Dem_Primary_Negotiations scripted GUI (lines 3559-3573), since Dem_Primary_Negotiation_Window drives that window.`

## common/scripted_guis/parliament_sample_scripted_gui.txt

- [x] `common/scripted_guis/parliament_sample_scripted_gui.txt:90` (dead-end) close_button clears country flag open_parliament_gui, which is never set or checked; the parent window is shown via variable russia_duma_view, so the close button does nothing. **Fixed:** Close the Duma window by clearing its actual visibility variable.  
  Fix: `close_button_click = { set_variable = { russia_duma_view = 0 } }`

## common/scripted_triggers/FRE_Indochina_Triggers.txt

- [x] `common/scripted_triggers/FRE_Indochina_Triggers.txt:464` (other) FRE_operation_cooldown_ready_trigger omits the Pollux cooldown, so the FRE_Operation_Cooldown_Pollux flag (set in FRE_Indochina_Effects.txt:4788/4860) never blocks a new operation. **Fixed:** Include Operation Pollux in the same 60-day cooldown checks as the other Indochina operations.  
  Fix: `Add AND = { has_country_flag = FRE_Operation_Cooldown_Pollux NOT = { has_country_flag = { flag = FRE_Operation_Cooldown_Pollux days > 59 } } } to the OR.`

## common/scripted_triggers/IC_spending_level_triggers.txt

- [x] `common/scripted_triggers/IC_spending_level_triggers.txt:602` (copy-paste) space_has_95_percent checks level 19 instead of 18, breaking the 5%-per-step mapping used everywhere else. **Fixed:** Identify the 95 percent space budget at its correct level.  
  Fix: `check_variable = { space_level_value = 18 }`

## common/scripted_triggers/MLA_scripted_triggers.txt

- [x] `common/scripted_triggers/MLA_scripted_triggers.txt:594` (always-false) Decision 1701 requires Sunni AND Shia AND Ibadi presence in a Malayan state at once; Ibadi/Shia are effectively absent, so it is never available (same at 1708, lines 658-660). **Fixed:** Allow the two Malayan Islamic-school decisions when the total Muslim population meets the threshold, regardless of sect mix.  
  Fix: `Replace the three checks with check_variable = { StateMuslimTotal > 1 } (or wrap Shia/Ibadi in OR with Sunni)`

## common/scripted_triggers/NATO_scripted_triggers.txt

- [x] `common/scripted_triggers/NATO_scripted_triggers.txt:135` (scope) NATO_calculate_positive/negative_whip_cost read NATO_vote_intention from the whipper (ROOT) scope, but vote intention belongs to the whippee (cf. line 78 NATO_whippee:NATO_vote_intention). **Fixed:** Calculate vote-whipping costs using the contacted member’s vote intention.  
  Fix: `Use NATO_whippee:NATO_vote_intention in lines 135, 138, 158, 161`

## common/scripted_triggers/PRC_system.txt

- [x] `common/scripted_triggers/PRC_system.txt:14` (var-unset) allowance_more/less/normal use check_variable = { PRC_pop_gdp = PRC_temp_gdp } as if it were an assignment; PRC_pop_gdp is never set, so the following comparisons against it are meaningless. **Fixed:** Compare allowances directly against each calculated GDP-per-population threshold.  
  Fix: `Compare directly: check_variable = { PRCallowance > PRC_temp_gdp } (and < for the less_than cases), dropping the PRC_pop_gdp lines`

## common/scripted_triggers/Region_Triggers.txt

- [x] `common/scripted_triggers/Region_Triggers.txt:5` (scope) fbk_target checked as a country flag but is set as a state flag, so always false. **Fixed:** Detect the insurgency flag on owned states, where it is set.  
  Fix: `any_owned_state = { has_state_flag = fbk_target }`
- [x] `common/scripted_triggers/Region_Triggers.txt:14` (scope) insurgency_check tests North_Yemen_Civil_War as a country flag, but it is only ever set as a global flag, so this branch is always false. **Fixed:** Recognize the active North Yemen civil war for its Yemeni participants using the global war flag.  
  Fix: `has_global_flag = North_Yemen_Civil_War (or restrict to the involved tags)`
- [x] `common/scripted_triggers/Region_Triggers.txt:15` (scope) First_Iraqi_Kurdish_War checked as a country flag but only set/cleared as a global flag, so always false. **Fixed:** Recognize the Kurdish insurgency for Iraq and Kurdistan using its global war flag.  
  Fix: `has_global_flag = First_Iraqi_Kurdish_War (or restrict to IRQ)`

## common/scripted_triggers/VIE_Triggers.txt

- [x] `common/scripted_triggers/VIE_Triggers.txt:20` (always-false) vietnam_sect_pseudo_decision_enabled first OR only admits list ids 100-599, so all Lien-Minh decisions (600-614, lines 252-362) can never be enabled. **Fixed:** Admit the Lien-Minh decision ID range to the shared gate until the faction is crushed or integrated.  
  Fix: `Add AND = { check_variable = { vietnam_factionalism_decisions_list^i > 599 } check_variable = { vietnam_factionalism_decisions_list^i < 700 } NOT = { OR = { has_country_flag = crushed_lien_minh has_country_flag = integrated_lien_minh } } } to the first OR`
- [x] `common/scripted_triggers/VIE_Triggers.txt:26` (always-true) NOT = { has_country_flag = crushed_X has_country_flag = integrated_X } is NOT of an AND; crushed and integrated are mutually exclusive, so the sect-gone exclusion never applies. **Refuted:** The multi-entry NOT blocks already require both the crushed flag and the integrated flag to be absent.  
  Fix: `Wrap the flags in OR inside each NOT: NOT = { OR = { has_country_flag = crushed_X has_country_flag = integrated_X } }`
- [x] `common/scripted_triggers/VIE_Triggers.txt:1362` (copy-paste) VIE_Can_Send_Army_trigger display 36 requires divisions in state 841 (display 35's state) while checking state 1794. **Fixed:** Check for divisions in the same state as the selected deployment target.  
  Fix: `state = 1794`

## common/scripted_triggers/cwic_mnc_triggers.txt

- [x] `common/scripted_triggers/cwic_mnc_triggers.txt:40` (always-true) cwic_mnc_host_bloc_ok uses NOT = { A B C } (NOT of an AND) over three mutually exclusive governments, so it is always true and communist hosts are never blocked. **Refuted:** The flat NOT block already rejects every listed government individually. The explicit concessions flag provides the alternative path.  
  Fix: `NOT = { OR = { has_government = communism has_government = maoism has_government = trotskyism } }`

## events/Afghanistan_War.txt

- [x] `events/Afghanistan_War.txt:985` (copy-paste) AFG_War.26 (ceasefire request to Pakistan) sends PAK AFG_War.26 again instead of the Pakistan reply AFG_War.27; chain dead-ends (fire_only_once). **Fixed:** Send Pakistan the ceasefire response event instead of the initiating Afghan event.  
  Fix: `PAK = { country_event = AFG_War.27 }`
- [x] `events/Afghanistan_War.txt:1007` (copy-paste) AFG_War.27 option b re-fires AFG_War.27 to AFG instead of AFG_War.28 (Incorporate Pakistani Parties), which is otherwise never fired. **Fixed:** Continue the ceasefire outcome with Afghanistan’s incorporation event after 182 days.  
  Fix: `AFG = { country_event = { id = AFG_War.28 days = 182 } }`

## events/America_1950s_Expansion.txt

- [ ] `events/America_1950s_Expansion.txt:1013` (always-false) CWC_Police_Action.6 bonus checks USA flag supporting_KMT_CCW, which is only set by USA_CWC.2, an event nothing fires. **Deferred:** Both the volunteer support choice and its police-action announcement are disconnected, and the United Nations integration still has explicit implementation placeholders.

## events/American_Civil_Rights.txt

- [x] `events/American_Civil_Rights.txt:235` (always-true) Option a trigger is OR of three NOTs, which is true for every country, so SAF/ZIM/fascist readers see both options. **Fixed:** Give fascist, South African and Zimbabwean recipients only their dedicated response.  
  Fix: `trigger = { NOT = { has_government = fascism tag = SAF tag = ZIM } }`

## events/Arab-Israeli_War_1973.txt

- [x] `events/Arab-Israeli_War_1973.txt:847` (copy-paste) ISR_1973.15 checks controls_state = 758 (Steiermark, Austria) as 'Golan'; Golan is 759 everywhere else, so the event can never trigger. **Fixed:** Check Israeli control of the Golan instead of an unrelated Austrian state.  
  Fix: `controls_state = 759 #Golan`
- [x] `events/Arab-Israeli_War_1973.txt:1193` (copy-paste) SYR_1973.4 'Offer cease-fire to Israel' sends ISR_1973.14 (Israel defends Golan, a triggered/conditional event) instead of Syria's ceasefire offer ISR_1973.19. **Fixed:** Send Israel the Syrian ceasefire offer from the ceasefire option.  
  Fix: `ISR = { country_event = ISR_1973.19 }`

## events/Arab_League.txt

- [x] `events/Arab_League.txt:134` (var-unset) Reads UNS.ARAB_LEAGUE_nation_target / ARAB_LEAGUE_state_target (upper case) but every setter uses UNS.arab_league_nation_target / arab_league_state_target; same at lines 408-409, 520, 949. **Fixed:** Use the stored lower-case Arab League country and state target variables throughout the event chains.  
  Fix: `Rename to UNS.arab_league_nation_target / UNS.arab_league_state_target.`

## events/AustraliaSkeleton.txt

- [x] `events/AustraliaSkeleton.txt:2358` (always-false) ASTElection.17 options check has_global_flag no_joh / joh_for_pm, but SkeletonAST.18 sets them as country flags, so both options are never available. **Fixed:** Use the country-scoped Joh outcome flags to unlock the matching 1987 Australian election options.  
  Fix: `Replace has_global_flag = no_joh / joh_for_pm with has_country_flag at 2358 and 2379.`
- [x] `events/AustraliaSkeleton.txt:2459` (always-false) ASTElection.18 options use has_global_flag no_joh / joh_for_pm, which are only ever set as country flags; neither option can be picked. **Fixed:** Use the country-scoped Joh outcome flags to unlock the matching 1990 Australian election options.  
  Fix: `Use has_country_flag at 2459 and 2494.`
- [x] `events/AustraliaSkeleton.txt:2576` (always-false) SkeletonAST.21 (Keating ousts Hawke) options use has_global_flag no_joh / joh_for_pm, which are never set globally; neither option is available. **Fixed:** Use the country-scoped Joh outcome flags to unlock the matching Hawke leadership challenge options.  
  Fix: `Use has_country_flag at 2576 and 2595.`

## events/Ayub_Khan_1965_Events.txt

- [x] `events/Ayub_Khan_1965_Events.txt:242` (other) Awami_League_Round_Table events use the opposite sign convention for Bengali_Resistance from the rest of the mod, so the effect contradicts the tooltip. **Fixed:** Align the four Awami League round-table changes with the existing Bengali-tension convention and their tooltips.  
  Fix: `Flip the signs at 242, 315, 350 (to +0.025) and 371 (to -0.05), or swap the tooltips.`

## events/Bangladesh.txt

- [x] `events/Bangladesh.txt:357` (copy-paste) BAN_FOR.10 option b fires BAN_FOR.10 again (itself, fire_only_once) instead of a follow-up event. **Fixed:** Remove Bangladesh’s duplicate self-notification after it rejects the offer, leaving India’s refusal event in place.
- [x] `events/Bangladesh.txt:1901` (copy-paste) ZR_Regime.7 option b sends ZR_Regime.7 (itself, fire_only_once) to PRC. It should send ZR_Regime.8, the PRC response event, which is otherwise never fired. **Fixed:** Send China the response event instead of reusing Bangladesh’s outreach event.  
  Fix: `PRC = { country_event = ZR_Regime.8 }`
- [x] `events/Bangladesh.txt:3610` (copy-paste) BAN_JSD.3 (Soviet economic aid) adds the BAN<->PRC large_increase opinion pair twice; the second pair was presumably meant to be SOV. **Fixed:** Apply the second mutual opinion increase to Bangladesh and the Soviet Union after Soviet economic aid.  
  Fix: `Change target/scope in the 3610-3621 blocks from PRC to SOV.`
- [x] `events/Bangladesh.txt:4887` (copy-paste) BAN_CC.5 (reached from the Privatization_Campaign option) removes Large_Privatization_Campaign instead of Privatization_Campaign, so the idea is never removed. **Fixed:** Remove the privatization idea that the previous stage granted.  
  Fix: `remove_ideas = Privatization_Campaign at 4887.`

## events/Bhutan.txt

- [x] `events/Bhutan.txt:373` (copy-paste) BHU_PRC.7 option b has two ai_chance blocks (30 then 70), so the intended 70/30 AI split is broken. **Fixed:** Keep the intended 70/30 response weights by removing the duplicate option-B weight.  
  Fix: `Delete line 373.`

## events/Black_September.txt

- [x] `events/Black_September.txt:457` (copy-paste) The Black September border war's defender on_win/on_lose point to Ifni War events instead of Black September events. **Fixed:** Remove unrelated Ifni War callbacks from the Jordanian defender. The attacker callbacks already implement both outcomes.

## events/Brazil.txt

- [x] `events/Brazil.txt:50` (typo) add_popularity uses whole-number percentages (30, 30, 25) where the engine expects a 0-1 fraction; sibling options use 0.49. **Fixed:** Apply the intended 30, 30 and 25 percentage-point popularity gains on the engine’s fractional scale.  
  Fix: `popularity = 0.30 / 0.30 / 0.25`
- [x] `events/Brazil.txt:238` (dead-end) brazil.4 option c completes BRA_1955_Elections_Adhemar, a focus that is commented out, so the Adhemar path completes no branch focus. **Fixed:** Remove the stale call to Adhemar’s excluded focus. His election still promotes the leader and sets his election flag.

## events/Britain.txt

- [x] `events/Britain.txt:567` (copy-paste) CWelect.9 option a (Labour/Wilson wins 1966) adds conservative popularity instead of Social_Democratic. **Fixed:** Increase Labour’s popularity when Harold Wilson wins the 1966 election.  
  Fix: `add_popularity = { ideology = Social_Democratic popularity = 0.05 }`

## events/Brunei.txt

- [x] `events/Brunei.txt:125` (dead-end) BRU_sultan.4 is fired 20 times (sultan.6, sultan.7 a/b/c, MacBryan.3) but never defined anywhere in events/. **Fixed:** Implement the missing Brunei succession notification with existing coronation text when Omar rules and neutral text for alternate outcomes.  
  Fix: `Define country_event BRU_sultan.4 (succession announcement) or remove the calls.`
- [x] `events/Brunei.txt:298` (typo) add_country_leader_role uses 'promote_character = yes' instead of 'promote_leader = yes', so MacBryan is not promoted to leader. **Fixed:** Promote MacBryan with the supported add_country_leader_role parameter.  
  Fix: `promote_leader = yes`
- [x] `events/Brunei.txt:721` (scope) Inside BRU = { }, reverse_add_opinion_modifier targets BRU itself, so BRU gets an opinion modifier toward itself instead of toward ENG. **Fixed:** Direct both oil-deal opinion changes toward Britain from Brunei.  
  Fix: `Move both reverse_add_opinion_modifier blocks out of BRU = { } (ROOT=ENG, target = BRU), or change target to ENG.`
- [x] `events/Brunei.txt:792` (copy-paste) BRU_Econ.4 option a (accept salary) fires the reject event BRU_Econ.6, same as option b; the accept event BRU_Econ.5 is never fired. **Fixed:** Send Brunei the acceptance event when Britain approves the salary deal.  
  Fix: `Line 792: id = BRU_Econ.5`

## events/CIA_1980s.txt

- [ ] `events/CIA_1980s.txt:70` (other) add_ideas/remove_ideas reference ideas that are not defined (Phase 1 confirmed), so these effects do nothing / error. **Deferred:** Ten referenced CIA national spirits have no active definitions or equivalent IDs. Their modifiers and lifetimes are unspecified.

## events/CMC_Expansion.txt

- [x] `events/CMC_Expansion.txt:472` (copy-paste) CMC_Sino_India_War.22 sends RAJ the CHI event .19 instead of the India event .20. **Fixed:** Send India its own Sino-Indian War event, while China retains its separate notification.  
  Fix: `RAJ = { country_event = CMC_Sino_India_War.20 }`

## events/Cambodia.txt

- [x] `events/Cambodia.txt:9` (copy-paste) cambodia.1 uses desc cambodia.2.d (the news event's desc) instead of its own. **Refuted:** The shared cambodia.2.d text describes the war declaration handled by both events. There is no separate cambodia.1.d translation.  
  Fix: `desc = cambodia.1.d (if that loc exists), otherwise null`
- [x] `events/Cambodia.txt:96` (always-false) cambodia.2 news event has no available option for KPA or KOR: option a excludes them and no other option includes them. **Fixed:** Let both Koreas use the default Cambodian civil war news response.  
  Fix: `Remove TAG = KPA and TAG = KOR from option a's NOT block`

## events/Cambodian_Elections.txt

- [x] `events/Cambodian_Elections.txt:75` (copy-paste) Cambodia_Elections.1 option c (North-East Party) gets ai_chance 0 when the game rule forces its own outcome (CAM_NORTHEAST_1951) and is not zeroed when the rule is CAM_NATIONALIST_1951. **Fixed:** Keep the North-East Party option available when its 1951 outcome is selected and suppress it for the forced Nationalist outcome.  
  Fix: `Line 75: change CAM_NORTHEAST_1951 to CAM_NATIONALIST_1951`
- [x] `events/Cambodian_Elections.txt:95` (copy-paste) Cambodia_Elections.1 option d (Nationalist) gets ai_chance 0 under its own forced rule CAM_NATIONALIST_1951 and stays possible under CAM_NORTHEAST_1951. **Fixed:** Keep the Nationalist option available when its 1951 outcome is selected and suppress it for the forced North-East outcome.  
  Fix: `Line 95: change CAM_NATIONALIST_1951 to CAM_NORTHEAST_1951`

## events/ColdWarUprisings.txt

- [x] `events/ColdWarUprisings.txt:86` (scope) News-event desc triggers check has_country_flag on the recipient (ROOT) but the flag is set on the sender, so recipients other than the sender get no matching desc. **Fixed:** Read the source uprising outcome from Poland for every recipient of the news item.  
  Fix: `Wrap the checks in FROM = { has_country_flag = ... }`
- [x] `events/ColdWarUprisings.txt:418` (copy-paste) Slovene Spring event cwu.22 applies its OOB, leader and politics to KOS instead of SLV (copied from the Kosovo event). **Fixed:** Apply the Slovenian uprising’s OOB, politics and leader effects to Slovenia.  
  Fix: `Replace KOS with SLV at lines 418, 436 and 446`
- [x] `events/ColdWarUprisings.txt:623` (scope) cwu.100 option c (shown to every non-SOV recipient of the news event) runs white_peace = CZE, so every bystander country makes peace with CZE. **Fixed:** Keep the bystander response to the Soviet ultimatum from forcing peace with Czechoslovakia.  
  Fix: `Remove `white_peace = CZE` from option c (line 623)`
- [x] `events/ColdWarUprisings.txt:718` (copy-paste) ULT_SOV.2 option a fires news event cwu.312 twice. **Fixed:** Show the outcome announcement once when the Soviet Union accepts the ultimatum.  
  Fix: `Delete line 718`

## events/Colombia.txt

- [x] `events/Colombia.txt:62` (typo) add_stability = -20 uses a whole-number value on a 0-1 scale and wipes stability to 0. **Fixed:** Apply a 20-percentage-point stability penalty using the engine’s fractional scale.  
  Fix: `add_stability = -0.2`
- [x] `events/Colombia.txt:85` (scope) set_state_owner is used in country scope with a state id, which is invalid; the states are not transferred. **Fixed:** Transfer the three uprising states to the militia tags using the country-scope transfer effect.  
  Fix: `Use transfer_state = 486 / 1834 / 1533 in the country scopes`

## events/Congo.txt

- [x] `events/Congo.txt:1686` (copy-paste) In congo.14 the NMB block creates the template and units for ZIM, not NMB. **Fixed:** Create Namibia’s support divisions and their template for Namibia instead of Zimbabwe.  
  Fix: `Replace ZIM with NMB at lines 1686, 1704 and 1705.`

## events/ConquestAndNukes.txt

- [x] `events/ConquestAndNukes.txt:449` (copy-paste) conquest.106 option b excludes KPA, USA and PRC but not KOR, so KOR sees both option a and option b. **Fixed:** Keep South Korea’s dedicated conquest response exclusive.  
  Fix: `Add TAG = KOR inside the NOT at line 449.`

## events/Cuba.txt

- [x] `events/Cuba.txt:553` (always-false) Both options of cuba.25 (fired from on_actions) need country flags that are never set, so the event has no valid option. **Fixed:** Give players the two authored election choices before Batista’s coup, and prevent the periodic on-action from replaying the election.
- [x] `events/Cuba.txt:702` (dead-end) cuba.3002 fires cuba.3003, which does not exist, so the chain stops before cuba.3004 and cuba.3005 (the communist takeover). **Fixed:** Continue the Cuban takeover chain with its defined next news event.  
  Fix: `news_event = cuba.3004`
- [x] `events/Cuba.txt:1163` (copy-paste) M267_insurgency_options.1 marks the state stored in the KLFA (Kenya) variable instead of the Cuban one. **Fixed:** Apply the anti-insurgency flag to the selected Cuban state.  
  Fix: `var:cub_current_country_state_decision = { ... }`
- [x] `events/Cuba.txt:1332` (copy-paste) The Sterling option (CubaRepression.10.c2) creates Andres Rivero Aguero as leader. **Fixed:** Install Carlos Marquez Sterling in the Sterling election outcome and use the established placeholder where his leader portrait is absent.  
  Fix: `Use Sterling's name and portrait in option c2.`

## events/CubanMissileCrisis.txt

- [x] `events/CubanMissileCrisis.txt:370` (dead-end) cubamc.9 option b fires NATO.21, which is commented out in _NATO_system.txt. **Fixed:** Remove the obsolete NATO event from the invasion option; the active alliance and crisis chain already handle the response.  
  Fix: `Remove the call, or restore NATO.21.`

## events/Cyprus.txt

- [x] `events/Cyprus.txt:489` (copy-paste) CYP_INSURGENCY.1 turns state 163 (Osijek, Croatia) into an EOKA insurgency state instead of a Cypriot state. **Already fixed:** The published first batch already applies the EOKA state flag in Cypriot state 183.  
  Fix: `Replace 163 with the intended Cypriot state (likely 183 or 915).`

## events/DOM_Democratic.txt

- [x] `events/DOM_Democratic.txt:735` (typo) DOM_Quota_Loss.1 adds an idea that does not exist. **Fixed:** Grant the defined Dominican sugar quota penalty idea.  
  Fix: `add_ideas = idea_DOM_Sugar_Quota_Loss`
- [x] `events/DOM_Democratic.txt:986` (typo) complete_national_focus points to focus ids that do not exist (misspelled). **Fixed:** Complete the real Gómez 1966 and Balaguer 1970 focuses. The 1968 Balaguer branch has no matching focus, so its event retains the main election completion and leadership change.  
  Fix: `986 -> DOM_60s_Francisco_Gomez_1966; 1123 -> DOM_60s_Balaguer_1970; 1041 -> decide which focus is intended.`
- [x] `events/DOM_Democratic.txt:1139` (typo) DOM_Election_1970.1 option c uses the ideology `Conservative` (capital C); the ideology id is `conservative`. **Fixed:** Use the defined conservative ideology for both government and popularity in the 1970 Wessin option.  
  Fix: `ruling_party = conservative / ideology = conservative`

## events/Denmark.txt

- [x] `events/Denmark.txt:53` (other) den.2 (Hedtoft, a Social Democrat, re-elected in 1953) never changes the ruling party, so Liberal_Conservatism, set by den.1, stays in power until 1968. **Fixed:** Set Denmark’s government to Social Democratic when Hedtoft returns in 1953.  
  Fix: `In den.2's immediate add set_politics = { ruling_party = Social_Democratic elections_allowed = no }.`

## events/EU.txt

- [x] `events/EU.txt:24` (copy-paste) EU.3 has no option for FRA, but EU.1 sends EU.2 and then EU.3 to FRA, so France gets an event with no valid option. **Fixed:** Give France an available acknowledgment when it receives the same ECSC confirmation as the other participants.  
  Fix: `Add an option with trigger = { tag = FRA }.`

## events/EastGermany.txt

- [x] `events/EastGermany.txt:842` (scope) ddr.34 (a DDR event) calls set_autonomy with DDR as the target from DDR's own scope. **Fixed:** Release East Germany from Soviet autonomy through the actual overlord when that relationship exists.  
  Fix: `SOV = { set_autonomy = { target = DDR autonomy_state = autonomy_free } }`
- [ ] `events/EastGermany.txt:964` (dead-end) ddr.39, which is reachable from IC_scripted_effects, fires wgr.10, which is not defined. **Deferred:** A localization describes a missing extradition choice, but no wgr.10 event, response options, or corresponding disposition exists. The border-shooting announcement still fires.

## events/Egypt.txt

- [x] `events/Egypt.txt:491` (always-false) An ai_chance modifier in egypte.1 needs two different governments at once, so it can never apply. **Fixed:** Apply the Egyptian AI preference to either of the intended governments.  
  Fix: `Wrap the two checks in OR = { ... }.`

## events/Egypt_50s_Flavor.txt

- [x] `events/Egypt_50s_Flavor.txt:659` (always-true) egy_elect.1 option a has two unconditional ai_chance modifiers (factor 1000 and factor -1000) whose conditions are commented out, so both always apply and the AI weight goes negative. **Fixed:** Keep Naguib’s base election weight by removing the two unconditional modifiers with disabled conditions.  
  Fix: `Delete both empty modifiers (lines 659-672), or restore real triggers.`

## events/Eritrean_War.txt

- [x] `events/Eritrean_War.txt:33` (copy-paste) ETH_Eritrean_War.2 modifies ETH.ERITREA_insurgency, but every other ETH-side event modifies ERI.ERITREA_insurgency. **Fixed:** Update the stored Eritrean insurgency score instead of an Ethiopian copy.  
  Fix: `add_to_variable = { ERI.ERITREA_insurgency = 5 }`

## events/Ethiopia 50s.txt

- [ ] `events/Ethiopia 50s.txt:483` (always-false) eth50.15 option b requires has_prepared_famine_relief, a flag that is never set anywhere, so the option can never be shown. **Deferred:** No Ethiopian famine-relief preparation sets the required flag, and both options currently grant the same famine penalty. The intended relief unlock and gameplay effect are missing.

## events/Ethiopia 60s.txt

- [x] `events/Ethiopia 60s.txt:651` (copy-paste) eth60.16 option b (MEISON victory) makes maoism the ruling party but adds 32% popularity to democratic instead. **Fixed:** Give the MEISON victory popularity to MEISON’s ruling ideology.  
  Fix: `add_popularity = { ideology = maoism popularity = 0.32 }`

## events/Ethiopia 70s.txt

- [x] `events/Ethiopia 70s.txt:90` (typo) add_corps_commander_role uses the character id 'ETH_Legesse_Asfaw.dds', with a file extension appended, so no character matches. **Fixed:** Use the defined Legesse Asfaw character ID in both the commander appointment event and matching country history.  
  Fix: `Character = ETH_Legesse_Asfaw`

## events/Eurovision.txt

- [x] `events/Eurovision.txt:236` (copy-paste) eurovision.7 fallback option excludes ENG instead of MOC: Monaco sees two options and the UK sees none. **Fixed:** Exclude Monaco from the default option when it already has its own Eurovision response.  
  Fix: `NOT = { original_tag = MOC }`

## events/First_Iraqi_Kurdish_War.txt

- [x] `events/First_Iraqi_Kurdish_War.txt:392` (copy-paste) The Rawanduz_Campaign.1 border war uses Indochina_War.4 for attacker on_cancel and for all defender callbacks, which looks copied from the Indochina border war. **Fixed:** Remove the unrelated Indochina callbacks while retaining the authored Rawanduz win and loss notifications.

## events/France.txt

- [x] `events/France.txt:392` (dead-end) fre_report.1 fires fre_report.2 with news_event, but fre_report.2 is a country_event; fre_report.2 does the same with fre_report.3 and .4 (lines 444, 450). **Fixed:** Schedule the three French reports as country events, matching their definitions and preserving their delays.  
  Fix: `Use country_event = { id = ... days = ... } for all three calls.`
- [x] `events/France.txt:2108` (copy-paste) fra_crisis.13 option a (de Gaulle returns, the historical outcome) has its AI weight set to 0 under the DEFAULT rule with historical focus; option b is also 0 when historical, so both options are 0 in historical games. **Fixed:** Let historical settings select de Gaulle’s return, and keep the explicitly forced Algerian compromise available.  
  Fix: `In option a, zero the weight only for FRA_ALGERIAN_COMPROMISE (drop the DEFAULT+historical branch); in option b, change the duplicate modifier to zero on DEFAULT+historical.`
- [x] `events/France.txt:2394` (typo) fra_army.4 puts else inside the if block instead of after it, so the legacy OOB branch is malformed and never runs as a fallback. **Fixed:** Load the legacy carrier OOB when Man the Guns is unavailable.  
  Fix: `Close the if before else: if = { limit = {...} load_oob = "USS_LANGLEY" } else = { load_oob = "USS_LANGLEY_Legacy" }`

## events/French_Elections.txt

- [x] `events/French_Elections.txt:610` (always-false) French_Communism.12's whole PCF-takeover / AEF collapse block is gated on Military_USA_Support, but .12 is only ever fired from options that require NOT Military_USA_Support. **Fixed:** Run the intended takeover effects and schedule their follow-up once on France when the United States backs down. The Soviet copy only reports the outcome.
- [x] `events/French_Elections.txt:855` (typo) set_autonomy uses `autonomous_state` instead of `autonomy_state` (lines 855, 868, 898, 926, 954, 982, 1010, 1110, 1114, 1120), so the autonomy level is not applied. **Refuted:** Installed vanilla scripts use autonomous_state as a supported set_autonomy parameter, as recorded in the crawl verification instructions.  
  Fix: `Rename `autonomous_state` to `autonomy_state` in these set_autonomy blocks.`
- [x] `events/French_Elections.txt:1545` (dead-end) French_Communism.13.a2 schedules French_PM.7, which is not defined anywhere in the mod. **Fixed:** Remove the invalid deferred call to Antoine Pinay’s undefined retirement event from the Monnerville outcome.
- [x] `events/French_Elections.txt:1676` (always-false) Option french_elections.11.d2 (Delbos) requires flag PMF_1953, which is never set anywhere. **Fixed:** Make the Delbos election option selectable and let the existing Radical election game rule choose it.
- [x] `events/French_Elections.txt:2452` (copy-paste) The 1995 election's Jospin option sets jospin_1988 instead of a 1995 flag. **Fixed:** Record a Jospin victory under the 1995 election flag.  
  Fix: `set_country_flag = jospin_1995`
- [x] `events/French_Elections.txt:2913` (copy-paste) The 2017 Melenchon (line 2913) and Macron (line 2939) options both set lepen_2017. **Fixed:** Record the actual Mélenchon and Macron results for the two 2017 election outcomes.  
  Fix: `Use melenchon_2017 / macron_2017 flags.`
- [x] `events/French_Elections.txt:3659` (dead-end) algeirs.1 has no valid option on the Speech_Failure path when Gerboise Verte is detonated. **Fixed:** Provide the failed-government response when the speech fails despite detonation, and preserve the successful-government response when the speech does not fail.

## events/Germany.txt

- [x] `events/Germany.txt:128` (copy-paste) ger.3 adds a corps commander role to WGR_alfred_zerbel twice with different stats; the second one was meant to be a different general. **Fixed:** Keep the same Alfred Zerbel commander role used by the sibling German recruitment paths and remove the second conflicting assignment.

## events/Ghana_Events.txt

- [x] `events/Ghana_Events.txt:258` (dead-end) Ghana.3.c2 completes focus GHA_60s_Muslim_Association_Party, which does not exist. **Fixed:** Remove the undefined Muslim Association focus call while retaining the party’s election outcome and popularity gain.

## events/Ghanaian Skeleton Events.txt

- [x] `events/Ghanaian Skeleton Events.txt:223` (copy-paste) gha_skeleton.6 (Kufuor, 2001) names the Liberal_Conservatism party 'National Democratic Congress' / NDC, which is Rawlings' party copied from gha_skeleton.5. **Fixed:** Give Kufuor’s government its New Patriotic Party name.  
  Fix: `long_name = "New Patriotic Party" name = "NPP"`

## events/Goa_War.txt

- [x] `events/Goa_War.txt:72` (copy-paste) The Goa border war's on_cancel (attacker line 72, defender line 79) fires Indochina_War.4, an unrelated event. **Fixed:** Remove Indochina’s cancellation callback from both sides of the Goa conflict.

## events/HUN_60s.txt

- [x] `events/HUN_60s.txt:183` (always-false) HUN_Kadar.10.b requires original_tag = HUN AND original_tag = SOV, which can never be true, so neither HUN nor SOV gets a valid option. **Fixed:** Let Hungary and the Soviet Union receive their dedicated response instead of requiring one country to have both original tags.  
  Fix: `trigger = { OR = { original_tag = HUN original_tag = SOV } }`
- [x] `events/HUN_60s.txt:632` (other) The famine idea is added for 365 days, but its tracked length variable is set to 180. **Fixed:** Track the same 365-day famine duration that the event applies.  
  Fix: `THIS.idea_len_@token:famine = 365`

## events/Hungarian_Events.txt

- [x] `events/Hungarian_Events.txt:138` (typo) Rakosi.0's set_autonomy uses `autonomous_state` instead of `autonomy_state`, so HUN is not set to autonomy_easternbloc. **Refuted:** The installed vanilla scripts use autonomous_state as a supported set_autonomy parameter, including timed autonomy changes.  
  Fix: `autonomy_state = autonomy_easternbloc`

## events/IC_Food_Pulse.txt

- [x] `events/IC_Food_Pulse.txt:23` (typo) food_pulse.1 writes a lowercase `foodProdTotal`, a separate variable that nothing reads; the intended assignment never happens. **Fixed:** Remove the unused lowercase assignment. FoodProdTotal is already recalculated above from production, bonuses and imports.

## events/IC_Influence_events.txt

- [x] `events/IC_Influence_events.txt:95` (always-true) influence.10's exploitation clean-up blocks (lines 95, 124) and mutual-defence block (line 182) use `always = yes`, so is_being_exploited is cleared on both belligerents whenever war is declared, even if a third country is the exploiter. **Fixed:** Stop clearing obsolete exploitation state on unrelated wars. Track mutual-defence agreements by partner so wartime cleanup acts only on a registered pair.
- [x] `events/IC_Influence_events.txt:151` (other) influence.10 removes foreign_economic_growth from either belligerent whenever it has the idea, even if a third country gave the aid. **Fixed:** Leave the self-issued Foreign Economic Growth idea in place at war. The current aid systems do not use that idea or track a bilateral donor for it.

## events/India.txt

- [x] `events/India.txt:1185` (copy-paste) Naxalbari.5 swaps Peasant_Unrest1 -> Peasant_Unrest, but the Naxalbari chain leaves the country holding Peasant_Unrest2, so the swap's remove fails and the de-escalation never happens. **Fixed:** Replace the actual level-two unrest idea during the Naxalbari de-escalation.  
  Fix: `remove_idea = Peasant_Unrest2 (or remove_idea = Peasant_Unrest2 add_idea = Peasant_Unrest1)`
- [x] `events/India.txt:1717` (typo) set_country_flag placed inside start_border_war is not a valid key there and is ignored, so Operation_Grand_Slam is never set by Pak_India_War_65.11. **Fixed:** Record Operation Grand Slam in the event option before starting the border war.  
  Fix: `Move set_country_flag = Operation_Grand_Slam out of the start_border_war block into the option body.`
- [x] `events/India.txt:3544` (always-false) CPI_FP.3 option a requires tag = PAK AND tag = PRC AND tag = USA (impossible), and option c (line 3562) requires tag = RAJ AND tag = SOV; those five countries get no valid option. **Fixed:** Enable the separate news responses for all five intended governments by testing alternative tags.  
  Fix: `Wrap each tag list in OR = { ... }.`
- [x] `events/India.txt:4123` (copy-paste) Opinion modifiers that should point at India (RAJ) point at Bhutan (BHU) instead: NEP->BHU, SRL->BHU, USA->BHU, mirroring RAJ->X modifiers on the adjacent lines. **Fixed:** Direct the affected Nepalese, Sri Lankan and American opinion changes at India, their counterpart in the event chains.  
  Fix: `Change target = BHU to target = RAJ at 4123, 4605, 4852, 4873, 4961.`
- [x] `events/India.txt:4170` (copy-paste) INDIA_COM_NEP.2/.3/.4 (the Nepal chain) act on Sri Lanka (SRL): opinion, influence, guarantee and docking. This looks copied from the CPI_71 Sri Lanka chain, while INDIA_COM_NEP.5 targets NEP. **Fixed:** Apply the Nepal agreements to Nepal, dispatch its request for Chinese aid to China, and remove the unrelated Sri Lankan docking notifications to Britain.  
  Fix: `Replace SRL with NEP in INDIA_COM_NEP.2-.4 (the INDIA_COM_NEP.2 SRL opinion block likely should be NEP -> RAJ).`
- [x] `events/India.txt:4258` (copy-paste) INDIA_COM_NEP.4, the PRC-backing option, raises USA influence instead of PRC influence (copied from .3). **Fixed:** Credit China with the influence from accepting Nepal’s request for Chinese backing.  
  Fix: `tag_index = PRC.id`

## events/India_1970s.txt

- [x] `events/India_1970s.txt:391` (copy-paste) KashmirIND70.27, the negative outcome ('compliance decreases'), gives the same positive Kashmir_Calm idea as KashmirIND70.26, so the 50/50 random_list in .25 has no bad branch. **Fixed:** Apply the existing negative compliance idea in the unrest result.  
  Fix: `Use a negative idea, e.g. idea = Small_Kashmiri_Protests`
- [x] `events/India_1970s.txt:486` (copy-paste) The Kashmir border wars in KashmirIND70.51 use on_cancel = Indochina_War.4, an unrelated hidden Indochina event. **Fixed:** Remove the unrelated Indochina cancellation calls from the five Kashmir border engagements.

## events/Indochina_Flavor_Events.txt

- [x] `events/Indochina_Flavor_Events.txt:36` (always-true) North_Vietnam.1 option a uses OR of NOT tag = X, which is always true, so the listed countries see both options. **Fixed:** Reserve the default Ho Chi Minh news response for countries outside the dedicated recipient list.  
  Fix: `Replace OR with AND (or NOT = { OR = { tag = USA ... } }).`

## events/Indochina_War_Rework.txt

- [x] `events/Indochina_War_Rework.txt:118` (copy-paste) Indochina_Border_War.7 adds ProIndependenceScore twice (+100). Its siblings add ProIndependence plus a second, different faction score. **Fixed:** Award the displayed 50 points to the independence faction once. The victory text describes an independent Vietnamese administration.

## events/Indonesia.txt

- [x] `events/Indonesia.txt:131` (copy-paste) smk.4 adds an opinion modifier from a country toward itself (INO -> INO, SMK -> SMK), which does nothing. **Fixed:** Remove both self-directed opinion effects while preserving the reactions toward the Dutch and West Papua.
- [x] `events/Indonesia.txt:1035` (dead-end) indonesia_serikat.2 (historical option) fires indonesia_serikat.6, which is not defined anywhere. **Fixed:** Remove the undefined follow-up while retaining the two existing historical Indonesia Serikat events.
- [x] `events/Indonesia.txt:2403` (always-true) INO_Approval_factor_var is on a 0-1 scale (set to 0.34, decisions check > 0.20), but indonesia.41/.43 compare it to 40/50. '< 40' is always true and '> 40'/'> 50' are always false, so ACH is always exiled, option a is never available, and the .43 penalty never fires. **Fixed:** Check Indonesian approval on its fractional scale, with the positive Aceh option available at exactly 40 percent.  
  Fix: `Use 0.40 / 0.50`
- [x] `events/Indonesia.txt:2914` (var-unset) indonesia.54/.55/.56 set INO_Approval_factor_var_temp but never call Add_INO_Approval_factor_var, so the approval change is silently dropped. **Fixed:** Apply each prepared popular-approval change in the three army reform events.  
  Fix: `Add Add_INO_Approval_factor_var = yes after each set_temp_variable.`

## events/Indonesian_Independence_War.txt

- [ ] `events/Indonesian_Independence_War.txt:47` (dead-end) Indonesia_A_Route / Indonesia_B_Route are never set (the only setter is commented out in .1), so every branch of Indonesian_National_Revolution.2 is dead and .3/.16/.22 never fire from it. **Deferred:** The Indonesian opener has a single live guerrilla choice with no military route effect. The planned offensive choice and Dutch response are intentionally commented out, with no independent route activation.
- [x] `events/Indonesian_Independence_War.txt:537` (copy-paste) The Dutch-victory check in Indonesian_National_Revolution.100 tests province 10382, while the Indonesian branch and the comment use Bukittinggi = 10354. **Fixed:** Use the same Bukittinggi province in the Dutch victory condition as in the Indonesian condition.  
  Fix: `global.province_controllers^10354 = HOL.id`

## events/Iranian_Revolution.txt

- [x] `events/Iranian_Revolution.txt:246` (copy-paste) Repression option (13.b) sets REPRESSION_ROUTE but fires the Mediation-route event .44 instead of the Repression-route start .46, which is never fired anywhere. **Fixed:** Start the authored repression chain when Iran chooses repression.  
  Fix: `country_event = { id = Iranian_Revolution.46 days = 160 }`
- [x] `events/Iranian_Revolution.txt:853` (dead-end) Option fires an event with an empty id (Iranian_Revolution.) so the follow-up never happens. **Fixed:** Remove the invalid blank-ID event call. The hardliner arrest still announces the outcome through the existing Abdication event.

## events/Italy.txt

- [x] `events/Italy.txt:685` (typo) ITA_spread.1-9 use namespace ITA_spread but the file declares ita_spread (different case), so the ids have no declared namespace. **Fixed:** Use the same namespace capitalization as the Italian outreach event IDs.  
  Fix: `add_namespace = ITA_spread`
- [x] `events/Italy.txt:1043` (other) ita_death_of_leader.2 kills the country leader twice (immediate and option), removing an extra leader before Longo is created. **Fixed:** Remove the leader once before appointing Luigi Longo.  
  Fix: `Remove kill_country_leader = yes from the option at line 1051.`

## events/JAP_Event.txt

- [x] `events/JAP_Event.txt:734` (var-unset) jap_yoshida.4 option a calls Add_JAP_Peace_Deal_Mission_support_JAP_var before setting the temp variable it reads, so it adds 0. **Fixed:** Set the support increase before the peace-deal effect reads it.  
  Fix: `Move set_temp_variable above the Add_JAP_Peace_Deal_Mission_support_JAP_var call.`
- [x] `events/JAP_Event.txt:875` (copy-paste) jap_yoshida.8 option b shows a cabinet-approval decrease tooltip but runs JAP_cabinet_approval_increase_1. **Fixed:** Reduce cabinet approval in the option that promises a decrease.  
  Fix: `JAP_cabinet_approval_decrease_1 = yes`
- [x] `events/JAP_Event.txt:1143` (cancel-out) jap_yoshida.21 adds -7 to Ronoto_Seats then immediately sets it to 0, so the transfer of 7 seats to Jiyuto_H is not balanced. **Fixed:** Transfer up to seven existing Rono-to seats and retain any remainder instead of deleting it.
- [x] `events/JAP_Event.txt:2432` (other) jap_hatoyama.1 runs JAP_Big_Event_Hatoyama_Effect twice via two identical if blocks. **Fixed:** Play Hatoyama’s accession effect once.  
  Fix: `Delete the second if block (lines 2432-2437).`
- [x] `events/JAP_Event.txt:2880` (always-false) Japan-Soviet chain events require tag = JAP AND tag = SOV, which can never both be true, so the chain (jap_hatoyama.32/.33/.35/.37, jap_treaty.6) never fires. **Fixed:** Allow either Japan or the Soviet Union to receive each of the five bilateral events.  
  Fix: `trigger = { OR = { tag = JAP tag = SOV } } in each of these events.`
- [x] `events/JAP_Event.txt:3516` (always-false) jap_kishi.12 is also sent to USA and has a USA option, but its trigger is tag = JAP, so the USA copy never fires; same for jap_kishi.38 sent to USA at line 4419. **Fixed:** Deliver both US–Japan treaty notices to both parties, including the existing American options.  
  Fix: `trigger = { OR = { tag = JAP tag = USA } } on jap_kishi.12 and jap_kishi.38.`

## events/KMT_China_Events.txt

- [x] `events/KMT_China_Events.txt:1801` (typo) add_popularity uses ideology = social_liberalism (lowercase); the ideology is Social_Liberalism, so the popularity change is ignored. The same typo appears at lines 8062 and 8088 (KMT_Shanghai.3). **Fixed:** Use the active Social Liberalism ideology key in the Taiwan and Shanghai popularity effects.  
  Fix: `ideology = Social_Liberalism`
- [x] `events/KMT_China_Events.txt:2597` (cancel-out) Strait_Crisis.18 option b adds the timed idea CHI_operation_black_magic_idea and then removes it in the same option. **Fixed:** Keep the timed Operation Black Magic idea when that option adds it.  
  Fix: `Delete the hidden_effect remove_ideas line.`
- [x] `events/KMT_China_Events.txt:3466` (other) CHI_INDO.8 option a (CHI only) re-fires CHI_INDO.8 to CHI itself, so CHI gets the same event again every time it picks this option. **Fixed:** Prevent China’s event option from resending the event to itself; Vietnam still receives its copy.  
  Fix: `Remove country_event = CHI_INDO.8 from the CHI block; keep the VIE one.`
- [x] `events/KMT_China_Events.txt:4368` (typo) TIBET_KMT.4 uses promote_character = social_democrat inside a character scope, which is not a valid usage and does nothing. **Fixed:** Keep the valid scoped promotion of Tenzin Gyatso to his Social Democratic role and remove the redundant unqualified promotion, which requires an explicit ideology for a multi-role character.
- [x] `events/KMT_China_Events.txt:4372` (copy-paste) TIBET_KMT.4 option a repeats the set_cosmetic_tag, news_event TIBET_KMT.6 and focus completion lines, so the news event fires twice. **Fixed:** Apply Tibet’s submission cosmetic tag, announcement and Chinese focus completion once.  
  Fix: `Delete lines 4375-4377.`
- [x] `events/KMT_China_Events.txt:5459` (copy-paste) KMT_50s_Mainland.39 is sent to USA but gives the resource rights to ENG. **Fixed:** Grant the agreed mining rights to the United States, the recipient of the offer.  
  Fix: `receiver = USA (or ROOT)`
- [x] `events/KMT_China_Events.txt:7273` (other) KMT_Civilwar.31 goes to both PRC and CHI, and each copy's immediate block sends KMT_Civilwar.32 to both, so each country gets .32 twice and Changheng_campaign is activated repeatedly. **Fixed:** Send one Changheng follow-up per country and have only the Nationalist recipient start the mission.  
  Fix: `Wrap the .31 immediate in if = { limit = { tag = CHI } ... }`
- [x] `events/KMT_China_Events.txt:7365` (always-false) KMT_Civilwar.34 is fire_only_once, so the copies it sends to SOV and PRC from its own immediate block are blocked, and the non-CHI option never shows. **Fixed:** Send distinct Xinjiang annexation notifications to the Soviet Union and the PRC after China confirms annexation, avoiding blocked self-calls.  
  Fix: `Move the SOV/PRC notification to a separate event, or drop fire_only_once and limit the immediate block to tag = CHI.`
- [x] `events/KMT_China_Events.txt:7416` (scope) In KMT_Civilwar.35, the else_if/else capital fallbacks are inside the first if body instead of after it, so they never act as fallbacks when state 601 is lost. **Fixed:** Evaluate the Nationalist capital fallbacks in sequence and leave a government already moved to Taipei in place.  
  Fix: `Close the if block after CHI = {set_capital = {state = 601 }} so else_if/else follow it.`

## events/KOR_Bad_End_Events.txt

- [x] `events/KOR_Bad_End_Events.txt:65` (dead-end) Samoan_Proposal.4 fires news_event Samoan_Proposal.7, which is not defined anywhere in the mod. **Fixed:** Drop the undefined Samoan news call. The existing proposal announcement and bad-end event remain connected.  
  Fix: `Remove the line or point it at the intended existing news event (likely Samoan_Proposal.10, which is already queued in immediate).`

## events/KOR_Election_Events.txt

- [x] `events/KOR_Election_Events.txt:403` (always-false) KOR_election.1979 date window uses '>' twice, so the intended one-month window is open-ended instead. **Fixed:** End the 1979 South Korean election window on the intended January deadline.  
  Fix: `Change line 403 to 'date < 1980.1.6'.`
- [x] `events/KOR_Election_Events.txt:549` (typo) KOR_election_97prepare.1 fires 'kor_election_97prepare.2' (lowercase namespace) but the declared namespace is 'KOR_election_97prepare'; event .2 is also defined with the lowercase id. **Fixed:** Use the declared Korean election namespace in the event definition and all three calls.  
  Fix: `Rename id at line 571 and the three references (549, 557, 565) to KOR_election_97prepare.2.`

## events/KPA_Focus_Events.txt

- [x] `events/KPA_Focus_Events.txt:64` (other) Korean_UN.1 is a world news event whose only option is restricted to USA or its faction members, leaving every other recipient with no valid option. **Fixed:** Add a localized reaction for countries outside the US faction so every newspaper recipient can dismiss the story.  
  Fix: `Add a second option with the inverse trigger (or no trigger) for non-US-aligned recipients.`

## events/Kenya.txt

- [x] `events/Kenya.txt:788` (copy-paste) Kenyan event kenya.32 creates a faction named 'South Africa-Rhodesia Defensive Pact' with ZIM, POR and SAF, apparently copied from a Rhodesia/South Africa event. **Fixed:** The pact and members match the Rhodesian storyline. Let Rhodesia, the only recipient from the Uhuru War focus, form the pact as its leader and add the Portuguese and South African partners.
- [x] `events/Kenya.txt:875` (copy-paste) In kenya.33 NGR's non-aggression pact targets itself instead of KEN. **Fixed:** Direct Nigeria’s reciprocal non-aggression pact to Kenya.  
  Fix: `Change 'country = NGR' to 'country = KEN' at line 875.`
- [x] `events/Kenya.txt:946` (copy-paste) VOL is told to guarantee itself in kenya.33. **Fixed:** Remove Upper Volta’s self-guarantee. Its preceding guarantee to Kenya already covers the intended party.  
  Fix: `Change to 'VOL = { give_guarantee = KEN }' or remove the line.`
- [x] `events/Kenya.txt:1302` (other) kenya.39 option b sets the capital to state 547 and then starts a civil war whose rebel state list includes 547. **Fixed:** Keep the player’s newly set capital out of the opposing civil-war state list.  
  Fix: `Remove 547 from the rebel states list.`

## events/Korean_War.txt

- [x] `events/Korean_War.txt:1139` (copy-paste) UN-initiative armistice path: korea.22 (North Korean response) sends KOR the China-path response korea.19 instead of the UN-path response korea.23, leaving korea.23 unreachable. **Fixed:** Route North Korea’s UN-sponsored armistice reply to the South Korean UN-path event.  
  Fix: `Change korea.22 to fire korea.23 if the UN path is meant to use its own response; otherwise delete korea.23.`

## events/Later_Stalin_Events.txt

- [x] `events/Later_Stalin_Events.txt:51` (always-false) every_owned_state limit requires the state to be a core of KAZ, TAJ, UZB, KYR and TMS all at once, so it never matches and the population transfer never happens. **Fixed:** Apply the population transfer to states with a core belonging to any of the five Central Asian countries.  
  Fix: `Wrap the five is_core_of checks in OR = { }.`

## events/Lebanon_1950s_Events.txt

- [x] `events/Lebanon_1950s_Events.txt:138` (copy-paste) Lebanon_Elect.2 option b (Edde wins) creates Fouad Chehab as country leader, copied from option a. **Fixed:** Create Raymond Eddé with his existing portrait as the social liberal leader when his 1958 option wins.  
  Fix: `Replace it with the Raymond Edde leader, or remove it.`

## events/Lebanon_Crisis.txt

- [x] `events/Lebanon_Crisis.txt:122` (scope) In Lebanon_Crisis.2 option c (UAR branch), the SSNP cleanup runs in ROOT (USA) scope, so it clears USA's variable and flags instead of Lebanon's/Egypt's. **Fixed:** Clear the Lebanese SSNP variables and state markers in Lebanon’s scope before Egypt annexes it.  
  Fix: `Wrap the hidden_effect contents in EGY = { } (LEB has just been annexed) or LEB = { } before the annex.`

## events/Liberian_Events.txt

- [x] `events/Liberian_Events.txt:46` (scope) NPF/IPF (and later LPC/ECO) are created as dynamic countries with cosmetic tags, but later events scope to the real tags NPF/IPF/ULM/LPC, which never exist, so those war declarations, OOB loads and state transfers do nothing. **Fixed:** Save the dynamic NPFL, INPFL, and LPC as global targets and use them for subsequent wars, reinforcements, and the Sierra Leone alliance. Keep ULM as the defined static tag used by its existing deployment.  
  Fix: `Save each dynamic country as a global event target (as done for LIB_ecomog) and reference event_target:<name> instead of the bare tags.`
- [x] `events/Liberian_Events.txt:121` (copy-paste) ECOMOG dynamic country is given ruling_party = nationalist but 100% neutrality popularity and a neutrality party name. **Fixed:** Use the neutrality governing group for ECOMOG to match its party, leader ideology and popularity.  
  Fix: `Change ruling_party to neutrality.`

## events/MLA.txt

- [x] `events/MLA.txt:1021` (copy-paste) MLA.56 takes infantry equipment from BRM but adds it with producer = USA, while the matching support equipment uses producer = BRM. **Fixed:** Keep the original Burmese producer when transferring Burmese infantry equipment to Malaya.  
  Fix: `Change producer = USA to producer = BRM at line 1021.`
- [x] `events/MLA.txt:1703` (typo) MLA_Syndies.1 option trigger uses 'if = { tag = MLA }' with no limit block, so the tag check does not work as intended. **Fixed:** Use a direct Malayan recipient trigger on the syndicalist news option.  
  Fix: `Replace with trigger = { tag = MLA }.`

## events/Malaysia.txt

- [x] `events/Malaysia.txt:531` (copy-paste) MAL_ISLAND.4 ('Britain Rejects the Offer') transfers Christmas/Cocos Islands to Malaya exactly like the acceptance event MAL_ISLAND.3. **Fixed:** Preserve British ownership of Christmas Island and the Cocos Islands when Britain rejects the offer.  
  Fix: `Remove the two transfer_state lines from MAL_ISLAND.4 option a.`

## events/Mongolia50s.txt

- [x] `events/Mongolia50s.txt:296` (scope) inner_mongol.10 is received by PRC, but option b fires inner_mongol.12 on PRC itself, so PRC (not MON) completes MON_Chinese_Rejection. **Fixed:** Notify Mongolia of China’s rejection so Mongolia completes the intended rejection focus.  
  Fix: `MON = { country_event = inner_mongol.12 }`

## events/Morocco.txt

- [x] `events/Morocco.txt:759` (other) MOR_CIVIL_WAR.1 option a creates Abd el-Krim and militia units inside every_owned_state, so a duplicate commander and a nested per-RIF-state unit spawn happen for every transferred state. **Fixed:** Transfer the republican states first, then create one commander and one militia unit per Rif-owned state.  
  Fix: `Move create_corps_commander and the RIF every_owned_state/create_unit block out of the outer every_owned_state, after the transfers.`
- [x] `events/Morocco.txt:1332` (copy-paste) morroccoelection.1 option b (el-Fassi win) sets trotskyism = 23 and Social_Democratic = 0, an apparent column slip of the Social_Democratic value. **Fixed:** Assign the Elected El-Fassi government’s intended 23 points to Social Democratic popularity.  
  Fix: `trotskyism = 0 and Social_Democratic = 23 in option b.`
- [x] `events/Morocco.txt:1595` (scope) morocco_news.1 is a news event shown to every country but its titles/descs/options check has_country_flag on the receiving country, so for everyone except Morocco no title/desc/option is valid. **Fixed:** Resolve the Hassan news title, description and response by checking Morocco’s outcome flags in Morocco’s scope.  
  Fix: `Wrap the checks in FROM = { ... } (or MOR = { ... }) in all title/desc/option triggers.`

## events/NATO_Events.txt

- [x] `events/NATO_Events.txt:959` (copy-paste) twrta.1012 combined-arms rewards are inverted: engagement > 2 gives 0.1 doctrine reductions while the lower engagement > 1 tier gives 0.5. **Fixed:** Give the higher-participation branch the larger combined-arms doctrine discount.  
  Fix: `Swap the values: 0.5 (or 0.2) in the >2 branch (lines 931/937/943) and 0.1 in the >1 branch (lines 959/965/971).`
- [x] `events/NATO_Events.txt:1022` (other) Low-participation penalty is applied once by twrta.1011 and again by every member in twrta.1013, so cooperation drops by 2 + 2*N. **Fixed:** Show the cooperation loss without applying it again for each alliance member notified.  
  Fix: `Wrap twrta.1013's add_to_variable and NATO_clamp_bars in effect_tooltip = { }.`

## events/Nagaland_Unrest.txt

- [x] `events/Nagaland_Unrest.txt:57` (other) Nagaland_Unrest.3 re-fires itself every 3650 days, granting +150000 manpower and re-adding the RAJ core forever. **Fixed:** Remove the ten-year self-scheduling loop so the manpower and integration effects apply once per outside invocation.  
  Fix: `Remove the self-firing country_event block from Nagaland_Unrest.3.`

## events/Nepal_Events.txt

- [x] `events/Nepal_Events.txt:555` (dead-end) NEP_1959_Elect.1 is fired (IC_scripted_effects.txt:1022) but all three options only complete undefined focuses, so the 1959 election has no outcome. **Fixed:** Run the original focus rewards by directly firing each elected party’s existing and localized follow-up event.

## events/Netherlands.txt

- [x] `events/Netherlands.txt:17` (dead-end) hol.17 and hol.18 are fired from on_startup but every option only completes focuses that do not exist, so the election events do nothing. **Fixed:** Set the winning coalition’s governing party directly in the 1952 and 1956 votes, and preserve the established PvdA election shares from the inactive focus tree.

## events/NewsEvents.txt

- [x] `events/NewsEvents.txt:383` (always-false) Options use 'trigger = { tag = PRC tag = SOV }' (implicit AND of two tags), which is never true, so PRC/SOV (or PRC/USA) get no valid option in news.1007, news.1008, news.1011, news.1012. **Fixed:** Make the intended country groups alternative recipients of the four news reactions.  
  Fix: `Wrap in OR: trigger = { OR = { tag = PRC tag = SOV } } (and OR = { tag = PRC tag = USA } for news.1008.a).`
- [x] `events/NewsEvents.txt:574` (always-false) news.1016.b / news.1017.b require tag = USA AND FRA AND SOV AND ENG simultaneously, so the Security Council option never shows. **Fixed:** Allow any of the four listed Security Council members to choose the relevant response.  
  Fix: `trigger = { OR = { tag = USA tag = FRA tag = SOV tag = ENG } }`
- [x] `events/NewsEvents.txt:3688` (copy-paste) Several news events reuse the previous event's loc keys, showing the wrong story: news.1750 uses news.1749 keys; news.1757-1759 use news.1756 keys; news.1810 uses news.1809 keys; news.1621 option uses news.1620.a; news.1801 desc is the typo news.17801.d. **Fixed:** Use each story’s own title and description, and localize the reaction keys where they are missing.  
  Fix: `Point each event at its own id's keys (news.1750.t/.d/.a, news.1757.*, etc.; desc = news.1801.d).`
- [x] `events/NewsEvents.txt:4038` (copy-paste) news.1775 (Ali Saibou, fired by Niger.2) reuses news.1774's title/desc (Kountche's death); news.1777 (fired by Niger.4) uses news.1778's title/desc (Tandja). **Fixed:** Use the distinct Ali Saibou and Ibrahim Baré Maïnassara title and description keys for the Niger stories.  
  Fix: `title = news.1775.t / desc = news.1775.d; title = news.1777.t / desc = news.1777.d`

## events/Nicaragua.txt

- [x] `events/Nicaragua.txt:839` (copy-paste) nic.11 uses nic.12's description. **Fixed:** Show the description of the Calderón plan for the event about that plan.  
  Fix: `desc = nic.11.d`

## events/Nigeria 60s.txt

- [x] `events/Nigeria 60s.txt:1506` (dead-end) nga60.37 fires a non-existent event id 'nga60.38.d' so the Biafra famine news event nga60.38 never fires. **Fixed:** Launch the Biafra famine news event by event ID rather than by its description key.  
  Fix: `news_event = nga60.38`
- [x] `events/Nigeria 60s.txt:2324` (other) Sequential education-level ifs cascade: a country at level 1 is set to 2, then the later 'level = 2' checks fire and push it to 3 (two steps instead of one); the last if block is also a duplicate. **Fixed:** Apply exactly one education policy increase by making the existing level checks mutually exclusive and dropping the duplicate.  
  Fix: `Use if / else_if (check 2 first, then 1, then 0) or compute target = education_level_value + 1 once; drop the duplicate block at 2341-2346.`

## events/PAIGC_Events.txt

- [x] `events/PAIGC_Events.txt:337` (copy-paste) gbn_colonial_war.701 (Senegal expulsion, acts on SEN state 272) uses the Guinea description key. **Fixed:** Give the Senegalese expulsion its own description about Senegal and the affected PAIGC camps.  
  Fix: `desc = expulsion_of_paigc_sen_desc (add loc)`

## events/POR_1950.txt

- [x] `events/POR_1950.txt:752` (copy-paste) Salazar58.8 ('Salazar Denounces International Calls for Reform', fired from a POR focus) is a copy of Salazar58.5 (South Africa trade ties): same option text and it grants infrastructure_boost_general. **Fixed:** Remove the South Africa trade bonus copied into the Salazar reform announcement and give its confirmation text the correct subject.

## events/PRC_50s_Rework_Events.txt

- [x] `events/PRC_50s_Rework_Events.txt:2760` (cancel-out) PRC_50s_Rework_event.165 adds PRC_50s_Illiteracy_everywhere_4 and immediately fires news event .166, which removes that same idea; the intended 200-day delayed follow-up is then a no-op (fire_only_once). **Fixed:** Keep the fourth literacy phase in effect until the intended 200-day news follow-up.  
  Fix: `Delete the undelayed 'news_event = PRC_50s_Rework_event.166' line (and change the delayed call to news_event)`
- [x] `events/PRC_50s_Rework_Events.txt:3686` (always-false) PRC_FYP_event.1 option triggers leave gaps: with exactly 105, 119 or 120 factories no option is valid. **Fixed:** Use contiguous factory-count ranges below 105, from 105 to 119, and from 120 upward.  
  Fix: `a: < 105; b: NOT < 105 and < 120; c: NOT < 120 (or use > 104 / > 119 boundaries)`

## events/PRC_SOV.txt

- [x] `events/PRC_SOV.txt:67` (typo) transfer_state uses invalid state id '611S', so the state transfer in PRC_SOV.3 option c silently fails. **Fixed:** Transfer the defined Xilingol state when China annexes Xinjiang under the third option.  
  Fix: `transfer_state = 611`
- [x] `events/PRC_SOV.txt:79` (copy-paste) NOT-list of excluded Mongolian states repeats state 611 four times, so only 611/621/612 are actually excluded from getting PRC cores. **Fixed:** Keep one entry for each of the three distinct excluded Inner Mongolian state IDs, removing the repeated Xilingol checks.

## events/PRC_provisional_events.txt

- [x] `events/PRC_provisional_events.txt:218` (typo) Character id written as PRC_mao_zedong (lowercase) but the character is defined as PRC_Mao_Zedong, so promote/add_trait/set_portraits target a non-existent character. **Fixed:** Use the registered Mao Zedong character for promotion, traits and portraits.  
  Fix: `Replace PRC_mao_zedong with PRC_Mao_Zedong (3 places)`

## events/Pakistan_1960s_General_Events.txt

- [x] `events/Pakistan_1960s_General_Events.txt:100` (dead-end) PAK_MAAG.4 option fires PAK_MAAG.4 itself with no delay and no fire_only_once, creating an endless event loop. **Fixed:** Remove the immediate MAAG self-call while preserving the existing delayed sequel.  
  Fix: `Remove 'country_event = PAK_MAAG.4' (the real follow-up is PAK_MAAG.5 in 365 days)`

## events/Pakistan_1975_Democratic_Events.txt

- [x] `events/Pakistan_1975_Democratic_Events.txt:29` (dead-end) PAK_1975_Election.2 options require AL, PPP or PNA to reach a 20-weight plurality; for a player (or AI without a forcing game rule) where none does, the event has no valid option. **Fixed:** Preserve all regular eligibility and configured outcomes, and allow the existing results when no party meets the vote threshold.  
  Fix: `Add a fallback option or make the last option the else-case`

## events/Pakistan_1977_Elections.txt

- [x] `events/Pakistan_1977_Elections.txt:15` (dead-end) PAK_1977_Elections.1 has only two options, each gated on PPP or PNA reaching a 20-weight plurality; if another party leads or the vote splits, no option is valid and the election chain stalls. **Fixed:** Allow the existing PPP and PNA outcomes when the plurality rules yield no eligible winner.  
  Fix: `Add a fallback option (or make one option's trigger the negation of the other)`

## events/Pakistan_60s_Foriegn_Event_Chains.txt

- [x] `events/Pakistan_60s_Foriegn_Event_Chains.txt:637` (cancel-out) PAK_Kashmir_Unrest.3 re-adds timed idea Radio_Free_Kashmir and then immediately swaps it out for Radio_Free_Kashmir2, so the timed add and its idea_len/idea_date variables are pointless and Radio_Free_Kashmir2 becomes permanent. **Fixed:** Remove the prior radio spirit and grant its upgraded version for the intended three years with matching timer metadata.  
  Fix: `Drop the add_timed_idea/set_variable lines; add Radio_Free_Kashmir2 as a timed idea if a duration is intended`
- [x] `events/Pakistan_60s_Foriegn_Event_Chains.txt:670` (cancel-out) PAK_Kashmir_Unrest.4 option b removes Radio_Free_Kashmir2 and then swap_ideas tries to remove the same (already removed) idea to add Kashmir_Agitation. **Fixed:** Remove the old radio spirit only once, then apply the documented four-year Kashmir Agitation spirit and track its duration.  
  Fix: `Delete the standalone 'remove_ideas = Radio_Free_Kashmir2' line`
- [x] `events/Pakistan_60s_Foriegn_Event_Chains.txt:816` (copy-paste) KASHMIR_60s.3 (status-quo settlement, India keeps its Kashmir) gives PAK cores on India's Kashmir states instead of RAJ cores. **Fixed:** Core the Indian-owned side of Kashmir for India in the status-quo settlement, while Pakistan retains cores on its own side.  
  Fix: `add_core_of = RAJ inside the RAJ block`

## events/Pakistani_Events.txt

- [x] `events/Pakistani_Events.txt:1224` (dead-end) Dem_Ayub65.5 option makes PAK fire Dem_Ayub65.5 again with no delay or fire_only_once, so the event loops forever (and stacks opinion modifiers). **Fixed:** Send Pakistan the existing deployment follow-up instead of refiring the acceptance event.  
  Fix: `Remove the self-referencing country_event (or point it to the intended follow-up, e.g. Dem_Ayub65.6)`
- [x] `events/Pakistani_Events.txt:1356` (dead-end) DemRahman1970.0 options require PPP or Awami League to reach a 20-weight plurality; if neither does (non-forced case), no option is valid. **Fixed:** Offer the established 1970 election outcomes when neither plurality condition is met, preserving forced AI results.  
  Fix: `Add a fallback option or make option b the else-case of option a`

## events/Persia.txt

- [x] `events/Persia.txt:251` (dead-end) persia.11 and persia.12 fire news.506, news.507 and news.508, and none of these events exist. **Fixed:** Remove the three calls to absent news stories while preserving the original choices and territorial effects.  
  Fix: `Define news.506-508 or remove the calls`

## events/Philippines.txt

- [x] `events/Philippines.txt:502` (dead-end) HUK_insurgency.23 is only referenced inside effect_tooltip, so it never fires, and the .23 -> .18 -> .19/.20/.24 chain can never run. **Fixed:** Schedule the existing Manila operation two weeks after the Philippine government chooses expanded surveillance.  
  Fix: `Fire it for real, e.g. hidden_effect = { country_event = { id = HUK_insurgency.23 days = 14 } } alongside the tooltip`

## events/President_Robertson.txt

- [x] `events/President_Robertson.txt:86` (dead-end) Robertson88.2 (fired from the USA_Robertson_1988 focus tree) activates a mission that does not exist. **Fixed:** Offer the existing Right to Life Constitutional Amendment through the same Congress queue flag as Robertson’s proposal focus.

## events/Project_FUBELT.txt

- [x] `events/Project_FUBELT.txt:103` (copy-paste) FUBELT.4.a, the positive stability reaction to the successful Chilean coup, includes communist Cuba alongside NATO members. **Fixed:** Give the positive coup reaction only to NATO members; Cuba can use the Soviet-aligned or neutral reaction as appropriate.  
  Fix: `Remove tag = CUB from .a (Cuba gets .b through is_in_faction_with = SOV)`

## events/Red_Scare_USA.txt

- [x] `events/Red_Scare_USA.txt:470` (always-false) Red_Scare_Cul.3.b lists 16 TAG = checks with no OR, so the implicit AND can never be true and the option never shows. **Fixed:** Use a tag disjunction so each of the sixteen intended countries can select its reaction.  
  Fix: `Wrap the tag list in OR = { ... }`

## events/Romania.txt

- [x] `events/Romania.txt:128` (copy-paste) swfs.3.a transfers state 78 twice and never transfers 911, even though it cores 911 and renames it Basarabia de Nord. **Fixed:** Transfer northern Bessarabia to Romania before applying the existing core and naming effects.  
  Fix: `Change line 128 to ROM = { transfer_state = 911 }`

## events/Russia_1990s.txt

- [x] `events/Russia_1990s.txt:33` (always-false) In CSTO.1/2/3, every add_to_faction is gated on RUS itself having is_in_faction = no, which is false once RUS has created or joined the faction, so no member is ever added. **Fixed:** Check whether each prospective member exists and is outside a faction, instead of checking the Russian founder after it joins.  
  Fix: `Check the target instead, e.g. if = { limit = { UKR = { is_in_faction = no } } add_to_faction = UKR }`

## events/SOV_Khrushchev_Events.txt

- [x] `events/SOV_Khrushchev_Events.txt:295` (cancel-out) SOV_KHR.5.a adds +0.05 and then -0.05 to the same variable, liberalism, so the net effect is zero. **Fixed:** Make Khrushchev’s liberalism gain and Stalinism loss affect their respective variables, matching the existing tooltips.

## events/SOV_Ustinov_events.txt

- [x] `events/SOV_Ustinov_events.txt:155` (copy-paste) SOV_UST.10 ('Review the Military') is a verbatim copy of SOV_KAG.10: it kills the leader, removes Kaganovichism ideas and creates Lazar Kaganovich or Gorbachev in Ustinov's path. **Fixed:** Keep the military review’s existing stability and political power rewards, with localized review text and no unrelated Kaganovich succession effects.

## events/SWK_events.txt

- [x] `events/SWK_events.txt:549` (copy-paste) SWK_USB.11 annexes Malaya (MAL) but cores state 783 (Brunei), copied from SWK_USB.8. **Fixed:** Core the integrating Malayan government’s own territory before annexing it, rather than adding a core to Brunei again.

## events/Sino_Indian_War.txt

- [x] `events/Sino_Indian_War.txt:373` (other) SINO_INDIAN_WAR.16 fires news event SINO_INDIAN_WAR.18 as a country_event. **Fixed:** Dispatch the first clash announcement with the news event effect matching its definition.  
  Fix: `Change to an appropriate country event, or news_event = SINO_INDIAN_WAR.18 if the news was intended.`
- [x] `events/Sino_Indian_War.txt:549` (copy-paste) SINO_INDIAN_WAR.21.b (PRC declares war) sends the UN ceasefire event .33 to PRC twice and never to RAJ, so RAJ's UN_CEASEFIRE_RAJ_1962 mission never activates. **Fixed:** Notify India as well as China so both sides receive their matching UN ceasefire missions.  
  Fix: `Change PRC = { country_event = { id = SINO_INDIAN_WAR.33 days = 30 } } to RAJ = { ... } at line 549.`
- [x] `events/Sino_Indian_War.txt:722` (copy-paste) SINO_INDIAN_WAR.26.a runs on RAJ but gives RAJ both Himalayan_Defeat and Himalayan_Victory; PRC gets neither, and the .28 news is sent to RAJ twice. **Fixed:** Give the Himalayan victory spirit to China and keep only one defeat announcement for India.  
  Fix: `Wrap the Himalayan_Victory timed idea in PRC = { } and drop the duplicate news_event = SINO_INDIAN_WAR.28 at line 726.`

## events/Six_Days_War.txt

- [x] `events/Six_Days_War.txt:1275` (other) SIX_DAYS_WAR.23 ('Eilat Retaken') gives Israel back only state 755, not 1296, which SIX_DAYS_WAR.21 transferred to Egypt. **Fixed:** Return Eilat and the adjoining state that Egypt captured together in the preceding border-war outcome.  
  Fix: `Add transfer_state = 1296 inside ISR = { } in SIX_DAYS_WAR.23, if 1296 is meant to be returned.`

## events/SovietUnion_Focus_Events.txt

- [x] `events/SovietUnion_Focus_Events.txt:77` (scope) austria.10.a puts else inside the if body instead of after it, so the non-TfV puppet fallback never runs. **Fixed:** Place the ordinary East Austrian puppet fallback after the DLC autonomy branch.  
  Fix: `Move else = { puppet = ADR } out of the if block so it follows the if's closing brace.`
- [x] `events/SovietUnion_Focus_Events.txt:2228` (copy-paste) In sov.1001, state 91 is missing start_resistance = yes, which every sibling state has, so set_resistance and add_resistance_target do nothing there. **Fixed:** Start resistance in state 91 before setting its strength and target, matching nearby uprising states.  
  Fix: `Add start_resistance = yes to the 91 = { } block.`

## events/Stalin_Notes.txt

- [x] `events/Stalin_Notes.txt:1245` (scope) StalinNotes.54 multiplies DDR's unset Soviet_German_Pop instead of SOV.Soviet_German_Pop, so the x1000 scaling the following add_manpower calls depend on is lost. **Fixed:** Apply the thousand-person conversion to the Soviet variable used by the later population transfers.  
  Fix: `multiply_variable = { SOV.Soviet_German_Pop = 1000 } (check the intended order of operations).`

## events/Suez_rework.txt

- [x] `events/Suez_rework.txt:260` (always-true) suez.15 fires suez.37 in the same tick it declares war, while Egypt still controls 746 and 1279, so option b always applies and Britain immediately white-peaces Egypt through suez.39. **Fixed:** Assess the initial Suez operation after seven days if fighting continues, use the correct Suez and Port Said state IDs, and route partial control to the existing failed-push response.  
  Fix: `Delay suez.37 (e.g. country_event = { id = suez.37 days = N }) and make the option triggers cover the mixed case.`
- [x] `events/Suez_rework.txt:716` (copy-paste) suez.28 (ceasefire) has Egypt white-peace Israel and Britain but not France, so France stays at war after Suez_Crisis_Over is set. **Fixed:** End Egypt’s war with France when the ceasefire ends its fighting with Britain and Israel.  
  Fix: `Add white_peace = FRA inside EGY = { } in suez.28.`
- [x] `events/Suez_rework.txt:785` (copy-paste) suez.30 and suez.31 send suez.36 (commented '#for ENG') to EGY, which already receives suez.33, so Britain gets no outcome event. **Fixed:** Send both versions of the British outcome notification to Britain.  
  Fix: `ENG = { country_event = suez.36 } at lines 785 and 838.`
- [x] `events/Suez_rework.txt:943` (dead-end) operationkadesh.1 activates mission defend_sinai, which is not defined anywhere in the mod (Phase 1 finding confirmed). **Fixed:** Remove the activation of the unimplemented Defend Sinai mission.  
  Fix: `Remove the line or define the decision/mission.`

## events/Syria.txt

- [x] `events/Syria.txt:642` (copy-paste) syria.57 'LEB agrees to puppet' annexes Lebanon outright instead of puppeting it, then gives the annexed LEB an AI strategy. **Fixed:** Make Lebanon a Syrian puppet as the acceptance text promises, retaining its alliance AI strategy.  
  Fix: `puppet = LEB instead of annex_country = { target = LEB }.`

## events/Third_Balkan_War.txt

- [x] `events/Third_Balkan_War.txt:546` (scope) News event THIRD_BALKAN_WAR.20's immediate else-branch runs for every non-TUR recipient, so every country in the world removes/re-adds nato_member and enters a war relation with PDG. **Fixed:** Restrict the war declaration and timer to the Turkish recipient, and set the start flag for the PDG path as well.  
  Fix: `Change `else = {` to `else_if = { limit = { tag = TUR } ... }` so only Turkey declares the war relation on PDG.`
- [x] `events/Third_Balkan_War.txt:1361` (scope) THIRD_BALKAN_WAR.52 sets a war relation from TUR to TUR (itself) instead of between the UAR and Turkey. **Fixed:** Start the war relation between Turkey and Egypt, which represents the UAR in this branch.  
  Fix: `Use `diplomatic_relation = { country = EGY relation = war_relation active = yes }` (or run it in EGY scope targeting TUR).`
- [x] `events/Third_Balkan_War.txt:2062` (always-false) Cyprus outcome check in news event .75 includes `tag = TUR`, so for every non-Turkish recipient a Turkish-held Cyprus falls through to the 'divided' branch, firing .78 and setting the Divided flag alongside the Turkish-occupied flag. **Fixed:** Evaluate and announce Cyprus and mainland outcomes once from Turkey, with separate Turkish, Greek, and divided control conditions.  
  Fix: `Wrap the whole immediate body in `if = { limit = { tag = TUR } ... }` (as other news events in the file do), or drop `tag = TUR` from the first limit and gate the block on one country.`
- [x] `events/Third_Balkan_War.txt:2284` (copy-paste) Branch commented 'Greece holds all its victory areas but Turkey controls Cyprus' checks ticker = -6 (Turkish total victory) and sends TUR event .79, which then offers Cyprus to Greece; it should be ticker = 5 and is in any case shadowed by the earlier `= 5` branch. **Fixed:** Check the Greek mainland victory with Turkish-held Cyprus first, so the special settlement is selected before the generic Greek victory.  
  Fix: `Change to `Greco_Turkish_War_Ticker = 5` and move this else_if before the plain `= 5` branch at line 2260.`
- [x] `events/Third_Balkan_War.txt:4023` (copy-paste) `news_event = THIRD_BALKAN_WAR.121` fires a country_event id as a news event; .121 is the US 'respond' country event, while the matching news event .122 (Greek humiliation) is never fired. **Fixed:** Send the existing Greek humiliation news in the three Turkish victory outcomes.  
  Fix: `Replace `news_event = THIRD_BALKAN_WAR.121` with `news_event = THIRD_BALKAN_WAR.122` at lines 4023, 4107 and 4223.`
- [x] `events/Third_Balkan_War.txt:4057` (copy-paste) Event .116 option b sends the US event .116 to Turkey (self-loop) when Turkey is not in NATO; the intended Turkish response event .1171 is never fired. **Fixed:** Send Turkey its intended response event when it is outside NATO.  
  Fix: `Change to `TUR = { country_event = THIRD_BALKAN_WAR.1171 }`.`
- [x] `events/Third_Balkan_War.txt:4626` (scope) Event .130 option c transfers states to SYR and puppets it, but .130 is only fired when SYR does not exist, so the transfers and puppet are no-ops. **Fixed:** Create Syria through the state-scoped assignment of the five intended states before setting its Turkish puppet and cosmetic tag.  
  Fix: `Release SYR first, e.g. `EGY = { release = SYR }` before the SYR transfers (or release_puppet from TUR).`
- [x] `events/Third_Balkan_War.txt:5753` (copy-paste) Option .174.a sends news event .177 as a country_event to SOV; its sibling option sends SOV the country event .176, and the matching .175 (Imperialist_Advance) is never fired. **Fixed:** Notify the Soviet Union with the existing Imperialist Advance country event.  
  Fix: `Change to `SOV = { country_event = THIRD_BALKAN_WAR.175 }`.`
- [x] `events/Third_Balkan_War.txt:6121` (copy-paste) News event .186 fires itself as a country_event on ISR; the intended Israeli defeat event .187 (Major_Defeat) is never fired. **Fixed:** Send the existing Israeli defeat event instead of treating the news event as a country event.  
  Fix: `Change to `country_event = THIRD_BALKAN_WAR.187`.`

## events/Turkey_1950s.txt

- [x] `events/Turkey_1950s.txt:379` (copy-paste) The 1954 election event TUR_1950_ELECTIONS.3 completes the 1950 election focus instead of TUR_1954_General_Elections (both options). **Fixed:** Complete the 1954 election focus for both 1954 winners.  
  Fix: `Use `complete_national_focus = TUR_1954_General_Elections` at lines 379 and 398.`
- [x] `events/Turkey_1950s.txt:561` (copy-paste) DP-triumphs-1954 event removes the CHP-victory ideas only if the DP won in 1950, which is when those ideas are absent; should check the CHP victory focus. **Fixed:** Clear the old National Assembly ideas if the CHP, rather than the DP, won the previous election.  
  Fix: `Change the limit to `has_completed_focus = TUR_CHP_Victory`.`
- [x] `events/Turkey_1950s.txt:1268` (copy-paste) TUR_FOR.15 sends the event to PDG when GRE exists (and to PDG again if PDG exists), so non-communist Greece never receives it. **Fixed:** Send the engagement to Greece rather than to the communist Greek tag when Greece is the existing recipient.  
  Fix: `Change line 1268 to `GRE = {`.`
- [x] `events/Turkey_1950s.txt:1388` (copy-paste) TUR_CYPRUS.3 sends THIRD_BALKAN_WAR.1 to GRE inside the `country_exists = PDG` branch, so communist Greece never receives it. **Fixed:** Send the Cyprus chain opening to communist Greece when PDG is the existing country.  
  Fix: `Change line 1388 to `PDG = {`.`

## events/Turkey_new.txt

- [x] `events/Turkey_new.txt:109` (always-false) Option TUR_Elections.1.a requires flags TUR_lightened_secular_laws and TUR_electoral_reform that are never set anywhere, so the CHP-victory option can never be chosen. **Fixed:** Use the two choices available in the active 1950 election chain for CHP eligibility. The other flags belong to a focus tree in Need Finished.

## events/USA.txt

- [x] `events/USA.txt:1648` (scope) 1956 GOP nomination checks dwight_heart_attack as a global flag, but usa.3 sets it as a country flag, so the Eisenhower-renomination block never applies. **Fixed:** Check the country-scoped heart-attack outcome before offering Eisenhower’s renomination.  
  Fix: `Change line 1648 to NOT = { has_country_flag = dwight_heart_attack } (event fires on USA), or set_global_flag at 9003.`
- [x] `events/USA.txt:3139` (scope) 1968 Humphrey nomination checks lbj_63 as a global flag, but it is only ever set as a country flag (USA1963.txt:69, IC_scripted_effects.txt:1819). **Fixed:** Read Johnson’s accession flag in USA scope for Humphrey’s 1968 option.  
  Fix: `Replace has_global_flag = lbj_63 with has_country_flag = lbj_63 at line 3139.`
- [x] `events/USA.txt:9030` (copy-paste) Eisenhower heart-attack follow-ups usa.4/usa.5 are copies of the Truman assassination news events; usa.4 sets truman_alive and uses Truman pictures. **Fixed:** Use existing Eisenhower artwork for both outcomes and remove the Truman survival flag from Eisenhower’s recovery announcement.  
  Fix: `Set dwight_alive (or nothing) instead of truman_alive at 9030 and use Eisenhower pictures.`

## events/USA_1980s_Admin_Specific_Events.txt

- [x] `events/USA_1980s_Admin_Specific_Events.txt:260` (other) RUMSFELD84.3 adds ideas that are not defined anywhere (USA_Anglo_Canadian_Trade_Deal, CAN_Anglo_Canadian_Trade_Deal), so the trade-deal reward does nothing. **Fixed:** Use the registered reciprocal US and Canadian trade-treaty spirits for the agreement.
- [x] `events/USA_1980s_Admin_Specific_Events.txt:439` (copy-paste) Kerry_NAFTA.1 'Not Sign' option fires Jackson88.3 ('President Jackson Announces Change in Beliefs'), copied from Jackson88.2.b. **Fixed:** Remove an unrelated Jackson news report from Kerry’s NAFTA rejection path.  
  Fix: `Remove news_event = Jackson88.3 from Kerry_NAFTA.1.b (Kerry_NAFTA.3 already covers the outcome).`
- [ ] `events/USA_1980s_Admin_Specific_Events.txt:496` (dead-end) Reagan_VRA.5 activates a mission that does not exist, so the VRA reauthorization vote never starts. **Deferred:** No live caller or equivalent reauthorization bill exists. The only count definition is an explicit no-op placeholder, and the old veto-override outcomes have no defined rules in the current Congress queue.
- [x] `events/USA_1980s_Admin_Specific_Events.txt:540` (other) Wilson_JAP.1 options add undefined ideas (JAP_Remilitarization, Japanese_Economic_Concessions, JAP_Japanese_Economic_Concessions), so each choice has no mechanical effect. **Fixed:** Use the established Japanese rearmament debate and export restraint spirits, and give the United States the defined agreement with Japan when concessions are accepted.
- [x] `events/USA_1980s_Admin_Specific_Events.txt:668` (scope) Stevenson88 TPFTA acceptance options add PREV.id to the global array at top-level option scope, where PREV is not set, so the accepting country is never recorded. **Fixed:** Record each accepting country’s own ID in the TPFTA array.  
  Fix: `Use THIS.id (or ROOT.id) instead of PREV.id on all seven lines.`
- [x] `events/USA_1980s_Admin_Specific_Events.txt:1890` (typo) Event id Mondale88.1 uses namespace 'Mondale88', but the file only declares 'MONDALE88'. **Fixed:** Use the registered MONDALE88 namespace consistently in the news definition and its calling focus.  
  Fix: `Add add_namespace = Mondale88 (or rename the event and its caller to MONDALE88.1).`

## events/USA_1980s_CIA.txt

- [x] `events/USA_1980s_CIA.txt:1481` (typo) No-fly-zone bombing blocks target building tags and a type that do not exist, so the air_base and anti-air damage/removal never happens. **Fixed:** Use the installed engine’s documented type field and the defined anti-air building ID in each of the copied strike effects.  
  Fix: `Use types = { air_base } / types = { anti_air_building } in damage_building, and type = anti_air_building in remove_building.`
- [x] `events/USA_1980s_CIA.txt:1992` (copy-paste) The Kurdish state transfer filter lists is_core_of = TRK twice in both branches; one entry was probably meant to be another tag. **Fixed:** Remove the duplicate Turkmen core check from both Kurdish transfer filters while preserving each distinct listed group.
- [x] `events/USA_1980s_CIA.txt:2557` (scope) Gladio80.7 (fired on USA from Gladio80.6) uses network_strength^PREV at top-level option scope, where PREV is unset; it should reference the sender (FROM). **Fixed:** Increase the sender’s Gladio network rather than looking up an unset PREV scope.  
  Fix: `add_to_variable = { network_strength^FROM = 0.15 }`
- [x] `events/USA_1980s_CIA.txt:3889` (always-false) CIA_SOM.3 adds WSL/SAL to the new coalition only if the event country itself is not in a faction, which is never true right after it creates the faction. **Fixed:** Add Western Somalia and the Somali Abbo Liberation Front when each prospective member is eligible.  
  Fix: `if = { limit = { WSL = { is_in_faction = no } } add_to_faction = WSL } (same for SAL).`
- [x] `events/USA_1980s_CIA.txt:4808` (copy-paste) CIA_ANG.33 runs the same add_to_war in the event country for the Zaire, France and South Africa flags, instead of scoping into ZAI/FRA/SAF, so the allies never join. **Fixed:** Run the intervention effects on Congo under the Zaire cosmetic regime, France, and South Africa when each partner agreed.  
  Fix: `Wrap each add_to_war in the matching country scope (e.g. ZAI = { add_to_war = {...} }, FRA = {...}, SAF = {...}).`
- [x] `events/USA_1980s_CIA.txt:5234` (copy-paste) CIA_ANG.63 option a has an OR of two identical UNT strength_ratio >= 1 checks that overlap option b; the ANG-is-stronger case (which leads to ANG annexing UNT in CIA_ANG.64) is never tested. **Fixed:** Select the Angolan government victory when UNITA does not exceed its strength, giving equal strength a defined outcome.  
  Fix: `Option a trigger: UNT = { strength_ratio = { tag = ANG ratio < 1 } }`
- [x] `events/USA_1980s_CIA.txt:6070` (copy-paste) CIA_SAF80.16 (South Africa) raises US influence in Azerbaijan instead of South Africa, copied from the Karabakh events. **Fixed:** Apply the influence change to South Africa in the South African agreement event.  
  Fix: `influence_target = SAF.id`
- [x] `events/USA_1980s_CIA.txt:7021` (always-false) CIA_CYCLONE.250 never adds the agreeing countries to the coalition: inside PREV (the faction creator) is_in_faction = no is false, and add_to_faction = PREV points back at the member. **Fixed:** Choose an unaligned coalition organizer and invite each eligible willing member by checking membership before changing to the founder’s scope.  
  Fix: `every_country = { limit = { has_country_flag = Afghan_Coalition_Agree is_in_faction = no } PREV = { add_to_faction = PREV } }`

## events/USA_1980s_ForPol.txt

- [x] `events/USA_1980s_ForPol.txt:639` (dead-end) LEB_USA.2 fires news_event LEB_USA.4, which is not defined anywhere in the mod. **Fixed:** Replace the blank acknowledgment and remove the call to the undefined international news event.  
  Fix: `Define news_event LEB_USA.4 or remove the call.`
- [x] `events/USA_1980s_ForPol.txt:962` (copy-paste) India accepting disarmament fires news_event USA_SOV_NUKE.24, which is the India-chain country event for the US (decline outcome); the India news event USA_SOV_NUKE.21 is never fired. **Fixed:** Use the existing Indian disarmament news on acceptance.  
  Fix: `news_event = USA_SOV_NUKE.21`
- [x] `events/USA_1980s_ForPol.txt:2509` (copy-paste) Both options of SOV_USA88.17 send SOV_USA88.18 to the USA, so the reject reply SOV_USA88.19 can never fire. **Fixed:** Send the distinct rejection message when the Soviet Union declines.  
  Fix: `In option b: country_event = SOV_USA88.19`
- [x] `events/USA_1980s_ForPol.txt:4822` (other) Chernobyl_USA.5 option b adds an idea that does not exist, so the option has no effect. **Fixed:** Grant the existing Nuclear Energy Freeze idea used for the same civilian energy policy in the US focus trees.  
  Fix: `Define the Nuclear_Energy_Phaseout idea or point to an existing one.`
- [x] `events/USA_1980s_ForPol.txt:5002` (copy-paste) Hungary accepting the US trade deal gets trade_treaty_ROM instead of trade_treaty_USA. **Fixed:** Grant Hungary a trade treaty targeted at the United States.  
  Fix: `add_ideas = trade_treaty_USA`
- [x] `events/USA_1980s_ForPol.txt:5211` (copy-paste) Both options of SOV_USA84.15 fire SOV_USA84.17, so the alternate reply SOV_USA84.16 is never fired. **Fixed:** Route the Romanian acceptance option to the localized acceptance event, leaving rejection on the rejection event.  
  Fix: `In option b: country_event = SOV_USA84.16 (or swap with option a, depending on which reply is the acceptance).`
- [x] `events/USA_1980s_ForPol.txt:6290` (copy-paste) JAP_USA80.1 opinion modifiers target the wrong countries: Japan raises opinion of ARG and the USA raises opinion of itself. **Fixed:** Direct the agreement’s opinion benefits from Japan to the United States and vice versa.  
  Fix: `Japan: target = USA; inside USA block: target = JAP`
- [x] `events/USA_1980s_ForPol.txt:7489` (copy-paste) Both options of USA_SAF_Collapse.13 fire USA_SAF_Collapse.14, so USA_SAF_Collapse.15 is never fired. **Fixed:** Send the existing rejection event if the parties decline the proposal.  
  Fix: `In option b: country_event = USA_SAF_Collapse.15`
- [x] `events/USA_1980s_ForPol.txt:7541` (copy-paste) Both options of USA_SAF_Collapse.16 fire USA_SAF_Collapse.17, so the ceasefire-rejected reply USA_SAF_Collapse.18 is never fired. **Fixed:** Send the existing ceasefire rejection event after a refusal.  
  Fix: `In option b: country_event = USA_SAF_Collapse.18`
- [x] `events/USA_1980s_ForPol.txt:8100` (other) Taiwan gets Dismantled_WMD_Program on the option where its nuclear programme continues, not on the option where it ends. **Fixed:** Apply the dismantlement spirit only to Taiwan’s agreement to end the program.  
  Fix: `Move add_ideas = Dismantled_WMD_Program into option a.`
- [x] `events/USA_1980s_ForPol.txt:8203` (copy-paste) Both options of US_LATAM84.4 fire US_LATAM84.6, so US_LATAM84.5 is never fired. **Fixed:** Report accepted Latin American political reforms to the United States as accepted.  
  Fix: `Point one option at US_LATAM84.5 (likely option a, following the a->lower-id pattern used elsewhere).`

## events/USA_1980s_General_Events.txt

- [x] `events/USA_1980s_General_Events.txt:203` (other) The US-Japan trade chain adds ideas that do not exist, so the trade outcomes do nothing. **Fixed:** Use defined ideas for Japanese export restraints and the US trade agreement in both outcomes, preserving the negotiated difference in union approval.  
  Fix: `Define these ideas or replace them with existing ones.`
- [x] `events/USA_1980s_General_Events.txt:444` (other) Nuclear_Freeze.0 adds the idea Nuclear_Freeze, and Nuclear_Freeze.11 removes it, but the idea is never defined, so both effects do nothing. **Fixed:** Define and localize the existing freeze story’s national spirit using the mod’s production-ban pattern for both nuclear stockpiles.  
  Fix: `Define the Nuclear_Freeze idea.`
- [x] `events/USA_1980s_General_Events.txt:1028` (other) USA_MOBUTU.1 sets moving_toward_state_influence_with_partial_media_freedom and never clears it, so later media swaps can resolve to the wrong policy. **Fixed:** Clear the media direction flag after the first Mobutu policy switch.  
  Fix: `Add clr_country_flag = moving_toward_state_influence_with_partial_media_freedom after swap_media_ideas.`
- [x] `events/USA_1980s_General_Events.txt:1060` (other) Mobutu84.1 sets policy-direction flags for the swap_*_ideas effects but never clears them, unlike every other use; the stale flags will hijack later policy swaps. **Fixed:** Clear all three policy direction flags after the other Mobutu path applies the proposed worker, minority and media policies.  
  Fix: `Add the three matching clr_country_flag lines after the swaps.`

## events/USA_1980s_General_Political.txt

- [x] `events/USA_1980s_General_Political.txt:968` (copy-paste) The Savings & Loan collapse option records its timed-idea tracking variables under Savings_and_Loan_Bailout instead of Savings_and_Loan_Collapse. **Fixed:** Write the expiry metadata to the marker for the collapse spirit that the option actually grants.  
  Fix: `Use @token:Savings_and_Loan_Collapse in both set_variable lines (968-969).`
- [x] `events/USA_1980s_General_Political.txt:1229` (copy-paste) In every AEFTA invitation event, the reject option also increases USA.AEFTA_Support_International, so a rejection counts as support. **Fixed:** Count only acceptance toward AEFTA’s international support total in all six invitations.  
  Fix: `Remove the add_to_variable line from each AEFTA .b option.`

## events/USA_60s_Extra.txt

- [x] `events/USA_60s_Extra.txt:160` (dead-end) SOVUSA.1 option b sends KPA the event SOVUSA.6, which is not defined. **Fixed:** Remove the conditional call to the undefined North Korean response while leaving the Soviet follow-up and existing war path in place.  
  Fix: `Define SOVUSA.6 or remove the call.`

## events/USA_South_China_Sea.txt

- [x] `events/USA_South_China_Sea.txt:59` (cancel-out) USA_Spratley.3 grants the USA military access and then sets docking rights to inactive, which revokes them instead of granting them. **Fixed:** Grant US docking rights alongside military access on acceptance.  
  Fix: `active = yes`

## events/USA_watergate_nixon.txt

- [x] `events/USA_watergate_nixon.txt:156` (typo) Watergate events use the ideology 'social_liberalism', which does not exist; the defined ideology is case-sensitive 'Social_Liberalism', so these popularity changes do nothing. **Fixed:** Use the defined Social Liberalism ideology group for all three affected Watergate popularity changes.  
  Fix: `ideology = Social_Liberalism`

## events/Uganda.txt

- [x] `events/Uganda.txt:1009` (copy-paste) ZAM block (a TZN supporter) spawns two divisions owned by UGA in a Zambian state, arming the enemy side. **Fixed:** Build the template and give both new divisions to Zambia, which supports Tanzania in this branch.  
  Fix: `Inside ZAM's random_owned_state use ZAM = { ...template... } and owner = ZAM (or delete the create_unit lines).`

## events/VIE_Events.txt

- [x] `events/VIE_Events.txt:1491` (dead-end) BaoDai.4 is fire_only_once but is sent to both VIE (1186, 3-5 days) and VIN (1187, 5 days), so only the first recipient ever gets it; if VIN fires first on day 5, VIE loses the Looming Diem / mission setup. **Fixed:** Allow both the South and North Vietnamese event deliveries so South Vietnam can set up the intended Diem mission.  
  Fix: `Remove fire_only_once = yes from BaoDai.4 (or split the VIN copy into its own event id).`
- [x] `events/VIE_Events.txt:5505` (dead-end) Initial_CuongDe.2 is fire_only_once but sent via every_country to both USA and FRA, so only one of them receives it. **Fixed:** Let both the United States and France receive the diplomatic notification.  
  Fix: `Remove fire_only_once = yes from Initial_CuongDe.2.`
- [x] `events/VIE_Events.txt:5543` (dead-end) Initial_CuongDe.4 is fire_only_once but fired to VIE (day 8) and VIN (day 9); the VIN copy never fires. **Fixed:** Allow delivery to South and North Vietnam while retaining the South-only focus completion.  
  Fix: `Remove fire_only_once = yes from Initial_CuongDe.4.`
- [x] `events/VIE_Events.txt:6188` (other) CuongDe.15 always grants both the US package (500 inf, 50 motorized) and the Japanese package (2000 inf) regardless of which country accepted in CuongDe.3.b. **Fixed:** Use the accepting country in FROM to grant its matching equipment shipment, and let both distinct donors notify South Vietnam.  
  Fix: `In CuongDe.3.b, set a flag on VIE (e.g. CuongDe_Donor_USA / _JAP) and wrap each add_equipment_to_stockpile in CuongDe.15 in an if on that flag (or use FROM = { original_tag = USA }).`
- [x] `events/VIE_Events.txt:8652` (dead-end) Brevert_Lines.6 (border war cancelled) is fire_only_once but is the on_cancel for both attacker (VIE) and defender (CAM); the second side never gets it. **Fixed:** Allow both participants to receive their own border-war cancellation result.  
  Fix: `Remove fire_only_once = yes from Brevert_Lines.6.`

## events/VIN_Events.txt

- [x] `events/VIN_Events.txt:704` (copy-paste) Nung_Independence.1 second option (Linh Quang Vien presidency) reuses the first option's name key, so both choices display identical text. **Fixed:** Give each presidential choice its own localized label so players can distinguish Vòng A Sáng from Linh Quang Viên.  
  Fix: `Change line 704 to `name = Nung_Independence.1.b` and add the loc key.`

## events/WGR_Events.txt

- [x] `events/WGR_Events.txt:1192` (always-false) Adenauer49.110 covers only 6 of the 8 flag combinations from 107/108/109, so two player choice paths leave no valid option. **Fixed:** Cover both previously omitted amnesty combinations using the existing amnesty outcome matching each scope of offenses.  
  Fix: `Add two options (or a fallback option) for the missing combinations.`
- [x] `events/WGR_Events.txt:4609` (other) Several fire_only_once events are sent to more than one country, so only the first recipient ever gets them. **Fixed:** Allow the five shared messages to reach all intended countries and guard the common Reimann popularity effect so it applies only once.  
  Fix: `Remove fire_only_once = yes from these recipient events.`
- [x] `events/WGR_Events.txt:5717` (always-false) SchuDeath.4 has options only for Franke>Ollenhauer and Ollenhauer>Franke, so no option is valid when the influences are equal. **Fixed:** Give Ollenhauer, the historical successor, the tie while preserving both strictly leading outcomes.  
  Fix: `Change one of the triggers to >= (or add an equality option).`
- [x] `events/WGR_Events.txt:7990` (cancel-out) Reimann.10 calls WGR_Decrease_KPD_Approval and then WGR_Increase_KPD_Approval in the same option, so they cancel out. The tooltip only shows an increase. **Fixed:** Apply the KPD approval gain described by the event rather than cancelling it with an opposite effect.  
  Fix: `Remove the WGR_Decrease_KPD_Approval = yes line.`
- [x] `events/WGR_Events.txt:8191` (other) Reimann.171 annexes WGR into DDR before change_tag_from = WGR, so the WGR player is likely already annexed (game over) when the tag switch runs. **Fixed:** Move the West German player to East Germany before annexation.  
  Fix: `Move DDR = { change_tag_from = WGR } before the annex_country block.`
- [x] `events/WGR_Events.txt:9497` (scope) The Gehlen.33/Gehlen.38 ai_chance reads Nato_Trust in USA scope, but Nato_Trust is a WGR variable, so the modifier never applies. **Fixed:** Read West Germany’s NATO trust for both American AI reactions.  
  Fix: `Use check_variable = { WGR.Nato_Trust > 70 } (and > 60), or wrap it in WGR = { }.`
- [x] `events/WGR_Events.txt:9793` (copy-paste) Gehlen.40 (harsh demands accepted) sets the success flags but does not shorten the WGR_NATO_Bielefeld_Conference mission, unlike its siblings Gehlen.35/350/37. **Fixed:** Shorten the conference mission by the same 40 days as the other accepted agreements.  
  Fix: `Add the same add_days_mission_timeout block to Gehlen.40.a.`
- [x] `events/WGR_Events.txt:10909` (scope) News event Manstein.10 fires country_event Speidel.0 from its option, so every country that receives the news gets Speidel.0. Speidel.0 is fire_only_once, so whichever country fires it first receives the WGR junta leader and effects. **Fixed:** Allow everyone to acknowledge the news but start the junta follow-up only on West Germany’s response.  
  Fix: `Wrap it as WGR = { country_event = Speidel.0 } (or add trigger = { tag = WGR } to the option).`
- [x] `events/WGR_Events.txt:11110` (copy-paste) In both Speidel.6 options, the FRA block targets USA instead of WGR. **Fixed:** Give France’s reciprocal opinion modifier to West Germany under both diplomatic choices.  
  Fix: `Change target = USA to target = WGR in both FRA blocks.`

## events/WMD_NukeEvents.txt

- [x] `events/WMD_NukeEvents.txt:94` (scope) wmd_nuke.2/3/4 test owns_state = FROM.FROM ('the state nuked'), but they are fired by news_event from hidden country events wmd_nuke.1/.5, which have no state FROM. **Fixed:** Save the country targeted by the strike or raid in its event chain, then use it to select the recipient’s news response and populate the newspaper text.

## events/WarJustification.txt

- [x] `events/WarJustification.txt:527` (always-false) war_justification.20 requires the flag that only its own option sets, so it can never fire the first time. **Fixed:** Permit the generic warning until its own prior-event flag is set.  
  Fix: `trigger = { NOT = { has_country_flag = war_justification_last_event_generic } }`
- [x] `events/WarJustification.txt:836` (always-false) war_justification.301 offers options only for democratic/communism/fascism/neutrality, so countries on the mod's other ideology groups get no valid option. **Fixed:** Give countries with other ideology groups a localized response that applies the same basic political power and stability penalties.  
  Fix: `Add a fallback option with trigger NOT = { has_government = democratic has_government = communism has_government = fascism has_government = neutrality }.`

## events/Winter_Olympics.txt

- [x] `events/Winter_Olympics.txt:57` (always-false) winterolympics.3 requires flag wintergames60, which only its own immediate sets, so the news event never shows. **Fixed:** Allow the 1960 news before it sets its own event flag.  
  Fix: `Remove the trigger block.`
- [x] `events/Winter_Olympics.txt:293` (copy-paste) winterolympics.14 (2002 games) sets wintergames52 instead of wintergames02. **Fixed:** Set the 2002 Winter Olympics flag rather than overwriting the 1952 one.  
  Fix: `flag = wintergames02`

## events/Yugoslavia.txt

- [x] `events/Yugoslavia.txt:468` (other) Option a of yug.7 (Appoint Vice President) wraps create_country_leader in effect_tooltip, so no leader is created, unlike options b/c. **Fixed:** Create Lazar Koliševski as selected instead of only showing a preview.  
  Fix: `Remove the effect_tooltip wrapper.`
- [x] `events/Yugoslavia.txt:1198` (copy-paste) yug.33 subtracts from yug_bosnian_opinion but clamps yug_croatian_opinion. **Fixed:** Clamp Bosnian opinion after reducing it.  
  Fix: `var = yug_bosnian_opinion`
- [x] `events/Yugoslavia.txt:1429` (copy-paste) YUG_1950s.3 and YUG_1950s.4 add the 'drought' timed idea but write the idea-duration variables for DDR_idea_first_five_year_plan. **Fixed:** Track the actual drought spirit’s duration for both events.  
  Fix: `Use @token:drought in both set_variable lines (both events).`
- [x] `events/Yugoslavia.txt:1659` (typo) YUG_1950s.12 uses lowercase ideology keys that do not exist; the mod defines Social_Democratic and Liberal_Conservatism. **Fixed:** Use the registered Social Democratic and Liberal Conservative groups for the popularity effects.  
  Fix: `ideology = Social_Democratic / ideology = Liberal_Conservatism`
- [x] `events/Yugoslavia.txt:2533` (typo) YUG.65 checks has_idea YUG_croatian_spring_1, but the idea is YUG_idea_croatian_spring_1. The swap never runs, so the else branch adds stage 2 while stage 1 stays. **Fixed:** Detect the existing Croatian Spring spirit so it is swapped for stage two instead of duplicated.  
  Fix: `has_idea = YUG_idea_croatian_spring_1`

## events/_Decolonization.txt

- [x] `events/_Decolonization.txt:449` (scope) decolonization.3 calls set_autonomy on TOG from inside the TOG scope, so Togo tries to change its own autonomy and France never frees it. **Fixed:** Free Togo from the French event’s scope before applying Togo’s domestic setup.  
  Fix: `Move the set_autonomy block out of TOG = { } to the option level (ROOT = FRA).`
- [x] `events/_Decolonization.txt:2500` (scope) decolonization.43 gives state 1105 a core for PREV, which is the event country (ENG), not CMR. **Fixed:** Add the receiving Cameroonian core to the transferred state instead of a British core.  
  Fix: `add_core_of = CMR`

## events/_Decolonization_Debug.txt

- [x] `events/_Decolonization_Debug.txt:1096` (other) debug_decolon.22 has ZAM make BAR a protectorate while BAR is still ENG's subject, then ENG frees BAR afterwards. Barotseland ends up independent rather than under Zambia. **Fixed:** Release Barotseland from British rule first, then let the Zambian protectorate branch establish its new subject status.  
  Fix: `Move the ENG set_autonomy BAR free block (1096-1099) above the ZAM = { } block.`

## events/_Generic.txt

- [x] `events/_Generic.txt:33` (always-true) alaskawaii.1 option c is always shown, including to USA and SOV, because a country cannot be both tags at once. **Fixed:** Restrict the general reaction to countries other than the United States and Soviet Union.  
  Fix: `NOT = { OR = { tag = USA tag = SOV } }`
- [x] `events/_Generic.txt:934` (other) generic.5 (and generic.30 at line 1646) adds cores on ROOT's owned states after FROM has already annexed ROOT, so no state gets a core. **Fixed:** Apply cores and refresh the core-dependent raid cache while the joining country still owns the states in both annexation events.  
  Fix: `Run the ROOT every_owned_state add_core_of block before the FROM annex_country block (same in generic.30).`
- [x] `events/_Generic.txt:1314` (copy-paste) generic.14: the first communism stability penalty is missing the NOT has_government = communism check that every sibling block has, so communist countries are penalised too. **Fixed:** Exclude communist governments from the first communism-related attaché penalty, as the stronger responses already do.  
  Fix: `Add NOT = { has_government = communism } after line 1314.`
- [x] `events/_Generic.txt:1533` (scope) generic.19 'No' option sends the 'country said no' notification (generic.21) to ROOT, the country that refused, instead of the requester. **Fixed:** Deliver the refusal notification to the country that sent the original request.  
  Fix: `FROM = { country_event = { id = generic.21 hours = 6 } }`

## events/_NATO.txt

- [x] `events/_NATO.txt:58` (copy-paste) nato.9 'Disband NATO' sends ENG the hidden NATO.10 join event instead of nato.100 ('America Leaves NATO, sent to England'), so the US-leaves chain never runs. **Fixed:** Start the NATO disbanding chain with Britain’s America Leaves NATO event.  
  Fix: `ENG = { country_event = { id = nato.100 hours = 2 } }`

## events/_SOV_WW3.txt

- [x] `events/_SOV_WW3.txt:358` (copy-paste) SOVw_Third_World_War.11 gives SOV an opinion modifier towards itself. **Fixed:** Apply the reciprocal Soviet opinion boost to the Dutch-based Benelux government.  
  Fix: `target = HOL`

## events/_WarsawPact.txt

- [x] `events/_WarsawPact.txt:44` (copy-paste) swf.9 adds GER to the Warsaw Pact, but in this 1950+ mod East Germany is DDR (GER, WGR and DDR are separate tags in the UN list). **Fixed:** Invite East Germany’s DDR tag into the Warsaw Pact.  
  Fix: `add_to_faction = DDR`

## events/aplwun.txt

- [x] `events/aplwun.txt:70` (other) aplwun.8 fires itself again after 1 day, so once started it repeats every day forever. **Fixed:** Remove the recurring overnight self-call from the news event.  
  Fix: `Remove the self-fire, or add fire_only_once = yes.`
- [x] `events/aplwun.txt:910` (copy-paste) aplwun.2 option b makes VIN declare war on itself. **Fixed:** Direct the North Vietnamese war at South Vietnam if the United States declines to intervene.

## events/build_building.txt

- [x] `events/build_building.txt:39` (copy-paste) build_building.10 builds a civilian factory in the scoped state and another in event_target:target. Its siblings build only in event_target:target. **Fixed:** Build the industrial complex only in the supplied event target, matching the other construction events.  
  Fix: `Delete the bare add_building_construction block (lines 39-43).`

## events/chile.txt

- [x] `events/chile.txt:17` (typo) The chl events use the ideology key 'social_liberalism', but the ideology is defined as 'Social_Liberalism', so that share is likely ignored and popularities do not add up as intended. **Fixed:** Use the registered Social Liberalism ideology group in all Chilean popularity distributions in this file.  
  Fix: `Rename to Social_Liberalism.`
- [x] `events/chile.txt:116` (other) chl.3 and chl.4 create leaders whose expire date is a month before the event's own date, so they are already expired when created. **Fixed:** Remove already-past expiration dates so the two scripted election winners remain eligible until replaced by their later events.  
  Fix: `Remove the expire lines or set them to the end of term (1970 / 1973).`

## events/grenada.txt

- [x] `events/grenada.txt:84` (copy-paste) grenada.3 (the 1983 crisis) fires news grenada.2, the fire_only_once Bishop-revolution news already fired by grenada.1, so no news appears for the crisis. **Fixed:** Report General Austin’s takeover with a separate 1983 news event and use his existing portrait for the new leader.

## events/prc.txt

- [x] `events/prc.txt:98` (other) prc.3 'give the states to North Korea' wraps the transfers in effect_tooltip, so no state is actually transferred. prc.2 does the South Korea transfer for real. **Fixed:** Actually transfer the five Korean states to North Korea when the transfer option is selected.  
  Fix: `Remove the effect_tooltip wrapper.`
- [x] `events/prc.txt:488` (always-false) prc.20 has trigger = { always = no }, so the leader-succession event can never fire and its three leader options are dead. **Refuted:** The explicit always=no guard disables an obsolete, unreferenced 1958 leadership event. The active 1950s PRC rework already manages the succession choices.
- [x] `events/prc.txt:957` (var-unset) The Lin Biao events change 'Linbiao_influence' but copy 'LinBiao_influence' (different capitalisation) into cpc_bar_e, so the bar likely reads an unset variable. **Fixed:** Read the same case-sensitive Lin Biao influence variable in every event and focus update of the interface bar.  
  Fix: `set_variable = { cpc_bar_e = Linbiao_influence } everywhere.`
- [x] `events/prc.txt:1191` (copy-paste) prc.216 ('Mao criticises Lin Biao') shows a 'Lin Biao loses influence' tooltip but adds +4 influence. Its sibling prc.215 (Lin Biao wins) also adds +4. **Fixed:** Reduce Lin Biao’s influence as the criticism tooltip describes, then refresh the visible value.  
  Fix: `add_to_variable = { Linbiao_influence = -4 }`

## events/researchboost.txt

- [x] `events/researchboost.txt:97` (copy-paste) researchboost.3 (the air boost) gives a land doctrine cost reduction. The naval event's matching entry gives naval_doctrine. **Fixed:** Award the air doctrine discount in the air research event and use the matching bonus name.  
  Fix: `category = air_doctrine`

## events/saf.txt

- [x] `events/saf.txt:1011` (copy-paste) Venda bantustan event saf_skeleton.12 releases Ciskei (CSK) instead of Venda (VND). **Fixed:** Release Venda after adding its core, instead of releasing Ciskei.  
  Fix: `release_puppet = VND`

## events/shanghai_communique.txt

- [x] `events/shanghai_communique.txt:274` (always-false) Option a trigger ANDs three different has_government checks, so it can never be true. This affects Shanghai_Communique.13 and .14 (line 309). **Fixed:** Allow communist, Maoist, and Trotskyist recipients to choose their response in both communiqués.  
  Fix: `wrap the three checks in OR = { } at lines 274 and 309`

## events/south_africa.txt

- [x] `events/south_africa.txt:338` (typo) cw_saf.2 clears saf_malan, but the flag actually set by cw_saf.1 is malan. **Fixed:** Clear Malan’s actual leadership flag when Strijdom succeeds him.  
  Fix: `clr_country_flag = malan`
- [x] `events/south_africa.txt:426` (always-false) saf_news.2 trigger requires the flag that only its own option sets, while the caller fires it only when that flag is absent, so the event never shows. **Fixed:** Permit the Winds of Change story until the recipient has acknowledged it.  
  Fix: `trigger = { NOT = { has_country_flag = saf_news_2 } } (matching siblings saf_news.1/3/4...)`

## events/zimbabwe.txt

- [x] `events/zimbabwe.txt:297` (typo) rho.103 ai_chance modifiers have an OR of game-rule checks but no factor, so the game rules never zero out the option. This affects both options (also line 318). **Fixed:** Honor forced election winners, and restore the existing United Rhodesia Party option so its still-selectable rule does not disable every result.  
  Fix: `add factor = 0 inside both modifiers (lines 296-307 and 317-328)`
