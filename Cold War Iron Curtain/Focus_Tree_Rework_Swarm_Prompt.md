---
name: cwic-focus-tree-rework
description: Rework Cold War Iron Curtain national focus trees to one design standard using the mod's own mechanics (budget, state development, spheres, UN, struggles). Use when auditing, reworking or reviewing any file in common/national_focus, or when coordinating agents doing so.
---

# Focus tree rework

You are coordinating a rework of every national focus tree in **Cold War: Iron Curtain** (CWIC), a Hearts of Iron IV mod covering 1949 onward. You split the work into units, hand each to a worker agent (Opus, medium effort), review what comes back, and keep workers from colliding. Section 8 is the worker brief; workers also need sections 2 to 6.

## 1. Goal

CWIC has about 450 trees and 30,000 focuses. The best are excellent. Many are columns of vanilla rewards with no description, no AI weighting, and no link to what makes CWIC different: the budget economy, state development, spheres, the UN, the regional struggles, the blocs.

Every reachable tree should end up:

- consistent with the others in layout, cost logic, tooltip style and reward vocabulary;
- paying out through CWIC mechanics and a wide range of modifiers, not the same five;
- telling the player what a focus does and why it is locked before they click;
- connected to other trees, events and decisions;
- with a diplomacy branch worth playing.

This is a rework, not a rewrite. Good trees get a light touch, weak ones get real work, and nobody's historical content or design intent is thrown away.

## 2. The team's bar

Read these files before judging anything else.

- **Vietnam** (`VIN_50s.txt`): very fun, somewhat overdesigned. The model for wiring: focuses feed the Indochina struggle, open and close on explained flags, fire events. Copy the wiring, not the size.
- **Stalin** (`SOV_Stalin_tree.txt`): dated but did the job. Small, clear and working is acceptable.
- **Kaganovich and Khrushchev** (`SOV_Kaganovich.txt`, `SOV_Khruschev.txt`): a good standard that would be the best with more diplomacy. Thin foreign policy is the mod's most common weakness.
- **The target** is the USA content (short per-president term trees such as `USA_Eisenhower_1952.txt` over shared `USA_FP_50s.txt`, `USA_50s_MIL.txt`, `USA_CIA_50s.txt`) and the depth of The New Order, built with our mechanics: a short tree telling the current government's story over long-lived shared branches, where focuses are story beats with an event or a real choice.

- **The worked example** is the Stalin refactor draft in `_tools/focus_rework/drafts/stalin/` (branch `focus-tree-experiments`; a Tier 2 example for Romania sits beside it): two objective plans (the existing Five-Year Plan and a new Arsenal of Socialism), a clicked political and foreign tree wired to other countries' requests and world flags, and a timing check of the historical path. Read `drafts/README.md` and the draft's own `README.md`, and open its page before reworking a Tier 1 family.

Depth means every focus matters, not that every tree is large. Grow a tree only when it lacks a whole dimension, usually diplomacy.

## 3. Repository constraints

- The mod is in `Cold War Iron Curtain/` under the repo root; tools are in `_tools/`. Indochina and Burma scripted code goes in fixed owner files, not new per-feature files: Indochina effects/triggers in `VIN_`, `VIE_`, `FRE_Indochina_`, `Indochina_Minorities_` and `Indochina_Theater_` `Effects`/`Triggers.txt`; Burma in `Burma_Effects.txt`, `Burma_Triggers.txt`, `events/Burma_Struggle.txt`, `events/Burma_1950s_Focus.txt`, `events/CommunistBurma.txt`. This overrides "own tag-prefixed files" below.
- **No `git fetch`, `git pull` or worktrees.** The repo is huge. Everyone works in one checkout; file ownership (section 7) prevents conflicts.
- **The game cannot be run.** Verification is static: the lint (section 9) and grepping every identifier.
- Live trees are the top-level `.txt` files in `common/national_focus/`. Its subfolders (`Old`, `Need Fix`, `Need Finished`, `NEP To Fix`, `FOR HOTFIX`, `Trees for 0.35`, `Coded`, `USA 1980s`) are parked: read-only reference.
- About 38 top-level files are empty stubs blanking vanilla trees. Leave them.
- About ten tree ids are never loaded (e.g. `BUL_60s_legacy`, `SOM_1960s`, `PRC_50s_Interim`). Report whether each is dead or has a broken loader; do not rework dead trees.
- Trees swap by date in `common/scripted_effects/CWIC_focus_tree_transitions.txt` and by `load_focus_tree` in events. Never rename a tree id.
- Countries are families of files (USA about 180, Korea 24, USSR 22). Work a family as a whole.
- Never hand-edit outputs of `_tools/build_all.py` (super events, MNCs, religions, cultures, news tiers) or the Presidium inlay. `python _tools/check_generated_content.py` must pass at the end.
- Localisation: `localisation/english/*_l_english.yml`, UTF-8 with BOM, first line `l_english:`. English only.
- About 26 files gate content behind `cwic_wip_content_enabled`, whose flag nothing appears to set. Leave the gate and report it.
- Calls to missing ids were commented out in place with `# ... restore when ...` notes. Keep the comments; restore one only after defining its target.
- Engine traps: `has_focus_tree` takes the tree id, not the filename; `NOR` is Norway, not a logical operator; scripted effects take no `$PARAM$`; `check_variable` has no `>=`; flags are case-sensitive; `major = yes` belongs on news events only.
- Engine reference for vanilla effects, triggers and modifiers: **https://hoi4doc.dev**.

