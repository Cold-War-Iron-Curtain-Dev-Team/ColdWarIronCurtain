# Focus tree rework: swarm prompt

Paste everything below the line into the orchestrating session. It is written to the orchestrator; section 8 is the brief the orchestrator hands to each worker, and sections 3 to 6 are the reference every worker needs alongside it.

---

You are coordinating a rework of every national focus tree in **Cold War: Iron Curtain** (CWIC), a Hearts of Iron IV total-conversion mod covering 1949 onward. You will not do the tree work yourself. You will split it into units, hand each unit to a worker agent (Opus, medium effort), check what comes back, and keep the workers from colliding. This document is everything we know that you and they need.

## 1. What we want and why

CWIC has about 450 focus trees and close to 30,000 focuses, written by many people over many years. They vary enormously. Some are among the best content in the mod. Many are a column of focuses with a vanilla reward each, no description, no AI weighting, and no connection to the systems that make CWIC different from vanilla: the money and debt economy, spending policies, influence and spheres, the UN, the regional struggles, the international organisations. A player who picks a mid-sized country often gets a tree that could have been written for vanilla HOI4 in 2017.

The goal is that every tree a player can actually reach:

- reads as one mod's work: same layout conventions, same cost logic, same tooltip style, same reward vocabulary;
- pays out through CWIC's own mechanics wherever one fits, instead of flat stability, political power and factories;
- tells the player what a focus does and why it is locked, before they click it;
- reacts to and is reacted to by the other trees, the events and the decisions around it;
- has a diplomacy branch worth playing.

This is a rework of existing trees, not a rewrite of the mod. The best trees should come out lightly touched. The weakest should come out substantially better. Nothing should come out with its historical content or its author's intent thrown away.

## 2. The team's bar

These are the dev team's own judgements. Treat them as the calibration for "good", and read the named files before judging anything else.

- **Vietnam** (`VIN_50s.txt`, 238 focuses) is very fun, even if somewhat overdesigned. It is the high-water mark for integration: nearly every focus feeds the Indochina struggle, many charge or grant money, branches open and close on flags with explained tooltips, focuses fire events, and icons change with the political situation. Learn from how it is wired. Do not copy its size.
- **The older Stalin USSR tree** (`SOV_Stalin_tree.txt`) is dated but did the job. A small tree that is clear and works is acceptable.
- **Kaganovich and Khrushchev** (`SOV_Kaganovich.txt`, `SOV_Khruschev.txt`) are a good standard, and would be the best in the mod with more diplomacy focuses. Read them to see both halves of that verdict: strong internal and economic branches that use the mod's systems, and a thin outward-facing side. That gap, foreign policy, is the most common weakness across the mod and the one most worth closing.
- **The standard to aim for is the USA content** (the per-president term trees such as `USA_Eisenhower_1952.txt` layered over the shared `USA_FP_50s.txt`, `USA_50s_MIL.txt` and `USA_CIA_50s.txt`) **and the depth of The New Order's content, built with our mechanics instead of TNO's.** In practice that means: a short tree for the current leader or government that tells that government's story, sitting on longer-lived shared branches for foreign policy, military and economy; focuses that are story beats with an event or a real choice attached; rewards that move the mod's custom systems; and text that explains itself.

What follows from this for sizing: depth means every focus matters, not that every tree is large. A 40-focus tree where each focus is a decision is closer to the bar than a 150-focus tree of filler. Do not grow a tree to hit a number. Do grow a tree that is missing a whole dimension (most often diplomacy).

## 3. The repository and its constraints

