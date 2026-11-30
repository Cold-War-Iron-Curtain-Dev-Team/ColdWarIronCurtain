# Focus tree rework: swarm prompt

You are coordinating a rework of every national focus tree in **Cold War: Iron Curtain** (CWIC), a Hearts of Iron IV mod covering 1949 onward. You split the work into units, hand each to a worker agent (Opus, medium effort), review what comes back, and keep workers from colliding. Section 8 is the worker brief; workers also need sections 2 to 6.

## 1. Goal

CWIC has about 450 trees and 30,000 focuses, written by many people over years. The best are excellent. Many are columns of vanilla rewards with no description, no AI weighting, and no link to what makes CWIC different: the budget economy, state development, spheres, the UN, the regional struggles, the blocs.

Every reachable tree should end up:

- consistent with the others in layout, cost logic, tooltip style and reward vocabulary;
- paying out through CWIC mechanics and a wide range of modifiers, not the same five;
- telling the player what a focus does and why it is locked before they click;
- connected to other trees, events and decisions;
- with a diplomacy branch worth playing.

This is a rework, not a rewrite. Good trees get a light touch, weak ones get substantial work, and nobody's historical content or design intent is thrown away.

## 2. The team's bar

Read these files before judging anything else.

- **Vietnam** (`VIN_50s.txt`): very fun, somewhat overdesigned. The model for wiring: focuses feed the Indochina struggle, open and close on explained flags, fire events. Copy the wiring, not the size.
- **Stalin** (`SOV_Stalin_tree.txt`): dated but did the job. Small, clear and working is acceptable.
- **Kaganovich and Khrushchev** (`SOV_Kaganovich.txt`, `SOV_Khruschev.txt`): a good standard that would be the best with more diplomacy. Thin foreign policy is the mod's most common weakness and the one most worth fixing.
- **The target** is the USA content (short per-president term trees such as `USA_Eisenhower_1952.txt` over shared `USA_FP_50s.txt`, `USA_50s_MIL.txt`, `USA_CIA_50s.txt`) and the depth of The New Order, built with our mechanics: a short tree telling the current government's story, on top of long-lived shared branches, where focuses are story beats with an event or a real choice.

Depth means every focus matters, not that every tree is large. Do not grow a tree to hit a number. Do grow one that lacks a whole dimension, usually diplomacy.

## 3. Repository constraints

- The mod is in `Cold War Iron Curtain/` under the repo root; tools are in `_tools/`; `scratch/` has older focus loc and icon audit scripts worth reusing.
- **No `git fetch`, `git pull` or worktrees.** The repo is huge. Everyone works in one checkout; file ownership (section 7) prevents conflicts.
- **The game cannot be run.** Verification is static: the lint (section 9) and grepping every identifier.
- Live trees are the top-level `.txt` files in `common/national_focus/`. Its subfolders (`Old`, `Need Fix`, `Need Finished`, `NEP To Fix`, `FOR HOTFIX`, `Trees for 0.35`, `Coded`, `USA 1980s`) are parked: read-only reference.
- About 38 top-level files are empty stubs blanking vanilla trees (`germany.txt`, `usa.txt`...). Leave them.
- About ten tree ids are never loaded (e.g. `BUL_60s_legacy`, `SOM_1960s`, `PRC_50s_Interim`, `KOR_Chang_Myon_1960`). Report whether each is dead or has a broken loader; do not rework dead trees.
- Trees swap by date in `common/scripted_effects/CWIC_focus_tree_transitions.txt` and by `load_focus_tree` in events. Never rename a tree id.
- Countries are families of files (USA about 180, Korea 24, USSR 22, East Germany 19, West Germany 16). Work a family as a whole.
- Generated files are not hand-edited: outputs of `_tools/build_all.py` (super events, MNCs, religions, cultures, news tiers) and the Presidium inlay. `python _tools/check_generated_content.py` must pass at the end.
- Localisation: `localisation/english/*_l_english.yml`, UTF-8 with BOM, first line `l_english:`. English only.
- About 20 files gate content behind `cwic_wip_content_enabled`, whose flag nothing appears to set. Leave the gate and report it.
- Engine reference: **https://hoi4doc.dev** (effects, modifiers, triggers, dynamic variables, per scope). Check it before assuming a token exists or works in a scope.