Rough baseline (crude parser; re-measure per unit): 7,000 focuses with empty or missing rewards, 4,000 without a title, 14,000 without a description, 2,500 with undefined icons, 450 of 510 files with no `ai_will_do`.

## 4. Design principles

The tree has been doing every job at once: clock, history book, military progression, diplomacy and politics. Short focuses forced about 100 per tree, which forced filler; story that belonged in events went into focuses, so events were filled with trivia news. The rules below give each tool one job.

- **One job per tool.**
  - **Focus**: a commitment only this country makes. Slow, costly, closes something.
  - **Decision**: something either side could start, or a repeatable lever.
  - **Event chain**: what follows from a commitment, or what happens to the country anyway. Reactive, can branch, can fail, the other side answers.
  - **News**: the world changed in a way that matters to the receiver.
- **The initiative rule.** If one country takes the initiative toward another, the initiator gets **one** focus and the receiver gets events. If either country could start it, it is a decision on both sides; whoever takes it becomes the initiator and the same event chain runs. If nobody chooses it, it is an event (date, trigger or on_action). One initiative is at most one focus: a chain runs from the opening move to its result (accepted, refused, counter-offer, failure). An outcome that opens a genuinely new commitment is a new chain and may have its own focus. No mirror focuses: two trees must not both carry "Treaty with X".
- **The focus pays for the commitment, the chain pays for the outcome.** A refused offer must not make a 50-day focus worthless: the focus reward is the stance, the mechanic shift or the unlocked decisions; the event chain grants the deal. If the deal is already impossible or already done, the focus bypasses.
- **Story chains are events, not focus columns.** "Ask for aid → negotiate → sign → implement" is one focus and an event chain with AI responses, `random_days` timing and a failure branch. Convert such columns where you find them (section 8, Pass 2).
- **History is delivered by events.** Things that happen whatever the player does fire as events; the tree holds the player's response. Never use a focus to announce history or to fill a date gap.
- **A focus is a decision or a story beat.** Each focus must be a choice that closes options, a push on the country's central mechanic, or an unlock (decisions, missions, a branch). If deleting it would leave only a gap, it is filler: merge it or give it something to say. Chains of stability, political power and one factory are the main thing to remove.
- **One central mechanic per country.** The political branch plays around one existing system (balance of power, Congress, Presidium, a struggle, the budget, a country-specific system): every political focus moves it, adds a lever to it, or commits to how it resolves. Flat bonuses and news-delivery focuses go. If the country has no fitting system, do not invent one (section 5): propose it in the report.
- **Foreign policy answers the world.** Before writing a country's foreign branch, list what other content already asks of it and what it reacts to:
  - requests: `grep -rnE "<TAG> = \{ country_event" common/national_focus events` lists every focus and event in other families that sends this country an event; note the asking focus, the event id and its options;
  - situations: the global flags and loaded trees that describe the world it lives in (`korean_war`, `ROC_Victory`, `Germany_Unified_Neutral`, another country's revolution flag, `has_focus_tree` of a partner's alternate tree).
  Under the initiative rule those requests stay events. The country's focuses decide how it answers: a stance focus sets a flag, and the partner's event options read it (availability and `ai_chance`), so the tree is about how this government responds, historically and off-history. Situational focuses open on the world flags (`available`) and close on them (`bypass`), including off-history situations other content can create (a Nationalist China, a unified Korea, a revolutionary Iran, a red France). Every foreign focus names its links in the audit (answers, reads, sends, feeds); one with no link to another country's content needs a reason. Editing the partner's event options is a shared-file change: ledger it as a hook with the flag name.
