# Phase 1: where CWIC posts money and counts capacity

Source reference: `econ-ic-rework` at `fc4b4a65def42f87f1d905aeb243de6e2d84fac6`, against [the rework specification](economy_industrial_capacity_spec.md). Paths start at `Cold War Iron Curtain/`; bare effect filenames start at `common/scripted_effects/`. The source analysis below is followed by [observations from both bookmarks](#observed-results-two-independent-starts). Historical PPP comparisons, illustrative arithmetic and measured save values are distinct.

**The first cutover risk is charging twice.** Native trade moves capacity, CWIC compensates it and the income script already values trade. No trade line directly settles into FX. The second risk is treating a building count as usable production. Keep both systems intact until native delivery and net capacity can be observed.

## Which clock owns each value?

| Entry | Order within that entry | Audit consequence |
|---|---|---|
| `common/on_actions/on_startup_defines.txt:3301`, also `wars_on_actions.txt:222` | `events/IC_Influence_events.txt:81–125` (`resource.1250`) attaches both trade modifiers and schedules `trade.50` in two days when enabled. Conventional seed runs outside that gate; enabled path forces modifiers, recomputes refunds and refreshes human factory display. Insurgency conversion or reparations follow. | Startup is not the only caller. Delayed resync is not a second accounting period. UNS mirrors embargoes on resync. |
| `IC_Economy_Effects.txt:790–819` | Productivity calibration → income → industry → per head → cash → FX → debt before July 1949 or guarded, enabled 1980 start before Jan 2 → CG again → GDP record/crises/drift → GDP again → drift → freeze if disabled. | `IncomeGenerator.txt:162–164` already calls GDP and CG. Startup calculations precede stock replacement. The 1980 debt flag does not guard the FX assignment. Do not extrapolate an ordinary month from setup. |
| `common/on_actions/00_on_actions.txt:2–15` daily | Neutrality while modifier present; CG trade display for enabled humans. | A changed order, resource display and last closed budget can describe different days. |
| Same file :35–87 monthly | VTC hosts world tick; absent VTC, first eligible country uses 27-day guard. SOV runs COMECON. Country finance unless debug skip, then education unless skipped; UNS mirrors embargoes even when disabled, then enabled credit and resource/CG markets. | No proof UNS refresh precedes every buyer. Do not assume uniform same-month prices. |
| `IC_scripted_effects.txt:2–18` | Enabled: income, industry if full pass, borrowing/interest, IMF eligibility then tranche. Disabled: insurgency PP upkeep instead. `IncomeGenerator.txt:759–773` ends the budget portion with AI planning, accumulator reset, controls, black market, cooldowns, peg, inflation, pressures and reserve-currency update. | Budget display is not necessarily the final stock movement. Industrial refresh follows income. Peg sees pressure before the new inflation pulse. |
| `IC_Econ_2024.txt:74–110,132–165` | Human full refresh; AI after 1949-07-01 staggers by ID modulo three, skipping only after a full pass. `IncomeGenerator.txt:778–824` gates additional work. | Cached output may coexist with current debt and trade. Never multiply all monthly postings by three. |
| `00_on_actions.txt:88–146` | Enabled human calendar, debt ratio and rollover after pulse; January comparison uses saved previous values. | Year-on-year snapshots cannot explain this month's movements. |

Spec §8 instead requires a common opening snapshot, prior-stock settlement, current production and allocation, then one close. Separate hooks and per-country updates do not establish that barrier. Neither the number of state visits nor elapsed time is measured here.

## FX: exhaustive direct stock ledger

Country stock `CWIC_fx_reserves`. The English KPI (`localisation/english/Financial_Tab_l_english.yml:253`, also `CWIC_core_l_english.yml:53`) appends B; `interface/Finance_Tab.gui:5264` formats one decimal B. That label supplies no exchange rate. The French counterparts repeat the display. `common/scripted_guis/Finance_Tab.txt:306–311` gates KPI visibility.

| Writer | Signed posting and condition |
|---|---|
| `IC_Economic_Scripted_Effects.txt:2052–2191` | Replace with rounded `cwic_start_fx`, not an inflow. On reseed the reconciliation adjustment is seed minus previous stock. |
| Same :986–988 | Missing reserve initialised to zero; no recurring reset. |
| `IC_Inflation_Effect.txt:761–768` | On adoption only, set regime 1, subtract 2, floor at zero. Float sets regime 0. `common/decisions/CWIC_Capital_Controls.txt:432–460` and `common/scripted_guis/Finance_Tab.txt:2303,2856` require reserves >5 to adopt; GUI also requires floating and >60 PP and spends 60. Decision weights also read <6 and <2. |
| `IC_Economic_Scripted_Effects.txt:984–1038` via `IncomeGenerator.txt:769` | Peg only: subtract .001 from monthly inflation; debit `40 × max(adjusted inflation,0) + 8 × black-market pressure`; floor negative stock to zero. If remaining <1 **and** adjusted inflation >.008, float, flag break and apply shock (+.010 inflation, +.10 pressure, +.001 bias before bounds). Floating branch clears break flag. |

At entry .011 inflation and .10 pressure give .010 adjusted, .4 + .8 = 1.2 debit. Opening 10 closes 8.8. Opening .5 closes 0 after a +.7 floor adjustment and breaks the peg. Neither example includes adoption. The .7 is an unfunded intervention, not a receipt. Strict thresholds exclude equality.

Other references: `line_graph_scripted_effects.txt:227,230` copies into `FX_Reserves_history`; `00_on_actions.txt:117,144–146` copies/differences; `common/scripted_triggers/CWIC_macro_crisis_scripted_triggers_v2.txt:458–520,564–565,600–601` tests existence and levels below 3, 2, 1, .5, 2 and 1. No literal reserve argument passed to a generic mutation helper surfaced. Dynamic names assembled without a literal cannot be ruled out. No direct postings for exports, inward investment, aid, loan draws, imports, procurement, foreign services, external debt service, profit transfers or flight. Keep those §2 flows out of present FX totals. A pressure proxy is not a second measured capital outflow.

## Domestic finance: units, ownership and posting

Paths below are mod-relative; all variables in this table are country-scoped unless otherwise stated. Source reconstruction is not a runtime observation.

| Account or value | Stock/flow, producer and consumers |
|---|---|
| `currentMoney` | Treasury stock. Startup seeds 3.5% of GDP, then applies HDI, reserve-currency and country multipliers, clamps to 5–50,000 and rounds (`common/scripted_effects/StartupMoney.txt:8-23,32-84,362-365`). Monthly operations add net `IncomeTotal`, then service each debt; events and loans can independently change cash (`common/scripted_effects/IncomeGenerator.txt:368-370,387-414`; `common/scripted_effects/IC_Economic_Scripted_Effects.txt:1075-1082,1876-1902`). **Unit conflict:** startup comments say one unit is one million, whereas `cwic_change_money` specifies billions and posts its input without scaling, and the finance localisation labels the same budget variables B. Its multiplication by 1,000 is for the small-value tooltip, not the posting (`StartupMoney.txt:3-5,370-374`; `IC_Economic_Scripted_Effects.txt:1081-1082,1899-1918`; `localisation/english/CWIC_core_l_english.yml:98`). Do not resolve this contradiction by rescaling a ledger in the audit. |
| `grossdomesticproduct`, `cwic_gdp_monthly` | GDP is rebuilt from state output; monthly GDP is the spending/tax base. Tax explicitly divides annual GDP by 12 (`common/scripted_effects/IC_Econ_2024.txt:63-70,128-145`; `common/scripted_effects/IncomeGenerator.txt:1414-1417`). |
| `IncomeTotal`, `IncomeCheck`, `display_income`, `display_balance` | `IncomeTotal` is the current monthly accumulator, reset by the GDP pass and after settlement. Gross `display_income` is captured before expenses; `IncomeCheck` is operating net before debt service, and `display_balance`/`cwic_monthly_balance` subtract all debt service, principal **and** interest (`IC_Econ_2024.txt:63-71`; `IncomeGenerator.txt:263-277,282-309,368-386,488-497,762`). The UI refresh can recalculate projected tax and policy expenditure and adjust `IncomeCheck` and balance without a cash posting (`IncomeGenerator.txt:1629-1674`; `common/scripted_guis/Finance_Tab.txt:2372-2423`). `display_income_m` and `income_check_m` are display copies multiplied by 1,000, not additional flows (`IncomeGenerator.txt:1680-1686`). |
| Taxes | Monthly corporate and personal revenue are added to `IncomeTotal` (`IncomeGenerator.txt:1380-1385`). Effective collection is `(1 − 0.5 × CorruptionLevel) × max(0, 1 − CWIC_bm_tax_leak_mult) × max(0, 1 + modifier@modifier_tax_efficiacy) × clamp(0.45 + 0.55 × (National_HDI − 0.30)/0.40, 0.45, 1) × (1 + 0.8 × max(0, 7 − economic_x_axis)/7)`. The monthly tax base is `GDP/12 × 0.05 ×` that collection factor; four integer slider levels (1–19, five percentage points each; `CWIC_spending_policies.txt:235–295`) multiply their lower, middle, upper and corporate base shares. Development and sector mix shift those shares; `actual_tax_rate_adjusted` annualizes actual tax divided by GDP (`IncomeGenerator.txt:1387-1461`). |
| Spending | Monthly social components use monthly GDP times spending modifier floored at 0.001: welfare 0.0495, health 0.033, policing 0.011 plus black operations (floored at zero), education 0.033 and public services 0.022 (`IC_Econ_2024.txt:234-271`). Military combines deployed forces and GDP-based slider amounts, subsidy and corruption adjustments, and nuclear/space costs (`IncomeGenerator.txt:831-887,916-981,997-1023`). `total_expenses` includes military, the five social components and development; `totalexp` instead includes custom and resource costs but omits development and insurgency, so it is not a complete cash expense ledger (`IncomeGenerator.txt:220-230,282-309`). |
| Debt and interest | `debtTotalsArray` holds loan principal stocks, `debtPaymentArray` scheduled monthly principal and `debtInterestArray` the stored annual rate. A payment is capped at remaining principal; the script subtracts principal first, then charges `remaining principal × stored rate / 12`. `currentDebtPayments` includes both parts, `cwic_interest_payments` interest only, and `currentDebt` is rebuilt from positive loan principals (`IncomeGenerator.txt:383-414,457-487`). Bilateral lenders may receive both components; other foreign creditors are credited principal in the shown branches, not necessarily interest (`IncomeGenerator.txt:415-454`). Starting debt uses the existing loan ledger and scales scheduled payments by 0.4 for the generic seed; the separate 1980 seed creates selected country opening loans (`StartupMoney.txt:377-387,390-432`). Rates refresh in `monthly_borrowing_and_interest_pulse` **after** service, not as a second interest cash charge (`common/scripted_effects/IC_scripted_effects.txt:5-13`; `common/scripted_effects/IC_Loans_and_Interest_Rate_Effects.txt:1676-1681`). |
| IMF | Eligibility is rating below 5 or default, unless already in a program. Starting a program adds 8 through `cwic_change_money` and starts a 90-day wait; then each monthly pulse after the wait pays one of three 4-unit tranches, resets the wait, and closes the program after the last. This path is a cash transfer; these effects do not create debt-array entries (`common/scripted_effects/IMF_effects.txt:467-480,482-495,517-545`). The tranche runs after the operating settlement, debt service and rate refresh, so it is not in that pulse's previously calculated `display_balance` (`IC_scripted_effects.txt:5-13`). |
| Trade and miscellaneous | Gross trade exports, tourism and custom income are included in revenue; imports, custom expenses, insurgency and policy costs are subtracted, and signed reparations modifier is added (`IncomeGenerator.txt:235-277,282-309`). Resource imports are capped at 30% of monthly GDP for cash cost, while the trade-balance display uses the uncapped raw bill (`IncomeGenerator.txt:1329-1376`). Native resources and factory adjustments must not be entered again as monetary postings. |

### Fiscal, monetary and foreign-investment policy

**Units and seed provenance.** The conventional-economy seed calls inflation seeding, a preliminary `income_effect` and industrial/GDP calculations, then seeds cash and FX (`common/scripted_effects/IC_Economy_Effects.txt:786-797`, `cwic_seed_conventional_economy`). The cash seed comment claims one `currentMoney` is one million and assumes GDP is in millions (`common/scripted_effects/StartupMoney.txt:2-20`), but the Finance graph labels both `currentMoney` and `CWIC_fx_reserves` directly as billions (`interface/Finance_Tab.gui:5068,5261-5274`); income/balance display copies multiply by 1,000 for their millions presentation (`common/scripted_effects/IncomeGenerator.txt:1680-1685`, `common/scripted_localisation/CWIC_Income_Display_scripted_loc.txt:1-28`). The MNC upgrade-cost helper also describes its values as billions (`common/scripted_effects/CWIC_MNC_Effects.txt:23-30`). These are incompatible documentary/display conventions, not an established exchange-rate conversion. Preserve raw script values in reconciliation and do not assert a real-currency denomination or convert FX into domestic purchasing power without a verified conversion and price base.

`cwic_seed_starting_fx_balance` starts with 2% of the current annual GDP variable, or 10 if that variable is absent. Independent multipliers compound: reserve-currency flag ×4, USA ×2, selected postwar states ×0.65, CAN/AST/NZL ×1.25, SAU/KUW/VEN/IRQ/PER ×1.5, selected command economies ×0.45, and listed poorer/postcolonial states ×0.55. Listed microstates are first clamped to 5–500; all are then clamped to 5–25,000 and rounded before setting the reserve stock (`common/scripted_effects/IC_Economic_Scripted_Effects.txt:2052-2191`). These tag groups are not bookmark-gated inside this helper. A seed from GDP is a calibration heuristic, not proof that the GDP and FX stocks are economically interchangeable.

**Inflation and controls.** The starting monthly rate is 0.0025 by default, 0.0015 for the listed stable developed tags, 0.004 for listed postwar Western states, 0.00526 for FRA and its subjects, 0.006 for listed higher-instability states, 0.0117 for listed command economies and INO, and 0.05 for CHI; later matching `if` blocks override earlier ones (`common/scripted_effects/IC_Economic_Scripted_Effects.txt:1957-2050`). Monthly CPI starts/reset to 1 if below 0.01, and a missing monthly rate seeds at 0.002. The inflation pulse constructs shortage pressure from the squared normalized CG shortage, fiscal deficit and debt-service proxies from the settled balance relative to annual GDP, an interest-rate tightening drag, and a credit-rating expectations multiplier; it adds bias and structural inflation, clamps raw rate to −0.02..0.20, then mixes 75% previous and 25% raw. CPI compounds by `1 + CWIC_inflation_mom`; the displayed annualized percentage is `((1 + monthly rate)^12 − 1) × 100` (`common/scripted_effects/IC_Inflation_Effect.txt:33-51,74-103,105-149,152-230`). In particular, the `dp` proxy is `max(IncomeCheck − cwic_monthly_balance, 0)`, not a separate independently measured debt-service ledger.

Light/heavy capital, basic price and dual-FX controls apply one-time changes to monthly inflation and black-market pressure; light and heavy also reduce inflation bias. Their monthly respective inflation changes are −0.0005, −0.0015, −0.0007 and −0.0010; pressure changes are +0.01, +0.03, +0.02 and +0.03, with productivity changes −0.002, −0.006, −0.003 and −0.008 (`common/scripted_effects/IC_Inflation_Effect.txt:232-290,666-688`). Heavy requires light and does not clear it, so both effects stack (`common/decisions/CWIC_Capital_Controls.txt:34-46`). Lifting any controls clears all four flags, raises the monthly rate by 0.0015 plus conditional heavy/high-black-market increments, and adds 0.0005 to bias regardless of which control was active; it therefore does not necessarily reverse the earlier bias change (`common/scripted_effects/IC_Inflation_Effect.txt:689-708`). With no controls, pressure drops 0.01 and productivity recovers 0.003 before clamping; three pressure thresholds add cumulative inflation/productivity feedback after the clamp (`common/scripted_effects/IC_Inflation_Effect.txt:292-344`). Separately, the black-market update again adds control-dependent pressure, shortages and inflation effects, less policing and no-control decay; its tiers set tax leaks of 3%, 8%, 18% and 35% (`common/scripted_effects/IC_Inflation_Effect.txt:348-410,411-475`). Both control effects and black-market update are called before the inflation pulse (`common/scripted_effects/IncomeGenerator.txt:764-773`): the CPI/display calculation follows, rather than preceding, those interventions. Small/medium/large printing adds 2/6/15 to `currentMoney`, raises inflation and black-market pressure, and sets a 2/3/4-month cooldown; reserve-currency status scales the inflation and pressure additions to 70% (`common/scripted_effects/IC_Inflation_Effect.txt:527-586`). Currency reform halves CPI and changes inflation, bias, pressure and productivity (`common/scripted_effects/IC_Inflation_Effect.txt:748-755`).

**Corporations, concessions and nationalisation.** Company presence is a host-country tier, while profits, corporate cash, capital and investment budgets are global per-company variables. For example, Exxon host contribution is `global base profit unit × oil output index × clamp(presence/5, 0, 1)` into its global monthly profit pool (`common/scripted_effects/CWIC_MNC_Generated_Effects.txt:8-25`). Finalization multiplies the accumulated pool by the sector repatriation rate and by a risk haircut clamped 0.5–1, adds the result to corporate cash and 25% of it to corporate capital, and derives an investment budget from cash, investment rate, risk and shock, capped by cash (`common/scripted_effects/CWIC_MNC_Generated_Effects.txt:1282-1339`). The global monthly tick rolls companies over, attempts auto-investment and processes invitations only when the economy is enabled (`common/scripted_effects/IC_scripted_effects.txt:20805-20813`). These corporate pools and the named `rep` calculation are not, by themselves, a host FX debit or a bilateral settlement entry; do not insert them as such into the current statement.

A presence upgrade is priced by target-tier multipliers 1, 1.75, 2.75, 4 and 5.5, multiplied by sector opportunity (index divided by 3 or 4, clamped 0.5–2) and `1 + corporate risk/200` (`common/scripted_effects/CWIC_MNC_Effects.txt:10-130`). The representative Exxon operation spends from corporate cash and corporate monthly budget only if both cover the cost, then adds one host presence level up to 5 (`common/scripted_effects/CWIC_MNC_Generated_Effects.txt:5236-5285`). Presence also drives sector ideas, signature bonuses and, for extractive presence, low-HDI state backlash; resistance is added only where a resistance instance exists, separatism only when its growth idea is enabled (`common/scripted_effects/CWIC_MNC_Generated_Effects.txt:13568-13580`, `common/scripted_effects/CWIC_MNC_Effects.txt:172-237,441-456`).

Open-market hosts or those with the foreign-concessions flag can accept companies; the shared risk gate requires corporate risk <175, nationalisation pressure <4 and instability <2.5 (`common/scripted_triggers/cwic_mnc_triggers.txt:4-33`). Authorising concessions sets the flag and costs 0.05 stability; revocation clears it and raises nationalisation pressure by 0.5, capped at 5 (`common/scripted_effects/CWIC_MNC_Effects.txt:427-438`). Representative invitation/concession actions set pending values 60/84 and cooldowns 90/180 days, respectively; they do not by themselves create production or define a royalty split (`common/scripted_effects/CWIC_MNC_Generated_Effects.txt:10867-10877`). The Exxon event attempts an eligible investment, clears the invitation only when presence rises, and otherwise subtracts 12 from its pending value and may lapse it (`events/MNC_Events.txt:8-57`).

Representative targeted Exxon nationalisation requires an existing, unfrozen presence: it calculates a seizure from the current tier, sector seizure constant and clamped oil index, caps it at corporate cash, transfers that amount from corporate cash to host `cwic_change_money`, removes one presence level, freezes that target for 180 days, adds 0.15 nationalisation pressure and 0.05 corporate-instability factor, with caps (`common/scripted_effects/CWIC_MNC_Generated_Effects.txt:8788-8812`). This is a seizure **receipt** in the shown implementation, not a compensation payment or liability. The spec's proposed ownership shares, royalties, remittance settlement and compensation obligations must not be silently treated as already posted flows; the present company cash/presence and GDP tax proxies need explicit reconciliation before any later implementation (`docs/economy_industrial_capacity_spec.md:64-73,132-144`).

## Commodity trade: three different adjustments

`common/resources/00_resources.txt:5–60`, `localisation/english/production_l_english.yml:31,49–52`, `IncomeGenerator.txt:1244–1367`:

| Native key → commodity | CIC/unit | Monthly valuation key |
|---|---:|---|
| oil, steel, aluminium | .125 | same names |
| rubber → Food; tungsten → Rare Earth Metals; chromium → Nuclear Materiel | .125 | food, rareEarth, chromium |
| coal | .125 | included in compensation, absent from six-resource cash calculation |
| cg_basic | .20 | cgBasic |
| cg_durable, cg_vehicles, cg_electronics | .25 | cgDurable, cgVehicles, cgElectronics |

**Budget valuation.** National native quantities are snapshots, not a bilateral delivery journal. Imports cost quantity × global BasePrice / 1000; exports earn quantity × SoldRatio × BasePrice / 1000. `IC_Trade_Scripted_Effects.txt:431–688,1020–1212` derives ratios from world imports / max(offers,1), bounded 0–1. Price states change separately (electronics :1200–1210 blends 70% previous and 30% target). `IncomeGenerator.txt:263–286,1303–1367` adds resource and CG receipts separately, not `trade_income` again. `resource_import_bill` excludes CG; `cwic_import_bill_raw` includes it. Treasury deduction `resource_cost` stops at 30% of monthly GDP. Example: 8 units at price 100, ratio .5, buyer monthly GDP 2: raw .8, charged .6, seller .4 for the same export quantity. No matching FX, arrears or delivery reduction follows from this cap. Neither the .2 cap gap nor the .4 export discount is a documented transfer. `cwic_trade_startup_resync` (:794–815) patches income/balance displays and IncomeCheck; don't post the display delta as a new sale. Retain `cwic_nt_oil_exported` for the >75 petrostate gates (`common/decisions/IC_Financial_Decisions.txt:93`, Finance_Tab.txt:2310).

**Domestic supply.** `cwic_update_market_refunds` (:72–143) scans controlled states, strips prior refund and resource costs from the base. Let s = min_export clamped .01–.90. Law/general, food, nuclear rates are free .70/.45/.25, export focus .60/.30/.20, limited .40/.15/.10, closed .20/.05/0. Food returns max(0,base × s − agricultural complexes × clamp(food + s − general,0,.9))/(1−s); nuclear returns base × max(general − nuclear,0)/(1−s). These are resource modifiers, not cash. `common/dynamic_modifiers/0_dynamic_modifiers.txt:251–270` separates them from factory compensation.

**Daily factory compensation.** `cwic_update_trade_civ_neutrality` (:833–960) rounds the sum of weighted imports once. Add buffer 1 for any negative listed resource or CG monthly balance, 2 instead with positive CG factor. Estimate export civs E = max(0,civ + mil + naval − controlled). Keep fraction K = 1 − clamp((expected CG − prior CG add) × (1 + factor),0,.9). Net N = rounded use + buffer − E × K. Positive N targets round(N/K) offsite civs; otherwise target zero and absorb round(−N) via expected CG divided by max(1,(civ + mil) × (1 + factor)). Apply only target minus held `cwic_tn_offsite`. Offset rounded resource costs by (held + E)/max(1,civ + mil + naval) for oil, steel, aluminium, tungsten, chromium and coal. `cwic_true_total` (:969) and CG (:319–320) subtract artificial capacity. `CWIC_game_rule_effects.txt:57–58` removes modifiers; no corresponding explicit held-delta reversal surfaced there. Removing a modifier alone does not document removal of previously granted buildings.

**One-unit shortage, zero free civs.** Take no exports, K=.8, nonpositive factor, no other orders, one missing oil. Before delivery the daily buffer targets round(1/.8)=1. If one unit clears the shortage, round(.125)=0 and buffer vanishes: target zero, reverse the grant. The script can request one unit, but this does not prove native acceptance before the buffer, ongoing affordability after removal, shipping or usable delivery. Reimbursement is not permission to place an order.

### Buyers and content outside the budget

- `common/scripted_guis/Trade_Tab.txt:92–110` toggles manual 1/automatic 2. `IncomeGenerator.txt:1251–1258` only calls the six-resource automatic helper for automated humans. `IC_Trade_Scripted_Effects.txt:145–430` screens wars/embargoes, ranks produced × export share less exports, rounds shortage and caps to best offer. Native AI purchasing is not demonstrated by that human branch. `common/scripted_diplomatic_actions/scripted_diplomatic_actions.txt:8–81` and trade effects :1–71 maintain bilateral blocks; lifting or imposing one is not proof an outstanding shipment changed.
- `IC_Consumer_Goods.txt:1620` → `cwic_cg_auto_import` (:1214–1410) includes AI or automation 2. Basics require balance <−2, no cooldown, untried eligible seller, .8 × applied offer less promised >4.99; order in fives, increment promised **before** native call and set 45-day cooldown. Promised is not confirmation. Additional enabled vehicle helper (`IC_Consumer_Goods.txt:1978–2003`) requests four. `common/national_focus/Trees for 0.35/PRC_50s_New.txt:2387` requests 30 food alongside an offsite grant; loading/reachability unverified. Together with six raw and four CG sites these account for 12 line-leading `create_import` occurrences.
- Case-insensitive line-leading assignments across `common`, `events`, `history` count source sites, including history and potentially inactive content, not executed transactions: 5,011 `add_equipment_to_stockpile` (grant or negative removal, e.g. `common/decisions/Indochina_War.txt:634`), 126 `send_equipment` (`common/decisions/Jebel_Adkhar_War.txt:53`), 74 `create_production_license` (`common/national_focus/1950s_CZE.txt:1410`), 598 `add_equipment_production`, 3,080 `create_equipment_variant`. Fractional transfer also occurs in `CWIC_division_limit_effects.txt:205`. A grant, transfer, design, production line and licence have different stock consequences. Do not classify all as paid imports. No common supplier-credit settlement tied to these calls surfaced.
- Installed HOI4 `documentation/effects_documentation.md:1253–1266,3152–3159,6551–6568` documents signed stock changes, creation of trade and sending quantities/fractions. `triggers_documentation.md:2364,4190` exposes convoy threat and market access. The local reference index had no wiki and no exact `international_market` result. These contracts do not establish delivery receipts, route throughput, partial cancellation, native market settlement override, finite-stock contention or zero-civ execution. Those remain engine questions, not evidence of impossibility.

## Output, jobs and the factory dependency

`IC_Econ_2024.txt:1–39,51–62,127–171` (`cwic_calc_state_output`, `gdp_calculation_effect`):

| State input | Jobs in thousands | Raw building/output term |
|---|---:|---:|
| Civilian complex | 27 | 2 × mciv |
| Military factory | 9.45 | 1.25 |
| Dockyard | 9.45 | 2.5 |
| Office park | 56.7 | 7 × mofp |
| Steel / tungsten factory | 5.67 / 4.05 | 1.75 each |
| Oil, aluminium, tungsten, steel, chromium, coal | 4.05 per resource | .03 each |
| Agricultural complex or rubber (food) | 14.175 | 3 each |
| Workforce W = population in thousands × .7275 | labour supply | .02005722 × W |

Economic x-axis below 7, 7–<14, ≥14 sets (mciv,mofp) to (1.25,1.35), (1.5,1.65), (1.75,1.9). E = min(W/jobs,1) for positive jobs, else 1. Idle = max(W−jobs,0). The inline math operator `min` takes the smaller value; this is not a clamp's lower bound. Productivity is (1.25 + .85 × development) × 1.1 raised to the education index × (1 + .05 × sum of state, ordinary and water infrastructure). Index = (3 literate + 3 primary + 6 high school + 4 college)/100.

Raw output = productivity × E × sum of terms × national start productivity + .002 × idle. State per-head display variable = raw × 100 / population_k when positive. Civilian, service, military/naval, mill, extraction and food proxies omit the workforce and idle residuals. They do not sum to total output. Extraction already contributes before trade income; adding sales as GDP would count it again. Offsite buildings are not state building levels.

The loop is **every_owned_state**, not every controlled state as proposed. AI cache reuse needs output, HDI and matching recorded owner, not matching controller. It still visits states. Output-weighted development and (services − food)/raw GDP use pre-division sums. National GDP divides by 10, HDI by 1000, then per-head and extra calculations run; monthly GDP divides annual by 12. Occupation can therefore split production accounting from the controlled-state refund pass. Changing the physical inputs alters both labour utilisation and output before any growth adjustment.

`CWIC_Start_Productivity_Generated.txt:3–12,191–201,385–423`: pre-July 1949 target is a total; January 1980 bookmark per-head target × max_manpower_k / 1000 reuses the total field. With target, run GDP at multiplier 1, accumulate raw and target if raw >.001, use target/raw clamped .001–1000, rerun GDP. Without target, default 1 or accumulated global ratio, overridden by positive previous capital-owner productivity. Order and prior ownership matter. The idle term is outside the multiplier, so exact equality is not guaranteed. A decade situation or independent productive potential cannot be recovered from these six building proxies alone.

### CG is not a separate pool of locked factories

1. `IncomeGenerator.txt:31–38` sums owned core population only above 10,000 and ticks development. `IC_Consumer_Goods.txt:349–612` uses .078 × that sum in thousands, not GDP's .7275 workforce. HDI (0–1), era and category set raw demand and expected tiers. With anchors, demand retains .95 of the prior value and adds .05 of anchored, globally scaled demand with demand modifier bounded ±.5. First calibration (:1842) depends on production.
2. `IC_Consumer_Goods.txt:307–346,613–622`: let C,M be native civ/mil totals, A native available civs, H held trade offsites, E estimated export civs. Estimated lock L = round(max(.1,(1+CG factor) × expected CG) × (C+M−H−E)). Actual_Civilian_Factories = clamp(A+L,0,C). Native availability already reflects engine deductions; this adds back an estimate, not a verified native lock. A fall in free civs can reduce CG too. Do not subtract L from A again or count A+L as construction.
3. `:862–916,1741–1820`: set points/factory **25** before reading it; 10 only if readback <.1. Round total, split by normalised strategy weights, round categories and adjust basics for residual. Divide by tier costs: basic 1.125+.10t, durable 2+.20t, vehicles 4+.30t, electronics 3+.35t. One extra eligible civ changes the pre-allocation budget by 25 points, not 25 delivered items.
4. `:1344–1490,1557–1640`: master checks heavy-industry/reform ideas and strategy eligibility, reads native supply, tries imports **before** recalculating demand, produces, calibrates if missing, pushes native values and applies pressure. Current coverage = clamp(1 + min(native balance,0)/applied demand,0,1), default 1 without positive demand; monthly smoothing blends old and current equally. Own retained output and imports inform quality. `:1490–1556` rounds offers at export rate bounded 0–.9 and scales native production by inverse export share bounded .05–.9. Crisis severity 3 adds .01 black-market pressure, higher adds .02, capped 1. Daily human display is not another monthly smoothing pass.

### Migration surface

Case-insensitive line-leading matches in `common`, `events`, `history`, all building types: 5,319 `add_building_construction`, 550 `add_offsite_building`, 153 `remove_building`, 11 `set_building_level`; literal assignments 882 `industrial_complex`, 414 `arms_factory`, 129 `dockyard`. These are discovery counts, not factory totals. Inline bodies escape that count, notably `common/decisions/US_HOUSE.txt:355,376` (eligibility, slots and instant grants together). `GDP_Growth_Build_Effects.txt:537` removes an arms factory via negative construction. `IC_Consumer_Goods.txt:1945,2012–2034` includes industry and instant capital office grants. Building definitions: `common/buildings/00_buildings.txt:57,72`, `00__societalbuildings.txt:32,65`. `CWIC_Enviroment.txt:87–89` also weights physical arms and civ levels.

`common/ai_strategy/CWIC_building_strategies.txt:11–65` shifts agriculture/civ priorities and powerplant types; `CWIC_dynamic_building_targets.txt:9` consumes office targets. `IC_Flag_Building_Effects.txt:8–10` starts power targeting from industrial totals. `IC_Economy_Effects.txt:163,203,323,356,655` changes electricity consumption modifiers. No explicit electricity multiplier in the state equation above: a target or modifier is not proof of metered utilisation. `COMECON_Effects.txt:1047–1067` handles dated membership, upkeep, drift, modifiers, crises and Soviet AI management. Bloc administration and the CG heavy-industry flags are existing policy inputs, not a universal lock on investment or a costed plan revision.

## Dated physical baselines

Undated exact building keys give USA 268/92/37, RAJ 38/27/2, KUW 1/0/0 and SGP 1/5/1 (civ/mil/dock). Agriculture is not a civilian factory. Dated ownership matters, especially for India. Singapore is not the synthetic zero-factory test.

`common/bookmarks/the_gathering_storm.txt:5,509–510` and `1980.txt:5,185–186` select 1949-05-23 01:00 and 1980-01-01 noon and set mutually exclusive flags. In memory, parsed 2,113 distinct state IDs with the pair parser and date ordering in repo `_tools/economy_check/sim/load_start.py:15–60,94–104`. Apply top-level and history fields then dated blocks through each start, last assignment per building key. Assume controller follows new owner unless specified; no distinct controller found for these rows. Independently summing the applicable building entries by resolved owner gave identical counts. This is static history, not an engine export.

| Owner | 1949 states | 1980 states | 1949 total GDP target | 1980 per-head target |
|---|---:|---:|---:|---:|
| USA | 166 | 162 | 6547.479 | 81.683 |
| RAJ | 27 | 38 | 1004.841 | 4.124 |
| KUW | 2 | 2 | .168 | 2.187 |
| SGP | 3 | 1 | 8.208 | 31.659 |

Targets (`CWIC_Start_Productivity_Generated.txt:84,128,140,178,275,320,332,370`) require population conversion before comparison. Actual stocks and factory counts follow below.

- `history/states/4-Salzburg.txt:13,26,37` accounts for the lost US civ. `430-Dakha.txt:15–40` moves four civs and one mil from base RAJ to PAK then BAN. `869-Manipur.txt:16–27,172` adds one of each to later RAJ. `656-Al Kuwayt.txt:22,37–38` separates one civilian and one agricultural complex; Jahra (1472) adds no factories.
- `336-Singapore.txt:12,25–37` passes through MAL and back to SGP. Christmas and Cocos (711,712) leave SGP between starts without changing its factories. `history/countries/ENG - Britain.txt:577,607,1320,1326,1459,1511` contains subject and later freedom branches for KUW/SGP. Ownership is not proof of independence, player selection or retained factory share.
- No direct offsite or construction grants surfaced in the four country history files or startup-named on-actions. Indirect grants and subject effects still require native measurements.

## Observed results: two independent starts

Evidence: 20 local plaintext saves and temporary `CWIC_AUDIT` records. No saves or log files ship with the mod. For each of `econ49_` and `econ80_`, the Full sequence was `start`, `resync`, `pre`, `post`, `stable`, `close`. In 1949 these were May 23, 26, 31, June 1, 30 and July 2; in 1980 Jan 1, 4, 31, Feb 1, 28 and Mar 1. Pair pre/post and stable/close around the 01:00 monthly pulses. Use save precision for money and logs for ordering. The other four saves per start were `disabled_start/post` and `build_start/end`. Shared logs contain repeated dates: identify the mode from the save, not log counts alone.

Only uninterrupted Full runs are used. An earlier 1949 resync produced invalid trade-law checks and lost chromium refunds. Neither reproduced in the clean run: USA and RAJ chromium adjustments stayed at 401.7679 and 15.4294 through resync. Reload causation is unproven. The initial failed instrumentation run is excluded. The corrected state and controller logs matched 595 IDs in 1949 and 552 in 1980. These are sampled country observations, not a world migration dataset. Annual `CWIC_ECON`, `CWIC_BUDGET` and `CWIC_REV` records in `common/on_actions/CWIC_Economy_Log_on_actions.txt:40–48` cannot reconstruct individual monthly debits. The offline simulator's 1980 is a continuation, not the 1980 bookmark.

### Startup stocks and usable capacity

C/M/D = native civilian/military/dockyard counts at seed. Free/projects = `num_of_available_civilian_factories` / `num_of_civilian_factories_available_for_projects` at the same instant. Neither is a count of staffed projects. CG points show start → final Full save, not coverage. GDP and monetary values are raw script units. Comparing these rows measures differences between initialisations, not realised campaign growth.

| Start | Tag | GDP | Cash | Debt | FX | C/M/D | Free/projects | CG points |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1949 | USA | 6539.39975 | 433 | 6539 | 1046 | 268/92/37 | 185/185 | 6600 → 9375 |
| 1949 | RAJ | 996.86802 | 17 | 200 | 20 | 26/21/2 | 1/11 | 350 → 425 |
| 1949 | KUW | 0.16799 | 5 | 0 | 5 | 1/0/0 | 0/0 | 0 → 25 |
| 1949 | SGP | 8.25737 | 5 | 2.01792 | 5 | 1/5/1 | 0/0 | 25 → 50 |
| 1949 | SOV | 2300.70941 | 101 | 0 | 21 | 117/69/16 | 30/60 | 2275 → 1750 |
| 1949 | ENG | 961.47705 | 29 | 1923 | 12 | 46/20/19 | 20/30 | 875 → 975 |
| 1949 | JAP | 1028.14135 | 25 | 720 | 13 | 33/3/3 | 11/21 | 575 → 300 |
| 1949 | KOR | 57.12205 | 5 | 6 | 5 | 7/4/1 | 0/2 | 150 → 150 |
| 1949 | BRA | 350.51938 | 10 | 77 | 7 | 17/13/4 | 0/4 | 300 → 300 |
| 1949 | EGY | 62.12721 | 5 | 7 | 5 | 10/5/2 | 0/5 | 100 → 125 |
| 1949 | GHA | 21.56594 | 5 | 3.13521 | 5 | 2/1/0 | 0/1 | 25 → 50 |
| 1980 | USA | 19823.89566 | 1508 | 7513.25645 | 3172 | 267/92/37 | 185/185 | 6650 → 8675 |
| 1980 | RAJ | 2886.51291 | 71 | 0 | 58 | 31/22/2 | 4/14 | 500 → 400 |
| 1980 | KUW | 3.08124 | 5 | 0 | 5 | 1/0/0 | 0/0 | 0 → 25 |
| 1980 | SGP | 75.4773 | 5 | 0 | 5 | 1/5/1 | 0/0 | 25 → 50 |
| 1980 | SOV | 7431.59281 | 325 | 0 | 67 | 111/69/16 | 34/64 | 2100 → 1350 |
| 1980 | ENG | 3181.48792 | 134 | 1737.0924 | 41 | 26/18/17 | 16/16 | 650 → 475 |
| 1980 | JAP | 6378.79537 | 308 | 3316.97359 | 83 | 35/3/3 | 15/25 | 650 → 275 |
| 1980 | KOR | 719.63211 | 24 | 0 | 14 | 8/4/1 | 0/2 | 150 → 150 |
| 1980 | BRA | 2660.47232 | 93 | 0 | 53 | 17/13/4 | 0/4 | 300 → 300 |
| 1980 | EGY | 367.49077 | 11 | 0 | 7 | 10/5/2 | 0/5 | 125 → 125 |
| 1980 | GHA | 110.16223 | 5 | 0.40521 | 5 | 4/1/0 | 0/3 | 25 → 25 |

The four calibration tags match dated building totals. Japan's initial GDP rose more than sixfold between bookmarks but its civs went from 33 to 35. The USA starts with 185 project civs in both. Check debt coverage before historical calibration: Brazil, India, Egypt and South Korea have zero opening debt in 1980. The FX floor gives Kuwait 5 against GDP 0.16799 in 1949 and 3.08124 in 1980. That comparison exposes scaling sensitivity, not an exchange rate or measured import cover.

### Observed monthly reconciliation

| USA pulse | Cash in | Gross | Policy costs | Operating net | Principal | Interest | Cash out | Debt out | FX |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1949-06-01 | 433 | 109.12398 | 83.15237 | 25.97161 | 13.07833 | 6.16443 | 439.72885 | 6525.92167 | 1046 |
| 1949-07-01 | 439.72885 | 110.52156 | 83.2591 | 27.26246 | 13.07833 | 6.15288 | 447.7601 | 6512.84334 | 1046 |
| 1980-02-01 | 1508 | 374.74867 | 258.95463 | 115.79404 | 31.30523 | 7.75628 | 1584.73253 | 7481.95122 | 3172 |
| 1980-03-01 | 1584.73253 | 376.90313 | 259.31634 | 117.58679 | 31.30523 | 7.72383 | 1663.29026 | 7450.64599 | 3172 |

Amounts in cost columns are positive deductions. In these USA windows gross minus policy costs equals operating net. For July 1949, personal 63.07768 + corporate 43.95766 + tourism 2.30581 + resource exports 1.18041 = 110.52156. Subtract 83.25910, then 13.07833 principal and 6.15288 interest: `display_balance` = +8.03125. Treasury moves 439.72885 → 447.76010; debt moves 6525.92167 → 6512.84334; FX stays 1046. Residuals are zero. Opening USA debt before the first pulses was 6539 and 7513.25645 respectively. No borrowing or IMF adjustment was needed to close these windows.

Across 11 countries × two pulses × two starts, all **44** debt changes equal interest minus total debt payments; all 44 FX changes are zero. Cash change matches displayed balance directly in 42. The other two reconcile after subtracting Soviet COMECON upkeep:

- July 1949: 167.08670 − .18 + 87.09408 = 254.00078.
- March 1980: 706.42758 − .24 + 345.29586 = 1051.48344.

`00_on_actions.txt:45–64` runs Soviet COMECON before finance. `COMECON_Effects.txt:237–252,276–289` aggregates member rates, applies a possible .75 efficiency factor and debits cash. Saved `COMECON_cost` matches each difference and the opening logs already reflect the debit. Keep a separate line for such transfers. These checks span paired snapshots, not every intervening day; no claim that the display accounts for all transfers, defaults or peg breaks. AI cache skips occurred in 1980 while finance still settled.

### Trade and production at the last Full save

Receipts = resource plus CG export income; imports = charged `resource_cost`. H/E = held offsites / estimated export civs, not an invoice. Each queue column gives assigned factories / sum of saved line speeds, not units delivered. Absent assignments or speeds count as zero. The 12 Full saves yielded 654 general project, 945 military and 398 naval line observations including repeat IDs. The player USA had no construction or naval queue here; see the separate controlled test below.

| Start | Tag | Receipts | Imports | H/E | Construction | Military | Naval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1949 | USA | 1.18041 | 0 | 0/171 | 0 / 0.00 | 70 / 120.66 | 0 / 0.00 |
| 1949 | RAJ | 0.03812 | 0.008 | 0/11 | 13 / 53.36 | 21 / 11.12 | 2 / 4.79 |
| 1949 | KUW | 0.0224 | 0 | 0/4 | 1 / 5.97 | 0 / 0.00 | 0 / 0.00 |
| 1949 | SGP | 0 | 0 | 3/0 | 1 / 6.72 | 5 / 2.56 | 1 / 2.24 |
| 1949 | SOV | 0.28656 | 0.02 | 0/24 | 54 / 356.33 | 69 / 169.99 | 16 / 64.28 |
| 1949 | ENG | 0.28429 | 0.0211 | 0/64 | 28 / 280.03 | 20 / 29.65 | 19 / 73.89 |
| 1949 | JAP | 0.01986 | 0.0051 | 41/0 | 0 / 0.00 | 3 / 2.04 | 3 / 7.82 |
| 1949 | KOR | 0.00807 | 0.024 | 8/0 | 2 / 12.82 | 4 / 2.42 | 1 / 2.17 |
| 1949 | BRA | 0.02909 | 0.03872 | 12/0 | 8 / 52.12 | 13 / 32.44 | 4 / 15.75 |
| 1949 | EGY | 0.00909 | 0.032 | 8/1 | 8 / 52.97 | 5 / 4.88 | 2 / 5.06 |
| 1949 | GHA | 0.00075 | 0 | 2/1 | 3 / 20.18 | 1 / 0.60 | 0 / 0.00 |
| 1980 | USA | 1.63386 | 0 | 0/114 | 0 / 0.00 | 41 / 71.90 | 0 / 0.00 |
| 1980 | RAJ | 0.05165 | 0.09299 | 27/6 | 16 / 51.48 | 22 / 7.57 | 2 / 3.91 |
| 1980 | KUW | 0.02314 | 0 | 0/6 | 1 / 6.36 | 0 / 0.00 | 0 / 0.00 |
| 1980 | SGP | 0 | 0.01999 | 6/0 | 1 / 6.90 | 5 / 3.52 | 1 / 2.80 |
| 1980 | SOV | 0.45549 | 0.05199 | 0/23 | 46 / 341.66 | 70 / 218.14 | 16 / 74.46 |
| 1980 | ENG | 0.38884 | 0.096 | 0/30 | 16 / 141.12 | 18 / 55.00 | 17 / 83.32 |
| 1980 | JAP | 0.03128 | 0.01999 | 4/4 | 1 / 0.00 | 3 / 2.62 | 3 / 9.06 |
| 1980 | KOR | 0.00647 | 0.02671 | 3/7 | 2 / 11.97 | 4 / 1.94 | 1 / 2.17 |
| 1980 | BRA | 0.05749 | 0.02902 | 8/0 | 5 / 31.78 | 13 / 14.76 | 4 / 15.91 |
| 1980 | EGY | 0.01857 | 0.04799 | 10/2 | 8 / 48.20 | 5 / 4.05 | 2 / 6.21 |
| 1980 | GHA | 0.00558 | 0 | 0/2 | 5 / 34.62 | 1 / 1.05 | 0 / 0.00 |

- All 11 tags had zero export receipts at the first pulse of each run, even where imports were charged. Receipts appeared at the second. This is consistent with market update timing; it does not prove the cause. No FX change accompanied the charges. These 11 countries are not a closed trading system.
- In 1949 USA reported 268 → 379 → 440 civilian factories at seed and the two closes while controlled factories stayed 397. The second lock estimate added 170 to 205 available civs, producing 375 × 25 = 9,375 points. In 1980 the corresponding totals were 267 → 374 → 397 with controlled factories fixed at 396; the last estimate was 154 + 193 = 347. At that pulse the export proxy was 114, versus 130 implied by the native totals. Do not mix daily held values, pulse inputs and later save counts. The CG adjustment does not isolate production from trade fluctuations.
- Kuwait alternated +3/−3 offsite civs daily May 23–30, 1949. In 1980 India removed 31 on Feb 2 in one adjustment. The final Singapore save held six against one physical civ. Do not convert temporary trade grants into permanent capacity.
- The USA requested and staffed 70 of 92 mils across 25 lines in 1949 and 41 across 14 in 1980 throughout the Full samples. The balance was unassigned. The 1980 Soviet naval queue requested 46 docks across 42 lines with 16 active. Keep requests, staffing, efficiency and physical capacity distinct.
- Matched `produced` gains from post to close: Kuwait steel projects 183 (1949) +191.20 and 189 (1980) +190.66; Singapore agricultural project 193 +208.48 and water project 217 +193.32. Native free civs could read zero while assigned factories did work. This does not demonstrate construction with zero assigned factories. Japan's last 1980 conversion had one assigned factory but no saved speed.

### Controlled USA construction

Matched all 41 `general_lines` project IDs using `state_infrastructure` (cost 7,000). The 1949 interval was July 3 11:00 → July 14 01:00; 1980 March 2 15:00 → March 13 02:00. Both crossed 11 daily updates. Sum changes in `produced`, not the final instantaneous speed multiplied by elapsed days.

| Start | Active/queued | Assigned civs | Initial work | Final work | Gain | Per update | Speed at 10 civs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1949 | 19/20 | 184 → 184 | 1262.71057 | 15540.51048 | 14277.79991 | 1297.98181 | 70.54249 |
| 1980 | 19/21 | 182 → 183 | 1272.68599 | 14063.49998 | 12790.81399 | 1162.80127 | 63.95407 |

Eighteen full lines in 1949 and 17 in 1980 gained exactly 11 times their starting speed. Total work fell 10.41% between samples; full-line speed fell 9.34%. The tests did not isolate the responsible modifiers. Preserve a measured 1949 reference, not a requirement to reproduce slower 1980 construction.

### Disabled economy control

`Gameplay Rules → Economy Simulation → Disabled` was present in all four control saves. May 23 → June 2, 1949 and Jan 1 → Feb 9, 1980 each crossed one monthly tick. All 22 country pairs retained GDP, cash, debt, FX, inflation, budget balances, CG points, resource income and cost. Neither trade modifier nor held/buffer/export compensation variables appeared. Native export records increased from zero to 139 and 154 worldwide; 133 and 145 respectively recorded positive deliveries.

USA end queues had 20 of 29 and 18 of 31 active projects, with 191 and 179 assigned civs. Both staffed 92 mils and 37 docks. The control runs differed in length and queue choices from Full; they establish operation, not a causal speed comparison. Preserve the disabled path and test it again after any future cutover.

## What the audit clears for implementation

| Spec | Reusable evidence | Remaining gate |
|---|---|---|
| §2 → phase 2 | Observed domestic closes and separate COMECON debit | Agree price base and exchange convention. Distinguish commitments, cash, off-cycle transfers and floors; verify stressed settlements. |
| §3 → phase 2 | Native keys, offers, embargo screens and display snapshots | Prove a one-unit zero-free-civ order, actual delivery, cancellation and blocked route; reconcile seller and buyer once. Retain compensation until then. |
| §4 → phase 3 | Stock movements, licences and existing aid paths | Two buyers against one stock, embargo mid-delivery, partial refund, default, credit without duplicate draw, aid without buyer debit. Check domestic cash cannot substitute for FX. |
| §5 → phase 4 | State factors, owner cache, target solver, company pools | Capture both starts before removing buildings. Transfer one occupied state once, isolate extraction and residuals, hold prices and volume constant to test non-compounding rent; reload across a decade change. |
| §6 → phase 5 | Native availability, CG estimate and point costs | Measure net parity, separate docks, test funded progress at 0/.4/.9/1.7 discretionary IC with CG absorbing the pool, a simultaneous import and equipment instalment. |
| §7 → phase 6 | Power and office targets, heavy-industry policies, COMECON | Compare AI and human constraints at every cutover; observe plan penalties, energy shortfalls and late-game production. |
| §8 → phases 2–6 | Disabled controls and Full baseline | Repeat after changes; test reload and duplicate grants/charges. Profile state passes and iteration order. |
| §9–10 → phase 1 exit | Two measured starts, 44 reconciled windows, native queue and control samples | Retain measurements for regression comparisons. Year-one and long campaigns remain future calibration work. |

**Phase 1 complete.** The audit establishes present behaviour, not a conversion rate, a performance budget or validation of a replacement system. Temporary diagnostics are not part of the shipped simulation.