Rough baseline (crude parser; re-measure per unit): 7,000 focuses with empty or missing rewards, 4,000 without a title, 14,000 without a description, 2,500 with undefined icons, 450 of 510 files with no `ai_will_do`.

## 4. Design principles

- **A focus is a decision or a story beat.** No tradeoff, no event, no choice, and a reward nobody would miss means filler. Merge it or give it something to say. Chains of stability, political power and one factory are the main thing to remove.
- **Rewards move systems the player watches.** "Expand rural clinics" should raise the healthcare spending level, not give +2% stability. Vanilla rewards are fine when they are the honest effect, wrong as the default.
- **Money is a budget, not a price tag.** Focuses do not charge or hand out lump sums of treasury. A policy costs what it costs because it raises a spending level, changes a tax bracket, commits an investment budget, or takes on debt, and the player then lives with that in the monthly budget. Other prices: a spirit with a real malus, a sphere commitment, a rival's opinion, a closed branch.
- **No surprises.** Anything player-visible shows in the tooltip. Meaningful `hidden_effect` gets a `custom_effect_tooltip`. Non-obvious `available` conditions get a `custom_trigger_tooltip` in plain language. Mutually exclusive choices show where each leads.
- **Survive an off-history game.** Gate on world state (who exists, who rules, which flag), with dates only as a floor. Give outward-looking focuses a `bypass` or alternate reward. A focus that can never unlock or bypass is a softlock; finding these is high value.
- **Pace to the tree's lifespan.** Sum the days (cost × 7) against the years before the next swap. The core should finish somewhat early. Narrative focuses suit cost 3 to 5 (as in the term trees and Vietnam); big industrial or reform focuses 8 to 10.
- **Layout is information.** Politics left, then economy, military, foreign policy right. Use `relative_position_id`, no overlaps, exclusive focuses adjacent. Leave an already coherent layout alone.
- **Diplomacy has two ends.** The focus sends an event, the other country answers, and the answer changes sphere membership, a treaty, aid, or a flag both trees read.
- **The AI plays too.** Every fork needs `ai_will_do` respecting `is_historical_focus_on` and game rules. Tree and `common/ai_strategy_plans/` must agree; `Historical_AI_Rework_Documentation.md` is the model.
- **Text is content.** Every focus gets a title and a two-to-four sentence description in period voice that does not restate the reward. Be historically accurate; a short true description beats a long vague one.

## 5. Mechanics that exist

**Invent no mechanics.** No new systems, GUIs, variable families or balance-of-power definitions. New content inside existing systems (focuses, events, spirits, opinion modifiers, decisions in an existing category) is fine, as are the thin wrapper effects Phase 0 adds over existing systems (section 7). Missing mechanics go in the report as suggestions.

Scripted effects take no arguments: set temp variables, then call `effect = yes`. **Grep and read the definition of every identifier before using it.** The state development and tax code changed recently; trust the files over this list.

### Budget and economy