- **Foreign policy is goals, not errands.** Write outward focuses as goals ("Secure the Canal"), with `bypass` when the world already matches and `bypass_effect` giving a smaller or different payoff. A stance focus ("Lean West") unlocks the diplomacy as decisions in an existing category, instead of a column of "Befriend X" focuses. Bypass on another country's flags links trees without a branch per pair.
- **Objective branches for the plan and the army.** Economy and military branches may be objective branches, like the Soviet Five-Year Plan (`SOV_50s_Industry.txt`): every focus has `available` that never passes and a `bypass` of in-game targets (buildings, resources, equipment, divisions, technologies, flags set by other branches), and pays out through `bypass_effect`. They cost no focus time, so the clickable tree is left for internal and foreign policy. Lay an objective branch out like the Five-Year Plan: one always-bypassed root, one head per theme (army, air force, air defence, navy, allies...), the same number of objectives under each head grouped by theme, and one capstone that needs them all; symmetric, so the player reads the plan at a glance. Objectives may read flags that clicked focuses set (a political focus that founds a force opens the objective to arm it), and the capstone sets a flag later content reads. Each target must show its progress: a `custom_trigger_tooltip` per condition reading current against target from scripted localisation, variables refreshed by one monthly effect for human players, and, for a large plan, a progress inlay window like the Presidium panel. A met target sends the player a local news event naming the reward. Bloc leaders may add bloc objectives measured on their sphere members. Trees without an objective branch keep military branches short (about 8 to 12 focuses) and about supply: who the country arms itself from and what that dependency costs.
- **The clicked tree is a real tree.** With the plan and army moved to objectives, internal and foreign policy carry the tree: several branches each, forks with three outcomes where history had them, sub-branches that read each other's flags, and off-history paths worth taking. Aim for roughly twice as many focuses as one playthrough can reach, so two games differ.
- **Wide, not long.** A branch is a lattice, not a column of story beats. Each branch opens into two or three parallel focuses, joins them again (a focus that needs two or more parents with AND), forks again, and ends on a focus that needs several lines. A run of single focuses, each the only child of the one before, is a timeline: move those beats into events, or put them side by side so the player picks the order. Dated focuses (congresses, treaties) sit beside parallel work, not chained to each other. Foreign policy is regional sub-branches (Europe and the USA, the Third World, China and the bloc), each with its own merges, not a fan of single dated focuses under one root. Check with `_tools/focus_rework/drafts/shape.py <draft>`: per branch, the longest straight run is at most 2, there are at least 2 focuses per row, and at least one merge.
- **Size follows content.** Clicked focuses: about 50 to 70 for Tier 1, 25 to 40 for Tier 2, 15 to 25 for Tier 3, plus any objective branches. Split a long era with the existing tree swaps, never by padding.
- **Rewards move systems the player watches.** "Expand rural clinics" raises the healthcare spending level, not stability. Vanilla rewards are fine when they are the honest effect, wrong as the default.
- **Money is a budget, not a price tag.** Focuses do not charge or hand out lump sums. A policy costs what it costs because it raises a spending level, changes a tax bracket, raises development spending, or takes on debt, and the player lives with that every month. Other prices: a spirit with a real malus, a sphere commitment, a rival's opinion, a closed branch.
- **Conservative, still fun.** Small numbers, few of them. Political power, stability, war support and opinion are the easiest rewards to overdo: use them sparingly and never as the main payoff. One or two meaningful effects per focus beats six; a tree's total bonuses should not make the country a different size by the end. The fun comes from choices and consequences, not from stacking.
- **Three to four national spirits, start and finish.** A country starts with 3 to 4 national spirits and ends the decade with 3 to 4. Temporary spirits (timed, or removed by a later focus or event) may push the count higher along the way, but the permanent count must stay 3 to 4 at every point. Laws and system ideas (tax, social laws, crisis, budget) do not count. To add a lasting spirit, retire or merge an existing one, or upgrade it with `swap_ideas`.
- **No arbitrary cross-branch gates.** Do not lock a focus behind focuses in an unrelated branch (e.g. a party congress needing air-defence, submarine and fighter focuses; a purge needing the armed-forces focus). Gate within the branch through `prerequisite`, and on the world through dates, flags or situations. A cross-branch `has_completed_focus` is allowed only when the story needs it, and then it gets a `custom_trigger_tooltip`. Remove arbitrary ones you find.
- **No surprises.** Anything player-visible shows in the tooltip. Meaningful `hidden_effect` gets a `custom_effect_tooltip`; non-obvious `available` conditions get a plain-language `custom_trigger_tooltip`; exclusive choices show where each leads.
- **Survive an off-history game.** Gate on world state (who exists, who rules, which flag), with dates only as a floor. Give outward-looking focuses a `bypass` or alternate reward. A focus that can never unlock or bypass is a softlock.
- **Fewer, longer focuses.** Read NDefines.NFocus.FOCUS_POINT_DAYS from common/defines/IC_Defines.lua (currently 5). Multiply each focus cost by that value and compare the playable core against the time before the next swap. The old 20 to 35 day norm (cost 4 to 7) made the trees long and thin; it existed because the mod was slow, and it no longer is. Bands: cost 7 (35 days) for reactive or minor steps, 10 (50 days) as the default, 15 (75 days) for major reforms and realignments. Length signals weight. Decisions, missions and the country's mechanic fill the time between focuses, not more focuses.
- **Historical timing still holds.** Longer, fewer focuses must not push history off its dates. Fixed-date history (a death, an election, a treaty signed by others, a war starting) is an event on its date, never a focus the player must reach in time. A focus tied to a dated moment (a party congress, a plan launch, a treaty the country signs) uses the date as a floor in `available` and must be reachable by then: sum the costs along the historical path (`ai_will_do` with `is_historical_focus_on`) from tree start, add the expected idle days, and check that each dated focus becomes available within about a month of its date and is not reached long before it. If the path is too long, cut or shorten focuses ahead of it; if too short, the date floor holds it and the gap is filled by decisions or by the branch beside it, not by filler. Write the dated focuses and their target dates in the audit, and the walked timeline in the report.
- **Layout is information.** Politics left, then economy, military, foreign policy right. Use `relative_position_id`, no overlaps, exclusive focuses adjacent. Leave a coherent layout alone.
- **Diplomacy has two ends.** Per the initiative rule: the initiator's focus sends an event, the other country answers with a real choice (accept, refuse, counter-offer; each with `ai_chance` an AI receiver would believably pick), and the answer changes sphere membership, a treaty, aid, or a flag both trees read. The chain ends with one news event, `local` tier unless it changes the balance of the Cold War.
- **The AI plays too.** Every fork needs `ai_will_do` respecting `is_historical_focus_on` and game rules. `ai_national_focuses` in an AI plan overrides `ai_will_do`; AI-only limits go in `available` behind `is_ai = no`. Tree and `common/ai_strategy_plans/` must agree; `Historical_AI_Rework_Documentation.md` is the model.
- **Text is content.** Every focus gets a title and a two-to-four sentence description in period voice that does not restate the reward. A short true description beats a long vague one.