- The mod lives in `Cold War Iron Curtain/` inside the repo root (note the spaces). Tools live in `_tools/` at the repo root. `scratch/` at the repo root holds older one-off audit scripts, some of which check focus localisation and icons and are worth reading before writing new ones.
- **Do not run `git fetch`, `git pull`, or create worktrees.** The repository is very large. Everyone works in the one checkout, on the branch you were given, and file ownership (section 7) is what prevents conflicts.
- **The game cannot be run here.** All verification is static. That makes the lint in section 9 and the habit of grepping for every identifier the only safety net, so neither is optional.
- Focus trees are the top-level `.txt` files in `common/national_focus/` (about 540 files). The subfolders there (`Old`, `Need Fix`, `Need Finished`, `NEP To Fix`, `FOR HOTFIX`, `Trees for 0.35`, `Coded`, `USA 1980s`) are parked work. Do not edit them or count them as live. They can be read for design intent. Some files in `FOR HOTFIX` are named "for reference only, do not delete"; respect that.
- About 38 top-level files are empty or near-empty stubs that blank out vanilla trees (`germany.txt`, `soviet.txt`, `usa.txt` and so on). Leave them alone.
- Roughly ten tree ids are never loaded by anything (for example `BUL_60s_legacy`, `SOM_1960s`, `PRC_50s_Interim`, `KOR_Chang_Myon_1960`). Confirm for each whether it is dead or is meant to be reachable and has a broken loader, and report which. Do not spend rework effort on a dead tree.
- Trees are swapped by date in `common/scripted_effects/CWIC_focus_tree_transitions.txt` (driven from `common/on_actions/CWIC_focus_tree_on_actions.txt`) and by `load_focus_tree` in events. A tree id is therefore part of a contract. Never rename one.
- Many countries are one tree family spread over many files: the USA has about 180 (shared foreign policy, military and CIA trees plus one file per president and term), Korea 24, the USSR 22, East Germany 19, West Germany 16. A family is worked on as a whole.
- Some files are **generated** and must not be hand-edited: anything written by `_tools/build_all.py` (super events, companies/MNCs, religions, cultures, news tiers) and the Presidium inlay generated by `_tools/presidium/`. `python _tools/check_generated_content.py` must still pass at the end.
- Localisation is `localisation/english/*_l_english.yml`, UTF-8 **with BOM**, first line `l_english:`. Only English is in scope. French, Japanese and Russian fall back to English keys.
- About 20 focus files gate content behind the trigger `cwic_wip_content_enabled`, which checks a global flag that nothing appears to set. That content is deliberately locked. Leave the gate in place and say so in your report.

Numbers from a rough static scan of the live trees, to show where the work is. They come from a crude parser, so treat them as order of magnitude and re-measure per unit:

| Finding | Approximate count |
|---|---|
| Focuses with an empty or missing `completion_reward` | 7,000 |
| Focuses with no localised title | 4,000 |
| Focuses with no localised description | 14,000 |
| Focuses whose icon sprite is undefined | 2,500 |
| Focus files with no `ai_will_do` anywhere | 450 of 510 |
| Focus files with no `search_filters` anywhere | 180 |

## 4. Design principles

These are the reasons behind the checklist in section 8. When a case is not covered, reason from these.

**A focus is a decision or a story beat.** The player spends weeks of game time on it and can do only one at a time. If a focus has no cost worth weighing, no event, no choice, and a reward the player would not notice losing, it is filler. Merge filler into its neighbours or give it something to say. Chains of "+5% stability, then +50 political power, then one factory" are the main thing to remove.

**Rewards should move the systems the player is already watching.** A CWIC player manages a treasury, debt, tax and spending levels, influence in other countries, and membership of blocs. A focus called "Expand rural clinics" that raises the healthcare spending level and costs money is legible and connected. The same focus giving +2% stability is neither. Vanilla rewards are still right when they are the honest effect (a factory is a factory); they are wrong as the default for everything.