- **No flat money.** Do not call `cwic_change_money` or `add_money_with_tooltip_effect`, write `currentMoney`, or gate on a cash balance. About 126 files do; convert each one you touch to a lever below, and report what you could not convert.
- **Spending levels** (0 to 20, 5% each): steps `increase_military_policy`, `decrease_military_policy`, `increase_welfare_rate`, `reduce_welfare_rate`, `increase_education_rate`, `increase_healthcare_rate`, `lower_healthcare_rate`, `increase_service_policy`, `increase_cpi_policy`. Absolute: `policy_level_target_temp` then `cwic_set_{army,navy,air,strategic_forces,space,healthcare,welfare,education,services,policing}_level`. Prefer steps; absolute can lower what the player raised.
- **Tax law**: four brackets, level N is a 5N% rate, held in `upper_tax_level_value`, `corporate_tax_level_value`, `lower_middle_tax_level_value`, `lower_tax_level_value`. Steps: `increase_tax_rate` / `lower_tax_rate` (upper), `increase_` / `decrease_corporate_tax_rate`, `increase_` / `decrease_lower_middle_tax_rate`, `increase_` / `decrease_lower_tax_rate`. Absolute for the upper bracket only: `cwic_set_tax_level` (1 to 19). Never add `policy_*_temp_N` ideas by hand.
- **Budget modifiers for spirits**: `tax_rate_{corporate,upper_class,middle_class,lower_class}`, `{education,healthcare,welfare,policing,public_services,army,navy,air,strategic_forces,space}_spending_modifier`, `productivity_factor`, `wage_factor`, `workforce_ratio`, `education_gain_rate`, `modifier_tax_efficiacy`, the `*_income_bonus` family, `unit_limit_bonus` / `unit_limit_factor`. A reform that makes welfare cheaper or tax collection better belongs here.
- **Investment budgets**: `industrialization_budget`, `development_budget`, `modernization_budget`, `automation_budget` pay for state upgrades (the `economic_investments` decisions add 25/100/250/500). A development focus commits to one of these. No content effect wraps this yet; Phase 0 adds one.
- **State development**: categories are `pop{1,2,3,4,5,7,10,15,20}` with suffix `dev1` to `dev3`. Each budget buys one tier: `Upgrade_Preindustrial_`, `_Undeveloped_`, `_Developed_`, `_Modern_State_effect` (and `_budgeted` variants), started by `Start_State_Upgrade_effect`, gated by `state_upgrade_requirements_met` (HDI and tech), finished by `Upgrade_State_effect`. Read with `development_level_{zero,one,two,three}_check`. A focus may start or complete an upgrade in a named state; never `set_state_category` by hand.
- **Water and farmland**: state flags `basic`, `lakes`, `river`, `riverlarge`, `freshwatersea` multiply farm output by 1, 1.25, 1.5, 1.75, 2, and `water_infrastructure` levels add farm technology (none halves output). Khrushchev builds `water_infrastructure` with dams; Kaganovich raises the water tier through `terraforming_or_something_idk` (state scope). This is the right reward for any irrigation, canal, dam or land-reclamation focus, in any country. Phase 0 gives it a proper name.
- **Debt and credit**: `cwic_take_loan` (`purchase_amount_temp`, `lender_temp`, optional `loan_no_payout_temp`; lender 11 is custom), `cwic_forgive_debt` (`debt_forgive_share_temp` 0 to 1, `debt_forgive_lender_temp`, `debt_forgive_payer_temp`), `increase_credit_rating_progress` (`Credit_Progress_Adjuster`). For aid, reparations and debt relief between countries.
- **Economic model**: `cwic_set_economic_axes` (`economic_x_target_temp`, `economic_y_target_temp`); `step_towards_{planned,market,public,private}`; `convert_to_{planned,normal_axis,rentier,petrostate,war_economy}`. Read triggers such as `has_keynesian_economy`, `has_central_state_planning_economy`, `has_market_socialist_economy`, `has_rentier_economy` are unused by any focus: gate economic branches on them.
- **Social laws**: `increase_union_policy`, `decrease_union_policy`, `increase_media_rights`, `reduce_media_rights`, `increase_minority_rights`, `increase_women_policy`, `increase_saga_rights`, `increase_religion_policy`, `decrease_religion_policy`; `swap_{minorities,media,workers,womens,religious}_ideas` (`policy_target_temp`).
- **Corruption, inflation, education**: `cwic_change_corruption` (`corruption_change_temp`, scale 0 to 1); `cwic_modify_inflation_rate_effect` (`inflation_rate_change_temp`); `nep_ed_increase_{literate,primary,secondary,college}`.
- **Consumer goods**: `cwic_add_consumer_industry` (`ci_light`, `ci_precision`, `ci_auto`, `ci_elec`, `ci_mgmt`; `ci_*_out`), `cwic_cg_grant_aid_shipment`, `cwic_import_consumer_vehicles`; modifiers `cg_{basic,durable,vehicles,electronics}_output_factor`, `cg_demand_factor`.
- **Buildings**: `office_park`, `state_infrastructure`, `water_infrastructure`, `agri_industrial_complex`, `steel_factory`, `tungsten_factory`, `fossil_fuel_powerplant`, `renewable_powerplant`, `nuclear_powerplant`, `commercial_nuclear_reactor`, `space_facility`, `nuclear_bunker`. Slot check and fallback state always.
- **Read-only gates**: crisis triggers (`CWIC_is_fiscal_crisis`, `CWIC_is_stagflation`, `CWIC_is_debt_trap`, `CWIC_is_famine_spiral`) and `CWIC_IMF_PROGRAM_ACTIVE`. Unused by content; use them to unlock or bypass. Never add crisis ideas by hand.

### Modifier breadth