## 5. Mechanics that exist

**Invent no mechanics.** No new systems, GUIs, variable families or balance-of-power definitions. New content inside existing systems (focuses, events, spirits, opinion modifiers, decisions in an existing category) is fine, as are the Phase 0 wrappers (section 7). Missing mechanics go in the report as suggestions.

Scripted effects take no arguments: set temp variables, then call `effect = yes`. Every identifier below is defined on `development-branch` and behaves as described; use them as written. For a country's own systems, read that country's files.

### Budget and economy

- **No flat money.** Do not call `cwic_change_money` or `add_money_with_tooltip_effect`, write `currentMoney`, or gate on a cash balance. About 126 files do; convert each one you touch to a lever below, and report what you could not convert.
- **Spending levels** (`CWIC_spending_policies.txt`; one variable 0 to 20 and one dynamic modifier `cwic_policy_<name>` each): steps `increase_` / `decrease_military_policy`, `_navy_policy`, `_air_policy`, `_strategic_forces_policy`, `_space_policy`, `_service_policy`, `_cpi_policy` (policing), `_education_rate`; `increase_healthcare_rate` / `lower_healthcare_rate`; `increase_welfare_rate` / `reduce_welfare_rate`. Absolute: `policy_level_target_temp` then `cwic_set_{army,navy,air,strategic_forces,space,healthcare,welfare,education,services,policing}_level`. Prefer steps; absolute can lower what the player raised. A step at the cap pays 50 political power instead, so gate or bypass on the level variable (`healthcare_level_value` etc.).
- **Tax law**: four brackets, level 1 to 19 is a 5N% rate, in `upper_tax_level_value`, `corporate_tax_level_value`, `lower_middle_tax_level_value`, `lower_tax_level_value`, each with a side-effect modifier `cwic_tax_<bracket>`. Steps: `increase_tax_rate` / `lower_tax_rate` (upper), `increase_` / `decrease_corporate_tax_rate`, `_lower_middle_tax_rate`, `_lower_tax_rate`. Absolute for the upper bracket only: `cwic_set_tax_level`. The old `policy_*_temp_N` ideas are gone; remove references.
- **Budget modifiers for spirits**: `tax_rate_{corporate,upper_class,middle_class,lower_class}`, `{education,healthcare,welfare,policing,public_services,army,navy,air,strategic_forces,space}_spending_modifier`, `productivity_factor`, `wage_factor`, `workforce_ratio`, `education_gain_rate`, `modifier_tax_efficiacy`, `*_income_bonus`, `unit_limit_bonus` / `unit_limit_factor`.
- **State development** (`CWIC_state_development.txt`): a state has a size (category `pastoral`, `rural`, `town`, `large_town`, `city`, `large_city`, `metropolis`, `megalopolis`, set from population; never set it by hand) and `state_development` 0 to 5 (Pre-Industrial to Smart: +50% building slots per level, smaller resource penalty). `development_progress` (0 to 100) fills monthly while `state_development_requirements_met` holds, paid for by the development spending policy `development_level_value` (0 to 4, a share of GDP). Country: `policy_level_target_temp` then `cwic_set_development_policy`. State scope: prefer `development_progress_change` then `cwic_add_development_progress` (a full bar levels up); `cwic_development_level_up` / `_down` and `development_level_target` then `cwic_set_development_level` are instant, to be used rarely and on named states; flag `development_paused`; triggers `development_level_{zero,one,two,three,four,five}_check`. The old `pop*dev*` categories, `Upgrade_*_State_effect` and investment budgets are gone; remove references.
- **Water and farmland**: a state's water flag multiplies farm output: `basic` ×0.75, `lakes` ×1.25, `river` ×1.5, `riverlarge` ×1.75, `freshwatersea` ×2. `terraforming_or_something_idk` (state scope) raises the flag one tier, or adds 2 building slots at the top. `water_infrastructure` level 0 halves farm output; levels 2, 3 and 4+ add 0.25, 0.5 and 0.75 to farm technology. Khrushchev builds `water_infrastructure` with dams; Kaganovich raises tiers with canals. Use both for irrigation, canal, dam and land-reclamation focuses in any country.
- **Debt and credit**: `cwic_take_loan` (`purchase_amount_temp` in billions, `lender_temp`: 1 reserve, 2 domestic bonds, 3 to 8 foreign banks, 9 IMF, 10 World Bank, 11 another country, which also needs `loan_interest_temp`, `loan_years_temp` and `save_global_event_target_as = cwic_loan_lender`); `cwic_forgive_debt` (`debt_forgive_share_temp` 0 to 1, `debt_forgive_lender_temp`, 0 for all, `debt_forgive_payer_temp`); `increase_credit_rating_progress` (`Credit_Progress_Adjuster`). For aid, reparations and debt relief only.
- **Economic model**: `step_towards_planned` / `_market` / `_public` / `_private` move one step on a 0 to 18 axis and do nothing at the edge. Whole-system switches: `convert_to_planned`, `_normal_axis`, `_rentier`, `_petrostate`, `_palace`, `_feudal_1` to `_3`, `_colonial`, `_drug_cartel`, `_war_economy`. Exact position: `economic_x_target_temp` and `economic_y_target_temp` then `cwic_set_economic_axes`. Gate economic branches on `has_keynesian_economy`, `has_central_state_planning_economy`, `has_market_socialist_economy`, `has_rentier_economy` and their siblings in `IC_Economic_System_Triggers.txt`.
- **Social laws**: set a level with `policy_target_temp` then `swap_workers_ideas` (1 to 8), `swap_womens_ideas` (1 to 6), `swap_lgbt_ideas` (1 to 6), `swap_religious_ideas` (1 to 6), `swap_minorities_ideas` (1 to 5), `swap_media_ideas` (1 to 5). Do not use the older `increase_` / `decrease_` step effects for these (`increase_union_policy`, `increase_media_rights`, `increase_women_policy`, `increase_saga_rights`, `increase_Free_Market_Economy`, `increase_State_Directed_Economy`...): several stop short of the top, pay 100 political power at the cap, and desync from the swap system. Replace them where you touch them.
- **Corruption, inflation, education**: `cwic_change_corruption` (`corruption_change_temp`, scale 0 to 1); `cwic_modify_inflation_rate_effect` (`inflation_rate_change_temp`); `nep_ed_increase_{literate,primary,secondary,college}`.
- **Consumer goods**: `cwic_add_consumer_industry` (`ci_light`, `ci_precision`, `ci_auto`, `ci_elec`, `ci_mgmt`; `ci_*_out`), `cwic_cg_grant_aid_shipment`, `cwic_import_consumer_vehicles`; modifiers `cg_{basic,durable,vehicles,electronics}_output_factor`, `cg_demand_factor`.
- **Buildings**: `office_park`, `state_infrastructure`, `agri_industrial_complex`, `steel_factory`, `tungsten_factory`, `fossil_fuel_powerplant`, `renewable_powerplant`, `nuclear_powerplant`, `commercial_nuclear_reactor`, `space_facility`, `nuclear_bunker`. Slot check and fallback state always.
- **Read-only gates**: crisis triggers (`CWIC_is_fiscal_crisis`, `CWIC_is_stagflation`, `CWIC_is_debt_trap`, `CWIC_is_famine_spiral`) and the country flag `CWIC_IMF_PROGRAM_ACTIVE` (IMF now runs on credit rating and default), to unlock or bypass. Never add crisis ideas or IMF flags by hand.

