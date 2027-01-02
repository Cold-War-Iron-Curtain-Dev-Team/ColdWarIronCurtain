# Economy rework: Phase 2 Finance and Trade

Stay on `econ-ic-rework`. **Current through the work after `77594f2881`, 2026-12-22.** T4 replaced native delivery and compensation with signed deliveries and settlement in domestic money. Native trade stays closed. The Economy Simulation rule and its option Disabled were [retired on 2026-12-29](economy_phase_5_plan.md#disabled-retired); older notes below that mention Full or Disabled describe the state before that. The [current contract and caller map](economy_finance_trade_inventory.md#current-trade-contract) supersede the native instructions in the historical experiments and the spec's baseline description.

**Save policy (approved 2026-12-16): fresh campaigns only.** Saves from earlier economy implementations are unsupported. Do not write migration shims, compatibility aliases or reconstruction for them, and mark breaking commits with `!`. Saving, reloading and continuing a new campaign must still work without duplication, lost balances or corrupted schedules; keep binary reload checks in every runtime fixture.

## Start here

**Resume here, 2027-01-02.** The last growth setting (new methods 0.5, pace 1.5 until 1973 and 1.25 after) is committed but not confirmed by long games.

1. Start `sandbox.sh sway` as a service. One game at a time, no edits to mod files meanwhile. For 1949 and then 1980: `growth_sources.py build DIR --years 11 --start YEAR`, `STEAM=1 sandbox.sh go NAME DIR -hands_off -start_tag=USA -start_speed=5`, `growth_sources.py report LOG --tag USA` (about 47 minutes each). `~/b20/long.sh p3` does both.
2. Expect about 4.8% from 1949 (target 4.4 to 5.0; a run stopped after seven years gave 4.80 points a year, the setting before 4.91 over the same years), 3.3% from 1980 (2.9 to 3.5) and about 2% for the USA from 1980; no negative cash. Put the figures in [the table](economy_phase_4_plan.md#education-and-growth-tuning).
3. Repeat `state_baseline.py` at both starts (0 differences), then run all `test_*.py`; neither has run since the last setting. A reload of the new education has not been tested.
4. See in play: the literacy and HDI tooltips, and the HDI needed on the state development panel.
5. Delete `~/b20`. Then polish: the [final GUI polish](economy_industrial_capacity_spec.md#102-final-gui-polish) and whatever else is open.
6. **Last of all**, and only when everything is polished: merge `development-branch` (37 conflicts in a trial; check `e252bac6b34d`, `31e22a4b952a`, `1f91b007a6de` and `63396b684af5`).

**Phase 5, 2027-01-01.** All steps, 0 to 8, of the [Phase 5 plan](economy_phase_5_plan.md) are live: the Disabled rule is gone, the [Industry panel](economy_phase_5_plan.md#capacity-book-live) shows capacity, and all factories form [one pool](economy_phase_5_plan.md#one-pool-live) with an arms target, and [households](economy_phase_5_plan.md#households-first-live) hold only factories that have materials. [Public works](economy_phase_5_plan.md#public-works-live) build infrastructure without factories. [Capacity follows the economy](economy_phase_5_plan.md#capacity-follows-the-economy-live): a state's factories count more as its productivity grows. [Mines and wells](economy_phase_5_plan.md#mines-and-wells-live) draw on a deposit in the state. [Steel and coal](economy_phase_5_plan.md#steel-and-coal-live): steelworks need coking coal and power, and coal is traded (item 12). Growth is 4.91% a year from 1949 and 3.17% from 1980, both on target with one run each. [AI and content](economy_phase_5_plan.md#ai-and-content-live): AI countries build what they are short of, and minerals from focuses count against the deposit (after adding one, run `site_grants.py`). With step 8 growth is 5.03% from 1949 over ten years, at the top of its range, and 3.05% from 1980. The education change and the education of 1980 are in, and growth is [tuned again](economy_phase_4_plan.md#education-and-growth-tuning). Licences no longer take civilian factories after a reload. New script files need an entry in `ADDED_SHA256` of `ordinary_finance_census.py`; a reviewed change to a file in `retired_rule.json` needs `retired_rule.py FILE`. Never grant factories with `add_offsite_building`; use the [pool variables](economy_phase_5_plan.md#one-pool-live) and run `ic_grants.py --check`. Next: the steps under Resume here.

**Long-run growth, 2026-12-29.** The world grew too fast after the third year. Schooling counted twice, and all states gained their first development level in the same months. Now a level takes ten years to reach its full output and schooling gained since the start lifts output 40% as much. Eleven years from 1949: 6.0 to 4.9% a year, highest year 8.1 to 6.1%. From 1980: 3.9 to 3.0% ([causes, fix and figures](economy_phase_4_plan.md#long-run-growth)). To see where growth comes from: `growth_sources.py build DIR --years 11 [--start 1980]`, `STEAM=1 sandbox.sh go`, then `growth_sources.py report LOG --tag SOV`.

**Do not forget:** the very last step of the whole rework is the [final GUI polish](economy_industrial_capacity_spec.md#102-final-gui-polish), not started.

**Next session (after 2026-12-28).** Phases 2 and 3 are finished and live. [Phase 4](economy_phase_4_plan.md) is approved; steps 1 (sector books), 2 (output belongs to the state), 3 ([growth has causes](economy_phase_4_plan.md#step-3-growth-has-causes)), 4 ([modernity](economy_phase_4_plan.md#step-4-modernity)), 5 ([first projects](economy_phase_4_plan.md#step-5-first-projects)), 6 ([decades and situations](economy_phase_4_plan.md#step-6-decades-and-situations)), 7 ([farming and export crops](economy_phase_4_plan.md#step-7-farming-and-export-crops)), 8 ([ownership](economy_phase_4_plan.md#step-8-ownership)) and 9 ([remaining branches and world report](economy_phase_4_plan.md#step-9-remaining-branches-and-world-report)) are live. **Phase 4 is complete and playtested: the features are very good. Next is Phase 5: [plan](economy_phase_5_plan.md), approved; engine tests done, the rule Disabled retired. Next is step 1, starting with a mockup of the Industry view.** There is still no newer workbook.

Check starting output with `state_baseline.py`: `build DIR --start 1949|1980`, run it with `sandbox.sh go`, then `check` the log; it must report 0 differences. Resave the figures only when a step changes starting output on purpose.

### Done on 2026-12-22

- Reserve cases pass at 1980 Full and move no X in Disabled at either start, fresh and after binary reload.
- A refused `+1` now shows its cost and the short balance. Real clicks covered refusal for reserves, refusal for cash, acceptance and cancellation.
- Natural 1949 campaigns to July 1950, without and with DLC: no order refused for reserves, no country below 0 X.
- Money printing by released countries and the cause of cash refusals are both confirmed.
- The Swedish Marshall loan is 2.8 D instead of 250. IMF programmes pay 2% of annual GDP at the start and 1% in each of three tranches ([evidence](economy_phase_2_preparation.md#swedish-loan-and-imf-programme-size-2026-12-22)).
- IMF programmes are capped at 20 D. A government that borrows automatically also takes a small working balance, so an empty treasury no longer refuses every order. Prototype Draft 06 is approved; its Reserves page and order list are in the game ([rules and evidence](economy_phase_2_preparation.md#imf-cap-working-balance-and-player-views-2026-12-22)).

### Still open

- Balancing is [done](#balancing-2026-12-26) on three-year runs. So is the four-year 1980 game.

### Standing constraints

- `5e178f944d` cut over delivery and settlement; `d7b729970b` moved manual orders into two columns above the country list; `70e4507202` capped food and nuclear exports and made priority follow live grants. [P0 verification](economy_phase_2_preparation.md#t4-runtime-and-trade-tab-verification) passed on this last revision. The [exploit idea audit](economy_finance_trade_inventory.md#exploit-idea-audit) found no grant path. Leave these ideas dormant.
- Units, FX and commitment rules are agreed and live; the transport model is agreed and live. Do not restore native trade to fill gaps.
- Trade succession is live (2026-12-21): when a country vanishes, its allocated but unbilled trade passes to the annexer or is written off, receivables move once, and a released country starts clean ([policy and evidence](economy_phase_2_preparation.md#re-matching-cost-shadow-ledger-and-trade-succession-2026-12-21)). `trade_settlement.py ledger` replays shadow D/X positions and flags allocations left unbilled. The `on_annexed` debt and sphere cleanup never fires; it is out of scope and unchanged.
- AI raw purchasing is live: one UNS monthly owner re-matches rationed orders against a shared seller ledger ([experiments and contract](economy_phase_2_preparation.md#shadow-fx-and-raw-purchasing-experiments-2026-12-20)). The [monetary policy](economy_phase_2_preparation.md#monetary-accounting-policy-approved-not-implemented) is now live: [cash holds](economy_phase_2_preparation.md#commitments-and-balances-stage-2-live-cash-rules-2026-12-21), [trade and private pools](economy_phase_2_preparation.md#fx-earnings-stage-2-trade-and-private-pools-live-2026-12-21), [loans and aid](economy_phase_2_preparation.md#fx-earnings-stage-3-loans-and-aid-live-2026-12-21), [AI peg exit](economy_phase_2_preparation.md#ai-leaves-a-peg-when-reserves-run-low-2026-12-22) and the reserve limit. Loan service and content deals stay compulsory, so reserves can still go below zero.
- Keep country order within each priority class pending a scarcity review. Before a long AFK run, agree duration, bookmarks and repetitions. Sample monthly demand, free supply, deliveries, export caps, price bounds, shortage streaks by class and country, seller deficits, cash, debt, unmatched legs and close time. No long run or allocation change approved.
- Run `python _tools/economy_check/trade_finance_census.py --compare` and `python _tools/economy_check/ordinary_finance_census.py --compare`. The trade census pins 58 files. Review changes individually before updating any fingerprint; never regenerate the baseline to clear a failure. For engine verification use `trade_runtime.py build DIR [--succession|--commitments]`, `build DIR --reserves [--start 1980]` or `build DIR --natural [--start 1980]`, and `check --mode enabled|succession|commitments|reserves FRESH.log RELOAD.log` from `_tools/economy_check/`.

## Phase 3 engine test, 2026-12-25

Throwaway overlays at the 1949 start, with and without DLC, one binary reload. No gameplay change.

| Question | Result |
|---|---|
| Can script move an exact model? | Yes, by `add_equipment_to_stockpile` with type, producer and design name: a negative amount on the seller, then a positive one on the buyer. Removal stops at zero, so `num_equipment@type` before and after gives the amount really taken. Units in divisions are not touched. |
| `send_equipment` | Not usable. It ignores the model and works on the whole family, oldest first: 60 `medium_tank_chassis_1` sent 50 `medium_tank_chassis_0` and 10 of the requested type. |
| Order terms from saved data | Producer and amount can be variables. Type and design name work through `meta_effect` and scripted localisation. `token:` on an equipment type logs a multiplayer desync warning, so select models by catalogue index. |
| Unknown design name | Adds nothing. Without a name, a removal takes one design only. Script cannot list designs a player made. |
| Producer annexed | Its equipment can still be added and removed. |
| Small amounts | Whole units only; -0.4 removes nothing. |
| Convoys | Neither `send_equipment` nor a negative amount removes them. |
| Vanilla market | With DLC 58 contracts were running after a month. Units put up for sale leave `num_equipment`, so the two systems cannot sell the same unit. |
| Closing it | Zero for `MAX_CIV_FACTORIES_PER_CONTRACT` and the two AI market ratios, and `false` for the three request defaults, gave no contracts in 150 days. The engine still allows one factory per contract, so the player's button must also go. Defines ignore the Economy rule. |

`sandbox.sh` loads DLC only with `STEAM=1`. Every earlier run through that script, calibration included, had no DLC and no vanilla market.

### Contract, approved 2026-12-25

- **Stock.** Signing takes the units out of the seller's stockpile and holds them in the contract. Batches go to the buyer monthly. Cancellation returns what was not delivered.
- **Payment.** Per delivered batch, through the trade settlement, with the next batch held in cash and reserves. A batch the buyer cannot cover is not shipped; three missed in a row end the contract.
- **Interruption.** War or embargo ends it and returns the rest. A vanished party's contract passes to the annexer or is written off, as in trade.
- **Catalogue.** Designs known to script, by index. Player-made designs, ships and convoys are left out of the first version. Contracts sell from stock only; sales from future production come later.
- **Price.** Script has no readable equipment cost, so prices need a table generated from the equipment files. Approved; see below.
- **Vanilla market.** Closed only where the Economy rule is on.

### Vanilla market closure, tested

An AI strategy with `enable = { cwic_economy_enabled = yes }`, `equipment_market_spend_factories` -100 and `equipment_market_for_sale_factor` -100 per equipment category gave no contracts in 90 days with the rule on. Disabled kept 54-66 from day 20. The ids are categories (`infantry`, `armor`, `fighter`), not archetypes; `amphibious`, `ballistic_missile`, `emplacement_gun_ammo`, `land_cruiser`, `missile`, `missile_launcher`, `nuclear_missile`, `sam_missile` and `support_ship` are rejected. The market button sits in a construction row that appears only with a running contract, so nothing needs hiding there; the market screen itself is [covered](#market-screen-and-joint-production-live-2026-12-26). Live in `common/ai_strategy/CWIC_arms_market.txt`.

### Catalogue and prices

- Outside tanks and ships a model is just its equipment type. Tank chassis carry a design name per country; every country's design of one chassis costs nearly the same, so one price per type is enough.
- Approved price: production cost x 10,000 dollars x an age factor. Ground, transports and helicopters: 1 to 1950, 1.5 from 1955, 2 from 1960, 3 from 1965, 4.5 from 1970, 8 from 1975, 15 from 1980. Combat aircraft: 1, 4, 10, 15, 25, 45, 100 for the same years, because the files give every fighter from 1933 to 1985 the same cost of 18.

## Arms contracts, live 2026-12-25

A contract is a trade order (`cwic_trq_*`) with source 7 and item 11, so billing, holds, freight, reserves and succession are those of trade. Two arrays were added to every order: `cwic_trq_mdl` (catalogue model) and `cwic_trq_lft` (units held, not shipped). `cwic_trq_qty` is the monthly batch.

| Part | Where |
|---|---|
| Models, prices, stockpile moves, maker names | generated by `_tools/economy_check/arms_catalogue.py` into `IC_Arms_Catalogue.txt`, `IC_Arms_Catalogue_Triggers.txt` and `IC_Arms_Names_scripted_loc.txt`; `--check` fails when they are out of date. Rerun it after any change to equipment, tank designs or equipment names. |
| Signing, shipping, return, cancelling, offers, AI buying, window data | `IC_Arms_Effects.txt` |
| Who sells to whom | `cwic_arms_access` in `IC_Trade_Triggers.txt`: a trade route, an open port when it goes by sea, no opposing factions, not a communist and a democratic government (Yugoslavia and Finland are exempt; socialist, statist, nationalist, monarchist and fascist governments deal with both), opinion of at least -25 both ways |
| Window | `CWIC_Arms_Market` (`.gui`, scripted GUI, scripted loc, `cwic_arms_market_l_english.yml`), opened from the Trade screen |

- The catalogue has 274 models in 37 families up to 1995. Tank chassis count only where a scripted design exists.
- Offers renew on the 2nd of each month: half of the stockpile (all of it for [surplus](#surplus-and-licences-live-2026-12-26)) above the army's shortfall and a reserve of 10% of its full equipment (50% at war). Only units of the seller's own make: they are taken out, counted and put back, because no trigger reads the maker. A tank taken or added without a design name keeps the country's real design.
- An AI country signs at most one contract a month and holds at most four. It covers its costliest land shortage in about six batches, each within 2% of its free money and reserves. **AI countries do not buy aircraft**: script cannot read how many an air force lacks. Players can.
- Arms shipments are not lost at sea. A lost port makes the contract wait.
- A player's stock is offered only after ticking the box in the window; AI countries then sign without asking.

`trade_runtime.py --arms` covers full delivery, three unpaid batches, embargo, cancelling before and after a batch, annexed buyer and seller, refusal for cash and a request larger than the offer, counted in units on both sides, fresh and after binary reload. In the 1949 run the world signed about 150 contracts from May to September.

## Credit and aid, live 2026-12-25

`cwic_trq_trm` on every order gives the terms of an arms contract: 0 cash, 1 credit, 2 aid. The user approved the terms below on 2026-12-25.

| | Credit | Aid |
|---|---|---|
| Buyer pays | a fifth of each batch and the freight at the close | nothing |
| Rest | lent by the seller when the batch ships: 4% a year, 60 instalments, lender status 13 in the debt arrays | the donor pays sea freight when the batch ships |
| Who | AI sellers, to faction members, subjects and countries they have an opinion of at least 25 of (`cwic_arms_gives_credit`) | AI: USA and USSR, to faction members, subjects and countries on their side in a war (`cwic_arms_gives_aid`). A player can give to anyone it could sell to. |
| Limit | what the buyer owes the seller (all its bilateral loans and credit still to be drawn) up to 2% of the buyer's GDP, and the seller's free money | AI: the army's shortage, a quarter of the allowance per agreement, one agreement at a time. Allowance `cwic_arm_aid`: 0.3% of GDP a year, at most a year's worth. |
| Effect | | opinion +10 (`cwic_military_aid`, two months, renewed by each batch) |

- The loan is drawn at shipment, not at billing, so the cash is there for the bill at the next close and the settlement itself is unchanged. A contract holds only a fifth of its next batch. Later batches join the same loan.
- "On their side": the same side of the communist/democratic divide, or fighting an enemy on the other side, and not at war with the donor's own side.
- Credit and aid stop when the seller would no longer deal with the buyer, for instance after a change of government. After three months without a batch the rest goes back. Cash contracts run on.
- AI countries use credit when cash alone would not cover the shortage in six batches. Below their cash reserve they buy only on credit.
- Aid covers land equipment only when it comes from an AI country, for the same reason as AI aircraft purchases.
- Neither the 0.3% nor the 2% limit binds for most countries: 0.3% of the USA's GDP is about 20 D a year, against arms priced in thousandths of a D. Stock on offer and shortages decide the volume. The balancing pass kept both: arms are priced in dollars of their year, like raw goods.
- Scripted gifts also draw on the donor since 2026-12-26 ([scripted aid](#scripted-aid-live-2026-12-26)).

`trade_runtime.py --terms` covers a loan drawn over three batches and its repayment, credit refused and cut to the limit, a whole gift, one cancelled, one stopped by a new government, aid refused without need, and goodwill, fresh and after reload. `trade_settlement.py` replays loans (ARL) and donor freight (ARF).

## Surplus and licences, live 2026-12-26

The user approved these terms on 2026-12-26.

**Surplus.** A model at least five years older than the newest the seller can build of that kind. It costs 55% of the price, for cash, in one batch. The seller offers all of it above the army's shortfall and reserve, not half. `cwic_arm_new` holds each country's newest model per family (technology, and a design for tank chassis), `cwic_arm_sur` its newest surplus model; both are refreshed monthly with the offers. As aid it counts at its full price.

**Licences.** A licence is an arms contract for one unit with 1000 added to `cwic_trq_mdl`, without freight. It ships the right to build the model (`create_production_license`, `cost_factor = 0`, so no civilian factories), and the fee is billed at the next close.

| | |
|---|---|
| Fee | once: the price of 1,000 units of infantry equipment, 100 of guns, vehicles and tanks, 40 of aircraft and helicopters |
| Models | the licensor's newest of each kind, when newer than what the buyer can build |
| Who | AI countries, to faction members, subjects and countries they have an opinion of at least 25 of (`cwic_arms_gives_licence`). A player does the same after ticking the box for its surplus. |
| Payment | cash, or a fifth down and the rest on arms credit |
| AI buyers | one a year, with 5 military factories, for the costliest land shortage, when the model is 5 years newer than their own best; within six monthly budgets in cash, or else on credit |

Engine facts, tested in game:

- A licence ends only by war with the licensor, and stays ended after peace. An embargo does not end it and no effect does, so a term could not be enforced. That is why the fee is paid once.
- The engine grants nothing, silently, when the licensor has the technology but no design of the chassis: 202 of about 2,980 country and model pairs in 1949, mostly self-propelled guns. `has_design_based_on` does not tell those apart. `cwic_arms_row_batch` therefore grants first and ships and bills only when the buyer holds the licence. The licensor remembers the model in `cwic_arm_nod` and no longer offers it.
- The request in the diplomacy screen is closed with the rule on (`DIPLOMACY_REQUEST_LICENSED_PRODUCTION_ENABLE_TRIGGER`). The 74 licences granted by focuses and events are free and tie up no civilian factories.

`trade_runtime.py --licences` covers the surplus price, single batch and refused credit; a licence in cash and on credit; refusal of a duplicate, a stranger and an empty purse; one cancelled, one held back after a change of government and one without a design, fresh and after reload.

## Market screen and joint production, live 2026-12-26

**Trade screen (2026-12-26).** With the rule on, nothing of the vanilla screen shows any more except its frame. `cwic_trade_page_table` fills the Resources and Consumer tables: produced, bought, sold, used (needed, for goods) and left over always add up. `resource_produced@` is net of our deliveries, so it must never be shown as production. Below the ten goods, one panel has two tabs (`cwic_tov_mode`): orders, and the sellers of one good (`cwic_tsp_k`) with units for sale, price with freight and buttons to buy from that country. Shift-click orders or cancels ten. Quantities on order are yellow while part has not arrived this month (`cwic_tt_wait`, `cwic_tsp_w`) and green once all has. Manual units on the same terms join the waiting order (`CWIC_M1;ADD`). `cwic_trade_page_all` runs daily for human players. The Arms Market button shows only without Arms Against Tyranny; with it, the International Market button opens the same page.

**Market screen.** With the rule on, `cwic_arms_market` covers the vanilla International Market (`parent_window_name = "countryinternationalmarketview"`), so the top-bar button and E open the Arms Market. The vanilla header, close button and "Open Diplomacy" stay usable; clicks on the cover do not reach what is underneath. With the rule off the vanilla screen is untouched. Without Arms Against Tyranny the engine opens Diplomacy instead, so the Arms Market button on the Trade screen stays for everybody.

Both windows show the same `cwic_arms_body` through `parent_scripted_gui`; the clicks run the `cwic_arms_ui_*` effects. Containers ignore `_visible` triggers, so each element has its own. Vanilla static texts show scripted localisation raw, so the header still reads "International Market". A player's offers are refreshed at each month start, and by a tab click or the Trade screen button.

**Joint production.** Terms approved by the user on 2026-12-26.

| | |
|---|---|
| Fee | half the licence fee, in cash or a fifth down on arms credit |
| Owed to the licensor | 60% of the fee's units: 600 infantry equipment, 60 guns, vehicles or tanks, 24 aircraft or helicopters |
| Pace | 25, 3 or 1 a month, from the month after the licence starts |
| Source | the partner's stockpile: its own make first, then the licensor's, then any other. Missing units are billed at the market price. |
| Bonus | licensed production 15% faster while it runs (`cwic_joint_production`) |
| Early end or three missed payments | the units still owed become an arms loan at 4% over five years |
| War, or the licensor breaking off | the rest is written off. A partner that itself embargoes the licensor owes the loan. |
| AI | only when it wants a licence and cannot pay the full fee in cash; one programme at a time, within its one licence a year |

The licence is a row with 2000 added to `cwic_trq_mdl`. Once it is granted, `cwic_arms_joint_start` adds a second row with the same model, `cwic_trq_trm = 3` and the units owed in `cwic_trq_lft`. A loan made inside a finance close is counted in `cwic_ft_obs_inherited`, so the close still adds up.

Engine facts, tested in game:

- `num_equipment@type` counts the stockpile only. New equipment goes to divisions first, so a partner with short divisions pays money instead.
- Units built under licence carry the licensee as producer. Licensed tanks match neither `producer` nor `variant_name`; only a removal without `producer` takes them.
- Production is counted per category (`total_equipment_produced_<category>`), not per model, so the share cannot be tied to what was built.
- AI countries build licensed models without help.

`trade_runtime.py --joint` covers this fresh and after reload. In these runs about six AI countries had joined a programme by August 1949.

## Machinery and technical help, live 2026-12-26

Terms approved by the user on 2026-12-26. Both are arms contract rows with a negative `cwic_trq_mdl`, in the "Industry" view of the Arms Market.

| | Machinery (`-1`) | Technical help (`-2`) |
|---|---|---|
| What arrives | lots; one lot is one civilian factory's building work for that month, wasted if nothing is built | engineers for 24 months |
| Effect | civilian construction faster by lots / factories free for construction, at most double (`cwic_machinery`) | states copy foreign methods as if their education were half as high again, at least 0.25, for the months it ran; growth is kept |
| Price | $50M a lot plus freight, 6 to 24 months | 0.3% of the recipient's GDP a year, fixed at signing |
| Limits | buyer 30% of its civilian factories and at least one lot; seller 10%, from 10 factories, and builds that much slower | one programme per recipient; provider with twice the GDP per head |
| Who | anyone with arms access | the licence circle: faction, overlord, opinion of at least 25 |
| Other terms | a fifth down, 4% over five years, up to 5% of the buyer's GDP (lender status 14, apart from the 2% for arms) | as aid: the donor pays; opinion +10 while it runs |
| AI | three months' bills within a month's surplus, on credit when a year would eat the cash reserve; not while it sells any | pays when a year leaves the cash reserve whole, richest provider first, only from a larger economy. USA and USSR each help three countries they arm, from the 0.3% allowance |

Either side stops without penalty. War, an embargo or a break stops it; loans stay owed. Focuses that send engineers or weapons: see [scripted aid](#scripted-aid-live-2026-12-26).

"Not while it sells any" and "only from a larger economy" were added after the first run: the USA bought three lots while selling 26, and the USSR paid a small country $574M a month.

Engine facts, tested in game:

- `num_of_civilian_factories_available_for_projects` is the factories left after consumer goods. `num_of_available_civilian_factories` is always 0 here.
- A `gridboxType` filled by a scripted GUI list never scrolls: the scroll range comes from the declared size, not from the rows. The offer and contract lists had silently cut off everything past the sixth and third row since they went live. They now move by arrow buttons (`cwic_aw_off`, `cwic_ad_off`). The lists on the Trade screen move three rows per click (`cwic_tov_off`, `cwic_tsp_off`).

`trade_runtime.py --industry` covers cash, credit, both caps, refusals, both ways of stopping, the seller's cost, donor billing and the catch-up result, fresh and after reload. By October 1949 AI countries had signed about 30 machinery contracts and 80 paid programmes of technical help. That is nearly every eligible country, so it raises world growth. The balancing pass kept it: growth stays at or below history.

## Scripted aid, live 2026-12-26

Terms approved by the user on 2026-12-26. `_tools/economy_check/arms_gifts.py` writes everything here into focuses, decisions, events and scripted effects; rerun it after adding a gift, and `--check` fails when one lacks its charge.

| Content | Now |
|---|---|
| Weapon gifts from the USA, USSR, France, Britain and China | The gift line is unchanged, so the recipient always gets the full amount. A hidden charge beside it (`cwic_gift_from_*`) takes the units from the donor's stockpile, its own make first; the donor pays the market price for those it lacked. |
| Weapons a focus calls a purchase, import or sale | The same, but the seller pays nothing for units it lacked (`cwic_sale_from_*`). |
| A player as donor | loses only spare stock (above the army's shortfall and a tenth of its full equipment, half at war) and never pays |
| Scripted licences | still free; the 36 that tied up civilian factories no longer do |
| Technical advisor spirits | also start two years of technical help at the AI donor's expense (`cwic_scripted_help_*`), outside its three recipients and its allowance, when it is twice as rich, deals with the country and none is running |
| Economic aid that builds factories, military advisors | unchanged |

- 1,285 gifts and 396 sales are charged. 282 are left alone: captured or found weapons, starting equipment, weapons from a sixth country, and French operations in Indochina that already debit France. 33 are models outside the catalogue. The lists are at the top of the tool; `--list` prints every site and its treatment.
- The donor is not always the maker: the USA pays for Soviet rifles its focuses hand out. Those corrections are in `GIVER`.
- A gift by type without a number (`infantry_equipment`) is charged as the oldest model of the family.
- A gift to the donor itself or between countries at war costs nothing.
- `ordinary_finance_census.read_many` removes the charges before comparing, so the oracles stay valid.

`trade_runtime.py --gifts` covers stock that is enough, short and missing, a sale, the skipped cases, one USA and one Czech focus as written, and technical help from advisors, fresh and after reload.

## Balancing, 2026-12-26

The user asked for the recommended terms without further questions. One three-year run per bookmark before and after, with DLC (`sandbox.sh calibration 3 1`). The December 23 findings on goods shortages and widespread crises no longer applied before this pass.

| | 1949 before | 1949 after | 1980 before | 1980 after |
|---|---:|---:|---:|---:|
| World cash after three years, D | 3575 | 1977 | 13365 | 5385 |
| Soviet cash, D | 784 | 141 | 5200 | 654 |
| World growth, % a year | 3.5 | 4.7 | 3.1 | 3.1 |
| USA growth, % a year | 2.1 | 3.3 | 2.7 | 2.7 |
| Countries at crisis level 1, first month | 48 | 9 | 97 | 54 |
| Basic goods orders not met, % | 8.6 | 15.1 | 0.6 | 5.6 |
| Basic goods coverage, % | 93.7 | 93.2 | 98.1 | 98.3 |
| Food price at the end (start 0.50) | 0.19 | 0.37 | 0.34 | 0.44 |
| Chromium price at the end (start 10) | 10 | 10 | 19.6 | 12.9 |

| Rule | Where |
|---|---|
| Each year an AI country spends half its cash above 5% of GDP on repaying domestic debt. It runs the rest down over three years by cutting taxes: up to twelve levels instead of three, down to level 2 instead of 4 while it holds over 10% of GDP. | `cwic_ai_fiscal_rule`, `cwic_ai_repay_domestic_debt` |
| A money grant is at most a tenth of the recipient's yearly GDP, but at least 1 D. Loans set `cwic_money_full = 1` before `cwic_change_money`. Payers of a fixed transfer pay the same limited amount: USSR to KPA, SAU to JOR, SYR and KOR, WGR to ISR, and the Arab League vote. | `cwic_change_money` |
| Printed money: 0.3, 0.8 or 2% of GDP, at most the old 2, 6 or 15 D | `IC_Inflation_Effect.txt` |
| Goods one decade behind no longer cause crisis level 1 | `cg_outdated_free` |
| Basic and durable goods keep a quarter of the planned output without materials, not half. Probably why more orders go unmet; not tested separately. | `cg_floor_base` |
| Raw prices follow half the swing in the share sold, and the usual share drifts 3% a month toward the current one | `cwic_update_world_resource_market` |
| Growth per state from education, infrastructure, investment, stability and the gap to the leader | `cwic_growth_inputs`, `cwic_state_grow` |

A four-year game from 1980 confirms this: Soviet cash peaked at 824 D and ended at 611, world cash ended at 4964 against 5101 at the start, at most one country a month in the sample was at crisis level 2 or more, and unmet basic goods orders stayed between 6% and 15% a year. US cash fell from 1094 to 153 D after October 1982, when scripted content cut personal taxes; the yearly rule only answers in January.

Three CAM focuses and one SWE focus that promised $100 million without paying it now pay 0.1 D.

Kept as they were: arms prices, the 0.3% and 2% arms limits, and technical help. The money-printing limit came after the calibration runs; `--gifts` checks it and the grant limit. The censuses compare these files as they were at `a4e28fa467` as long as their contents match `BALANCE_SHA256`.

## Finance migration record

**Phase 2A offline checks implemented.** Read [replay instructions](economy_finance_trade_inventory.md#production-recorder-cwic_ft1), [offline evidence](economy_phase_2_preparation.md#phase-2a-offline-reconciliation) and the [Finance queues](economy_finance_trade_inventory.md#finance-and-exceptions). Run `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`. No retained runtime logs. Keep `econ-ic-rework`.

**Recorder retained.** [Seven controlled reloads](economy_phase_2_preparation.md#controlled-neutrality-follow-up) found no reproducible recorder-caused mutation. No correction or repeat investigation without new evidence. This was not a clean-load or universal equivalence result. Keep CWIC_FT1 for controlled closes; measure off-pulse actions directly.

**Phase 2B:** read the [Finance contract](economy_finance_trade_inventory.md#phase-2b-domestic-spending) and [DDR evidence](economy_phase_2_preparation.md#phase-2b-east-german-cards). All 262 DDR rows share one preview and execution contract. Strict PP and treasury surplus, non-consuming disabled rows 18/66/67 and fresh campaigns only are approved. No remaining card purchases use automatic borrowing.

**Special projects migrated.** Read the [classification](economy_finance_trade_inventory.md#phase-2b-special-project-outcomes) and the [engine and runtime evidence](economy_phase_2_preparation.md#phase-2b-special-project-outcomes). 398 paid options use strict elective spend; when unfunded they take the approved setback, never a loan. N1 test stand a is the only remaining compulsory `cwic_change_money` call in special projects. `python _tools/economy_check/special_project_census.py --compare` checks the worktree against the `57a001e474` oracle; `special_project_runtime.py build|check` rebuilds and checks the in-engine fixture. Runtime evidence needs the Steam-connected sandbox with Gotterdammerung logged active. Forcing `complete_prototype_reward_option` on an idle project crashes the game.

**MLA/VIE migrated.** See the [Finance inventory](economy_finance_trade_inventory.md#phase-2b-conflict-financing-mlavie) and [runtime evidence](economy_phase_2_preparation.md#conflict-purchase-verification). Run `python _tools/economy_check/conflict_finance_census.py --compare` against `d2976ac85c`. `conflict_finance_runtime.py build DIR` and `check --mode enabled|disabled FRESH.log RELOAD.log` exercise the purchase boundaries. The AI loop and duplicate description selector remain separate content defects.

**Environment migrated.** See the [classification](economy_finance_trade_inventory.md#phase-2b-environment-spending) and [runtime evidence](economy_phase_2_preparation.md#environment-implementation-and-runtime-evidence-2026-12-16). The ten land/water campaign tiers pay with strict elective spend after a PP and running-campaign recheck; the dead religion duplicate is deleted. Run `python _tools/economy_check/environment_finance_census.py --compare` against `62e6a99a4f`; `environment_finance_runtime.py build DIR [--disabled]` and `check --mode enabled|disabled FRESH.log RELOAD.log` exercise the boundaries. The Disabled frozen counter remains a reported rule defect.

**Religion campaign migrated.** See the [classification](economy_finance_trade_inventory.md#phase-2b-religion-campaign) and [runtime evidence](economy_phase_2_preparation.md#religion-implementation-and-runtime-evidence-2026-12-17). The confirm rechecks selection, eligibility (shared `religion_campaign_target_allowed`) and running campaign, recomputes the price and refuses a changed one, then pays with strict elective spend before PP and mission; entry clicks and Exit clear the selection. ROOT pays for sphere states. The Sunni missionaries grant is unchanged. Run `python _tools/economy_check/religion_finance_census.py --compare` against `af97e64201`; `religion_finance_runtime.py build DIR [--disabled]` and `check --mode enabled|disabled FRESH.log RELOAD.log` exercise the boundaries. The Disabled frozen counter remains a reported rule defect.

**Ordinary spending classified; batch 1 migrated.** See the [census and batches](economy_finance_trade_inventory.md#phase-2b-ordinary-spending-focuses-events-decisions) and the [batch 1 evidence and proposal](economy_phase_2_preparation.md#phase-2b-ordinary-spending-batch-1-space). `python _tools/economy_check/ordinary_finance_census.py` accounts for all 586 literal `cwic_change_money` calls against `64710ea523` (496 ordinary, 90 in other queues) plus 412 pass-through wrapper calls: 908 posting sites, of which 624 debits and 284 receipts. Batch 1 (three space launches, the joint-mission event) is migrated as approved: strict launch gates in both modes, rewards only when paid, an unfunded join resolves as the decline, AI weight 0 at or below .5 D. Run `ordinary_finance_census.py --compare` against `64710ea523`; `space_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled [--no-clicks] FRESH.log RELOAD.log` exercise the boundaries ([evidence](economy_phase_2_preparation.md#batch-1-implementation-and-runtime-evidence-2026-12-17)).

**Batch 2 split; 2a classified.** See the [split and 2a classification](economy_finance_trade_inventory.md#phase-2b-batch-2-elective-decision-purchases) and the [runtime probes and proposal](economy_phase_2_preparation.md#phase-2b-ordinary-spending-batch-2a-rgo-development). Batch 2 (266) = 2a RGO development 74, 2b VIE 50, 2c JAP 39, 2d generic and influence 32, 2e country decisions 71; `ordinary_finance_census.py --rows --batch 2a` and `--rgo` reproduce it. Probes: the AI respects a strict `custom_cost_trigger` on a global tier price; a decision cannot remove itself from its own `complete_effect` (`remove_effect` still runs, `fire_only_once` consumed).

**Batch 2a migrated as approved (2026-12-17).** All 74 RGO development decisions use a strict `custom_cost_trigger` at their price term with tier cost texts (`_blocked`/`_tooltip` variants included), `cwic_try_elective_spend` in `complete_effect` with the paid-only body, and a duration guard on `remove_effect`. `ordinary_finance_census.py --compare` covers batches 1 and 2a; `rgo_finance_runtime.py build|check` (removed 2026-12-31 with the decisions) passed in Full and Disabled, fresh and binary reload, including human clicks ([evidence](economy_phase_2_preparation.md#batch-2a-implementation-and-runtime-evidence-2026-12-17)). 510 literal `cwic_change_money` calls remain. Batch 1 space cost texts lack `_blocked` variants (reported, not changed).

**Batch 2b migrated as approved.** `ordinary_finance_census.py --vie` gives the [50 VIE oracle purchases](economy_finance_trade_inventory.md#batch-2b-vie-decision-purchases-50). Both literal purchases now use .5 D: the engine read ±.499999 as ±4.99999 D. Do not copy that token. The separate Huu grant and 72 conflict GUI branches are unchanged. `--compare` covers batches 1, 2a and 2b; 508 literal calls and 356 `add_money_with_tooltip_effect` calls remain. `vie_finance_runtime.py build|check` exercises the [VIE cases](economy_phase_2_preparation.md#batch-2b-implementation-and-runtime-evidence). Space cost variants fixed separately in `08961a21c4`.

**Batch 2c migrated as approved (2026-12-17).** Classification: `ordinary_finance_census.py --jap` gives the [39 JAP oracle purchases](economy_finance_trade_inventory.md#batch-2c-jap-decision-purchases-39): 11 ungated national projects (literal, AI base 1), 9 keiretsu gated at the price in `available` on `JAP.currentMoney` (literal), 19 Income Doubling decisions (wrapper; 15 cost triggers at a tenth or hundredth of the price, read as a unit error; seven name undefined cost strings; no AI weight). Integer prices, no PP, no duplicates. A fresh Full probe saw the AI buy all eleven national projects at 1 D, borrowing each shortfall, and take no Income Doubling decision in 26 days at 1 or 200 D. Income Doubling expiries reach development grants of about 9 D per call once the index saturates; keep them separate. See the [proposal and approval choices](economy_phase_2_preparation.md#batch-2c-approval-choices).

All 39 now use strict cost triggers at the price on ROOT, one elective spend before the paid body and dedicated payment flags on 38 timers; new JAP cost strings; AI weights and development grants unchanged. `--compare` covers batches 1, 2a, 2b and 2c; 488 literal and 337 `add_money_with_tooltip_effect` calls remain. `jap_finance_runtime.py build|check` passed Full and Disabled, fresh and binary reload, including human clicks ([evidence](economy_phase_2_preparation.md#batch-2c-implementation-and-runtime-evidence)).

**Batch 2d migrated as approved: MAL only.** `ordinary_finance_census.py --influence` joins the [32 oracle rows](economy_finance_trade_inventory.md#batch-2d-mal-and-foreign-investment-32). All 20 MAL balance purchases require a strict cash surplus and recheck PP before spending; only paid actions take PP and award effects. `--compare` and `mal_finance_runtime.py build|check` cover the migration ([Full and Disabled, fresh and binary reload](economy_phase_2_preparation.md#batch-2d-implementation-and-runtime-evidence)). 468 literals and 337 wrappers remain. The 12 hidden investments are deliberately dormant: they reject encoded state IDs and price against a shared global target. Do not enable or migrate them without separate approval.

**Batch 2e migrated as approved.** All 71 sites in 70 country decisions require a strict cash surplus, recheck PP and targets before spending, and pay PP and rewards only when funded; delayed rewards and the three former native CIC/consumer-goods burdens are paid-only ([inventory](economy_finance_trade_inventory.md#batch-2e-country-decisions-71-sites-70-decisions), [Full and Disabled evidence](economy_phase_2_preparation.md#batch-2e-implementation-and-runtime-evidence)). `ordinary_finance_census.py --compare` covers all approved batches; `country_finance_runtime.py build|check` exercises the boundaries. 425 literals, 311 wrappers and 3 PRC wrapper calls remain. Fresh campaigns only.

**Batch 3 migrated as approved (2026-12-18).** The 14 live elective event options hide the paying option unless `currentMoney > price`, spend once with `cwic_try_elective_spend`, and run the free option's outcome when an answer arrives unfunded ([inventory](economy_finance_trade_inventory.md#phase-2b-batch-3-elective-event-options-20), [Full and Disabled evidence](economy_phase_2_preparation.md#batch-3-implementation-and-runtime-evidence)). The four flavour news options moved to batch 5 (now 30); the two sell-tech events stay dormant. `--compare` covers batch 3; `event_finance_runtime.py build|check` exercises it. 421 literals, 302 wrappers and 2 PRC wrapper calls remain. Next: batch 6, then 7, 4, 5. Batch 2 is complete apart from the 12 dormant investments; do not activate them without separate approval.

**Batch 6 migrated as approved (2026-12-18).** The eight US Congress bills remain compulsory: introduced automatically, charged once on passage only (exact funds pay to zero, shortfalls borrow), with Food for Peace's missing passage preview added and passage-only wording in the Congress summaries. CAM's Indigenous Units order pays .5 D at activation with strict surplus and delivers on expiry only with its paid flag ([inventory](economy_finance_trade_inventory.md#phase-2b-batch-6-decision-obligations-9), [Full and Disabled evidence](economy_phase_2_preparation.md#batch-6-implementation-and-runtime-evidence)). `--compare` covers batch 6; `obligation_finance_runtime.py build|check` exercises it. 421 literals, 302 wrappers and 2 PRC wrapper calls remain. Next: batch 7, then 4, 5.

**Batch 7 migrated as approved (2026-12-18).** The 16 paid VIE faction GUI rows (ten projects, six courts) spend once with `cwic_try_elective_spend` at their actual price (203/603 cost 7 D). They require a strict cash surplus and PP at least the debit, checked by one shared trigger at preview and on click that also validates the window, index, faction, row state and cooldown. The cooldown, PP, flags and rewards apply only when paid. FRA's office-park focus payment stays a compulsory 100 D ([inventory](economy_finance_trade_inventory.md#phase-2b-batch-7-vie-faction-purchases-and-fra-17), [Full and Disabled evidence](economy_phase_2_preparation.md#batch-7-implementation-and-runtime-evidence)). `--compare` covers batch 7; `sect_finance_runtime.py build|check` exercises it. 421 literals, 286 wrappers and 2 PRC wrapper calls remain. Next: batch 4, then 5.

- Before migrating any family, account for every call, price, scope, prerequisite and reward, including repeatable and random branches. Preserve grants and compulsory financing. Get approval for changed choice availability, fallback outcomes and exact-funds rules. For elective choices test preview and execution after funds change, strict boundaries, duplicate resolution, rewards and ledger in Full and Disabled, AI and human selection, binary reload and the next close.
- **Batch 4 done (fresh campaigns).** 17 selection orders are strict funded starts (pay once at selection, paid flag consumed on delivery, 7-day refusal lock, invalidation overrides removed from PDG/SWE/SAU); 193 completion and two bypass obligations stay compulsory; 33 held sites untouched ([inventory](economy_finance_trade_inventory.md#phase-2b-batch-4-focus-costs-245), [Full and Disabled evidence](economy_phase_2_preparation.md#batch-4-implementation-and-runtime-evidence)). `--compare` covers batch 4; `focus_finance_runtime.py build|check` exercises it. Do not normalize six-decimal PRC prices from the TSV.
- **Batch 5 done (fresh campaigns).** 25 compulsory event postings kept; the five paying options of KMT_50s_Mainland.25, sov_jvs.5 and Ollenhauer57.4, whose other option receives money, follow the batch 3 rule ([evidence](economy_phase_2_preparation.md#phase-2b-ordinary-spending-batch-5-compulsory-events)). `--compare` covers batch 5; `receiving_event_runtime.py build|check` exercises it. Dormant Soviet purchase events stay untouched.
- **Investments hardened, still hidden (2026-12-19).** The 12 `Invest_in_*` decisions take a per-buyer quote, foreign targets only, pay with strict elective spend and lapse if the target changes owner ([details](economy_phase_2_preparation.md#phase-2b-ic_influence-investments-hardened-still-hidden)). Engine probe passed in Full and Disabled (quote, strict gate, foreign/stale tests, payment, owner-checked delivery); un-hiding, which needs separate approval.
- **Paired transfers done (fresh campaigns).** [56 oracle legs in 27 outcomes](economy_finance_trade_inventory.md#phase-2b-paired-and-imposed-transfers): seven Soviet decisions and three event options use strict elective payment. Both League splits conserve the total, compulsory pairs check cash parties, and the two unequal pairs and CHI debit stay unchanged. See [runtime evidence](economy_phase_2_preparation.md#phase-2b-paired-transfers). Run `ordinary_finance_census.py --compare` against `64710ea523`. Counts: 386 literal `cwic_change_money`, 282 `add_money_with_tooltip_effect`, 2 `PRC_50s_spend_money_tt`.
- **Loans, restructuring and intervention (fresh campaigns).** [Inventory](economy_finance_trade_inventory.md#phase-2b-loans-restructuring-and-intervention) and [engine probes](economy_phase_2_preparation.md#phase-2b-loans-restructuring-and-intervention). Finance quotes are private to the borrower. Payoff remains inclusive; sponsored relief requires a strict surplus. Preserve the 77 content loan calls and existing lender policy. Scheduled credits and subsidy debits use borrower/recipient amounts captured before changing scope. Use `cwic_service_paid` for realized service after the close, not a later recomputed projection. Intervention tracks requested, paid and unmet X. `ordinary_finance_census.py --loans` lists callers; `--compare` includes the new contracts. Counts remain 386 / 282 / 2.
- **Trade history.** [T1–T3 inferred receipts](economy_phase_2_preparation.md#phase-2-trade-t1t3-requests-inferred-receipts-and-exclusive-settlement) preceded the [embargo index correction](economy_phase_2_preparation.md#embargo-index-defect-and-t4-approval-2026-12-19) and the [signed delivery experiment](economy_phase_2_preparation.md#t4-signed-delivery-gate-2026-12-20). T4 replaced inference. Keep investments hidden, preserve grants and Disabled freeze, and do not infer an X commitment from D lending.

## Retained evidence and sandbox reference

The following notes preserve the experimental controls, not instructions to rerun them. [Preparation](economy_phase_2_preparation.md) holds the full historical record.

## B20 result: one dispatch, two buyers, two productive closes

[Three short 1949 starts](economy_phase_2_preparation.md#b20-shared-steel-lots). Both paid registration orders produced five Singapore and two Kuwait basic goods in July and again in August. One June US steel left 0.58 in seller inventory after 0.42 applied. Buyer payments equalled US receipts of 0.00420 per run. US basic output matched the no-dispatch control. This proves carry in the fixture, not recovery into native production or fair rationing.

The disposable overlay used B17 B. At first pool sync restore the old US dispatch cost before applying its replacement, reserve the unit only once, and cap combined buyer shares at opening inventory. At the recipe debit reduce seller inventory by actual imported use, exclude it from domestic holds and guard payment by close and buyer. Keep forecasts separate from withdrawals.

## B19 result: pay for use, share the lot

[Two 1949 starts and one reload](economy_phase_2_preparation.md#b19-settlement-on-application-under-a-one-unit-offer). KUW won in both orders, used 0.06 steel for two goods in July and September and left 0.94 recorded for the USA each time. SGP got nothing. The paid arm transferred 0.00060 each productive close, never twice. August interruption and September retry reconciled through reload. The offer was capped, not the seller's physical stock.

Reload shortcut: copy the day-75 save into scratch `save games`, set `filename` in scratch `continue_game.json`, launch with `-continuelastsave -force_text_save` instead of hands-off, and verify mount, date and counter before accepting evidence. The B19 overlay was disposable.

## B18 result: deliver to the household pool

[B18 evidence](economy_phase_2_preparation.md#b18-household-material-receipts). Both free allocation and paid monthly bundles restored Singapore and Kuwait from zero to full final basic coverage at both starts. The USA supplied every tested dispatch. The 1980 output gap reversed in the allocation repeat; seller safety under scarcity remains open. No gated checkpoint showed native routes or lent CIC.

Balanced cash did not make the purchase efficient. In the first 1949 contract run, 136 payments transferred 0.544, but 63.36 steel and all 136 units each of aluminium, oil and tungsten exceeded same-close recipe use. Keep delivery separate from consumption. Neither the 1949 B/F solvency ranking nor B17's zero idle holds held consistently. Retain 70% as a comparator, not a calibrated floor.

## B17 result: basic first, construction floor

[B17 evidence](economy_phase_2_preparation.md#b17-basic-first-orders-over-three-years): ten isolated 1095-day sessions. Arm B priced input-feasible orders each close, gave basic goods first claim on 30% of civs and split the rest pro rata. It locked by accumulator and recomputed orders 14 days after each close.

- Against the 50% ceiling: world basic coverage within 1–3 points, USA, Canada and Sweden at 100%, and India at 74–81% against 100%. B also staffed 8–11% more construction, completed 10–16% more projects and held 22–26% fewer civs.
- Against the 20% ceiling: seven to eight points more world coverage for 4–6% less construction staffing.
- No idle holds; G and F left 4–12. Accumulator balances stayed under 0.1 IC-month per country with no drift. Mid-month recomputation only trimmed orders slightly; no sampled country lost inputs mid-month.
- Singapore and Kuwait: zero coverage for three years in all gated arms, 98–100% live.
- 1949 single runs: USA cash dipped to −206 (B) and −218 (G) but not in F or live, and Sweden borrowed in B and G. Repeat before attributing.
- Timing: no arm differed beyond run-to-run spread (repeat F 703–731 ms/day against 576–592).

This remains an imposed AI rule in a disposable overlay, not a Q7 controller or production behaviour.

## B16 result: size orders from inputs

[B16 evidence](economy_phase_2_preparation.md#b16-input-feasible-household-orders): 36 isolated 138-day sessions at both starts. B12b gates, the B14 single charge and the B11 hybrid were active in every arm except live. Each close, the order was the lesser of demand and input-feasible units, priced in points at that close's power factor. Recomputing it released orders whose inputs had gone. This is an imposed AI rule in a disposable overlay, not a Q7 controller or production behaviour.

- Single (20% fixed) left 40–44 civs in 28–32 countries reserved for nothing at every close. Feasible orders had none after the first close.
- Same 20% ceiling: USA staffing unchanged (213), more basic goods and higher coverage than Single. 50% ceiling: about 95% coverage for the USA, Canada and Sweden, but world staffed construction fell 24% (1949) and 19% (1980) against Single.
- Recovery: an order appeared at the first close after materials arrived, goods followed at the next close, and release came at the first close after they left (14–25 idle days). Rounding Singapore's 0.225 IC order up took its only civ for 61 days. An accumulator delivered the same goods without stopping construction but left 0.18–0.48 IC-months unsettled.
- Funded public works raised Singapore's infrastructure from two to six with no construction factory. Gated runs had zero export routes and zero lent CIC at every checkpoint.
- Timing stayed within run-to-run noise: 575–638 ms/day over 104 steady days, closes 988–1105 ms. Two slow 1980 first windows did not reproduce in repeats.

Open: ceiling and priority rule, release inside the month, settlement of accumulator balances, startup demand calibration without the legacy estimator, human and Assisted controls, and campaigns longer than 138 days.

## B14 result: charge households once

[B14 controls and conversion inventory](economy_phase_2_preparation.md#b14-consumer-goods-deductions-and-usable-capacity). Compare fresh starts with both native minima and all expected-value sources neutralised together. With 12 civs staffed and none free, the old 10% add-back still issued 50 points. Pass only reserved IC to the monthly owner. Keep fractional IC, fractional points and prior material holds separate. Repeat the zero, scarce and supplied controls before timing. Do not give the AI the test supply grants.

[B13 queue and public works controls](economy_phase_2_preparation.md#b13-factory-independence-and-public-works). Use signed changes against separate held counters. Preserve outside grants, 5% monthly carry and immediate demobilisation. Compare saved assignments and work across the whole queue: law readings changed without staffing changing, and the lead project can be saturated. Track state output separately. Test observer AI and player delegation separately; record missing controller functions as gaps, not successful automation.

## B12b result: keep native settlement

[B12b evidence and caller inventory](economy_phase_2_preparation.md#b12b-purchase-gates-and-whole-unit-receipts). Test fresh starts only for the proposed replacement. Gating twelve script sites and applying B6 on startup still allowed pre-pulse coal orders. Neutralising ordinary and subject offers exposed a separate Philippine light-metal sale to the USA. Removing targeted access too blocked the tested orders without global define changes. Scripted releases bypassed the tested hooks. Preserve preferential rights in the replacement; do not ship blanket suppression. An old Malayan route retained three CIC through the February close.

The signed bridge rounded 2.66664 units to three. Applying two and recording 0.66664 separately reconciled escrow through reload, but one existing deficit absorbed a unit before it reached a line. Require a consumer receipt, rules for remainders and interrupted cargo, and combined settlement and access trials before cutover. Do not count a national resource delta as delivery. B13 does not depend on solving this.

## B11 comparator

Carry the [hybrid comparator](economy_phase_2_preparation.md#b11-electricity-across-monthly-closes) forward. Leave native factory power alone. Remove only electricity caps and debits in the four CG recipes. Scale the common points rate once by `0.8 + 0.2 × energy_ratio` before rounding. Do not add a second construction or production modifier. The coefficient is not final. Keep metallurgical fuel separate. The frozen grid hid Sweden's deficit and left native AI seeing surplus.

At both bookmarks repeat B6 offer and subject suppression, disable the scripted CG buyer and reverse only recorded compensation. Check `resource.1250`, `cwic_trade_civ_neutrality` and the monthly owner. Compare with automatic buying restored. Save on close morning as well as the next day: in August 1949 the hybrid buyer created 50 routes lending 222 CIC for zero delivered goods. Count actual route records, not just displayed offers or later imports. Track stock and debits before clamps: even without electricity recipes, steel and aluminium floors can spend more than is available. Reject negative supply and recalculate any shock when local production changes.

## Rebuilding the test environment

**Current procedure:** use the launcher below with headless Sway. Never start or stop Steam. The game also runs without a Steam session, but then no DLC is active; that is enough for trade and FX fixtures and not for DLC content. Verify the nested display and match the scratch profile inode under `/proc/<pid>/root` before input. Use binary saves, not the older text-save instructions below. Check `HOI4bin`, the restored date and counter. At 1280×720, if the country intro is present, dismiss it with XTEST at (651,627) and press Space to resume. A manual save may reopen without the intro; inspect first. Stop only verified sandbox processes.

`_tools/economy_check/sandbox.sh` packages this launcher with Sway, run-to-done, reload, `fixtures` (build, fresh, reload and check the default, sea, commitments and succession cases) and `natural` (both starts plus goods and account checks); `sandbox.sh` with no argument prints its usage. Launcher used on 2026-12-22, as `run.sh NAME OVERLAY [hoi4 args]`. It assumes Sway on `:1`; check the socket first.

```bash
#!/bin/bash
set -e
N=$1; O=$2; shift 2
G="$HOME/.local/share/Steam/steamapps/common/Hearts of Iron IV"
REAL="$HOME/.local/share/Paradox Interactive/Hearts of Iron IV"
R=$HOME/b20/$N; mkdir -p $R/{profile/mod,home,rt,cache,tmp}; chmod 700 $R/rt
if [ ! -e $R/profile/settings.txt ]; then
  sed -E 's/size=\{ x=[0-9]+ y=[0-9]+ \}/size={ x=1280 y=720 }/;s/gui_scale=[0-9.]+/gui_scale=1.0/;s/fullScreen=\w+/fullScreen=no/;s/vsync=\w+/vsync=no/;s/multi_sampling=[0-9]+/multi_sampling=0/;s/shadows=\w+/shadows=no/;s/save_as_binary=\w+/save_as_binary=yes/' "$REAL/settings.txt" > $R/profile/settings.txt
  [ -e "$REAL/pdx_settings.txt" ] && sed -E "s/[0-9]+x[0-9]+/1280x720/" "$REAL/pdx_settings.txt" > $R/profile/pdx_settings.txt
  cp "$REAL/mod/Cold_War_Iron_Curtain.mod" $R/profile/mod/
  { cat $O/descriptor.mod; echo "path=\"$O\""; } > $R/profile/mod/trr.mod
  echo '{"enabled_mods":["mod/Cold_War_Iron_Curtain.mod","mod/trr.mod"],"disabled_dlcs":[]}' > $R/profile/dlc_load.json
fi
DEV=(); for d in /dev/dri/renderD128 /dev/nvidia0 /dev/nvidiactl /dev/nvidia-modeset /dev/nvidia-uvm /dev/nvidia-uvm-tools; do DEV+=(--dev-bind $d $d); done
exec env -i HOME=$R/home XDG_RUNTIME_DIR=$R/rt XDG_CACHE_HOME=$R/cache DISPLAY=:1 SDL_AUDIODRIVER=dummy LD_LIBRARY_PATH="$G" PATH=/usr/bin:/bin LANG=C.UTF-8 __GL_SYNC_TO_VBLANK=0 __GLX_VENDOR_LIBRARY_NAME=nvidia \
  bwrap --ro-bind / / --dev /dev --proc /proc --bind $R $R --bind $R/tmp /tmp --ro-bind /tmp/.X11-unix /tmp/.X11-unix "${DEV[@]}" --bind $R/profile "$REAL" --chdir "$G" --die-with-parent -- "$G/hoi4" "$@"
```

- **GPU.** `pdx_settings.txt` overrides `settings.txt`; without the rewrite above each game renders at the host resolution. On 2026-12-22 a third game start on the NVIDIA card failed with `NV_ERR_NO_MEMORY`, and every later start crashed in `libnvidia-glcore` before loading the mod. The AMD card still worked: pass only `/dev/dri/renderD129` and `/dev/dri/card0`, with `__GLX_VENDOR_LIBRARY_NAME=mesa` and `vblank_mode=0`. Two games side by side then took about 11 minutes for 410 days.
- **Hangs.** Two games side by side on the NVIDIA card hung three times on 2026-12-30 (`drm_syncobj_array_wait_timeout`, no log lines, once before the mod loaded). Run them one after another, and check that `game.log` still grows.
- **DLC.** With Steam already logged on, add `--ro-bind $HOME/.steam $R/home/.steam --bind /dev/shm /dev/shm` after `--dev /dev` and expect `Active DLC Count: 36`.
- **Human control.** `-start_tag` without `-hands_off` never draws the interface. Reload a hands-off checkpoint with `-continuelastsave` and no `-hands_off`; the game starts paused at speed 1. Capture with `grim`; `import` fails on this Xwayland. Headless Sway has no pointer: send clicks through XTEST (`libXtst`), not `swaymsg seat cursor`. `--die-with-parent` ends the game when the launching script exits.
- Fresh run: `-hands_off -start_tag=USA -start_speed=5`. Reload: `-hands_off -continuelastsave -start_speed=5`, after deleting autosaves and pointing the profile's `continue_game.json` at the checkpoint (`title`, `desc`, `date`, `filename`, `is_remote`).
- Create Sway's private runtime directory before starting it; it exits otherwise. Copy `game.log` before relaunching. A reload log that starts on day 1 is a fresh start, not a reload.

The previous overlays, logs and saves were disposable and removed. Do not assume shell functions or Python state survived. Use the installed HOI4 1.20 game under `~/.local/share/Steam/steamapps/common/Hearts of Iron IV` and a separate temporary root per run. **`-userdir` and changing HOME alone did not isolate the real profile.**

- Use headless Sway with Xwayland, private runtime directory (0700), `WLR_BACKENDS=headless`, `WLR_RENDERER=pixman` and a 1280×720 output. Read the allocated X display from the Sway log. Copy only settings and the CWIC descriptor into the scratch profile. Enable CWIC followed by a dependent overlay in scratch `dlc_load.json`. Replace only `tests` and `common/bookmarks` there. Use the original `the_gathering_storm.txt` for 1949 or `1980.txt` with `NDefines.NGame.START_DATE = "1980.1.1.12"` for 1980.
- Run from the game directory using bubblewrap: read-only `/`, private `/dev` and `/proc`, writable scratch root, and **bind the scratch profile over the real absolute `~/.local/share/Paradox Interactive/Hearts of Iron IV` path**. Use private HOME, cache and runtime, unset host Wayland/Sway variables, use the nested DISPLAY, dummy audio and game library path. Launch `hoi4 -hands_off -start_tag=USA -start_speed=5 -force_text_save`. Verify the profile inode under `/proc/<pid>/root` matches the scratch profile. Never launch unisolated or stop unrelated game processes.
- In the overlay use `on_daily_USA` for a day counter and per-country logs. Instrument the actual monthly owner in country scope; `ROOT` inside a USA loop is not the sampled country. Day 1 is the bookmark date; the June/February close previously read day 9/31 before the daily increment. Key by date and marker. Use test cases with `success = { always = no }` and `fail` on selected USA counter values to generate deliberate `TEST_FAIL_*.hoi4` plaintext checkpoints the following morning. Set `last_date` past the last window. Budget roughly 120 MB per save. Check overlay errors and log completion markers, then stop only verified sandbox PIDs and remove scratch data after reconciliation.

**B16 harness notes.** `-start_speed=5` left the game at speed 1 (2 s per game hour, 48 s per day). Set `NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }` in the overlay to run unbound. On this host the headless output throttled vsynced GL to about 1 FPS. Run Sway with `WLR_RENDERER=gles2` on the AMD render node (`WLR_RENDER_DRM_DEVICE=/dev/dri/renderD129`). Give the sandbox only the NVIDIA device nodes and `renderD128`, and set `__GLX_VENDOR_LIBRARY_NAME=nvidia` and `__GL_SYNC_TO_VBLANK=0`. Each 138-day run then took about 170 s, including load. The `on_startup` effect has no scope; wrap it in a country scope. Global variables use `set_variable = { global.x = ... }`. The day-1 test counter starts at 0 so that the bookmark date logs as day 1. Construction lives in `countries.<TAG>.production.general_lines.building` and trade routes in `countries.<TAG>.resources.export`, not `exported`. Plaintext saves contain column-0 braces, so parse by brace counting, not indentation. The disposable B16 scripts may remain under `~/b16/kit`; verify them before reuse. B17 added arm `B`, a `long` mode in `build_overlay.py` (checkpoints at 15, 180, 365, 545, 730, 910 and 1090 days), a run length per batch spec (`name:start:arm:days`) and `long.py` for three-year summaries. Each three-year run took 12–15 minutes; checkpoint saves were parsed and deleted as the batch ran.

For accelerated B11 runs, use headless Sway with `WLR_RENDERER=gles2` and a private `/dev` exposing only the required render node if software rendering is too slow. Verify the nested display and profile mount before sending input. A scratch `continue_game.json` pointing to the shortage checkpoint and Singleplayer → Continue worked for reload; check the loaded date and counter, not just the launch arguments.

**B18 harness notes.** The original `~/b16/kit` is unchanged. The external B18 copy wrapped `build_overlay.py` in `build.py` and used `batch.py` with `name:start:arm:1095`. Rebuild from B17 if absent. Keep the requested arm in the run name: D, C, 60 and 80 all build on B. Change the ceiling only for 60/80. Verify the nested X socket, fail closed on a missing profile mount or final marker, and require seven parsed checkpoints for long runs.

- At the first post-start close log zero feasible basic orders with positive demand and civs (`B16Z`) and freeze recipients (`B16T`). Sample membership changed between campaigns. Pin tags for paired tests.
- At the first pool sync per date restore only the prior dispatch to the seller balance, set the replacement `country_resource_cost_*`, and adjust the seller pool by old minus new dispatch. Add receipts after clamping the buyer's domestic pool, including at mid-month. Remove the imported portion from the new domestic hold. Never add the same credit to national production.
- `report.py` joined `B16A` (close coverage/output), `B16R` (opening/free/sent/in/bill per input), `B16P` (cash deltas) and `B16F` (failure) to `long.py`. Reconcile by close and material, not just campaign totals. Reject any unmatched debit. For B19 add a batch ID and a separate applied-quantity receipt.

## Later integration gates

**Before Phase 4:** Ask the mod owner for the latest revision of his [sector and modernization workbook](economy_sector_modernization_draft.xlsx). This copy is his first prototype. The sector roster, building categories and project paths are provisional. The first draft is [compared with the spec](economy_phase_4_plan.md#workbook-against-the-spec). Compare any later draft with [the economy spec, §5](economy_industrial_capacity_spec.md#5-state-output-sectors-and-development) before adopting anything. The spec remains authoritative; Phase 2B is unchanged.

**Housing proposal (open):** When reviewing the owner's next draft, consider two additional sectors: Construction & Civil Engineering and Real Estate & Housing Services. Keep housing buildings as physical stock. Count construction value added and recurring housing services in GDP, not the full value of the housing stock. Imputed rent on owner-occupied homes creates no treasury receipts.

Compare state housing demand with capacity to see where shortages could slow rural workers' movement into industrial jobs. Track quality separately. Compare public and private investment and modernization options such as prefabrication and insulation.

| Trial | Required evidence before cutover |
|---|---|
| Post-cutover delivery | Trace a signed delivery into a consuming line, test supply interruption and reconcile residuals and disappearing parties. |
| CG conversion gate | Migrate B14's modifier sources and readers, preserve content benefits and verify staffing after live transitions before changing production. |
| Shared inventory regression | Reuse B20, then offer less than combined demand. Reverse claims, interrupt and reload. Reconcile native return or continued custody. Trace idle holds and settle accumulators on handover or annexation. |

Record results, limitations and next decision in the [preparation log](economy_phase_2_preparation.md). No production rule change follows automatically from a successful experiment.

## Approved transition: implementation gates

- Implement Manual (player decides; the default), Assisted (recommendations, explicit acceptance) and Automated (delegated execution) as control presets over identical accounts. Assisted and Automated are optional. Decide whether they are lobby settings or changeable per-country settings. Support separate delegation for taxes/spending, imports, allocation and investment. Preserve manual overrides, existing orders, budgets and critical alerts. Never let two controllers place the same order. Automation is not a performance substitute for Disabled.
- [Rule migration queue](economy_finance_trade_inventory.md#household-loop-and-rules): 118 direct trigger references in 42 scripts, not a complete dependency graph. Preserve policy rewards and retire frozen balances, crisis clearing, substitute consumer industry and insurgency PP upkeep together.
- Fresh campaigns only (approved). Test both bookmarks, multiplayer ownership changes, delegation toggles and reloads within new campaigns. Exercise the Q7 acceptance cases and interface handover checks. Do not treat hands-off runs as human delegation tests.