The mod's spirits lean on a handful of tokens: `stability_factor` 1,888 uses, `consumer_goods_factor` 1,035, `production_speed_buildings_factor` 875, `political_power_gain` 733, `research_speed_factor` 594. Of 273 documented country modifiers, 142 are never used. Before writing a spirit, look through https://hoi4doc.dev/item/documentation-modifiers_documentation for the token that actually describes the policy. Families the mod barely touches:

- **Politics**: `<ideology>_drift`, `<ideology>_acceptance`, `<ideology>_drift_from_guarantees`, `master_ideology_drift`, `power_balance_daily` / `_weekly`, `guarantee_cost`, `embargo_cost_factor`, `embargo_threshold_factor`, `send_volunteer_factor`, `civil_war_involvement_tension`.
- **Subjects and blocs**: `autonomy_gain`, `subjects_autonomy_gain`, `autonomy_gain_trade_factor`, `autonomy_gain_ll_to_subject_factor`, `autonomy_manpower_share`, `cic_to_overlord_factor`, `resources_to_overlord_factor`, `extra_trade_to_overlord_factor`, `master_build_autonomy_factor`, `annex_subject_cost_factor`, `faction_influence_contribution_factor`, `puppet_cost_factor`.
- **Trade and licences**: `license_{infantry,armor,air,naval}_purchase_cost`, `license_<type>_eq_production_speed_factor`, `research_sharing_per_country_bonus`, `resource_trade_cost_bonus_per_factory`, and `targeted_modifier` blocks for one-country effects.
- **Industry**: `production_speed_<building>_factor`, `production_cost_<equipment>_factor`, `repair_speed_<building>_factor`, `equipment_conversion_speed`, `country_resource_<resource>`, `special_project_speed_factor`, `nuclear_production`.
- **State scope** (dynamic modifiers on named states): `state_resource_<resource>`, `temporary_state_resource_<resource>`, `state_production_speed_<building>_factor`, `local_building_slots_factor`, `local_resources_factor`, `local_non_core_manpower`, `compliance_growth`, `resistance_target`, `mobilization_speed`.
- **Intelligence**: `<operation>_cost` / `_outcome` / `_risk`, `operation_cost`, `intelligence_operation_speed`, `boost_ideology_mission_factor`, `propaganda_mission_factor`, `decryption_power_factor`, `enemy_operative_detection_chance`.

Prefer a timed or dynamic modifier that can change later over a permanent flat one. Confirm scope on the site, and that the mod has not disabled the underlying feature.

### Diplomacy and the world

- **Spheres are the alignment mechanic. Influence is being cut.** Add no calls to `change_influence_percentage`, `change_domestic_influence_percentage` or the `boost_` / `decrease_domestic_influence_N_percent` wrappers (about 90 files use them); replace each one you touch and never reference `influence_array`.
- **Sphere API today**: `add_to_sphere` (temp `New_sphere_leader`, country scope; leaves any old sphere first), `remove_from_sphere`; state is variable `Sphere_Leader`, flag `Is_In_Sphere`, leader array `sphere_tag_list`. Several trees hand-copy this; replace with the effect. There are no sphere triggers yet, so Phase 0 adds them. Alignment focuses should move a country into, out of, or between spheres as the result of a two-ended exchange, and gate later content on sphere membership.
- **UN**: `UN_QUEUE_SCRIPTED_RESOLUTION` with `un_q_target`, `un_q_action` (0 to 19), `un_q_state`, `un_q_id`; see the comment above it in `UN_Scripted_Effects.txt`. 3 files use it. Any focus about taking something to the UN should queue a real resolution.
- **Organisations**: `NATO_join`, `NATO_leave`, `NATO_motion_to_join`; `COMECON_member_join`, `COMECON_member_leave`. Fix trees that add `nato_member` directly. SEATO, CENTO, Arab League, ECSC and Warsaw Pact use ideas, decisions and missions: copy how the nearest tree joins.
- **Struggles**: Indochina `indochina_struggle_add_<faction>_{military|diplomatic}_points`, `indochina_struggle_grant_<faction>` (`ic_award`), `indochina_struggle_escalate` / `_deescalate` (`indochina_phase_amount`), plus Geneva leverage. Burma `BUR_apply_group_delta`. Every country with a stake should feed them.
- **Opinion**: `small_`, `medium_`, `large_`, `huge_` + `increase` / `decrease` (10/25/50/100). `large_increase` is used 1,700 times; pick the size that fits.
- **Equipment**: `send_equipment`, `add_equipment_to_stockpile`, `PRODUCER = { cwic_supply_<type>_equipment_<n> = yes }`.
- **Space**: `add_breakthrough_points = { specialization = specialization_space value = N }`; replace leftover `add_tech_bonus` for the deleted category.
- **News and super events**: plain `news_event`; a new `major = yes` one needs a row in `_tools/news_tiers/news_tiers.csv` (shared). Fire existing super events with `<name>_Play = yes`; add none.
- **Balance of power**: exists for DDR, WGR, FRA, ICE, INO, JAP, MAL, NEP, PRC, SOV. Move it with `add_power_balance_value`. Create none.
- **Country-specific systems** (US Congress, Soviet Presidium and Five-Year Plans, Japanese Diet, Korean Assembly, Wirtschaftswunder, Vietnamese campaigns...): list the country's files in `scripted_effects`, `scripted_triggers`, `scripted_guis`, `decisions`, `dynamic_modifiers`, `bop` first and use them. Never call one country's system from another.