### Modifier breadth

The mod's spirits lean on a few tokens: `stability_factor` 1,888 uses, `consumer_goods_factor` 1,035, `production_speed_buildings_factor` 875, `political_power_gain` 733. Of 273 documented country modifiers, 142 are never used. Before writing a spirit, find the token that describes the policy at https://hoi4doc.dev/item/documentation-modifiers_documentation. Families the mod barely touches:

- **Politics**: `<ideology>_drift`, `<ideology>_acceptance`, `<ideology>_drift_from_guarantees`, `master_ideology_drift`, `power_balance_daily` / `_weekly`, `guarantee_cost`, `embargo_cost_factor`, `embargo_threshold_factor`, `send_volunteer_factor`, `civil_war_involvement_tension`.
- **Subjects and blocs**: `autonomy_gain`, `subjects_autonomy_gain`, `autonomy_gain_trade_factor`, `autonomy_manpower_share`, `cic_to_overlord_factor`, `resources_to_overlord_factor`, `master_build_autonomy_factor`, `faction_influence_contribution_factor`, `puppet_cost_factor`.
- **Trade and licences**: `license_{infantry,armor,air,naval}_purchase_cost`, `license_<type>_eq_production_speed_factor`, `research_sharing_per_country_bonus`, `resource_trade_cost_bonus_per_factory`, and `targeted_modifier` blocks for one-country effects.
- **Industry**: `production_speed_<building>_factor`, `production_cost_<equipment>_factor`, `repair_speed_<building>_factor`, `equipment_conversion_speed`, `country_resource_<resource>`, `special_project_speed_factor`, `nuclear_production`.
- **State scope** (dynamic modifiers on named states): `state_resource_<resource>`, `temporary_state_resource_<resource>`, `state_production_speed_<building>_factor`, `local_building_slots_factor`, `local_non_core_manpower`, `compliance_growth`, `resistance_target`.

Leave intelligence alone: no operative, operation, agency, decryption or intel-network modifiers or effects. Prefer timed or dynamic modifiers over permanent flat ones. Confirm scope on the site, and that the mod has not disabled the feature.

### Diplomacy and the world