**Costs make choices real.** Reforms cost money, annoy someone, or close another door. A reward with no downside anywhere in the branch is a sign the branch has no decisions in it. Prefer a visible price (money, a spending level, influence lost with a patron, a rival's opinion) over hidden maluses.

**The player should never be surprised by what a click does.** Everything with a player-visible consequence shows in the tooltip. If an effect is inside `hidden_effect` and it matters, add a `custom_effect_tooltip`. If a focus fires an event that carries the real consequences, say so. Every non-obvious `available` condition is wrapped in a `custom_trigger_tooltip` that states it in plain language. Mutually exclusive choices show what each side leads to.

**Trees must survive a game that has left history.** The player may be in 1957 with the Korean War unfought and France communist. Gate focuses on the state of the world (who exists, who rules, what war is on, which flag is set) and use dates only as a floor. Give every focus that refers to an outside situation a `bypass` or an alternate reward for when that situation has already been resolved. A focus that can never become available and never bypass is a softlock; finding these is one of the most valuable things a worker can do.

**Pacing belongs to the tree's lifespan.** Add up the days in the tree (cost × 7) and compare it with the years the tree is live before the next swap. A player taking sensible paths should finish the core of the tree somewhat before it is replaced, with time over for the shared branches. A tree that can be cleared in three years of a ten-year window, or needs twenty, is mis-costed. Average cost across the mod currently runs from 2 to 10 per focus with no logic; the term trees and Vietnam sit around 3 to 5, which suits narrative focuses, and big industrial or reform focuses justify 8 to 10. Fix costs by this reasoning, not to a fixed value.

**Layout is information.** Keep one convention across the mod: political and internal branches on the left, economy next, military next, foreign policy on the right, with the opening focus at the top. Position with `relative_position_id`. No overlaps, no prerequisite lines crossing unrelated branches, mutually exclusive focuses adjacent. If a tree already has a coherent layout that differs, leave it; consistency inside a tree matters more than conformity.

**Diplomacy has two ends.** A foreign policy focus that only adds an opinion modifier is a missed opportunity. The good pattern is: the focus sends an event to the other country, that country (player or AI) answers, and the answer changes influence, a treaty, aid, or a flag that both trees read. Section 6 covers this.

**The AI has to play it too.** Most trees give the AI no guidance, so on historical mode it picks at random. Every focus on a mutually exclusive fork needs an `ai_will_do` that respects `is_historical_focus_on` and any relevant game rule in `common/game_rules/`. Where a country has a plan in `common/ai_strategy_plans/`, the plan and the tree must agree; `Historical_AI_Rework_Documentation.md` in the mod folder describes the approach already taken for the USA and USSR and is the model.

**Text is content.** Every focus has a title and a description. The description says what is happening and why it matters to this government, in two to four sentences, in the voice of the period, without restating the reward. Be accurate: real people, institutions, dates and place names, spelled the way the rest of that country's content spells them. If you are not sure something happened, write it so that it does not claim it did. Do not write filler prose to fill a slot; a short true description beats a long vague one.

## 5. The mechanics that exist

**Nothing new is to be invented.** No new systems, scripted GUIs, variable families, balance-of-power definitions, resource types, ideologies or decision frameworks. You may create new *content inside existing systems*: focuses, events, national spirits, opinion modifiers, decisions in an existing category, uses of an existing scripted effect. If a tree would only work with a mechanic that does not exist, write that up as a suggestion in your report and build the tree without it.

Scripted effects in this engine take no arguments. The convention is to set a temp variable and then call the effect with `= yes`.

**The catalogue below was verified by reading the files, but before using any identifier, grep for its definition and read it.** Some effects have traps that are noted here, and others will have changed. Never call something you have not found defined. Adoption counts are the number of focus files using it, out of about 540, and show how much room there is.

### Economy and state finance

- **Money.** The treasury is the variable `currentMoney`, in billions. Change it with `set_temp_variable = { money_change_temp = X }` then `cwic_change_money = yes` (negative spends). It prints its own tooltip, and overspending becomes an automatic loan, so the player can always take the focus but pays for it. `add_money_with_tooltip_effect` (input `money_to_gain`) is an identical wrapper; use whichever the file already uses. About 126 files use one or the other. Never write to `currentMoney` directly.
  - Amounts across the mod are wildly inconsistent, from 0.25 to 500 for comparable things. Size every amount against that country's actual treasury and income at the tree's start date, and keep amounts consistent within a tree family.
  - To require funds up front, gate with `check_variable = { currentMoney > N }` inside a `custom_trigger_tooltip`. The existing `has_money` / `has_50_money` tooltip keys say "Million" while the check is in billions. Do not reuse them without fixing the text (shared file: ledger it).
- **Loans and debt.** `cwic_take_loan` (inputs `purchase_amount_temp`, `lender_temp`, optional `loan_no_payout_temp`; lender 11 is a custom lender needing interest, years and a saved lender target) and `cwic_forgive_debt` (inputs `debt_forgive_share_temp` as a 0 to 1 fraction, `debt_forgive_lender_temp`, `debt_forgive_payer_temp`). Used in five files and one file. These are the natural reward for aid, reparations, bailout and debt-relief focuses, including between two countries.
- **Credit rating.** `increase_credit_rating_progress` with input `Credit_Progress_Adjuster`. Use the lowercase spelling. `decrease_credit_rating_progress` adds its input as well, so check its body before using it.
- **Spending levels.** Absolute: `set_temp_variable = { policy_level_target_temp = N }` (0 to 20, each step 5%) then `cwic_set_{army,navy,air,strategic_forces,space,healthcare,welfare,education,services,policing}_level = yes`; `cwic_set_tax_level` (1 to 19) for the upper tax rate. Relative single steps: `increase_military_policy`, `decrease_military_policy`, `increase_welfare_rate`, `reduce_welfare_rate`, `increase_education_rate`, `increase_healthcare_rate`, `lower_healthcare_rate`, `increase_service_policy`, `increase_cpi_policy`, `increase_tax_rate`, `lower_tax_rate`, and the corporate and lower-bracket tax variants. Prefer the relative steps in rewards, because an absolute setter can lower a level the player has already raised. Never add the hidden `policy_*_temp_N` ideas by hand.
- **Social policy laws.** `increase_union_policy`, `decrease_union_policy`, `increase_media_rights`, `reduce_media_rights`, `increase_minority_rights`, `increase_women_policy`, `increase_saga_rights`, `increase_religion_policy`, `decrease_religion_policy`, and the targeted `swap_minorities_ideas`, `swap_media_ideas`, `swap_workers_ideas`, `swap_womens_ideas`, `swap_religious_ideas` (input `policy_target_temp`). `increase_union_policy` appears to stop short of the top of its scale; read it before chaining it.
- **Economic model.** Two axes set with `cwic_set_economic_axes` (inputs `economic_x_target_temp`, `economic_y_target_temp`); nudges with `step_towards_planned`, `step_towards_market`, `step_towards_public`, `step_towards_private`; type conversions `convert_to_planned`, `convert_to_normal_axis`, `convert_to_rentier`, `convert_to_petrostate`, `convert_to_war_economy` and others. Read-side triggers exist for every model (`has_keynesian_economy`, `has_central_state_planning_economy`, `has_market_socialist_economy`, `has_rentier_economy` and so on) and are used by no focus at all. They are the right way to gate or flavour economic branches. Also `increase_Free_Market_Economy`, `increase_State_Directed_Economy`.
- **Corruption.** `set_temp_variable = { corruption_change_temp = X }` then `cwic_change_corruption = yes` (the level runs 0 to 1; typical steps are 0.05). The older `corruption_idea_calc` is now an empty effect; remove calls to it in files you own.
- **Inflation.** `cwic_modify_inflation_rate_effect` (input `inflation_rate_change_temp`) and `cwic_modify_inflation_bias_effect` (input `inflation_bias_change_temp`), both in yearly percent. One file uses them.
- **Consumer goods.** `cwic_add_consumer_industry` (capability inputs `ci_light`, `ci_precision`, `ci_auto`, `ci_elec`, `ci_mgmt`; output inputs `ci_basic_out`, `ci_durable_out`, `ci_vehicles_out`, `ci_elec_out`), `cwic_cg_grant_aid_shipment`, `cwic_import_consumer_vehicles`, `cwic_cg_ensure_office_parks`. Six files use the first. Light-industry and living-standards focuses belong here.
- **Education and literacy.** `nep_ed_increase_literate`, `_primary`, `_secondary`, `_college` (inputs `literate_change` and so on, in percentage points).
- **State development.** `Upgrade_State_effect` and its numbered variants, in state scope. After any `set_state_category`, call `cwic_cache_state_category`.
- **Custom buildings.** `office_park`, `state_infrastructure`, `water_infrastructure`, `agri_industrial_complex`, `steel_factory`, `tungsten_factory`, `fossil_fuel_powerplant`, `renewable_powerplant`, `nuclear_powerplant`, `commercial_nuclear_reactor`, `space_facility`, `nuclear_bunker`. Use them with `add_building_construction` where a focus names that kind of project, always with a slot check and a fallback state.
- **Read-only state worth gating on.** The crisis system sets flags and has triggers (`CWIC_is_fiscal_crisis`, `CWIC_is_stagflation`, `CWIC_is_debt_trap`, `CWIC_is_famine_spiral`, and tiered variants) that no content reads today. A focus such as an austerity programme or an emergency budget can become available, cheaper or bypassed on them. Never add or remove the crisis ideas by hand; they are resynced monthly. IMF programme flags (`CWIC_IMF_PROGRAM_ACTIVE`) can be read the same way.
- **Decision-only systems.** Multinational corporations, capital controls, currency policy and economic investment are driven by decisions. A focus may unlock or point the player to them through an existing flag or trigger. Do not replicate their effects in a focus.

### Diplomacy and the wider world

- **Influence.** `set_temp_variable = { percent_change = N }`, `{ tag_index = INFLUENCER.id }`, `{ influence_target = TARGET.id }`, then `change_influence_percentage = yes`. For a country's own autonomy from outside influence, `change_domestic_influence_percentage` (input `percent_change`). 67 and 25 files. This is the main currency of foreign policy focuses and should be the default reward for alignment, aid, treaty and subversion focuses, in both directions: a minor's "turn to Moscow" should raise Soviet influence in itself and lower the rival's.
- **Spheres.** `add_to_sphere` (input `New_sphere_leader`) and `remove_from_sphere`. Several trees hand-copy the sphere logic instead. Replace hand-copies with the effect in files you own.
- **United Nations.** `UN_QUEUE_SCRIPTED_RESOLUTION` with all four inputs `un_q_target`, `un_q_action` (0 to 19: condemnations, sanctions, embargoes, peacekeepers, mediation, intervention, admission and their reversals), `un_q_state`, `un_q_id`. Read the documentation comment above the effect in `UN_Scripted_Effects.txt`. Three focus files use it. Any focus about taking a matter to the UN, seeking admission, or asking for peacekeepers should queue a real resolution.
- **Organisations.** Use the proper join effects where they exist: `NATO_join`, `NATO_leave`, `NATO_motion_to_join`; `COMECON_member_join`, `COMECON_member_leave`. Several trees add the `nato_member` idea directly, which skips the council and the faction. Fix that in files you own. SEATO, CENTO, the Arab League, the ECSC and the Warsaw Pact work through membership ideas, decisions and missions; find how the nearest existing tree joins each one and do the same.
- **Regional struggles.** Indochina: `indochina_struggle_add_<faction>_{military|diplomatic}_points`, `indochina_struggle_grant_<faction>` (input `ic_award`), `indochina_struggle_escalate`, `indochina_struggle_deescalate` (input `indochina_phase_amount`), plus the Geneva leverage effects used by the USA and Vietnam trees. Burma: `BUR_apply_group_delta`. Any country with a stake in those theatres (France, the USA, the USSR, China, Thailand, Laos, Cambodia, Britain, India) should feed them from its relevant focuses, following how `VIN_50s.txt` and `USA_FP_50s.txt` do it.
- **Opinion.** Use the generic modifiers `small_`, `medium_`, `large_`, `huge_` with `increase` or `decrease` (10, 25, 50, 100). `large_increase` is used about 1,700 times, which is inflation; pick the size that fits the act.
- **Equipment aid.** `send_equipment` and `add_equipment_to_stockpile`, and the supplier-scoped `PRODUCER = { cwic_supply_<type>_equipment_<n> = yes }` family for armour.
- **Space.** The space research tree was removed. Space focuses reward `add_breakthrough_points = { specialization = specialization_space value = N }`. Replace any leftover `add_tech_bonus` for the deleted category.
- **News and super events.** Plain `news_event` for news. A new `major = yes` news event needs a row in `_tools/news_tiers/news_tiers.csv`, which is a shared file. Super events are fired by calling an existing generated effect (`<name>_Play = yes`); you may fire an existing one where a focus is that moment, and may not add new ones.
- **Balance of power.** Ten countries have one (East and West Germany, France, Iceland, Indonesia, Japan, Malaya, Nepal, China, the USSR). In those trees, political focuses should move it with `add_power_balance_value`. Do not create one for a country that lacks it.
- **Country-specific systems.** Many countries have their own (US Congress and elections, the Soviet Presidium and state-of-the-union modifiers, the Five-Year Plans, the Japanese Diet, the Korean Assembly, East German public discontent, the West German Wirtschaftswunder, the Chinese party systems, Vietnamese campaigns, and more). Before working a tree, list that country's files in `common/scripted_effects`, `scripted_triggers`, `scripted_guis`, `decisions`, `dynamic_modifiers` and `bop`, and use what is there. A country-specific system belongs to that country; do not call it from another.

### Things that look usable and are not

DEFCON has no content-facing effect. The Dual Faction GUI is disabled. Espionage is under `_disabled/`. Mercenaries, domestic operations, the speech categories, and the OAU, AU and OAS membership ideas are empty stubs. `zz_unimplemented_placeholder_effects.txt` and several country files hold effects whose bodies are placeholders. `recalculate_influence` is empty. If a focus you own calls a stub, the player gets nothing: replace the call with something real and report it.

## 6. Integration

A tree is integrated when the rest of the mod knows it exists. For each unit, the worker checks five links.

1. **Events and decisions that read this tree.** About 115 files outside `national_focus` test `has_completed_focus`, against roughly 360 distinct focus ids. Before touching a focus id, grep the whole mod for it. Renaming or deleting a referenced focus breaks those links silently.
2. **Events this tree should fire or respect.** Read the country's event files and the historical events for its region. A focus about something that is also a scripted historical event should trigger it, be bypassed by it, or be gated behind it, and never duplicate it so that the thing happens twice.
3. **Other trees.** For every focus that names another country, find that country's tree and see whether it has the other end. The USA offering aid and the recipient "accepting American aid" should be one interaction, with a shared flag, not two unrelated focuses. Where the other end exists, connect them. Where it is missing, do not edit the other unit's files: record the hook you created and what the other side should do in the hooks ledger (section 7).
4. **The tree before and the tree after.** At a tree swap, promises made in the old tree (flags, spirits, ongoing situations) should be read by the new one, and a long-lived spirit should not be left orphaned. Check both neighbours in the transitions file.
5. **The world.** Scope every reference to another country with an existence check, and decide what the focus does if that country is gone, annexed, or on the other side.

## 7. How to run the swarm

**Phase 0: prepare, once.** Do this yourself or with one worker, before any tree is touched.

- Build the unit manifest: every live tree file, grouped into families (by country, then by era), each family tagged with a tier and with the list of files it owns. Record which trees load which, from the transitions file and the `load_focus_tree` calls.
- Write the lint script described in section 9 into `_tools/focus_rework/` and run it across everything to get a baseline. Later runs only need to show no new failures in the files a worker touched.
- Verify the mechanics catalogue in section 5 against the files and correct anything that has moved. Save the corrected version as the reference card workers are given.
- Settle the cross-cutting conventions that would otherwise be decided 400 different ways, and write them into the reference card: the search-filter set (today almost every focus uses `IC_FILTER` and a few use `FOCUS_FILTER`; check what filters the interface actually defines and whether a richer set is supported before mandating one), the cost bands, the money scale by country size, and the localisation file naming.

**Tiers.** Assign each family one, by how many players will see it and how central it is to the period:

- **Tier 1**: the superpowers and China, and the flashpoint countries (the Koreas, the Vietnams, the Germanys, France, Britain, India, Japan, Cuba, Egypt, Yugoslavia and similar). Full treatment against the bar in section 2.
- **Tier 2**: regional powers and countries with a substantial existing tree. Bring to a complete, integrated standard; add a diplomacy branch where one is missing.
- **Tier 3**: small trees and the generic trees (`60s_Generic.txt`, `60sgeneric.txt`). Make them correct, clear, localised and connected to the money, spending and influence systems. Do not expand them. The generic trees are played by more countries than any other, so their quality matters more than their size suggests.

**Order.** Start with a pilot of three families, one per tier, and review the results yourself in detail before releasing the rest. Use what the pilot teaches to fix this brief and the reference card. Then proceed tier by tier, Tier 1 first, since the others hook into it.

**Ownership.** One worker owns one family at a time and may edit only:

- that family's focus files;
- that family's own localisation files (create one named for the family if none exists, so workers never share a loc file);
- that family's own event, idea, decision and scripted effect files (identified by tag prefix).

Everything else is shared and read-only to workers: the economy, influence, UN and organisation effects, generic ideas, opinion modifiers, on_actions, the transitions file, game rules, AI strategy plans, interface files, and other families' files. A worker who needs a shared file changed writes the exact change into the **shared-change ledger**. You apply ledger entries yourself, in one place, in sequence. A worker who creates or needs a cross-tree hook writes it into the **hooks ledger** (the flag or event, who sets it, who should read it, what it means). Give each new worker the hooks ledger entries that concern its family.

**Size.** A worker cannot hold a 300 KB focus file plus its events and localisation in mind at once. Split large families so that one worker handles roughly one branch or one file of up to about 150 focuses, with a lead worker for the family doing the audit and plan and assigning the branches. Workers do not spawn further workers.

**Commits.** Workers do not commit. When a unit passes review, you commit it, one commit per family, with a message naming the family and summarising the change. Do not open a pull request unless asked.

**Review.** Each finished unit gets a second agent that has not seen the worker's reasoning, given only the diff, this document and the reference card, and asked to find: identifiers that do not exist, broken references, softlocks, unexplained effects, rewards that do not match the focus's name, historical errors, and content removed without justification. Send confirmed findings back to the worker. A unit is done when the lint is clean and the reviewer has nothing left that you agree with.

**Stop and ask the human** before: deleting or replacing a whole tree; changing a tree id or a focus id that is referenced elsewhere; restructuring a Tier 1 family beyond what its audit justified; or when two families' designs conflict and the hooks ledger cannot settle it.

## 8. Worker brief

*Give each worker this section, sections 2 to 6, the reference card, its file list, its tier, and its hooks ledger entries.*

You are reworking one focus tree family in Cold War: Iron Curtain. Your files are listed below this brief, with your tier. Other agents are working on other families at the same time in the same checkout, so edit only the files you own and record everything else in the ledgers. Do not run `git fetch` or `git pull`, do not commit, and do not start sub-agents. The game cannot be run; your checks are reading, grepping and the lint script.

Work in three passes and report after the first.

**Pass 1: understand and audit. Change nothing.**

Read the whole family, in chunks if the files are large, and everything attached to it: its events, ideas, decisions, scripted effects and triggers, GUIs, balance of power, AI plan, game rules, and the trees that load before and after it. Read the benchmark trees named in section 2 if you have not. Then write a short audit:

- What the tree is: its countries and conditions, its lifespan, its branches, its focus count and total days, and which paths are mutually exclusive.
- What story it tells and where the story has holes: periods with nothing to do, historical turning points with no focus, branches that end abruptly.
- A score from 0 to 3, with one line of evidence each, on: decisions and tradeoffs; use of CWIC mechanics; clarity of tooltips and locks; diplomacy; integration (the five links in section 6); AI behaviour; localisation and icons; layout; robustness in an off-history game.
- Defects found: empty rewards, calls to effects that do not exist or are stubs, missing localisation, undefined icons, softlocks, duplicated blocks, focuses that can be bypassed or cancelled into a broken state.
- A plan: what you will change, branch by branch, what you will add, what you will merge or cut, and what you will leave alone, with the reason for each.

Return the audit and plan to the orchestrator and wait for a go-ahead if your plan adds or removes more than about a quarter of the tree, or restructures it. Otherwise continue.

**Pass 2: rework.**

Carry out the plan. In rough priority order:

1. Fix what is broken: softlocks, dead references, stub calls, empty rewards, duplicated blocks.
2. Replace generic rewards with the mechanic that fits what the focus says it does, using section 5. Read the definition of every effect before you call it, and set every input it needs.
3. Add prices and tradeoffs where a branch has none.
4. Build out diplomacy. Every tree should let its country do the things that country's foreign policy was actually about in that period: choose or balance between patrons, seek or refuse aid, settle or press a border or a claim, join or stay out of the blocs open to it, deal with its neighbours, and use the UN. Make these two-ended where the other country has content, and move influence, not only opinion.
5. Connect the tree to its events, its neighbours in time, and other trees, per section 6.
6. Make every lock and every effect explain itself.
7. Give every fork an `ai_will_do` and make the historical path the one the AI takes on historical mode.
8. Fix costs against the tree's lifespan.
9. Fix layout, search filters, and tree-level settings to the conventions on the reference card.
10. Write or repair the title and description of every focus you own, and of every event, spirit and tooltip you add.

Rules that hold throughout:

- **Keep focus ids and tree ids.** If an id truly has to change, grep the entire mod for it, update every reference you own, ledger every reference you do not, and say so in your report.
- **Do not invent mechanics.** New focuses, events, spirits, opinion modifiers and tooltips are fine. New systems, GUIs, variable families and balance-of-power definitions are not. Suggestions go in your report.
- **Preserve intent.** Do not remove a path, a historical beat, or an alternate-history branch because it is thin; improve it. Do not remove a focus someone clearly designed around, such as one with custom art. If you cut or merge, list each case and why.
- **Match the tier.** Tier 3 trees get corrected and connected, not enlarged. Tier 1 trees get the full treatment. In no tier does a tree grow without a named gap it is filling.
- **Icons.** You cannot make art. Reuse an existing sprite that fits; search the `.gfx` files in `interface/` for the country's own icons first, then the mod's generic set. List focuses that still need bespoke art in your report. Never leave an icon pointing at a sprite that is not defined.
- **New ids** use the family's existing prefix and naming style. New events go in the family's existing namespace.
- **Events you add** have a title, a description, at least one option with a visible effect, an `ai_chance` on each option where the options differ, and are fired from somewhere. An event sent to another country needs an option for that country to decline, and a result on both sides.
- **Follow the file's existing formatting** (tabs, brace style, comment language).

**Pass 3: verify and report.**

Run the lint script on every file you touched and fix what it finds. Then check by hand what a script cannot: read each changed focus as a player would and confirm the tooltip tells the truth, walk each mutually exclusive path to its end to confirm it can be completed, and walk the tree once assuming the country's main historical ally and main historical enemy no longer exist.

Report back with:

- what you changed, by branch, in a few lines each;
- before and after counts: focuses, total days, empty rewards, missing localisation, focuses using at least one CWIC mechanic, diplomacy focuses, forks with AI weighting;
- every shared-file change you need, as exact edits;
- every cross-tree hook you created or want, with flag and event names;
- everything you cut or merged, with reasons;
- focuses needing art;
- anything you could not verify without running the game, stated plainly, and anything you are unsure about historically;
- mechanics you wished existed, as suggestions only.

Be straightforward about what is finished and what is not. A report that says three branches are done and one is untouched is useful. A report that implies the whole tree was done when it was not will cost more than the work it hides.

## 9. The lint script

Written once in Phase 0, run by every worker and by you before every commit. It should fail, per file, on:

- unbalanced braces, and a byte-order mark or encoding that differs from what the file had;
- duplicate focus ids across the whole mod;
- a `prerequisite`, `mutually_exclusive` or `relative_position_id` naming a focus that does not exist or is not reachable in the same tree or its shared focuses;
- a focus with no `completion_reward`, an empty one, or more than one;
- a focus id with no title or no `_desc` key in English localisation;
- an icon that is not a defined sprite;
- any `country_event`, `news_event` or `state_event` id that is not defined;
- any called effect or trigger of the form `name = yes` that is neither an engine keyword nor defined under `common/scripted_effects` or `common/scripted_triggers`, and any call to a known stub;
- any idea, opinion modifier, dynamic modifier, character, technology, decision, building or tree id that is not defined;
- a known scripted effect called without its required temp variables set earlier in the same block (table-driven from the reference card: `cwic_change_money`, `change_influence_percentage`, `UN_QUEUE_SCRIPTED_RESOLUTION`, the level setters and the rest);
- a localisation key defined twice, or a loc file without the BOM or the `l_english:` header;
- a focus referenced by `has_completed_focus`, an AI strategy plan, or `ai_focuses` that no longer exists;
- a mutually exclusive fork with no `ai_will_do` on any side (warning);
- overlapping focus positions after resolving relative positions (warning);
- an `available` block containing a bare variable or flag check with no `custom_trigger_tooltip` (warning).

It should also print the per-tree counts the worker report asks for, so before and after figures come from the same instrument.

## 10. What done looks like

For the whole job: every reachable tree passes the lint with no failures; every family has an audit, a reviewed diff and a report; both ledgers are empty or handed to the human with the remaining items listed; `python _tools/check_generated_content.py` passes; and you can give a table of all families with tier, before and after counts, and open issues. Deliver that table and a short list of the problems that came up repeatedly, since those point at shared systems the team may want to fix at the source.