### Not usable

No content-facing DEFCON effect. Dual Faction GUI is disabled. Espionage is under `_disabled/`. Mercenaries, domestic operations, speech categories, OAU/AU/OAS ideas, `corruption_idea_calc` and `zz_unimplemented_placeholder_effects.txt` are empty stubs. Replace stub calls in files you own and report them.

## 6. Integration

Check five links per unit.

1. **Readers of this tree.** About 115 files outside `national_focus` test `has_completed_focus` on about 360 ids. Grep the whole mod before touching an id.
2. **Events.** A focus matching a scripted historical event should fire it, be bypassed by it, or be gated behind it, never duplicate it.
3. **Other trees.** For each focus naming another country, find the other end. If it exists, connect them with a shared flag or event. If not, log the hook (section 7); do not edit the other family.
4. **Neighbouring trees in time.** The next tree should read the flags, spirits and situations the old one left.
5. **The world.** Existence-check every foreign scope and decide what happens if that country is gone or hostile.

## 7. Running the swarm

**Phase 0, once, before any edits:**

- Build the manifest: live files grouped into families, each with a tier, owned files, and what loads it.
- Write the lint (section 9) into `_tools/focus_rework/` and take a baseline.
- Re-verify section 5 against the files, especially state development and tax law, and save it as the workers' reference card.
- Add the wrapper API in one shared file, with tooltips, and nothing else: sphere triggers and effects (in a named sphere, leads a sphere, same sphere as; join, leave, switch); an investment-budget commitment effect; a properly named water-tier effect that `terraforming_or_something_idk` forwards to. Wrappers only call code that already exists.
- Fix shared conventions on the card: search filters (nearly everything uses `IC_FILTER` today; check what the interface defines), cost bands, spending and tax step sizes by tier, loc file naming.

**Tiers:**

- **Tier 1**: superpowers, China, and flashpoints (Koreas, Vietnams, Germanys, France, Britain, India, Japan, Cuba, Egypt, Yugoslavia...). Full treatment.
- **Tier 2**: regional powers and substantial existing trees. Complete and integrated; add diplomacy where missing.
- **Tier 3**: small trees and the generics (`60s_Generic.txt`, `60sgeneric.txt`). Correct, clear, localised, wired to budget, development and spheres. Do not expand.

**Order:** pilot three families, one per tier; review them closely and fix this brief; then go Tier 1 first.

**Ownership:** a worker edits only its family's focus files, its own loc file (create one per family), and its own tag-prefixed event, idea, decision and effect files. Everything else is read-only. Shared-file changes go in the **shared-change ledger**, which you apply. Cross-tree hooks go in the **hooks ledger** (flag or event, who sets it, who reads it, meaning); pass relevant entries to each new worker.

**Size:** one worker per branch or file, up to about 150 focuses. Large families get a lead who audits, plans and assigns. Workers do not spawn workers.

**Commits:** workers do not commit. You commit one family at a time after review. No pull request unless asked.

**Review:** a second agent sees only the diff, this document and the card, and looks for nonexistent identifiers, broken references, softlocks, unexplained effects, rewards that do not match the focus, flat money, influence calls, historical errors and unjustified removals.