- **Global influence was removed** (December 2026); spheres remain. Any `change_influence_percentage`, `change_domestic_influence_percentage`, `boost_` / `decrease_domestic_influence_N_percent` or `influence_array` reference left is dead: replace it with a real outcome.
- **Spheres** (`CWIC_Sphere_Effects.txt`, `CWIC_Sphere_Triggers.txt`). A sphere marks political alignment only: it is not a faction, a guarantee or a union. A country's sphere is the variable `Sphere_Leader` (a country id; 0 means no sphere); leaders are members of their own sphere.
  - Join, in the member's scope: `set_temp_variable = { New_sphere_leader = USA.id }` then `add_to_sphere = yes`. It leaves any old sphere first; joining the current one does nothing.
  - Leave: `remove_from_sphere = yes`.
  - Check: `check_variable = { Sphere_Leader = USA.id }`; `CWIC_same_sphere_as_prev`.
  - Triggers: `CWIC_is_sphere_leader`, `CWIC_sphere_leader_with_members`, `CWIC_sphere_can_leave`, `CWIC_sphere_request_valid`, `CWIC_sphere_route_locked` (true with the country flag `CWIC_sphere_route_locked`; set it to block the player's Sphere Alignment request/leave decisions while a scripted story controls the country's sphere).
  - Consent route: players ask a leader to take them in, or leave, through the Sphere Alignment decisions (`CWIC_Sphere_Decisions.txt`); the leader must accept. From script: `CWIC_sphere_send_request` (requester ROOT, leader FROM; leader answers `cwic_sphere.1`). This route may change; do not build on its internals.
  - Never set `Sphere_Leader`, `Is_In_Sphere` or `sphere_tag_list` by hand; replace hand-copied writes with these effects. Alignment focuses move a country into, out of, or between spheres through a two-ended exchange, and later content gates on membership.
- **Volunteers** (reworked December 2026). Who may send volunteers is the engine's own rule: there is no sphere or pair gate, and `Volunteer_Allowance`, `Special_Exception` and `Enable_*_Volunteers` tooltips are gone. Do not grant permission to send.
  - AI intent: in the sender's scope, `set_country_flag = CWIC_volunteers_to_<TAG>`. A matching block in `common/ai_strategy/Volunteer.txt` gives the desire only while `<TAG>` is at war with that conflict's enemy, so the flag can stay set.
  - Recipients with a block: CHA, CHI, CMR, COG, CSA, DML, DOC, DOM, FRO, GHA, KAG, KPA, MLI, MON, NGA, PRC, RIF, SIK, SKS, TZN, UGA, VIN, YEM. A new recipient needs a new block (shared file: ledger it, copying an existing block with the right enemies).
  - Never `add_ai_strategy = { type = send_volunteers_desire ... }` from focuses or events. Keep `support`, lend-lease and refusals as they are.
- **UN**: `UN_QUEUE_SCRIPTED_RESOLUTION` with `un_q_target`, `un_q_action` (0 to 19), `un_q_state`, `un_q_id`; see the comment above it in `UN_Scripted_Effects.txt`. Any focus about taking something to the UN should queue a real resolution.
- **Organisations**: `NATO_join`, `NATO_leave`, `NATO_motion_to_join`; `COMECON_member_join`, `COMECON_member_leave`. Fix trees that add `nato_member` directly. SEATO, CENTO, Arab League, ECSC and Warsaw Pact: copy how the nearest tree joins.
- **Struggles**: Indochina factions are `communist`, `pro_france`, `pro_independence`, `pro_ethnic`, `kuomintang`. `indochina_struggle_add_<faction>_military_points` / `_diplomatic_points` take no input (15 score, plus 50 escalation or de-escalation); `indochina_struggle_grant_<faction>` takes `ic_award`; `indochina_struggle_escalate` / `_deescalate` take `indochina_phase_amount`. All stop once `Indochina_War_Over` is set. Burma: `BUR_apply_group_delta` (`BUR_idx`, `BUR_d_str`, `BUR_d_burm`, `BUR_d_friend`). Every country with a stake feeds them.
- **Opinion**: `small_`, `medium_`, `large_`, `huge_` + `increase` / `decrease` (10/25/50/100). `large_increase` is used 1,700 times: default to `small_`, reserve `large_` and `huge_` for treaties and ruptures, and do not hand out opinion on every diplomatic focus.
- **Equipment**: `send_equipment`, `add_equipment_to_stockpile`, `PRODUCER = { cwic_supply_<type>_equipment_<n> = yes }`.
- **Space**: `add_breakthrough_points = { specialization = specialization_space value = N }`; replace leftover `add_tech_bonus` for the deleted category.
- **News and super events**: plain `news_event`; a new `major = yes` one needs a row in `_tools/news_tiers/news_tiers.csv` (shared). Fire existing super events only. Tiers (`CWIC_News_Relevance_Triggers.txt`): `world` for events that change the Cold War for everyone; `regional` (involved, or same continent) for bloc and regional events; `local` (involved only) for bilateral outcomes and domestic news. About 94% of tagged events are `regional` today, so a player still sees every story on their continent: pick the narrowest honest tier and do not default to `regional`. Cultural and trivia news (film releases, sports, celebrities) is `local` or cut. A popup must offer a choice, change something for the receiver, or warn about something that will reach them; if it does none, ledger it as a CSV retag or a cut. Never send story beats that belong to a chain as news.
- **Balance of power**: exists for DDR, WGR, FRA, ICE, INO, JAP, MAL, NEP, PRC, SOV. Move it with `add_power_balance_value`. Create none.
- **Country-specific systems** (US Congress, Soviet Presidium and Five-Year Plans, Japanese Diet, Wirtschaftswunder, Vietnamese campaigns...): list the country's files in `scripted_effects`, `scripted_triggers`, `scripted_guis`, `decisions`, `dynamic_modifiers`, `bop` first and use them. Never call one country's system from another.

### Not usable

DEFCON has no content effect. Dual Faction GUI is disabled. Espionage is under `_disabled/`. Mercenaries, domestic operations, speech categories, OAU/AU/OAS ideas, `corruption_idea_calc` and `zz_unimplemented_placeholder_effects.txt` are stubs. Replace stub calls you own and report them.

## 6. Integration

Check five links per unit.

1. **Readers.** About 115 files outside `national_focus` test `has_completed_focus` on about 360 ids. Grep the mod before touching an id.
2. **Events.** A focus matching a scripted historical event fires it, is bypassed by it, or is gated behind it, never duplicates it. A focus that only announces history becomes that event (or is cut if the event exists).
3. **Other trees.** For each focus naming another country, find the other end and connect them with a shared flag or event. If it is missing, log the hook (section 7); do not edit the other family.
4. **Neighbours in time.** The next tree reads the flags, spirits and situations the old one left.
5. **The world.** Existence-check every foreign scope and decide what happens if that country is gone or hostile.

## 7. Running the swarm

**Phase 0, once, before any edits:**

- Build the manifest: live files grouped into families, each with a tier, owned files, and what loads it.
- Write the lint (section 9) into `_tools/focus_rework/` and take a baseline.
- Add the missing wrappers in one shared file, with tooltips: a named-sphere trigger (the rest of the sphere API exists, section 5); a step effect for development spending; a properly named water-tier effect that `terraforming_or_something_idk` forwards to. Wrappers only call existing code.
- Fix shared conventions and append them to this document: search filters (nearly everything uses `IC_FILTER` today; check what the interface defines), cost bands (section 4 sets 7 / 10 / 15), spending and tax step sizes by tier, loc file naming (most tags already have `<TAG>_focus_l_english.yml`; use it).
- Ask the human to run `event cwic_news_test.1` in game (`events/CWIC_News_Relevance_Test.txt`). The `regional` and `local` news tiers assume `FROM` is the firing country inside `show_major`; until confirmed, do not build on those tiers beyond tagging.

**Tiers:**

- **Tier 1**: superpowers, China, and flashpoints (Koreas, Vietnams, Germanys, France, Britain, India, Japan, Cuba, Egypt, Yugoslavia...). Full treatment.
- **Tier 2**: regional powers and substantial existing trees. Complete and integrated; add diplomacy where missing.
- **Tier 3**: small trees and the generics (`60s_Generic.txt`, `60sgeneric.txt`). Correct, clear, localised, wired to budget, development and spheres. Do not expand.

**Order:** pilot three families, one per tier; review them closely and fix this brief; then go Tier 1 first.

**Ownership:** a worker edits only its family's focus files, its own loc file (one per family), and its own tag-prefixed event, idea, decision and effect files. Shared-file changes go in the **shared-change ledger**, which you apply. Cross-tree hooks go in the **hooks ledger** (flag or event, setter, reader, meaning); pass relevant entries to each new worker.

**Size:** one worker per branch or file, up to about 150 focuses. Large families get a lead who audits, plans and assigns. Workers do not spawn workers.

**Commits:** workers do not commit. You commit one family at a time after review. No pull request unless asked.

**Review:** a second agent sees only the diff and this document, and looks for nonexistent identifiers, broken references, softlocks, unexplained effects, mismatched rewards, inflated bonuses, flat money, influence remnants, hand-written sphere variables, volunteer strategy injections, intelligence calls, historical errors and unjustified removals. Also: filler left in, initiatives with more than one focus, mirror focuses across trees, receiver events with no real choice, focuses that only announce history, costs outside the section 4 bands without reason, dated focuses unreachable by their date on the historical path, and news defaulted to `regional`.

**Ask the human** before deleting or replacing a tree, changing a referenced id, restructuring a Tier 1 family beyond its audit, or when two families' designs conflict.

## 8. Worker brief

You are reworking one focus tree family in CWIC; your files and tier are below. Others share the checkout, so edit only what you own and ledger the rest. No fetch, pull, commits or sub-agents.

**Pass 1: audit, no edits.** Read the family, everything attached (events, ideas, decisions, scripted effects, GUIs, balance of power, AI plan, game rules, neighbouring trees) and the section 2 benchmarks. Write:

- what the tree is: conditions, lifespan, branches, focus count, total days, exclusive paths;
- where the story has holes;
- a 0 to 3 score with one line of evidence each for: tradeoffs, CWIC mechanics, modifier range, clarity, diplomacy, integration, AI, localisation and icons, layout, off-history robustness;
- defects: empty rewards, stub or missing effects, flat money, influence calls, missing loc, undefined icons, softlocks, duplicate blocks;
- every focus tagged as **choice**, **lever** (moves the central mechanic), **unlock**, **initiative** (opens a two-ended chain), **history delivery**, **generic bonus** or **filler**, with counts per tag. The last three are the cut, merge and convert list;
- focus columns that are really event chains, and initiatives that use more than one focus;
- the country's central mechanic, or that it has none;
- inbound requests: every other family's focus or event that sends this country an event (asking focus, event id, current options), and the world flags it should react to;
- the dated focuses and events on the historical path, each with its target date and the day the current tree actually reaches it;
- a branch-by-branch plan with reasons.

Wait for approval if the plan adds or removes more than a quarter of the tree or restructures it. Under section 4 many weak trees will shrink by more than that: expect it, and show the tag counts that justify it.

**Pass 2: rework, in priority order.**