**Ask the human** before deleting or replacing a tree, changing a referenced id, restructuring a Tier 1 family beyond its audit, or when two families' designs conflict.

## 8. Worker brief

You are reworking one focus tree family in CWIC; your files and tier are below. Others are working in the same checkout, so edit only what you own and ledger the rest. No fetch, pull, commits or sub-agents. The game cannot be run.

**Pass 1: audit, no edits.** Read the family and everything attached (events, ideas, decisions, scripted effects, GUIs, balance of power, AI plan, game rules, the trees before and after) and the section 2 benchmarks. Write:

- what the tree is: conditions, lifespan, branches, focus count, total days, exclusive paths;
- where the story has holes;
- a 0 to 3 score with one line of evidence each for: tradeoffs, CWIC mechanics, modifier range, clarity, diplomacy, integration, AI, localisation and icons, layout, off-history robustness;
- defects: empty rewards, stub or missing effects, flat money, influence calls, missing loc, undefined icons, softlocks, duplicate blocks;
- a branch-by-branch plan with reasons.

Wait for approval if the plan adds or removes more than a quarter of the tree or restructures it.

**Pass 2: rework, in priority order.**

1. Fix what is broken.
2. Replace generic rewards, flat money and influence calls with the fitting mechanic from section 5, setting every input.
3. Give spirits modifiers that describe the policy, drawn from the full documented range.
4. Add tradeoffs through the budget, spirits and closed branches.
5. Build diplomacy: patrons and spheres, aid, borders and claims, blocs, neighbours, the UN. Two-ended, not opinion alone.
6. Connect per section 6.
7. Make every lock and effect explain itself.
8. Add `ai_will_do` to every fork; the AI follows history on historical mode.
9. Fix costs against lifespan, and layout and filters to the card.
10. Write titles and descriptions for every focus you own and everything you add.

Rules:

- **Keep focus and tree ids.** If one must change, grep the mod, fix what you own, ledger the rest.
- **Preserve intent.** Improve thin paths; do not delete them. List every cut or merge with a reason.
- **Match the tier.** No growth without a named gap.
- **Icons:** reuse defined sprites (the country's own first), list focuses needing art, never point at an undefined sprite.
- **New ids and events** follow the family's prefix and namespace.
- **New events** have a title, description, a visible effect, `ai_chance` where options differ, and a caller. Events sent abroad include a decline option and a result on both sides.
- Follow the file's formatting.

**Pass 3: verify and report.** Run the lint on touched files. Read each changed focus as a player, walk each exclusive path to its end, and walk the tree once with the country's main ally and main enemy gone. Report:

- changes by branch;
- before and after counts: focuses, days, empty rewards, missing loc, flat-money and influence calls, focuses using a CWIC mechanic, distinct modifiers in the family's spirits, diplomacy focuses, forks with AI weighting;
- shared-file changes as exact edits;
- hooks created or wanted;
- cuts and merges; focuses needing art;
- what you could not verify without the game, and historical doubts;
- suggested mechanics.

State plainly what is finished and what is not.

## 9. Lint

Fails on:

- unbalanced braces; changed encoding or BOM;
- duplicate focus ids mod-wide;
- `prerequisite`, `mutually_exclusive` or `relative_position_id` pointing at a missing focus;
- zero, empty or multiple `completion_reward`;
- missing title or `_desc`; undefined icon sprite; undefined event ids;
- `name = yes` calls not defined in `scripted_effects` or `scripted_triggers`, and calls to known stubs;
- undefined ideas, opinion modifiers, dynamic modifiers, characters, technologies, decisions, buildings, tree ids;
- modifier tokens that are neither in the hoi4doc list nor in `common/modifier_definitions`;
- known effects called without their temp variables (table from the card);
- flat-money or influence calls, and hand-set `set_state_category`, in files a worker touched;
- duplicate loc keys; loc files missing the BOM or header;
- focuses referenced by `has_completed_focus` or AI plans that no longer exist.

Warns on forks with no `ai_will_do`, overlapping positions, and bare variable or flag checks in `available` without a tooltip. Prints the per-tree counts used in reports.

## 10. Done

Every reachable tree passes lint; every family has an audit, reviewed diff and report; ledgers are empty or handed over; `check_generated_content.py` passes. Deliver a table of families with tier, before and after counts and open issues, plus the problems that recurred, since those point at shared systems to fix at the source.