1. Fix what is broken.
2. Apply section 4's tools: cut or merge filler; turn history-delivery focuses into events; collapse each multi-focus initiative into one focus plus an event chain (receiver events, decline option, result on both sides); replace "Befriend X" columns with a goal or stance focus that unlocks decisions; rewrite outward focuses with `bypass` and `bypass_effect`; move costs into the 7 / 10 / 15 bands, then re-time the historical path (section 4, Historical timing).
3. Replace generic rewards, flat money and influence calls with the fitting mechanic from section 5, setting every input.
4. Give spirits modifiers that describe the policy, drawn from the full documented range (not intelligence), at modest values.
5. Add tradeoffs through the budget, spirits and closed branches.
6. Build diplomacy: patrons and spheres, aid, borders and claims, blocs, neighbours, the UN. Two-ended, not opinion alone.
7. Connect per section 6.
8. Make every lock and effect explain itself.
9. Add `ai_will_do` to every fork; the AI follows history on historical mode.
10. Check costs against lifespan, and fix layout and filters to the shared conventions.
11. Write titles and descriptions for every focus you own and everything you add.

Rules:

- **Keep focus and tree ids.** If one must change, grep the mod, fix what you own, ledger the rest.
- **Preserve intent.** Improve thin paths; do not delete them. List every cut or merge with a reason.
- **Match the tier.** No growth without a named gap.
- **No substantial new content.** Do not add new focus branches or new event chains. Fix, tighten and wire what exists; a single focus or event to close a named gap is fine. Converting an existing focus column into one focus plus an event chain (section 4) is restructuring, not new content: the chain carries the same story beats. Put ideas for new branches or chains in the report as suggestions instead.
- **Icons:** reuse defined sprites (the country's own first), list focuses needing art, never point at an undefined sprite.
- **New ids and events** follow the family's prefix and namespace.
- **New events** have a title, description, a visible effect, `ai_chance` where options differ, and a caller. Events sent abroad include a decline option and a result on both sides.
- Follow the file's formatting.

**Pass 3: verify and report.** Run the lint on touched files. Read each changed focus as a player, walk each exclusive path to its end, walk the historical path day by day against the target dates (`_tools/focus_rework/drafts/sched.py <draft>` does this from the draft's costs, floors and deadlines), and walk the tree once with the country's main ally and enemy gone. Report:

- changes by branch;
- before and after counts: focuses, days, empty rewards, missing loc, flat-money and influence calls, focuses using a CWIC mechanic, distinct modifiers in the family's spirits, permanent national spirits at start and at tree end on each main path, diplomacy focuses, forks with AI weighting, average focus length in days, focuses per section 4 tag, focuses converted to events or decisions, news events retagged or cut;
- shared-file changes as exact edits;
- hooks created or wanted;
- cuts and merges; focuses needing art;
- what you could not verify without the game, and historical doubts;
- suggested mechanics, and suggested new branches or event chains (not built).

Keep the report specific and targeted. Every finding, change, open issue and suggestion goes in one table, one atomic entry per row (never two issues in one row):

| # | Issue | Location | Fix | Status |
|---|---|---|---|---|
| 1 | 19th Congress gated on air-force focuses | `SOV_Stalin_tree.txt:466` `SOV_Stalin_19th_Congress_Of_The_Communist_Party` | Delete the `has_completed_focus = STALIN_*` lines from `available` | done |

- **Issue**: the defect in a few words.
- **Location**: file:line and focus/event id.
- **Fix**: the exact change (identifier, value, line to add or remove), never "consider", "improve" or "review".
- **Status**: `done`, `proposed` or `blocked: <reason>`.

No prose in cells, no general commentary, restated principles or padding. Counts stay a separate small table.

State plainly what is finished and what is not.

## 9. Lint

Fails on:

- unbalanced braces; changed encoding or BOM;
- duplicate focus ids mod-wide;
- `prerequisite`, `mutually_exclusive` or `relative_position_id` pointing at a missing focus;
- zero or empty `completion_reward`; multiple blocks warn (all run in order: merge, never drop a non-empty one);
- missing title or `_desc`; undefined icon sprite; undefined event ids;
- `name = yes` calls not defined in `scripted_effects` or `scripted_triggers`, and calls to known stubs; ignore commented-out lines;
- undefined ideas, opinion modifiers, dynamic modifiers, characters, technologies, decisions, buildings, tree ids;
- modifier tokens that are neither in the hoi4doc list nor in `common/modifier_definitions`;
- known effects called without their temp variables (per section 5);
- flat-money calls, influence remnants, hand-set `set_state_category`, direct `Sphere_Leader` writes, and removed identifiers (`policy_*_temp_N`, `pop*dev*`, `Upgrade_*_State_effect`, `*_budget`, `Volunteer_Allowance`, `Special_Exception`, `send_volunteers_desire` strategies) in files a worker touched;
- duplicate loc keys; loc files missing the BOM or header;
- focuses referenced by `has_completed_focus` or AI plans that no longer exist.

Warns on forks with no `ai_will_do`, overlapping positions, and bare variable or flag checks in `available` without a tooltip. Prints the per-tree counts used in reports.

## 10. Done

Every reachable tree passes lint; every family has an audit, reviewed diff and report; ledgers are empty or handed over; `check_generated_content.py` passes. Deliver a table of families with tier, before and after counts and open issues, plus the problems that recurred.
