# Monetary trade: Phase 2 preparation

[Specification](economy_industrial_capacity_spec.md) · [Phase 1 evidence](economy_phase_1_audit.md) · [Interface contracts](economy_phase_1_5_handoff.md)

**Current at `70e4507202`:** [signed trade contract](economy_finance_trade_inventory.md#current-trade-contract), [runtime results](#t4-runtime-and-trade-tab-verification) and [Phase 2 exit assessment](#phase-2-exit-assessment). A and D are proposals. B-series experiments and T1–T3 describe their own revisions; instructions to retain native delivery or compensation are historical. Paths are relative to `Cold War Iron Curtain/` unless marked **game** (installed HOI4 1.20).

**Status:** B1–B20, Phase 2A and the T4 cutover are complete. The [monthly recorder](economy_finance_trade_inventory.md#production-recorder-cwic_ft1) remains off by default. See the [handoff](economy_rework_handoff.md) for the Finance migrations and outstanding decisions.

## A. Accounting standard

### A1. Use explicit units, not historical dollar labels

Adopt **one existing raw treasury point as one domestic accounting unit (D)** for that country and **one raw reserve point as one external settlement unit (X)**. Preserve numeric balances at adoption, including outstanding debt. X is the common market numeraire, not a claim about the dollar value of the reserves. D is country-specific. Compare bilateral amounts in X, never by adding countries' D balances. Historical price calibration and the display denomination remain separate decisions. No inferred million-to-billion migration.

`common/scripted_effects/StartupMoney.txt:4–12,362` says millions and clamps the initial stock to 5–50,000. `IC_Economic_Scripted_Effects.txt:1082` says billions. The Finance displays and ×1,000 copies do not reconcile those comments. A redenomination would also require debt, events, grants, costs and thresholds to migrate together. Until calibrated, label the unit, keep raw values in the ledger and convert only at a named boundary.

| Quantity | Unit and period | Rule |
|---|---|---|
| `grossdomesticproduct` | Real output units/year at a fixed reference price basis | Preserve each bookmark's measured starting level. Use `/12` once for a monthly base. Never post GDP as cash or use PPP as an exchange rate. |
| Domestic nominal base | D/month | For new nominal projections only: annual real output / 12 × domestic price index × base D per real unit. Set both factors to 1 at the chosen start for compatibility, not for historical comparison. Do not change existing tax or spending routines in Phase 2. |
| `currentMoney`, `currentDebt` | D at a date | Treasury and outstanding domestic-book principal. Record the original currency and remaining foreign principal separately for external loans. A converted memorandum value is not another liability. |
| `CWIC_fx_reserves` | X at a date | Liquid external stock. Separate encumbered X, restricted clearing and undrawn credit. No resetting the stock on a trade refresh. |
| Income, expenses, service and external flows | D/month or X/month, as labelled | Sum dated postings. `IncomeCheck` precedes debt service; `display_balance` includes it. Include off-cycle postings in stock reconciliation, not a second deduction. |
| Native commodity | One engine resource unit available for a named interval | A recurring rate, not a warehouse. One unit supplied for a month is one unit-month. Replace or expire the previous rate. Never accumulate it as physical stock each day. |
| CG | Native unit-month by category, or explicit inventory units where the item supports storage | No automatic conversion between a resource, a production point, a finished unit and a factory. Name the conversion and consumer in the registry before enabling it. |
| Goods, freight, insurance | X per billed unit or unit-month | Store the price basis and period. Quote services to their own beneficiaries. Never divide an already monthly quote by 12. |
| Exchange and inflation | `e = D per X`, positive; price indices dimensionless | D cost = X due × payer e. Seller proceeds use seller e. D budget converted to X divides by e. No reciprocal ambiguity. Inflation rates are fractions per stated period; a 2% month multiplies an index by 1.02. |

For initial **comparison quotes** only, use `e = 1` at both starts and `P_X = global.<item>BasePrice / 1000` for the ten currently valued goods. This reproduces the uncapped legacy import valuation (`IncomeGenerator.txt:1271–1376`); it does not prove parity, a historical FX rate or a coal price. No second `/1000`. Before live cutover, approve the opening FX conversion, the policy source for changes to e and the price series for each item. A missing or nonpositive rate blocks a monetary quote. A free transfer needs explicit aid terms.

Lock the unit price, FX rate and delivery window for each accepted batch. A floating or indexed renewal requires a new quote and affordability check. A future X liability remains in X; revalue its displayed D equivalent at the current rate without posting cash. Do not inflate a current market price a second time. Historical observations must carry currency, physical unit, date, nominal/real basis, reference year and deflator; convert to a common basis once. No fabricated continuous series between starts.

### A2. Precision and settlement policy

**Known:** game `documentation/script_concept_documentation.md:190` specifies fixed-point arithmetic for math expressions. The audit contains five-place save readings (1980 USA GDP 19,823.89566; 1949 Kuwait 0.16799), and `IC_Financial_Scripted_Effects_for_Content.txt:138` uses 0.00001. These observations do not establish exact arithmetic resolution, overflow behaviour or maximum safe intermediate. The startup clamp is a policy value, not an engine limit. Do not infer money precision from a modifier's tooltip decimals.

**Proposed:** settle to 0.001 X and 0.001 D, with signed residuals carried per agreement, currency and beneficiary. Keep input precision until calculating a batch total. Round to nearest tick, ties away from zero, once per payable leg. Compute the amount once and mirror that same X amount on both sides. Round each domestic conversion separately. Reverse a posted amount by reference, never by recomputing at today's rate. Compare holds against the payable amount, not a rounded display. Do not store an entire national balance as an integer tick count.

- Minimum tradable quantity: one whole native unit. For each positive commercial sale require at least one settlement tick after aggregation. If a one-unit quote cannot meet that threshold, aggregate over a declared billing interval or revise the unit scale before enabling the item. Do not silently give away goods, round every order up or force a larger lot. Prohibit zero-value paid legs after conversion. Exact zero is valid for aid, not missing prices.
- Example: three X invoices of 0.3334 carry +0.0004, −0.0002 and +0.0002 after postings of 0.333, 0.334 and 0.333. At termination retain the final sub-tick difference in a reported rounding reconciliation, not spendable funds. Allocate any split-payment remainder deterministically by largest fractional remainder then stable beneficiary ID. The sum paid must equal the invoice.
- Keep fractions in calculations, percentages in presentation. For quantities larger than a safe product, split into bounded chunks, carry the remainder and round once at invoice close. Avoid `GDP × 1000`, multiplying by a percentage before normalising it, and summing every national stock in a single world variable. An out-of-range quote must fail before mutation; no clamping balances to hide overflow.

**Numeric proof required in an isolated game test:** compare literal, addition, multiplication, division, inline math, script variable and save/reload results for ±0.00001, ±0.0005, ±0.001, 0.3334, 0.16799, 19,823.89566 and 50,000. Verify repeated small debits against the largest stock, negative reversals and conversion round trips. Probe increasing positive and negative magnitudes and products on disposable variables only; record the last exact safe value per operation, not just the final display. Bound all proposed products, aggregates and residuals against the measured envelope with headroom. If sub-tick carry or the required range fails, change the representation before implementation. Do not use production balances to probe overflow.

### A3. Closing identities

```
free D = posted treasury − open public D holds
free X = posted reserves − open X holds
closing treasury = opening treasury + posted D receipts − posted D outlays
closing reserves = opening reserves + posted X receipts − posted X payments
ending principal = opening principal + draws − principal repaid − explicit write-offs
```

A hold is not an outlay. Negative free funds after a shock signal a funding gap; stop discretionary reservations and resolve commitments by priority. Never create a positive balance by flooring after delivery. Domestic printing cannot cover an X shortfall. Reserve cover is free X divided by expected monthly X import payments; no payable imports means not applicable.

Pay particular attention to `IC_Economic_Scripted_Effects.txt:1011–1019`: peg drain currently subtracts reserves then floors at zero. Reconcile the actual funded drain and report unmet intervention, not a fictitious full payment. Do not silently repurpose a display refresh as an account mutation.

Reconcile the external cash change by merchandise, services, income/transfers, financing and intervention. Record delivered but unpaid goods as a payable/receivable, not immediate reserve income. Record prepaid goods as an advance until delivery. Clearing entries are non-cash. Show revaluations, write-offs and rounding separately. Preserve peg intervention, inflation-related FX operations and off-pulse costs such as COMECON dues in their actual accounts. Identify an explicit external counterparty for every payment leaving the modelled countries. A private transaction can change national FX without changing public cash.

## B. Native trade feasibility

### B1. What the installed game and mod establish

This section covers source evidence only. Absence of a documented effect is not proof of impossibility. The Phase 1 saves establish the existing accounting baseline; see B4 for the separate experiment.

| Question | Evidence | Consequence |
|---|---|---|
| Can a buyer with no civilian factory import? | Game `documentation/effects_documentation.md:3152–3159` describes `create_import` only as creating trade. CWIC `common/resources/00_resources.txt:5–60` sets 0.125 CIC per raw unit and 0.20–0.25 per CG unit. Native deals round up to at least one factory. Game `modifiers_documentation.md:4655,5029` lists cost modifiers, not a documented no-payment mode. | Do not treat a request, a lower rate or a compensating offsite civ as a zero-civ success. No supported independent payment override established. Test zero total and zero free separately. |
| Can a script supply a production line? | Game `modifiers_documentation.md` lists `country_resource_<Resource>` and `country_resource_cost_<Resource>`. CWIC `common/dynamic_modifiers/0_dynamic_modifiers.txt:231–233,256–266` uses both families; `IC_dynamic_modifiers.txt:960–961` pairs CG production and cost. | First candidate: constant country supply and cost modifiers with replaceable amounts. Verify net usable supply, refresh timing, export leakage, demand and actual line progress. A tooltip change alone fails. |
| Can the seller be depleted once? | Game `effects_documentation.md:2057–2073` changes **state production**, even when temporary. `:4597–4609` grants rights to state resources, not a fixed contract quantity. Existing market refunds and `min_export` remove or return supply before a sale. | Partition a seller's pre-trade rate into domestic, reserved, shipped and unsold portions. Do not charge an already withheld unit again. Prefer country adjustments over changing deposits or rights. Never let imported supply become new domestic output or an automatic re-export. |
| Can individual deals be queried or cancelled? | Game `dynamic_variables_documentation.md:777–790` exposes country surplus, consumed, exported, imported and produced by item. In CWIC exported means offered, not sold. `send_embargo` and `break_embargo` are partner-level effects. No per-deal cancellation or shipment receipt found in the installed effect list. | National deltas cannot attribute a partial delivery to a seller. A custom Cancel button must not promise native cancellation. Isolate or drain existing native deals before cutover; otherwise block migration. |
| Can shipping be retained? | Game `common/defines/00_defines.lua:335,432–434` couples trade convoys to range and disruption. Game `dynamic_variables_documentation.md:217–222,847–848` exposes country `convoy_threat` (0–1), convoys destroyed **by** that country, and port constructions. | None is the surviving fraction of a specific route. Native transport needs verified route data. Hybrid fallback: separately budget land and overseas flows; use a calibrated aggregate only after testing port access, available merchant shipping and disruption. Do not deduct losses twice or claim native interception. |
| Can AI buying be disabled independently? | Game `00_defines.lua:2414–2417` limits tradeable factories and describes AI cancellation below a delivery fraction. `IncomeGenerator.txt:1251–1258` gates scripted raw automation for humans; `IC_Consumer_Goods.txt:1214–1410` also admits AI. | No per-country native AI off switch established. Global defines affect Disabled too. Turning off scripted auto-buy or hiding a button does not isolate native AI. Inspect unobserved AI tags and human controls, not observer mode alone. |
| Will the UI and CG agree? | `common/on_actions/00_on_actions.txt:5–13,79–84` separates daily compensation/display from the world tick. `IC_Consumer_Goods.txt:1344–1358,1455` reads native imports, offers and surplus for coverage. `:615,1714–1725` builds five input pools from **produced plus imported**; `:958–990` spends steel from that pool. | A seller cost modifier may shrink surplus without reducing the CG pool. A buyer grant may appear as production, not imports. Trace each counter before supplying any scripted delta. Reconcile production, CG, domestic GDP, offer lists, native tooltip and custom ledger separately. |

### B2. Decision and experiment order

**Test a hybrid first; do not select it yet.** Finance and contracts remain scripted. Attempt native consumption through paired country modifiers without creating a native purchase. A fully native delivery path wins only if it also proves zero payment, attribution, isolation and cancellation. A fully scripted market can supply script-only goods; it is not a replacement for native industrial inputs unless a working bridge exists. If no bridge passes, retain the current route and compensation and report a blocked cutover. Do not run parallel payable markets for the same item.

Use disposable test starts after approval. No changes to the review prototype or normal playset are required now. For each run keep a control and a single-change variant from the same paused save. Record the bookmark, rule, tag, AI status, laws, active native deals, buyer/seller, item and intended result. Save before action, after the first refreshed daily tick, at monthly close, after cancellation and after reload. Keep both parties' readings and the UI/log evidence; do not infer line progress from a budget delta.

1. **Baseline and payment.** Test one steel unit with a real shortage, no stock buffer and no other changes. Compare positive free civs, all civs busy, and a synthetic zero-total-civ buyer. Phase 1 Singapore has one civ, not zero. Track free, allocated, project and offsite civs, construction progress, CG compensation and native deal count. Reject even temporary factory use. Verify a line with a binding shortage separately if the zero-civ fixture cannot produce.
2. **Bridge.** With no native contract, apply a one-unit buyer supply rate and matched seller withdrawal for one interval. Test two export laws, withheld versus spare domestic supply, and one raw input plus one finished CG category. Compare `resource`, `resource_produced`, `resource_imported`, `resource_exported`, `resource_consumed`, CG pools, line shortage and per-tick output against control. Repeat an unchanged refresh and reload, then expire it. The original balances must return without a residual, compounding, duplicate offer, GDP rise or second buyer benefit.
3. **Exclusivity.** Give two buyers one contested unit. Reverse processing order. Attempt a manual native deal, an AI purchase and a scripted automatic purchase against the same seller. Test cancellation, a pre-existing native order, embargo and lost seller control. Check that neither the vanilla UI nor delegated buying can create a second purchase. Include existing focus imports and CG promises from the Phase 1 audit. Failure to isolate any buyer blocks cutover.
4. **Transport.** Compare adjacent land, open sea, unavailable ports, reduced shipping, disrupted route and restored access. Record actual convoy usage, native deliveries and availability of script signals. Verify no overseas penalties on a land agreement and no phantom imports during blockade. If only aggregate signals are usable, approve an explicit aggregate capacity model before promising overseas delivery.
5. **Regression.** Repeat the passing route at both starts under all three Q7 presets. Changing controller cannot duplicate an order, hold or payment. Reconcile B3 and D across a reload. Keep the world refresh in the existing UNS monthly owner; test country iteration order before relying on same-month prices.

### B3. Supply reconciliation

For a non-stock resource, compare **rates for the same interval**. Domestic origin net of extraction costs = domestic allocation + export allocation + unallocated remainder. Within the export allocation, availability = initial allocation − active unshipped reservations − dispatched quantity. Do not subtract an existing native withholding and its matched reservation twice. Unsold withheld output stays withheld unless a defined law refund returns it once. A buyer receives delivered, not dispatched, quantity. No inventory carry for an expired rate.

For stock goods, ending on-hand = opening + completed production + receipts − domestic use − dispatches − local losses. Free stock excludes active unshipped holds. Track goods in transit separately: opening transit + dispatches − arrivals − transit losses = closing transit. Reconcile seller, carrier and buyer in the same physical unit. One delivered unit can feed one destination; a CG input allocation and a military line cannot spend it independently.

### B4. First in-game experiment: reject direct one-for-one modifiers

HOI4 1.20.2.0.25c1, 23 May 1949, hands-off USA, AI Singapore and Japan. Two fresh starts with temporary overlays, not a forked save. Removed Singapore's industrial complex, disabled trade compensation on the three test tags and used `country_resource_steel` for the buyer and `country_resource_cost_steel` for the seller. Day 1 is 23 May. Read country counters daily at 22:00 and production lines in forced plaintext saves the next morning. The test runner's intentional failure checkpoints generated the saves. Discarded an earlier run where logging overwrote the cost input.

**Numeric envelope.** Both signs of 0.00001, 0.0005, 0.001, 0.16799, 0.3334, 19,823.89566, 50,000, 100,000, 1,000,000, 2,000,000, 2,200,000, 5,000,000 and 10,000,000 survived literal assignment and all 13 baseline saves. Adding 0.00001 then subtracting the original returned 0.00001. Doubling then halving returned the original in both variable effects and inline math. These are tested samples, not overflow limits. Reload, repeated settlement and non-exact conversion remain open under A2.

**Buyer.** Singapore reported zero total, free, project and compensation civs and zero steel imports on days 2–41. The last two columns sum steel `amount` and `need` on staffed lines with saved speed. They do not measure total national demand.

| Day | Offer policy | Applied | Produced | Offered | National balance | On lines | Still needed |
|---|---|---:|---:|---:|---:|---:|---:|
| 6 | Normal | 1 | 1 | 1 | −5 | 0 | 4 |
| 10, 13 | Normal | 12 | 14 | 10 | −1 | 4 | 0 |
| 17 | Normal | 0 | 0 | 0 | −5 | 0 | 4 |
| 25 | Reduced | 0 | 0 | 0 | −5 | 0 | 4 |
| 29 | Reduced | 1 | 1 | 0 | −4 | 1 | 3 |
| 33, 36 | Reduced | 5 | 6 | 0 | +1 | 4 | 0 |
| 39 | Reduced | 0 | 0 | 0 | −5 | 0 | 4 |
| 41 | Normal | 0 | 0 | 0 | −5 | 0 | 4 |

A one-unit grant was entirely offered under normal policy. A diagnostic `min_export = -0.70` on days 23–39 let that unit reach line 258: two active factories, steel 0/2 supplied on day 25 and 1/2 on day 29. Speed rose from 0.97110 to 1.06499; efficiency also changes, so this is not an isolated throughput estimate. Five units produced six even without offers. Do not change national export policy to deliver a contract.

**Seller and reversal.** From day 13 to 15, withdrawing the US cost of 12 restored production from 9,976 to 9,988, offers from 6,983 to 6,992 and domestic balance from 2,882 to 2,885 at unchanged consumption of 111. Only three domestic units returned. On day 14 the modifier had changed but the counters still showed the previous rate. Reapplying 12 on day 11 and five on day 34 did not stack. Singapore's basic CG balance moved from +1 to −8 after the first withdrawal; its produced and offered counters had already changed across monthly close. No proof of CG coverage, unique allocation or GDP neutrality.

**AI.** Apply a 1,000 steel cost to Japan on days 4–20. With the normal tradeable factory fraction, Japan bought 168 steel from the USA for 21 CIC on 27 May. With only `NAI.TRADEABLE_FACTORIES_FRACTION` changed from 0.8 to 0, Japan imported none at day 6. Across all countries the day 13 saves contained 60 steel routes versus zero. The zero setting still left 49 CG routes costing 109 CIC. This global setting cannot preserve Disabled independently or prevent all second purchases.

**Decision.** Keep the production path unchanged. Next test whether a buyer can receive exactly one usable unit without increasing domestic production or offers and whether a seller can reserve it once. Use matched saves, fixed staffing, normal export laws and a reload. Require a rule-specific AI control and separate CG accounting before cutover. The test did not cover native zero-cost purchases, human controls, transport, Disabled or 1980.

### B5. Negative resource costs: exact quantities, incomplete market isolation

Three isolated 1949 starts: Full with `min_export = -1` applied to existing countries on day 1, Full with normal offers, and Disabled with native trade intact. No AI define changes. Both Full fixtures used B4's zero-civ Singapore and removed compensation on the three test tags. Set `country_resource_cost_steel` to minus the order in Singapore and plus the order in the USA. These are fresh starts, not identical AI histories.

| Order | Singapore produced | Offered normally | Usable normally | Usable with offers suppressed | US production with suppression |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 | 1 | 9,987 |
| 5 | 5 | 4 | 1 | 5 | 9,983 |
| 12 | 12 | 9 | 3 | 12 | 9,976 |

Usable means produced less offered, before consumption. Singapore had zero steel imports. Both sets of results held at `local_resources_factor` 0 and +0.50 (days 6/10/13 and 22/25/28). With offers suppressed, the five-unit order met five units of demand; twelve left seven spare. Staffed lines with saved speed received 1/4, 4/4 and 4/4 respectively. The fallback of granting six and charging one produced six at baseline and nine in the boosted normal-offer run, missing the target of five.

**Reload and withdrawal.** Reloaded the active 5 June save. Reapplying twelve on day 14 did not stack. Cancellation on day 17 took effect by day 18 in both runs: Singapore returned to zero production and a five-unit shortage, US production to 9,988. US consumption diverged by two on day 19. The loader reported errors in the plaintext save, including upgrade and AI strategy data. Only the observed economic counters passed, not full save equivalence.

**Remaining conflicts:**

- With the same 1,000 steel cost shock, AI Japan imported zero steel under suppression, 168 with normal offers and 192 for 24 CIC in Disabled on day 6. Disabled retained 139 native routes then. This tests continued trading, not complete rule parity.
- Suppression still allowed Belgium to receive 32 aluminium from its subject DOC for one CIC. Check `extra_trade_to_overlord_factor` in `common/autonomous_states/Protectorate.txt` separately. The day 9 save also contained 72 CG routes requesting 165 CIC and delivering zero, gone by day 10. Suppressing offers does not disable order creation.
- Day 10 Singapore consumed all five steel while `cwic_res_steel_pool` also held five. `IC_Consumer_Goods.txt:1714–1728` starts from production plus imports. This proves overlapping availability, not a second completed consumption. Negative costs count as production; exclude receipts from domestic output and resale.

**Next test:** retain signed costs in the sandbox. Isolate subject privileges and scripted CG orders under Full only, then reserve CG inputs from the same physical balance before releasing supply to native lines. Require no duplicate routes, no second allocation and an unchanged Disabled control. Do not ship blanket export suppression.

### B6. Subject trade and exclusive steel allocation

Four disposable 1949 starts, seven plaintext checkpoints each (days 2, 6, 9, 10, 13, 16 and 19). Both Full runs used B5's offer suppression and zero-civ Singapore. The trial added `extra_trade_to_overlord_factor = -1`, skipped `cwic_cg_auto_import` under Full and capped basic goods by available steel **after** applying the production floor. The control retained the privilege, automatic buyer and floor. Neither changed AI defines.

| Full, June close | Control | Trial |
|---|---:|---:|
| DOC aluminium delivered to Belgium | 32 | 0 |
| Native CG routes | 72 | 0 |
| CIC requested for CG (zero goods delivered) | 166 | 0 |
| Basic goods produced from a two-steel reservation | 75 | 40 |
| Steel charged before pool clamping | 4 | 2 |

DOC's reported privilege fell from 1 to 0. No native export records appeared at any trial checkpoint. The control's CG routes disappeared by day 10, so checking only after settlement would miss them.

**Allocation test.** The USA surrendered five steel per interval. Singapore received only the unreserved remainder through negative costs. Reserving zero, two and five left five, three and zero for native use. Repeating the full reservation did not stack; cancellation restored US production from 9,983 to 9,988. Only the two-unit reservation crossed monthly close. The fixture supplied the real basic-goods allocator with 100 requested units, tier 2, ample coal and the reserved steel instead of the native pool. At 0.05 steel each, 40 units exhausted the reservation. The control's floor raised output above the cap, then the pool clamp hid the overdraft. A floor needs a funded substitute or an explicit shortage.

**Disabled.** Both fresh starts retained DOC's privilege and 32 aluminium delivery at June close. Neither loaded the suppression modifier. Under the same steel shock Japan bought 184 for 23 CIC in the trial and 192 for 24 CIC in the control. Native trade remained functional; different AI orders preclude an exact parity claim.

**Next test:** derive reservations from actual demand rather than fixture quantities. Reconcile all four CG categories against shared inputs, including rounding, shortages and unused reservations. Check newly released subjects, other autonomy levels and the 1980 start before generalising the privilege offset. These tests do not establish manual trade isolation or justify production cutover.

### B7. Demand-driven allocation under isolation, 1980

Two instrumented hands-off starts on 1 January 1980: current economy versus Full with B6 suppression, no automatic CG orders and **no replacement imports**. The trial used the existing demand, capacity, tier and eligibility calculations. It allocated only after startup, at the February and March closes. This measures scarcity without trade, not expected output under monetary trade.
Native industry had first claim. For each input, start with nonnegative native surplus after adding back the previous reservation. Limit each category to the lesser of planned units and rounded demand, then cap it by every required input. Allocate basic goods, durables, vehicles and electronics in that order. Deduct fractional recipe costs from common pools, round each country's total input requirement up once and replace its native cost modifier. Here `coal` is the existing electricity slot.

| Category | February target | February output | March target | March output |
|---|---:|---:|---:|---:|
| Basic | 4,853 | 3,423 | 4,724 | 3,317 |
| Durable | 908 | 606 | 951 | 642 |
| Vehicles | 179 | 139 | 200 | 161 |
| Electronics | 195 | 181 | 206 | 193 |

An independent integer calculation matched all four outputs and five reservations in 421 country-months. The 4 February and 4 March saves matched the reservations. All 210 returning countries carried February's amounts into March. Four reduced at least one hold, releasing two steel and five electricity units before new increases elsewhere. February rounding alone reserved 14.98 more steel than the fractional recipes used. That difference was unavailable to native lines, not inventory.
**Shortages.** In each month 117 countries had a positive target and 85 produced nothing. In February 74 of the 117 had no electricity surplus and 60 had no steel surplus. On 4 February staffed native lines in the sampled countries reported 492 steel supplied and 109 missing. Reversing category priority offline changed Brazil and Indonesia in both months. Brazil's February mix changed from 64 basic and four durable goods to 50 and nine. Priority is a policy decision.
**Market isolation.** No native routes appeared in five trial saves (days 6, 28, 34, 57 and 63); the control had 291, 342, 328, 325 and 305. Twenty subjects covered six autonomy types. The blanket privilege subtraction zeroed puppets, integrated puppets and protectorates but pushed colonies to −0.5, dominions to −0.8 and Eastern Bloc subjects to −1. Cancel only the actual privilege in a future trial. Newly released tags and manual buying remain untested.
**Timing.** Wall seconds between the first and last country CG log markers, then between consecutive daily markers spanning the close:

| Month | Current CG span | Trial CG span | Current day | Trial day |
|---|---:|---:|---:|---:|
| February | 0.577 | 0.548 | 1.833 | 1.802 |
| March | 0.447 | 0.451 | 1.735 | 1.731 |

Both games ran concurrently. The spans include intervening work and log buffering. Two samples with different trade activity cannot establish a speedup or price the future matching engine.
**Next test:** supply unmet inputs through a non-paying shadow market with constrained sellers. Compare the same demand snapshots before and after imports, keep electricity separate from internationally tradable inputs, and measure the cost of matching. Do not use output floors to conceal missing supply.

### B8. Shadow commodity market, February and March 1980

Offline Python replay of B7's 211 and 210 country snapshots. No game balances changed. B7 did not record FX. Joined all tags to the **separate** Phase 1 `econ80_pre` (31 January) and `econ80_stable` (28 February) saves for reserve and price proxies. Each month starts independently with those reserves, without other holds. No credit, same-month recycling of receipts, shipping, sanctions or distance limits. This is an upper bound on access, not a forecast.

Protect domestic industry and the inputs for the entire domestic CG target before offering surplus. February offers were 25,963 steel, 11,696 aluminium, 17,348 oil and 7,849 tungsten. Do not offer electricity or re-export imports. Match negative native balances first, then expand B7 production in category order. Give each buyer one native unit or one complete CG production increment per round, in tag order. Reject incomplete input bundles. Draw from the largest opening seller first until exhausted. Charge the incremental difference on each cumulative buyer/seller/item invoice at A1 prices, rounded to 0.001 X. Credit exactly the same amount.

| Result | February | March |
|---|---:|---:|
| Buyers | 140 | 139 |
| Bilateral item invoices | 247 | 246 |
| Native deficit units filled, all four items | 1,237 | 1,231 |
| Steel traded, including CG inputs | 370 | 376 |
| Aluminium traded | 221 | 222 |
| Oil traded | 672 | 661 |
| Tungsten traded | 18 | 17 |
| Total invoices, X | 1.663 | 1.597 |
| Largest buyer debit as a share of reserves | 1.60% | 1.58% |

All four tradable native deficits cleared. These are country resource balances, not verified deliveries to individual lines. No buyer exhausted its proxy reserves. The preliminary prices and access assumptions make the normal run a weak affordability test.

| CG output | February isolated | February matched | March isolated | March matched |
|---|---:|---:|---:|---:|
| Basic | 3,423 | 3,679 | 3,317 | 3,572 |
| Durable | 606 | 691 | 642 | 730 |
| Vehicles | 139 | 160 | 161 | 183 |
| Electronics | 181 | 194 | 193 | 205 |
| Countries producing any CG | 32 | 43 | 32 | 43 |

**Electricity:** 74 of 117 target countries still produced nothing each month. Removing only the domestic electricity constraint in the matched model met every target. That would require 115 and 114 additional whole electricity units respectively for CG across countries, excluding existing native power deficits. Electricity never traded. Verify the `coal` counter against actual power availability before changing generation or recipes.

**Stress tests:** zero FX reproduced B7. Allowing only 0.1% of each reserve stock funded 607 and 626 native deficit units, with 34 CG producers each month. Limiting each seller to one unit per commodity filled 207 and 213 native units. Reversing buyer order under that cap changed the item quantities received by 104 and 90 buyers respectively. Do not use alphabetical priority in production.

**Cost and checks:** median clearing time was 0.84 ms per month in both Python replays (seven batches of ten, excluding input preparation and validation). This does not measure HOI4 performance. All twelve scenarios reconciled bilateral payments, capacities, physical inputs, domestic production floors at B7 output and budget limits.

**Next test:** trace the electricity balance from generation through native industry to CG at both bookmarks. Compare domestic supply options against the same targets before selecting a scarcity policy. Test proportional rationing and realistic FX commitments before treating the matching results as a settlement design.

### B9. Electricity: factory fulfilment versus spare fuel

**Do not interpret B8's missing `coal` units as a generation shortfall.** `resource@coal` is a signed resource balance, not electricity delivered to factories. The installed `common/defines/00_defines.lua:24,627–632` selects coal, gives 9 energy per resource and 10 base energy per country, and scales consumption with factory count. `energy_ratio` reports factory fulfilment. Neither counter gives spare grid capacity.

Two hands-off starts, normal trade at the first close. Country readings at 22:00 on 1 June 1949 and 1 February 1980:

| Counter | 1949 | 1980 |
|---|---:|---:|
| Countries | 187 | 211 |
| Produced / imported | 3,422 / 152 | 3,478 / 112 |
| Offered / consumed | 1,995 / 477 | 2,029 / 497 |
| Sum of signed balances | 1,096 | 1,049 |
| Countries below full factory power | 6 | 5 |
| Countries with factories, full power and zero balance | 102 | 130 |

For every fully powered tag, production plus imports less offers and consumption equalled the logged balance. The exceptions were the underpowered tags. Next-morning saves recorded fractional unmet `energy_production_cost.need`; saved amounts matched logged consumption for 186/187 and 208/211 tags. Do not subtract native consumption again from `resource@coal`.
**CG accounting.** `IC_Consumer_Goods.txt:1714–1728` starts its separate pool from production plus imports, before native consumption or export withholding. Recipe costs reduce that variable, not the engine balance. The 1949 USA reported 747 produced, 24 imported, 523 offered and 242 consumed: six spare. The CG calculation spent 120 and retained 651. Singapore spent one on paper with zero supply and full native power. This is overlapping accounting, not evidence of two engine debits. A mandatory second fuel bill for all CG would require a separately justified incremental load.
**Live probes.** After the close, suppressed trade and varied the country coal cost by −1 and +1. US production went from 747 to 748 and 746 in both starts. The −1 adjustment added exactly one for only 120/186 and 135/211 comparable tags. Legacy compensation remained active and also reads that modifier (`IC_Trade_Scripted_Effects.txt:948–950`); the cause of divergent responses is unresolved. Raising and lowering factory consumption did not reliably refresh native usage: 1949 Soviet use moved from 105 to 209 and 54, while 1980 Soviet use stayed at 72. Do not infer immediate savings from a modifier tooltip.
Capital construction raised saved renewable levels from 6 to 192 and 16 to 226. No matched country's production rose over the observation window. `00__societalbuildings.txt:79–154` gives renewable and fossil plants a local factory consumption reduction of 5% per level, nuclear 25% and fusion 75%. The experiment did not measure generation in MW.
**Offline dispatch.** Freeze first-close CG targets and tiers, assume other inputs available, use the post-suppression balance before the cost probes. Protect native use first. The following compares the *additional* CG bill convention with hypothetical supply changes, not actual building yields. Transfers maximise whole units across reciprocal engine neighbours after reserving sellers' targets, without transit or losses. Neighbour status does not prove an interconnector.

| Scenario | 1949 producing / 122 | 1980 producing / 117 | Remaining combined gap, 1949 / 1980 |
|---|---:|---:|---:|
| Domestic only | 45 | 43 | 123 / 125 |
| One unit per neighbour link | 85 | 67 | 62 / 89 |
| Unlimited direct links | 88 | 68 | 48 / 74 |
| One extra local unit per deficit country | 114 | 108 | 40 / 48 |

The local case adds 83/77 units; capped links move 61/36. These are not equal-cost investments. The flow maximises volume, not countries served. Under the 1980 link cap, basic-first gave 4,183 basic and 779 durable goods; proportional allocation with leftover units assigned basic-first gave 4,126 and 798. With no additional bill, 114/122 and 108/117 target countries already had full native power, including 69 and 65 with zero surplus.
**Next test:** isolate compensation and trace whether native shortages already reduce the capacity feeding CG. Compare observed output against an unchanged control before applying any `energy_ratio` penalty. Keep metallurgical coal separate. Do not add another universal electricity cost or treat neighbour links as a live grid.

### B10. Native factory response and scripted grid comparison

Four isolated 23 May 1949 starts, eight saves each. Both pairs suppressed trade and removed factory compensation through day 22. The first compared unchanged power supply with removal of day 4 coal production, partial restoration, a country consumption modifier and full restoration. The second repeated the supply shocks with native energy costs disabled, comparing a scripted penalty with no penalty. These are fresh starts, not identical saves.

**Native response.** US median speeds relative to the paired control. Construction matched project ID, type, location and staffing. Production matched line and variant IDs and staffing, excluded input shortages and divided speed by summed active efficiency. Counts vary by checkpoint.

| Day | Factory fulfilment | Construction | Production |
|---|---:|---:|---:|
| 4, baseline | 100% | 100% | 100% |
| 10, no coal | 0.444% | 64.26% | 55.27% |
| 14, partial supply | 50.35% | 81.19% | 76.08% |
| 22, restored | 100% | 100% | 100% |

Day 10 matched 17 projects and 14 lines. A day 15 offset of −1 to `factory_energy_consumption` left US fulfilment at 0.444% on day 18 despite a reported modifier of −1.08. It did not reliably turn off native demand.

**CG does not inherit the line-speed penalty.** All 25 countries with worse fulfilment than control on day 10 had the same counted CG factories as their controls. Both US runs credited 79 × 25 = 1,975 points. Before input caps both planned 616 basic, 152 durable, 100 vehicle and 166 electronics units. The control produced that plan; the shortage produced 308, 76, 50 and 83. The separate recipe caps and floors matter even when capacity points are unchanged.

**Global switch, not rule isolation.** Zeroing `NProduction.BASE_ENERGY_COST` and `ENERGY_SCALING_COST_BY_FACTORY_COUNT` gave every observed country full native fulfilment at all eight checkpoints. Both day 10 saves reported zero native energy amounts and needs. These defines also affect Disabled. Do not ship them as a Full-only solution.

**Scripted comparison.** Both neutral runs bypassed CG coal costs. The test grid divided 10 plus nine times current production by 10 plus nine times the first run's day 4 consumption, clamped to 0–1. This frozen load tests response, not a generator or evolving demand model. Applied the missing fraction as an additive penalty divided by 4.5 for production and five for construction; scaled CG points directly by one minus 20% of the missing fraction. At the US day 10 trough the grid retained 84.33% production speed (16 lines), 87.56% construction speed (only two matched projects) and 1,582 of 1,975 CG points. Without a scripted penalty the neutral US run retained the full CG plan. The scripted curve was milder than native and is not a calibrated replacement.

**Compensation.** Against day 22, subtracting one coal cost then adding one changed production by exactly +1 and −1 in all 186 countries without compensation. With `cwic_trade_civ_neutrality` re-enabled on day 23, only 96 and 114 respectively matched. The compensation effect reads the same cost modifier when computing refunds. Keep it out of any signed delivery path. Exact production deltas alone do not prove usable supply.

**Decision.** Retain native factory energy for the next comparison. Test a Full-only CG capacity adjustment based on `energy_ratio` instead of charging the coal recipes again. Leave native line and construction speeds alone. Validate at both starts, including Disabled. A separate grid still needs rule-safe neutralisation or explicit approval to change Disabled.

### B11. Electricity across monthly closes

**Decision: carry the hybrid into B12, not production.** Keep native construction and line penalties. Remove only the CG electricity cap and debit, and multiply the common points rate once by `0.8 + 0.2 × energy_ratio` before rounding and allocation. The coefficient is experimental. Retain metallurgical coal as a separate claim. Q7 now permits a global replacement, but the grid tested here misses real deficits. Neither alternative fixes the independent non-power input floors.

**Method.** One unshocked reference and three shocked arms per bookmark, separate hands-off starts under HOI4 1.20. Suppress offers and subject privileges, reverse only recorded offsite compensation and remove its modifier. No CG auto-buy in the first pass. Sample day 4 before shocks and log before and after the monthly CG tick. Normal, half, zero coal and restoration closed on June through September 1, 1949 and February through May 1, 1980. The March pulse read counter 59, not 60. Use dates for closes. The first US control reproduced B10's 1,975 points and 616/152/100/166 units. US production was 747 coal at both starts; day 4 consumption was 242 and 234 respectively. Half supply left 121 and 117. The grid froze demand at 10 + 9 times day 4 consumption and used B10's additive speed penalties. This is a comparator, not metered demand.

US monthly points. Output tuples are basic/durable/vehicles/electronics at zero coal. Parentheses give the plan where it differed from output.

| Start and arm | Normal | Half | Zero | Restored | Zero-coal output |
|---|---:|---:|---:|---:|---|
| 1949 current | 1,975 | 1,975 | 1,975 | 2,150 | 299/79/52/83 (597/158/103/166) |
| 1949 hybrid | 1,975 | 1,779 | 1,582 | 2,150 | 468/131/84/133 |
| 1949 grid | 1,975 | 1,778 | 1,582 | 2,150 | 468/131/84/133 |
| 1980 current | 2,025 | 1,900 | 1,900 | 1,925 | 400/76/30/50 (800/151/60/100) |
| 1980 hybrid | 2,025 | 1,711 | 1,522 | 1,900 | 565/130/48/79 |
| 1980 grid | 2,025 | 1,711 | 1,542 | 1,950 | 572/132/49/81 |

All three reproduced the unshocked US first-close output at both starts (1980: 917/184/47/89). Native half/zero fulfilment was 50.350/0.444% and 50.235/0.446%; grid fulfilment was 50.228/0.457% and 50.236/0.472%. Base energy survives zero coal. Each recovered to full power, not necessarily the same factory count or product mix. At the 1980 trough the grid credited one more factory than the hybrid. Compare rates on the available base, not raw totals across divergent AI histories.

**Physical response.** Median US speed relative to the same dated unshocked reference, with matched sample count. Match construction by project ID, type, site and staffing. Match lines by ID, variant and staffing; exclude unmet inputs and divide speed by summed active efficiency. A missing match is not zero progress.

| Zero-coal checkpoint | Construction | Production | Restored production |
|---|---:|---:|---:|
| 1949 current | No matches | 56.54% (5) | 99.71% (5) |
| 1949 hybrid | 67.13% (3) | 56.54% (6) | 100% (5) |
| 1949 grid | No matches | 83.97% (5) | 100% (6) |
| 1980 current | 80.09% (2) | 60.83% (5) | 99.23% (4) |
| 1980 hybrid | No matches | 60.84% (5) | 102.61% (6) |
| 1980 grid | 85.78% (3) | 79.62% (10) | 96.92% (9) |

Project IDs changed even at the same site; do not substitute unmatched projects. From the half to zero checkpoints, two matched 1980 water projects each advanced 2,511.54 in control, 2,019.55 under current and 2,174.96 under grid. All matched restored construction medians returned to 100%. The small line samples and changing assignments do not establish exact parity. Mean wall seconds over three equal 20-day intervals away from saves, current/hybrid/grid: 23.36/23.49/23.69 in 1949 and 23.36/22.89/23.56 in 1980. Concurrent runs and single starts cannot distinguish costs this close.

**Accounting failures.** No compensation at the recorded closes and no native routes in the first-pass US-start world checkpoints. Reject CHI at the July 1949 partial close: the fixed reduction outlasted local production and yielded −3 coal. The 1949 US current arm debited coal below zero four times in August. The hybrid spent no CG coal, but spent 52 steel, 32 aluminium, 12 oil and 8 tungsten instead of 32/20/8/5. At the same close the hybrid still had 26 steel overdraft events worldwide. Record debits before clamping; require hard limits after floors and one reservation per input before cutover. US saved GDP at the zero checkpoint matched controls (6,550.42326 and 19,831.28401). This does not validate signed delivery adjustments.

US basic coverage at the recovery close was 64.677/74.376/74.341% in 1949 and 81.250/94.140/94.687% in 1980 (current/hybrid/grid). Coverage retains history. Hybrid shortage levels then were 2/1/2/1 and 2/3/4/4. Zero-close US cash was 0/1/1 and 570.19266/570.19644/569.98423; FX was 1,046 and 3,172 in all arms. These are snapshots, not identified payments.

**Why not the frozen grid?** At the first closes Sweden had 58.296% and 68.938% native fulfilment. Freezing observed consumption instead of unmet demand credited 100% in both grid runs. Singapore kept 25 points and 14 basic units even without spare coal. With native use disabled, `CWIC_building_strategies.txt:42–79` sees surplus rather than deficit; existing plants reduce local consumption, not scripted generation. A replacement must price actual load, fuel, location and investment rather than assume the engine's incentives carry over.

**Load and generation probe.** Scale frozen demand by current civilian plus military factory count relative to day 4. Hold fuel at half. Adding 30 US offsite civs reduced scripted fulfilment from 50.228% to 46.364% in 1949 and 50.236% to 46.362% in 1980. Removing exactly 30 restored both readings. One new capital renewable level, assigned a hypothetical nine energy, raised them to 50.639% and 50.661%. Native `energy_ratio` stayed at one throughout. This proves a scripted response, not a plant yield, economically sound dispatch or working AI investment.

**Purchasing pass.** Re-enable `cwic_cg_auto_import` from startup with the same suppression. Inspect actual export records on close morning, before transient routes disappear. World CG route count / required CIC / lent CIC / units delivered at the zero-coal close:

| Bookmark | Current | Hybrid | Grid |
|---|---|---|---|
| 1949 | 49 / 241 / 240 / 0 | 50 / 222 / 222 / 0 | 48 / 219 / 218 / 0 |
| 1980 | 46 / 170 / 169 / 1 | 42 / 147 / 146 / 0 | 44 / 153 / 153 / 0 |

The single 1980 durable unit to the USA was in the save, not the earlier CG sample. The current arm recorded four delivered units at recovery. Neither alternative delivered any CG at the four checkpoints in either start. Reject CHI again at the July partial close (−9/−4/−3). Route creation changes staffing even without substitution. B12 must prevent the order, not merely suppress the offer.

**Reload.** Resume each of the six no-buy shortage checkpoints (August 2, 1949 and April 3, 1980) through the next close. The first resumed counters were 72 and 93. All six matched uninterrupted US power, points, plans, output, coverage, shortage levels, cash and FX on recovery. No compensation or routes returned. Matched US construction speed was unchanged (19 projects each); median normalised line speed matched in five runs and was 99.36% in the 1980 grid. The hybrid matched on 11 and 13 lines. No evidence of stacked penalties. This is not deterministic world replay: up to three other countries differed in output. All three 1949 plaintext reloads reported an empty AI strategy ID; the grid also reported a unit `hours` token. No such unexpected tokens in the 1980 reloads. Do not infer general save compatibility.

**Exit:** B11 selects an experimental model. B12 must close the route leak and enforce physical reservations. Do not ship the hybrid while the independent floors can overdraw inputs. Recheck lower-power countries with actual unmet demand before revisiting a scripted grid.

### B12. Trade isolation and physical receipts

**Decision: do not cut over.** A signed steel adjustment under isolation reached staffed lines without a native deal. Neither global define changes nor a one-time country modifier isolates every buyer. The automatic CG buyer still creates routes, human orders can consume factories, and a new subject can briefly escape the modifier. Keep native settlement authoritative. These are disposable experiments, not changes to the production rules.

**Native controls.** At both bookmarks, remove recorded compensation, shock Japan by 1,000 steel on day 3, leave normal offers through day 5, then apply B6 suppression on day 6. The global arm also set `NAI.TRADEABLE_FACTORIES_FRACTION = 0` and `NTrade.ALLOW_TRADE_CUT_OFF = 1000000` from startup. Both arms retained the automatic CG buyer and the B11 hybrid. Count exports in plaintext saves, separately from the country's imports and domestic balance.

| Start | Day 5 native routes, local / global | Japanese steel, local / global | CG routes on close, local / global | CG CIC lent, local / global |
|---|---:|---:|---:|---:|
| 1949 | 159 / 0 | 168 / 0 | 76 / 76 | 184 / 183 |
| 1980 | 195 / 0 | 176 / 0 | 99 / 98 | 193 / 192 |

The combined global settings produced an especially misleading result: every global-arm CG route saved `delivered=1`, but the sum of country CG imports at the daily samples on the close date and next day was zero. All those CG routes vanished by the latter save. Do not treat a route field as proof of consumption. In the local 1980 run an existing Malayan aluminium route to Britain survived through day 32 with three lent CIC. It still reported 30 delivered and a January 5 recalc date; Britain reported eight imported. Do not assume that suppressing offers cancels old obligations.

**Player orders.** In separate USA player starts, use the actual trade window before day 24 suppression. With both global defines active, a Soviet coal order displayed 1/24 in 1949 and 1/16 in 1980. Civilian factories available for projects fell from 187 to 184 and 185 to 183 respectively. Setting the 1980 slider to zero and sending restored 185. The 1949 order persisted through a `send_embargo` attempt. Both player runs logged a self-relation error on the subsequent `break_embargo`; discard that embargo sequence as evidence of enforcement. Applying B6 suppression then produced a trade termination notice and the Soviet row no longer allowed a purchase. Neither a high cutoff nor the AI fraction is a human order lock.

**Changes of status.** In 1949 DOC's reported extra overlord factor went from 1 to 0 under suppression, then to −1 on changing to puppet. Becoming independent did not remove the test modifier. Releasing Lithuania as a Soviet subject on day 7 at both bookmarks left it without suppression and with factor 1 on day 8. A catch-up pass on day 10 brought it to 0. No successful Lithuanian steel sale was observed; the missing guard is real, not proof of delivery. Initialise new tags and re-evaluate access on status changes before any purchase. Do not rely on a periodic sweep alone.

**Signed delivery.** Six fresh runs combined the global settings and B6 suppression from day 1, skipped automatic CG buying and used hard reservations. At each bookmark compare Singapore with its single civilian factory removed, with one total but zero free, and with zero total and the request registration order reversed. The last pair also checked the mod's bilateral embargo flags. Zero free did not imply zero total.

- Japan and Singapore requested one steel each from a one-unit US offer. Equal claims used a stable tag tie-break after registration. Japan won in both orders. US steel production fell by one and Japan's rose by one. The fixture billed 0.001 X once. This is a two-party tie test, not an in-game multilateral allocator.
- In a second batch the USA dispatched five, with a scripted three-unit arrival limit and two units lost at seller risk. A 0.005 hold covered the maximum invoice. At the next close, each CG category was capped by demand and remaining inputs after native consumption. Round total use up once per input and replace its reservation. US steel production plus the CG reservation and the five-unit dispatch reconciled to 9,988 and 10,843 respectively. Cancelling restored exactly five, not the CG reservation.
- Singapore's signed production moved from 0 to 3 with no civilian factory, and from −1 to 2 with one. Saved lines actually received three and two respectively at both starts, then zero after cancellation. No steel went to Singapore's CG pool, no basic goods were produced there, and none of the 42 checkpoints contained a native export route. A three-unit balance improvement is not necessarily three units on a line. The signed bridge reports receipts as production; exclude them from output and resale.
- Post at the A1 test price and `e = 1` as a public sale. In all six starts Singapore lost 0.003 D and 0.003 X and the USA gained the same amounts. The unused hold cleared. A repeated settlement did not change either account. For example, 1949 zero-total Singapore went from 4.97268 to 4.96968 D and 5 to 4.997 X. The USA went from 1.60270 to 1.60570 D and 1,046.001 to 1,046.004 X. These scripted postings use a fixture arrival count, not an automatic application receipt or a fully enforced spending hold.
- The native embargo trigger alone failed to block the next hold in the Singapore fixtures. Checking the two `trade_embargo_check` entries as well blocked it at both starts. Lifting that restriction did not repeat payment. An order requires renewed access checks before dispatch and settlement, independent of UI visibility.

**B8 replay.** Use the first close in the zero-total fixture, with observed balances, tiers, plans, demands and FX from the same run. No second electricity bill. Domestic replay matched all four game outputs for all 187 and 211 countries. Protect domestic targets, then allocate scarce native supply pro rata with largest remainders and stable tag ties. For CG, try complete increments by category, prioritising bundles closest to their proportional shares. This heuristic does not guarantee globally optimal or proportional bundle fills. Use descending seller stock, stable ties, cumulative bilateral invoice rounding and no recycling of export proceeds. Reverse input iteration without changing tie-breaks.

| Scenario | Native deficit units filled 1949 / 1980 | Total invoices X 1949 / 1980 |
|---|---:|---:|
| Full opening FX | 1,168 / 1,370 | 1.721 / 2.004 |
| One unit per seller and item | 161 / 161 | 0.199 / 0.216 |
| 0.1% of opening FX | 455 / 706 | 0.591 / 0.919 |
| Zero FX | 0 / 0 | 0 / 0 |

Full FX raised basic output from 4,860 to 5,755 and 4,377 to 5,245. Across both factory cases and both starts, reversing iteration preserved the bilateral quantities, payments and output in all four scenarios. Buyer limits, supplier caps, domestic output floors and input ceilings reconciled. These are offline allocations, not executable shipping routes. Real pre-existing holds, geography and market access remain outside the replay.

**Native partial shipping.** Separately, allow normal offers and reduce New Zealand's saved convoy stock from 200 to 3 on day 5, restore it on day 8, then apply B6 suppression on day 11. In 1949 a six-convoy oil order went from 16 to zero and back to 16, still lending two CIC during interruption. In 1980 the oil order required three convoys and rubber four. With three available across both, oil delivered 2.66664 of eight and rubber four of eight; each still lent one CIC. The oil import counter matched the fractional delivery. Both recovered to eight, then disappeared after suppression. Keep fractional transport loss separate from whole-unit matching. Never settle a full invoice from requested quantities. This tests native shipping, not automatic integration with the scripted loss fixture.

**Reload.** Resume the reversed zero-total fixture before payment and the one-factory fixture after payment, at both bookmarks. Check the date and first counter; discard fresh starts. All four resumed the correct batch, left Singapore with one 0.003 charge and the USA with 0.004 in total receipts including Japan, and returned line steel to zero after cancellation. No native routes appeared. The failed native-only embargo case also reproduced the unwanted new 0.005 hold. The prepayment 1949 reload raised US cash by 0.00608 relative to the uninterrupted run **before** settlement. Saved `air_army_expenditure` fell from 2.81432 to 2.80824 and total expenses fell by the same amount. Both 1949 reloads logged a plaintext parser error. The posting reconciles; full save equivalence does not.

**Exit: B12b before trade cutover.** Test the least invasive combination without the high cutoff. Gate every scripted import, including content and CG, and initialise access on release or autonomy change. Resolve existing routes explicitly or require fresh starts. Test human access before the first daily sweep. Reconcile a real application receipt with a spendable hold, fractional transport, embargo after dispatch and reversal, including the legacy budget and GDP. No production change follows from these fixture results. B13 can run independently on held factory deltas.

### B12b. Purchase gates and whole-unit receipts

**Decision: fresh starts only for the proposed replacement. Keep native settlement live.** Across 33 completed disposable sessions at the 1949 and 1980 starts, the first configuration to block both tested player orders removed ordinary, subject **and targeted** offers at source. The cost is losing existing treaty and influence benefits unless Trade carries them forward. A signed country credit is still not a receipt from a particular consumer.

#### Purchase inventory

The mod has twelve `create_import` sites. In the overlay, stop the three helpers at entry, before selecting a supplier or booking capacity. In the direct focus reward suppress only the purchase. Keep unrelated rewards intact. This is an isolation test, not a replacement for content.

| Writer | Callers and migration requirement |
|---|---|
| `IC_Trade_Scripted_Effects.txt`: `cwic_auto_import_native` (6) | `IncomeGenerator.txt`: non-AI country with `trade_automation = 2`. Route the six raw orders through the same controller as manual requests. Zeroing the engine AI fraction does not gate this helper. |
| Same file: `cwic_cg_auto_import` (4) | `IC_Consumer_Goods.txt`: monthly CG buyer. Gate the caller during handover, including initialisation. The instrumented helper saw 562 and 635 entries through the two first closes, not that many orders. |
| `IC_Consumer_Goods.txt`: `cwic_import_consumer_vehicles` (1) | `HUN_60s_Kadar.txt` once, `VIN_50s.txt` three times and `events/HUN_60s.txt` once. Preserve the named exporter and four-vehicle request. |
| `Trees for 0.35/PRC_50s_New.txt`: `PRC_50s-Aid_to_North_Korea` (1) | KPA requests 30 rubber from PRC. Keep collaboration and the separate ten-factory grant. Specify who pays before conversion. |

The native player and AI order paths are additional to those twelve sites. Probe the raw and vehicle entry points explicitly; the content rewards themselves were inventoried, not played through. Suppress the neutrality modifier grant in `resource.1250` and unwind only recorded compensation.

#### Which gates worked?

| Disposable configuration | Observation |
|---|---|
| B6 on startup, all writers gated, normal cutoff, with and without zero AI fraction | No routes in 32 saves across the four arms. Startup still read 5794.6 and 6393.8 US steel offered, respectively by bookmark. Slow the clock and test before `on_daily_USA`: the US could send Soviet coal orders for 24 in 1949 (B6) and 16 in 1980 (B6 plus zero AI fraction). |
| Also neutralise positive or variable `min_export` and subject `extra_trade_to_overlord_factor` at source | US startup steel offers reached zero. Coal rows would not open an order. At both starts the Philippines still offered 71 light metals to the US. Ordering 32 left 39 offered and displayed 32/32. `phi_bell_trade_act` grants `extra_trade_to_target_factor = 0.5` separately. |
| Also neutralise `extra_trade_to_target_factor`, without changing AI fraction or cutoff | Before either first pulse, coal and light-metal rows no longer opened an order. Other raw filters sampled zero offers; all four CG filters had empty seller lists. No routes in 18 saves including both close mornings and the following days. No recorded compensation at close. |

The source scan found 11 nonzero positive or variable ordinary entries, 16 positive subject entries and 474 non-comment targeted entries across eight targeted files, including large scripted influence series. These are definitions, not active agreements. Keep the other terms of each modifier. Map preferential quantities and prices to named parties and rights before removing native access. Do not ship a global cutoff or assume the AI fraction adds protection.

**Status changes.** `release_puppet`, `release` and `set_autonomy` did not log the registered puppet, release or subject-level callbacks in these tests. Lithuania lacked the B6 modifier and reached an extra overlord factor of 1 on day 8. Estonia also entered without the guard. With source suppression the factor stayed zero through Lithuanian release and independence and free Estonian release. Explicitly attaching B6 on day 13 and making Lithuania a subject again produced −1, not a new offer. No sampled raw exports appeared in the final arms. Do not depend on those hooks alone or stack a negative fallback on already neutralised terms in production.

**Existing deals.** Delay B6 to day 6. The day-5 saves held 158 routes lending 264 CIC in 1949 and 193 lending 371 in 1980. The former cleared by day 7. In 1980 Malaya still lent Britain access to aluminium through day 32: three CIC, request zero, last recalculation January 5, saved delivery 30, British imports eight. A repeat already had zero routes before removing `MAL_idea_Dominion` on day 10. Its targeted British privilege is relevant, but the repeat cannot prove cancellation. Reject active-deal migration rather than inferring settlement from the route or confiscating unrelated benefits.

#### Settlement experiments

Run these separately from the final targeted-offer challenge. Use B11 hybrid production, hard input reservations and the B12 Japan/Singapore tie. Reverse submission order: Japan still received the single unit and paid 0.001 once. For Singapore dispatch five from the USA, reserve 0.005 each in public cash and FX by removing them from spendable balances once, and inject **2.66664** as transport capacity from the earlier shipping example. This is a controlled input, not a live convoy feed. Measure the change in `resource_produced@steel` against the pre-credit baseline, cap it at the authorised credit, then independently inspect saved line allocations.

| Result at both bookmarks | Zero total CIC | One CIC, zero free |
|---|---:|---:|
| Native steel before credit | 0 | −1 |
| Line steel after direct 2.66664 credit | 3 | 2 |
| Line steel after crediting only two whole units | 2 | 1 |
| Line steel after cancellation | 0 | 0 |

Direct fractional credit rounded the native delta to three while the capped invoice paid 0.00266. Reject it. Splitting out 0.66664 **before** application kept that remainder separate through reload. The test paid 0.002 and released 0.003 per account. The existing deficit absorbed one unit in the one-factory case. Neither a country delta nor a line snapshot can identify the intended recipient of every unit. The remainder is recorded, not yet reusable inventory or a proven entitlement. Specify its owner, expiry and eventual settlement before reuse.

- **Spendability:** at 5.002 cash and FX, guarded `cwic_change_money` spending of five and `cwic_action_adopt_currency_peg` left 0.002 and 3.002. With a 0.005 hold, both `> 5` gates failed at 4.997. Calling the effects unconditionally instead left zero cash and 2.997 FX with the hold outstanding. Escrow protects the reserved amount; it does not make unguarded content respect an affordability policy.
- **Interruption:** setting the US-side CWIC embargo after dispatch but before arrival blocked credit at both starts. The test closed the batch at zero goods payment and refunded 0.005 in both accounts. No steel reached a line. This tested cancellation, not D3 custody, return or a frozen earned obligation.
- **Conservation:** in ten starts, US production plus the dispatch debit and CG reservation equalled opening steel. Singapore had zero native steel imports, exports and CG steel reservation; no legacy steel bill or seller revenue, native route or compensation appeared at the seven checkpoints per start. Closing Singapore cash equalled `5 + display_balance − goods payment`; FX equalled `5.002 − goods payment`. GDP matched across direct and whole credits at fixed factory count and against the zero-total embargo controls. Do not compare different factory counts as a receipt effect.
- **Rationing:** the independent recipe calculation matched 187 and 211 country records per respective close. All 40 forward/reverse comparisons across baseline, one-unit supply cap, 0.1% budget and zero budget agreed. The comparison excluded the bridge credit from resale. These are offline allocation comparisons, not a live world matcher.
- **Reload:** reopen the zero-total batch before payment and the zero-free batch after payment at both starts. All four retained the remainder, one posting, total US receipts of 0.003 including Japan and zero line steel after cancellation. Both 1949 plaintext loads reported a missing AI strategy ID. US air expenditure fell by 0.00535 in the prepayment replay, raising cash by the same amount. Do not claim full save equivalence.

**Next:** run B13 independently. Before trade cutover require a destination-owned application receipt, a residual and interrupted-cargo policy, migration of targeted privileges and content buyers, and the same settlement checks under the complete offer gates. Keep the legacy budget and the new posting mutually exclusive.

### B13. Factory independence and public works

**Decision: retain the native queues and test separately held whole factories in B14.** A country can staff both queues without physical civilian or military factories. A funded scripted project can advance with no civilian factories of either kind. Neither result makes gross factory count a measure of usable construction or a substitute for state output. Do not remove production buildings yet.

#### Dated reference before any removals

Twenty-two usable HOI4 1.20 sessions, including four reloads. First take untouched-economy saves at both starts; only the log and save harness runs. Day 1 below means the following morning's save, not the unadvanced bookmark. Read all 2,113 state records per start, count owned state building levels separately from country offsites, and inspect every construction `building` and each `military_lines` record by its own ID, not its equipment variant. Exclude docks. Do not use one bookmark's totals to initialise the other.

| Day-1 save | US owned states | US state civ / mil | US assigned civ / staffed mil | Singapore owned states | Singapore state civ / mil | Singapore offsite civ / mil |
|---|---:|---:|---:|---:|---:|---:|
| 1949-05-24 | 166 | 268 / 92 | 50 / 70 | 3 | 1 / 5 | 3 / 0 |
| 1980-01-02 | 162 | 267 / 92 | 50 / 60 | 1 | 1 / 5 | 3 / 0 |

Singapore owned 336, 711 and 712 in the first save and only 336 in the second. Its factories were in 336, with infrastructure level two. The US had 92 staffed military factories by day 6 in both runs. On days 6–18 Singapore reported zero free civs at both endpoints but had one assigned. Water project 201 rose from 41.427 to 131.185 work in 1949; agricultural project 221 rose from 37.904 to 128.874 in 1980. Offsite civs in the 1980 reference changed from eight to six over that interval. Never seed a permanent grant from this fluctuating balance.

#### Held capacity, conversion and control

In the controlled arms use B12b source and purchase gates, suppress legacy trade reimbursement and leave native CG deductions in place. Remove Singapore's one physical civ on day 2. Add a separate grant of two offsite civs and one offsite mil on day 4 in both the matched control and treatment. Keep two counters for the experiment's own grants. For each type apply only `target − held` through `add_offsite_building`, then store the target. Call twice per change. Zero differences caused no additional grants. The control received no experimental capacity.

| Singapore checkpoint | Held civ / mil, excluding outside grant | Assigned construction civs | Staffed mils including five physical |
|---|---:|---:|---:|
| Day 5: ten discretionary IC | 10 / 0 | 6 | 6 |
| Day 8: first conversion | 9 / 1 | 5 | 7 |
| Day 12: second conversion | 8 / 2 | 4 | 8 |
| Day 14: pool shrinks to one | 0 / 1 | 0 | 7 |
| Day 16: immediate civilian release | 1 / 0 | 0 | 6 |
| Day 19: experimental grants removed | 0 / 0 | 0 | 6 |

Both starts gave these counts. The matched control retained two civs and one mil offsite with zero construction assignments. The treatment's first project kept its accumulated work when assignment fell to zero. At day 8 the same-effect country mil counter still read six while the save already staffed seven; the next daily reading caught up. Use held counters for repeat calls and verify with next-day totals and actual queues.

- **Calendar check:** the table accelerates conversion pulses. Separate real monthly runs used 5% of ten IC. June 1 and February 1 accumulated 0.5 without changing capacity. July 1 and March 1 converted one civ to one mil, leaving zero carry. The return to civilian use took one explicit change, not another monthly ramp. These tests do not calibrate law or sector modifiers.
- **Control:** Nevada (379) had one physical civ and one mil. Transfer control to Canada on day 7 and back on day 13. An explicit controller check withdrew the US test allocation of four civs and two mils, then restored it. US totals went 272/94 → 267/91 → 272/94 in 1949 and 271/94 → 266/91 → 271/94 in 1980. Canada's civ count went 25 → 26 → 25, not up by five. The script must recalculate both parties' entitlements; offsites do not travel with the state.
- **Full replacement:** remove all five physical mils too and hold five replacement mils separately from the discretionary pool. With both physical types at zero, staffed counts matched the table through day 16. Removing all experiment-owned grants left just the outside two civs and one mil. Now **one** civ worked and one mil was staffed. The same two civs with six total mils had staffed no construction. B14 must isolate the deduction rather than assuming a fixed loss.
- **Parity limit:** at the June close, Singapore's `cwic_gdp_current` was 7.21106 with five physical mils and 5.33550 with replacements, despite 150 CG points in both. The extended 1980 pair still reported 75.47730 in both after February's close. Four civs and eight mils worked in each, but the AI picked agriculture versus water. Do not infer equal speed, GDP preservation or persistent AI line choices from equal staffing. Retain the dated state sector baseline independently of queue capacity.
- **Reload:** reload day 7 during the Nevada interruption with 0.5 conversion accumulated. Both starts reproduced held counts, staffing, Singapore construction work and grant removal. The 1949 AI requested one more mil at several checkpoints, without extra staffing. US air expenditure fell by 0.00632 and cash rose by that amount. Both 1949 replay types logged the earlier empty AI strategy ID in plaintext. This is not full save equivalence.

#### Public works with CG first

Remove Singapore's civilian factory, provide no offsite civs, and charge the treasury and a separate project budget once at authorisation. Test four successive infrastructure levels in state 336. Each costs 0.004 and advances by 0.25 per daily pulse while funded and controlled. At completion apply one instant level and clear the funded flag. These are accelerated test values. The progress ledger is separate from the native queue; it grants no tradable factory or global speed bonus.

| Discretionary IC | Reserved for CG | Points at 25 per IC before rounding | Allocator result | Funded infrastructure after completion | Unfunded |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 3 | 2 |
| 0.4 | 0.4 | 10 | 10 | 4 | 2 |
| 0.9 | 0.9 | 22.5 | 23 | 5 | 2 |
| 1.7 | 1.7 | 42.5 | 43 | 6 | 2 |

Both starts passed. Checkpoints on days 7, 11, 15 and 19 confirmed actual state levels, zero assigned construction factories and zero native work. Four authorisations cost 0.016; an empty project budget prevented every debit and completion. Reloading day 10 at 75% completed the second level on day 11 and charged only the two remaining authorisations. No additional level appeared.

The first arms reserved the entire pool directly. A second funded pair used a synthetic shortfall of 40 tier-zero basic goods at 1.125 points each, capped the reservation at available IC and fed it into an isolated copy of `cwic_cg_allocate_monthly_production_points` with basic weight one. This tests allocation, not household delivery. The existing rounding adds half a point at two inputs. Keep exact reservations separate from rounded outputs; B14 must not turn rounding into either extra IC or a recurring subsidy.

**Next:** isolate native CG locks, law and idea effects with identical physical and held totals. Record requested, assigned and free factories, actual queue work, point debits and state output before and after each change. Preserve the outside grant and repeat the zero-civ public works control. Trade remains gated by B12b.

### B14. Consumer goods deductions and usable capacity

**Decision: test one explicit household reservation in B15.** Neutralise native expected values and both native minima together from a fresh start. Replace the scripted factory estimate in the same change. Removing only the engine deduction gives construction and households the same capacity. Keep production unchanged pending content migration, B15 and the trade gates.

**Controls.** Thirty isolated HOI4 runs including two reloads. The untouched day-one saves (24 May 1949 and 2 January 1980) covered 2,113 states each. The 1949 ownership and nonzero building levels matched B13. In 1980 four KPA states differed: two mils each shifted from 747 and 920 to 527 and 1784, with no change of owner or national total. USA civ/mil totals were 268/92 and 267/92; 50 civs and 70/60 mils were staffed. Singapore had one physical civ, five physical mils and three offsite civs. Zero free civs did not mean zero work: between days 6 and 18 the staffed steel project rose from 35.85 to 107.55 in 1949 and agriculture from 37.904 to 128.874 in 1980.

Use B12b purchase gates without reimbursement for the comparisons. Remove Singapore's physical civ, retain the five mils, give two outside civs and one outside mil, and vary only separately held grants. Give the queue enough work in addition to infrastructure in state 336. Compare the saved assignments, not just the lead project: infrastructure took ten and the next project took the excess. Free civs were zero throughout the following matched cases.

| 12 civs, 6 mils after stock restoration | Expected | Factor, 1949 / 1980 | Staffed, stock minima | Staffed, both zero |
|---|---:|---:|---:|---:|
| Civilian economy | .30 | .19 / .19 | 6 | 6 |
| Same plus test spirit | .30 | .69 / .69 | 3 | 3 |
| Partial mobilisation | .15 | .26 / .19 | 9 | 9 |
| Civilian, expected cancelled | 0 | .26 / .19 | 11 | 12 |
| Cancelled plus spirit | 0 | .76 / .69 | 11 | 12 |

Changing laws and ideas alone changed the modifier readings but left six assigned through day 21 in all four define combinations at both starts. The same infrastructure project gained 41.38056 per day under civilian economy and 44.625 under partial mobilisation at six assigned. Speed is a separate effect. In the matched reruns, update modifiers, lower the held ten to nine for one day and restore ten before sampling. Reapplying civilian economy restored six; cancelling expected again restored eleven or twelve. This is a diagnostic, not a recommendation to churn grants. Verify actual assignments after any live transition.

At zero expected, retaining only `NProduction.MINIMUM_NUMBER_OF_FACTORIES_TAKEN_BY_CONSUMER_GOODS_VALUE = 1` left 11, 11, 1, 1 staffed at civ/mil totals 12/26, 12/6, 2/6, 2/1. Retaining only the corresponding `_PERCENT = 0.1` left 9, 11, 2, 2. With both zero, both outside civs worked at six and one mil. A small-country test alone misses the percentage floor.

**Two monthly closes.** Zero all 21 expected-value assignments and both minima in the overlay. Sample June/July 1949 and February/March 1980 (USA counters 9/39 and 31/59). At day 5 subtract the household reservation from ten discretionary IC, retain the fraction separately and synchronise the whole remainder twice by signed difference. The outside two never enter that budget. Supply controls added 30 units each of steel, aluminium, oil and tungsten in state 336; the shortage arm did not. These are fixtures, not proposed grants.

| Singapore | Staffed civs | IC remainder | Points by close | Basic / durable per close, 1949; 1980 |
|---|---:|---:|---|---|
| Legacy estimator, no reservation | 12 | 0 | 50, 50 | 27 / 4; 27 / 4 |
| Explicit zero, supplied | 12 | 0 | 0, 0 | 0 / 0; 0 / 0 |
| Reserve 1.7, supplied | 10 | .3 | 42, 42 | 8 / 1; 7 / 1 |
| Reserve .9, scarce | 11 | .1 | 21, 22 | 0 / 0; 0 / 0 |

`calculate_civilian_factory_production_total_factories` in `IC_Consumer_Goods.txt` added two fictitious civs: its own 10% minimum survived zero defines. Instead pass only reserved IC into `Actual_Civilian_Factories`. Apply B11 power once, carry the fractional point balance and floor whole units after output factors. At energy ratio .95703 the supplied batch earned 42.1345 points per close at engine precision. The second close ended with .269 points, distinct from .3 unassigned IC. The USA full-power point control turned 22.5 then 42.5 into 22 then 43, ending at zero. USA was a recipe and rounding control, not a matched construction budget.

Reprice each category against its tier, demand, eligibility, points and output factor. Use B12's shared raw budget after native demand, restore only the previous hold for replacement, and round the aggregate bill up per material. Supplied Singapore opened at 47/61/53/63, then 46/60/53/63 with an existing 1/1/0/0 hold. It replaced that hold once. At -17/-2/-11/0 the new bill and output were both zero. Unfilled points did not become goods. Reload after the first supplied close reproduced the second Singapore carry, output, holds and queue work at both starts. The supplied legacy and billed arms had identical sampled GDP (7.24043 then 7.25738 in 1949; 75.4773 both times in 1980). This does not establish long-run parity or settlement.

**Public works.** With zero civs and discretionary pools of 0, .4, .9 and 1.7 fully reserved, four .004 payments raised infrastructure from two to six at both starts. The original native projects retained exactly their day-three work (6.725 and 7.58082) through day 19 with no staff. Compare deltas, not a presumed zero opening balance.

**Conversion inventory.** Non-comment assignments in mod scripts, not a count of active benefits. Of 1,238 `consumer_goods_factor` and 21 `consumer_goods_expected_value` assignments across 150 files, 61 and three respectively were nonliteral.

| Owner | Factor | Expected |
|---|---:|---:|
| Ideas | 990 | 18 |
| Country leaders | 102 | 0 |
| Dynamic modifiers | 94 | 3 |
| Balance of power | 38 | 0 |
| Decisions | 8 | 0 |
| Technologies | 4 | 0 |
| Modifiers | 2 | 0 |

Review `_economic.txt`, `India_and_Pakistan`, `JAP_Ideas`, `New_Ideologies_Ideas`, `0_dynamic_modifiers` (trade neutrality) and `wuw_dynamic_modifiers` first. Map each benefit or penalty to the new household requirement or another explicit reward; preserve independent speed effects. Zero expected makes factor-only rewards ineffective. Migrate all 22 direct modifier reads: `Yugoslavia_Regional_Economic_Funding.txt` (12), `IC_Trade_Scripted_Effects.txt` (5), `IC_Consumer_Goods.txt` (2), `COMECON_Effects.txt` (1) and scripted GUI `COMECON.txt` (2). Retire reimbursement only alongside its trade owner. The trial did not migrate content or validate existing campaigns.

### B15. AI and performance

**Decision: reject fixed shares and a compulsory one-factory minimum.** Neither solves missing inputs. Keep the B14 single charge for further tests. Do not approve a trade, controller or performance cutover.

Reproduced the two dated B14 controls and all six zero, scarce and supplied cases before timing. Ran HOI4 serially for 138 days per arm at speed five. Sampled USA, Singapore, Canada, Sweden, India and Kuwait daily, all verified AI. Live retained native trade. Gated applied B12b without changing the household estimator. Single added B14 neutralisation and hard input limits worldwide, reserving 20% of day-two gross civs rounded to nearest whole using `civilian_factory_use` against existing stock, not extra grants. Adjusted repeated Single but recalculated at 40% on day 46, minimum one where stock existed. These were imposed test orders, not choices by an economic planner. No supply grants.

| Start / arm | First 26 days measured, ms/day | All 104 measured days, ms/day | Median close day, ms | Routes day 135 | USA staffed civs | USA cash / debt day 135 | Project advances / 24 |
|---|---:|---:|---:|---:|---:|---|---:|
| 1949 live repeat | 783 | 726 | 1099 | 297 | 180 | 12.03 / 6743.12 | 24 |
| Gated | 733 | 707 | 1076 | 0 | 181 | 10.33 / 6747.69 | 16 |
| Single | 755 | 809 | 1183 | 0 | 213 | 9.43 / 6748.58 | 24 |
| Adjusted | 800 | 729 | 1040 | 0 | 160 | 10.33 / 6747.67 | 18 |
| 1980 live | 690 | 737 | 1351 | 318 | 187 | 708.52 / 7388.04 | 24 |
| Gated | 741 | 712 | 1171 | 0 | 188 | 696.83 / 7388.04 | 16 |
| Single | 841 | 744 | 1256 | 0 | 214 | 691.72 / 7388.04 | 24 |
| Adjusted | 719 | 717 | 1116 | 0 | 160 | 694.10 / 7388.04 | 18 |

Wall time between daily log markers, sampled every 10 ms. Use days 18→44, 48→74, 78→104 and 108→134 to exclude launch, speed changes and saves. Close intervals start on counters 39/70/101/131 and 31/59/90/120 respectively. These include the whole game day, not just the economy. The first 1949 live launch ran slowly until day 11; its measured windows averaged 694 ms/day versus 726 on the clean repeat. One run per comparison cannot establish a regression or parity. Repeat in alternating order before setting a budget.

Investment proxy: count country intervals with increased saved work on at least one matching construction ID at days 15, 45, 75, 105 and 135. This is not completed investment or return. India in gated 1949 had zero staffed at day 45 and 13 at day 75. Singapore and Kuwait had queued work but no staff throughout gated runs. Single restored one each; Adjusted took it away. Only the USA reached nonpositive sampled cash in 1949, then returned to positive cash in all arms; none did in 1980. A positive balance does not prove sustainable debt service.

| Day 135 basic coverage, Single → Adjusted | USA | Singapore | Canada | Sweden | India | Kuwait |
|---|---|---|---|---|---|---|
| 1949 | 76.5→91.5% | 6.25→6.25% | 35.7→63.5% | 44.5→70.1% | 33.2→57.2% | 3.125→3.125% |
| 1980 | 81.8→99.1% | 12.5→12.5% | 58.1→86.9% | 64.4→91.9% | 38.2→62.2% | 6.25→6.25% |

Singapore had -6 steel and produced zero basic goods even with 25 points. The extra reservation blocked construction without improving household coverage. Test input-feasible orders, release unusable holds and preserve funded public works. Compare with actual delivery receipts before attributing losses to AI. Gated trade removes the import option.

**Player and reload controls.** Separate USA player launches (`is_ai = no`) used a disposable order handler with a 60-civ limit. An explicit console event requested 50 on day one, accepted on day two. The delegated fixture submitted on day four. A day-six retry and day-seven switch out of delegation left one accepted order, 50 held and 1,250 points at the first close in both arms and both starts. Attempts without an explicit receipt first accepted on day six and were excluded from the manual comparison.

Reloaded player saves under AI (`is_ai = yes`). The 6 January 1980 save resumed on counter six before the retry; February closed once. The 24 June 1949 save resumed on counter 33 after one close; July raised the count to two. Both retained one order and 50 held. This proves persistence for this fixture only. Assisted acceptance, real budget changes, mixed delegation, overrides, multiplayer handover and long campaigns remain unverified. There is no production Q7 controller in this comparison.

### B16. Input-feasible household orders

**Decision: carry input-feasible orders forward. Do not choose a ceiling or ship a controller yet.** Sizing each month's household order from the inputs actually available removed every idle hold after the first close and kept Singapore and Kuwait building. The ceiling sets the balance between coverage and construction. That is a Q7 controller policy, not a test result. Rounding a fractional order up to a whole factory cost Singapore and Kuwait their only civ for a quarter of one; an accumulator kept them building. Production is unchanged.

**Method.** 36 analysed isolated sessions under HOI4 1.20.2, 138 days each, hands-off USA, run serially. Each run verified the scratch profile mount. Discarded three earlier 1949 runs: countries without inputs never calibrated demand, reported zero demand and kept legacy points. All gated arms shared these settings:

- B12b source neutralisation: positive or variable `min_export`, subject and targeted trade factors set to zero in 33 overlay files. The twelve `create_import` sites were gated, `resource.1250` no longer granted compensation, and `min_export = -1` was applied to every country and each new tag daily.
- B14 single charge: all 21 expected-value assignments and both native minima set to zero. Only reserved IC entered `Actual_Civilian_Factories`. Reservations used `civilian_factory_use`.
- B11 hybrid: points scaled once by `0.8 + 0.2 × energy_ratio`. Removed the CG electricity recipes and all output floors. Each category was capped by `resource@X` plus the previous hold for steel, aluminium, oil and tungsten. Each material's aggregate bill was rounded up once and held through `country_resource_cost_*`. Units were floored after output factors, and only the rounding remainder carried as points.
- Startup calibration kept the legacy estimator for the two startup ticks only. Without inputs it anchored on half of planned output, matching the live floor.

| Arm | Household order |
|---|---|
| L | Live, untouched |
| S | Single: 20% of day-two gross civs, rounded, fixed (B15 reconstruction) |
| A | Adjusted: S, then 40% with a minimum of one on day 46 (B15 reconstruction) |
| G | Feasible: each close, order the lesser of demand and input-feasible units, price them in points and convert to IC at that close's power factor. Lock the order rounded up. Ceiling 20% of civs. |
| F | Feasible, ceiling 50% |
| R | F plus a Singapore/Kuwait material fixture on days 46–105 and funded Singapore public works |
| Q | R, with locking by accumulator: lock `round(cumulative order − cumulative locks)` |

The feasible order filled basic, durable, vehicles and then electronics from shared pools, retained the category gates and split points by the order's own mix. Each close recomputed it, which also released any order whose inputs had gone. The AI received no supply grants outside R and Q.

**Results at day 135.** Staffing and routes come from saved construction lines; cash comes from daily logs. Project advances count sampled-country intervals in which a matched construction ID gained work.

| 1949 | n | ms/day, first 26 | ms/day, all 104 | Median close ms | USA staffed civs | World staffed construction civs | Countries with unstaffed queues | USA cash | Advances / 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L | 1 | 657 | 636 | 988 | 176 | 738 | 67 | 12.0 | 24 |
| S | 4 | 625 | 619 | 1009 | 213 | 921 | 62.5 | 4.0 | 24 |
| A | 1 | 615 | 606 | 1009 | 160 | 620 | 98 | 5.8 | 18 |
| G | 4 | 626 | 626 | 1025 | 213 | 915 | 69 | 4.0 | 24 |
| F | 4 | 622 | 620 | 1021 | 175 | 698 | 72 | 8.4 | 24 |
| Q | 1 | 630 | 617 | 1024 | 176 | 742 | 66 | 8.4 | 24 |

| 1980 | n | ms/day, first 26 | ms/day, all 104 | Median close ms | USA staffed civs | World staffed construction civs | Countries with unstaffed queues | USA cash | Advances / 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L | 1 | 614 | 607 | 1094 | 177 | 756 | 89 | 708.7 | 24 |
| S | 6 | 586 | 584 | 1091 | 214 | 873 | 80.5 | 692.4 | 24 |
| A | 1 | 610 | 602 | 1105 | 160 | 601 | 123 | 697.0 | 18 |
| G | 4 | 589 | 583 | 1094 | 213 | 880 | 83 | 699.1 | 24 |
| F | 6 | 622 | 591 | 1087 | 173 | 711 | 84 | 711.7 | 24 |
| Q | 1 | 582 | 575 | 1073 | 173 | 732 | 81 | 713.7 | 24 |

Basic coverage, USA / Singapore / Canada / Sweden / India / Kuwait:

| Arm | 1949 | 1980 |
|---|---|---|
| L | 99.5 / 100 / 95.3 / 100 / 99.9 / 87.5 | 100 / 100 / 100 / 100 / 95.9 / 100 |
| S | 74.4 / 3.1 / 33.2 / 26.4 / 31.1 / 3.1 | 78.5 / 6.2 / 60.0 / 45.5 / 32.5 / 6.2 |
| A | 91.7 / 3.1 / 60.8 / 43.0 / 55.1 / 3.1 | 91.6 / 6.2 / 86.2 / 74.7 / 56.5 / 6.2 |
| G | 58.1 / 3.1 / 45.5 / 63.0 / 35.3 / 3.1 | 59.2 / 6.2 / 47.1 / 88.9 / 35.9 / 6.2 |
| F | 96.9 / 3.1 / 96.9 / 96.2 / 84.0 / 3.1 | 93.8 / 6.2 / 93.8 / 93.8 / 79.8 / 6.2 |
| R, Q | 96.9 / 53.1 / 96.9 / 96.2 / 84.0 / 36.4 | 93.8 / 56.2 / 93.8 / 93.8 / 79.8 / 39.6 |

- **Idle holds.** At every close Single held 239–241 civs worldwide, of which 40–44 civs in 28–32 countries produced nothing. G and F idled 2–5 civs in one or two countries at the first close, before the first order had read pools, and none at any later close. G held 227–236 civs, F 425–462. At the last close G produced 2,449–2,791 basic units, Single 2,305–2,474 and F 4,834–5,863.
- **Construction.** G kept Single's USA staffing (213) and world staffing within 1%. F cut world staffed construction by 24% in 1949 and 19% in 1980 against Single, and by 5–6% against live. A reproduced B15 Adjusted: USA 160 staffed at both starts, and Singapore and Kuwait lost their only staffed civ from day 46 with no coverage gain.
- **Singapore and Kuwait without inputs.** Feasible orders were zero and their one civ stayed on construction in G and F at both starts. Coverage stayed at the starting shortage; gated trade removed imports, so only R and Q tested receipts.
- **B15 comparison.** L came within 0.03 of B15's live 1949 USA cash and debt (12.00 / 6743.15 against 12.03 / 6743.12) and matched its 1980 debt (7388.04). S matched B15 Single's USA staffing (213/214) and came close to its 1980 cash (692.4 against 691.72), but not its coverage: Sweden had 26.4% against 44.5% in 1949. The reconstruction differs in hold and rounding details. Compare arms within B16, not against B15's tables.

**Recovery.** The fixture granted Singapore and Kuwait 12 steel, six aluminium, six oil and two tungsten from day 46 and removed it on day 106. Same sequence at both starts:

1. The day 47 counters showed the materials (Singapore steel −6 → 8, Kuwait −1 → 15).
2. The next close ordered 0.225 IC for Singapore in 1949 (0.26 in 1980) and 0.09 for Kuwait. R locked one civ each, taking their only construction staff.
3. The following close produced five basic goods for Singapore in 1949 (four basic, one durable in 1980) and two for Kuwait. Steel bills were 0.15 and 0.06, held as one unit each.
4. After removal the order stayed held until the next close: 25 idle days in 1949, 14 in 1980. That close produced nothing, released both orders and returned the civ to construction. These were the only idle holds in any feasible run after the first close.

R locked each civ for 61 days for orders of 0.09–0.26 IC and cost two of 24 project advances. Q delivered the same goods and kept 24 of 24 advances. In 1949 it never locked either civ and ended with 0.45 and 0.18 IC-months still owed. In 1980 it locked Singapore for 30 days, ending 0.48 overpaid, and never locked Kuwait. The accumulator bounds the difference at half a factory-month, but the balance stays open: settle it on release or carry it; do not forgive it.

**Public works.** Singapore paid 0.016 on day 3 for four infrastructure levels (cash 5.000 → 4.984 in 1980). Progress advanced 0.05 per controlled day. State 336 went from level 2 to 6 by day 90 at both starts, including the month R reserved its only civ. No construction factory took part.

**Trade, solvency and investment.** Corrected route counts, which use `resources.export` records, cover the 22 later sessions. Every gated session had zero export routes and zero lent CIC at all five checkpoints. Live had 268–289 routes lending 417–488 CIC in 1949 and 310–339 lending 473–533 in 1980. Earlier sessions read the wrong block and do not count as evidence. USA cash reached zero in 1949 in every arm, including live, then recovered; no sampled country reached zero in 1980. Debt was identical across gated arms. Completion proxy: construction lines that disappeared between 30-day checkpoints after reaching a point where saved speed could finish them within three months. It gave 8.5 (F), 10.8 (G) and 11 (S) worldwide in 1949 and 10, 13 and 12 in 1980, against live's 12 and 11. This is not verified investment or return.

**Timing.** Order rotated through S/F/G triples, then F, S, S, F in 1980. Steady 104-day means were 606–638 ms/day in 1949 and 575–609 in 1980 across all arms, and median closes were 988–1105 ms. Two 1980 F runs had first-window means of 687 and 682 ms. Their slow days were contiguous and fell on different dates (30–33, 21–23), and their later windows matched the other runs. Two further F repeats (594 and 588 ms) did not reproduce it, and an S repeat had a comparable later spike (603 ms over 104 days). Treat these as host noise. No arm differed beyond run-to-run spread. Times cover whole game days, not the order calculation alone.

**Limitations.** Release only happens at a monthly close. The ceilings are arbitrary. L, A, R and Q ran once per start. The AI was hands-off with no human player, Assisted acceptance, overrides or multiplayer. Each run covered 138 days, not a long campaign. Demand still depends on startup calibration under legacy rules. The recovery fixture is a synthetic grant to two AI tags, not a trade receipt.

**Next:** decide the AI household rule and its Q7 presets. Compare essential basic demand first with non-basic categories limited by a construction floor, a release trigger inside the month and settlement of accumulator balances. Run that rule against G and F over multi-year campaigns at both starts with debt service and completed investment. Trade cutover remains blocked by B12b.

### B17. Basic-first orders over three years

**Decision: use basic-first orders with a construction floor and accumulator locking as the AI baseline for further tests.** Against the 50% ceiling it kept basic coverage within 1–3 points worldwide and full for the USA, Canada and Sweden. It staffed 8–11% more construction, completed 10–16% more projects and never left a hold idle. Against the 20% ceiling it raised world basic coverage by seven to eight points for a 4–6% loss of construction staffing. The floor value is still a calibration candidate. The decisive gap is elsewhere: under gated trade, Singapore and Kuwait had no inputs and zero coverage for three years in every gated arm, against 98–100% live. Trade receipts must exist before cutover.

**Method.** Same overlay and isolation as B16, extended to 1095 days from each bookmark, hands-off USA, run serially in the order 1949 B, G, F, L, then 1980 L, F, G, B, then 1980 F and B repeats. Checkpoints at days 15, 180, 365, 545, 730, 910 and 1090. No overlay errors in any `error.log`. Arm B:

- Each close computes input-feasible units per category as in B16. Basic goods take the first claim on a household ceiling of 30% of civs (construction floor 70%). Durable goods, vehicles and electronics share the remainder pro rata. Points use the exact order.
- Locking uses the B16 Q accumulator: lock `round(cumulative order − cumulative locks)`; the balance carries.
- Fourteen days after the USA close, every country with an order recomputes it from current pools plus its material hold. If the order falls, the lock drops to the new order for the rest of the month and points use the mean of the two orders. The accumulator takes half of the change in order less half of the change in lock.

G (20%) and F (50%) are the B16 arms with whole-factory locks rounded up and release only at close. L is live.

**Results at day 1090.** World figures cover every country; coverage is the year-three mean of the monthly world average. Completions use the B16 proxy over 180-day checkpoints (a line disappears after reaching a point where its saved speed could finish it). Repeated 1980 arms show both runs.

| 1949 | World staffed construction civs | Countries with unstaffed queues | USA staffed | Completions | World held civs | Max idle hold after first close | World basic coverage, year 3 | USA / CAN / SWE / RAJ basic coverage | ms/day, years 1 / 2 / 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| L | 925 | 50 | 193 | 247 | — | — | — | 84.1 / 83.5 / 100 / 80.6 | 620 / 655 / 633 |
| B | 1079 | 45 | 202 | 274 | 277 | 0 | 52.5% | 100 / 100 / 100 / 80.9 | 598 / 584 / 600 |
| G | 1128 | 48 | 213 | 299 | 237 | 4 | 44.0% | 79.4 / 58.9 / 98.5 / 45.2 | 600 / 597 / 664 |
| F | 989 | 51 | 201 | 249 | 373 | 10 | 55.0% | 100 / 100 / 100 / 100 | 607 / 583 / 588 |

| 1980 | World staffed construction civs | Countries with unstaffed queues | USA staffed | Completions | World held civs | Max idle hold after first close | World basic coverage, year 3 | USA / CAN / SWE / RAJ basic coverage | ms/day, years 1 / 2 / 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| L | 849 | 73 | 188 | 228 | — | — | — | 86.6 / 95.5 / 100 / 68.7 | 747 / 629 / 622 |
| B | 969, 970 | 65, 66 | 194 | 255, 260 | 274 | 0 | 52.5%, 52.2% | 100 / 100 / 100 / 74.2–77.8 | 719 / 738 / 733; 721 / 630 / 613 |
| G | 1026 | 68 | 215 | 271 | 219 | 5 | 45.1% | 70.3 / 61.7 / 100 / 42.6 | 707 / 782 / 723 |
| F | 895, 875 | 67, 69 | 192 | 225, 227 | 351–352 | 11–12 | 53.4–53.6% | 98.6–99.9 / 100 / 99.5–100 / 99.8 | 576 / 592 / 590; 703 / 709 / 731 |

- **Coverage against construction.** B reached F's coverage everywhere except India, whose demand exceeded the 30% ceiling (74–81% against 100%). It staffed 9% more construction than F in 1949 and 8–11% more in 1980, and held 22–26% fewer civs. Completions were 10% (1949) and 12–16% (1980) above F, and 8% and 4–6% below G.
- **Idle holds.** Rounding up left 4–12 civs idle at some later close in G and F; B left none. The world accumulator balance stayed at 11–17 IC-months in absolute terms across 173–212 countries (under 0.1 each), with no drift in year three.
- **Mid-month release.** Fired 19–30 times per campaign. Every sampled instance was a small trim (0.3 IC for Canada, India and the USA), not a loss of inputs. A mid-month loss of inputs has not been observed in a sampled country.
- **Input-starved countries.** Singapore and Kuwait had no steel for the whole campaign in every gated arm, never placed an order and ended at zero basic coverage. Live ended at 98–100%. Their construction stayed staffed.
- **Solvency and debt.** In 1949 USA cash went negative in B (minimum −206) and G (−218), but not in F or live (minimum 0), and ended positive in all arms. Over three years USA debt fell from 6826 to 6563 (B), 6585 (G), 6383 (F) and 6397 (live). Sweden borrowed in B and G (debt 49 → 241), not in F or live. Every 1980 arm ended with the same USA and Canada debt (6386, 654) and no sampled country went negative. Each 1949 arm ran once, so these differences are leads, not results.
- **Factories.** Gated world civilian factory counts were within 0.7% of each other (1949: 1273 → 1386–1391; 1980: 1286 → 1269–1277). Live counts include civs earned from trade and cannot be compared.
- **Trade.** Gated arms had zero routes and zero lent CIC at all seven checkpoints. Live had 277–307 routes in 1949 and 339–389 in 1980.
- **Timing.** The repeat F run (703–731 ms/day) was slower than the first (576–592) and the repeat B run faster (613–721). Year-on-year means moved by up to 125 ms within one run. No arm differs beyond this spread. The mid-month step runs once a month and was not timed separately.

**Limitations.** One hands-off campaign per arm in 1949 and two for B and F in 1980. Hands-off AI only. The floor (70%) and the pro-rata split of non-basic goods were not varied. Demand still comes from startup calibration under legacy rules. The completion proxy infers completion from disappearance. The 1949 solvency and borrowing differences need repeats before attribution. No receipts reached input-starved countries, so recovery over a long campaign is untested.

**Next:** give input-starved countries real receipts. Compare a domestic-first allocation of world steel or a scripted delivery contract against live imports for Singapore, Kuwait and a sample of other zero-input tags. Repeat 1949 B and F to test the USA cash and Swedish borrowing differences. Vary the floor (60, 70, 80%) for India-sized demand. Trade cutover remains blocked by B12b.

### B18. Household material receipts

**Decision: keep direct household receipts for testing. Reject the fixed four-material bundle as a buying rule.** Singapore and Kuwait ended at 100% basic coverage in all eight receipt campaigns, against zero in four B controls and 100% in two live runs. Cash balanced, but the contracts paid for oil and tungsten the recipes never used. Keep native settlement authoritative.

**Method.** Nineteen serial 1095-day hands-off campaigns in disposable overlays. Verified the scratch profile mount in each sandbox. No overlay errors identified. Order: 1949 B, D, C, live, F, 60, 80; 1980 80, 60, live, C, D, B; then 1949 C, D, B and 1980 B, D, C. B retained B12b gates, input-feasible basic-first orders, 30% household ceiling, accumulator locks and day-14 recalculation. D and C changed receipts only. F repeated B17 F. The 60 and 80 arms changed only B's construction floor, without receipts.

- First close: select positive basic demand, at least one civ and zero feasible basic units. Keep SGP, KUW and the first two other eligible non-sellers. In the first 1949 B/D/C runs 78 qualified (HOL and YUG sampled); in their repeats 77 (YUG and SWI). All six 1980 B/D/C runs had 96 (YUG and SWI). Start deliveries at the second close. HOL recovered even without receipts.
- D: before production, offer one unit per selected buyer and input when prior pool ≤1 and corresponding category demand positive. Use USA then CAN, requiring more than 20 free units before each debit after native demand and existing domestic holds. No cash. This samples world surplus from two named suppliers, not a global clearing market.
- C: USA supplies one steel, aluminium, oil and tungsten each month for 0.004 cash per buyer. Require the same buffer for every input and sufficient cash. Skip close 12 deliberately. No payment on failure.
- Restore the previous dispatch before replacing the seller's material cost. Credit only the buyer's household pool after clamping domestic shortages, including at mid-month. Deduct imported use from the domestic hold. Unused imports expire. Residual below means sum of positive receipts less same-close recipe bills, floored at zero per buyer and input; it assumes imported units used first.

**Results.** Each row is one campaign; r marks the reverse-order repeat. Coverage at last close (%), world staffed construction at day 1090, B17 inferred completions across seven saves, peak idle civs after first close, USA daily minimum cash and final debt, final Swedish debt. Timing is whole-game ms/day over days 18–365, 366–730 and 731–1094, including saves.

| 1949 | SGP / KUW | HOL / YUG (r: YUG / SWI) | India | Staff / completions / idle | US min / debt | SWE debt | ms/day Y1 / Y2 / Y3 |
|---|---|---|---:|---|---|---:|---|
| Live | 100 / 100 | 40.8 / 100 | 96.3 | 929 / 230 / — | −168 / 6557 | 291 | 765 / 722 / 725 |
| B | 0 / 0 | 94 / 0 | 83.6 | 1062 / 281 / 5 | 0 / 6387 | 45 | 632 / 605 / 612 |
| D | 100 / 100 | 94.2 / 99.7 | 80.9 | 1058 / 294 / 5 | 0 / 6388 | 45 | 736 / 713 / 698 |
| C | 100 / 100 | 97.1 / 98.8 | 80.2 | 1059 / 278 / 5 | −178 / 6553 | 283 | 724 / 710 / 722 |
| Br | 0 / 0 | 0 / 0 | 83.5 | 1084 / 302 / 6 | −246 / 6541 | 158 | 689 / 668 / 670 |
| Dr | 100 / 100 | 95.6 / 90.2 | 80.6 | 1087 / 292 / 1 | −204 / 6567 | 254 | 680 / 660 / 673 |
| Cr | 100 / 100 | 95.6 / 90.2 | 78.5 | 1078 / 291 / 1 | 0 / 6387 | 45 | 901 / 698 / 675 |
| F | — | — | 100 | 1009 / 253 / 10 | −197 / 6563 | 270 | 693 / 658 / 716 |
| 60 | — | — | 98.1 | 1027 / 280 / 4 | 0 / 6382 | 45 | 702 / 730 / 733 |
| 80 | — | — | 54.9 | 1149 / 302 / 4 | 0 / 6377 | 45 | 695 / 712 / 707 |

| 1980 | SGP / KUW | YUG / SWI | India | Staff / completions / idle | US basic output / final coverage | ms/day Y1 / Y2 / Y3 |
|---|---|---|---:|---|---|---|
| Live | 100 / 100 | 100 / 78 | 72.9 | 808 / 229 / — | 41742 / 90.8 | 668 / 692 / 727 |
| B | 0 / 0 | 0 / 0 | 74.3 | 976 / 263 / 0 | 20676 / 100 | 945 / 829 / 808 |
| D | 100 / 100 | 98.8 / 99.7 | 74.4 | 971 / 258 / 0 | 19881 / 99.6 | 623 / 692 / 732 |
| C | 100 / 100 | 98.8 / 99.7 | 78.7 | 963 / 263 / 3 | 19920 / 100 | 593 / 594 / 596 |
| Br | 0 / 0 | 0 / 0 | 80 | 975 / 257 / 0 | 19908 / 100 | 662 / 661 / 683 |
| Dr | 100 / 100 | 98.8 / 99.7 | 76.8 | 965 / 263 / 0 | 20679 / 100 | 682 / 665 / 669 |
| Cr | 100 / 100 | 98.8 / 99.7 | 77 | 968 / 266 / 3 | 20672 / 100 | 647 / 610 / 677 |
| 60 | 0 / 0 | 0 / 0 | 98.9 | 939 / 254 / 5 | 20649 / 100 | 622 / 649 / 706 |
| 80 | 0 / 0 | 0 / 0 | 49.6 | 1024 / 277 / 0 | 20063 / 100 | 711 / 631 / 631 |

- **Seller.** USA supplied every dispatch. Across eight receipt runs the lowest post-dispatch balances for steel / aluminium / oil / tungsten were 9553 / 2587 / 6087 / 610. In six 1949 B/D/C runs US basic output totalled 23018–23022 per campaign with 100% final coverage. The 1980 output gap reversed on repeat. No consistent loss observed; no scarce seller tested.
- **Materials.** Opening less free equalled dispatch; dispatch equalled receipts per close and input in all eight runs. First 1949 D sent 106 / 105 / 105 / 105, leaving 63.87 / 105 / 105 / 105 unused. The other three D runs sent 140 / 70 / 105 / 105 each, leaving 76.84–77.12 / 69.45–70 / 105 / 105. No D shortage failures.
- **Payments.** Each of four C runs delivered 136 bundles and skipped four at the forced interruption. No cash or supply failures. Each buyer debit matched the US credit at five decimals: −0.544 / +0.544 aggregate per campaign, zero net. Unused per campaign: 63.36–77.34 steel, 131.4–136 aluminium, all 136 oil and 136 tungsten. Payment bought delivery, not consumption.
- **Solvency.** The B17 ranking did not repeat. Both 1949 B outcomes occurred again across two runs (minimum zero or negative); in the single new F run US cash went negative and Sweden borrowed from 49, unlike B17 F. All nine 1980 runs had US minimum 428, final debt 6386 and Swedish debt zero. Across the four 1949 receipt runs SGP/KUW daily minima stayed above 4, ending debt 1.82/0; both ended debt-free in all four 1980 receipt runs.
- **Floor and idle holds.** One 60 and one 80 run per start: lowering the floor raised Indian coverage but reduced staffing. Keep 70 as a comparator. Unlike B17, both 1949 B runs idled civs. Both 1980 C runs peaked at three versus zero in B and D. Trace by tag before attributing this to interruption.
- **Trade and timing.** Zero native routes and lent CIC in all 119 gated saves. Seven live saves per start: 272–314 routes lending 402–490 CIC in 1949; 338–396 lending 536–685 in 1980. The slow 1980 B run and the first 1949 D/B gap did not repeat. No stable timing ranking.

**Limitations.** Four buyers, one actual seller, abundant supply and no transport, reload, FX, escrow or preferential rights. Logged material arithmetic checks the scripted pools, not independent native line use. Checkpoints cannot exclude transient routes. Completion is a disappearance proxy. Sample membership changed in 1949. Hands-off campaigns do not isolate the cause of borrowing or output differences.

**Next:** B19. Run short matched tests with one scarce steel unit, competing buyers, recipe-sized orders, interruption and reload. Reconcile seller output, applied quantities, payment and ownership of residuals. Keep B12b gates in the experiment only.

### B19. Settlement on application under a one-unit offer

**Decision: retain the application receipt; reject exclusive whole-lot allocation for these buyers.** Kuwait used 0.06 of one steel on each productive close. Singapore received nothing despite positive demand. Recording the US remainder did not make it reusable.

**Method.** Two 108-day 1949 starts with B17 B and B12b gates, then one paid reload. Register SGP then KUW for free allocation, KUW then SGP for paid. Both requested basic goods. Cap the US offer at one whole steel from free supply after existing holds. Use KUW first in stable tag order. Reserve the unit against US resources and credit the winner's household pool. Settle twice per close with a saved batch marker. Charge 0.01 per steel actually consumed by the basic recipe in the paid arm. Interrupt August before dispatch; retain a forecast for September's retry.

| Close | US basic units, both starts | KUW basic units, both | Steel applied / US remainder, both | Paid KUW / USA cash change |
|---|---:|---:|---|---|
| June | 719 | 0 | 0 / 1 | 0 / 0 |
| July | 720 | 2 | 0.06 / 0.94 | −0.00060 / +0.00060 |
| August | 720 | 0 | No dispatch | 0 / 0 |
| September | 718 | 2 | 0.06 / 0.94 | −0.00060 / +0.00060 |

- Free settlement moved no cash. Paid settlement totalled 0.00120 each way. Neither duplicate call nor interruption added a charge. Singapore made zero basic units throughout both starts.
- Reloaded 6 August at counter 76. September batch 3 again posted once, bringing cumulative payment to 0.00120. US basic output matched, but free steel differed (9801 versus 9779 uninterrupted). No full-state equivalence claim.
- All eight fresh-run checkpoints showed zero native routes and lent CIC. All three mounts verified; no overlay errors identified.

**Limitations.** Scarcity was an offer cap, not a depleted seller. Price and registration order changed together. No untreated seller, FX, transport or physical return. The US remainder was a recorded claim only. The whole unit was still reserved even when no goods were produced. The reload used player USA.

**Next:** B20. Split one seller reservation between both recipes. Reconcile actual use plus unallocated and returned material to one. Test both registration orders at the same price and compare against no dispatch.

### B20. Shared steel lots

**Decision: carry seller-owned inventory and bill applied quantities.** Both buyers produced basic goods twice from one US dispatch in either registration order. Keep this as a test case, not a production cutover.

**Method.** Three serial 78-day 1949 starts under B17 B and B12b gates: register SGP then KUW, no dispatch, then KUW then SGP. In the paid runs reserve one whole US steel in June only. Offer each buyer its whole basic demand times the tier recipe, bounded by remaining stock. Retain unused stock for the USA. Charge 0.01 per steel applied, calling settlement twice with a saved close marker. Recompute orders at mid-month.

| Close | Paid runs (n=2), SGP / KUW basic units | Steel used SGP / KUW | US inventory left | US receipts this close | US basic units, all three runs |
|---|---|---|---:|---:|---:|
| June | 0 / 0 | 0 / 0 | 1.00 | 0 | 719 |
| July | 5 / 2 | 0.15 / 0.06 | 0.79 | 0.00210 | 720 |
| August | 5 / 2 | 0.15 / 0.06 | 0.58 | 0.00210 | 720 |

- Each paid run: the June US steel pool was 9867 versus 9868 in the control. No further dispatch. Applied steel plus inventory equalled one at every close. Singapore paid 0.00300 and Kuwait 0.00120; US cash gained 0.00420 net of duplicate attempts. The control produced nothing for either buyer and transferred no cash.
- US basic steel bills matched across all three starts (28.76 / 28.80 / 28.80). Neither buyer held a whole civ at the sampled closes. All nine saves had zero routes and lent CIC. All mounts verified; no overlay errors identified.

**Limitations.** Combined orders used only 0.21 per productive close. Reversing registration did not test rationing when requests exceed stock. Carry worked inside the scripted account; return to native supply, shared-stock reload, FX and legal access were not tested. One start per configuration; no long-run or performance claim.

**Next:** inventory Finance and Trade callers. Use B20 as a regression case for a shadow ledger. Add a stock limit below combined demand and test reversed order, interruption and reload before enabling settlement.

## C. Static inventory after B20

[Source matrix and reproducible census](economy_finance_trade_inventory.md#literal-census), baseline `46e4d32792`. No new runtime observations. The “Next” lines in B are historical.

| Finding | Consequence for D |
|---|---|
| Setup runs income and two household ticks. Delayed export resync can order raw imports and adjusts projections. | Record only inside Full `ic_financial_monthly_pulse`; rebase after seeds. Never replay income or refresh helpers to obtain a quote. |
| Six raw and four CG prices feed one capped D debit. Seller D receipts use world ratios; neither side posts trade X. Coal enters factory offsets only among these accounts. | Capture exact prices at use, six-item bill, combined raw bill, cap relief and both credits. Do not fabricate bilateral matches or expect national D to balance globally. |
| Twelve script sites plus native orders. CG promises increment before confirmation with no literal release found. Quantity, price, resource rights and factory transfers have separate sources. | Replace purchases at entry. Preserve treaty benefits and track actual remaining commitments. Do not use current promises as opening inventory. |
| 1,395 money-helper calls coexist with 112 direct cash mutations including 76 history writes. The helper can borrow. | Classify spending authority and migrate affordability checks with writers. Protect holds from off-pulse spending, not just auto-buyers. |

**D2/D3 exception for review:** one whole dispatch may enter seller-owned household custody. Allocate fractional recipe shares within the lot; bill on application, not again on arrival. D3 arrival terms remain the ordinary comparison. B20's 0.00420 fixture cash is unrounded evidence, not A2 tick validation. At A1 startup prices even one basic unit quotes at 0.00009 X. Decide aggregation, minimum billing interval or finer precision before posting.

## D. Contract and settlement design

### D1. Ownership and identity

One authoritative record per agreement. Buyer and seller views are indexes into it, not independently writable copies. Trade owns matching, physical reservations, dispatch and delivery. Finance alone owns holds, clearing, cash, FX and liabilities. The destination consumer owns the application receipt. UI and AI submit the same requests. A callback running in another country scope must resolve the recorded parties rather than assuming the current country pays.

| Record | Required fields and lifetime |
|---|---|
| Request / quote | Stable request ID, buyer, payer, intended use, item, quantity, minimum acceptable fill, priority, supplier, route, price components, unit/currency, access and supply revision, expiry. Preview is disposable. Persist submitted requests until resolved; duplicate submissions return the existing result. |
| Agreement | Non-reused contract ID, parties including owners, carrier, insurer, sponsor and creditor where applicable; start, renewal and end dates; quantity basis, settlement channel, risk transfer, price lock, cancellation, grace and default terms. Persist while obligations remain. |
| Batch | Contract ID + due period + sequence. Requested, accepted, held, dispatched, arrived, lost, applied, released and still due quantities; item, window, locked quote, exchange rates, hold IDs, actual delivery destination, failure reason and next review date. |
| Posting | Batch ID + leg type + beneficiary + instalment or event sequence. Account, currency, signed amount, counterparty, effective date, receipt and reversal reference. Separate goods, freight, insurance, tax, aid, interest and principal. Save applied markers alongside amounts. |
| Close | Last processed period, request cutoff, opening snapshot revision, per-party control totals and residuals. Retain open items and closed sequence markers across reload. Compact completed detail only after reconciliation and expiry of refund rights; never reuse an old ID. |

Keep physical and financial status independent. A paid batch can be in transit; a delivered batch can be in arrears. An agreement may stop renewing while its last invoice remains collectible. A staged operation resumes at the first unapplied leg, not at the start of the batch. If a native effect has no reliable application receipt, do not repeat it on a guess: stop the affected contract and reconcile.

### D2. Monthly sequence

1. **Freeze input.** At a common cutoff include submitted orders, surviving contracts, access changes, previously closed production, stock, route capacity, opening balances and all outstanding holds. New requests after cutoff enter the next book. A click before matching creates a pending request, not guaranteed stock. Read the last complete snapshot if a country pulse runs before the global close.
2. **Protect existing claims.** Apply due releases and legally required suspensions first. Protect firm commitments, overdue service and authorised essential expenditure before discretionary orders. If a shock invalidates a hold, stop the unfunded part before dispatch. A claim already earned becomes an arrear rather than disappearing. Do not spend expected receipts in the same matching pass.
3. **Allocate deterministically.** Process existing contracted batches before new requests, then explicit priority and submission date. Within an equal group competing for the same seller/item, allocate whole units pro rata to feasible demand. Assign remainders by largest fractional share, then stable buyer and request ID. Process simultaneous pools by a published stable item/supplier key; reduce each buyer's remaining budget and route capacity as pools clear. Reallocate released quantities within that pool if a minimum fill fails. Reject an order whose required minimum exceeds availability. Never use country iteration order as priority.
4. **Reserve together.** Recheck quote revision, access, expiry, eligible origin, remaining surplus, shipping and all payer limits. Calculate the largest whole quantity whose rounded invoice and fees fit, subject to the accepted minimum. Without partial-fill consent require the full quantity. Validate every leg before writing the batch; a rejected request creates no hold. Reserve goods, transport, public D where applicable, X or clearing headroom and any subsidy exactly once.
5. **Dispatch and receive.** Consume the origin hold at dispatch, not again at arrival. Record actual service and transit loss. Apply the arrived quantity once to the named consumer or the approved rate bridge. Undispatched units remain available for a defined retry window or are released. Never replay missed non-stock months as physical inventory.
6. **Post when due.** Default commercial terms: goods payable on confirmed arrival, freight on actual dispatch, premium when coverage attaches. Release the corresponding financial hold as each due leg posts. Credit seller and service providers by the same amounts debited to their payers. Prepaid, financed and clearing legs follow D3. Never apply the legacy sold ratio to an identified shipment.
7. **Close and publish.** Reconcile A3 and B3, outstanding invoices, held funds, restricted balances and beneficiary totals. Publish immutable period results for Finance, Trade, CG and AI. Update histories once. A repeated close for that period must be a no-op. If a control fails, freeze new matching against the disputed balance and expose the mismatch; do not invent a balancing transfer.

### D3. Payment and interruption rules

| Case | Treatment |
|---|---|
| Public purchase | Hold the buyer's D appropriation and required X. On payment debit the treasury once and settle X once. Credit foreign X to the recipient economy. Credit domestic public proceeds only if the recipient is public. |
| Private purchase | Check private purchasing capacity and FX access. No automatic treasury debit or public export receipt. Model private budget/receipts separately; only explicit taxes, royalties or subsidies affect public cash. Until a private demand budget exists, do not silently assume unlimited purchasing power. |
| Subsidy or aid | Allocate the invoice among named payers before acceptance. A domestic subsidy shifts D incidence without a second national X transfer. External cash aid is either a funded transfer followed by a purchase or direct donor payment, never both. In-kind aid depletes donor goods without a commercial buyer invoice. |
| Bilateral clearing | Keep mirrored partner balances in agreement units, with a named conversion and debit ceiling. Buyer debit equals partner credit. Reserve headroom; no X movement until explicit conversion or net settlement. Disallow third-party spending, automatic FX substitution and duplicate export receipts. |
| Credit and borrowing | Supplier credit creates a payable and matching receivable, not an FX draw. Only the deposit and subsequent payments move X. A real external loan draw does move X and creates principal. Charge interest separately; only principal repayment reduces principal. Reuse loan ownership where appropriate; never service one debt through both ledgers. Full credit products belong to Phase 3. |
| Partial, lost or late | Default seller bears loss before arrival. Lost units leave origin, never enter buyer supply and earn no goods payment under those terms. Carrier fees already earned remain due. A buyer-risk contract names the earlier title transfer; bill that portion once. Insurance claims are separate payments to the risk bearer, capped at the covered loss. |
| Shortage or stale quote | Reject or resize before acceptance. A later seller shortfall suspends the undeliverable share, releases expired holds and offers a new quote for future periods. No automatic substitution at a higher price. |
| Embargo, war or lost access | Stop new acceptance and affected dispatches immediately on revalidation. Quarantine in-transit goods until return, permitted delivery or recorded loss. Freeze prohibited payments as blocked obligations. Lifting restrictions revalidates availability; it does not replay cancelled batches. |
| Cancellation and prepayment | Release only unused holds. A paid advance is an asset for the payer and a liability for the recipient. Apply it against delivered goods before billing a balance. Refund unused advances by a linked reversal less an explicit contractual penalty. Unpaid refunds remain claims. |
| Default | After the contractual grace date, classify any permitted but unpaid due amount as overdue, suspend further unsecured deliveries and expose a repayment or restructuring decision. A blocked payment is distinct from unwilling default. Record agreed write-offs symmetrically. Neither default nor reload recreates consumed goods. |

### D4. Arithmetic acceptance cases

Independent examples, not calibration targets. Except where noted use public counterparties, `e_buyer = 2 D/X`, `e_seller = 3 D/X`, one-month terms and no opening holds. All transport recipients in these examples are external to buyer and seller.

| Case | Inputs | Required result |
|---|---|---|
| Commercial sale | 8 units at 0.100 X, freight 0.020 X/unit, premium 0.040 X flat. Buyer opens with 5 D and 2 X. | Hold 2 D and 1 X; free 3 D and 1 X. On full performance release holds against payment. Seller receives 0.800 X and 2.400 seller D; carrier 0.160 X, insurer 0.040 X. No legacy 30% cap or second debit. |
| Partial shipment | Same contract; dispatch 6, arrive 5, lose 1, cancel 2. Coverage attached. | Origin down 6, buyer up 5. Pay 0.500 + 0.120 + 0.040 = 0.660 X, debit 1.320 D. Release excess 0.340 X and 0.680 D. No payment for the lost unit. |
| Budget limit | Buyer has 0.55 D and 1 X; price 0.100 X/unit, no fees, wants 3. | Two units cost 0.400 D and 0.200 X; three cost 0.600 D. Fill two only with consent, otherwise reject with zero holds. |
| Rival buyers | A and B each request 4 of 5 available units at equal priority, same date and sufficient funds. A sorts first. | A receives 3, B receives 2 even when iterated B first. Zero surplus, no second export offer. |
| Clearing | Debit ceiling 10, existing debit 8, request 3 at 1 clearing unit each. | At most 2 with consent. Closing debit 10, matching credit 10. No change to X or Western purchasing power. |
| Advance and embargo | Prepay 1 X for 10 units. Four arrive before the remainder is cancelled. Refund permitted, no fee. | Recognise 0.400 X of goods and return 0.600 X. No second payment for the four. Repeating the cancellation or reloading changes nothing. |
| Mixed payer | Private buyer owes 1 X; domestic government covers 25%. | Private incidence 1.500 D, public 0.500 D. National X falls by 1, not 1.25. An external donor paying the full invoice instead owes 1 X; buyer owes zero. |
| Credit | Invoice 4 X, 25% deposit, no interest, 12 equal instalments. | Pay 1 X now; principal 3 X, no draw. Each 0.250 X instalment reduces both principal and X once. A missed payment stays owed. |

### D5. Cutover controls

Keep the existing production, native deals, market refunds, compensation and legacy budget path authoritative during comparison. A shadow calculation may record differences only, never spend or supply. Compare the current capped import debit, discounted exports and raw bill to the replacement by cause. Convert the old cap to an explicit affordability policy if retained; do not ship unpaid excess.

Activate one writer per item and period. Switch the affected `IncomeGenerator.txt` receipts and expenses, raw and CG automatic buyers, native access, seller availability, CG coverage, compensation and display sources together after B passes. Separate food/nuclear domestic refunds from factory reimbursement. Reverse only recorded outstanding offsets; do not wipe unrelated offsite industry. If some items remain native, prove their costs and offsets can be isolated or defer the whole switch. The cutover targets fresh campaigns only (approved 2026-12-16): no mid-campaign migration, compatibility alias or reconstruction of live deals from older saves. Saves made after the cutover must reload without duplicated or lost postings. Until the approved retirement ships, isolate global trials from the existing production rule.

**Next decision:** the recorder is approved independently of [live policy choices](economy_finance_trade_inventory.md#decisions-and-implementation-gates). B12b exclusivity and destination proof still block cutover.

## Phase 2A recorder verification

HOI4 1.20.2, separate bubblewrap profiles with mount verification, headless Sway, normal native economy, accelerated calendar. Short fresh hands-off starts and plaintext reloads only. The [schema and activation instructions](economy_finance_trade_inventory.md#production-recorder-cwic_ft1) describe the production observer. The fixtures and extra comparison logging were disposable.

| Capture | Closes | Cached state passes | Cap relief | Countries missing raw SoldRatio | Snapshot log bytes |
|---|---:|---:|---:|---:|---:|
| June 1, 1949 | 187 | 0 | 20 | 145 | 377835 |
| February 1, 1980 | 211 | 147 | 9 | 184 | 439867 |
| July 1, 1949, controlled reload | 184 | 0 | 16 | 0 | 390811 |

All 582 closes passed `check_snapshots.py`, with zero unexplained treasury, principal or FX residuals. Independently checked 5,820 priced item pairs using decimal multiplication and division truncated toward zero at five places per step. This reproduces the samples, not the A2 range proof. Missing initial raw ratios affected all six raw items for the indicated countries; the engine valued those sales at zero. All CG ratios were present. Do not treat an unset ratio as measured zero demand. Startup and day-two resync generated no close. Full with the flag off at both starts and Disabled with it on in 1949 emitted no records or saved closing balances.

**Accounting findings.** A first comparison of principal repayments and draws did not explain the debt stock. Compaction removed positive remnants in 27 June and two February observations. The GDP pass also transfers debt during income, before service: VIE received .00068 D in June and lost the same amount to compaction. In July INO received .86628 D and VIE 1.39440 D, neither a cash draw. Measuring both sources closed these differences. No change to debt policy. No new double payment established.

**Reload fixtures.** Resumed June 4 at counter 12, stopped at 44. Of 182 continuous observations, seven had nonzero outside changes. A deliberately aged ENG marker produced status 2, calling the rebase hook for SGP gave epoch 2/status 3, and a fresh KUW marker suppressed duplicate collection. The sandbox set HOL cash to −10 D (9.48665 D drawn and booked), enabled a Swedish tranche (+4 D) and set a Canadian peg with .001 X left (.760 requested, .001 funded, .759 unfunded). These are probes, not normal policy outcomes. Duplicate, missing, truncated, wrong-width and inconsistent rows were rejected offline. Debug skip bypasses the caller by source inspection; no separate UI, release or debug campaign.

**Isolation limits.** In independent off/on saves, native routes differed (265/267 in 1949, 321/315 in 1980), as did cash, factory use and output. Debt and reserves agreed. For a tighter control, loaded byte-identical May 31 input three times and logged 19 live fields at IMF return across 187 tags. The on/off comparison during recorder development matched all sampled debt, FX, trade and factory values. Four cash results differed by at most .00836 D and MNL basic/durable production differed (20/2 versus 10/1). An off/off repeat reproduced three of the cash differences. BUL cash and MNL production remain unattributed. Plaintext loads logged save parsing errors including upgrade and AI strategy entries. No errors named recorder symbols or changed scripts. Do not claim identical AI campaigns or enable wider collection on that basis.

**Static checks.** Original script lines retained in order; diagnostic writes only, no RNG, scheduling or extra state/world loops. BOMs and line endings preserved. Guard flagged 22 existing character scopes in `IC_scripted_effects.txt`; no new unknown commands. File and scoped validation found no syntax errors but left helper scopes and argument blocks unresolved. Strings flagged for length rendered complete. Disabled cost is branch checks only; enabled cost includes 16–17 log lines per close, four saved scalars and one dated flag per observed country. No timing claim.

## Phase 2A offline reconciliation

Run `python -m unittest discover -s _tools/economy_check -p 'test_*.py'` from the repository root. [Checker commands and input limits](economy_finance_trade_inventory.md#production-recorder-cwic_ft1). The original logs were removed. No new game runs; the runtime totals above belong to the earlier recorder check.

- `test_snapshots.py` reconstructs rows with Phase 1 USA June/July and February financial observations, synthetic commodity/cap inputs and separate probes combining documented adjustment magnitudes. These are **not** captured records. The tests compare individual postings, totals, previous balances and all three residuals, perturb individual fields, and distinguish malformed, incomplete, discontinuous and unavailable evidence. Repeated filtered JSON must match byte for byte. A fractional seller case gives .49999 with intermediate truncation versus .50000 with final truncation only. This is the legacy observation rule, not settlement policy.
- `test_accounting.py` checks A1–A3 units, free balances, signed reversals and residuals, peg floors and small flows. `test_contracts.py` checks all eight D4 examples, including .660 X partial settlement, restricted earnings, advance refunds and missed instalments. They are hypothetical comparisons, not a production contract system or HOI4 range proof.
- `test_inventory.py` reproduces B19's .00120 paid total and B20's 1 → .79 → .58 and .00420 receipts in both orders. A **separate comparison** divides .12 steel into hundredths using equal-priority D2 shares and stable largest remainders: SGP .09, KUW .03. Mid-close serialization, retry and reversal leave no reusable stock or second charge. Neither fractional rationing nor the historical cash precision is approved for live settlement.
- Still open: numeric range and save precision, debt schedule versus scalar audit, seller depletion and native return, legal delivery and cutover exclusivity. These checks cannot establish causality for missing pulses or certify a production switch.

## Controlled neutrality follow-up

Seven isolated reloads of the byte-identical May 31, 1949 binary checkpoint covered 187 countries each. Of 1,309 completed observations, 561 enabled closes yielded 5,610 independently reconciled commodity valuations and 561 independently verified import caps. No accounting identity failed and no accounting residual was unexplained.

| Bulgaria | Off A | On | Off B |
|---|---:|---:|---:|
| Deployed manpower (thousands), before activation | 141.6 | 149.8 | 149.8 |
| Land expenditure D | .11899 | .12320 | .12320 |
| Military expenditure D | .15610 | .16031 | .16031 |
| Closing treasury D | 5.09161 | 5.08740 | 5.08740 |

The .00421 D cash difference exactly offsets military expenditure. The input differed before activation, and disabled runs diverged too. On and Off B matched on all 31,298 sampled values. All seven earlier paired cash differences also reconciled to military expenditure. A one-unit Chinese coal pool difference was inconsistent. MNL made 10 basic and 1 durable in all seven runs; the earlier 20/2 versus 10/1 remains unattributed.

Every binary reload logged the same 14 save-parser errors. No clean reload was established and no recorder-specific script errors were found. No reproducible recorder-caused economic mutation was identified. Retain the observer without correction; do not infer universal equivalence or repeat this investigation without new evidence. Disposable profiles, overlays, saves, logs and instrumentation were removed.

## Phase 2B African education

[Production contract](economy_finance_trade_inventory.md#phase-2b-domestic-spending). HOI4 1.20, 1949 bookmark, isolated Sway/Xwayland and bubblewrap profiles verified by device and inode under `/proc`. A hidden DDR country event supplied the hand, visibility and fiscal inputs, then invoked the production preview, dispatcher and Finance effects. It did not click the GUI or test its opener, tooltip rendering, natural AI selection or modifier expiry.

| Full treasury D | Preview and execution | End D |
|---:|---|---:|
| .09999 | Reject | .09999 |
| .10000 | Reject | .10000 |
| .10001 | Accept | .00001 |

- Full and Disabled each passed 13 rejected and six accepted action checks, including duplicate processing, retry, fresh selection and the post-load cases. Zero, negative, .05 D, PP exactly 15, wrong card, missing hand, hidden window, map view and loss of funding after an eligible preview left sampled state unchanged. A successful 1 D Full purchase left .9 D and 485 of 500 PP. Disabled left 1 D and charged the same PP. Decision list and selection cleared, the slot became vacant and the modifier appeared. Stability and communist popularity matched native control effects (+.01225 displayed stability for the .01 script award and +.01 popularity in Full); government support moved from 0 to .04. PP-only ID 3 still consumed the card.
- Existing 7 D debt, .2 payment, all five schedule arrays and 91 X were unchanged by purchases. A second API call without a cost and an unaffordable call both rejected. Full legacy +.25 took 1 to 1.25; exact legacy spending exhausted funds without debt. A mandatory .5 at zero increased debt to 7.5 and payments to .20833, appending one entry per array without changing row zero. Disabled left grants and obligations unposted.
- Fresh AI actions ran May 23 at 22:00. Separate May 25 binary loads reached May 26 at 22:00. Consumption, modifier and schedule survived. The replay attempt had no effect. **Do not infer continuity of all stocks between actions:** Full DDR went from .9 to 6.9 D before replay in both the uninterrupted and reloaded runs. That intervening +6 D is unattributed; PP also differed across runs. Neither moved during the rejected replay. Each load logged 14 save-parser errors, none specific to the fixture or observer.
- In a separate Full reload, switching to DDR before the events produced `is_ai=no` on May 26. The same action checks passed under player control. Both events ran after load, not across another human save boundary.
- With CWIC_FT1 enabled, the June 1 Full close reconciled 187 countries with no failed identities or residuals. There were 870 incomplete commodity quotes (missing ratios); no independent GDP sample for cap verification. This checks the monthly pulse, not attribution of off-pulse movements.

## Phase 2B Struggle for Africa family

[Family contract](economy_finance_trade_inventory.md#phase-2b-domestic-spending). Same isolation as above: HOI4 1.20, 1949 bookmark, Sway/Xwayland, bubblewrap profiles verified by `/proc` inode, binary saves. A hidden DDR event ran the production preview, dispatcher, Finance API and content effects. Every accepted row was compared with the **pre-migration effect body (b3c54ad407) run from the same opening state** as an in-engine oracle, plus independent expectations per decision.

| Decision | Cost D | Cost − .00001 | Exact | Cost + .00001 (Full end D) |
|---:|---:|---|---|---:|
| 1 | .10 | Reject | Reject | Accept (.00001) |
| 2 | .15 | Reject | Reject | Accept (.00001) |
| 4, 8 | .05 | Reject | Reject | Accept (.00001) |
| 5 | .08 | Reject | Reject | Accept (.00001) |
| 7 | .20 | Reject | Reject | Accept (.00001) |
| 10 | .10 | Reject | Reject | Accept (.00001) |
| 11 | .12 | Reject | Reject | Accept (.00001) |
| 12 | .04 | Reject | Reject | Accept (.00001) |
| 3, 6, 9 | PP only | Accept at 0 and −1 D | | No treasury change |

- **Matrix.** Full and Disabled each passed 150 rejected and 71 accepted checks across a fresh run and a separate binary reload. Per paid decision: the three boundaries, zero and negative treasury, PP 15 (reject) and 16 (accept), eligible preview then funds removed, card 2 selected over card 1's list, card 6 selected through its empty builder (the real stale GUI state), card missing from hand, card 7's list under card 1, row remapped to another Africa decision, hidden window, map view, success, duplicate and redraw-then-repeat. Rows −1 and 12, ID 10 at education 20 and each PP-only decision at zero, negative, PP 15, wrong card, hidden and duplicate were covered too. Rejections left all 35 sampled fields unchanged, including PP, treasury, debt, five schedule arrays, X, stability, war support, communist popularity, education, nine family modifiers, four flags, the timed idea, government support, six opinion values, hand, list and selection. No rejected row reached a legacy branch; card 7's list would otherwise have run decision 37.
- **Accepted rows.** Full debited exactly the table cost once; Disabled debited nothing; both spent 15 PP (ID 10 at education 20: +35, matching the legacy +50 alternative). 7 D principal, .2 payment, every array and 91 X stayed unchanged; no loan was created. All deltas matched the legacy body. Card, hand slot, list and selection cleared once. `cwic_elective_cost` was 0 after every family action, including consecutive actions in one execution.
- **Observed content.** ID 2: war support +.02, popularity +.02. ID 8: DDR's opinion of WGR −10 → −30. ID 11: toward CMR −10 → +5, support +.04. ID 10: education 10 → 11, support +.10. IDs 4, 7 and 11 cleared a set `flag_name_here`. ALG does not exist in 1949, so IDs 4 and 7 changed no opinion. Communist popularity moves stability (ID 2 +.0045 without a stability effect) in legacy and migrated rows alike.
- **Reload.** Separate May 25 binary loads in Full and Disabled kept modifiers, flags, idea, education, hand, list, selection and ledger; the replay rejected; all twelve decisions then succeeded and the exact/+.00001 boundaries held. Each load logged the same 14 save-parser errors; no fixture, observer or DDR script errors.
- **Human control.** A Full reload switched to DDR before the events: `is_ai=no`, all checks passed. Across a **separate human save boundary**: DDR as player ran the fresh event on May 26, the monthly autosave of June 1 was loaded as DDR, and the post-load event on June 3 passed every action check. Only the persisted ledger comparison differed, by the June 1 scheduled service (principal 7 → 6.8, payment .2 → .22833), which is expected across a monthly close.
- **Physical GUI clicks.** At 1920×1200 on that human autosave, with the hand set by console `eval_effect` and the game paused: clicking "Send Advisors" took 1 → .85 D and 500 → 485 PP, war support and popularity +.02, added the field-ops modifier and consumed the card; ledger unchanged. With .1 D, clicks on decisions 1 and 2 changed nothing. "Condemn ... Atrocities" (ID 3) kept 1 D, spent 15 PP, added +.01 popularity and the trade modifier. The window showed only because fixture state set `show_gdr_gui = 1`; production still has no opener.
- **CWIC_FT1.** June 1 Full close: 187 closes, no failed identities or residuals, 870 incomplete quotes (missing ratios). Import caps checked with `cwic_gdp_monthly` sampled on June 2: DDR 13.96465, USA 545.13219, BUL 2.00485, all passed.
- **Unattributed engine noise.** The Full observer run logged one `NEGATIVE RESOURCE EXCHANGE` assertion during the June 1 pulse, outside the fixture window. The other assertions appeared in a fixture-free probe too.
- Disposable profiles, overlays, saves, logs and input helpers were removed after reconciliation.

### Reproduction

Use [sandbox isolation](economy_rework_handoff.md#rebuilding-the-test-environment) only. Build a new overlay outside the mod, add the scratch descriptor and 1949 bookmark, use `save_as_binary=yes` without `-force_text_save`. For Disabled swap `default` and `option` only inside `CWIC_economy` in an overlay copy of `common/game_rules/00_game_rules.txt`. For Full enable `cwic_ft_obs_enabled` on day one and retain the complete June close; log `cwic_gdp_monthly` on June 2 for `--monthly-gdp`. Use the deliberate `TEST_FAIL_finance_checkpoint_1949_5_25.hoi4` in a second scratch profile with complete `continue_game.json` and `-continuelastsave`. Verify mount, save load, date and controller before accepting logs. Dismiss the USA introduction (click 650,627 at 1280×720) and unpause in the nested display. For a human boundary use console `tag DDR`, scratch `autosave="MONTHLY"` and move the post-load event past June 1. The checker cannot authenticate a reload from two filenames: never substitute day four from the same process.

```sh
python -m unittest discover -s _tools/economy_check -p 'test_*.py'
python _tools/economy_check/finance_runtime.py build "$scratch/overlay"
# After running each verified fresh / reload pair:
for mode in enabled disabled; do
  sed '/CWIC_FIN_ACCEPT;fresh_done/q' "$scratch/$mode/profile/logs/game.log" > "$scratch/$mode.log"
  python _tools/economy_check/finance_runtime.py check --mode "$mode" "$scratch/$mode.log" "$scratch/reload-$mode/profile/logs/game.log"
done
python _tools/economy_check/check_snapshots.py "$scratch/enabled/profile/logs/game.log" --bookmark 1949 --period 1949-06
python _tools/economy_check/check_snapshots.py "$scratch/enabled/profile/logs/game.log" --bookmark 1949 --country DDR --period 1949-06 --monthly-gdp "$ddr_gdp" --json
paths=(common/scripted_effects/{IC_Economic_Scripted_Effects,CWIC_GDR_Card_Game_Effects}.txt common/scripted_triggers/{IC_Economic_System_Triggers,DDR_scripted_triggers}.txt common/scripted_guis/East_Germany.txt)
mcp__hoi4_agent_tools_hoi4_script_guard -j "$(jq -cn --args '{paths:$ARGS.positional}' "${paths[@]}")"
for path in "${paths[@]}"; do mcp__hoi4_agent_tools_hoi4_script_validate -j "$(jq -cn --arg p "$path" '{path:$p}')"; done
# body.json: {"source": extracted inner script, "scope": "country", "kind": "effect" or "trigger"}
mcp__hoi4_agent_tools_hoi4_script_validate @body.json
```

36 offline tests passed. Guard found no invented commands in the five files. File validation reported zero findings in both changed files. Country-scoped checks of the claim, eligibility, preview, dispatcher, family and reward bodies found no errors; scripted helpers and native argument blocks stayed unresolved and the long preview body hit the command limit. These are not runtime passes.

## Phase 2B East German cards

[Family contract](economy_finance_trade_inventory.md#phase-2b-domestic-spending). Approved gates: PP strictly above the row's own gross charge; cash strictly above any positive D price; 18, 66 and 67 disabled without consuming the card. Decisions 13–262 contributed 233 paid rows and 14 PP-only rows. Including Struggle for Africa gives 242 paid and 17 PP-only. Card 41 has no paid action. No GUI activation or compatibility path was added.

- **Reference.** Run from a checkout containing `ac9fecb840`. The generator extracts the old builders, gross charges and reward bodies for 13–262 from that revision. The original 1–12 controls still include their pre-Finance debit. Comparing ordered script tokens separately found all 259 reward bodies identical after stripping the old money calls. This covers target and duration literals, not whether a target exists in a given campaign.
- **Oracle isolation.** An early run exposed an invalid comparison: repeated policy changes reached the policing cap, so decision 15 spent 20 PP on first use but later netted +30. Reset the policy and reward state before comparing controls. Decision 218 always spends 8 and grants 5 back; its gate is above 8, not above 3. Compare observed deltas, not an assumption that PP is the only changed quantity.
- **Random scope.** IDs 13, 19, 42, 57, 58, 110, 199 and 254 choose an owned state. Check state-independent effects rather than requiring a second roll to pick the same state. The fixture is not proof of every building, faction, technology bonus, foreign effect or modifier lifetime.
- **Final AI runs.** HOI4 1.20, 1949, nested Sway/Xwayland, separate bubblewrap profiles verified by mount and inode. Full and Disabled each passed 2,237 rejections and 1,340 acceptances across a May 23 fresh event and a separate May 25 binary reload. All 251 deterministic success rows had identical 35-field openings and matching sampled reward deltas after resetting reciprocal WGR opinions. The remaining eight used independent checks. This exercises the scripted dispatcher under AI control, not AI card selection.
- **Boundaries.** For each paid action, cost − .00001, exact, zero, negative cash and PP at cost rejected. Cost + .00001 left .00001 in Full and the entire opening cash in Disabled; PP one above cost allowed execution. All 17 PP-only actions worked at zero and −1 D. The 42 builder probes covered stale previews (card 41 still succeeds with negative cash), wrong card/list/row, stale builders 0/6/8, missing card, hidden window, map, both out-of-range indices and repeat after redraw. Duplicate and disabled clicks did not consume another card.
- **Posting.** No rejected sample changed. Accepted actions preserved principal 7, payment .2, five schedule lengths and entries, and 91 X. Cost scratch cleared. API retry, grant and compulsory borrowing controls passed. Each `HOI4bin5` reload retained the saved content and ledger, rejected replay and repeated success and paid exact/above tests. Each logged 14 save-parser errors; no matches for the fixture or changed scripts.
- **June close.** Full CWIC_FT1: 187 closes, zero failed identities or residuals; 870 quote ratios unavailable. USA import cap passed with June 2 22:00 monthly GDP 545.13219. No separate DDR/BUL GDP sample in this close. One `NEGATIVE RESOURCE EXCHANGE` assertion at June 1 02:00 remains unattributed; reconciliation is not a clean engine log.
- **Reproduction.** Use the [preceding commands](#reproduction) with a fresh overlay per mode and separate scratch profiles for each `-continuelastsave` run. Preserve the original checkpoint bytes and provide complete continue metadata. Truncate only the fresh log at `fresh_done`: the uninterrupted campaign also fires the second event. Use only the second process for `reload_done`. For human tests delay the two events around the June 1 monthly autosave and verify the actor rather than inferring it from console input.
- **Full human boundary.** In a separate run use console `tag DDR`, scratch `MONTHLY` autosaves, delay the fresh event to May 29 and the second to June 2, and log `is_ai` separately on both sides. Copy the first autosave on close, then continue it in a new process. DDR was human May 29 22:00 and again June 2 22:00 after loading June 1 02:00. Close the obstructing panel with `eval_effect set_variable = { show_gdr_gui = 0 }`; the fixture sets it again for each prepared action. Check any extra actor marker separately from the standard log format. All action checks passed. The ordinary same-month checker correctly flagged exactly three differences across the close: principal and first schedule total 7 → 6.8, current payment .2 → .22833. First scheduled payment stayed .2, other entries and lengths held, FX stayed 91. Cash .9 → 12.59844 includes monthly operations and is not an action debit. No physical card clicks were tested in this batch.
- **Static checks.** 36 unit tests passed. Guard clean across both changed scripts, `East_Germany.txt` and both Finance owners. File validation was partial (unfixed scope or no recognized block). Country checks split long chains at branch boundaries, starting each slice with `if` to stay under the 64,000-character and 256-command limits. No errors; unresolved helpers and native arguments remain outside static proof.

## Phase 2B special-project outcomes

[Classification and counts](economy_finance_trade_inventory.md#phase-2b-special-project-outcomes). Census oracle `57a001e474`; `special_project_census.py` and `test_special_projects.py` reproduce it. The classification sections below predate the migration; [implementation evidence](#implementation-and-runtime-evidence-2026-12-16) follows the acceptance plan.

### Engine feasibility

D = installed 1.20 documentation (`common/special_projects/**/documentation.md`, `documentation/*.md`, vanilla loc); B = strings in the 1.20 `hoi4` binary, source-inferred; P = proven in the isolated probe below; U = unproven.

| Question | Finding | Basis |
|---|---|---|
| Option-level gates | `allowed`, `available`, `visible`, `trigger` and `ai_chance` inside `option` each log `Unexpected token`. Options accept only `token`, `default`, `narrative` and `iteration_output`. No option can be hidden, disabled or AI-weighted. | P, D; vanilla 264 and mod 1,272 options use no other key |
| Reward-level gates | `allowed`, `threshold`, `weight` (ROOT project, FROM country), `fire_only_once`, `force_reward_if_available` select the reward, not the option. Removing a reward when broke would skip its setback. | D |
| Default | At most one `default = yes`, else the first option; the database asserts a default exists. It is chosen "automatically if a new iteration completes, or if the project is completed". No calendar timeout. | D (vanilla `SPECIAL_PROJECT_DEFAULT_ITERATION_REWARD_OPTION_CHOICE`), B |
| Human choice | Multiple-choice window with a confirm button (`No reward option is selected - cannot confirm`) sent as `CPrototypeRewardOptionCommand`. Effects therefore run at confirmation or default resolution, possibly after the treasury changed. Pending rewards are counted as unread; the load path validates saved iteration rewards against the database. | B; execution timing and reload U |
| AI choice | No documented policy and no option weights. | U |
| Scopes | `country_effects`: country, FROM project; `facility_state_effects`: state; `scientist_effects`: character. Temporary variables do not span weight, preview and execution. | D; temps source-inferred |
| Progress | Iteration progress is engine-owned; options change it only through `FROM = { add_project_progress_ratio }` (used by all 395 defaults). Legacy debits never grant progress without payment or loan. | D, source |
| Scripted resolution | `complete_special_project` with `iteration_output` uses the default when no option is named. `complete_prototype_reward_option` accepts `prototype_reward_option`; the documented `prototyp_reward_option` and `option` are rejected. Calling it on a project with no running program **crashed** (exit 11). No production caller. | D, P |
| GUI | No scripted GUI is needed for the approved design. Hiding options would require replacing the engine window. | D, B |

**Consequence.** Atomicity must live inside the option's `country_effects`: one synchronous revalidation, then either the funded debit or the refusal outcome. No persisted marker is required because every legitimate resolution is a separate purchase. Option a cannot be removed from the AI or a broke player.

### Isolated probes

HOI4 1.20, 1949 bookmark, nested headless Sway/Xwayland, bubblewrap with read-only root, private `/dev`, `/proc`, HOME, cache and runtime. The scratch profile was bound over the real profile path; the launcher required the hoi4 PID's `/proc/<pid>/mountinfo` to show that mount and its profile inode to match before accepting evidence. Binary saves. Full and Disabled (rule swap only in the overlay copy). The overlay added a USA/SOV test project with a fast complexity constant, a repeatable reward mirroring `sp_cwic_space_cx_1001` with the proposed gated option a, a legacy control and an unreferenced parser probe.

- **Parser:** both modes logged the five option-level `Unexpected token` errors above.
- **No DLC in the sandbox:** `Active DLC Count: 0`; `Could not find DLC 'Gotterdammerung' in store backend` (no Steam client: `SteamAPI_Init` could not load `steamclient.so`). Neither AI started the test project in 400 days (`SPP;never`), so no reward resolved naturally. **This applies to every earlier sandbox run too**: DLC-gated content never ran there.
- **Forced resolution:** `sp:fa_probe_project = { complete_prototype_reward_option = { prototype_reward = fa_probe_reward prototype_reward_option = fa_probe_reward_a } }` on the idle project crashed immediately after the first logged case (1949-05-24). The minidump stayed in the scratch profile.
- Scratch data, overlays, logs, dumps and helpers were removed. `~/b16` is intact.

No probe proved the reward-path debit, fallback, AI choice, preview or pending-reward reload. The `cwic_try_elective_spend` boundaries remain proven by the DDR runs; the setback effect is the production default's own effect.

### Approved implementation (2026-12-16)

- **CX (395 options a).** Keep the existing price tooltip and add one static ASCII line: "If the treasury cannot cover this when it resolves, the project loses 5% progress instead." In `hidden_effect` set `cwic_elective_cost` to the old magnitude and call one project helper in `common/scripted_effects/CWIC_space_race_effects.txt` (space owner). The helper calls `cwic_try_elective_spend` and, when `cwic_elective_paid = 0`, applies `FROM = { add_project_progress_ratio = constant:sp_progress.loss.low }`. It is not a Finance API: no other caller, no PP or borrowing branch. Options b and c are unchanged.
- **Four-Inch Flight b** (`space_projects.toml`): the same helper, because its refusal (option a) is also loss .05.
- **N1 "Keep going" and Apollo 13 a** (toml): inline in the option. Paid: keep the option's other effects (loss .10; stability +.02). Unpaid: apply the alternative's outcome (loss .15 and +50 PP; loss .10). Each gets its own static unfunded line.
- **N1 test stand a**: unchanged legacy `cwic_change_money` (compulsory, automatic borrowing). Default content defect reported only.
- **Prices.** Engine tooltip evaluation of temporary variables in reward options is unproven, so keep the literal in the tooltip key and the effect. The planned census `--compare` check enforces equality. Regenerate the SP file with `build_space_projects.py`; its French output must stay byte-identical.
- **Modes.** Full posts once with strict surplus and never borrows. Disabled authorizes without posting (cash 1,000,000), so option a remains free there as before.
- **AI.** No per-option control is possible. An AI that picks an unaffordable option a now takes the setback instead of a loan. Defaults are unchanged.

### Acceptance plan for the implementation commit

Automated offline, using `57a001e474` as the oracle:

- Add `--compare` to `special_project_census.py`. Require all 395 CX options a to keep their price and tooltip key, call the helper and drop `cwic_change_money`. Options b/c and all reward headers must have token-identical bodies. Only the three approved SP options may change, matching the inline bodies above; the test stand must still call legacy. SP must equal fresh generator output. No other `cwic_change_money` may remain under `common/special_projects`.
- The helper's fallback must match every migrated reward's default effect (loss .05). New loc keys must be English, ASCII, in a BOM file, and used.
- Run `script_guard` and `script_validate` on the changed files, the generator tests and `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`.

Runtime (approved: Steam-connected sandbox; the bubblewrap profile binding is unchanged and DLC must be logged active before evidence counts):

- **Fixture project** for USA and SOV, listing all 395 CX generic rewards, with a fast complexity constant. Start it under AI and observe natural selections per option to measure AI policy. Never force a reward on an idle project. While the program runs, force each option a with `complete_prototype_reward_option` at cost − .00001, exact, + .00001, zero and −1. Expected: Full pays only above the cost and leaves .00001; every other case leaves cash unchanged and takes the setback. Debt, payments, five arrays and FX must not change, `cwic_elective_cost` must end at 0, and there must be no loan. Disabled never posts. Paired legacy controls must still borrow (mandatory) and grant. Repeat a resolution to confirm two independent charges. Run PP options at 0 PP for unchanged legacy behaviour.
- **Exceptions:** run the real USA/SOV projects with `sp_unlock_all`/`sp_fast` in the human sandbox and cover the same boundaries for Four-Inch Flight, Keep going and Apollo 13. The test stand must still borrow at zero cash.
- **Human:** after the console tag switch, open a pending reward at cost + .00001. Check the preview lines, then drain cash by `eval_effect` before confirming: the setback must apply with no debit. Leave one reward pending across the next iteration: the default must resolve once. Save a binary game with a reward pending, reload it with complete `continue_game.json` and `-continuelastsave`, and confirm it resolves once. Verify actor (`is_ai`) and dates from the log.
- **Progress:** scripts cannot read project progress. Record it from the facility view or a separate diagnostic plaintext save, never the reload save.
- **Close:** Full CWIC_FT1 June 1949 close with `cwic_gdp_monthly` sampled independently for `--monthly-gdp`.
- Keep the DDR fixture unchanged; build a separate disposable overlay generated from the census rows.

### Implementation and runtime evidence (2026-12-16)

Implemented as approved. `special_project_census.py --compare` passes: 398 elective options, N1 test stand a still legacy, every other option body and reward header token-identical to `57a001e474`, helper fallback equal to the migrated defaults, new loc keys present and ASCII. `test_special_projects.py` also rejects a free, repriced or legacy option a, a helper without fallback and a missing loc key. The SP file was regenerated with `build_space_projects.py`; only the three options changed and English and French generated loc are byte-identical. The toml had drifted from hand-edited tech names in the generated file (51 unknown techs blocked the generator); it was resynced to the committed names, which reproduces HEAD exactly. The generator would also reorder two debug-decision tech lines; that file was left unchanged.

**Sandbox.** Same bubblewrap isolation and mountinfo/inode gate as above, plus a read-only bind of `~/.steam` and the host `/dev/shm` for the running Steam client. The game directory's `steam_appid.txt` prevents a relaunch outside the sandbox; no unsandboxed `hoi4` appeared. Logs show `Active DLC Count: 36` and Gotterdammerung active. Fixture: `python _tools/economy_check/special_project_runtime.py build DIR` (USA/SOV project, complexity 5, one-day iterations, all 395 CX rewards, a forced watch reward, the four paid SP options re-hosted verbatim, legacy controls); `check --mode enabled|disabled FRESH.log RELOAD.log` checks every row.

| Run | Result |
|---|---|
| Full, fresh 1949 hands-off | USA started the project on day 2. Fresh and post matrices: 2 × 2,000 forced resolutions at cost − .00001, exact, + .00001, 0 and −1. Only + .00001 paid, leaving .00001; debt, payments, five arrays, FX unchanged; `cwic_elective_cost` 0. |
| Full, binary reload (28 May) | Post matrix 2,000 rows passed; no fresh matrix or restart repeated. |
| Disabled, fresh and reload | 6,000 rows passed: no posting; above the price authorizes, at or below applies the setback. |
| Natural AI | Watch reward with the production helper at five cash levels: paid only at .20001 (16 Full and 17 Disabled cases). Hands-off USA chose a/b/c 16/17/10 (Full) and 17/11/15 (Disabled), so the AI does not only take the default. SOV never started the fixture. |
| Exceptions | Four-Inch Flight b as CX. Keep going: paid leaves PP unchanged; unpaid adds 50 PP, no debit. Apollo 13: paid raised stability (.98175 to the 1.0 cap); unpaid unchanged. Test stand still borrows: .00001 at cost − .00001, 1.5 at 0, 2.5 at −1 (cash reset to 0). |
| Controls | Repeat charge 1 → .8 → .6. PP option at PP 10 → −15 (unchanged, unconditional). Legacy spend at .1 borrowed .1 with one new debt row; grant added .25. |
| Human | Console `tag USA` under `-hands_off` left USA AI. Reloading a hands-off binary save made USA the player (`is_ai` 0); a reward was pending on load. Preview showed `Costs 350M` and the unfunded line. After funding to 50 and draining to .10 while pending, confirming option a kept cash .10 and debt unchanged; the facility view showed 50% → 45%. A funded option a (100M) took cash 50 → 49.90 with progress unchanged. Two unattended rewards resolved to their defaults at the next iteration with no ledger change. |
| June close | `check_snapshots.py --country USA --period 1949-06 --monthly-gdp 545.13219`: one full close, 0 failed identities, residuals 0. |

`error.log` has no entry for the changed files; the only fixture warning is the expected `force_reward_if_available` on a repeatable reward. Exception options ran re-hosted in the fixture, not inside their real projects. Forced resolutions cannot read progress; the setback was observed only in the human run. Sandbox data was removed; `~/b16` is intact.

## Phase 2B conflict financing

[Classification and counts](economy_finance_trade_inventory.md#phase-2b-conflict-financing-mlavie). Census oracle `d2976ac85c`; `conflict_finance_census.py` and `test_conflict_finance.py` reproduce it. The paths and census below describe the original implementation. See [conflict purchase verification](#conflict-purchase-verification) for the migration.

### Execution paths

| Path | Order today | Consequence |
|---|---|---|
| Malaya human click (`G/MLA_gui.txt:270`) | Enabled: no 5-day flag, PP > 25, `malaya_state_decision_enabled` on the selected state. Click: refresh, flag, −25 PP, then the row effect in state scope. | PP and cooldown are spent before any payment. A row whose cash gate is below its debit, or has none, borrows the shortfall. |
| Malaya AI (`E/MLA_scripted_effects.txt:373`) | Monthly for AI MLA and MAL with an active contest, PP > 25 and no flag. Picks a state, loops the list, runs the first enabled row, then −25 PP and the flag. | The loop did not stop after one row in the sandbox; see defects. ENG, NBO, SRM and SIA never act as AI. |
| VIE state actions (`G/South_Vietnam_gui.txt:2434`) | Enabled and every effect branch test `VIE_Can_*_trigger`: PP and cash strictly above the shown price, state conditions. Then −PP, debit, state effects. | Cannot borrow. The trailing struggle award retests the trigger after spending. |
| TRP remittance (`O/VIE_on_actions.txt:145`) | Monthly: TRP pays .8 × its tax take, VIE receives it. | Paired transfer; the payer can borrow. Out of scope here. |

### Runtime census

Steam-connected sandbox (same isolation as the special-project runs: bubblewrap, read-only root, scratch profile bound over the real one, mountinfo and inode verified, Gotterdammerung active). 1949 bookmark, Full, hands-off, 23 May 1949 to 5 June 1952. The overlay only logged daily cash, debt, debt rows, PP, AI and insurgency status and list length for MLA, MAL, ENG, VIE, TRP, NBO, SIA and SRM; the production `IC_MALAYA|AI_ACTION` lines identified Malaya actions.

| Tag | Cash start → end (minimum) | Debt start → end, rows | Actions |
|---|---|---|---|
| MLA | 5.00 → 3.31 (3.26) until it ceased on 2 April 1952 | 0 → 0, rows 3 → 0 | 24 AI actions on four monthly turns (1000, 1001, 1003, 1004, 1005, 1008, 1009) |
| MAL | 5.00 → 0.00 (0.00) | 10.21 → 14.14, rows 4 → 6 | 4 AI actions (1107 and 1109 on each of two turns) at 4.16 and 2.12 D |
| ENG | 29 → 285 | 1,923 → 1,655 | none (no AI turn) |
| VIE | 4.90 → 33.00 (0.00) | 0 → 3.06, rows 3 → 8 | Purchases only above the price (cash steps −.25, −.30, −.40); none at zero cash |

No Malaya action changed debt or debt rows, so legacy borrowing never fired in this window. Each MLA turn took five to seven actions in one day: on 1 November 1950 cash fell .44 (1000, 1001, 1003, 1005, 1009 at .12 + .08 + .05 + .09 + .11) and PP fell from 75 to −39; on 1 March 1951 PP reached −88. NBO, SIA and SRM lists stayed empty and TRP never existed, so those families have no runtime evidence. Scratch data was removed afterwards.

### Approved implementation (2026-12-16)

- **Malaya, one entry.** Move the shared wrapper (flag, −25 PP) behind the row's payment, so the GUI click and the AI turn call one effect that revalidates `malaya_state_decision_enabled`, pays and only then spends PP, sets the flag and applies the row. Unpaid: nothing happens. Free rows 1010 and 1110 always proceed.
- **Malaya prices.** Each paid row's price is its legacy ROOT debit. Every paid row's enabled clause tests `ROOT.currentMoney >` that price (replacing the 60 mismatched gates where needed and adding the 17 missing ones), and each "Funds above $X" line shows it (fix the 54 existing lines, add lines for rows without one). Payment uses `cwic_try_elective_spend` with `cwic_elective_cost` in ROOT scope.
- **1000.** Require and pay .12 first; if paid and MLA is not an insurgency, credit MLA .06 with the legacy grant path; the insurgency branch is unchanged.
- **1104.** After ROOT pays .12, MLA pays .08 through `cwic_try_elective_spend` in MLA scope: taken only from a surplus above .08, never by loan, and the row's other effects do not depend on it.
- **Unreachable families** 1300, 1400, 1500 and 1700 get the same treatment.
- **VIE.** In each Open Diplomacy and Promise Funds branch, pay the shown price (.25/.5, .05/.15) with the elective API before the state effects and apply them only when paid. Evaluate `VIE_Can_Open_Diplomacy_trigger` once into a temporary before the branches and use it for the struggle award.
- **Unchanged.** TRP remittance (paired-transfer queue), sect wealth gates, the `V:1169` seed write, and the AI loop and loc defects (report only).

### Acceptance plan for the implementation commit

- Extend the census with `--compare` against `d2976ac85c`: every paid Malaya row calls the shared payment once with its legacy debit; its gate and shown funds equal that debit; non-money row effects are token-identical; 1000 and 1104 match the approved order; no `cwic_change_money` debit remains in the two systems except the 1000 credit; VIE branches charge the shown price and keep their state effects; the struggle award reads the pre-payment result; the remittance is unchanged.
- `script_guard` and `script_validate` on the changed files; `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`.
- Runtime fixture (Steam sandbox, Full and Disabled, binary reload): call the shared Malaya entry for every row at price − .00001, exact, + .00001, 0 and −1 with PP 500 and the row's state prepared. Only + .00001 pays; otherwise cash, debt, five arrays, FX, PP and the flag are unchanged and no row effect applies. Cover 1000 inside and outside an insurgency and 1104 with MLA below, at and above .08. Disabled posts nothing. Run the MLA and MAL AI turns at the boundaries. For VIE, call both effects for every display at the same boundaries and confirm the struggle award follows every successful Open Diplomacy. Check a human click and the tooltip after funds change, binary reload mid-cooldown, and the next CWIC_FT1 close.

### Conflict purchase verification

`python _tools/economy_check/conflict_finance_census.py --compare` checks both callers, the payment and reward order, the gates and English prices, the struggle award, remittance and sect gates against `d2976ac85c`. The mutation tests reject free, repriced and legacy-payment versions of both systems. Guard reported 18 existing character-scope uses (five Malaya, thirteen VIE); the names occur in `common/characters`. Validation was partial: helper scopes are inferred at runtime and the validator did not recognize the scripted GUI family.

**Reproduction.** Run `python _tools/economy_check/conflict_finance_runtime.py build DIR` into a new directory. Use the [Steam sandbox](#implementation-and-runtime-evidence-2026-12-16) with that overlay, the 1949 bookmark, `save_as_binary=yes`, USA hands-off and the test checkpoint enabled. Wait for `CFA;done`, preserve `game.log`, then reload the 25 May `HOI4bin` checkpoint with the game's complete `continue_game.json` and `-continuelastsave`. Unpause after the introduction appears. Run `conflict_finance_runtime.py check --mode enabled FRESH.log RELOAD.log`; repeat with `disabled` and the DISABLED option body first under `default` in an overlay copy of `common/game_rules/00_game_rules.txt`. Keep that file BOM-free. A BOM in an early scratch copy caused parser errors and the supposed Disabled run logged `CFA;mode;enabled`; it was discarded. Require `CFA;mode;disabled` and no FT1 records. Verify the profile mount and inode before input or evidence. Each launch used private Sway/Xwayland, read-only root and Steam bind, shared `/dev/shm` and a scratch profile. Gotterdammerung was among 36 active DLC.

The fixture gives ENG a one-row list and prepares the state, equipment and divisions even for actions without production callers. Its copy of the Malaya effect records the selected reward ID immediately after the PP/cooldown helper. The marker tests entry into the reward, not the success of every individual content effect. The VIE setup clears the war-over flag and resets the two struggle scores between cases so that every award is tested during an active struggle. AI cases use one eligible target (Perak), one candidate and retries only for the historical skip. They do not test multi-row AI loop termination.

**Results per mode (2026-12-16).** Fresh and post matrices plus a post matrix from the binary reload passed: 1,198 Malaya actions, 1,080 VIE actions and ten AI turns. The fresh campaign includes a final funded 1003 action before saving. On reload ENG retained its five-day cooldown and only the post matrix ran.

- All 79 Malaya rows and both VIE actions on 36 displays ran at price − .00001, exact, + .00001, zero and −1. Only + .00001 authorized a paid action. Full left .00001; Disabled posted nothing, including the other-party legs. Rows 1010 and 1110 ran at all five balances. Unpaid actions left PP, cooldown and the observed rewards unchanged. The cost cleared, and debt, payments, all five schedule arrays (counts and entries) and FX remained unchanged.
- Outside the insurgency 1000 charged .12 before the separate .06 MLA grant. During it MLA gained 10 PP and no cash. On 1104 MLA kept .07999 and .08; .08001 fell to .00001 in Full. The main action ran in all three cases. MLA AI 1001 and MAL AI 1107 acted only above price. Every funded Open Diplomacy added 15 pro-ethnic and 25 de-escalation points, including at the last .00001 of surplus.
- `check_snapshots.py LOG --country USA --period 1949-06 --monthly-gdp 545.13219` used the June 2 observation. Full fresh and reload each had one full close, zero failed identities and zero D/debt/FX residuals. Six resource ratios were missing in each first close. Disabled emitted no FT1 records. The unchanged Malaya resistance effects logged that Perak had no resistance (28 per matrix); those local outcomes are not verified.

**Human, Full.** On a separate 25 May binary reload with the uninstrumented Malaya effect, switched to MLA (`is_ai = 0`) and opened row 1003 in Perak. At .05001 the preview showed “Funds above $50M”, a 50M debit and −25 PP. Draining to .05 and refreshing disabled the row and cleared the effect preview. Clicking left .05, 500 PP, zero debt and no cooldown. Restoring .05001 and clicking twice left .00001, 475 PP, zero debt and the cooldown set. The separate `Decision_1003_Completed` state flag did not read back as set; this does not establish the longer content lockout. The AI break and duplicate description selector were not changed.

No unsandboxed game process appeared. Scratch profiles, logs, saves and helpers were removed.

## Phase 2B environment spending

[Classification and counts](economy_finance_trade_inventory.md#phase-2b-environment-spending). Census oracle `62e6a99a4f`; `environment_finance_census.py` and `test_environment_finance.py` reproduce it. No production script changed.

### Execution paths

| Path | Order today | Consequence |
|---|---|---|
| Land/water click (`G/State_Category.txt:86–91`) | Enabled: owned and controlled by ROOT, no running campaign, tier flag, PP and cash strictly above the tier price. Click: the effect runs in state scope; `var:owner` pays with legacy `cwic_change_money`, then loses PP; the state counter becomes 12. | No AI path (`ai_enabled = no`). The effect has no gate of its own, so any other caller would borrow. |
| Monthly countdown (`E/CWIC_Enviroment.txt:237` via `industrial_pulse`) | −1 counter and campaign recovery per state pollution pass; Full only. | Players: twelve months. An AI owner after July 1949 ticks every third month. Disabled never ticks. |
| `religion_prosyletization_cost` (`E/CWIC_Enviroment.txt:706`) | No caller. The live, differently spelled `religion_proselytization_cost` is in `E/CWIC_Religion_GUI.txt`. | Unreachable. |

### Runtime evidence (2026-12-16)

Steam-connected sandbox with the documented isolation: bubblewrap with read-only root, private `/dev`, `/proc`, HOME, cache and runtime, scratch profile bound over the real profile (mountinfo entry and inode checked before evidence), `~/.steam` read-only in the scratch HOME, `/dev/shm` bound, nested headless Sway/Xwayland with a private runtime directory, 1280×720 in both settings files, binary saves. `steam_appid.txt` present; every run logged `Active DLC: Gotterdammerung`. Full used the original rules; Disabled swapped only the option bodies in a BOM-free overlay copy of `00_game_rules.txt`, and the fixture logged `cwic_economy_disabled`. The disposable overlay ran on USA's first day: it set state 360's land or water pollution to each tier, reset its counter, set USA cash to price − .00001, exact, + .00001, 0 and −1 with 500 PP, called the production effect and logged cash, debt, debt rows, PP and counter. It also started both campaigns in state 1742 and logged every counter change.

| Run | Observed |
|---|---|
| Full, fresh, hands-off | `var:owner` resolved to USA in all 50 cases. Every case charged the full PP and set the counter to 12. Above: cash fell by the price, leaving .00001. Exact: cash 0, no debt. Below: cash 0 and a new .00001 debt row. Zero: a new row for the full price. −1: cash reset to 0, debt rose by price + 1. The religion duplicate called directly at HDI .5 charged .3 D and 15 PP. |
| Disabled, fresh | 50 cases: cash, debt and rows unchanged; PP charged; counter 12. State 1742 stayed at 12 through 1 December 1949. |
| Countdown | Hands-off USA (AI): 12 on 23 May, then 11 (1 Jun), 10 (1 Jul), 9 (1 Sep), 8 (1 Dec). Land pollution 250 → 205.42, water 250 → 215.57. |
| Full, binary reload | 26 May test checkpoint reloaded with a complete `continue_game.json` and `-continuelastsave`; no matrix repeated. As player, the counter fell monthly from 11 (1 Jun) to 5 (1 Dec). |
| Human GUI (same reload) | Tier text showed "Cost: 30 PP, 0.7B$". At cash .7 after a view refresh the click posted nothing. After raising cash to .70001 by console the button stayed disabled until `sd_view_dirty` changed; then one click paid .7 and 30 PP and set 12, with no debt change. After the view was refreshed at .70001 and cash then drained to .5, the click posted nothing. |

1949 start: no state is catastrophic or dead zone. Full counts: land disturbed/degraded/severe 87/64/31 (USA 13/23/14), water 70/32/36 (USA 15/11/16). Disabled counts differed (land 90/37/58).

**Limitations.** The 50-case matrix called the effect directly. It does not show that the engine rechecks the click trigger at execution: the drained click may have been stopped by a refreshed view [INFERENCE]. The fixture's `is_ai` log field was not a reliable actor marker. Human status rests on the monthly cadence and the working player clicks. No AI path exists to test. The Disabled run had no reload. Catastrophic and dead-zone tiers were forced, not reached naturally. No FT1 close was checked because no production script changed. Scratch profiles, logs, saves and helpers were removed; the real profile and `~/b16` are unchanged.

### Proposed environment semantics

| Family | Proposal |
|---|---|
| Land and water campaigns (10 tiers) | Elective. In the payer scope set `cwic_elective_cost` to the tier's legacy debit, call `cwic_try_elective_spend` once and read `cwic_elective_paid` immediately. If paid: charge the tier PP and set the counter to 12. If not: no PP, no counter, nothing else. The GUI gate, prices and text stay as they are. |
| Exact and short funds | Full: exact and below are refused, as the GUI already does; only a strict surplus pays, without a loan. Disabled: above the price authorizes without posting, PP and counter as today; at or below refuses. |
| Human and AI | Human only, unchanged. No new AI path. |
| Religion duplicate (8 branches) | Unreachable; no migration. |

**Decisions needing approval:**

1. **Effect-level recheck.** Recommended: the effect also rechecks the click conditions it relies on: no running campaign and PP strictly above the price. Then a stale or future caller cannot run a free or doubled campaign. Alternative: payment recheck only, trusting the GUI for PP and cooldown.
2. **Payer.** Recommended: keep `var:owner`, which runtime showed is the clicking owner, and keep the land disturbed `add_to_variable` as is. Alternative: switch to `ROOT` and `set_variable` for consistency (behaviour-neutral under the GUI gate).
3. **Disabled lockout.** Today Disabled charges PP and freezes the counter at 12 forever with no recovery. Recommended: leave as is and report it under the Q7 rule retirement. Alternatives: hide both buttons in Disabled, or refuse there.
4. **Religion duplicate.** Recommended: delete `religion_prosyletization_cost` in the migration commit as code the migration makes obsolete. Alternative: leave it untouched.
5. **Live religion debit** (`CWIC_Religion_GUI.txt:380`, inclusive gate, legacy borrowing at exact funds): keep it out of this migration and classify it with ordinary spending.

Owner files: `common/scripted_effects/CWIC_Enviroment.txt` (both effects, inline per tier, no new helper; `cwic_try_elective_spend` already exists in `IC_Economic_Scripted_Effects.txt`). No GUI, trigger or localisation change unless decision 3 hides the buttons.

### Acceptance plan for the implementation commit

- Add `--compare` to `environment_finance_census.py` against `62e6a99a4f`. Each of the ten branches must set `cwic_elective_cost` to the oracle debit in the payer scope and call `cwic_try_elective_spend` once. Its PP and counter must apply only under `cwic_elective_paid = 1`. No `cwic_change_money` may remain in the two effects. Tier limits, prices, PP, counter values, GUI gates, button text, the countdown and its rule gate must stay token-identical. The religion duplicate must be removed or unchanged per decision 4. Mutation tests must reject free, repriced, legacy and PP-before-payment versions.
- `script_guard` and `script_validate` on the changed file; `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`.
- Runtime fixture (`environment_finance_runtime.py build|check`, Steam sandbox, Full and Disabled, fresh and binary reload): the same 50-case matrix. Full: only + .00001 pays, leaving .00001, with PP and counter 12. Every other case leaves cash, debt, rows, the five debt arrays, FX, PP and counter unchanged and clears `cwic_elective_cost`. Disabled: never posts; above authorizes. With decision 1, add a running-campaign case and a PP = price case at + .00001 cash; neither may post. The reload repeats the post matrix without the fresh one, and a campaign started before the save keeps counting monthly as player.
- Human: on a reload, refresh the view at exact and + .00001 and click both; drain after a refresh and click; click twice at + .00001. Expect exactly one charge and no debt change. Check the next CWIC_FT1 June close with `check_snapshots.py`.

**Approved 2026-12-16 as recommended:** 1 recheck in the effect, 2 keep `var:owner` and the disturbed `add_to_variable`, 3 leave Disabled as is, 4 delete the religion duplicate, 5 live religion debit out of scope.

### Environment implementation and runtime evidence (2026-12-16)

Implemented as approved in `common/scripted_effects/CWIC_Enviroment.txt` only. `environment_finance_census.py --compare` passes: both effects equal the approved form generated from the oracle rows, every other definition is token-identical, the religion duplicate is gone, no `cwic_change_money` remains in the file, and the State view gates, countdown and campaign text are unchanged. `script_guard`: clean. `script_validate`: no findings, partial (helper scopes are set by callers). 56 economy tests pass.

**Sandbox.** Same isolation and gates as the classification runs (mountinfo and inode verified each launch, `~/.steam` read-only, `/dev/shm`, nested Sway/Xwayland, 1280×720, binary saves, `Active DLC: Gotterdammerung` in every run, BOM-free Disabled rules copy, mode logged). Fixture `environment_finance_runtime.py build DIR [--disabled]`: on day 1 and day 5 the production effect runs on state 360 for every tier at price − .00001, exact, + .00001, 0 and −1 with 500 PP, plus + .00001 with a running campaign and with PP equal to the tier PP. Each case logs cash, debt, payments, FX, five debt-array counts and entries, PP, `cwic_elective_cost` and the counter. State 1742 runs a campaign through the 25 May checkpoint save.

| Run | Result |
|---|---|
| Full fresh + binary reload | `check --mode enabled`: 210 cases OK (fresh and post matrices, then post only on reload). Only + .00001 paid, leaving .00001, −PP and counter 12. Every other case, including running and PP = price, left the ledger, arrays, PP and counter unchanged; debt never moved. Payment attempts cleared `cwic_elective_cost`; the two precheck refusals never reached payment and left the fixture's sentinel cost untouched. |
| Disabled fresh + binary reload | `check --mode disabled`: 210 cases OK. No posting; + .00001 charged PP and set the counter. The campaign counter stayed 12. |
| Countdown | Fresh hands-off USA (AI): 12 → 11 (1 Jun) → 10 (1 Jul) → 9 (1 Sep). Reload as player: monthly 11 → 7 by 1 October. |
| Human (an earlier Full reload of the same fixture without the FT1 flag, paused) | Console prepared the selected state at degraded (30 PP, .7). Exact after a view refresh: click did nothing. Refreshed at .70001, drained to .5, click: nothing. Refreshed at .70001, clicked twice: one charge to .00001, PP 500 → 470, counter 12, debt unchanged. |
| June close | `check_snapshots.py --country USA --period 1949-06 --monthly-gdp 545.13219` on the Full fresh and reload logs: one full close each, 0 failed identities, residuals 0; six resource ratios missing in the first close as before. |

`error.log` had no entry for the changed file. The forced catastrophic and dead-zone tiers are not reachable at the 1949 start. Scratch profiles, logs, saves and helpers were removed; the real profile and `~/b16` are unchanged.

## Phase 2B religion campaign

[Classification and counts](economy_finance_trade_inventory.md#phase-2b-religion-campaign). Census oracle `af97e64201`; `religion_finance_census.py` and `test_religion_finance.py` reproduce it. No production script changed.

### Execution paths

| Path | Order today | Consequence |
|---|---|---|
| State view click (`G/State_Category.txt:54–84`) | Enabled trigger (ownership or ROOT's sphere, `temp_3`, ISR; no PP or cash). Click runs `religion_proselytization_cost` in the selected state, stores the price on ROOT, builds ROOT's option list, stores the state and opens the window. Does not touch the selection. | Price and target fixed at open. |
| Confirm (`G/State_Category.txt:19–31`) | Inclusive PP and cash gate on the stored price, selection > 0, no running campaign. Finalize: mission +12, PP, legacy debit; then selection 0, state 0, window closed. | Exact funds pass; finalize itself has no gate, so any other caller borrows. |
| Exit (`:33`) | Closes the window only. | Selection survives into the next window. |
| Countdown (`E/pop_effects.txt:96` via `monthly_education_pulse`) | Owner's state pass: −1 and conversion per pass; Full only. | Foreign campaigns tick on the owner's cadence. Disabled never ticks. |

### Runtime evidence (2026-12-16)

Steam-connected sandbox with the documented isolation: bubblewrap with read-only root, private `/dev`, `/proc`, HOME, cache and runtime; scratch profile bound over the real profile, mountinfo entry and inode checked before input or evidence; `~/.steam` read-only in the scratch HOME; `/dev/shm`; nested headless Sway/Xwayland (gles2 on `renderD129`, game on `renderD128` and NVIDIA nodes); 1280×720 in both settings files; binary saves; `steam_appid.txt` present, `Active DLC: Gotterdammerung` in every run, no unsandboxed `hoi4`. Disabled swapped only the option bodies in a BOM-free overlay copy of `00_game_rules.txt`; the probe logged its mode. A disposable overlay ran on USA's first day (23 May 1949): it priced state 360 at eight HDI values for rural, city, megalopolis and wasteland; then, with ROOT = USA, stored price 1.25 D and 20 PP and target state 360, it evaluated a replica of the confirm gate and called the production `finalize_religion_campaign_effect` at cash price − .00001, exact, + .00001, 0 and −1 (500 PP), and at + .00001 with PP 20 and 19. The 25 May checkpoint was reloaded with a complete `continue_game.json` and `-continuelastsave`; day 5 repeated the matrix.

| Run | Observed |
|---|---|
| Price | All 32 sampled cells equal the census (e.g. city at HDI .5: 34 PP, 1.8 D; megalopolis at .98: 168.75 PP, 9 D; wasteland = rural). |
| Full, fresh and binary reload | Gate replica true at exact cash and at PP = price; false below, at 0 and −1, and at PP 19. Finalize ignores it: every case charged 20 PP (19 → −1) and set the mission to 12. Above left .00001; exact left 0 with no debt change; below set cash 0 and added .00001 debt and one debt row; 0 added a 1.25 row; −1 reset cash to 0 and added 2.25. The reload repeated the post matrix only, with identical results. |
| Disabled, fresh and binary reload | Cash, debt and rows unchanged in every case; PP charged; mission 12. State 360's mission stayed 12 through 2 August. |
| Countdown (Full) | Hands-off USA: 12 (23 May) → 11 (1 Jun) → 10 (1 Jul). Reload as player: 11 → 10 → 9 (1 Aug). |
| Human, Full reload, paused | USA has `policy_religion_temp_3` and 26 countries list `Sphere_Leader = USA` (including USA itself; the probe made CAN a member). Canadian state (HDI .64, rural): outreach tooltip 25 PP, 1.00B; the click opened the window with price 25/1 stored and a stale selection 1 left by the probe. The confirm tooltip read "Launch Catholic Campaign" although nothing had been picked. A USA state (tooltip 30 PP, 1.20B) did nothing on click. |
| Confirm gate refresh | With the window open, console cash .5 (below 1): confirm click posted nothing and the window stayed open. The player_context gate updated without any `dirty` change. |
| Stale price, exact funds, foreign payer | After opening, the state's HDI was raised to .95 (new price 40 PP, 1.75) and USA cash set to exactly 1. Confirm paid the stored 1 D and 25 PP: USA cash 0, debt unchanged; Canada's cash, debt and PP unchanged; the Canadian state got Catholic mission 12; selection, state and window reset. |
| Selection across windows | `temp_3` removed and the view refreshed: a USA state opened at 30/1.2; Protestant picked (selection 2); exit closed the window with selection 2. A second USA state opened at 25/1; confirm without a pick charged 1 D and 25 PP and started a Protestant campaign there. |

**Limitations.** The cash matrix called finalize directly and the gate was a replica; the GUI clicks were single cases, not a matrix. Disabled had no human session. Foreign payment was observed for one sphere member made by the probe. The stale-price case was forced by console, not by a monthly HDI update with the window open. Countdown timing after the July AI throttle was not rerun. No FT1 close was checked (no production change). `error.log` had no entry for the probe or the religion files. Scratch profiles, logs, saves and helpers were removed; the real profile and `~/b16` are unchanged.

### Proposed religion semantics

| Item | Proposal |
|---|---|
| Campaign purchase (finalize) | Elective, human only. At confirm, recheck in order: a valid selection (in `current_missionary_options`), the target still allowed (the shared entry trigger) and not running; recompute the price in the target state; if PP or D differs from the stored price, store the new price and stop (no charge; the window shows the new price). Then require PP strictly above the price, set `cwic_elective_cost` to the D price in ROOT, call `cwic_try_elective_spend` once and read `cwic_elective_paid`. Paid: PP, mission +12, `sd_view_dirty`, then reset selection, state and window as today. Unpaid: nothing changes and the window stays open. |
| Confirm gate | Strict `currentMoney > pros_cost_money` and `has_political_power > pros_cost_pp`, plus the shared entry trigger on the stored state. It refreshes live (observed). |
| Exact and short funds | Full: exact and below are unavailable and, if reached, refused without posting or loan. Disabled: above the price authorizes without posting, PP and mission as today; at or below refuses. |
| Selection | Clear `current_missionary_options_selected` on every entry click and on exit, so each window starts at "Make a Selection". |
| Foreign sphere states | Keep ROOT (the player) as payer; the owner pays nothing. |
| Price, entries, ideas, tooltips, missions, countdown | Unchanged. The stale "deducted immediately upon activation" wording stays unless you want a text fix. |
| Sunni missionaries grant | Unchanged (preserve grants). |
| AI | No path today; none added. |

Owner files: `common/scripted_effects/CWIC_Religion_GUI.txt` (finalize only, inline, no new effect), `common/scripted_guis/State_Category.txt` (confirm gate, selection resets, three enabled triggers pointing at the shared trigger) and `common/scripted_triggers/CWIC_state_campaign_triggers.txt` (one state-scope trigger holding today's enabled body token-identically; no such helper exists in `common/`). No localisation change unless decision 6 asks for one.

**Decisions needing approval:**

1. **Price at confirm.** Recommended: recompute; if it changed, refresh the stored price and refuse that click. Alternatives: pay the stored price (today; observed stale), or pay the recomputed price if affordable (the shown price can differ from the charge).
2. **Exact funds and PP.** Recommended: strict cash (contract) and strict PP, as for environment and DDR. Alternative: strict cash, inclusive PP (PP may reach 0, as today).
3. **Eligibility at confirm.** Recommended: move the identical enabled body into one shared trigger and recheck it in the confirm gate and effect, so ownership, sphere or idea changes while the window is open refuse the purchase. Alternative: trust the click-time check.
4. **Stale selection.** Recommended: clear it on entry click and exit and reject a selection not in the current list. Alternative: keep today's carry-over (a confirm without a pick applies the last choice).
5. **Disabled lockout.** Recommended: leave as is (PP charged, counter frozen, state locked) and report under Q7 rule retirement, as decided for environment. Alternatives: hide the buttons or refuse in Disabled.
6. **Text.** Recommended: no change. Alternative: replace "Costs are deducted immediately upon activation" in the three button tooltips with "Costs are paid when you confirm the campaign."

### Acceptance plan for the implementation commit

- Add `--compare` to `religion_finance_census.py` against `af97e64201`. `invariants()` (price grid, button visibility, tooltips, positions, option builders, mission map, pulse gate) must be token-identical; the three enabled triggers must call the one shared trigger whose body equals the oracle body. Finalize: no `cwic_change_money`; one `cwic_try_elective_spend` with `cwic_elective_cost = ROOT.pros_cost_money`, after the selection, eligibility, running, price-equality and PP checks and before any PP, mission or `sd_view_dirty` write. Confirm gate strict; selection cleared in all three clicks and exit. `Religious_Decisions.txt` unchanged. Mutation tests reject free, legacy, PP-first, mission-first, inclusive, stored-price-paid and no-reset versions.
- `script_guard` and `script_validate` on the changed files; `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`.
- Runtime fixture `religion_finance_runtime.py build DIR [--disabled]` and `check --mode enabled|disabled FRESH.log RELOAD.log`, Steam sandbox, fresh and binary reload. On day 1 and day 5, for state 360 at three price cells (rural .5 D, city 1.8, megalopolis 9): cash price − .00001, exact, + .00001, 0, −1 at 500 PP; + .00001 with PP = price; a running campaign; a selection outside the list; a stored price differing from the recomputed one (refuse, stored price refreshed); a lost entry (owner changed). Log cash, debt, payments, FX, five debt arrays, PP, `cwic_elective_cost`, mission and stored price. Full: only + .00001 pays, leaving .00001, PP and mission 12; all others unchanged. Disabled: never posts; + .00001 authorizes. A sphere case charges ROOT and leaves the owner unchanged. A campaign started before the save keeps counting after reload as player.
- Human (Full reload, paused): own and sphere states; exact and + .00001; drain while open; double click; exit and reopen shows no selection; HDI change while open refuses once and shows the new price; `temp_3` own state stays disabled. Check the next CWIC_FT1 June close with `check_snapshots.py`.

**Approved 2026-12-17 as recommended:** 1 recompute and refuse on change, 2 strict cash and PP, 3 recheck eligibility, 4 clear the selection, 5 leave Disabled, 6 no text change.

### Religion implementation and runtime evidence (2026-12-17)

Implemented as approved in `common/scripted_effects/CWIC_Religion_GUI.txt` (finalize, inline), `common/scripted_guis/State_Category.txt` (gate, resets, enabled triggers) and `common/scripted_triggers/CWIC_state_campaign_triggers.txt` (`religion_campaign_target_allowed`). `religion_finance_census.py --compare` passes: finalize equals the approved form generated from the oracle mission chain and PP payment, every other definition is token-identical, no `cwic_change_money` remains in the file, State_Category.txt equals the oracle with only the approved substitutions, the shared trigger equals the oracle enabled body, and the drift, pulse, decisions, scripted localisation, English text and GUI layout are unchanged. Mutation tests reject free, legacy, stored-price-paid, unrecomputed, inclusive PP or cash, unrechecked, stale-selection, mission-first, kept-selection, reset-when-unpaid and changed-trigger versions. `script_guard`: clean. `script_validate`: partial, no findings beyond the existing `temp.` prefix warnings in the price and PP lines (those reads work at runtime). 65 economy tests pass.

**Sandbox.** Same isolation and gates as the classification runs (mountinfo and inode verified at every launch, `~/.steam` read-only, `/dev/shm`, nested Sway/Xwayland, 1280×720, binary saves, `Active DLC: Gotterdammerung` in all four runs, BOM-free Disabled rules copy, mode logged). Fixture `religion_finance_runtime.py build DIR [--disabled]`: USA without `temp_3`, CAN in USA's sphere. On day 1 and day 5, for state 360 as rural (HDI .2: 10 PP, .5 D), city (.5: 34, 1.8) and megalopolis (.98: 168.75, 9): the production price effect stores the price, then finalize runs at cash price − .00001, exact, + .00001, 0 and −1 (500 PP), and at + .00001 with PP = price, a running campaign, selection 21 (not in the list), a stored D .1 below the recomputed one, and `temp_3` re-added (entry lost). Kamloops (CAN) is priced rural and confirmed at + .00001. Each case logs USA cash, debt, payments, FX, five debt-array counts and entries, PP, `cwic_elective_cost` (sentinel 5), stored price, selection, window, mission and Canada's cash, debt and PP. State 1742 starts a campaign before the 25 May checkpoint save.

| Run | Result |
|---|---|
| Full fresh + binary reload | `check --mode enabled`: 93 cases OK. Only + .00001 and the sphere case paid, leaving .00001, −PP, mission 12, selection and window reset; the sphere case left Canada unchanged. Boundary refusals cleared the cost and changed nothing else; the five precheck refusals kept the sentinel; the stale case refreshed the stored price to the recomputed one. Debt and arrays never moved. |
| Disabled fresh + binary reload | `check --mode disabled`: 93 cases OK. No posting; paid cases charged PP and set mission 12. State 1742 stayed at 12. |
| Countdown | Full fresh hands-off USA: 12 → 11 (1 Jun) → 10 (1 Jul). Reload as player: 11 → 10 → 9 (1 Aug). |
| Human (Full reload, paused, Canadian state, 25 PP, 1 D) | Opening cleared the selection; confirm without a pick did nothing. Pick then Exit cleared it; reopening showed none. Exact cash 1: nothing. 1.00001 then drained to .5: nothing. Cash 100, HDI raised to .95: the first click charged nothing and the confirm tooltip changed to 40 PP, 1.75B; the next click paid 1.75 and 40 PP, and an immediate second click did nothing (one charge, Catholic 12, Canada unchanged, debt unchanged). With `temp_3` re-added, a USA state's button did not open the window. |
| June close | `check_snapshots.py --country USA --period 1949-06 --monthly-gdp 545.13219` on the Full fresh and reload logs: one full close each, 0 failed identities, residuals 0; six resource ratios missing in the first close as before. |

`error.log` had no entry for the changed files or the fixture. The stale price was forced by console, not a monthly HDI update. Scratch profiles, logs, saves and helpers were removed; the real profile and `~/b16` are unchanged.

## Phase 2B ordinary spending: batch 1 space

[Census, classes and batches](economy_finance_trade_inventory.md#phase-2b-ordinary-spending-focuses-events-decisions). Oracle `64710ea523`; `ordinary_finance_census.py` and `test_ordinary_finance.py` reproduce the census (908 posting sites, 586 literal calls reconciled to queues). Only batch 1 is classified in detail here. No production script changed.

### Execution paths

| Path | Order today | Consequence |
|---|---|---|
| Launch click or AI (`D/space_race_decisions.txt:10/40/70`) | `custom_cost_trigger` (Disabled OR strict `currentMoney > cwic_space_cost_X`), then `complete_effect`: temp `cwic_space_launch_cost`, price tooltip, `cwic_space_pay_launch` (hidden legacy debit), `cwic_space_update_launch_bonuses`, a 180-day modifier (270 with the orbital lab). Cooldown 365 days. | The gate and the debit run in the same tick on the same variable, so the legacy shortfall branch is not reached from the decision. Disabled: rewards free. |
| Joint invitation (`cwic_space_special_projects.txt:245`) | `sp_crew_orbital_capsule` output sends `cwic_space_joint.1` with `days = 30` to every other country in the owner's faction. Debug `cwic_dbg_space_joint_invite` sends it to the owner itself. | Many AI recipients (NATO or the Soviet bloc) per superpower. |
| Joint option a | Price tooltip (500M), hidden legacy debit .5 D, tech bonus, mutual opinion, unused flag, FROM +1 space breakthrough point. No trigger, no cash check. ai_chance 3 (0 in a budget deficit). | Short or negative cash borrows the shortfall. |
| Joint option b | Nothing. ai_chance 1. | Free decline. |
| Joint timeout | `EVENT_TIMEOUT_DEFAULT = 13` (game defines); the first option applies. | A human who ignores the event pays .5 D, borrowing if short. |

### Runtime evidence (2026-12-17)

Steam-connected sandbox with the documented isolation: bubblewrap with read-only root, private `/dev` and `/proc`, scratch HOME, cache and runtime; scratch profile bound over the real profile path, mountinfo entry and inode verified for every launch before evidence; `~/.steam` read-only in the scratch HOME; `/dev/shm`; nested headless Sway/Xwayland (gles2 on `renderD129`, game on `renderD128` and NVIDIA nodes); `steam_appid.txt` present, `Active DLC: Gotterdammerung` logged, no unsandboxed `hoi4`; 1949 bookmark, Full rules (mode logged), 1280×720 in both settings files, binary saves (`HOI4bin`). A disposable overlay on USA's first day set the launch flags and prices (2/5/3) for USA and SOV, pinned SOV at 2.00001 D until its satellite launch and USA at exactly 2 D daily, and sent `cwic_space_joint.1` from USA to 16 AI countries at prepared cash. It logged cash, debt, debt rows, `display_balance`, `cwic_can_afford_upkeep`, launch modifiers and the guest-crew flag daily. Earlier attempts (overlay path shadowed by the private `/tmp`, a text save, a 3840×2160 window) were discarded and rerun.

| Case | Observed |
|---|---|
| AI launches | SOV (2.00001 D, balance +96.6) launched a satellite on day 2: cash .00001, no debt change. USA at exactly 2 D took nothing for eight days; after the 1 June close raised its cash it launched a satellite. SOV launched crewed and probe launches on 1–2 June as soon as cash exceeded the price. No launch changed debt. |
| AI joint invitation | `cwic_can_afford_upkeep` was false for POR, TUR, GRE and SAF; all four declined. Of the other twelve, eight joined on day 2: ENG, FRA, CAN, ITA, HOL at .2 D (cash 0, debt +.3, one new debt row each), NOR at exactly .5 (cash 0, no debt change), AST at .50001 (cash .00001), LUX at −1 (cash 0, debt +1.5, one row). BEL, DEN, NZL and ICE declined (the 3:1 weight). The AI weight ignores cash. |
| Human timeout (binary reload as USA, Full) | The reload loaded paused; the intro was closed and the game unpaused with XTest. The overlay set USA cash .2 D, pinned it daily and sent `cwic_space_joint.1` from SOV on 25 May. Nobody clicked. On 8 June (13 days) option a applied: guest flag set, cash .2 → 0, debt 6808.138 → 6808.438, debt rows 2 → 3. |

**Limitations.** Disabled was not run (the rule only swaps in the inactive tooltip; launches and the joint mission are then free, by source). Launch decisions were not clicked by a human; the human preview text and the live refresh of `custom_cost_trigger` were not observed. Option `trigger` refresh was not tested because no option has one. Reusable-launch halving and its ordering against the base projects were not exercised. The AI joint result is one random draw per country under the bookmark seed. Each reload logged the usual 14 save-parser errors; `error.log` had no entry for the space files or the overlay. Scratch profiles, logs, saves, the overlay and helpers were removed; the real profile and `~/b16` are unchanged. Steam was started for the run and stopped afterwards.

### Proposed batch 1 semantics

| Item | Proposal |
|---|---|
| Launch purchase | Elective, human and AI. `cwic_space_pay_launch` (only these three callers) becomes: set `cwic_elective_cost = cwic_space_launch_cost`, call `cwic_try_elective_spend`. Each `complete_effect` keeps its price tooltip, shows the bonus and modifier through `effect_tooltip` and applies them in a hidden block only when `cwic_elective_paid = 1`. |
| Launch gate | `custom_cost_trigger` = strict `currentMoney > cwic_space_cost_X` without the Disabled bypass, so preview and execution test the same thing (Disabled seeds 1,000,000 D). Prices, visibility, cooldown, cost text, AI weights unchanged. |
| Launch exact and short funds | Unavailable in the decision list; if reached, refused without posting or loan, no bonus (the engine still starts the 365-day cooldown; unreachable from a click because the gate and the charge run in the same tick). |
| Joint option a | Elective with the decline as unpaid outcome. Keep the 500M tooltip; add one line "If we cannot pay when we answer, we stay out of the programme."; set `cwic_elective_cost = 0.5`, call `cwic_try_elective_spend`; only when paid apply the tech bonus, opinions, flag and the inviter's breakthrough point. Unpaid: nothing (option b's outcome), no loan. |
| Joint AI | Add `ai_chance` factor 0 for `NOT currentMoney > 0.5` so an unfunded AI picks the decline itself. Keep the budget-deficit factor. |
| Joint timeout | Keep option a first: an unattended human joins only if funded when the event times out, otherwise nothing happens. |
| Disabled | Authorizes above the price without posting (as every migrated family); rewards as today. |
| Out of batch | N1 test stand, CX options, debug decisions (`cwic_dbg_space_money` grant), the unused `cwic_space_guest_crew` flag. |

Owner files: `common/decisions/space_race_decisions.txt`, `common/scripted_effects/CWIC_space_race_effects.txt` (`cwic_space_pay_launch` body only), `events/CWIC_space_joint_events.txt` and one new key in `localisation/english/CWIC_space_race_l_english.yml`. No new helper; `cwic_can_afford_elective` and `cwic_try_elective_spend` are the existing API.

**Decisions needing approval:**

1. **Launch gate parity.** Recommended: drop `cwic_economy_disabled = yes` from the three cost triggers (strict cash in both modes). Alternative: keep the bypass and let Disabled refuse at execution below the price.
2. **Launch helper.** Recommended: keep `cwic_space_pay_launch` as the elective charge (same name, new body), rewards gated in the decisions. Alternative: inline the two lines in each decision and delete the helper.
3. **Joint unpaid outcome.** Recommended: keep option a visible and resolve an unfunded answer as the decline. Alternative: also add an option `trigger` hiding option a at or below .5 D (refresh while the event is open is untested; the click recheck stays).
4. **Joint AI weight.** Recommended: weight 0 at or below .5 D. Alternative: leave the 3:1 weight (unfunded AI joins resolve as declines).
5. **Timeout default.** Recommended: keep option a first (funded unattended join). Alternative: move the decline first so an unattended event never charges.
6. **Text.** Recommended: add the one unfunded line to option a; no other text change.
7. **Batches.** Recommended order after batch 1: 2 decisions (gated rows first, by file group), 3 event options, 6 decision obligations, 7 GUI effects, then 4 focuses and 5 compulsory events, which need a policy for costs that cannot be refused when they fall due. Grants stay; paired and imposed transfers join the paired-transfer queue.

### Acceptance plan for the implementation commit

- Add `--compare` to `ordinary_finance_census.py` against `64710ea523` for batch 1. `space()` prices, halving, visibility, allowed, cost text, cooldown, AI weights and option b must be token-identical; cost triggers strict without the bypass; each launch `complete_effect` calls the elective helper before any reward and gates every reward on `cwic_elective_paid`; option a calls `cwic_try_elective_spend` with .5 before its rewards; no `cwic_change_money` in the four sites; every other census row unchanged. Mutation tests reject free, legacy, reward-first, inclusive and repriced versions.
- `script_guard` and `script_validate` on the changed files; `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`.
- Runtime fixture, Full and Disabled, fresh and binary reload: for each launch at price −.00001, exact, +.00001, 0 and −1, plus the halved prices; AI take at +.00001 and not at exact; joint option a by human click at the same boundaries, by timeout at .2 (no loan, no rewards) and at .50001 (paid), AI at .2 declines. Log cash, debt, payments, FX, the five debt arrays, `cwic_elective_cost`, modifiers, tech bonus, opinions and the inviter's breakthrough points. Check the next CWIC_FT1 close with `check_snapshots.py`.

**Approved 2026-12-17 as recommended:** 1 drop the Disabled bypass, 2 keep `cwic_space_pay_launch` as the elective charge, 3 an unfunded join resolves as the decline, 4 AI weight 0 at or below .5 D, 5 keep option a first, 6 add the unfunded line, 7 batch order as proposed.

### Batch 1 implementation and runtime evidence (2026-12-17)

Implemented as approved in `common/decisions/space_race_decisions.txt` (three cost triggers strict `currentMoney > cwic_space_cost_X`; each `complete_effect` keeps its price tooltip, previews the bonus and modifier in `effect_tooltip` and applies them in a hidden block only when `cwic_elective_paid = 1` after `cwic_space_pay_launch`), `common/scripted_effects/CWIC_space_race_effects.txt` (`cwic_space_pay_launch` sets `cwic_elective_cost` from `cwic_space_launch_cost` and calls `cwic_try_elective_spend`), `events/CWIC_space_joint_events.txt` (option a: price tooltip, rewards previewed, unfunded line, hidden strict spend of .5 and rewards only when paid; `ai_chance` factor 0 for `NOT currentMoney > 0.5`; option b and the header unchanged) and `localisation/english/CWIC_space_race_l_english.yml` (`cwic_space_unfunded_joint_tt`). CRLF and BOM states preserved. `ordinary_finance_census.py --compare` checks the worktree against `64710ea523`: every other file under `common/` and `events/` identical, prices, halving, visibility, cost text, cooldown and AI weights unchanged, the approved launch and option forms built from the oracle, no `cwic_change_money` in the three files, all ordinary rows outside batch 1 unchanged, and the English file equal to the oracle plus the one line. Literal calls fall from 586 to 584. Mutation tests reject free, legacy, ungated-reward, inclusive, bypass-kept, repriced, reward-first, unweighted and decline-changed versions and changed text. `script_guard` passed on the three script files; `script_validate` passed (decisions partial: helper scopes not fixed by the file).

**Runtime.** Same isolation as the classification run (mountinfo and inode verified at every launch, `~/.steam` read-only, `/dev/shm`, nested Sway/Xwayland, 1280×720 in both settings files, binary saves, `Active DLC: Gotterdammerung` in all four runs, BOM-free Disabled rules copy, mode logged). Fixture `space_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled [--no-clicks] FRESH.log RELOAD.log`. Fresh (hands-off USA): USA and SOV get the launch flags and prices 2/5/3, USA also the reusable halving (1/2.5); cash is pinned in two-day stages before the June close: SOV 2, 2.00001 (satellite), 5, 5.00001 (crewed; no probe flag); USA 0, −1, 1, 1.00001 (halved satellite). The joint invitation goes to ENG .2, FRA .5, ITA .50001, CAN 0, HOL −1. Binary reload as the human USA: SOV gets the probe at 3 then 3.00001; BEL .2, NOR .5, AST .50001, DEN 0, LUX −1 are invited; USA receives the invitation at .2 and at .50001 and leaves both to time out.

| Run | Result |
|---|---|
| Full fresh + binary reload | `check --mode enabled --no-clicks`: 22 cases OK. No AI launch at or below the price (including exact, 0 and −1); each bought at price + .00001 within a day, leaving .00001; debt and rows never moved. Only ITA and AST (.50001) joined, paying .5; every member at or below .5 declined with cash, debt and rows unchanged. USA timeout at .2: no join, cash .2, no new debt or row across the June close; at .50001: joined, cash .00001. |
| Disabled fresh + binary reload | `check --mode disabled --no-clicks`: 22 cases OK. Same purchases and joins at the same boundaries, none posting (cash stays at the pinned price + .00001); refusals unchanged. |
| Human clicks (Full reload) | The Join tooltip showed "Costs 500M", the tech bonus, both opinions, the breakthrough point and "If we cannot pay when we answer, we stay out of the programme." Join at .50001: cash .00001, flag set, debt unchanged. A second invitation fired from the console at .00001: Join closed the event with cash, debt and rows unchanged. |
| June close | `check_snapshots.py --country USA --period 1949-06 --monthly-gdp 545.13219` on the Full fresh and reload logs: one full close each, 0 failed identities, residuals 0; six resource ratios missing in the first close as before. |

**Limitations.** No human launch click (the AI path runs the same decision). The scheduled exact-.5 click invitation was overtaken at speed 5; its outcome was not observed (cash stayed .5 with no flag until the next invitation), and the human exact case was not clicked. The console invitation's FROM was USA itself. Each reload logged the usual 14 save-parser errors; `error.log` had no entry for the space files or the overlay. Scratch profiles, logs, saves, overlays and helpers were removed; the real profile and `~/b16` are unchanged. Steam was started for the runs and stopped afterwards.

## Phase 2B ordinary spending: batch 2a RGO development

[Split and classification](economy_finance_trade_inventory.md#phase-2b-batch-2-elective-decision-purchases). Oracle `64710ea523`. Batch 2 (266 rows) is split into 2a RGO development 74, 2b VIE 50, 2c JAP 39, 2d generic and influence 32 and 2e country decisions 71 (`--rows --batch 2a` etc.). Only 2a is classified in detail; `--rgo` lists the 74 decisions. No production script changed.

### Execution paths

| Path | Order today | Consequence |
|---|---|---|
| Click or AI, 53 ungated (`northamerica` 47, `indevalpha` 6) | `visible`/`available` (ownership, control, tech, infrastructure, prerequisite flags; no cash), PP `cost`, then `complete_effect`: legacy debit of the tier price (`indevalpha` literal 360), duration set, then the engine starts `days_remove = <name>_duration`; `remove_effect` sets the state flag and adds the resource | Short or negative cash borrows the shortfall. 52 have AI base 1, so an AI owner buys whenever the triggers pass. Disabled: free. |
| Click or AI, 21 gated (`eastern_bloc`) | Same, with `available` strict `currentMoney > global.RGOTierX`; `complete_effect` charges the same variable in the same tick and clears `AI_desire_X` | Legacy borrowing unreachable. AI factor 0 unless `AI_desire_X` (never set) or cash > 500 D. |
| `cancel_trigger` (22) | The developed flag set by other script cancels the running decision | `remove_effect` does not run on cancel [INFERENCE: engine behaviour, not observed]; the price is already paid. |
| Timer end | `remove_effect` | The reward; nothing reads payment. |

### Runtime evidence (2026-12-17)

Steam-connected sandbox: Steam started as a supervised service and logged on; bubblewrap with read-only root, private `/dev`, `/proc` and `/tmp`, scratch HOME, cache and runtime under `/var/tmp`; scratch profile bound over the real profile path, mountinfo entry and inode (4474110) verified before evidence; `~/.steam` read-only; `/dev/shm`; nested headless Sway/Xwayland (gles2 on `renderD129`, game on `renderD128` and NVIDIA nodes); `steam_appid.txt` present, `Active DLC: Gotterdammerung` logged, no unsandboxed `hoi4`; 1280×720 in both settings files, `save_as_binary=yes`; 1949 bookmark, Full rules (mode logged), hands-off USA, unbound speed. A disposable overlay added three probe decisions in a new category, AI weight 100, and pinned cash daily from `on_daily_USA` (120 D on days 1–8, 120.00001 from day 9).

| Probe | Observed |
|---|---|
| Tier globals in country scope | `global.RGOTierOne/Two/Three` 120/240/360, `RGOConstructionLength` 365. |
| P2 CZE: `custom_cost_trigger` strict `currentMoney > global.RGOTierOne`, `days_remove = 2` | Not taken in eight days at exactly 120. Taken on 1 June after the monthly close (cash 126.77); removed two days later. |
| P1 POL: `complete_effect` calls `remove_decision` on itself, `fire_only_once`, `days_remove = 2` | Taken at the first tick; the call logged no error but did not cancel it. `remove_effect` ran the next day; never taken again. |
| P3 HUN: proposed charge without a gate: `cwic_elective_cost = global.RGOTierOne`, `cwic_try_elective_spend`, `remove_decision` if unpaid, duration set only if paid | Taken at the first tick at 5 D: unpaid, cost cleared, no posting, cash and debt unchanged. `remove_effect` still ran the same day (duration variable 0), and the decision was never taken again although cash later stayed at 120.00001. |

**Limitations.** One Full fresh run; no Disabled run, binary reload or human click. The real RGO decisions were not exercised; the probes mirrored their shape. When the engine reads a `days_remove` variable relative to `complete_effect` was not settled (P3 read 0 either way). Display of a `custom_cost_text` beside a PP `cost` was not observed (vanilla `AUS.txt` combines `cost = 25` with a custom cost trigger). `error.log` had no entry for the overlay. Scratch profile, overlay, logs, Steam dumps created by the run and helpers were removed; the real profile and `~/b16` are unchanged. Steam was stopped afterwards.

### Proposed batch 2a semantics

| Item | Proposal |
|---|---|
| Purchase | Elective, human and AI. In each `complete_effect` replace the legacy line with `set_temp_variable = { cwic_elective_cost = <price> }` and `cwic_try_elective_spend = yes`, then run the existing body (duration, `clr_country_flag`) only when `cwic_elective_paid = 1`. Price terms unchanged (`global.RGOTierX`; the six SOV decisions keep literal 360). |
| Gate | Strict `currentMoney > <price term>` on all 74, in `custom_cost_trigger` with a `custom_cost_text` per tier (three new keys "£dollarsmall §Y[?global.RGOTierX|0]B§!"). The 21 eastern-bloc `available` cash lines move there. Same check in both modes (Disabled seeds 1,000,000 D). |
| Exact or short funds | Unavailable in the list; the AI does not take it (probe P2). |
| Unpaid (unreachable from a click or AI, since gate and charge run in the same tick) | Consumed without reward or posting: wrap each `remove_effect` in `if = { limit = { check_variable = { <name>_duration > 0 } } ... }`. Only a paid `complete_effect` sets the duration (365/1.03 to 365, 90 or 10); the decision then expires the same day and `fire_only_once` stays consumed (probes P1, P3). A decision cannot withdraw itself. |
| AI | Weights unchanged. The gate removes borrowing; the 52 base-1 decisions still buy whenever cash exceeds the price. |
| Disabled | Authorizes above the price without posting; rewards as today. |
| Text | Fix `tungsten_arizona_I_develop` title to $240. No other text change. |
| Out of scope | Dead repeat logic, unset `AI_desire_*` flags, literal durations, the moot sphere branch, non-ASCII place names, `RGOTierFour`–`Six` (unused here). |

Owner files: the three `common/decisions/rgo_development_*.txt` (eastern bloc is marked generated, but no generator exists in the repo), `common/scripted_effects` unchanged, one English localisation file for the three cost keys and the Arizona title (`wtt_decisions_l_english.yml`). No new helper.

**Decisions needing approval:**

1. **Gate location.** Recommended: `custom_cost_trigger` and a tier cost text, as for space launches. Alternative: strict check in `available` on all 74 (the eastern-bloc form; no new text, the tooltip shows the raw variable comparison).
2. **Unpaid outcome.** Recommended: consumed with no reward, using the duration variable as the paid marker. Alternatives: no reward gate (an unpaid activation would still grant the resource; unreachable in practice), or a per-decision paid flag.
3. **SOV price term.** Recommended: keep literal 360. Alternative: use `global.RGOTierThree` (same value).
4. **Arizona mismatch.** Recommended: title to $240 (keep the charge). Alternative: charge `RGOTierThree` 360.
5. **AI weight.** Recommended: unchanged. Alternative: add an affordability margin factor for the 52 base-1 decisions.
6. **Next sub-batches.** Recommended order 2b VIE, 2c JAP, 2d generic/influence, 2e country decisions, each classified and approved separately.

**Approved as recommended, 2026-12-17 (questions 1-6).**

### Acceptance plan for the batch 2a implementation commit

- Extend `--compare` against `64710ea523`: for each of the 74 decisions every field except `available` cash lines, `custom_cost_trigger`/`custom_cost_text`, `complete_effect` and `remove_effect` is token-identical; `custom_cost_trigger` is strict at the oracle price term; `complete_effect` sets `cwic_elective_cost` to that term and calls `cwic_try_elective_spend` before the paid-only body; `remove_effect` equals the oracle body inside the duration guard; no `cwic_change_money` in the three files; all other census rows and the batch 1 checks unchanged. Mutation tests reject inclusive, below-price, legacy, reward-first and repriced forms.
- `script_guard` and `script_validate` on the changed files; localisation ASCII and single BOM; `python -m unittest discover -s _tools/economy_check -p 'test_*.py'`.
- Runtime fixture, Full and Disabled, fresh and binary reload: one decision per tier and the SOV literal (price −.00001, exact, +.00001, 0, −1) by AI; reward and debt after the timer across reload; a human click at +.00001 and the preview at exact (cost text, PP beside it); the next CWIC_FT1 close.

### Batch 2a implementation and runtime evidence (2026-12-17)

**Change.** The three `rgo_development_*.txt` files were rewritten mechanically (74 decisions, no other field touched; the commented SOV `#check_variable = { currentMoney > 360 }` line was dropped). `wtt_decisions_l_english.yml` gained 12 keys: `cwic_rgo_cost_tier_one/two/three_text` and `cwic_rgo_cost_360_text`, each with `_blocked` (red) and `_tooltip` variants, and the Arizona tungsten title now reads $240. The engine looks up `<custom_cost_text>_blocked` while the cost trigger fails and showed the raw key without it (observed in the first Full reload before the variants existed). The batch 1 space keys (`cwic_space_cost_*_text`) have no `_blocked` variant either, so blocked launches show the raw key [INFERENCE from the same engine behaviour; not observed on a launch]; left unchanged as outside this batch.

**Offline.** `ordinary_finance_census.py --compare` rebuilds the approved form of each decision from the oracle fields and compares the worktree field by field; the localisation file must equal the oracle plus the 12 keys and the Arizona price. Tests reject an inclusive gate, a gate below the price, a removed gate, the legacy charge, a repriced or tier-substituted SOV charge, an unguarded paid body or reward and an AI weight change. 510 literal `cwic_change_money` calls remain (584 − 74). `script_guard` and `script_validate` on the three decision files: clean.

**Runtime.** Steam-connected sandbox as for the batch 2a probes (bubblewrap, read-only root, scratch profile bound over the real profile with mountinfo and inode verified before each launch's evidence, `~/.steam` read-only, `/dev/shm`, nested headless Sway/Xwayland, `steam_appid.txt`, Gotterdammerung active, 1280×720 in both settings files, `save_as_binary=yes`). Disabled swapped only the rule option bodies in a BOM-free overlay copy; each run logged its mode. Fixture: `python _tools/economy_check/rgo_finance_runtime.py build DIR [--disabled] [--human-speed]` (removed 2026-12-31) and `check --mode enabled|disabled FRESH.log RELOAD.log`. Cases on real decisions: POL tier one (120), CZE tier two (240), HUN tier three (360), SOV literal 360 and USA (any North American decision); the overlay grants the needed technologies and +3 state infrastructure, sets the eastern AI desire flags and shortens `global.RGOConstructionLength` to 6.

| Run | Observed |
|---|---|
| Full fresh (AI) | No purchase at price − .00001 or the exact price (two days each), 0 or −1; all five bought within one day at price + .00001, leaving exactly .00001 D, debt and debt rows unchanged. The June CWIC_FT1 close ran (USA `cwic_gdp_monthly` 545.1). |
| Full binary reload (human USA) | `HOI4bin` checkpoint (4 June), loaded paused as USA. Rewards arrived after the reload (USA's 10-day survey on 7 June; POL/CZE/HUN by the first reload log) with no debt change. At exactly 360 D the RGO rows showed the blocked cost; after the 360.00001 pin, a click on Coeur d'Alene (state 387 infrastructure raised from the console) took it: cash .00001, debt unchanged, 6-day timer. The preview listed the Finance helper line "We will spend 360.000B". |
| Disabled fresh (AI) | Same stage results; purchases left cash at price + .00001 (no posting), debt 0. With the 1,000,000 D seed, the first Disabled run's USA AI bought its two available 360 D decisions on the bookmark day; the fixture now zeroes case cash in `on_startup` (logged 0) and the rerun passed. |
| Disabled binary reload (human USA) | At exactly 360 D the cost showed red and a click did nothing; at 360.00001 a click bought Big Bend (unlocked by the AI purchase's reward after the reload), cash unchanged, debt 0; reward on schedule. Preview: "No effect: the Economy Simulation game rule is Disabled" and "It costs 360B to take the decision". |

`error.log` had no entry for the RGO files, the localisation file or the overlay in any run. **Observed engine behaviour:** `days_remove` reads its variable after `complete_effect` (paid purchases ran the 6-day timer). **Limitations.** The Full runs used the fixture before the `on_startup` cash reset (Full USA starts at 73 D, below every price) and before the `_blocked` keys existed. The unpaid guard is unreachable by click or AI and was checked offline only. The AI-desire purchase weights, the dead repeat logic and the non-ASCII place names are unchanged. Scratch profiles, overlays, saves, logs and the two Steam dump files were removed; the real profile and `~/b16` are unchanged; Steam was started for the runs and stopped afterwards.

## Phase 2B ordinary spending: batch 2b VIE

Pre-migration classification, 2026-12-17. [Inventory and execution groups](economy_finance_trade_inventory.md#batch-2b-vie-decision-purchases-50). Oracle `64710ea523`; `--vie` supplements `--rows --batch 2b`. The 48 wrapper calls and 48 near-below gates are different sets.

### Runtime evidence: precision and AI

Two short fresh 1949 Full runs, Steam logged on, Gotterdammerung active. Nested headless Sway/Xwayland :1, 1280×720, binary saves, isolated bubblewrap profile (mount and matching inode 4474871 verified on each launch), private HOME/runtime, read-only Steam and repo. No other game running. Disposable overlay replaced tests and bookmarks, zeroed POL/HUN cash at startup and set the cases on day 1 from `on_daily_USA`. Use 23–31 May only, before June changes balances. Day-six test checkpoints wrote `HOI4bin` saves. No overlay or VIE decision errors found. Services stopped; scratch data and launch dumps removed.

| Probe | Observed |
|---|---|
| CZE, `money_change_temp = -0.499999` then `cwic_change_money` | Temp logged −4.99999 in both runs. With .5 D, cash fell to 0. Second run instrumented debt: 75 → 79.49999, rows 2 → 3. |
| ROM, second run, 10 D | Same charge left 5.00001. Positive `0.499999` logged 4.99999 too. This is not a display-only rounding difference. |
| HUN AI, weight 100, > .24 gate, .245 cash, wrapper −.25 | Both runs on 24 May: cash 0, debt 25 → 25.005, rows 2 → 3. |
| POL AI, no `ai_will_do`, > .49 gate, .495 cash | No purchase in the pre-close window. Not proof of permanent ineligibility. |

These were isolated calls and probe decisions, not VIE campaign clicks. Application to the two identical literal tokens is inferred; no claim about arbitrary precision parsing. No human preview, Disabled, reload or timed reward tested here. The saved checkpoint is not reload evidence. Existing batch 2a evidence covers the inability to withdraw an activation and the engine's blocked-text lookup.

### Batch 2b approval choices

1. **Prices and gates.** Recommend .5 D for industrialization and black-market guns (advertised price), not the effective 4.99999. Keep all 48 wrapper prices including .025. Strict `currentMoney > price` in each existing custom trigger, including Disabled. Exact, short, zero and negative balances block both humans and AI. Keep AI weights and absent weights unchanged.
2. **Payment and PP.** Set positive raw D in temp `cwic_elective_cost`, call `cwic_try_elective_spend` once in ROOT, immediately branch on `cwic_elective_paid = 1`. No direct post or legacy debit. Disabled authorizes above price without posting. Recommend retaining PP thresholds and amounts, moving the three native costs (land reform and both cadres) to paid-only deductions like the other 46 PP charges, so failed revalidation cannot lose PP. Michelin remains PP-free. Alternative: retain native costs and accept engine PP consumption on stale activation. Keep all rewards, penalties, rolls, events, cooldowns, cadre consumption and the separate +.3 agreement grant in original relative order after payment. No netting or wrapper change.
3. **Unpaid lifecycle.** Recommend consumed activation (including one-shot or re-enable), no scripted consequences. For 34 timers set a dedicated paid flag only on success, per decision on ROOT or per decision on FROM for the three targets. Clear it on expiry/cancel; require and consume it before rewards or cleanup. No refund on paid cancellation. Never use shared cooldowns as proof: Phan Rang Fisheries and Baria Port clear but never set the development lock; landlord has cancel cleanup without a timer. Preserve these unrelated quirks and the 7-day war-support reversal only on paid expiry. Guard landlord cancellation separately if retained; do not let an unpaid cancel clear another purchase's lock.
4. **Text.** Recommend matching the existing PP debits with distinct Huu keys, correcting Hinh and Can Tho, supplying all missing `_blocked`/`_tooltip` variants and showing Finance's normal effect line on industrialization. Keep the decision price in both modes. Leave shared debt localisation outside 2b.
5. **Separate follow-up.** Fix the three space `_blocked` variants in a separate approved change, or leave reported?

Owners: `common/decisions/VIE.txt`, `localisation/english/VIE_misc_l_english.yml`; no new helper expected. If VIE-specific logic needs extraction, search `common/` first and use `common/scripted_effects/VIE_Effects.txt` and `common/scripted_triggers/VIE_Triggers.txt`. No new Finance API or compatibility code.

**Approved as recommended, 2026-12-17 (1–5).** Space blocked and hover variants shipped separately in `08961a21c4`. The launch costs still read the live variables, including reusable-launch discounts.

### Acceptance for a later implementation

- Extend `--compare` by rebuilding approved fields from the oracle, matching category and decision identity/order, all noncash gates, PP, AI, timers, state targets, branches, reward order, grant and English variants. Reject inclusive or stale gates, six-place prices, duplicate or direct posts, early effects, leaked flags across targets, unpaid expiry/cancel and lost grants. Expect 508 literals and 356 shared wrapper calls if only these debits move. Keep previous comparisons and economy tests green; validate scripts, BOM, line endings and English character policy.
- Full and Disabled fresh campaigns, mode logged, startup reset, day-one baseline, staged pins before June: negative, zero, price −.00001, exact, +.00001 and changed cash between preview and execution. Exercise real decisions with AI and human clicks; include PP boundaries, price/blocked/hover and helper lines, agreement gross legs, no-PP Michelin, land reform, cadre inventory, black-market roll and reversal, one-shot and overlapping state targets. Force unpaid execution in the isolated fixture. Check cash, debt, arrays, FX, PP, cooldowns, target ownership loss/cancel, repeats, duplicate resolution and delayed events through `HOI4bin` reload and the next CWIC_FT1 close. Fresh campaigns only.

### Batch 2b implementation and runtime evidence

All 50 purchases migrated. Both 500M decisions use `0.5`. Payment precedes PP and the entire paid body, including Huu's unchanged +.3 receipt. No shared helper changed. Dedicated `cwic_paid_<decision>` flags cover 31 country timers and three state targets; expiry and cancellation consume the flag before running the original body. The untimed landlord decision no longer has an orphan cancel effect. The existing development lock quirks remain. **Fresh campaigns only:** previous saves lack the payment flags for running decisions.

`ordinary_finance_census.py --compare` passed against `64710ea523` for batches 1, 2a and 2b, including the entire VIE decision file and approved localisation differences. 83 economy tests passed. 508 literal and 356 wrapper calls remain. Script guard and validation reported 25 existing character scopes, all present in the oracle and character files; validation also left four context-dependent blocks without scope checks. No new command finding. New English lines follow the character policy; unrelated existing non-ASCII text left alone. Preserved CRLF and BOM state.

**Reproduction:** `python _tools/economy_check/vie_finance_runtime.py build DIR [--disabled] [--human-speed]`. Use the 1949 sandbox as above with `-hands_off -start_tag=VIE -start_speed=5` for fresh, no human-speed switch. Keep logs through 2 June. Reload the 31 May binary checkpoint with `-continuelastsave` and the matching human-speed overlay. Dismiss the Indochina and country introductions, ensure enough PP (`pp 200` used on Disabled reload), then inspect Promote Agricultural Mechanization at human tick 4, click again after tick 6 and advance through tick 12. Run `vie_finance_runtime.py check --mode enabled|disabled FRESH.log RELOAD.log`.

Both modes passed, Steam logged on, Gotterdammerung active, private profiles verified on each launch (Full inode 4475037, Disabled 4475045). Both checkpoints had `HOI4bin` headers. The fixture shortens only Michelin's 120-day timer to five days. A development overlay with malformed logging branches was discarded and rebuilt; the final four logs contained no VIE decision, changed localisation or fixture errors.

| Case | Full | Disabled |
|---|---|---|
| AI Michelin, fresh | No buy at −1, 0, .02499 or .025. Bought at .02501, leaving .00001. | Same boundaries; .02501 retained. |
| Michelin on reload | Paid flag active at first tick, cleared by tick 4; development available. | Same. |
| Human agriculture | Red 100M/15 PP and blocked click at .1. At .10001, preview showed 100M from budget, −15 PP and 120 days. Click left .00001. | Same blocked click. Inactive economy line and −15 PP above price. Click left .10001. |
| Six extracted purchase bodies | Exact unpaid; funded PP and cash deltas passed. Huu net +.05. Black market rolled 1; war support .78588 → .76588 → .78588. | Same PP and outcomes; no money movement, including Huu. |

Both runs checked gate boundaries, PP, unpaid effects, debt arrays, reserves, cadre consumption, land reform and duplicate removal. Target probes bound FROM to states 286 and 1758, cancelled the first and expired the second independently for each of the three decisions. These are direct effect tests, not map clicks, actual ownership loss or proof of every random/event branch. The human price preview showed duration but not the guarded expiry reward before purchase. Full June `check_snapshots.py` on fresh and reload separately: one first VIE close each, six unavailable ratios, zero failed identities and zero residuals. No continuous-history claim. Steam and Sway stopped; scratch profiles, overlays, saves, logs and launch dumps removed.

## Phase 2B ordinary spending: batch 2c JAP

Pre-migration classification, 2026-12-17. [Inventory, row table and receipts](economy_finance_trade_inventory.md#batch-2c-jap-decision-purchases-39). Oracle `64710ea523`; `--jap` supplements `--rows --batch 2c`. Three patterns: 11 national projects (literal, hidden, ungated, AI base 1), 9 keiretsu (literal, hidden, strict at the price in `available` on `JAP.currentMoney`, AI base 1) and 19 Income Doubling Plan decisions (wrapper, custom cost trigger; 15 at a tenth or hundredth of the price, 4 at the price; no AI weight). No production script changed.

### Runtime evidence: AI exposure

Static analysis settled prices (integers, no six-place literals), gates, previews, lifecycles and receipts. It could not settle whether the AI takes a decision without `ai_will_do` (2b left this open), which decides whether the 19 wrapper rows have an AI borrowing path. One short fresh Full run tested it.

Setup: Steam started as a supervised service, "Logged On" in `connection_log.txt`; scratch root under `/var/tmp`; bubblewrap with read-only root, private `/dev`, `/proc` and `/tmp`, scratch HOME and runtime, `~/.steam` and Steam read-only, `/dev/shm`, `renderD128` and NVIDIA nodes; scratch profile bound over the real profile path, mountinfo entry and inode (4475510) verified before any evidence; nested headless Sway (gles2 on `renderD129`), Xwayland `:1`; 1280×720 in both settings files, `save_as_binary=yes`, `steam_appid.txt` present, `Active DLC: Gotterdammerung` logged, no other `hoi4`. 1949 bookmark, hands-off USA, unbound speed, mode logged `enabled`, JAP AI. Disposable overlay (tests and bookmarks replaced): JAP cash 0 at startup; on day 1 (23 May) `complete_national_focus` for the nine category and decision focuses and PP 500; daily log of cash, debt, debt rows, PP and every active 2c decision (`has_decision`, IBJ by its idea); cash pinned to 1 D on days 1–5 and 200 D on days 6–10. The JAP decision file was the oracle text.

| Observation | Result |
|---|---|
| Focus completion on day 1 | Cash 0 → 2 D (the `JAP_The_Income_Doubling_Plan_setup` economic grant the offline model predicts), debt 720, three rows. Not a USA puppet: no puppet line logged, airports available. |
| National projects at 1 D | All eleven taken by 27 May: IBJ, Kurobe, Hakodate, Chuo, Okadama and Sendai by day 2, EPC, Tohoku and Haneda by day 3, metro day 4, Sanyo day 5. Debt 720 → 824 → 863 → 867 → 871 and rows 3 → 9 → 12 → 13 → 14: each purchase borrowed its price less the 1 D available, one row per purchase. |
| Income Doubling at 1 D (eight gates pass) and 200 D (all nineteen pass) | None taken through 18 June (26 days); PP 351–481 throughout. |
| June close | Ran on 1 June; debt rows consolidated to 3, debt 867.27. Not analysed further. |

`error.log` had no overlay entry. Limitations: one Full fresh run; no Disabled run, binary reload, human click or preview screenshot; keiretsu not exercised (category needs `JAP_Reverse_Course`); no expiry or development receipt reached (timers ≥ 30 days); the AI conclusion for missing `ai_will_do` rests on this window and the wiki's statement ([Decision modding § AI](https://hoi4.paradoxwikis.com/Decision_modding)), not on every strategy state. A human click on an income-doubling decision between its gate and its price would borrow the shortfall [INFERENCE: wrapper path and the 2b HUN probe; not clicked here]. Game and services stopped; scratch root, logs and the two Steam files created in `/tmp/dumps` removed; the real profile and `~/b16` untouched.

### Proposed batch 2c semantics

| Item | Proposal |
|---|---|
| Purchase | Elective, human and AI, all 39. In `complete_effect` replace the legacy call (and its `custom_effect_tooltip`/`hidden_effect` for the 20 literals) with `set_temp_variable = { cwic_elective_cost = <price> }` and `cwic_try_elective_spend = yes`, then run the existing completion body (IBJ's timed idea; nothing else completes today) only when `cwic_elective_paid = 1`. Prices are the current debits: 5, 10, 25, 30, 50 and 100 D. |
| Gate | Strict `currentMoney > <price>` on ROOT in `custom_cost_trigger` for all 39, both modes. The 15 below-price triggers rise to the price; the 9 keiretsu `available` lines (`JAP.currentMoney`) move there; the 11 national projects gain one. Non-cash `available` lines stay. |
| Exact, short, zero, negative | Blocked for humans (red cost) and AI. No legacy financing remains. |
| Unpaid (stale activation only) | Consumed with no reward and no posting. For the 38 timed decisions set a dedicated `cwic_paid_<decision>` country flag only when paid; `remove_effect` requires and clears it before the original body. IBJ has no timer and only the paid branch adds its idea. Keiretsu: an unpaid activation would also withhold the chain flag, so the next decision in that chain would stay locked for the campaign; unreachable by click or AI because gate and charge run in the same tick. |
| AI | Weights unchanged. National projects and keiretsu (base 1) then buy whenever cash exceeds the price, without borrowing; the runtime showed the national projects are bought within days of eligibility. Income-doubling decisions stay AI-unused. |
| PP | None of the 39 charges PP; nothing to move. |
| Disabled | Authorizes above the price without posting; rewards as today. Development receipts remain inactive, as today. |
| Text | Six new JAP cost keys in `localisation/english/JAP_misc_l_english.yml`, each with `_blocked` (red) and `_tooltip` variants, for 5, 10, 25, 30, 50 and 100 D, used by all 39. Remove `JAP_N_minus_money_tt` from the 20 literal decisions so Finance's own spend line is the single effect preview. Shared `decision_cost_money*` strings unchanged (Indonesia uses `_5`/`_10`; `money30`'s "300" left reported). |
| Grants and content | The development receipts, chain flags, buildings, repeat behaviour, airport names and all other content unchanged, in original order after payment. No netting. |

Owner files: `common/decisions/JAP_decisions.txt` and `localisation/english/JAP_misc_l_english.yml`. No helper or category change; `FRA_scripted_effects.txt` and `JAP_scripted_effects.txt` unchanged. No new Finance API, compatibility code or `$PARAM$`.

**Preview tradeoff.** Guarding `remove_effect` with the paid flag hides the expiry reward from the decision tooltip before purchase (seen on VIE agriculture). Here 38 of 39 decisions keep their whole reward in `remove_effect`, including every keiretsu chain flag and all building rewards, so the player would see only the price and duration.

### Batch 2c approval choices

1. **Prices and gates.** Recommended: keep the debited prices, strict `currentMoney > price` on ROOT in `custom_cost_trigger` for all 39, moving the keiretsu `available` lines and raising the 15 low gates. Alternative: read the 15 low gates as intended prices and cut those debits tenfold (contradicts every shown price and the Finance line).
2. **Cost text.** Recommended: six JAP cost keys with `_blocked`/`_tooltip` variants for every decision, and remove the 20 hidden `JAP_N_minus_money_tt` lines in favour of the Finance spend line. Alternatives: keep the custom effect lines beside the Finance line (shows the price twice), or edit the shared `decision_cost_money*` strings and add the two missing keys (touches Indonesia's 2e preview).
3. **Unpaid lifecycle.** Recommended: consumed activation, dedicated paid flags for the 38 timers, no reward or chain flag when unpaid. Alternative: no `remove_effect` guard (an unreachable unpaid activation would still deliver the reward and flags).
4. **Reward preview.** Recommended: accept the hidden expiry preview for consistency with 2b. Alternative: inside the paid flag guard keep the body, and add a display-only `effect_tooltip` copy of each expiry body to the decision's completion preview (38 duplicated renders, shown as completion effects rather than "after N days").
5. **AI.** Recommended: weights unchanged; gating removes the observed national-project borrowing. Alternative: add an affordability margin to the 20 base-1 decisions so the AI does not spend down to just above the price.
6. **Development receipts.** Recommended: leave unchanged in this batch and record the net gain (about 9 D back per 5 D purchase once the economic index saturates) as a separate grant or balance question. Alternative: scale or cap the economic grant now (changes a grant, outside the elective-spend contract).
7. **Content quirks.** Recommended: leave the eight repeat-on-removal decisions, the undated airports, the STEM key slip (resolved by choice 2) and the infrastructure caps unchanged.
8. **Next.** Recommended: 2d generic and influence, then 2e country decisions, each classified and approved separately.

### Acceptance for a later implementation

- Extend `--compare`: rebuild the approved form of each of the 39 decisions from the oracle (`jap()` keeps the renders) and require every other field, category, decision order and the rest of `JAP_decisions.txt` token-identical. Reject inclusive, below-price, `JAP.`-scoped or `available` cash gates, a legacy or direct post, rewards or chain flags before payment, an unguarded or uncleared `remove_effect`, a lost or moved development call, a changed AI weight, and localisation other than the approved keys. Expect 488 literal `cwic_change_money` and 337 `add_money_with_tooltip_effect` calls. Keep batch 1, 2a and 2b comparisons and all economy tests green; `script_guard`/`script_validate`, BOM, CRLF and the English character policy on changed files.
- Runtime fixture, Full and Disabled, fresh and binary reload, 1949 sandbox as above: AI national project and keiretsu purchases staged at −1, 0, price − .00001, exact and + .00001 before June; a human click on an income-doubling decision at exact and above (cost strings red/yellow and hover, Finance line), including one decision whose old gate was a tenth of the price; paid flag set, consumed on expiry and absent after an unpaid direct call; a shortened timer in the overlay so the expiry reward and development receipt post after reload; keiretsu chain flag on paid expiry only; IBJ idea only when paid; repeat-on-removal retake; debt and rows unchanged; the next CWIC_FT1 close checked separately for fresh and reload.

**Approved as recommended, 2026-12-17 (1–8).**

### Batch 2c implementation and runtime evidence

All 39 purchases migrated in `common/decisions/JAP_decisions.txt`. Each sets `cwic_elective_cost` to its price (5–100 D) and calls `cwic_try_elective_spend` once; the original completion body runs only when `cwic_elective_paid = 1`. All 39 carry a strict `currentMoney > price` custom cost trigger on ROOT: the 15 low triggers were raised, the nine keiretsu `available` cash lines (`JAP.currentMoney`) moved there (four bank `available` blocks became empty and were removed), and the 11 national projects gained one. The 38 timed decisions set `cwic_paid_<decision>` when paid; `remove_effect` requires and clears it before the unchanged body, including the keiretsu chain flags and the development calls. IBJ adds its idea only when paid. The 20 `JAP_N_minus_money_tt` lines and hidden legacy posts are gone; Finance's spend line is the preview. `JAP_misc_l_english.yml` gained `cwic_jap_cost_{5,10,25,30,50,100}_text` with `_blocked` and `_tooltip` variants and one "Paid: <title>" line per payment flag. AI weights, PP (none), repeat behaviour, rewards, development grants and shared `decision_cost_money*` strings unchanged. **Fresh campaigns only:** older saves lack the payment flags of running decisions.

**Offline.** `ordinary_finance_census.py --compare` rebuilds every approved decision from the oracle body and requires the rest of `JAP_decisions.txt` token-identical, the English file equal to the oracle plus the approved lines, and no legacy post in the file; batches 1, 2a and 2b unchanged. Tests reject inclusive, old tenth, `JAP.`-scoped and `available` gates, a removed gate, repricing, legacy or duplicate posts, a reward before payment, unpaid rewards, unguarded or uncleared expiry, a lost development call, a changed AI weight, the old cost key, a kept custom price line and wrong or missing cost strings and flag titles. 488 literal `cwic_change_money` and 337 `add_money_with_tooltip_effect` calls remain. `script_guard` clean and `script_validate` `SCRIPT_CHECKED` on the decision file. The decision file keeps LF without BOM; the English file keeps LF and one BOM.

**Runtime.** `python _tools/economy_check/jap_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled FRESH.log RELOAD.log`. Sandbox as in the [2c probe](#runtime-evidence-ai-exposure): Steam logged on (the user's own Steam session, which was already running; not started or stopped by this run), bubblewrap with the scratch profile bound over the real path and mountinfo/inode verified on each launch (Full 4475673, Disabled 4475681), nested headless Sway on `:1`, 1280×720, `save_as_binary=yes`, Gotterdammerung active. Fresh: 1949, hands-off, unbound speed; the Full fresh ran as USA observer and its reload switched to JAP with the console `tag JAP`; the Disabled fresh used `-start_tag=JAP`. Day 1 completes the ten category and decision focuses and runs direct probes on six real decisions (Kurobe, IBJ, Chiyoda, MHI, Fertilizer, Keihin). The overlay shortens only the five 5 D national-project timers (to 6 days) and Fertilizer's (to 5 days). Checkpoint on day 8 (`HOI4bin`), reload with `-continuelastsave` and the human-speed overlay.

| Case | Full | Disabled |
|---|---|---|
| Gates (six decisions) | Fail at −1, 0, price − .00001 and exact; pass at + .00001. | Same. |
| Stale activation at the exact price | No posting, no payment flag, no idea or chain flag; both expiries change nothing. | Same. |
| Paid at price + 1 | Cash −price, debt and rows unchanged; flag set; first expiry clears it and delivers (chain flags, development +.05/+.1), second changes nothing. Fertilizer expiry posted a +4 D development grant, Keihin's grants too. | Cash unchanged; same flags and outcomes; no development grant posted. |
| AI, five 5 D national projects | No purchase at −1, 0, 4.99999 or exactly 5 D (one day each); one bought at 5.00001, leaving .00001. Debt 720 and three rows throughout. | Same boundaries; purchase left 5.00001; debt 0. |
| Reload timer | Paid flag active on the first reload ticks, consumed at expiry (tick 5). | Same. |
| Human Fertilizer | At exactly 5 D the cost was red and the checkmark did nothing; hover showed "Active for 5 days" and "It costs 5B", no reward line. At 5.00001 hover showed "We will spend 5.000B / 5.000B will come from our budget"; the click left .00001 D, flag set; expiry on tick 12 cleared the flag, agriculture .24 → .29 and posted the +9 D grant. Debt unchanged after the purchase. | Exact red and blocked. Above price the hover read "No effect: the Economy Simulation game rule is Disabled" with the price; the click left 5.00001; same expiry, no grant. |
| June close (Full) | `check_snapshots.py --country JAP --period 1949-06 --bookmark 1949` on fresh and reload separately: one first close each, 0 failed identities, 0 residuals, the usual six missing resource ratios. | Not applicable. |

`error.log` had no entry for the decision file, the English file or the overlay. Each reload logged the engine's "Invalid level" and "Malformed token" messages against the binary checkpoint itself (12 and 2 lines); the reloaded state (flags, timers, cash, debt) matched the fresh run, and no claim is made about their cause. Limitations: direct effect probes stand in for stale UI activations; keiretsu, IBJ, Kurobe and Keihin were not clicked; no Disabled June snapshot; Kurobe's building reward was not measured (payment flag only). Sway stopped, scratch root, overlays, saves, logs and screenshots removed; the real profile, `~/b16` and `/tmp/dumps` untouched.

## Phase 2B ordinary spending: batch 2d MAL and foreign investment

Classification only, 2026-12-17. [All 32 oracle debits and gates](economy_finance_trade_inventory.md#batch-2d-mal-and-foreign-investment-32). `--influence` supplements `--rows --batch 2d`. No production migration. The generic file contains 20 MAL balance purchases, not world decisions. The other 12 are dormant, not paired transfers. No `FROM` cost scope in either family.

### Runtime evidence: country price versus selected location

One 1949 Full hands-off USA start and its day-eight `TEST_FAIL` HOI4bin reload. Existing logged-on Steam left running, app ID checked, Gotterdammerung active both times. Disposable bubblewrap profile under `/var/tmp`, read-only root and Steam, private HOME, runtime, `/tmp`, `/proc` and devices with graphics/shared-memory binds, headless Sway GLES2 and Xwayland :1. Verified sole game PID, mount and matching profile inode before evidence/input each time. Scratch 1280×720 settings, binary saves; first launch rewrote the scratch `pdx_settings.txt` in an unexpected format, corrected to native resolution blocks before reload. Only tests and bookmarks replaced; unbound speed fresh, normal speed `-continuelastsave`. No category unlocked.

- Startup zeroed USA and MAL cash. `on_daily_USA`, 23 May: USA capital selection logged −10737.40624 and base 0. Direct country arithmetic with base 20 and no target yielded 0. Set state 361 multiplier 1.75 and long duration 111, save as global `Investment_State`, store its ID on USA. `current_investment_state_scope` logged −10737.41463 and failed `> 0`. Original price operations produced 35, duration read 111, visible Finance call reduced 100 to 65 D.
- ENG replaced the global target with state 360 (2.25, 222). USA still held 361 but recomputing gave 45 and 222. No second debit attempted. Reload on 31 May retained the same negative location, base_cost 45, multiplier 2.25 and copied duration 222. This proves shared-target interference under direct effects, not an observed UI race. The durations were sentinel values, not natural construction times.
- No MAL completion marker in the fresh log with 500 PP and 100 D pinned on days 1–8. No evidence of active AI spending; no positive-control MAL decision or proof of universal AI inactivity. No investment click, preview, natural mission delivery, Disabled run or affordability sweep. The category and state gate rule out normal access independently of weight.
- `check_snapshots.py --country USA --period 1949-06 --bookmark 1949` separately on fresh and reload: one first close each, zero failed identities or residuals, six missing resource ratios. Reload logged 14 invalid-level/malformed-token lines against the checkpoint; cause unknown. No overlay script errors found. Scratch data and nested compositor removed; game dumps isolated in private `/tmp`.

### Batch 2d approval choices

1. **Scope.** Migrate the 20 MAL purchases; keep the 12 hidden investments unchanged and explicitly accounted as dormant pending a separate content decision. Alternative: harden their payment path too, without enabling them. Do not treat missing cash gates as twelve live AI loans.
2. **Cash and PP.** Keep the table prices and PP. Move MAL cash to `custom_cost_trigger` on ROOT (`currentMoney > price`), require PP > cost − 1. Replace native `cost` with 0 and deduct PP manually once inside the paid body, rechecking PP before payment. Retaining native PP would risk a stale unpaid activation consuming PP.
3. **Unpaid and Disabled.** Same human and AI rules. Exact, insufficient or nonpositive cash fails. At completion set positive raw D in temp `cwic_elective_cost`, call `cwic_try_elective_spend` once and branch immediately on `cwic_elective_paid = 1` (cost cleared). No direct funded post. A stale failure consumes only the engine activation/cooldown: no PP, policy, idea, balance, flag, reward or financing. Disabled requires the same surplus, no money post, normal paid PP and effects. No self-removal or payment flags for immediate MAL bodies.
4. **Rewards and AI.** Preserve cooldowns, absent weights and all paid branches, including the at-cap +50 PP windfalls. Correcting those rewards or enabling AI would be separate balance changes.
5. **Text.** Use distinct MAL price/PP combination keys in `localisation/english/MAL_decisions_l_english.yml`, including `_blocked` and `_tooltip`, .2 D as 200M and others in B. Retain the Finance effect line. No shared cost edits.
6. **Investment contract if hardened.** Keep category hidden, PP zero, weights absent, five-day repeat and mission delivery unchanged. Require a valid ROOT-selected state (not a positive-ID test), selected owner, live eligibility and a free slot. Quote price, target and duration per buyer on selection, derive from that same state, never the global target. Recompute and reject stale/invalid quotes or full slots before paying; clear on reselection. Use investment-specific dynamic text and both variants. Activate exactly one slot only after success; its stored location and duration drive expiry. No reward on the purchase timer, no shared payment flag. Restoring accessibility requires separate approval.
7. **Order.** After the approved 2d disposition, classify 2e (71) separately. No change to mandatory financing, grants or native trade.

### Acceptance for a later implementation

- Owners: `common/decisions/_generic_decisions.txt` and MAL English above. Only if investment work is approved: `common/decisions/IC_Influence.txt`, `common/scripted_guis/influence_scripted_gui.txt`, `localisation/english/MD_influence_l_english.yml`. Keep both category files and the Finance API unchanged.
- Extend `--compare` against `64710ea523` to reconstruct approved decisions, preserve all other tokens, categories, mission bodies, PP rewards, AI, timers and target scopes, and verify exact text variants and unchanged shared strings. Reject swapped states, lost branches and duplicate postings. From 488 literals expect 468 for MAL only or 456 for both, wrappers 337. Run economy tests, script guard/validation reconciled with baseline, BOM, line-ending and English ASCII checks.
- Disposable Full and Disabled fresh 1949 runs and day-eight binary reload: exercise MAL cash −1/0/price ±.00001/exact, PP one short/exact, stale execution, .2 and 3.5 D human previews/clicks, AI observation, policy caps and floors, random slot and timed idea, repeat cooldown. Assert balances, PP, debt rows, effects and persistence. Verify hidden category unchanged. If hardened, use isolated fixture access for two buyers, six tiers, unset/changed target or owner, changed quote, slots 1/10/full, no unpaid mission, five-day expiry distinct from construction, one delivery after reload. Record June snapshots separately and measure off-pulse changes directly. Fresh campaigns only.

### Batch 2d implementation and runtime evidence

Approved MAL only, 2026-12-17. The [oracle table](economy_finance_trade_inventory.md#batch-2d-mal-and-foreign-investment-32) records the original prices, PP and cooldowns. The 20 decisions now use zero native cost, `has_political_power > N-1` plus strict cash surplus in `custom_cost_trigger`, a PP recheck before the elective spend and one paid-only PP deduction before the original effects. Thirteen cost combinations in `MAL_decisions_l_english.yml` have all three variants. The 12 hidden investments remain untouched, including the location/price scope defect; do not enable them without separate approval.

**Offline.** `ordinary_finance_census.py --compare` reconstructs MAL from `64710ea523`, checks the entire generic decision file and exact English additions, and rejects other changes outside approved batches. 468 literals and 337 wrapper calls remain. Script Guard passed. Script validation was partial: 19 unresolved event references (Russia elections, UN, WTT and Canada) and an `ic_pulse_one_flag` localisation warning, all in the byte-identical pre-MAL prefix through line 3862. No MAL finding.

**Engine.** `python _tools/economy_check/mal_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled FRESH.log RELOAD.log`. Two isolated 1949 campaigns, Full and Disabled, Steam logged on, Gotterdammerung active, profile mounts and inodes verified on each launch. Hands-off `-start_tag=MAL`, USA daily counter, startup cash reset, accelerated fresh runs through 1 June, day-eight HOI4bin checkpoint, normal-speed `-continuelastsave` as MAL. Overlay instrumentation logs the real purchases; only tax relief's re-enable time is shortened (365 to 5 days). The direct probes give each owned state five spare slots to measure the rural reward with unlocked slot counts. `power_balance_value` reports magnitude, not the sign of the side.

| Case | Result in both modes unless noted |
|---|---|
| Tax relief, affirmative action, rural grants, education network, school autonomy, local government | At the required PP: cash −1, 0, price − .00001 and exact failed; price + .00001 passed. One PP short with surplus failed. Calling the completion body at exact cash or one PP short changed none of the sampled ledger, policy or balance values. |
| Paid direct probes | Exact PP deducted once. Full left .00001 D, Disabled kept cash. No change to debt, row counts, payments, owners or FX. Balance shifts matched, rural idea present and unlocked slots +1 (62→63 Full, 61→62 Disabled). |
| Policy branches | Education and services 10→11; at 20 all three decisions awarded 50 PP after deduction. Both taxes 5→4, unchanged at 1. Corruption +.005. |
| AI and persistence | No MAL balance activation recorded during the fresh observation. The 31 May reload retained .2 D, debt, ledger counts, balance, policies and rural idea. Daily PP income accrued normally. |
| Human balance window | At .2 and 3.5 D, red costs and no activation on click. At .20001 and 3.50001 D, tax relief and affirmative action deducted 15 and 40 PP once. Full left .00001 D each time; Disabled showed the inactive line and retained cash. Tax levels fell once, corruption rose .005. Tax relief disappeared during cooldown and returned after the shortened interval. |
| June close | `check_snapshots.py --country MAL --period 1949-06 --bookmark 1949` on Full fresh and reload separately: one first close each, zero failed identities or residuals, six missing ratios. No MAL recorder close in Disabled. |

No final fixture, decision-file or MAL English error-log entries. Both reloads logged 14 invalid-level/malformed-token messages against the checkpoint, cause unknown. No claim of exhaustive AI behaviour, actual stale UI activation, natural 365-day expiry or full campaign equivalence. The Full human purchases took place later in June after focus and news popups; the measured before/after pairs exclude intervening daily changes.

## Phase 2B ordinary spending: batch 2e country decisions

[Oracle inventory and row key](economy_finance_trade_inventory.md#batch-2e-country-decisions-71-sites-70-decisions). Classification only. No new Finance API, save bridge or gameplay change.

### Controlled engine evidence, 2026-12-17

Steam-connected, disposable bwrap profile and nested Sway, Full, USA 1949. Scratch copies of cost/activation patterns with simplified access, not a playthrough. On the fresh run both factor-100 AI probes took the PRC wrapper by May 25. Each had 1 D, spent 1.5, ended at zero, added .5 debt (133 to 133.5 and 177 to 177.5) and one debt entry. The log tag substitution was blank; do not assign balances to specific countries. A separate high-weight custom-cost probe fired with exactly 10 against ≥10. No unweighted CHI activation logged through June 1. Absence is not proof of AI impossibility.

Day-8 HOI4bin checkpoint, human-speed reload, May 31 paused clicks. Native `cost = PRC_50s_socialist_transformation_mao_cost` showed **3** PP but reduced 501.61473 to 498.01473 with variable 3.60000. Tooltip also showed both Finance lines and Spend 1.50B. The always-yes activation remained clickable, charged 50 and started 150 days, not an automatic obligation. A native variable 15 charged 15 (448.01473 to 433.01473). With `cost = 150`, custom text and custom cash trigger as on Indonesia_1, completion still saw **433.01473**, and the top bar showed 436 after June close. Do not silently introduce 150 PP. Same override on the other five, FRE and SOV is inferred from structure; FRE independently tests >14. No isolated post-click decimal observation for Indonesia or SOV. No natural unlock, sub-PP boundary, cancellation, stale click, Disabled or full-length expiry claim.

Both USA June snapshot checks passed (one first close each, six incomplete ratios, no failed identities or residuals). A first reload launcher exited before usable evidence; relaunched the same checkpoint, verified profile mount/inode and Gotterdammerung. Fourteen invalid-level/malformed-token diagnostics on reload, cause unresolved. Scratch only; no retained campaign.

### Approval requested before editing gameplay

1. **Scope and prices.** Migrate 70 elective decisions / 71 sites. Use posted D, including Beijing 200 (gate agrees), Indonesia .1/.1/5/.15/5/5 (drop the unrelated 10/10/15 floors), SOV .3. No balancing to stale labels. Keep the 12 dormant 2d investments untouched.
2. **Funds and stale orders.** Strict `currentMoney > price` for player and AI even in Disabled. Below and exact unavailable. Revalidate prerequisites, target and PP before setting positive raw `cwic_elective_cost`; call `cwic_try_elective_spend` once, read `cwic_elective_paid` immediately. Only paid runs PP, rewards, flags, equipment, random draws or news. Disabled authorizes surplus without posting. Unpaid: no money, debt, PP, benefits or obligations; native once/cooldown/timer consumption can remain. No attempt to withdraw from completion.
3. **PP.** Preserve effective charges, not shadowed declarations. Zero native cost, explicit gates and paid-only charges. No new PP on INO or Turkey; preserve FRE >14 eligibility without charging 15 (change misleading label to a requirement). Keep HUK >199 and WGR >200, both spend 200. Preserve district −20 then +15 separately, not net 5. Retain AI hints and absent weights. Alternative requiring explicit approval: actually charge all eight shadowed values.
4. **PRC.** Use ROOT's live PP variable for label, affordability and deduction, including fractional 3.60, never the truncated integer. `PRC_50s_Shared_Focuses.txt:3388,3440` sets mao_cost on mutually exclusive Accelerate (15) or Control (3.60) completion; liu_cost is not used here. Block unset/nonpositive rather than inventing a price. Cash stays .1/1.5. Preserve `re_time1?270` and `re_time2?365`: Classification of regional classes and Relying on middle peasants each add −30/−60 on expiry (`PRC_50s.txt:899–903,964–968`); no other active writes found. Do not assume defaults plus deltas or retune cooldowns.
5. **Timers and targets.** Dedicated per-decision paid proof for delayed rewards on ROOT or targeted state, clear on resolution/cancellation. No refund on INO cancellation. Retain original fixed states, availability, ownership tests and expiry destinations; no new post-payment ownership veto. WGR lock is not proof; only its paid owner unlocks. Keep armor branch order and NSB variants, pay before any delivery. For two KMT CIC reservations and SOV light industry replace unconditional native burdens with equivalent paid-only timed effects, contingent on engine parity tests. If parity fails, hold those three for review rather than penalize unpaid clicks. Accept hidden guarded expiry rewards; summarize them explicitly.
6. **Text and ownership.** Dedicated English normal/blocked/tooltip combinations with actual D and PP requirements, including variable display. Remove duplicate/misleading purchase tips locally; retain narrative and nonmoney tips. Edit only the twelve decision owners in the table, their English owners and existing country modifier/idea owners if needed. Leave shared keys, wrappers, grants, other transfers and Finance untouched.
7. **Acceptance.** Extend `--compare` for ordered category, target, AI, PP, exact posted prices, once/timing, guards and whole paid bodies including DLC branches, side-effect order and independent rewards. Reject free expiry, shared proof, double debit, wrong state, price drift and missing variants. Run all economy checks and script validation against oracle. Disposable Full/Disabled fresh and binary reload: negative/zero/one tick below/exact/one tick above, PP boundaries including 3.60/15, stale funds/targets, AI and paused human clicks, actual INO/SOV decimal deltas, concurrent states, cancellation, duplicate expiry, CIC/consumer-goods parity, lock isolation, armor outcomes and June close. No migration until approved.

**Approved 2026-12-17 as recommended (choices 1–7); implemented below.**

### Batch 2e implementation and runtime evidence

Implemented as recommended, 2026-12-17; summary in the [inventory](economy_finance_trade_inventory.md#batch-2e-country-decisions-71-sites-70-decisions). None of the three parity-contingent rows was held back.

**Offline.** `ordinary_finance_census.py --compare` rebuilds every 2e decision from `64710ea523` (prices, PP gates, available minus cash, target and AI blocks, timers, guarded expiry, paid-body order including WGR branches) and the exact English and modifier additions. `test_ordinary_finance.py` rejects 19 decision mutations (free, repriced, inclusive, double debit, PP before payment, unguarded or shared proof, wrong proof scope, unguarded modifier, dropped revalidation, introduced PP) and 4 text mutations. Full economy suite: 94 tests OK. Script Guard: no new names. Script validation: one new temp-variable scope finding fixed; the rest predate the change.

**Engine.** `python _tools/economy_check/country_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled FRESH.log RELOAD.log`. Full and Disabled 1949 campaigns, Steam logged on, Gotterdammerung active, profile mount and inode verified on every launch. Hands-off fresh run through 2 June, day-8 HOI4bin checkpoint, normal-speed `-continuelastsave` as SOV. The overlay logs real activations, swaps `stalin_dead` and the light-industry focus for fixture flags, shortens light industry to 3 days and reveals the Malenkov category with the same flag. Direct probes stand in for UI on 15 decisions across all twelve files with focus, tag and ownership prerequisites substituted.

| Case | Result |
|---|---|
| Cash boundaries (15 probes) | −1, 0, one tick below and exact unpaid: no cash, debt, PP or reward. One tick above paid once; Full left .00001 D, Disabled kept cash. |
| PP | One below the requirement unpaid with surplus; PRC used live 3.60 (3.59999 failed) and charged 3.6. INO, FRE settlement and Turkey charged none; HUK/WGR 200, district −20/+15. |
| Delayed and targeted | Paid proof on ROOT or the target state only; second target and unpaid runs had none. Guarded expiry fired once; INO cancellation cleared proof. |
| Parity | Fixture native `modifier` and the paid dynamic modifier gave CIC +2 and consumer goods +.05 on the same tick, both gone after expiry. |
| WGR | Armor tank/TD branch paid 10, −150 PP, then 200 equipment; Kiel lock set only when paid. |
| AI | SOV farm purchase staged at −1, 0, 24.99999 and 25 not taken; taken at 25.00001 on 29 May in both modes (Full .00001 left, no debt). |
| Human reload | Turkey at .3 red, click ignored; at .30001 green, funded tooltip, paid .3 (Full) and removed the cores, no PP. Light industry at 100 red with no effects listed, ignored; at 100.00001 paid 100 (Full), consumer goods +.05 for 3 days, then removed with proof. Disabled: same gates, cash unchanged. |
| June close | `check_snapshots.py --country SOV --period 1949-06 --bookmark 1949`: Full fresh and reload one first close each, no failed identities or residuals, six missing ratios; no recorder close in Disabled. |

No decision, modifier, localisation or fixture entries in any error.log; reloads logged the known 14 invalid-level/malformed-token lines. The first Full reload lacked the Malenkov category and was relaunched from the same checkpoint. Not observed: natural UI stale-target clicks, HUK expiry, AI purchases of other 2e decisions, full-campaign equivalence.


## Phase 2B ordinary spending: batch 3 event options

[Oracle inventory](economy_finance_trade_inventory.md#phase-2b-batch-3-elective-event-options-20). Classification only, 2026-12-18. No gameplay, Finance API or localisation change. Of the 20 census rows, 14 are live elective options; the four flavour news options are compulsory for their payer and the two sell-tech events have no caller.

### Controlled engine evidence, 2026-12-18

Steam client running and logged on, disposable bwrap profile under `/var/tmp` (mount and inode checked before evidence and before input on both launches), nested headless Sway GLES2 at 1280×720, Xwayland :1, `save_as_binary=yes`, Gotterdammerung active, Full rule only. Fixture events rather than content: option a has `trigger = { check_variable = { currentMoney > 1 } }` and a body that sets `cwic_elective_cost = 1`, calls `cwic_try_elective_spend` once and logs paid or unpaid; option b is free. Hands-off USA 1949 at unbound speed, staged on 23 May, day-8 HOI4bin checkpoint, human-speed `-continuelastsave` as USA.

| Case | Result |
|---|---|
| AI, strict option trigger | At −1, 0 and exactly 1 D the AI took the free option despite weights of 100 against 1. At 1.00001 it took the paying option and paid once, leaving .00001; debt and row count unchanged. All answers came within the hour the event fired. |
| AI, weight only | With no trigger, `ai_chance` factor 0 at or below the price made the AI take the free option at exactly 1 D. Without that factor (weight 100) it took the paying option at exactly 1 D; the guard refused payment. |
| AI, funds drop after firing | NOR fired at 2 D (logged in `immediate`), then lost cash to .5 in the same effect. The AI still executed the paying option at .5 and the guard refused payment. The choice is fixed when the event fires; triggers are not rechecked when the option runs. |
| Human preview | With 1.00001 D the option tooltip showed the custom line and the Finance lines "We will spend 1.000B / 1.000B will come from our budget". After the next day pinned cash to exactly 1, the open window **still offered the paying option**; its tooltip now showed only the custom line. |
| Human stale click | Clicking that option at 1 D ran its body; the guard refused payment. Cash, debt and rows unchanged. A later event at 1.00001 D paid once on click. |
| Timeout (`timeout_days = 2`) | The first option ran even when it had weight 1 against 100. A first option with a false trigger at timeout was skipped: one with `currentMoney > 1` fired at 1.00001 and resolved at 1 D took the free option; a flag cleared after firing did the same, and an always-false trigger did too. Timeout rechecks triggers; clicks and AI answers do not. |
| Binary reload | The day-8 checkpoint restored ARG's paid flag and .00001 D; all human cases above ran after the reload. The 14 known invalid-level lines against the checkpoint appeared; no fixture errors. |

Not observed: the Disabled rule, news events, an event left pending across a save, the engine default for a missing `ai_chance`, content events. Scratch data and the nested compositor were removed.

### Approval requested before editing gameplay

1. **Scope.** Migrate the 14 live elective options (rows 820, 828, 837, 838, 849, 868, 879, 880, 882, 885, 887, 891, 893, 906). Move the four flavour news options (832–835) to batch 5 as compulsory obligations. Leave `ADR_sell_tech.0` and `sov_sell_tech.0` unchanged and record them as dormant, like the 2d investments: if they are revived, they belong in the paired-transfer queue. Alternative: treat the flavour costs as electives too. That would mean adding a free option for the payer, which is a content change.
2. **Gate.** Give each paying option `trigger = { check_variable = { currentMoney > D } }` at its posted price on ROOT, in both rules. At or below the price the option is hidden; the AI cannot pick it and a timeout takes the free option. Keep the existing AI weights. Alternative: the batch 1 pattern, with the option always visible, `ai_chance` factor 0 at or below the price, and the unpaid branch resolving every timeout. That needs new weight blocks on seven options, and a first-listed paying option would still be the timeout default.
3. **Exact funds and stale answers.** Exact or lower funds never pay and never borrow. Because clicks and AI answers do not recheck the trigger, the option body still sets the positive price in `cwic_elective_cost`, calls `cwic_try_elective_spend` once and reads `cwic_elective_paid` immediately. Paid: PP (French aid −15), rewards and follow-up events, in the original order. Unpaid: run the free option's body verbatim, so the event chain and notifications stay consistent, and add the line "If we cannot pay when we answer, we take the other course." Disabled authorizes funds above the price without posting. Alternative: an unpaid answer does nothing, which would leave FROM notifications and chains such as `.2`/`.3` unsent.
4. **Follow-ups and linked postings.** Follow-up events are scheduled only inside the paid branch, so no separate paid flag is needed: `.95`, the railway's `.4`, the May Day `.2` and the FROM notifications exist only after payment. Keep CIA_ETH's +50 D to ETH and French aid's .25 D refund as they are: they are reached only after payment, and their wrappers stay grants. CD_Nhiep's second 5 D stays in batch 5 with its own decision. The gate checks only the first 5 D; alternative: gate at 10 D.
5. **USA80.5.** The cost sits on the refusal and the text contradicts it. Recommended: migrate it mechanically (the refusal costs 20 D strictly; unpaid means accepting the SDI request) and report the content defect. Alternative: move the cost to the acceptance, which is a content change needing its own approval.
6. **Text.** Give each migrated option an owner-file English line with its price and the unpaid sentence. Replace the undefined `decision_cost_money20` reference in `USA80.5` with a USA-owned key. Keep the Finance helper line and the PRC "Spend 10B" line. Don't edit shared keys. In `BRU_events_l_english.yml`, replace the em dash in `BRU_Econ.11.a` with ASCII, because that file gets a new key anyway.
7. **Acceptance.** Extend `--compare` to rebuild each migrated event from the oracle: option order, triggers other than cash, weights, header, the paid body byte-for-byte after one spend, the unpaid branch equal to the free option, exact prices on ROOT, and one debit. Leave the flavour, sell-tech and every other event unchanged. Mutation tests: missing trigger, inclusive gate, missing guard, double debit, reward outside the paid branch, follow-up in the unpaid branch, wrong unpaid body. Expect 421 literals, 302 `add_money_with_tooltip_effect` and 2 `PRC_50s_spend_money_tt` calls. Run the economy suite, script guard and validation against the oracle, BOM, ASCII and line-ending checks. Runtime in Full and Disabled, fresh and after binary reload: AI at −1, 0, exact and one tick above; human stale click; human paid click; timeout with the paying option first; the preview; a linked follow-up (CIA_ETH or the railway) paid once and absent when unpaid; the June close.

**Approved 2026-12-18 as recommended (choices 1–7); implemented below.**

### Batch 3 implementation and runtime evidence

Implemented as recommended, 2026-12-18; summary in the [inventory](economy_finance_trade_inventory.md#phase-2b-batch-3-elective-event-options-20). Owners: the seven event files and their English files (`events`, `BRU_events`, `CWIC_1990s`, `PRC_events`, `USA_events`, `VIE_events`, `WGR_events`); no shared key, wrapper or Finance change.

**Offline.** `ordinary_finance_census.py --compare` rebuilds each of the 14 options from `64710ea523` (position, name, weight, strict trigger at the posted price, cost line, one spend, `effect_tooltip` and paid branch equal to the original body without the posting, unpaid branch equal to the free option) and requires every other token of the seven files and the exact English additions. `test_ordinary_finance.py` rejects 11 script mutations (missing trigger, inclusive gate, repricing, missing guard, double debit, legacy debit, reward outside the paid branch, follow-up when unpaid, wrong or empty unpaid outcome, migrated flavour option) and a repriced cost line. Census tests: 31 OK. Script Guard: no new names (49 pre-existing character scopes).

**Engine.** `python _tools/economy_check/event_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled FRESH.log RELOAD.log`. Full and Disabled 1949 campaigns, Steam logged on, Gotterdammerung active, profile mount and inode verified on every launch, hands-off USA fresh run to 2 June, day-8 HOI4bin checkpoint, normal-speed `-continuelastsave` as USA with paused clicks. The fixture fires the real migrated events; it does not alter them.

| Case | Full | Disabled |
|---|---|---|
| AI FIN90.2 (2 D, paying first, 70/30) at −1, 0 and exactly 2 | Free option b each time; cash, debt and rows unchanged | Same |
| AI FIN90.2 at 2.00001 (four countries) | All four took a and paid once, .00001 left, no debt row | All four took a; cash kept |
| AI USA80.5 (20 D, paying second, no weights) at 20 and 20.00001 | All took free option a | Same |
| Preview at .50001 | Cost line plus "We will spend 500M" | Cost line plus the inactive-rule line |
| Human stale click: FIN90.60 fired at .50001, cash .5 when b was clicked | Option a's outcome (+25 PP, severity −2, no demoscene flag), no posting | Same |
| Human paid click at .50001 | Paid once, .00001 left; flag, severity −4, coalition +3 | Same effects, cash kept |
| CIA_ETH.18 click at 50.00001 | USA paid 50 once; ETH +50 exactly once (4.81 → 54.81) | Cash kept |
| FIN90.2 fired at 2.00001, left at 2 for the 13-day timeout | Free option b (alignment −8), no posting | Same |
| Debt and rows after the June close | Unchanged through all human ticks | Unchanged |
| June close | `check_snapshots.py --country USA --period 1949-06 --bookmark 1949`, fresh and reload separately: one first close each, no failed identities or residuals, six missing ratios | No recorder close |

No event, localisation or fixture entries in any error.log; each reload logged the known 14 invalid-level/malformed-token lines. Not observed: the AI choosing a paying second option with surplus (USA80.5 took a every time), the other twelve events in a campaign, multiplayer. Scratch data and the nested compositor were removed.

## Phase 2B ordinary spending: batch 6 decision obligations

[All nine postings and seven previews](economy_finance_trade_inventory.md#phase-2b-batch-6-decision-obligations). Classification only, 2026-12-18. The US decisions are automatic votes, not purchases by the player. CAM is a recruitment order with a delayed debit.

### Controlled engine evidence, 2026-12-18

Full rule, USA 1949, Steam already logged on, Gotterdammerung logged active on both launches. Disposable `/var/tmp` bwrap profile (mountinfo and matching inode 4622955 checked on both launches before evidence or input), nested headless Sway GLES2, Xwayland :1, 1280×720, `save_as_binary=yes`. Hands-off from 23 May; day-eight `HOI4bin` checkpoint restored as human USA on 31 May with `-continuelastsave`, daily counter resumed at 9. Both runs continued past 15 July.

The scratch overlay set the Food for Peace unlock flag on day 1, pinned active support to 350/90 and forced CAM's actual decision with `activate_decision` at 1 D without the focus. It set CAM cash to zero daily and USA cash to zero during the vote except for the funded human preview. Separate 14-day once-only controls used a strict >.5 custom gate, a .5 legacy debit at removal, start/cancel/before/after logs and daily cash pins after activation. Daily pins are not ledger observations; the real decisions below use adjacent daily samples, the controls use immediate readings.

| Case | Result |
|---|---|
| Actual Food for Peace | The queue started it by day 2 despite manual availability false and AI factor 0. At zero cash on day 51, passage on day 52 (13 July) raised debt 6512.84334 → 6514.34334 (2 → 3 entries) fresh and 6513.33501 → 6514.83501 (3 → 4) restored. Result 1 both times. No second charge through day 54. The restored active tooltip showed the vote and "If passed:" without a price. |
| Actual CAM | Day 30 → 31 (22 June), both runs: zero cash, debt .092 → .592, entries 2 → 3, counter 0 → 1. Still 1 on day 32. No implicit cancellation when the cost trigger became false. Unit count not measured. |
| AI controls | All four factor-100 decisions started on 23 May before daily setup, with surplus. Neither the unweighted nor factor-0 control logged a start through day 55 fresh. This does not establish an engine default for missing weights. |
| Expiry and reload | On 5 June at the same hours fresh and restored: MEX .5 → 0 and BRA .50001 → .00001 without debt changes; CAN 0 → 0, debt 176.74650 → 177.24650, entries 3 → 4. Each ran once, without a new start on reload. |
| Explicit cancellation | Only ARG had `cancel_trigger` (cash <.5). At zero on 24 May `cancel_effect` logged once; no removal or posting then or after reload. The other controls had a cancel logger too, but only removal fired. None of the nine owners declares either cancellation block. |
| Human control after reload | With CAM's cost text and a US-style `effect_tooltip`, the blocked row showed red 500M at zero, but the funded badge read **00M**. At 1 D the hover showed 500M from budget. Click on 7 June; after cash fell to zero the active hover with 12 days left showed 500M from loans. On 20 June debt rose 6525.92167 → 6526.42167 and entries 2 → 3. The preview is a live estimate, not a reservation or a second posting. |

The reload logged the known 14 invalid-level/malformed-token lines. No fixture errors found. Not tested: Disabled, a lost vote, natural CAM selection, the other seven bills, or multiplayer. The scratch profile, overlay, logs, saves and compositor were removed. Steam stayed running.

### Approval requested before editing gameplay

1. **US introduction.** Keep all eight in the automatic queue regardless of funds, for AI and player. A click gate cannot govern scripted introduction. Alternative: delay introduction until funded, which changes queue order or blocks unrelated bills and still cannot guarantee payment 50 days later.
2. **US expiry.** Keep compulsory financing on passage alone. Exact funds pay to zero; a shortfall borrows the difference under existing Finance rules. Failure costs nothing. Keep vote recording, notifications, rewards, random draws and cleanup intact; Disabled retains the result without posting. Alternative: require strict surplus on passage and withhold unfunded benefits. That needs a new outcome consistent with the recorded vote and the USA90 hook; treating it as a lost vote would contradict chamber totals.
3. **CAM timing and exact funds.** Prefer paying .5 D at activation in both rules, not extending credit for an elective order. Keep the strict >.5 gate, focus, counter and absent AI weight. Recheck eligibility and use `cwic_try_elective_spend` once; exact or less refuses, Disabled authorizes surplus without posting. Alternative: retain the 30-day due date, recheck strict surplus then and let an unfunded order lapse without a unit, debit or counter use. Keeping compulsory expiry instead preserves today's borrowing even at zero.
4. **CAM delivery.** On successful authorization set a dedicated paid flag. At day 30 consume it once, create the original unit and increment the counter even if cash has since disappeared. No second payment. An unfunded stale start delivers nothing and consumes no use; accept the possible empty timer because self-removal at activation does not work. Do not cancel on an interim dip: that could discard a paid order or one that would recover by expiry.
5. **English text.** Use CAM-owned cost variants showing 500M and explain payment now, delivery in 30 days and four uses. Leave shared `VIN_has_500_mil` untouched. For USA keep the seven previews, add the missing Food for Peace passage preview and clarify in Congress-owned text that only passage charges and a shortfall is borrowed. Alternative: leave US text unchanged and rely on the eight Congress summaries.
6. **Acceptance if approved.** Compare against the oracle for all nine bodies, including vote order, random draws and preview-only calls. Test exact, short, surplus, stale activation, paid delivery after depletion, duplicate resolution, fourth-use cap, failed and passed votes, queue release, AI, human hover/click, Full and Disabled, binary mid-timer reload and next close. With one CAM debit retired and one US preview added, expect 421 literal calls (one fewer executable), 302 wrappers and 2 PRC wrappers. No new Finance entry point. Next: 7 (17 GUI effects), 4 (245 focus costs), 5 (30 compulsory events).

**Approved 2026-12-18 as recommended (choices 1–6); implemented below.**

### Batch 6 implementation and runtime evidence

Implemented as recommended, 2026-12-18; summary in the [inventory](economy_finance_trade_inventory.md#phase-2b-batch-6-decision-obligations-9). Owners: `common/decisions/CAM.txt`, `common/decisions/US_HOUSE.txt`, `CAM_decisions_l_english.yml` and `USA_misc_l_english.yml`. No Finance API, shared key or queue change.

**USA.** All eight bills stay compulsory. Queue, manual-introduction lock, AI weights, thresholds, support, 50-day timers, once-only, vote recording, USA90 hook, notifications, rewards, random draws, education/healthcare steps and cleanup are byte-identical to the oracle; the passed branch still posts once with `cwic_change_money`, so exact funds pay to zero and shortfalls borrow. Food for Peace gained the missing `effect_tooltip` passage preview (idea, 1.5 D, +75 PP), display only. The eight Congress summaries now read "Treasury: -X billion if passed; any shortfall is borrowed."

**CAM.** `CAM_Raise_Indigenous_Units` keeps its focus, visibility (four uses), strict `currentMoney > 0.5` cost trigger, 30-day timer, repeatability and absent AI weight. `complete_effect` rechecks focus and counter, sets `cwic_elective_cost = 0.5`, calls `cwic_try_elective_spend` once and sets `cwic_paid_CAM_Raise_Indigenous_Units` only when paid. `remove_effect` consumes that flag before the original unit and counter increment; no expiry posting. New `cwic_cam_cost_500M_text` with `_blocked` and `_tooltip` replaces `VIN_has_500_mil` (unchanged), fixing the 00M badge.

**Offline.** `ordinary_finance_census.py --compare` rebuilds CAM from the oracle body, requires `US_HOUSE.txt` equal to the oracle plus the Food for Peace preview, checks that each of the eight bills posts its oracle price once in the passed branch and once in its preview, and requires both English files equal to the oracle plus the approved lines. `test_ordinary_finance.py` rejects 19 script mutations (CAM repricing, inclusive gate, free order, double or legacy debit, unpaid flag, unpaid delivery, unconsumed flag, no eligibility recheck, counter, AI weight, shared key; US executable or repriced preview, repricing, funded passage, charged failure, threshold) and three text mutations (00M badge, delivery text, passage clause). Economy suite: 97 tests OK. Literals 421 (one CAM debit retired, one US preview added), `add_money_with_tooltip_effect` 302, `PRC_50s_spend_money_tt` 2. Script Guard: only the six pre-existing CAM character scopes; script validation: `US_HOUSE.txt` clean, `CAM.txt` only those 12 unresolved character references, outside the edit. BOM, line endings and English ASCII (apart from `§`/`£`) preserved.

**Engine.** `python _tools/economy_check/obligation_finance_runtime.py build DIR [--disabled]` and `check --mode enabled|disabled FRESH.log RELOAD.log`. Steam already running and logged on (not started or stopped), bwrap profile under `/var/tmp` with mountinfo and inode verified on every launch (Full 4623215, Disabled 4623217), nested headless Sway GLES2, Xwayland :1, 1280×720, `save_as_binary=yes`, Gotterdammerung active on every launch. Hands-off `-start_tag=CAM` 1949 at unbound speed to 18 February 1950; day-75 HOI4bin checkpoint (6 August) inside the paid CAM order and a vote; `-continuelastsave` as human CAM at unbound speed with paused clicks, later `tag usa` in the console. The fixture starts the real CAM decision with `activate_decision` (cost trigger bypassed, as for a stale activation) and pins support and cash for three real bills.

| Case | Full | Disabled |
|---|---|---|
| CAM stale activations at −1, exactly .5 and 0 | No payment flag, cash and debt unchanged at activation; empty timer; expiry without unit, counter or posting | Same |
| CAM paid at .50001, cash pinned to 0 for the remaining 30 days | .00001 left, flag set; expiry: flag consumed, counter 0 → 1, divisions 7 → 8, no debt or cash change | Cash kept; same delivery |
| CAM paid at 10 three times | Each charged .5 once; counter 2, 3, 4, one division each | Cash kept; same |
| CAM fifth activation, counter 4, 10 D | Refused at the eligibility recheck; no charge, unit or counter use | Same |
| CAM AI, 19 days at 10 D, counter 1 | No unscripted activation | Same |
| Reload mid-timer (paid order, cash 0) | Flag restored; one delivery at expiry, counter 0 → 1, no charge | Same |
| Human, exactly .5 | Red 500M; tooltip "It costs 500M now. The unit arrives in the capital after 30 days. This decision can be taken 4 times."; click did nothing for five days | Same |
| Human, .50001 | Yellow 500M, "We will spend 500M / 500M will come from our budget"; one click charged .5 (.00001 left); active hover showed the unit; delivered 30 days later after cash was pinned to 0 (counter 1 → 2) | Hover "No effect: the Economy Simulation game rule is Disabled"; cash kept; same delivery |
| Disaster Relief, passed at .5 D | Cash 0, debt +1.0, one new debt row | Cash and debt unchanged |
| Food for Peace, passed at exactly 1.5 D | Cash 0, debt and rows unchanged | Cash kept |
| Medicaid expansion, failed at .5 D | No posting; no idea | Same |
| Queue | Released after each vote; next bill introduced the same day | Same |
| Food for Peace hover (human USA, day 157) | "If passed:" idea, "We will spend 1.500B / 1.500B will come from our budget", +75 PP; the vote posted once at passage | "If passed:" with the inactive-rule line |
| Next close | `check_snapshots.py --period 1949-06` on the Full fresh log and `--period 1949-09` (first close after the checkpoint) on fresh and reload, CAM and USA: one close each, 0 failed identities, 0 residuals | No recorder close |

The reload runs reproduced the fresh vote days (Food for Peace 206, Medicaid 256); AI-unlocked bills went first, so the vote order differed from the fixture's unlock order. No fixture, decision or localisation entries in the retained error.logs; each reload logged the known 14 invalid-level/malformed-token lines. The first Full reload was killed by a tool deadline on day 171 and repeated from the same checkpoint; the human CAM delivery in that repeat fell on the 1 October close, so its debt change is the close's (the fresh day-94 delivery isolates the no-posting case). Not observed: natural UI stale clicks (direct `activate_decision` stands in), the other five bills, the Full fresh error.log (overwritten by the repeat; the Disabled fresh error.log had no related entries), multiplayer. Scratch data, saves and the nested compositor were removed.

## Phase 2B ordinary spending: batch 7 scripted effects

Prepared at `ab9071e1f0`, 2026-12-18. **Approved 2026-12-18 as recommended (choices 1–6); [implemented below](#batch-7-implementation-and-runtime-evidence).** The classification describes the oracle. `python _tools/economy_check/ordinary_finance_census.py --rows --batch 7` gives the oracle IDs below. These are 17 executable debits, not 17 buttons: 16 elective purchases behind one VIE button and one compulsory FRA completion payment. No grant, paired transfer, preview-only or dormant site among the 17. The seven positive VIE calls at E:1749,2109,2469,2660,2721,3126,3487 are receipts outside this batch.

### Live paths and prices

Paths under `common/`: E = `scripted_effects/VIE_Effects.txt`, T = `scripted_triggers/VIE_Triggers.txt`, G = `scripted_guis/South_Vietnam_gui.txt`. L = `localisation/english/VIE_misc_l_english.yml`. Lines are posting, row trigger and English requirement respectively.

- `national_focus/VIE_50s_Initial.txt:177` calls `Etat_du_Vietnam.1`; `events/VIE_Events.txt:5642` schedules `Initial_CuongDe.7`. Both activate the menu (1205,5696; E:524 adds politics entry 26 and flag). `scripted_guis/Parliament.txt:57-65` opens it. G:369-388 requires VIE, `activate_sect_menu` and either AI or `show_vie_sect_gui = 1`. G:999-1058 selects sects or warlords. E:10749 seeds Binh-Xuyen; E:11911,11930,11951,11970,11989,12008 rebuild the six lists. Commented initial rows are not dead actions. Harmonism and Lien-Minh unlock via `events/VIE_Events.txt:7875,12434` and E:12027.
- All rows: human or scripted AI, payer VIE (`player_context`, parent above, `change_scope = no`, G:1094-1115). `interface/South_Vietnam_GUI.gui:1337-1401` binds the grid, entry and `decision_item_bg`. No row `_visible` filter: listed does not mean clickable. G:1410-1427 requires no `Recent_VIE_Sect_Decision`, PP >15 and T:20 `vietnam_sect_pseudo_decision_enabled`. T checks activation and faction range with crushed/integrated exclusions. Projects require no corresponding `Decision_ID_Completed` and no crushed flag; courts require loyalty variable >0, neither crushed nor integrated and no corresponding 30-day `VIE_Courted_*`. All 3xx also require `activate_harmonism`, 6xx `activate_lien_minh`.
- PP below is both the stated minimum and actual debit, not the >15 click test. Gate is strict D plus absence of the corresponding Five/Ten/Fifteen money failure flag; dash means no D test. Text is the "at least" amount in billions, dash means omitted. `Vietnam_scripted_localisation.txt:125,218` under `scripted_localisation/` selects requirements and titles. L:760 uses `[!decision_item_bg_click]` for the effects below requirements; no separate price badge. Expected effects text is the actual debit in Full or inactive line in Disabled, not a second charge. Loyalty numbers are scripted deltas (lower is more loyal).

| Census / row | E:T:L | PP / D charged | Gate / text | Purchase and effects |
|---|---|---:|---|---|
| 794 / 102 | 1702:89:871 | 40 / 5 | - / - | Binh-Xuyen opium trade: loyalty -10, stability -10 points, two random owned controlled slot + agricultural complex draws |
| 796 / 202 | 2056:176:887 | 40 / 5 | >5 / 5 | Cao-Dai guns: -15, one offsite arms factory, two slots and two arms factories in 1755 |
| 797 / 203 | 2079:183:888 | 40 / 7 | >10 / 10 | Holy See: Cao-Dai -20, 1755 VP, bunker, tourism and civilian factory |
| 799 / 602 | 2426:275:831 | 40 / 5 | >5 / 5 | Gunrunners: Lien-Minh -15, 2000 infantry and 200 support equipment |
| 800 / 603 | 2445:283:832 | 40 / 7 | >10 / 10 | Black Virgin Mountain: Lien-Minh -20, bunker and civilian factory in 1755 |
| 802 / 614 | 2622:364:843 | 25 / 2 | - / - | Court Lien-Minh -5, Cao-Dai +3 |
| 804 / 303 | 2696:391:904 | 40 / 10 | >10 / 10 | Floating Pagoda: Harmonism -20, agricultural complex, civilian factory and tourism in 1285 |
| 806 / 402 | 3041:491:919 | 35 / 5 | >5 / 5 | Officer academy: Hoa-Hao -8, 100 XP for each HoaHao_Member leader |
| 807 / 403 | 3059:498:920 | 40 / 10 | >10 / 10 | Village projects: Hoa-Hao -25, slots, civilian factory, tourism, VP and bunkers in 1285 |
| 809 / 502 | 3424:589:935 | 40 / 5 | >5 / 5 | Churches: UMDC -15, stability +10 points, 50000 Catholics and infrastructure in 1285, religious drift |
| 810 / 503 | 3450:596:936 | 45 / 15 | >15 / 15 | Resettlement: UMDC -20, 15000 manpower from 1760 to 1285, 25000 Catholics, slots, two agricultural and one civilian complex, religious drift |
| 812 / 114 | 3720:672:883 | 25 / 2 | - / - | Court Binh-Xuyen -5, UMDC +3 |
| 813 / 214 | 3733:681:899 | 25 / 2 | - / - | Court Cao-Dai -5, Hoa-Hao +3 |
| 814 / 314 | 3746:690:915 | 25 / 2 | - / - | Court Harmonism -5, Cao-Dai +3 |
| 815 / 414 | 3759:700:931 | 25 / 2 | - / - | Court Hoa-Hao -5, Cao-Dai +3 |
| 816 / 514 | 3772:709:947 | 25 / 2 | - / - | Court UMDC -5, Binh-Xuyen +3 |

**817 / FRA.** `scripted_effects/building_scripted_effects.txt:1-49`, direct `cwic_change_money` at 3. Only caller: `national_focus/FRA_1950s.txt:3469`, live FRA tree (1-9), human or AI `FRA_Strategic_Nationalization_1953` after `FRA_Form_EDC`, cost 10 focus units, noncancelable, no cash test or GUI click. Completion grants the 3650-day nationalizations idea and state-directed economy step, then charges FRA 100 D before three random owned controlled home-state draws. Each requires an office park and >1 free slot including locked; adds a slot and instant park. No guaranteed distinct targets or refund for missing targets. `SOV_misc_l_english.yml` shared `sov_minus_100_bil_tooltip` says "Spend 100 Billion" alongside the Finance effect (possible duplicate wording or misleading Disabled cost, one posting). Keep this helper counted here only.

### Execution risks and controlled evidence

E:1646 dispatches on the live array index alone. G sets the three-day flag **before** dispatch; PP, completion and some rewards precede the negative `money_to_gain`. `scripted_effects/FRA_scripted_effects.txt:3-16` forwards it once through mutually exclusive branches to `cwic_change_money`. Full pays exact to zero or borrows shortfall; Disabled does neither. No mode branch in click eligibility. Frozen Disabled cash can block purchases indefinitely or allow repeated funded orders without depletion. E:697-732 refreshes redundant failure flags on menu open, close and dispatch; the 5/10 `else` blocks are nested unlike 15. Do not rely on cached flags after cash changes.

AI is not excluded: original VIE plus activation, parent interval 24/max 3, child 15 variance 5/max 1. G:1114-1407 base 1, x10 above 50 PP, zero below 40, during cooldown or failed T. Thus a 40 PP AI can still overspend PP on 503. Opposition zeros 102/114; without `VIE_Main_Cuong_De` 602/603 get zero. Other loyalty modifiers vary by faction; 303 needs no explicit bonus to have base weight. Preserve AI access without requiring the human open variable. A list switch can reuse `i`; visibility and AI weights cannot authorize payment.

**Probe, 23 May 1949 at 22:00.** Two fresh hands-off USA launches, existing Steam client, Gotterdammerung logged active both times. Private `/var/tmp` bwrap profiles, mountinfo and matching inode checked before each exec (Full 4623895, Disabled 4623967), nested headless Sway GLES2 1280x720, Xwayland :1, `save_as_binary=yes`. Scratch `on_daily_USA` entered VIE once, set activation, added 100 PP, built Cao-Dai index 3, refreshed conditions at each balance, then used the real T and E directly. Disabled used the existing rule-default swap. Adjacent cash/debt readings:

| Step | Full | Disabled |
|---|---|---|
| 203 at 10 then 10.00001 | Block then pass | Block then pass |
| `effect_tooltip` around dispatcher | 10.00001 / 0 unchanged | 10.00001 / 0 unchanged |
| First execution | 3.00001 / 0 | 10.00001 / 0 |
| T refused replay; bypass T and dispatch again same tick | 0 / 3.99999 | 10.00001 / 0 |
| Rebuild Binh-Xuyen index 2, pin cash 0; T passes 102, execute | 0 / 8.99999 | 0 / 0 |

This establishes a non-idempotent effect, not a reproduced human double-click. Direct calls bypass G and its cooldown. `effect_tooltip` is a control, not the rendered `[!]` hover. Natural AI selection, UI text/rapid clicks, FRA, reload and multiplayer were not measured. Steam client IPC assertions appeared during Full startup; the game reached the probe. Only verified sandbox games and nested compositor stopped; scratch removed.

### Batch 7 approval choices

Counts in order: literal `cwic_change_money`, `add_money_with_tooltip_effect`, `PRC_50s_spend_money_tt`. Baseline 421/302/2. Cumulative after each recommendation below: **421/286/2**. Only choice 1 changes counts; choices 2-6 independently have zero delta.

1. **Recommend elective payment for all 16.** Retire ten project and six court wrappers, not their shared definition. Use fresh positive actual prices, strict surplus in both rules, one `cwic_try_elective_spend` and immediate paid check; Disabled authorizes without posting. Alternative: retain legacy credit on the seven ungated rows (421/293/2 if only nine converted).
2. **Recommend 7 D for 203/603**, not 10. Remove the extra liquidity barrier, using live cash for all 16 instead of stale money flags. Alternative: preserve >10 as a separate reserve condition and explicitly show charge 7. Do not reprice silently.
3. **Recommend PP at least the stated debit**, including exact PP, for these rows only. Alternative: strict surplus as on DDR cards, with matching text. Preserve AI factors and all nonfinancial prerequisites.
4. **Recommend one shared eligibility check at preview and execution** in VIE owners. Validate parent including AI exception, bounded index, selected faction/list and row (including warlord aliases), activation, cooldown, completion/court flags, PP and D before mutating. Move the paid rows' three-day flag, PP, rewards, timers and refresh behind success; reject stale calls without side effects. Preserve other rows. Alternative of relying on click-enabled alone leaves the demonstrated replay risk.
5. **Recommend VIE-owned English requirements** stating cash above the actual price and PP at least the debit, including 102 and courts; keep one generated effects preview with no extra posting. Alternative: separate owner-only price display if live hover fails. Leave shared keys untouched.
6. **Recommend retaining FRA as compulsory**, exact allowed, shortfalls financed, Disabled no posting. Alternative: a funded selection/completion policy needs a separate decision about an unfunded noncancelable focus. Do not change focus behavior here.

If approved, reconcile all 17 and seven neighboring receipts against the oracle. Exercise short/exact/surplus PP and D, stale funds and flags, wrong/changed list, inactive factions, replay and expiry of both cooldowns, human hover/click and AI in both rules, reward order, binary reload and next close. Check rendered Disabled text and whether queued input retains the original row identity; a valid current index alone cannot prove that.

**Approved 2026-12-18 as recommended (choices 1–6); implemented below.**

### Batch 7 implementation and runtime evidence

Implemented as approved, 2026-12-18; summary in the [inventory](economy_finance_trade_inventory.md#phase-2b-batch-7-vie-faction-purchases-and-fra-17). Owners: T, E, G and L as above. No Finance API, wrapper, shared cost key, scripted localisation or interface change. Counts 421/286/2.

**Eligibility (T).** `vietnam_sect_paid_row` bounds `i` (0 to list length − 1) before matching the 16 rows. `vietnam_sect_paid_decision_eligible`, used for both preview and execution, clears `cwic_elective_cost`, then requires VIE, `activate_sect_menu`, AI or `show_vie_sect_gui = 1`, a paid row, no `Recent_VIE_Sect_Decision`, the unchanged `vietnam_sect_pseudo_decision_enabled` (activation, crushed/integrated, completion and court flags, court loyalty, Harmonism and Lien-Minh), the selected faction (`FACTION_OVERVIEW_DISPLAY` 1/7, 2/6/13, 3, 4/9–12, 5/8, 14), `NOT has_political_power < debit`, the actual price (2, 5, 7, 10 or 15) and `cwic_can_afford_elective`. The nine project rows lost their `currentMoney > 5/10/15` and `*_Money_Requirement_NOT_MET` lines; `vietnam_sect_conditions_met_check` still maintains those flags, which nothing now reads.

**Execution (E).** `vietnam_sect_paid_decision_click` reruns eligibility, calls `cwic_try_elective_spend` once and, only when paid, sets the three-day cooldown and runs the dispatcher, whose PP debits, completion and court flags, rewards, timers and refresh keep their order. An ineligible call only previews the dispatcher in `effect_tooltip`. The cost is cleared on every exit. The 16 debit pairs are removed; the seven receipts stay.

**GUI (G).** Paid rows use the funded click and the shared eligibility for `_enabled`; all other rows keep the legacy body (cooldown first, >15 PP, pseudo trigger). AI access, intervals and weights are unchanged apart from one factor-0 modifier for an ineligible paid row. That modifier replaces the zero that the removed cash gates gave through the pseudo trigger.

**English (L).** The 16 requirements now state "Has more than $XB" at the actual price: 7 for 203/603, and a new line for 102 and the six courts. The existing "at least N Political Power" lines already matched the inclusive PP rule.

**FRA.** `building_scripted_effects.txt` and the focus are identical to the oracle; census row 817 remains a literal compulsory 100 D.

**Offline.** `--compare` rebuilds E from the oracle (minus the 16 debits at their oracle prices and PP, plus the click) and T (minus the nine cash gates, plus both triggers generated from the price, PP and faction-display tables). G must equal the oracle plus three exact edits, and the 16 English lines must match. It also requires the FRA row unchanged and the seven receipts unchanged. `test_ordinary_finance.py` rejects 20 script mutations: free purchase, unpaid delivery, double posting, kept legacy debit, executable preview, premature cooldown, receipt change, nonpaid row change, inclusive cash, strict PP, 203/603 at 10, cooldown dropped, unbounded index, wrong alias, lost AI exception, kept money flag, unchecked paid row, enabled bypass, AI zero dropped and AI interval. It also rejects an FRA migration and four text mutations: inclusive or old 203/603 cash, missing 102 cash and a wrong court PP.

**Engine.** `python _tools/economy_check/sect_finance_runtime.py build DIR [--disabled] [--human-speed]` and `check --mode enabled|disabled FRESH.log RELOAD.log`. The existing logged-on Steam client was left running; this session did not start or stop it. Each game ran in a bwrap profile under `/var/tmp`. The bound profile inode was checked before every launch, and the game's mountinfo entry and inode were checked after start and before any input or evidence (Full 4624048, Disabled 4624049). Display: nested headless Sway GLES2 on `renderD129`, Xwayland :1, 1280×720 in both settings files. Every launch used `save_as_binary=yes` and logged Gotterdammerung active. Disabled used the rule-default swap. Fresh runs started hands-off with `-start_tag=VIE` in 1949 at unbound speed and ran to day 61. The day-8 (31 May) HOI4bin checkpoint was reloaded with `-continuelastsave` as human VIE. The first Full fresh run was killed by a tool deadline on day 19; a second was replaced after the AI windows changed. Only the final runs below count. The direct matrix calls the production click and eligibility, the bodies G runs. G's routing is emulated by copying its effect.

| Case | Full | Disabled |
|---|---|---|
| Direct matrix (day 1): each row at cash −1, 0, price − .00001, exact and + .00001 (PP surplus); PP one short, exact and surplus (cash price + 1); 203/603 at 9.99999 and 10 | 65 passes, exactly when cash > price and PP ≥ debit: one charge, one PP debit, flag, cooldown and the row's own loyalty change. 95 refusals left cash, debt, rows, PP, flags, cooldown and loyalty unchanged; cost cleared every time. | Same passes and refusals; cash never moved |
| Refused at 100 D/100 PP: completed, courted, cooldown, wrong faction display, `i` 15 and −1, no Harmonism or Lien-Minh, crushed, integrated (court and project), court loyalty 0, menu flag cleared, Hoa-Hao list shown under Cao-Dai, cash removed after money flags cleared | No mutation | Same |
| Accepted: warlord displays 6, 13, 7, 8, 12, 9; stale `Ten_Money_Requirement_NOT_MET`; Hoa-Hao list with its display (403 charged 10) | Paid once | Authorized, no posting |
| Same-tick replay of 203 and 214 | One charge, one PP debit | No posting, one PP debit |
| Emulated GUI route: 203, 514; receipts 104, 504 | Paid; receipts +5 D and cooldown | Paid without posting; receipts no posting, cooldown |
| Cooldown: 502 after the day-1 court; after the day-7 purchase | Refused days 2–3, accepted day 4; refused 8–9, accepted 10 | Same |
| Court timer from day 1 | Present through day 30, absent day 31, fresh and reload | Same |
| AI, no human window, list pinned to 202/203/214, 1000 D re-pinned daily, 300 PP | 202 bought day 12, 5 D. Other VIE PP spending brought PP below 40 by day 15; no other paid row | 202 bought, cash unchanged |
| AI at 1 D, 300 PP (≥40 PP through day 52) | No paid row; debt and rows unchanged | Same |
| Reload (31 May) | Cooldown and court timer restored, cooldown cleared day 10 | Same |
| Human 203 during cooldown, at exactly 7 D | "Has at least 40 Political Power / Has more than $7B", cooldown line; effects without a cost line. Clicks posted nothing. | Same |
| Human 203 at 7.00001 | Hover: "We will spend 7.000B / 7.000B will come from our budget" once, PP −40, loyalty, VP, fort, tourism and factory; no posting from hover. Rapid double click: one charge (.00001 left), PP 99.96 → 59.96, three-day cooldown. | Hover "No effect: the Economy Simulation game rule is Disabled." once in place of the spend line; double click left 7.00001, PP −40, cooldown |
| Human court 214 (console list 214, 102) | Exactly 2: "Has more than $2B", no cost line, click posted nothing. 2.00001: spend 2.000B once; double click charged 2 once, PP −25. | Not repeated |
| Human 102 shown in the Cao-Dai view at 100 D | Disabled, no charge | Not repeated |
| Human window closed (`show_vie_sect_gui = 0`), funded console call | Refused, no mutation | Not repeated |
| Next close | `check_snapshots.py --country VIE --bookmark 1949`: fresh 1949-06 (first) and 1949-07, reload 1949-06 and 1949-07: one close each, 0 failed identities, 0 residuals; six incomplete quote ratios at the first close | No recorder close |

No fixture or batch 7 entry appeared in any error.log except one `VIE_Triggers.txt:45` invalid-scope line. It came from a mistyped console command run while a state was selected, not from game script. Rows 201, 401 and 601 log `add_corps_commander_role: Character does not exist` hourly while listed, most in the human reloads. Those are untouched nonpaid rows. [INFERENCE] The log rate suggests the entries are regenerated tooltips. Steam IPC assertion dumps appeared at startup; every game reached the fixture.

**Not covered.** The window is taller than 720 px, so rows 11–14 cannot be reached by scrolling. The human court and 102 clicks therefore used a two-row list built from the console; no other row was clicked by a human. All 16 rows were covered by direct dispatch. Natural AI selection bought only 202 per mode. The fixture re-pinned the AI list to paid rows. Rapid clicks were two clicks about .2 s apart while paused. Multiplayer was not tested. [INFERENCE] Because `i` does not carry row identity, a queued click whose list changed to a nonpaid row runs that row through the legacy path. An out-of-range `i` reaches the legacy branch, which sets only the cooldown. Both behaviours existed before this change. A wrong-faction refusal shows no failed requirement line; the normal UI does not produce that state. The human Full reload lost about 100 PP twice to non-sect VIE content.

Scratch profiles, saves, logs, overlays and the nested compositor were removed. The real profile was not touched.

## Phase 2B ordinary spending: batch 4 focus costs

**Proposal only, 2026-12-18.** [Row index with prices and ordered rewards](economy_finance_trade_inventory.md#phase-2b-batch-4-focus-costs-245). The oracle IDs join `ordinary_finance_census.py --rows --batch 4` to the source at `0001e4118e`. All 245 posting lines matched in 62 files. There are 243 distinct focus IDs: two have separate completion and bypass sites. Do not multiply the two prices by two.

### Classification and exposure (static)

| Treatment if reachable | All sites | Assignment candidates | Hold for reachability |
|---|---:|---:|---:|
| Compulsory on the applicable completion path | 220 | 193 | 27 |
| Elective order on selection, strict cash already required | 15 | 15 | 0 |
| Elective order on selection, currently on credit | 8 | 2 | 6 |
| Other: compulsory on dated bypass | 2 | 2 | 0 |
| Total | 245 | 212 | 33 |

**Posting.** All 245 are executable debits in focus definitions, not 245 proofs of live play. 241 charge the country doing the focus; 652, 653, 656 and 657 explicitly enter PRC after increasing PRC plan progress. `FRA_scripted_effects.txt:3-16` forwards signed `money_to_gain` once on either branch; `PRC_49_66_scripted_effects.txt:2-5` negates `temp_x` and adds a custom tooltip. No additional batch 4 site in a scripted effect. The separate FRA office-park helper is batch 7 row 817, not another debit here. No `effect_tooltip`-only site, grant or matching cash leg here. Aid labels (322, 512), equipment, foreign opinion and construction are not reciprocal Finance postings. Keep adjacent receipts, previews and paired legs in their existing queues.

Full spends through `cwic_change_money`: exact pays to zero; below the price it books price minus cash as debt and zeros cash, even if cash was negative. Disabled posts nothing; script rewards still run. Neither rule waives `available`. No reservation, later cash recheck, refund or paid marker. Frozen cash can block a Disabled start indefinitely or fund successive starts without depletion.

**Completion.** No cash check in `available`, `allow_branch` or `bypass`. No selection payment on these 220. A player or AI can commit time, lose funds, then still receive all applicable effects and finance the gap. 218 sites have no enclosing payment condition; 520 and 581 branch as indexed. 581 has cost zero, requires ROOT's PRC_JOIN_WAR, checks the flag separately in PRC for payment and bypasses on ROOT's PRC_REFUSED. 653/656/657 bypass on PRC_1_FYP_complete. These four have no bypass payment. Only 512 has a local `allow_branch` (PRC foundation focus); its availability needs the Kashgar focus and puppet Tibet. No cash condition there either.

Ordinary one-shot focuses, not recurring decisions. No random payment draw. The 16 rows marked R/RC in the index contain 24 direct state draws. Some benefits precede the debit; moving or guarding just the remaining tail would split delivery. All six double `completion_reward` definitions run in order: 398 empty then populated, 473 event text then populated, 415–418 construction then tourism. Neither 576 nor 729 has a direct mechanical reward other than the debit; do not invent one. External `complete_national_focus` calls exist for 473 (`events/Morocco.txt:188`), 567 (`events/SovietUnion_Historical_Events.txt:456-457`, after loading Ustinov) and 742 (`events/WGR_Events.txt:5909`). 742 is explicitly unavailable to either controller (`always = no`); 473's text is not such a gate. A selection-only payment would miss external paths.

**Selection.** Each of the 23 `select_effect` blocks contains just the price setup and post. The other effects wait for completion. Cash conditions are strict `currentMoney > price` on ROOT in `available`, never in `bypass` or `allow_branch`. No deposit on top of the indexed price.

| IDs | Focus cost units | Availability beyond tree, prerequisites and exclusions | Invalidation settings |
|---|---:|---|---|
| 346 | 10 | >25 and no Hardline_Afghanistan_Stance | defaults |
| 415–418 | 5 | >50/50/50/200 respectively | continue yes only |
| 430 | 5.2 | No cash gate; excludes using organized crime connections | defaults |
| 490–495 | 10 | No cash gate | defaults |
| 582–587 | 10 | >50 except 583 >25 | cancel no, continue yes |
| 626 | 10 | No cash gate | cancel no, continue yes |
| 637–640 | 5 | >25, plus existence of LAO/KMP/none/NLF respectively | defaults |

**Cancellation.** No row explicitly sets `cancelable` or a `cancel` trigger. [Focus modding reference](https://github.com/kkkunny/hoi4-mod-skills/blob/master/skills/hoi4-mod/references/National%20focus%20modding.md) distinguishes manual cancellation (normally allowed, locked by `select_effect`) from invalidation (normally cancel yes, continue no). Thus ordinary completion-only starts can normally be abandoned before payment. 522, 523, 532/533, 537, 540, 545/546 and 567–571 set `cancel_if_invalid = no` only; loss of availability can pause rather than cancel. This does not promise a manual cancel after a bypass or scripted completion. For 346 and 637–640, a funded debit from at most twice the price makes the cash condition false itself. A cancelled and restarted focus could charge again; there is no cancellation repayment. Do not assume the single PDG override behaves like both SWE overrides without engine evidence.

### Assignment and AI (static)

An assignment candidate has a positive country score, a load route or a shared import. It need not win a tree tie, survive a transition, have an existing country or satisfy every prerequisite in one bookmark. Except for 742, no local human-only, AI-only or unconditional refusal was found among the candidates. Both controllers are exposed when eligible. An event-only ancestor can still control the branch (e.g. VIE cabinet, BEL/FIN elections, SWE 1958 and WGR 744/745). Historical AI additionally waits until 1964.11.2 at the Saudi fatwa ancestor of 626/635.

- Positive scores: FIN 50s/90s, NIC 50s, PAR, ADR, BEL, BRU, CAM, ENG 398, FRE, FUL, PDG, HUM, INO, MEO, MOR, NBO, NUN, SMK, SOV war, SWE, SWK, YEM and YUG. FIN90 also has an explicit initialization load. Competing scores are not guarantees.
- Transitions: 343–345, 390, 626/635/636 via `CWIC_focus_tree_transitions.txt` (communist/Maoist route for NIC); 391/392/394/395 via Balaguer in `IC_scripted_effects.txt:1318-1333`; 346 via `PAK_1965_Election.11` (the similarly named hotfix notes duplicate the focus ID, not the charged source); 381 via Russian succession scripts; 420 via HUK phase one; KMT via `PRC_Lose_CCW` completing CHI_CIVILWAR_Sweet_Victory, not normal selection of that parent.
- MLA 469–472 via `MLA_50s.txt:3420`; shared 637–640 via MLA_Establish_MGQ in both 60s and 70s trees. VIE 674–689 via `VIE_Events.txt:5637,12054`, importing economy and military 690/692/694/696/697. WGR 700–757 via `WGR_Events.txt` provisional, election or junta loads. SOV leadership via `SovietUnion_Historical_Events.txt:144,264,456,1281` including multiline tree loads; Brezhnev also in 1964 history.
- **Hold 33, do not activate.** No ordinary entry found for 21: zero-score PRC interim 512 and new 652/653/656/657, COS 642–647, ICE 500, old ISR 501–503 and EGY 494/495 (which would load the election tree for 490–493). PER 509 has a debug load only. The remaining 11 are uncertain, not proven dead: unfinished TUR 488/489 duplicates the root tree ID; nested JAP 649/650 has a positive score competing with the root tree; UK shared 659–662/664–666 has nested Macmillan and 1964 election importers. Do not infer subdirectory loading from a filename. These 33 contain 24 literals, eight ordinary wrappers and one PRC wrapper.

**Weights.** Of the 245 rows, 235 omit `ai_will_do` (including every selection); this is not a zero. 381 and 512 have factor 1, 402 factor 10, 523/532/533/537/540/545/546 base 1 (paired rows share the focus weight). No local weight modifiers. Strategy `focus_factors` can zero 430, 523 and 587 under their CHI, Soviet and SWE plans. `common/ai_strategy_plans/` lists include FIN90 347–351, BEL 354–357/360/364/365, PDG 415–418 and MLA 469–472/638/639. `ai_national_focuses` ignores `ai_will_do`; enforce a genuine restriction in `available`, not just a factor. No odds inferred from partial lists.

### English cost surface (static)

- Selection effects do not supply a normal completion preview. `has_money` says 200 Million for 346 and 637–640 (25 D); 346's tooltip block is empty apart from its key, with the actual check alongside. `has_25_money`, `has_50_money`, `has_200_money` say 25/50/200 **million**, not billion, and do not express strict surplus. PDG repeats “Immediately spend” in millions at completion, inside the state loop on 418. EGY `Spend_10_TT`/`Spend_5_TT` have no matching English definition found. No explicit price on 430 or 626.
- Expect the legacy Finance breakdown or Disabled line where visible, not a reservation. 322 and 324 hide the post. 322's custom text asks for Soviet aid without mentioning 5 D; 324's description says 1 billion. 323's description distinguishes proposed 5 from voted 7.5. MLA 469–472 add “Spend 100 Billion”; 512 adds `Spend [?temp_x|-]B`. These can duplicate the generated cost.
- 473 says 250 million for 250 D; 635 says immediately spend 500 million for 25 D; 649 says 50 billion for 40 D. No matching English definitions found for the cost-like tourism keys on 391/395, ISR's 15 billion and collaboration keys 501–503, PER's 2B key 509 or COS `Spend_1_Currency_TT`/`Spend_2_Currency_TT` 642–647. 330 uses literal Swiss banking text without a number. Key lookup is not a rendered hover.

### Batch 4 controlled evidence, 2026-12-18

Two fresh 1949 hands-off USA launches per rule (matrix, then timing). Disposable `/var/tmp` bwrap overlays and profiles; mountinfo and matching bound profile inode checked for each launch and before evidence or input (Full 4624490, Disabled 4624511). Nested headless Sway GLES2, Xwayland :1, 1280x720, `save_as_binary=yes`, Gotterdammerung logged active. Existing logged-on Steam client left running. Scratch profiles, saves, overlays, logs and nested compositor removed. No real profile used.

**Direct Finance control, not focus eligibility.** `on_daily_USA` entered NIC, reset cash and debt for each case, checked `cwic_can_afford_elective` with positive cost 5 and independently executed a legacy debit even if the trigger failed. Adjacent readings in D; debt reset does not reset the loan schedule.

| Starting cash | Strict trigger, both rules | Full cash / debt after 5 | Disabled cash / debt |
|---:|---|---|---|
| 4.99999 | Fail | 0 / .00001 | 4.99999 / 0 |
| 5 | Fail | 0 / 0 | 5 / 0 |
| 5.00001 | Pass | .00001 / 0 | 5.00001 / 0 |
| 0 | Fail | 0 / 5 | 0 / 0 |
| -1 | Fail | 0 / 6 | -1 / 0 |

**PRC precision trap.** Using the exact negative `money_change_temp` tokens from `PRC_50s_New.txt:944,1158,1507` at 20 D in NIC, Full left 14.99999 for `-0.500001` and 10.99999 for `-0.900001`, no debt. Thus 652 would charge 5.00001 and 653/656 would charge 9.00001 under that interpretation, not the TSV decimals. Disabled left 20 and no debt. This tests literal parsing and posting, not PRC tree reachability or intended pricing.

**AI focus controls.** The second overlay gave NIC and SWE one focus each, country score 10000, `ai_will_do` factor 100, cost 2 (ten days displayed), ready flag and raw `currentMoney > 5`. Both had two deliberately different `add_money_with_tooltip_effect` debits: 5 at selection, 1 at completion, with adjacent logs. No production selection row has this extra completion debit. NIC used defaults like 346/637–640; SWE used both overrides like 582–587/626.

| Observation | Full | Disabled |
|---|---|---|
| AI selection 24 May, SWE then NIC | Each 20 to 15 immediately, debt 0 | Each stayed at 20, debt 0 |
| Fixture set both to zero that evening; SWE completion 1 June | Cash 0, debt 0 to 1 only at completion | Cash and debt stayed 0 |
| NIC through day 35 | No completion | No completion |
| NIC restored to 20 on 11 July with scoped console input | Not repeated | `select_effect` fired again 12 July 10:00, completion 13 July 01:00, neither posted |
| Rendered NIC hover | At zero, “This Focus will cancel if the requirements are not met” and “We will spend 1.000B. 1.000B will come from loans.” Ready flag but no raw cash condition or 5 D selection price. Detail also showed completion | After completion, “No effect: the Economy Simulation game rule is Disabled.” No selection price |

The Disabled retry establishes repeated selection execution, not a second Full debit. The short interval does not prove how progress was retained. The zero pin prevents a refund inference. Different hover states are not a matched UI comparison. No real campaign choice distribution, production focus clicks, single-override PDG, Soviet bypass, scripted completion, reload, next close or multiplayer test here.

### Batch 4 approval choices

Counts are literal `cwic_change_money` / `add_money_with_tooltip_effect` / `PRC_50s_spend_money_tt` call sites, not wrapper definitions or payments per game. Baseline **421/286/2**. Independent deltas below assume replacement of that family's posting calls only. No change to Finance, shared wrappers, AI plans or unrelated content.

| Decision | Recommended | Delta | Alternative |
|---|---|---|---|
| 1. Completion | Keep 193 candidate costs compulsory where written, including external completions, conditional branches and the two Soviet completion routes. Follow FRA 817. | 0/0/0 | Require cash at start but still finance a later shortfall (same counts, changes access). Converting every candidate completion to a purchase would remove 78/115/0 but needs individual fallbacks for forced completion, time invested and benefits already delivered. Not recommended. |
| 2. Dated bypass | Keep 532 and 545 compulsory at bypass, with the corresponding benefits, not an extra charge on completion. | 0/0/0 | Waive only the bypass payments (-2/0/0); changes the cost of waiting out the date. |
| 3. Already gated starts | Convert 346, 415–418, 582–587 and 637–640 at their actual prices. Strict surplus in both modes. | -14/-1/0 | Keep legacy posts behind current checks (0/0/0); stale or forced starts can still borrow. |
| 4. Ungated starts | Give 430 and 626 the same rule at 50 D each. KMT excludes the organized crime alternative; the new gate can change the chosen branch. | -1/-1/0 | Keep credit on either (430 alone converts 0/-1/0, 626 alone -1/0/0). With only choice 3 converted: 407/285/2. |
| 5. Dormant and uncertain | Leave all 33 held sites untouched, including six EGY starts. Keep PRC source values pending an actual activation and separate price decision. | 0/0/0 | If EGY is proven live and separately approved, apply the start rule (0/-6/0, yielding 406/278/2 with 3 and 4). Repricing a PRC literal would not retire a call. |
| 6. Lifecycle and display | Use the paid-start contract below and correct owner-local English price/timing text for candidates. | 0/0/0 | Retain current cancellation and text behavior: risk a lost payment or repeated charge and a misleading price. |

**Recommended total after approval: 406/284/2** (-15/-2/0). A strict start at exact cash fails. An obligation at exact cash still pays to zero. Do not reduce a debit to match a “Million” label.

**Paid-start contract to approve.** Keep prerequisites, exclusions, flags, country existence and AI behavior. Put a live surplus test in `available` for a new order. At selection set fresh positive `cwic_elective_cost`, call `cwic_try_elective_spend` once in ROOT and read `cwic_elective_paid` immediately. Only success (including Disabled authorization without a post) records a focus-specific paid start. While paid, satisfy only the cash clause, not unrelated conditions. Never bill that same outstanding order again on restart. Consume the marker once on delivery, preserving both PDG blocks and all original effect order. Preserve foreign-existence and political invalidation rather than globally forcing continuation. No refunds or cross-focus credit. Alternative: make starts irrevocable even if nonfinancial prerequisites lapse; that can send effects to a missing target.

A refused stale selection must not grant rewards or free prerequisite progress. An effect guard alone cannot veto an engine focus completion. Require engine proof of cancellation before progress or of rejection before selection, including the existing continuation overrides. If that cannot be established, keep the affected family legacy and return for approval, not an empty completed focus. Likewise check marker lifetime on tree replacement and re-entry before adopting this design.

Use focus-owned English requirements stating strict surplus and payment **at selection**, including Disabled's no-post rule. Remove obsolete completion price repeats, not real benefits. Expose hidden completion charges and show conditional or bypass timing and shortfall borrowing where applicable. Prefer one generated breakdown on normal completion; do not edit global keys or add a second executable charge as a preview. Alternative: split informational fixes from the start migration (no count difference).

### Verification required after approval

1. Rejoin every ID to the oracle, including wrapper, payer, amount, all reward blocks and neighboring grants. Compare untouched, held, conditional and bypass paths exactly. Check counts, AI lists, English keys, BOM and line endings. Test mutations that move a charge, drop a block, allow exact starts or deliver unpaid.
2. Full and Disabled: each actual start at negative, zero, price minus .00001, exact and plus .00001. Human hover/click and AI including historical lists; deplete cash between preview and selection and after payment. Check no debt at starts, stale rejection without progress, no double debit on rapid input, cancellation, restart or tree change, no repeated delivery. Exercise PAK stance, missing MLA targets, SWE 583/584 and 587 exclusions, MLA 640 exclusion and both PDG rewards.
3. Check forced 473/567/742, both branches of 520 and 581, no-charge bypasses, each Soviet date before/on/after and completion versus bypass once only. Check early and late rewards, empty and repeated random targets, loan principal and schedule, Disabled inactivity and rendered amounts. Use fresh binary save/reload mid-focus and after delivery, then the next close. Do not infer production campaign coverage from scratch controls.

### Batch 4 implementation and runtime evidence

Implemented as approved, 2026-12-18: all six choices. Counts **406/284/2** (-15/-2/0). No Finance API, shared wrapper, shared key, AI plan or non-English change.

**Funded starts (17).** PAK 346, PDG 415–418, KMT 430, SWE 582–587, SAU 626 and MLA 637–640 share one template. `available` holds one focus-owned requirement: the paid flag `cwic_focus_paid_<focus>`, or no refusal lock and `currentMoney > price`. `select_effect`, when not already paid, sets `cwic_elective_cost`, calls `cwic_try_elective_spend` once and sets the paid flag only on `cwic_elective_paid = 1`; otherwise it sets `cwic_focus_refused_<focus>` for 7 days. The last `completion_reward` clears the paid flag; block order is unchanged (PDG keeps both). KMT and SAU gained the `available` block (50 D). The old cash gates and their tooltips were removed.

**Required beyond the approved text (needs sign-off).** Scratch probes showed that `continue_if_invalid = yes`, alone or with `cancel_if_invalid = no`, completes a refused start, and that `cancel_if_invalid = no` alone pauses it and later completes it unpaid without rerunning `select_effect`. The overrides were removed from PDG, SWE and SAU, whose `available` contains only the cash clause. A refused start whose cash recovered in the same tick also completed unpaid; the 7-day refusal lock makes the engine cancel it within 1–2 days, discarding its progress, and blocks reselection until expiry. Cost: a legitimate retry after refusal waits 7 days.

**Text.** Eight new `<OWNER>_focus_start_cost_<P>_tt` keys state strict surplus, payment at selection, the 7-day retry, no second charge on resume, no refund and Disabled's no-post rule. Removed completion repeats: PDG `spend_50/200_billion_now_TT`, MOR 473 `spend_250_TT`, SAU 635 `spend_500_billion_now_TT`, MLA 469–472 `sov_minus_100_bil_tooltip`. `fin_sov_aid_tt` and `FIN_tyollisyystyot_desc` now show their hidden completion charge and borrowing. Soviet 532/545 text is unchanged (the Finance line shows loans); the undefined DOM 391/395 keys are a content issue, left alone.

**Offline.** `ordinary_finance_census.py --compare` rebuilds each funded focus from the oracle, checks the 228 kept sites (including the six held EGY starts) byte-for-byte, the text removals and the English multiset diff, one BOM and ASCII; it rejects 20 script mutations (inclusive gate, no lock, double spend, unpaid flag, flag not cleared, reordered blocks, override kept, …), a held-EGY edit and 7 localisation mutations.

**Scratch probes (not production).** Default invalidation cancels a refused start within 1–2 days and the refused-then-paid start completes later than an idle control (no free progress); after an invalidated cancel a legacy restart posts again, while a paid flag makes the restart free and survives cancel and `load_focus_tree`.

**Production runtime.** `focus_finance_runtime.py build|check` (start SWE, 1949, real trees and prerequisite chains, AI plans per host). Full and Disabled fresh to day 62, binary checkpoint on day 6 reloaded as human SWE past the 1 June close (~250 days); `check --mode enabled|disabled` OK on both.

| Case | Full | Disabled |
|---|---|---|
| SWE 583 at −1, 0, 24.99999, 25 | never started | never started |
| SWE 583 at 25.00001 (URG) | paid to .00001, delivered day 51, flag cleared | started, cash 25.00001, delivered |
| PDG 415 (POR) 50.00001, cash pinned to 0 while running | paid once; both completion blocks fired | started without post; first block |
| PAK 346 (ECU) stance mid-order | cancelled by day 5; resumed with cash 0, no second charge; delivered day 60 | same, no posts |
| KMT 430, MLA 639, SAU 626 | paid once, delivered | no posts, delivered |
| MLA 640 after exclusion, SWE 587 after 584 | never started at 100 D | never started |
| Reload mid-order | no second charge in the order window; flags consumed | same |
| Human SWE, paused, console cash | 25: red cross, no Shift+Click start, two Shift+Clicks do nothing; 25.00001: green tick, two Shift+Clicks start once, Budget 0.0B, debt unchanged | 25: refused; 25.00001: one start, Budget 25.0B, debt 0 |

Prerequisite `PAK_Afghan_Relations.1` set `Hardline_Afghanistan_Stance` in an earlier run and correctly made 346 unavailable with cash untouched. Debt movements on hosts at 1 June are the monthly close on pinned cash, not focus posts.

**Not covered.** Stale-refusal is proven only in scratch probes (production cannot be forced into it without editing). MLA target loss, multiplayer, every focus by hand, forced 473/567/742, PDG 416–418, the Soviet date routes and the DOM branches were not run; the compulsory paths are byte-identical to the oracle. Checkpoint loads log binary-parser noise ("Invalid level", "Malformed token") from the test save only; no focus or fixture script errors.

## Phase 2B ordinary spending: batch 5 compulsory events

Approved and implemented 2026-12-19. Thirty event postings the census classes compulsory (`ordinary_finance_census.py --rows --batch 5`).

| Group | Rows | Decision |
|---|---|---|
| Single-option events (US 80s MIL focus 15/16, KMT .11, PRC .164, Diem 70/76/79, CD_Nhiep 4/6/9, FUL FireWater and Militarize, SchuDeath.8, four flavour news events) | 19 | Kept compulsory: exact cash pays to zero, a shortfall borrows, Disabled posts nothing. `sov_ibm_purchase.1` (200 D) and `sov_comp_purchase.1` (400 D) are dormant (their `.0` senders have no caller) and untouched, duplicate "Spend" lines included. |
| Tiered, every option pays (CIA_SYRIA.11 3/10 D, CIA_IRQ80.3 2/20 D, Gehlen.59 30/50 D) | 6 | Kept compulsory; the cheaper option is always offered. |
| Misclassified: another option receives money (KMT_50s_Mainland.25 a −190 / b −300 / c +50; sov_jvs.5 a −45 / c −10 / b +5; Ollenhauer57.4 b −5 / a +10) | 5 | Batch 3 rule: `trigger = { check_variable = { currentMoney > D } }`, an English cost line, one `cwic_try_elective_spend`, the original effects previewed and run only when paid, otherwise the receiving option's body verbatim. |

**Text.** USA80.16.a no longer calls the undefined `minus_50_bil_tt`; CIA_SYRIA.11 options read "3 Billion" and "10 Billion", the amounts charged.

**Counts 406/284/2, unchanged.** Five wrapper debits are retired, but each unpaid branch repeats its receiving option, adding five wrapper receipts. The census still labels these five rows "every option pays" because its classifier counts receipts as payments.

**Offline.** `--compare` rebuilds the three events and `USA80.16` from the oracle with the batch 3 template, checks the cost lines and Syria labels and keeps every other row; mutation tests cover a missing or inclusive gate, a reprice, a missing or double spend, a lost grant or a paid outcome in the unpaid branch, the restored key, a migrated obligation and a gated flavour event.

**Runtime.** `receiving_event_runtime.py build|check`, start SOV 1949, checkpoint 3 June, Full fresh and human reload `check OK`; Disabled fresh correct.

| Case | Full | Disabled |
|---|---|---|
| AI at exactly the cheapest price (SOV 10, CHI 190, WGR 5) | paying options hidden; b/c/a taken: +5/+50/+10, Dalian to PRC, BGS +.015, no debt | same, no posts |
| Human sov_jvs.5.a at 45.00001 | hover shows the cost line and the 45 D Finance preview; one click: cash .00001, Dalian administered, 610 to MAN, debt 0 | cash 45.00001 unchanged, same outcome |
| Human KMT_50s_Mainland.25.a clicked after cash fell to exactly 190 | no post, option c: +50, education unchanged | not run |
| Ollenhauer57.4 at exactly 5, timeout | only option a visible; timeout took a: +10, BGS +.015, no debt | not run |

SOV's unchanged `sov_jvs.4` (scheduled at startup) posted its own 30 D in both modes' windows; it is not a batch 5 row. The Disabled human reload was cut short after the paid Dalian answer by request. Not covered: the paid paths of KMT .25 b, sov_jvs.5.c and Ollenhauer b in game (the compare proves they share the template), multiplayer.

## Phase 2B: IC_Influence investments hardened (still hidden)

Approved 2026-12-19: keep `FORIEGN_INVESTMENT` hidden (`visible = { always = no }` unchanged), fix the payment path, foreign targets only, cancel delivery if the target changes owner, human only (GUI `ai_enabled = no`, no weights), prices unchanged (base 5/10/15/20 × development multiplier 1–2.25).

- **Quote per buyer.** The state click in `influence_scripted_gui.txt` no longer saves the global `Investment_State`. It copies the target's development, multiplier, the three durations and the four prices (`cwic_inv_price_5/10/15/20`) onto ROOT; a country click clears `cwic_inv_mult`.
- **Gate.** Each `Invest_in_*` `available` replaces the always-false `current_investment_state_scope > 0` (stored state IDs are negative) with a nonzero test, a set quote, a foreign-owner test, a stale-quote test (target `state_development` equal to the quoted level) and `currentMoney > cwic_inv_price_<base>`; slot, development and building-slot checks are unchanged.
- **Payment.** `complete_effect` stores the target's owner, sets `cwic_elective_cost` to the quoted price, calls `cwic_try_elective_spend` once and fills the first free slot only when paid, with the quoted duration and owner. No `cwic_change_money`; Disabled authorises without posting.
- **Delivery.** Each of the 120 slot missions adds its building only if the target's owner still equals the stored owner; otherwise the order lapses with no building and no refund.
- **Text.** `MD_influence_l_english.yml` gains the foreign, stale-quote and four cost requirements (strict surplus, paid on order, no credit, no refund, no delivery after an owner change, Disabled rule).
- **Counts.** 12 literal calls retired: 394 literal `cwic_change_money` / 284 `add_money_with_tooltip_effect` / 2 `PRC_50s_spend_money_tt`.
- **Offline.** `ordinary_finance_census.py --compare` rebuilds both files and the English from the `64710ea523` oracle and requires both category files unchanged; `test_compare_rejects_unsafe_investments` rejects a positive-ID gate, own targets, a wrong or inclusive price, a global-target price, slots outside the paid branch, a kept legacy debit, an unchecked owner, the global target restored, an uncleared quote, a shown category and a wrong cost text.
- **Engine probe, 2026-12-19.** Scratch overlay, 1949 hands-off USA, Full and Disabled, disposable bwrap profile (inode checked, Gotterdammerung active). The production state-click, `Invest_in_Factory` `available`/`complete_effect` and `FACTORY_Investment_Slot_1` timeout blocks were extracted verbatim and run on FRA state 16 (development set to 2, three extra slots). Quote: multiplier 2.25, price 22.5 D, long duration 312 (ROOT-prefixed writes work). Exactly 22.5: unavailable; 22.50001: available. Full purchase left .00001 with debt unchanged; Disabled kept 22.50001; both activated slot 1 with duration 312 and the stored owner. USA's own capital: unavailable. Development raised after quoting: unavailable; restored: available. Delivery with the owner unchanged added one civilian factory (8 to 9); after transferring the state to ITA the delivery added nothing (Full). No overlay or production script errors. Not covered: a real GUI click and a natural mission timeout (the timeout body was called directly), binary reload, the other eleven types (same generated template, `--compare` checks them). Un-hiding still needs separate approval.

## Phase 2B paired transfers

[Oracle inventory](economy_finance_trade_inventory.md#phase-2b-paired-and-imposed-transfers), fresh campaigns only. The 56 legs were 43 literals and 13 wrappers. Eight literal and two wrapper debits now use `cwic_try_elective_spend`. The remaining 35 literals and 11 wrappers include the receipts. Mod totals: 386 / 282 / 2 (literal / tooltip / PRC). `ordinary_finance_census.py --compare` composes the transfer changes with earlier whole-file comparisons against `64710ea523`. Mutations cover prices, PP, fallback, imbalance, missing parties and changes to preserved postings.

### Engine evidence, 2026-12-19

Disposable 1949 USA hands-off overlay. The probe extracted production effect bodies, not copies of the expected oracle transformations. On day two it seeded cash, PP and membership, ran both sides in the same tick, then checkpointed to a binary save. The League fixture made USA the member target and ENG the host. Each launch used a private HOME, verified profile mount and inode, read-only Steam and active Gotterdammerung.

- Full: `SOV_156_projects` at .3 D and 10 PP, then .31 and 9 PP, moved nothing. At .31 and 10 PP it left .01 and 0 PP, PRC 1 → 1.3. The compulsory China focus at .3 left zero; at .1 it added .2 debt and one schedule row. PRC ended at 1.9.
- Full: `CCC_Unification_Choices.1.a` at .1 D and 75 PP took the Low fallback (100 PP, CCC unchanged); .11 and 75 PP left .01 and zero PP, CCC 1 → 1.1.
- Full: with no other member, action 14 and .92.b left 1,001 untouched. With ENG, FRA and CAN at 500 each, the vote raised USA to 1,501 and left 333.33334, 333.33334 and 333.33332. The gift at exactly 1,000 took the refusal (+5 badboy). At 1,001 it left 1 and raised the three balances to 666.66667, 666.66667 and 666.66666 (−5 badboy). Both splits left zero residue.
- Disabled: PP and badboy followed the same branches. Both Soviet payments, the compulsory shortfall, VIE and the League left seeded cash unchanged on both sides and added no debt or schedule rows.
- The 25 May binary save in each mode reloaded with identical next-day probe values, including all five recipient balances and USA cash, debt and schedule count. No second transfer fired. Both continued past the June close. These were hands-off starts and human USA reloads, not deterministic replays: Full USA cash on 3 June was 7.54549 fresh and 7.55840 reloaded. Disabled kept 1,001 in both. The probe did not exercise natural decision clicks, option selection or every focus reward. The script guard flagged 34 pre-existing character references in WGR and VIE, not new transfer commands.

## Phase 2B loans, restructuring and intervention

[Site inventory and policy](economy_finance_trade_inventory.md#phase-2b-loans-restructuring-and-intervention). Fresh campaigns only. `ordinary_finance_census.py --loans` reports content, automatic, opening, relief and intervention callers. `--compare` checks the new clauses against the ordinary oracle, including the Finance window and English readers. The two Finance Tab posting calls remain: 386 literals, 282 tooltip wrappers and 2 PRC wrappers. No new public Finance entry point. No content lending or trade policy change.

### Credit probes, 2026-12-19

A disposable overlay extracted production GUI and diplomatic effects and the relevant IncomeGenerator clauses. The fixtures used 1949 USA, seeded rows and rates, accelerated hands-off starts, binary saves, private bwrap profiles and headless Sway. Mount and inode checks preceded launch and evidence; Gotterdammerung was active.

- All ten bank quotes passed eligibility in Full. For a 1 D domestic quote, lowering live capacity to .9 or changing the base rate from 6 to 7 blocked confirmation. After restoring capacity to 1 and the rate to 6, unrelated Trade principal 300, cached loan total 200 and a different global lender did not affect the draw: 5 → 6 cash, 0 → 1 debt, 1 → 0 liquidity, one row and .02157 next payment. Replaying confirmation changed none of these.
- In a separate human reload, brought the restored domestic quote to the front, increased principal from 1 to 2 and clicked Take Loan. The screen showed 10 years, 6%, first payment .02 and capacity 12. Cash rose 1 → 3, debt 32 → 34, domestic debt 8 → 10, rows 4 → 5 and liquidity 12 → 10. This was a UI check, not the unchanged-checkpoint control.
- With 10 cash, changing only the listed loan's raw instalment or status blocked a stale payoff. The refreshed 10 D payoff left zero cash, credited ENG 10, and left one domestic row with 20 principal and 1.19 next service. A second, unfunded attempt did nothing.
- Four 10 D rows each paid 2 principal and .08 interest. Borrower cash fell 20 → 11.68. ENG (12) received 2.08, FRA and GER received 2 each, and the self-owned row did not refund the borrower. An initial subsidy probe found the direct qualified write left the payer unchanged even as income rose. The corrected path captures the amount before entering payer scope.
- Sponsored relief used 10 outstanding even with a stale 1 D headline. At exactly 10 the sponsor retained cash and the target retained its row. At 11 the sponsor kept 1 and the row fell to zero.
- Peg adoption failed at 5 X and the GUI refused exactly 60 PP. The decision at 6 X and 60 PP left 4 X and zero PP even when invoked twice. With .3 X, .011 inflation and .1 black-market pressure, intervention requested 1.2, paid .3, left .9 unmet and broke the peg. The next floating tick cleared all three counters.
- On the corrected Full run, the 1 D subsidy raised income by 1 and lowered ENG cash from 3.08 to 2.08. Self-sponsorship moved nothing. Soviet relief reduced domestic principal from 8 to 7.2; the resulting four rows totaled 31.2 with 8.034 next service. A separate default halved 100 to 50 with 5.45 next service. Transferring 10% left 45 principal and 4.905 service in CAN and added 5 and .545 in FRA, including the domestic subtotals.
- Disabled rejected all ten quotes, draw, payoff, sponsored relief and peg adoption. The fixture deliberately seeded debt to test refusal; those rows were not created by a Disabled draw.
- Fresh and binary reload probes matched on the first day after the save in both modes. After the June close both Full runs had 23.4 outstanding, 5.4 domestic, four rows and 8.034 service; cash differed (18.78509 hands-off, 18.82407 human reload). Disabled kept the seeded 30 outstanding and 11 cash. This checks continuity, not deterministic replay. The fixture did not play every content loan, wartime repudiation or every GUI button. All overlays and saves were removed.

## Phase 2 Trade T1–T3: requests, inferred receipts and exclusive settlement

[Contract and sites](economy_finance_trade_inventory.md#phase-2-trade-t1t3-requests-inferred-receipts-and-exclusive-settlement). Oracle `5b0869521d`. Fresh campaigns only.

### Approval, 2026-12-19

The investigation found no route-level reader: the engine exposes national `resource_imported@X` and offered `resource_exported@X` only. A receipt for a scripted request under native delivery can therefore only be inferred from the buyer's national import. Closing native access (11 ordinary, 16 subject and 474 targeted quantity terms) or retiring compensation while native routes still lend CIC would remove treaty benefits or factories, so that work stays in T4. CG `*_promised` counters never fell, permanently shrinking sellers for the automatic buyer. The raw buyer and the PRC→KPA focus ignored the seller-side embargo flag.

Approved (all recommended defaults): T1–T3 on the 12 scripted sites only, legacy valuation for the unattributed native remainder; one access gate; CG promises released at the second close or on closing; attribution in request order with close after one empty close, lost access or 12 closes; public incidence; D only at e = 1 with `BasePrice / 1000` locked at submission; five-place billing with a per-request carry; targeted and subject cost terms stay native; arrival terms with seller transit risk; KPA pays; Disabled records and gates only.

### Engine evidence, 2026-12-19

HOI4 1.20, 1949, hands-off USA, Full and Disabled, each a fresh run to day 75 and a binary `-continuelastsave` reload of the day-20 checkpoint. Bubblewrap profiles with mount and inode verified before every launch and before taking evidence; `Active DLC: Gotterdammerung` logged; nested headless Sway (GLES2, renderD129), Xwayland :1, 1280×720, unbound game speed. `trade_runtime.py build|check` and `trade_settlement.py check` reproduce the checks.

| Case | Full result |
|---|---|
| Rounding and carry | SGP steel from USA attributed 1.33328, 2.66664 and 3 at the June, July and August closes: .00133, .00266 and .00300 D, carry .00328 then .00992. Matches the offline model. |
| Interrupted delivery | ENG's request closed unbilled at the first close after USA set the CWIC embargo flag. JAP's request (competing buyer, same seller) and KUW's in an earlier run received no steel and closed unbilled; neither was charged for SGP's deliveries. |
| Duplicate settlement | Day-12 unarmed and armed calls for three buyers posted nothing; no request settled twice in any period. |
| Insufficient funds | SGP at 0 D before the July close paid .00266 inside an operating net of −.01846; the existing deficit path drew and booked .02606 and left cash at 0. Settlement stays compulsory, like the legacy import bill. |
| Conservation | Fresh: 132 requests, 151 legs, .15980 D buyer debits = .12640 seller receipts + .03340 pending. Reload lineage (fresh prefix + reload): .15919 = .12579 + .03340. Each RCV equalled the queued receivable. Sellers that close before their buyers receive a month later. |
| Reload | Fixture-request legs after the checkpoint identical in the reload; AI CG requests diverged in quantity, as AI play did in earlier reloads. |
| FT1 | 556 June–August closes with the new `settle` row: zero failed identities and residuals. |
| Errors | No `error.log` line named the changed files, trade symbols or the fixture. |

Disabled recorded the five fixture requests and settled none in either run; no LEG or RCV rows and no FT1 closes.

**Finding, not changed:** at day 3 CAN's `trade_embargo_check` marked SGP, so the gate closed SGP's Canadian request as access lost. No script writing that entry was found; the old raw buyer would have ignored it. Investigate before T4.

**Limits.** Inferred attribution cannot say which seller delivered when a buyer has several routes for one item. The fixture called the request helper directly with real `create_import`; the content sites themselves are covered statically by the census. No human click, no 1980 run and no performance measurement. Disposable profiles, overlays, saves, logs and the compositor were removed.

### Embargo index defect and T4 approval, 2026-12-19

**Root cause of CAN → SGP.** A 1949 day-1 Full probe (verified sandbox, Gotterdammerung active) logged `trade_embargo_check^num = 0` on every sampled country. Flagged entries collapse onto the nearest integer of each country's numeric id. Two history writes cover all countries: JAP 1941 (`every_country … ^JAP = 1`) and RYU 1945. Through those two slots they flag 17 tags: JAP, SGP, NEP, BCP, TWP and MNP (slot 10790), and RYU, AST, BOT, QAT, BUT, BHU, ECU, PRU, SAU, BRU and SLU (slot 10793). CAN, ENG and FRA each flagged exactly those 17; USA flagged none because its history clears both slots. By source, the monthly UNS `cwic_sync_trade_embargoes` turns every flagged pair into a native embargo and relation block (not observed in this probe). This predates the Trade work: the old raw buyer already excluded these sellers through the buyer-side flag. 107 literal writes, 16 trigger reads in 5 files.

**T4 approved, all recommended defaults:**

1. Fix the embargo storage first, in a separate breaking commit. Use exact country-id arrays like `cwic_emb_block`, after a probe confirms that `is_in_array` on `THIS.id` is exact. Migrate all writes and reads, the sync, both diplomatic actions and the Trade gate.
2. Run an engine gate before cutting over: with native offers zeroed at source, does `create_import` still form and deliver a route, at zero free civs, with seller depletion and cancellation? If it passes, cut over atomically. If it fails, stop and return with the B12/B20 signed-modifier delivery option.
3. Positive quantity terms become named entitlements that give priority only (subject, then targeted, then ordinary). Cost terms do not change the cash price.
4. Retire compensation together with the access closure. Keep the food and nuclear refunds.
5. Pre-order affordability with a strict cash surplus for automatic and human orders replaces the 30% cap. Content imports stay compulsory.
6. Drop the SoldRatio seller credit. UNS price feedback uses settled quantities.
7. Seed a provisional coal price of 0.5, equal to food.
8. Add Trade tab request rows for the 6 raw resources and 4 consumer-goods categories through the request helper. The automation toggle becomes the optional Automated preset.
9. D only.

### T4 embargo storage fix and native-offer gate, 2026-12-20

**Embargo storage (commit `d712991171`, breaking, fresh campaigns only).** All 123 `trade_embargo_check^TAG` reads and writes in 19 files now use `cwic_embargoes`: `A.cwic_embargoes` holds `B.id` exactly when A embargoes B. Writes from another scope set `cwic_emb_t = B.id` first, then add or remove it inside `A = { }`. Old saves keep stale `trade_embargo_check` values. Engine probe (1949, hands-off USA, Full, verified sandbox, Gotterdammerung active): CAN, ENG, FRA and SGP each hold 2 entries (JAP, RYU), USA 0, SOV 3, YUG 10, JAP and RYU 184. Every pair outside JAP and RYU is a YUG/Eastern Bloc startup entry (YUG to SOV, BUL, ROM, HUN, ALB, CZE, POL and DDR, and SOV, CZE, POL, ROM, ALB, BUL, HUN and DDR to YUG). None of the 15 collided tags appears except through the JAP and RYU history writes, and USA has neither. On day 2, a CAN write of SGP through the temp-variable form raised CAN from 2 to 3 entries, SGP only. `error.log` named none of the changed files or symbols.

**Gate: does `create_import` deliver with native offers zeroed?** Same sandbox, 1949, hands-off USA, Full. On day 1 every country received the dynamic modifier `cwic_gate_no_offers = { min_export = -1 }`. On day 2, SGP ordered 3 steel and KUW 2 steel from USA by `create_import`. On day 21, USA added SGP to `cwic_embargoes` and ran `cwic_sync_native_embargo`. A control run repeated everything without the modifier. Values are `resource_exported@steel`, `resource@steel`, `resource_imported@steel` and `num_of_available_civilian_factories`.

| Day | Gate: USA export / stock | Gate: SGP import | Gate: KUW import | Control: USA export / stock | Control: SGP import | Control: KUW import |
|---|---|---|---|---|---|---|
| 1 | 6992 / 2897 | 0 | 0 | 6992 / 2897 | 0 | 0 |
| 2 | 0 / 9913 | 0 | 0 | 6992 / 2913 | 0 | 0 |
| 3 | 0 / 9913 | 0 | 0 | 6992 / 2913 | 1.333 | 0 |
| 5 | 0 / 9846 | 0 | 0 | 6996 / 2850 | 1.333 | 0 |
| 10 | 0 / 9875 | 0 | 0 | 6996 / 2883 | 2 | 0 |
| 20 | 0 / 9875 | 0 | 0 | 7030 / 2908 | 2 | 0 |
| 25 | 0 / 9881 | 0 | 0 | 7031 / 2908 | 2 | 0 |
| 31 | 0 / 9853 | 0 | 0 | 7030 / 2908 | 2.667 | 0 |
| 35 | 0 / 9841 | 0 | 0 | 7030 / 2908 | 2.667 | 0 |
| 40 | 0 / 9829 | 0 | 0 | 7030 / 2896 | 0 | 0 |

SGP and KUW logged 0 free civilian factories throughout both runs. USA logged 137 (gate) and 147 (control) on day 1 and 0 from day 2 in both runs. The day-1 value was logged in the same tick as the modifier.

**Verdict: FAIL.** USA offered 0 steel from day 2, and neither buyer received any through day 40. With native offers, SGP received steel from day 3 at zero free civs. That delivery stopped between days 35 and 40 after the day-21 embargo. KUW received nothing even in the control, so it does not exercise the gate. Zeroing `min_export` returned about 7,000 offered steel to USA's domestic pool. `create_import` therefore cannot replace native offers as the delivery path. The extra target and overlord factor variant was not needed, because USA's export was already 0. Disposable profiles, overlays, saves, logs and the compositor were removed.

Next: plan B12/B20 signed-modifier delivery; the atomic cutover does not proceed on `create_import`.

### T4 signed-delivery gate, 2026-12-20

**Method.** Fresh verified sandbox, 1949, hands-off USA, Full, Gotterdammerung active. A disposable overlay defined `cwic_sd_closed = { min_export = -1 extra_trade_to_target_factor = -1 extra_trade_to_overlord_factor = -1 }` and `cwic_trade_delivery` (`country_resource_cost_<item> = cwic_td_<item>` for the 10 traded items) and gave both to every country on day 1. Day 2: USA `cwic_td_steel` +5, SGP −3, KUW −2. Day 11: USA `cwic_td_cg_basic` +4, SGP −4. Day 21: SGP's steel pair cancelled (USA −3, SGP +3). Each write was followed by `force_update_dynamic_modifier` in its scope. A failing test at day 15 left a save; the reload leg continued it to day 40. Values are `resource@`, `resource_produced@`, `cwic_td_` and free civilian factories; `resource_imported@` and `resource_exported@` were 0 for USA, SGP, KUW and JAP from day 2 to day 40.

| Day | USA steel stock / produced | SGP steel stock / produced | KUW steel stock / produced | USA cg_basic stock | SGP cg_basic stock |
|---|---|---|---|---|---|
| 1 | 2897 / 9988 | −4 / −4 | 0 / 0 | 332 | 1 |
| 2 | 9913 / 9988 | −8 / −4 | −1 / −1 | 1107 | 5 |
| 3 | 9908 / 9983 | −4 / 0 | 1 / 1 | 1107 | 5 |
| 5 | 9841 / 9983 | −6 / −1 | 1 / 1 | 1107 | 5 |
| 11 | 9870 / 9983 | −6 / −1 | 1 / 1 | 52 | 18 |
| 12 | 9870 / 9983 | −6 / −1 | 1 / 1 | 48 | 22 |
| 21 | 9870 / 9983 | −6 / −1 | 1 / 1 | 48 | 22 |
| 22 | 9873 / 9986 | −9 / −4 | 1 / 1 | 48 | 22 |
| 40 | 9827 / 9986 | −8 / −3 | 1 / 1 | −37 | 23 |

| Criterion | Result |
|---|---|
| 1. Exact delivery | Pass. The pair shows up one day after the write, in `resource_produced@`: KUW +2 and SGP +4 on day 3 (SGP's own steel moves by 1 on days 3 to 5); the day-22 cancellation is exactly −3 for SGP. Imports and exports stay 0. |
| 2. Seller depletion | Pass. USA steel −5 on day 3 (9913 → 9908, produced 9988 → 9983) and +3 on day 22. |
| 3. Zero free civs | Exercised: SGP and KUW logged 0 free civilian factories throughout while receiving. |
| 4. Cancellation | Pass. Day 22: SGP `cwic_td_steel` 0, KUW −2, USA +2. |
| 5. CG | Pass. Day 12: SGP `cg_basic` +4 (18 → 22), USA −4 (52 → 48). SGP `cg_basic_produced_this_month` stayed 27 across the 1 July recompute; `resource_produced@cg_basic` includes the delivery. |
| 6. Reload | Pass. Days 16, 20 and 22 match the fresh run in all 24 logged rows (0 differences above 0.001). |
| 7. error.log | Pass. No line names `cwic_trade_delivery`, `cwic_sd_closed`, `cwic_td_` or `zz_sd`. |

**Verdict: PASS.** The refresh lag is one day, so the monthly allocation needs no extra record-time update. `cg_basic_produced_this_month` did not rise, so this is not CG-DOMESTIC; delivered CG still appears in `resource_produced@`, and stage 2 subtracts it from output readers. A reload into a human-controlled save opens paused behind the country intro; the leg was resumed with an XTEST click and Space.

The signed gate led to the atomic cutover in `5e178f944d`. `d7b729970b` rearranged manual orders and the native list. `70e4507202` replaced market refunds with surplus caps and reclassified open requests from current entitlements.

## T4 runtime and Trade tab verification

2026-12-20, `70e4507202`. Fresh 1949 USA, hands-off, Gotterdammerung active, separate disposable profiles under bwrap and headless Sway. The 117-test economy suite passed. `trade_runtime.py check` passed in Full and Disabled through day 75, both uninterrupted and reloaded from the day-20 binary checkpoint (12 June). The [handoff](economy_rework_handoff.md#rebuilding-the-test-environment) distinguishes binary replay from the early plaintext probes.

Full fresh buyer debits of 4.80728 D equal 2.49714 collected plus 2.31014 pending. Reload replay including the pre-checkpoint portion reconciled 4.80654 D to 2.49578 collected plus 2.31076 pending. Controlled post-checkpoint legs matched; world totals were not identical. Singapore's steel balance moved from -6 to -1 with five delivered units. The US embargo ended the affected orders without a further charge. Disabled showed no delivery or settlement and no reopened native market.

**Additional disposable probes, not part of the checked-in fixture.** Set Kuwait's pre-contract surplus to 200 each for food and nuclear materials. Singapore requested 100,000 of each. Force the normal UNS allocation on the listed days without replacing the requests. Read signed costs immediately, then stock and production the following day.

| Day | Law | Food delivered | Nuclear delivered |
|---|---|---:|---:|
| 12 | Free trade | 90 | 50 |
| 14 | Export focus | 60 | 40 |
| 16 | Limited exports | 30 | 20 |
| 18 | Closed economy | 10 | 0 |
| 22 | Free trade restored | 90 | 50 |
| 27 | Free trade, underlying supply 0 and -10 | 0 | 0 |
| 30 | Both supplies restored to 200 | 90 | 50 |

On day 14 Kuwait had 110 food and 150 nuclear materials left. Adding back 90 and 50 before applying the new rates gave 60 and 40. On day 15 Kuwait held 140 and 160; Singapore held 57 and 40 against domestic balances of -3 and 0. July billed 0.04500 and 0.50000 D; Kuwait collected 0.54500 in August.

Japan's initial challenge for French steel closed for access loss, so it could not demonstrate competition. Repeat with Britain requesting 100,000 and Vietnam requesting two against ten available. Vietnam retained class 2 as the protectorate, bilateral target entry and associated-state grants were removed in stages. On day 18 only Bao Dai's ruling trait remained: Vietnam received two, Britain eight. Changing the ruling party on day 22 removed the trait's priority: the same Vietnamese request (80) fell to class 3 and received zero; Britain's later request (81) took ten. Restoring associated-state status on day 24 restored the 2/8 split. Binary replay matched the controlled requests and July/August legs. This demonstrates country order within a class, not oldest-first. The probe manipulated the target entry directly; it did not exercise every colonial event.

**Human Trade tab, 1280×720.** A separate copy of the Full checkpoint kept clicks out of the baseline. Both views opened; both columns and bottom buttons were accessible. Wheel scrolling and scrollbar paging moved the country list. Add and remove tooltips rendered. All ten goods logged one-unit source-5 requests. After two cancellations the other eight survived a local binary save and reload. Removing them returned all counters to zero; another minus click did not go negative. A new steel order delivered one and billed 0.00100 D in August. A basic-goods order from France got zero and closed short (2) without charge. Acceptance is not guaranteed supply. No matching trade or probe errors were found in the inspected logs. No other resolution, long-run balance or 1980 result is implied.

## Phase 2 exit assessment

**Open as of 2026-12-20.** Compare [spec §10](economy_industrial_capacity_spec.md#10-implementation-sequence-and-file-scope) with §§2–3 and §9. T4 supersedes the spec's description of native settlement, not its outstanding acceptance requirements. Do not start Phase 3 on the strength of the delivery test alone.

| Requirement | Evidence and work still needed |
|---|---|
| Units and Finance | Public D postings reconcile at locked prices. Agree the price base, D/X conversion, public versus private incidence and treatment of clearing or aid. A domestic debit is not FX settlement. |
| Commitments and balance of payments | Strict automatic affordability is a point-in-time check. Demonstrate available versus held cash and FX across competing orders, cancellation, shortfalls and reload. Reconcile posted receipts, intervention, service and other reserve movements to opening and closing FX by cause. [Stage 1](#commitments-and-balances-stage-1-measurement-2026-12-21) measures all of this and names every FX cause; [stage 2](#commitments-and-balances-stage-2-live-cash-rules-2026-12-21) enforces available cash. Trade and private trade now move live FX ([FX stage 2](#fx-earnings-stage-2-trade-and-private-pools-live-2026-12-21)), as do foreign loans and aid ([FX stage 3](#fx-earnings-stage-3-loans-and-aid-live-2026-12-21)); new orders also need available reserves ([order limit](#orders-need-reserves-2026-12-22)). |
| Supply and orders | Monthly allocation caps deliveries, honours access and supports manual cancellation. Trade obligations of a vanished buyer or seller pass to the annexer or are written off ([succession](#re-matching-cost-shadow-ledger-and-trade-succession-2026-12-21)). [Firm reservations](#firm-reservations-2026-12-23), [resource rights](#resource-rights-2026-12-23) and [import controls](#import-controls-2026-12-25) are live. |
| Physical delivery and transport | Zero-free-civ receipt, seller depletion, cancellation and embargo have evidence. [Traced inputs](#delivered-and-lost-inputs-in-production-2026-12-22) reach production lines and a CG recipe, and only arrivals count; open: lines and CG recipes can use the same units, and basic and durable goods keep half their output without inputs. Establish reliable land/sea, port and convoy signals or an agreed aggregate model; specify disruption, freight, insurance and loss incidence. The [transport model](#transport-proposal-2026-12-22) is approved and its [logging run](#transport-logging-run-2026-12-22) is done. [Freight and the convoy pool](#freight-and-the-convoy-pool-2026-12-22) and [losses, the war-risk premium and lost ports](#losses-the-war-risk-premium-and-lost-ports-2026-12-22) are live. |
| Both player views | Manual controls work, and a refused manual order states its cost and the short balance ([evidence](#reserve-rules-at-both-starts-refusal-messages-and-natural-campaigns-2026-12-22)). The [order list and Reserves page](#imf-cap-working-balance-and-player-views-2026-12-22) now show seller, locked price, ordered and delivered units, next bill, held and free balances, payments due and months of cover. Orders show their route and freight rate; closed orders leave no history. Log reason codes alone do not satisfy this. |
| Regression and calibration | Exercise real content, insufficient funds, interruptions, expiry, handover and duplicate settlement across both bookmarks and reloads. Agree AFK duration and measures before testing price feedback and starvation. Do not treat a hands-off run as a delegation test. |

Decide units and settlement terms first, then the transport and reservation contract. Reuse the existing order identity and one posting path. Equipment procurement, new aid and credit agreements belong to Phase 3; the full commodity catalogue and bloc system are not Phase 2 prerequisites.

## Monetary accounting policy (approved, not implemented)

Approved 2026-12-20 and implemented by 2026-12-22 through the later sections on commitments, FX earnings and [orders](#orders-need-reserves-2026-12-22). Where they differ, the later sections apply. Existing numerical balances and thresholds are preserved.

- One raw treasury point is one country-specific domestic unit D. One raw `CWIC_fx_reserves` point is one international settlement unit X. GDP is annual real output; divide by 12 once for monthly bases.
- The initial exchange rate is 1 D/X at both bookmarks, a compatibility normalisation rather than a historical parity. The international commodity quote is the existing `BasePrice / 1000`, with no second division.
- Settle at five decimals with residual carry. The proposed 0.001 settlement tick is rejected: it makes cheap goods free.
- Public incidence is retained for now. Private trade and exchange-rate dynamics are deferred.
- Domestic and external postings describe one transaction in two accounts, not two treasury charges. Holds are not payments: distinguish posted, committed and available D and X.
- No domestic borrowing to manufacture FX. Hard FX constraints will eventually apply to new commercial commitments, but are not enforced until calibration and commitment tests are complete.
- Existing compulsory obligations and politically labelled aid need explicit treatment. Restricted bilateral clearing must not become fungible reserves.

## Shadow FX and raw purchasing experiments, 2026-12-20

All arms were disposable overlays: Full, hands-off USA, four monthly closes (1949 days 10/40/71/102, 1980 days 32/60/91/121), binary checkpoint on day 45 with the reload continued as human USA. Reload lineages reconcile independently; AI behaviour after the reload is not comparable with the fresh campaign. FX was computed offline from CWIC_FT1 and CWIC_TR1, with no game postings.

**Shadow FX (production baseline).** 1949: 183 requests, 0.24315 X paid, 0.22195 collected, 0.02120 pending; minimum import cover 217.39 months. 1980: 188 requests, 0.29822 X, 0.28896, 0.00926; 309.39 months. Every request was source 2 (automatic CG): the raw buyer then ran only for humans with `trade_automation = 2`, and only inside an export calculation that also ran at startup and resync. Peg intervention and off-cycle reserve deductions dwarf trade payments.

**First comparison (A–D).** A baseline, B quoted AI raw deficits without ordering, C monthly AI raw orders, D the same with open undelivered orders netted from demand and the face value of open orders netted from cash. Aggregate negative raw balances after the fourth allocation fell from 1673/3194 (A, 1949/1980) to 70/1126 (D). Buyers chose the largest seller independently, so the USA supplied 100% of settled raw quantity in 1949 and 96.48% in 1980; in May 1980 buyers proposed 1,612 food units against 387 quoted at the USA while about 719 units of world food capacity went unused.

**Second comparison (D–H).** E keeps one seller per order but matches against a shared ledger: each seller's allocation basis (resource plus its own signed delivery, floored at zero, food and nuclear at the export-law share) less every open request expected to stay open, built the day before each close and reduced by each new order. Buyer demand counts only unallocated own orders as pending and corrects for same-day reallocation. F adds up to six sellers per order, largest remaining first. G is F with proportional largest-remainder allocation within each class and seller; H is D with G's allocation.

| 1980 fresh | D | E | F | G | H |
|---|---:|---:|---:|---:|---:|
| Food deficit after fourth close | 1118 | 700 | 448 | 443 | 1147 |
| of which accessible unused capacity | 1118 | 628 | 225 | 225 | 1147 |
| Food delivered / free supply | 584/1302 | 1003/1304 | 1240/1304 | 1239/1302 | 577/1304 |
| Food sellers | 5 | 30 | 95 | 95 | 5 |
| USA share of raw supply | 94.8% | 79.4% | 70.3% | 70.2% | 95.0% |
| HHI | 9000 | 6341 | 4979 | 4965 | 9041 |
| Countries short of food at every close | 58 | 4 | 3 | 3 | 69 |
| Short closures, source 1 | 115 | 0 | 0 | 0 | 0 (294 partial) |
| Ordinary-class fill | 81.8% | 100% | 100% | 100% | 65.0% |
| Final food price | 0.6155 | 0.5850 | 0.5424 | 0.5426 | 0.6106 |

In 1949 US surplus covered almost everything and every arm settled 100% with the USA; the ledger arms cut short closures from 31 to 16 or fewer and repeated losers from 15 to at most 1. About half of F's remaining 1980 food shortage had no accessible capacity left. Proportional allocation does not create supply: on overbooked matching (H) it turned closures into persistent partial fills and starved more countries. Under ledger matching it changed nothing measurable. All 20 lineages reconciled with `trade_settlement.py`; no exporting seller went negative; buyers kept receiving after turning positive by 59–466 units in every arm. Close-day wall time stayed within run-to-run spread (1.52–1.82 s). E–G placed orders after settlement, which left each request's first delivered month unbilled (1,708–2,741 units); D and H, ordering before settlement, billed all but 0–20 units. Production orders before settlement.

**Production change (approved 2026-12-20).** `cwic_auto_import_native` is the single raw purchasing owner, called from `ic_calc_trade_exports` before settlement, only in an armed close, once per 20 days, for AI countries and humans with `trade_automation = 2`. It builds the F ledger lazily at the first purchasing close of the day (`cwic_tpu_<item>`, snapshot `cwic_tpx_<item>`) and buys each deficit from up to ten allowed sellers. Cash stays strict against cash less open-order face value. Class-ordered allocation, embargoes, export caps, prices, CG purchasing and settlement are unchanged. Runtime: the Full fixture passed fresh and after binary reload with 304 source-1 requests and settlement reconciled (fresh debits 8.35304 D = 5.22089 collected + 3.13215 pending); Disabled passed with no source-1 request. The fixture's random ENG subject now excludes its own buyers.

**Production measurement, `7870acbfe7`.** Same four-close windows and day-45 reloads, production files plus logging only. All four lineages reconciled; no seller went negative; physical allocation and billing differ by 0 (1980) and 8 units (1949, the window edge).

| | 1949 | 1980 |
|---|---:|---:|
| Source-1 requests | 333 | 462 |
| Negative raw balances after fourth close | 87 | 447 (all food) |
| USA share of raw supply / HHI | 100% / 10000 | 69.1% / 4813 |
| Food sellers | 1 | 95 |
| Food delivered / free supply | 396/1494 | 1240/1303 |
| Raw / CG payments (X, shadow) | 5.38155 / 0.24782 | 7.46405 / 0.29763 |
| Minimum import cover, months | 85.7 | 53.9 |
| Final food price | 0.6038 | 0.5190 |
| Close-day wall time | 1.53 s | 1.56 s |

1980 matches arm F. World food delivery reached 95% of free supply, so the remaining 447 units are structural; the per-buyer reachable sums overcount the same 63 spare units. Only 6 of 376 buyer-item orders used all ten sellers. No shadow FX shortfall. No natural nuclear-materials deficit occurred in either bookmark, so nuclear scarcity needs a labelled controlled fixture.

**Controlled nuclear scarcity fixture (not natural demand).** Disposable overlay on `5aa9ba3206`, 1949 Full, hands-off USA, day-45 binary reload. Day 2: a dynamic modifier gave SGP, KUW, JAP, ITA, SWE, ARG, EGY and TUR a nuclear-materials cost of their own surplus plus a quarter of world exportable supply (442.05), so each had a deficit of 111–114 and demand was about twice capacity. Day 25: Canada, the largest exporter, moved to closed economy; day 60 back to export focus. Fresh and reload matched; settlement reconciled.

| Allocation | Capacity | Delivered | Canada | SWE | ITA | TUR | ARG | EGY | SGP, KUW, JAP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| June | 441.2 | 429 | 140 | 111 | 111 | 111 | 94 | 2 | 0 |
| July (Canada closed) | 300.8 | 290 | 0 | 0 | 111 | 111 | 66 | 2 | 0 |
| August (restored) | 444.4 | 432 | 140 | 111 | 111 | 111 | 97 | 2 | 0 |
| September | 428.4 | 416 | 140 | 111 | 111 | 95 | 97 | 2 | 0 |

No seller delivered above its law share of the allocation basis, no seller went negative, and the closed law removed Canada's capacity at the next allocation. Sweden's Canadian order received nothing in July, closed short in August and was replaced in the same close. **Defect under scarcity:** buyers that match earlier in the close keep their open orders, so the ledger is already committed when later buyers close. SGP, KUW and JAP never placed an order in four months and EGY got 2. Proportional allocation would not help, because no seller is oversubscribed. A remedy has to ration at matching.

**Rationed monthly re-matching (approved 2026-12-20).** `cwic_trade_purchase_world` now runs in UNS's monthly block immediately before `cwic_trade_deliver_world`; buyer closes no longer order. It zeroes every open source-1 row of AI and automated buyers (those rows close short, unbilled, at the owner's next close), builds the ledger from the remaining commitments, and sets each buyer's need per item: its balance without signed deliveries, less expected deliveries from its other rows. Pass 1 orders need × min(1, world uncommitted capacity / world need); pass 2 tops up from capacity still unclaimed. New rows are recorded outside the close at age 0, so their first allocation is billed by both buyers that close before UNS and those that close after it.

| Same windows, fresh | Previous owner | Pass 1 only | With top-up |
|---|---:|---:|---:|
| 1980 raw shortfall after fourth close | 447 | 568 | 478 |
| 1980 food delivered / free supply | 1240/1303 | 1145/1304 | 1240/1304 |
| 1980 food sellers | 95 | 68 | 95 |
| 1980 countries short of food at every close | 3 | 25 | 9 |
| 1949 raw shortfall after fourth close | 87 | 14 | 13 |
| 1949 minimum import cover, months | 85.7 | 81.2 | 86.8 |
| Close-day wall time, 1980 / 1949 | 1.56 / 1.53 s | 1.68 / 1.65 s | 1.72 / 1.60 s |

The nuclear fixture with top-up gave six buyers 53–54 in June and August and 36 each in July; SWE took the top-up (79–82), JAP received 27–28 outside July: the 1949 history embargo (`JAP - Japan.txt`, lifted only by the USA and Ryukyu) left the USA as its only seller, and unrestricted buyers earlier in country order had already drawn US capacity. Canada's closed law, caps and seller balances behaved as before, and fresh and reload matched. The Full fixture passed fresh and reload; all natural lineages reconciled with no unbilled first months. Re-matching raises source-1 request churn (about 1,780 requests and 926 zero-quantity closures in four 1980 closes).

**Restricted access first.** The rationed pass now runs twice: first for buyer-items whose allowed sellers hold less than half of world uncommitted capacity, then for the rest, before the top-up. In the nuclear fixture JAP received 53, 36, 54 and 52 like the other buyers, fresh and reload. Natural 1980 (food shortfall 439–446, 95 food sellers, 9 countries short at every close) and 1949 stayed within run-to-run spread of the previous version; close-day wall time 1.76 s (1980) and 1.71 s (1949). Full and Disabled fixtures passed fresh and reload.

## Re-matching cost, shadow ledger and trade succession, 2026-12-21

**Re-matching cost.** Production files plus logging, hands-off USA, 368 days from each bookmark. Wall time is the median close with the recorder off.

| | 1949 | 1980 |
|---|---:|---:|
| Median close-day wall time | 1.690 s | 1.763 s |
| Source-1 requests per year | 3,233 | 5,151 |
| Zero-quantity closures per year | 2,721 | 4,385 |
| Peak open request rows | 638 | 1,002 |
| Requests repeating a buyer-seller-item | 95.3% | 81.5% |
| of which same quantity and price | 4.4% | 8.0% |
| Request arrays in the save, day 45 -> 368 (bytes) | 262,666 -> 254,912 | 249,123 -> 349,720 |
| CWIC_TR1 log per year | 1.05 MB | 1.62 MB |

Rows are closed, not accumulated, so the save does not grow with churn. Keeping a standing order would not save much: few repeated requests keep the same quantity and price.

**Shadow ledger (`660458d31a`).** With the finance recorder on, allocations (`CWIC_M1;ALLOC`) and manual reductions (`CWIC_M1;SUB`) are logged, and `trade_settlement.py ledger` replays locked-price D and commercial X positions per close across binary reloads. It reports interrupted allocations and outstanding ones (`overdue` once a later close has passed) separately from balanced legs. It charges no reserves. In 1980 all 32,401 allocated units were billed. In 1949 the only unbilled allocations belonged to annexed buyers.

**Annexation defect.** PDG (annexed by GRE, 9 June) and SIK (PRC, 20 November) left 0.01100 D and 0.01257 D allocated but unbilled: 19 units, 0.02357 D in the fresh run, and 16 units, 0.01980 D in the reload lineage. The vanished tags kept their rows (PDG 2, SIK 4), and a release would have resumed them. Billing used `cwic_trq_dlv`, which the next allocation overwrites, so the unbilled quantity of a row nobody closes is lost. The `on_annexed` cleanup in `CWIC_save_cleanup_on_actions.txt` is not a vanilla on_action and never fires. It is left unchanged because it belongs to debt and spheres.

**Approved policy (trade only).** The annexer inherits delivered but unbilled goods. Undelivered orders are cancelled free and standing orders are not transferred. A billed delivery is never charged again. Uncollected seller receivables pass to the successor. An obligation whose buyer and seller become the same country is extinguished. Without a successor the loss is written off explicitly. A released country starts with no stale orders or claims. Request ID, locked price, carry and the single posting path are kept, with no compensation, second charge or manufactured FX. Debt, spheres, annexation content and AI are unchanged. An inherited or repointed obligation whose route is closed at billing follows the access rule: it closes unbilled with reason 1 and the ledger reports it as interrupted.

**Implementation.**
- `cwic_trq_due` holds each row's allocated but unbilled quantity. Every allocation adds to it, and the close bills and clears it.
- `cwic_trade_succession` runs on the vanished country from `on_annex` (ROOT = annexer, Full only). A monthly UNS sweep before purchasing catches countries that vanished without the hook, and resolves them with no successor.
- Each row bought or sold by the vanished country is then resolved once. A row with nothing unbilled is cancelled. An unbilled purchase is inherited as a terminal row (quantity 0, no flow, same ID, price, carry and promise released). An unbilled sale is owed to the successor (repointed). Rows the successor would owe to itself are extinguished, and without a successor they are written off.
- Terminal rows are billed at the payer's next close and close with reason 4. A row whose seller no longer exists closes with reason 5, unbilled.
- Receivables (`cwic_trade_receivable`, `cwic_trade_rcv_raw`, `cwic_trv_<item>`) move to the successor or are written off. The vanished country's signed deliveries are zeroed. The manual minus skips terminal rows.
- `CWIC_TR1;SUC` BEGIN/ROW/REC/END records the actions. `trade_settlement.py` checks each one against the request and the queued receivable, and includes written-off amounts in both identities.

**Overlay evidence.** Disposable overlay, 1949 and 1980, hands-off USA, fresh runs and binary reloads before and after the successions. No script errors.

| Case | Result |
|---|---|
| PAN annexed by MEX between allocation and billing | Steel 3 and a partial aluminium order (1,816 of 1,000,000) inherited and billed by MEX in July, reason 4; zero-delivery chromium cancelled |
| RYU (closes after UNS, already billed) annexed by PHI | Cancelled, no second charge |
| KUW annexed by SAU | SGP's unbilled oil billed to SAU in August; KUW's 0.00300 receivable moved and collected once |
| BOL and NIC to PAR, JOR and LIB to ISR (same day) | Repointed or inherited, then extinguished; no charge |
| HON -> GUA -> ELS; LEB -> SYR -> TUR (last-state transfers); AFG -> RAJ, then PER -> TUR | Same request ID through two successions, billed once by the final payer; an inherited row repointed to the seller's heir |
| COS annexed by DOM, then USA embargoes DOM | Closed unbilled, reason 1, reported as interrupted |
| ECU annexed by COL on the 1st, after that day's allocation | Inherited, billed in September |
| IRQ vanishes with on_annex suppressed | YEM's IRQ oil closed with reason 5; the August sweep wrote off four unbilled rows and 0.00300 receivable, cancelled five and released 19 CG promise units |
| Repeated succession calls; PAN and IRQ released | No effect; released countries exist with no rows, receivable or delivery |

`on_annex` fired for `annex_country`, for `transfer_state_to` of the last state (ROOT = receiver) and for a natural 1980 peace-conference annexation (YEM-NDF). Forced DOM-HAI and ECU-HAI conferences ended without annexation, and civil-war end was not exercised. Natural 1949: PDG's 6 oil and 2 aluminium were billed to GRE in July (0.01100 D). SIK's 9 units passed to PRC on 9 December, too late to be billed inside the window. In the reload lineage VIE annexed NLF in August, the previously unconfirmed disappearance, and was billed for its 12 units in September; PRC was billed for SIK's 12 units in December. 1980 had no trade succession. Every lineage had no overdue unbilled allocation and reconciled debits to receipts plus pending and written-off receivables. Close-day time with the recorder on was 1.57 s (1949) and 1.74 s (1980), and annexation and sweep days showed no spike.

**Release debt residual (fixed).** In one reload lineage released PAN's first close showed a 0.00001 D debt residual in CWIC_FT1. `cwic_compact_debt_arrays` dropped rows under 0.001 D without updating `currentDebt`, after a vanished country's debt moved or the Finance creditor list refreshed. Compaction now rebuilds `currentDebt` and `domesticTotalDebt` together. A controlled 1949 run reproduced five residual closes (up to 0.00050 D); with the fix there were none. The succession fixture (fresh and binary reload) and the Disabled fixture passed.

**Debt of vanished countries (approved and implemented).** `cwic_transfer_state_debt` valued each moved state at the lower of its old and new output, so a less productive annexer left debt on the dead tag, and a release brought it back. In natural 1949 play CCC kept 4.87 of 6.27 D after VIE annexed it. Now the owners of a vanished country's states inherit all of it, split by the states' old output. If the country had capitulated or was at war with its annexer, all of it is repudiated. Transfers from surviving owners are unchanged.
- The engine ends wars and capitulation before `on_annex`, so `has_war_with` and `has_capitulated` never read true for a vanished country. `cwic_debt_enemies` and `cwic_debt_capitulated` record both while it lives, and each monthly close refreshes them. `cwic_debt_settle_vanished` decides once on annexation. A country that makes peace and is annexed by its former enemy before its next close still repudiates.
- Runs in 1949 and 1980, fresh and after binary reload, left no debt on any vanished country and no residual closes. They cover split states, mid-war annexation (HAI), and capitulation followed by a third-party annexation (ELS). `trade_runtime.py` `--succession` now checks this for every country it removes.

**Production verification.** `trade_runtime.py build DIR --succession` and `check --mode succession FRESH.log RELOAD.log` replay the controlled cases with on_annex suppressed for IRQ, a day-30 checkpoint and the releases on day 104, after the September close. On the production files the check passed fresh and after binary reload. The two lineages logged 40 inherited, 4 repointed, 2 extinguished, 4 written-off and 30 cancelled rows, with no overdue allocations. The Full and Disabled trade fixtures passed fresh and after reload, and Disabled logged no allocation or succession. Both censuses and the 122-test economy suite passed.

## Commitments and balances, stage 1: measurement, 2026-12-21

**Approved definition.** A country holds what its next close bills: the unbilled allocation of each request, or one month of its order when nothing is unbilled. Later months cancel free and hold nothing. Available is posted less held, for D and shadow X. Stage 1 only records; no rule, posting or FX changed.

**Recorder (`cwic_ft_obs_enabled` only).** `CWIC_M1;BAL` logs cash and held D after each order, manual reduction, world allocation, billing and succession. `REJ` logs refused automatic orders with their seller promise, `REM` the monthly raw re-match, and `FX` the 2 X peg adoption. `trade_settlement.py ledger` and `commitments` fail on any difference between the game's hold and the open requests, and on any reserve movement without a named cause.

**Controlled fixture.** `trade_runtime.py build DIR --commitments` and `check --mode commitments FRESH.log RELOAD.log`: 11 of 11 cases fresh and after binary reload, about 2,000 balances per lineage equal to the game's.

**Confirmed gaps, unchanged.**
- Two automatic orders of 0.002 D each were accepted against 0.003 D of cash.
- A manual order cancelled after delivery and before the close was never billed (one unit, 0.001 D, in both June and July). Countries that close before UNS are exposed, which is nearly all of them.
- The seller promise of a rejected consumer-goods order has no release in the script. The fixture records the promise with the rejection; it does not run the automatic buyer.

**Natural play, hands-off USA, four closes, fresh.**

| | 1949 | 1980 |
|---|---:|---:|
| Country closes | 740 | 843 |
| Automatic orders, raw / consumer goods | 1,085 / 187 | 1,789 / 185 |
| Accepted beyond available cash | 0 | 0 |
| Rejected raw orders, distinct buyer-item-months | 2 (CHI) | 3 (PAK, NGA) |
| Rejected consumer-goods orders, blocked promises | 0 | 0 |
| Trade bills, D | 5.71623 | 7.85873 |
| Bills exceeding cash at the close | 1 (CHI, 0.00257 D) | 0 |
| of which covered at the previous close | 0 | 0 |
| Largest held share of posted cash | 4.0% | 4.2% |
| Closes with negative available X | 0 | 0 |
| Lowest available X | 3.79 (PRC) | 3.52 (CHI) |
| FX: peg adoption / intervention | -20 / -4.61 | -52 / -12.31 |
| FX: shadow trade paid / received | -5.72 / +4.85 | -7.86 / +6.65 |
| FX without a named cause | 0 | 0 |

Hands-off play places no manual orders, so it says nothing about the manual gaps. The one shortfall opened with no cash. Peg fees and intervention move far more X than trade does.

## Commitments and balances, stage 2: live cash rules, 2026-12-21

**Rules (approved).**
- `cwic_trade_held` is the one hold calculation. Automatic and manual orders (sources 1, 2, 5) need strictly more available cash (`currentMoney` less held) than their bill. Content and aid (3, 4) stay compulsory.
- A consumer-goods buyer adds its seller promise only after the order is accepted.
- Cancelling a manual order with an unbilled delivery stops the flow and leaves a terminal row, billed at the next close (reason 4). An order with nothing unbilled still cancels free. The access rule still applies to terminal rows.
- Both Trade tab tooltips state the cash requirement and the bill after cancelling. The add button does not grey out; a refused click places no order.
- Decisions, focuses and other elective spending do not respect trade holds (approved to leave). FX remains shadow only.

**Evidence.** The `--commitments` fixture passes 13 of 13 cases fresh and after binary reload, including the live consumer-goods buyer refused without cash. The ledger now fails on any automatic or manual order accepted beyond available cash. Succession, Full and Disabled fixtures passed fresh and reload.

| Natural, hands-off USA, four closes | 1949 | 1980 |
|---|---:|---:|
| Automatic orders, raw / consumer goods | 1,069 / 184 | 1,782 / 184 |
| Rejected raw orders, distinct buyer-item-months | 6 | 3 |
| Trade bills, D | 5.66962 | 7.85678 |
| Bills exceeding cash at the close | 2 (NIC, CHI) | 0 |

NIC's bill (0.00899 D) was covered at the previous close, then 4.9 D of other spending emptied the treasury. It is the only case seen of elective spending consuming held cash.

## Peg adoption by the AI: investigation, 2026-12-21

Figures before the AI rule change below. Logged every adoption, float and break in the runs above.

| | 1949 | 1980 |
|---|---:|---:|
| Adoptions in four closes | 12 | 35 |
| Unpegged countries able to adopt at the last close | 1 | 0 |
| Monthly inflation at adoption, median | 0.20% | 0.16% |
| Adoptions above the 0.8% inflation the AI weight targets | 1 | 3 |
| Fee as share of reserves, median | 25% | 12% |
| Adoptions costing at least 20% of reserves | 7 | 11 |
| Floats / breaks | 0 / 0 | 0 / 0 |
| Pegged countries with under 60 months of reserves at the last drain | 2 of 12 | 4 of 35 |
| Median change in monthly inflation, pegged / never pegged | -0.30 / -0.13 pts | -0.21 / -0.13 pts |

- **Cause:** `CWIC_adopt_currency_peg` has an AI base weight of 1 with no need condition. Inflation above 0.8% only multiplies it. Any AI country with more than 5 X and 60 political power therefore adopts, usually within two months.
- **Low reserves barely restrain it:** the 0.2 factor applies only below 6 X.
- **Reserves only fall.** Apart from the opening seed, no live effect adds to `CWIC_fx_reserves`, so every fee and drain is permanent. At the last drain CHI and SAU had about seven months left in 1980.
- The inflation comparison is not causal: pegged countries started from different levels.
- Not observed: behaviour beyond four closes, including whether the AI later floats or cycles.

**AI rule changed (approved).** The AI weight for `CWIC_adopt_currency_peg` is now 0 unless monthly inflation is above 0.8% and reserves are at least 7 X, so 5 X remain after the fee. The player's Finance button and the decision's availability are unchanged. Controlled 1949 run: SWE (2.0%, 20 X) and DEN (2.0%, exactly 7 X) adopted; BEL (2.0%, 6.9 X), NOR (0.8%, 20 X) and SWI (0.2%, 20 X) did not. Natural adoptions over the same four closes fell from 12 to 1 (CHI) in 1949 and from 35 to 3 (SAU, POL, CHI) in 1980. Peg support still drains CHI and SAU quickly.

## FX earnings, stage 1: shadow only, 2026-12-21

**Approved direction.** Reserves gain four sources: settled trade, a zero-sum private pool, foreign loans, and named aid. The 1949 debt stays, with Marshall aid paid as X by the USA and reserves raised where history supports it. A reserve-currency issuer pays in its own currency. Limits are enforced only after a separate approval. Nothing here is live.

**Recorder (`cwic_ft_obs_enabled` only).** `CWIC_M1;SVC` logs each foreign loan's service (domestic loans as one row), `ECO` the economy behind export strength, `AID` the IMF opening payment. `fx_shadow.py` rejects a lineage unless service rows equal the posted service at every close. Both natural campaigns and the commitments fixture passed.

**Model (`_tools/economy_check/fx_shadow.py`).** Four recorded closes, then the average month repeated to 60 months. IMF payments, loan draws and peg fees happen once. Export strength is civilian, mill, resource and food output plus tourism; services and military output count nothing. A country's debt to its own bank is domestic; other commercial banks pay to and from their home country. No behaviour responds to reserves except the adjusted pool, so these are directions, not forecasts.

**Historical inputs.**
- Marshall aid: AID Statistics and Reports Division, 17 November 1975, spread evenly over 51 months.
- Gold and dollar holdings, end of 1948: Federal Reserve Bulletin, March 1950.
- World Bank: Fourth Annual Report, Appendix C. All loans to 30 June 1949 totalled $649.5 million.
- One X is about $41.6 million of 1949 (US GDP of $272.5 billion against the game's 6,547).

**1949 debt is mis-seeded.** The start gives the world 1,158 X of World Bank loans, about $48 billion or 74 times the actual total, including Japan and Italy, which had none. US-bank loans add 506 X (about $21 billion).

| Countries below 3 X, of 186 / 210 non-issuers | Month 12 | Month 24 | Month 60 | Empty by month 60 |
|---|---:|---:|---:|---:|
| 1949 trade and pegs | 0 | 1 | 6 | 1 |
| 1949 with current foreign debt | 4 | 13 | 24 | 13 |
| 1949 trade, pegs, fixed pool 2% | 3 | 8 | 20 | 9 |
| 1949 trade, pegs, adjusting pool 2% | 1 | 2 | 6 | 2 |
| 1949 all sources, adjusting pool 2%, 1948 reserves, debt at 5% | 4 | 6 | 8 | 2 |
| 1980 trade and pegs | 2 | 3 | 4 | 3 |
| 1980 trade, pegs, fixed pool 2% | 9 | 20 | 31 | 24 |
| 1980 trade, pegs, adjusting pool 2% | 3 | 6 | 11 | 4 |

- A fixed pool drains the same countries for ever: payment follows GDP, income follows industry, and the USA gains most. In the adjusting pool private imports scale with reserves against a target of 2% of GDP (at least 5 X), between 25% and 200%.
- With the adjusting pool world reserves outside the USA grow over five years: 1,126 to 1,397 X in 1949 with all sources, 1,833 to 2,234 X in 1980. The counterpart is US liabilities of 336 and 545 X.
- Four countries start below 3 X on their 1948 holdings: DEN, CHL, PAN and PRU.
- Remaining failures are CHI (peg drain, both starts), SAU (peg drain, 1980), RAJ (both starts) and PHI (1980).
- The 5% debt scale is a test value, not a sourced estimate.

## FX earnings, stage 2: trade and private pools live, 2026-12-21

**Rules (approved), in `IC_FX_Effects.txt` and `IC_FX_Triggers.txt`.**
- Trade: after each country's close, commercial trade billed and collected in that close moves `CWIC_fx_reserves` once. PRC aid (source 4) moves none.
- World pool: UNS runs it monthly after trade allocation. Each country pays 2% of GDP a year, scaled between 25% and 200% by reserves less liabilities over 2% of GDP (at least 5 X); the 25% minimum was [removed on 2026-12-22](#private-imports-fall-to-zero-2026-12-22). The pool pays out by export strength: civilian, mill, resource and food output plus tourism. Rounding carries to the next month.
- Bloc: the USSR, its COMECON members and its subjects. Their Western share trades in the world pool; the rest moves `cwic_fx_clearing`, which sums to zero with its carry and never becomes X. PRC, KPA and YUG are outside. Leaving the bloc or vanishing writes the balance off.
- A reserve-currency issuer pays by raising `cwic_fx_liability`; receipts retire that first. It loses 0.02 reserve trust in each month its liabilities exceed its reserves.
- No spending limit exists: compulsory content can take reserves below zero, and peg support then pays nothing. Loans, IMF payments, aid, 1949 debt and historical reserves are stage 3.
- The reserves tooltip shows last month's ordered and private trade, liabilities and the clearing balance.

**Western share of bloc trade**, linear between benchmarks and constant after 1980:

| | 1949-50 | 1960 | 1970 | 1975 | 1980 |
|---|---:|---:|---:|---:|---:|
| USSR | 15.0% (1950) | 19.0% | 21.3% | 31.2% | 33.6% |
| Other members | 39.8% (1949) | 21.2% | 25.5% | | 28.6% |

USSR: Narodnoe khoziaistvo SSSR 1983, trade with developed capitalist countries over turnover. Members 1949: UN World Economic Report 1949-50, tables 61-63, without the USSR and Yugoslavia. That table counts eastern Germany as western Europe, so 39.8% is too high. Members 1960-1980: unweighted mean of COMECON import and export shares with the industrial West for six countries, from a secondary compilation (tables 13.1-13.2, ebrary.net/283164).

**Verification.** The ledger recomputes every pool payment, receipt, carry, clearing balance and liability, and requires the X posted for trade to equal the trade settled. `--commitments` passes 16 of 16 cases fresh and after binary reload, including leaving the bloc, an annexed member and issuer trust. Succession, Full and Disabled passed fresh and reload; Disabled moves no X. The checker now expects no peg support from negative reserves, as the script always paid.

| Natural, hands-off USA, four closes | 1949 | 1980 |
|---|---:|---:|
| Countries below 3 X at the end | 0 | 0 |
| Lowest reserves | 4.45 (PHI) | 4.02 (HOK) |
| USSR reserves | 21 -> 22.5 | 67 -> 77.4 |
| US liabilities | 13.7 | 47.2 |
| Reserves outside the USA | 1,014 -> 1,023 | 1,833 -> 1,869 |
| X without a named cause | 0 | 0 |

**Five-year projection** (`fx_shadow.py`, no behaviour): 6 countries fall below 3 X in 1949 (first CHI, month 13) and 11 in 1980 (first CHI and SAU, month 10). The USSR reaches 40 X and 157 X, against 61 and 181 with one shared pool. In 1980 the sourced 33.6% share leaves it much of its gain.

## FX earnings, stage 3: loans and aid live, 2026-12-21

**Rules (approved), in `IC_FX_Effects.txt` and `IC_FX_1949_Start.txt`.**
- Foreign loans: drawing one gives the borrower X and takes it from the lender; interest, principal and early payoff go back the same way. The lender is the country that owns the loan, or the home country of a commercial bank. A loan from a country's own bank is domestic. World Bank and IMF X comes from outside the country accounts.
- Relief, repudiation, inherited debt and loans booked without a payout move no X.
- The borrower's flows inside its audited monthly close are posted just after it (`loans`); others post at once (`loan_event`). Lenders post at once (`lending`).
- IMF programmes give X with their money: 2% of annual GDP at the start and 1% a tranche since 2026-12-22 (8 and 4 before).
- 1949 start only: [sourced foreign debt and end-1948 reserves](economy_1949_foreign_debt.md). Reserves are raised, never lowered.
- A lender status above 1900 is a bilateral loan whose first payment falls due in that year. It owes nothing before then and becomes an ordinary bilateral loan at the first close of that year.
- Marshall aid: each recipient gets a twelfth of its US fiscal-year obligation a month to June 1952, in X only. The USA pays the same amount in money and in its own currency. It stops for a communist government or one at war with the USA. Belgium includes Luxembourg; the Netherlands, the East Indies. Source: USAID, 1971, reproduced by the [Marshall Foundation](https://www.marshallfoundation.org/wp-content/uploads/2014/05/Appendix_A.pdf).
- No spending limit exists yet: reserves can still go below zero.

**Verification.** The ledger requires every reserve movement to have a named cause, loan X to match between borrowers, lenders and institutions, aid to sum to zero each month, and each close's loan posting to equal its foreign service, draws and tranches. All 1949 countries open with exactly their sourced foreign debt. `--commitments` passes 21 of 21 cases fresh and after binary reload. They add content loans, early payoff, book-only loans, relief, aid stopping under a communist government, and deferred loans before, at and after their start year, including one inherited by annexation. Succession, Full and Disabled passed fresh and reload. A copy with shortened aid dates paid each fiscal year's rate and then stopped. The 1951 start itself was tested with nearer years, not by playing to 1951.

| Natural, hands-off USA, four closes | 1949 | 1980 |
|---|---:|---:|
| Countries below 3 X at the end | 0 | 0 |
| Lowest reserves | 4.72 (PAK) | 3.53 (CHI) |
| UK reserves | 51.7 -> 55.2 | 41 -> 49.2 |
| France reserves | 19.1 -> 25.8 | 46 -> 57.8 |
| US liabilities | 24.6 | 36.2 |
| Reserves outside the USA | 1,165 -> 1,185 | 1,833 -> 1,873 |
| X without a named cause | 0 | 0 |

**Five-year projection** (`fx_shadow.py --adjust`, with `--erp` for 1949, no behaviour): 5 countries fall below 3 X in 1949 (CHI month 13, RAJ 35, INO 43, PHI 47, INS 55) and 11 in 1980 (first CHI month 5, SAU 10, HOK 11).

## AI leaves a peg when reserves run low, 2026-12-22

**Rule (approved).** The AI weight for `CWIC_float_currency` is 500 below 4 X and 0 otherwise. It costs 25 political power as before; the player's button is unchanged. Adopting needs at least 7 X, so the AI does not switch back and forth.

**Runs.** Controlled 1949: POL and SWE pegged at 3.9 X floated the next day; DEN at 6 X and SWI at 30 X kept their pegs. Natural 1980: CHI fell to 3.7 X on day 121 and floated that day. With a weight of 20 it did not float in the next 30 days, although it held 98 political power. SAU had not yet reached 4 X by day 150.

## FX limits, stage 4: measurement, 2026-12-22

Nothing here changes the game. An order limit would mean automatic and manual orders (sources 1, 2, 5) also need more X than their bill after existing holds. The USA is exempt because it pays in its own currency.

| Four closes, live | 1949 | 1980 | 1949, reserves cut to a tenth | 1980, reserves cut to a tenth |
|---|---:|---:|---:|---:|
| Automatic orders checked | 1,135 | 1,837 | 1,138 | 1,845 |
| Orders the limit would refuse | 0 | 0 | 5 (CHI, PRC) | 9 (PRC) |
| Largest X held by one country | 0.08 | 0.20 | 0.08 | 0.20 |

| X leaving countries other than the USA, a month | 1949 | 1980 |
|---|---:|---:|
| Private imports | 23.8 | 88.8 |
| Government trade bills | 1.4 | 2.0 |
| Net loan service | 1.2 | 0 |
| Peg support | 0.9 | 2.3 |

**Five-year projection** (`fx_shadow.simulate`; pegs end below 4 X, average months repeat). Countries below zero, with their combined shortfall in X:

| | 1949 | 1980 | 1949, a tenth | 1980, a tenth |
|---|---:|---:|---:|---:|
| Before the peg rule | 2 (32.2) | 4 (60.3) | 28 (83.6) | 25 (224.3) |
| Peg rule only | 1 (1.7) | 2 (15.1) | 28 (63.4) | 25 (224.3) |
| Order limit | 1 (1.6) | 2 (13.2) | 18 (50.7) | 17 (196.2) |
| Private imports fall to zero with reserves | 0 | 0 | 19 (6.3) | 9 (5.0) |
| Both | 0 | 0 | 2 (0.8) | 0 |

- **An order limit alone barely helps.** Private imports pay at least 25% of their normal amount at any level of reserves, even below zero. That floor drives RAJ and PHI negative.
- The order limit matters once the floor is gone: it then stops government purchases from doing the same.
- What stays negative with both is loan service, which is compulsory.
- The projection has no behaviour: refused orders do not change output, and nobody borrows or buys elsewhere.

## Private imports fall to zero, 2026-12-22

**Rule (approved).** Private imports have no minimum. They still scale with reserves less liabilities over 2% of GDP (at least 5 X), now between nothing and 200%, so a country with no reserves pays nothing into the world pool. The bloc clearing pool follows the same rule: a member stops paying once it owes its whole target. Receipts are unchanged. The reserves tooltip says that private imports stop when no reserves are left.

The order limit followed the same day ([below](#orders-need-reserves-2026-12-22)). The stage 4 row "Private imports fall to zero with reserves" is the expected result: no country below zero in either start after five years, or 19 and 9 with reserves cut to a tenth. `fx_shadow.py` now projects without the minimum; pass `private_floor` to reproduce the older rows.

Checked offline first. The low-reserve cases have since passed in the game with the [order limit](#orders-need-reserves-2026-12-22); a natural run has not been repeated.

## Orders need reserves, 2026-12-22

**Rule (approved).** Automatic and manual orders (sources 1, 2, 5) need strictly more available reserves than their bill, as well as cash. Available reserves are `CWIC_fx_reserves` less what other open orders will bill at the next close (`cwic_trq_held_x`); aid (source 4) holds no reserves. A reserve-currency issuer needs cash only. Content deals and aid (sources 3, 4) stay compulsory, as does loan service, so reserves can still go below zero.

`cwic_trade_record_request` applies the rule to every order. `cwic_trade_purchase_buyer` caps raw purchasing at the smaller of available cash and reserves. The `+1` tooltip states the requirement. Existing orders are not cancelled when reserves fall; only new ones are refused. AI and automated raw orders are placed again every month, so they are rechecked monthly.

**Opening reserves (approved).** Released countries had no startup reserves, so every order was refused: in a run to January 1961 the Central African Republic had 116 orders refused with about 15 D in cash. `cwic_fx_open_reserves` now raises a country's reserves to the private import target (2% of GDP, at least 5 X) once, after its first close. `cwic_fx_opened` marks countries already opened. The startup seed sets it, and annexation clears it so a country released again is raised too. The ledger names the movement `opening`. Countries in saves made before this change have no flag, so those below the target are raised once.

**Evidence, 2026-12-22.** HOI4 1.20, 1949, hands-off USA, Full, isolated profile, no Steam session and no DLC active. `--commitments` passes 30 of 30 cases fresh and after binary reload; nine are new: no reserves, exactly one bill, reserves held by another order, aid holding none, an issuer at zero, both automatic buyers stopping, a first release, a second release after annexation, and no top-up for countries seeded at the start. The ledger now fails on any automatic or manual order accepted beyond available reserves outside issuers. A run to January 1961 without opening reserves had none in 37,615 orders. With nine African states and Cyprus released in May 1949, 33 months passed with no order refused for reserves; those with no other income fell from 5 X to about 4.8-4.9 X. 1980 and Disabled were not run.

With both rules the stage 4 projection leaves no country below zero in either start, or 2 and 0 with reserves cut to a tenth.

## Reserve rules at both starts, refusal messages and natural campaigns, 2026-12-22

HOI4 1.20.2, isolated profiles, hands-off USA unless stated.

**Refusals now give a reason.** `cwic_trq_rejected` is 1 when cash is short and 2 when only reserves are. `CWIC_M1;REJ` ends with reserves, held X and issuer status; `trade_settlement.py` derives the reason, checks held X and fails on a refused order the buyer could pay. In the Trade tab a refused `+1` shows the monthly bill and the free cash or reserves, or that no open seller has stock. The message stays until the next `+1` or `-1`. The country list starts 20 pixels lower to make room.

**Fixtures.** `trade_runtime.py build DIR --reserves [--start 1980] [--disabled]`, checked with `--mode reserves` or `reserves-disabled`, fresh and after binary reload:

| Start | Rule | Result |
|---|---|---|
| 1980 | Full | 9 of 9 reserve cases |
| 1949 | Full | 30 of 30 `--commitments` cases, repeated on this revision |
| 1949 | Disabled | no X moved in 188 countries over 95 days |
| 1980 | Disabled | no X moved in 212 countries over 95 days |

The Disabled runs include a first release, an annexation and second release, content and refused orders, a foreign loan and its payoff, a peg attempt and money printing. Countries released under Disabled keep 0 X.

**Real clicks** (1949, Full, USA with reserve-currency status switched off, one Construction Metals at $1.00M). With 50 D and 0.0001 X: refused, "free foreign exchange is $0.10M". With 0 D and 10 X: refused, "free cash is $0.00M". With both: accepted, quantity 1 and no message. `-1` returned it to 0. The verb was changed to "was" afterwards and not rendered again.

**Natural campaigns.** `--natural` adds only the recorder and a log line per money-printing decision. Both ran from 23 May 1949 to July 1950, once each; the ledger reconciled without failures.

| | No DLC | 36 DLC active |
|---|---:|---:|
| Automatic orders accepted | 4,354 | 4,290 |
| Refusals logged for cash | 154 | 128 |
| Refusals logged for reserves | 0 | 0 |
| Countries below 0 X at any close | 0 | 0 |
| Lowest X in July 1950 | 4.27 (INO) | 4.27 (INO) |
| Private imports, X | 661.6 | 670.4 |
| Trade bills short of cash, D | 0.026 | 0.016 |
| World X, first and last close | 2,211 / 2,552 | 2,211 / 2,493 |

- **RAJ loses reserves fastest:** 20 to 8.3 X without DLC and 14.5 with it. Its private imports exceed private receipts by 11-13 X; with DLC it also received 12 X from the IMF by July 1950, most of which had already left.
- **Refusals for cash happen at zero cash.** The government borrows exactly its deficit, so cash closes at 0 and nothing is left for an order. PAK, NIC, VIE, NGA, PQC and SOM are typical. One unmet need can be logged in two purchasing passes, so the counts overstate orders.

**The AI prints the 15 D.** In a third run nine African states and Cyprus were released on day 3. Six used the large print at 0 D between days 65 and 331, and their cash refusals stopped. The other four never used the large print; some start with cash from their history files. Before printing, a released country with 0 D was refused raw orders worth 0.0005-0.0045 D each.

**Two content amounts distorted the ledger in these runs** ([since changed](#swedish-loan-and-imf-programme-size-2026-12-22)):

- `SWE_Increased_Marshall_Plan_Aid` (`SWE_50s.txt`) borrows 250 D from the USA and pays it out. In two of the three runs it completed in December 1949: US cash went from 54 to -182 D at the next close, the USA then printed money, and Sweden went from 5 to about 230 X. At this mod's scale, Sweden's historical Marshall aid over US fiscal years 1949-1951 is about 2.8 X. A US cash dip of this size also appeared in B17; the cause there was not traced.
- An IMF programme pays 8 D and three tranches of 4 D whatever the country's size, and records no debt. The DLC run started 18, including the Karen and Mon rebels and Manipur.

**Not covered:** price feedback, more than one repetition per setting, the default and succession fixtures on this revision, and 1980 natural play.

## Swedish loan and IMF programme size, 2026-12-22

Both approved 2026-12-22.

- `SWE_Increased_Marshall_Plan_Aid` lends 2.8 D from the USA instead of 250 D, on the same terms. The monthly Marshall aid still pays Sweden separately.
- An IMF programme pays 2% of annual GDP at the start and 1% in each of three tranches, 5% in all. The tranche is fixed when the programme starts (`CWIC_imf_tranche`) and cleared when it ends. The 2:1:1:1 split is unchanged and there is still no debt. The old 8 D and 4 D match a GDP of 400. A cap at the old 8 and 4 followed the same day ([below](#imf-cap-working-balance-and-player-views-2026-12-22)).

**Engine** (1949, Full, no DLC, day 12; the test called the start and payout effects directly):

| Country | GDP | Opening | Each tranche | Total, was 20 |
|---|---:|---:|---:|---:|
| RAJ | 998.0 | 19.96 | 9.98 | 49.90 |
| ITA | 581.0 | 11.62 | 5.81 | 29.05 |
| BRM | 20.3 | 0.41 | 0.20 | 1.01 |
| KNN | 0.02 | 0.0004 | 0.0002 | 0.001 |

D and X rose by the same amounts. A payout inside the 90-day wait paid nothing, the third tranche ended the programme, and a programme started at zero GDP paid nothing. The Swedish focus moved 2.8 D from the USA and gave Sweden 2.8 D and 2.8 X. A natural campaign has not been repeated.

## IMF cap, working balance and player views, 2026-12-22

The developer delegated both open rules and approved prototype Draft 06.

**IMF cap.** The opening payment is at most 8 D and each tranche at most 4 D, the amounts paid before scaling. Countries with a GDP above 400 receive 20 D in all; smaller ones stay at 5% of GDP. No country receives more than before.

**Working balance.** An empty treasury was a side effect of borrowing exactly the deficit, not a decision to stop imports. When a government borrows automatically it now also borrows 0.02% of annual GDP, at least 0.05 D, before the lender is chosen. It borrows only when it has a deficit, so the balance does not build up. Reserves are still required for every order. Austerity and default checks still use the deficit alone.

**Evidence, natural 1949 run to July 1950** (hands-off, no DLC, one run each):

| | Before | After |
|---|---:|---:|
| Refusals logged for cash | 154 | 4 (NIC, October 1949) |
| Refusals logged for reserves | 0 | 0 |
| Orders placed | 4,354 | 4,320 |

`trade_settlement.py ledger` reconciles the run. The `--commitments` fixture still passes 30 of 30 cases, fresh and after binary reload; in the same run ITA (GDP 582) received 8 D with 4 D tranches, and BRM (GDP 20.3) 0.41 D with 0.20 D tranches. NIC spent its balance on something else before ordering.

**Player views.** Additions only; no native window or control was removed.

- Finance has a sixth tab, **Reserves**: reserves and treasury with held and free amounts, sums owed by buyers, the private import target and rate, last month by cause, payments due at the next close, months of cover, and what happens when reserves run out. The six tab buttons are narrower to fit.
- Trade has an **Open orders** button. It replaces the country list with one row per order: good, seller, delivered and ordered units, locked price, next bill, state, and whether it was placed by hand or automatically.
- `cwic_fx_page_refresh` and `cwic_trade_page_orders` build the display values. They change no account and run for human players after each close and pool payment, after `+1` and `-1`, and when either page opens.
- Payments due leave out money still to come in, and repeat last month's peg support. The page makes no forecast; the prototype's two-year graph is not implemented.

Checked in the game at 1280x720 as Britain, loaded from a day-50 binary save: both pages, all state values except access lost, list scrolling, `+1`, `-1` on a delivered order, closing the list, and returning to Overview. Causes and payments sum to their totals in the log on days 6, 15 and 48. Not checked: other resolutions, a reserve currency issuer, a Soviet bloc country, and the 1980 start.

## Transport proposal, 2026-12-22

**Status: approved on 2026-12-22, all five decisions as recommended. Build steps 1 to 3 are done ([freight and the convoy pool](#freight-and-the-convoy-pool-2026-12-22), [losses and ports](#losses-the-war-risk-premium-and-lost-ports-2026-12-22)).** The [logging run](#transport-logging-run-2026-12-22) led to two approved corrections to rules 1 and 2. This section describes the aggregate model that the [exit assessment](#phase-2-exit-assessment) allows. It cannot follow a ship or a route, and it is not native interception.

### What the engine can tell us

Throwaway mods on `a69ced51648`: natural 1949 for 400 days and 1980 for 60 days, a 1949 run with a forced Soviet war on the USA for 180 days, and short port and rail checks at both starts.

| Signal | Result | Use |
|---|---|---|
| `convoy_threat` | 0 for every country in the natural runs, although up to 13 countries were at war. In the forced war the USSR, whose convoys were being sunk, went 0.02 on day 30, 0.15 on day 60, 0.04 on day 90, 0.36 on day 120 and 0.68 on day 180. The USA stayed at 0, as did the neutrals logged. | **Yes.** It works with native trade closed and also falls again. |
| `convoys_destroyed` | Counts the attacker's kills (USA 41 by day 180). | No. It does not name the victim. |
| `mine_threat` | 0 in every run. | No evidence it works. Leave out. |
| `has_railway_connection` between capitals | Correct for most of 47 pairs: USSR-China, France-Spain and USA-Mexico yes; Britain-France, USA-USSR and Japan-China no. It answers no for USSR-West Germany and USSR-East Germany, which should be yes. Sweden-West Germany is yes. | **Yes**, with a reviewed exception list. |
| `is_neighbor_of` | Says the USA and USSR, Britain and the USSR, and Britain and Malaya are neighbours. | No. |
| Naval base present in a state | `any_province_building_level` found 59 British coastal states with a port in 1949 and 31 in 1980. | **Yes**, for having any port at all. |
| Naval base damage | Not visible: 59 of 59 after `damage_building`. `building_level@naval_base` and `damaged_building_level@naval_base` read 0. | No. Port damage is left out. |
| Convoy stock | Britain 662, USSR 382, USA about 340 in 1949. 68 of 187 countries had none; 63 of 211 in 1980. | To share freight income. **Not** as an import limit: about a third of countries could then buy nothing by sea. |
| Canal flags | `SUEZ_CANAL_BLOCKED` and `PANAMA_CANAL_BLOCKED` are set and cleared by decisions. `Suez_Crisis` is set and cleared by events. Nothing sets `Suez_Disabled`, although the map's canal rule reads it. | Suez yes. The dead map rule is a separate defect. |

44 countries had no coast at day 400 of the 1949 run and 56 at day 60 of the 1980 run. They must keep trading, so having no coast cannot block an order.

### Recommended rules

1. **Land or sea.** An order goes by land when the two capitals are joined by rail or the pair is on the exception list. Otherwise it goes by sea. The answer is stored on the order and checked again each month.
2. **Access.** A country that controls a coast but no naval base cannot send or receive by sea. The order stays, delivers nothing and bills nothing until a port returns. Countries without a coast are assumed to use a neighbour's port. War and embargo rules do not change.
3. **Freight.** A percentage of the goods price, locked when the order is placed and due on dispatched units:

   | Route | 1949 to 1965 | 1965 to 1980 | From 1980 |
   |---|---:|---:|---:|
   | Sea | 10% | falls evenly | 6.5% |
   | Land | 3% | 3% | 3% |

   Sea orders between Europe and Asia or Oceania pay half as much again while Suez is closed (`SUEZ_CANAL_BLOCKED` or `Suez_Crisis`). This surcharge follows the flag each month and is not locked.
4. **Losses at sea.** Loss share = half of the higher `convoy_threat` of buyer and seller. Threat below 0.05 counts as 0, so losses run from 2.5% to 50%. Land orders lose nothing.
5. **Who bears a loss.** The seller gives up every dispatched unit. The buyer receives and pays for only those that arrive. Lost units are not replaced.
6. **War-risk premium.** The buyer also pays half the loss share on the goods that arrive, and the seller receives it. This splits the cost and needs no insurer account. In peace it is 0. Ordinary insurance is part of freight.
7. **Who earns freight.** Land freight goes to the seller. Sea freight forms one world pool each month, shared by convoy stock among existing countries with a coast. Nothing is created or destroyed; the rounding remainder carries forward.
8. **Affordability.** Freight and premium count in the cash and reserve checks, in the amount held, and in Payments due. Subject and compulsory orders pay freight too. Licences and services carry none.

**Example.** Ten units at 0.0100 each, by sea in 1955, threat 0.68, so 34% is lost.

| | Peace | Threat 0.68 |
|---|---:|---:|
| Seller gives up | 10 | 10 |
| Buyer receives | 10 | 6.6 |
| Goods | 0.1000 | 0.0660 |
| Freight | 0.0100 | 0.0100 |
| War-risk premium | 0 | 0.0112 |
| Buyer pays | 0.1100 | 0.0872 |
| Buyer's cost per unit received | 0.0110 | 0.0132 |
| Seller receives | 0.1000 | 0.0772 |

### Where the numbers come from

- US freight on imports: 10% of value in 1965, 6.2% in 1976, 4.5% in 1981 ([USITC 1375](https://www.usitc.gov/publications/332/pub1375.pdf)). World freight in 1980: 6.64%, with 5.49% for developed and 10.44% for developing countries ([UNCTAD 1998](https://unctad.org/system/files/official-document/rmt1998_en.pdf)). Both were read from search extracts because the full files could not be opened; check them before calibration. Holding 10% back to 1949 is an assumption.
- Closing Suez took London-Mumbai from about 6,200 to 10,800 nautical miles, and trade fell by over 20% for the worst affected pairs ([Feyrer](https://cepr.org/voxeu/columns/1967-75-suez-canal-closure-lessons-trade-and-trade-income-link)). The half-again surcharge is a design choice.
- Land freight, the loss factor of one half and the even split of the premium are design choices without a source.

### Alternatives

| Option | For | Against |
|---|---|---|
| **Recommended model** | Uses only tested signals. War at sea hurts both sides, and money is conserved. | One threat value covers a whole country: raids in the Pacific also hit its Baltic trade. |
| Freight only | Smallest change. | War at sea has no effect on trade, against the specification. |
| Fixed loss for any war at sea | Simple to explain. | Hurts countries whose shipping nobody attacks; several distant wars were running in the natural games. |
| Import limit from own convoys | Closest to the native rule. | Stops sea imports for about a third of countries. |
| Freight by distance | More detailed. | Only straight-line distance is available, which ignores coasts and canals. |

**Not covered:** a blockade that sinks nothing, port damage, interception on a chosen route, transit fees and refusal of transit, hostile countries on a rail route, and Panama. A closed Panama canal would need its own list of country pairs.

### What the player sees

- **Trade, before ordering:** goods, freight and war-risk premium on separate lines, then the total, and "By land" or "By sea".
- **Open orders:** the next bill includes freight. New states: "Lost at sea: 34%" and "No port".
- **Reserves:** freight paid and freight earned as separate causes.

The AI uses the same checks and will order slightly less. It does not yet prefer a land seller; that would change supplier matching and should be decided from the measured result.

### Build order and tests

1. Log a shadow run at both starts: every order's route, missing ports, and freight as a share of bills. Compare the full rail list by hand and write the exception list. Time the monthly tick; of 598 orders on day 45 in 1949 and 959 on day 60 in 1980, many share a pair, so cache by pair if it is slow.
2. Turn on freight and the pool. Require that buyer payments equal seller plus pool receipts, in domestic money and in foreign exchange. Only new campaigns are supported, so orders in older saves get no route or rate.
3. Turn on losses and the premium. Fixtures: threat 0, 0.04, 0.05, 0.68 and 1; land under threat; last port lost and regained; Suez closed and reopened; order cancelled in the same month; buyer or seller annexed; reload before and after a close.
4. Trace one lost and one delivered input into a production line and a consumer goods recipe, checking that the seller gives up ten and the buyer uses only what arrived.
5. Compare refusals and reserves with the current natural 1949 run before accepting the rates.

### Approved decisions

1. The aggregate model, with losses of up to 50%.
2. Freight of 10% falling to 6.5% by sea and 3% by land.
3. The seller loses the goods and the buyer pays a premium for half that risk.
4. Sea freight is shared among countries by convoy stock.
5. The Suez surcharge is included now. Panama waits.

## Transport logging run, 2026-12-22

Build step 1 above. Natural games on `a69ced51648` with a throwaway logging mod: 1949 at days 45, 200 and 400, and 1980 at days 45, 120 and 200. It logged every order, port, convoy stock and balance, and checked rail between every pair of countries in both directions. Nothing was charged.

### Findings

| Question | Result |
|---|---|
| Can buyers afford freight? | Yes. No buyer's free cash or reserves would have been used up by freight on its existing orders, at any of the six readings (159 to 187 buyers). This does not test new orders. |
| How large is it? | About 10% of delivered value in 1949 and 6.5% in 1980. That is 0.18 to 0.20 D and 0.16 to 0.17 D a month for the whole world. |
| Land or sea? | Under the corrected rule below, 97% to 98% of orders and over 98% of delivered value go by sea. Supplier matching rarely picks a land neighbour. |
| Who earns it? | Britain about 7.8% of convoys in 1949. In 1980 Liberia holds 22%, about 0.035 D a month beside reserves of 5.0 D. That fits its open ship registry. |
| Threat | 0 for every country at every reading, so no losses would have occurred. |
| Time | Checking rail for every order takes about 0.3 seconds. Too slow to repeat every month without storing the answer. |

### Rail check

- **Direction matters.** About 150 of 1,600 to 1,900 answers differ when start and target are swapped. Accepting either direction fixes USSR-West Germany and USSR-East Germany.
- **It crosses water.** Britain counts as joined to Europe, Sri Lanka to India, and Sweden to Germany.
- **It ignores distance and politics.** China-Netherlands and North Korea-Britain count as land, and so does South Korea through North Korea.
- **It misses roads.** About 275 pairs count as neighbours without rail. Many are only neighbours across water, but Afghanistan-Pakistan, Chad-Cameroon and Laos-China are real borders.

### Ports

24 countries controlled a coast but no naval base in 1949, and 18 in 1980. They include Costa Rica, El Salvador, Guatemala, South Yemen, Tonga and, in 1980, Cambodia: the map simply gives them none. Rule 2 as approved would have stopped 41 or 42 orders in 1949 and 29 to 51 in 1980 for good. No country lost its last port during the runs.

### Corrections, approved 2026-12-22

1. **Land route.** An order goes by land if rail joins the capitals in either direction and the countries are neighbours or their capitals are on the same continent. It also goes by land if they are neighbours and at least one has no coast. Exceptions: Britain and Sri Lanka always use the sea, as does South Korea while North Korea exists; India-Bangladesh is land.
2. **Lost port.** Only a country that has had a naval base and lost its last one is cut off from sea trade. One that never had a base trades as if through a neighbour, like a landlocked country.

The route is stored with the order when it is placed and is not checked again. Orders expire after 12 closes, so it is never more than a year old.

**Limits.** The land totals were recalculated from the logs, not by script in the game. Neighbours joined by rail across continents were taken from a hand-written list of nine pairs. No war at sea occurred, so losses, the premium and lost ports still need the fixtures in build step 3.

## Freight and the convoy pool, 2026-12-22

Build step 2.

### How it works

- `cwic_trade_record_request` stores the route (`cwic_trq_rte`: 1 land, 2 sea, 3 sea through Suez) and the rate (`cwic_trq_frt`) with each order. Freight rounds down to 0.00001 D per bill and the remainder carries to the order's next bill (`cwic_trq_frs`).
- The buyer pays goods and freight in one debit. Land freight is part of the seller's receivable. Sea freight goes to one world pool.
- `cwic_trade_freight_pool` runs once a month after deliveries. It adds each country's share to its receivables, so convoy owners are paid at their next close and annexation needs no separate rule. The remainder stays in the pool.
- The Suez surcharge is read when the bill is posted. `cwic_suez_closed`, `cwic_trade_always_sea` and `cwic_trade_same_continent` are in `IC_Trade_Triggers.txt`.
- An order inherited by annexation keeps the first buyer's route and rate for its last bill.

### Results

| Run | Orders by sea / land | Buyers paid | Sea freight | Land freight | Left in pool |
|---|---:|---:|---:|---:|---:|
| 1949, 14 months | 4,278 / 116 | 26.604 D | 2.393 D | 0.004 D | 0.007 D |
| 1980, 200 days | 2,852 / 52 | 13.186 D | 0.792 D | 0.002 D | 0.003 D |

- **Accounts.** Buyer payments equal receipts (sellers and convoy owners), unpaid receivables and the pool balance in both runs. No foreign exchange movement is unexplained.
- **Refusals.** 16 orders in 1949, against 4 in the run before freight, all for lack of cash: Nicaragua 8, Pakistan 6 and Phu Quoc 2. None in 1980. One bill in 1949 fell short, by 0.0099 D, and was covered at that close.
- **Who earns it.** Britain receives about 0.012 D a month in 1950. Liberia receives 0.034 D a month in July 1980.
- **Fixtures.** `--commitments` passes 34 of 34 cases, fresh and after a reload, with over 2,000 held balances matching the game. It covers Mexico-USA by land at 3%, Paraguay-USA by sea at 10%, and India-Britain at 15% while Suez is closed and 10% after it reopens. `--succession` passes fresh and reloaded.
- **Interface.** Checked as Britain in July 1949 with real clicks: the `+1` tooltip states the rates, Open Orders shows "By sea, freight 10.0%", the Reserves page has a Freight row that adds up, and the ledger shows freight paid and earned.
- **Time.** All trade log lines of a month fall within one second.

### Limits

- The seller is only chosen when the order is placed, so the tooltip gives both rates rather than a quote.
- Gulf oil to Europe paid no Suez surcharge in this version. The next section adds it.
- The 1949 comparison is one run against one run. Natural games differ, so the extra refusals are not proven to come from freight alone.

## Losses, the war-risk premium and lost ports, 2026-12-22

Build step 3, and the approved extension of the Suez rule.

### How it works

- `cwic_trade_sea_world` runs once a month before purchasing. It stores each country's `convoy_threat` and whether its ports are open: a country that had a naval base and lost its last one is cut off while it owns a coast. A country that never had one, or that no longer owns a coast, is not.
- **Losses.** Half of the higher threat of buyer and seller is lost at sea; below 0.05 nothing is. The seller gives up every unit dispatched and the buyer gets those that arrive (`cwic_trq_snt` and `cwic_trq_dlv`).
- **Bill.** The buyer pays for arrivals, a premium of half the share lost on them, and freight on every unit dispatched. Goods and premium are one payment to the seller.
- **Holds.** An order still holds its full price with freight. With a share L lost, goods and premium cost (1 - L)(1 + L/2) of the price, which is never more, so no extra hold is needed.
- **Lost ports.** Sea orders of either side wait, deliver nothing, bill nothing and still expire after 12 closes. They keep their hold. New orders skip sellers that can only be reached by sea. Content and aid orders are still placed and wait.
- **Suez.** The surcharge now also covers trade between Europe and the Middle East. Turkey, Syria, Lebanon, Israel, Palestine and the Caucasus states are left out, because they ship from the Mediterranean or the Black Sea.

### Results

- **Fixture.** `trade_runtime.py build DIR --sea` replaces the threat with fixed values. All 19 cases pass fresh and after a reload, with about 2,000 held balances matching the game: threats of 0, 0.04, 0.05, 0.68 and 1; land under threat; a threatened seller; cancellation in the same month; buyer and seller annexed with goods under way; ports lost and rebuilt; a country without ports; Suez for Saudi oil and for French steel to Turkey.
- **Real war.** `--war` sets the USA against the USSR in 1949. The USSR's own threat rose from 0.07 in July to 0.88 in February. 283 of 16,895 units sent from July to February were lost, all on Soviet trade, and premiums came to 0.027 D. The USA and its allies showed no threat.
- **Natural 1949, 14 months.** No threat, no losses and no lost port. 8 orders refused, all Pakistan's for lack of cash.
- **Accounts.** Every payment reconciles in all of these runs and no foreign exchange movement is unexplained.
- **Interface.** Checked as Colombia: "Lost at sea: 34%" and "No port open. Waiting, and nothing is billed." appear in Open Orders.

### Limits

- The engine shows stocks in whole units, so 6.6 units raise a stock by 7. A one-unit order still raises it by one after losses, although only the arrivals are billed.
- Threat belongs to a whole country: raids in the Pacific also cost its Baltic trade.
- The AI does not prefer a land or safe seller. In the war run the USSR kept ordering by sea.

## Delivered and lost inputs in production, 2026-12-22

`trade_runtime.py build DIR --inputs` follows one order through three months in 1949: delivered in full, half lost at sea, then embargoed. Israel's own steel and France's own oil are cancelled out, and neither can place automatic orders. Lines are read from plaintext saves, the recipe from the monthly close. The fixture passes and its accounts reconcile.

| Shipment | Israel: steel arrived | On its lines | Lacking | Basic goods made | France: oil arrived | Vehicles planned | Vehicles built |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full | 8 | 8 | 2 | 18 | 2 | 48 | 33 |
| Half lost | 4 | 4 | 6 | 18 | 1 | 35 | 16 |
| None | 0 | 0 | 10 | 18 | 0 | 42 | 0 |

- **Only arrivals count.** Every unit that arrived was on a line in the saves taken a few days after each allocation. France built exactly what its oil allows at 0.06 per vehicle.
- **Same units used twice.** With all 8 steel on its lines and 2 more needed, Israel's basic goods recipe still counted 8 steel. `cwic_cg_sync_resource_pools_from_vanilla` reads production, which includes deliveries, and does not subtract what lines consume. This predates the trade rework and also applies to domestic resources.
- **Output without inputs.** Basic and durable goods never fall below half of plan. Israel made 18 of 35 basic goods with no steel at all, and electricity already held it to 18 in the other months, so losing its steel changed nothing. Vehicles and electronics have no such floor.

**Natural 1980, 410 days.** On the same rules: 6,333 orders, 30.82 D paid, every payment reconciled and no unexplained foreign exchange movement. No threat, no losses and no lost port. 17 orders refused, all Vietnam's (VIN).

## Consumer goods use and order leftover supply, 2026-12-23

**Status: live, run in the game on 2026-12-23** ([results](#game-results-2026-12-23)). Approved after the [trial](#trial-consumer-goods-from-leftover-supply-2026-12-23) below, which describes the reasons and the expected numbers.

- **Recipes** read `resource@` for steel, aluminium, oil and tungsten: what production lines and exports leave over. Electricity and the 50% minimum for basic and durable goods are unchanged.
- **Needs.** The monthly goods plan stores in `cwic_cg_need_<item>`, rounded up, the inputs of what electricity allows: each good's plan is first cut to its coal cap, never below the output kept without inputs (the 50% minimum for basic and durable goods, half the plan for vehicles and electronics). Rare earth relief lowers the tungsten need.
- **Orders.** Automatic purchasing adds the need to the production-line deficit. The purchasing ledger, the monthly allocation and the list of sellers for manual orders all keep a seller's own need back.
- **Electronics** are planned from total rare earths, so a country with none left over still plans and orders them. This differs from the trial.
- **Trade tab.** A line under the order rows shows the monthly need of each material, red when less is left over. Its tooltip shows both numbers.
- **Economy disabled.** Its single startup calculation keeps the old total supply, so the frozen baseline does not change.

### Game results, 2026-12-23

Run on `eba06696b3` plus two Trade tab fixes below, in the headless sandbox without a Steam session (no DLC).

- **Inputs fixture.** Passes. Israel's lines hold all its delivered steel (8, 4 and 0 units), and its basic goods recipe now finds no steel after them in every month, against 8 before. France builds exactly the vehicles its oil allows (33, 16, 0). No error from the changed files.
- **Other fixtures.** The default, `--sea`, `--commitments` and `--succession` cases all pass fresh and after a binary reload. Holding back recipe inputs did not change any expected result.
- **Disabled.** Consumer goods output after the startup calculation is identical for every country to `e8f00f1644` with the same rule. Only native resource balances differ, as AI production does between runs. The order panel, including the needs line, stays hidden.
- **Errors.** The one new-looking startup error, `CWIC_game_rule_triggers.txt:88: Invalid Scope`, also appears on `e8f00f1644` in both modes.

Natural runs of 410 days, monthly world averages from day 75 on:

| Start and arm | Basic | Durable | Vehicles | Electronics | Basic coverage | Short of steel for the plan | Trade bills, D |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1949 live (trial) | 5,968 | 1,064 | 247 | 248 | 81.1% | 21 countries | 26.7 |
| 1949 leftovers and orders (trial) | 5,995 | 1,087 | 256 | 248 | 81.6% | 3 | 29.6 |
| 1949 built | 6,006 | 1,072 | 252 | 248 | 80.8% | 2.0 | 28.8 |
| 1980 live (trial) | 5,384 | 988 | 203 | 237 | 88.0% | 18 | 30.8 |
| 1980 leftovers and orders (trial) | 5,474 | 1,008 | 237 | 211 | 88.3% | 1 | 33.6 |
| 1980 built | 5,455 | 1,003 | 226 | 242 | 88.4% | 1.2 | 33.8 |
| 1949 need after electricity | 6,015 | 1,066 | 253 | 249 | 81.0% | 1.7 | 29.3 |
| 1980 need after electricity | 5,396 | 1,000 | 224 | 241 | 88.3% | 1.5 | 33.6 |

- **Electronics.** Britain plans 18 to 23 a month in 1980 and makes most of them; France makes 14 to 18. World output is back at the live level.
- **Accounts.** `trade_settlement.py check` reconciles both runs. `commitments` finds one shortfall: Nicaragua's September 1949 bill of 0.012 D on an empty treasury, covered by its automatic draw. Orders refused: 10 for Pakistan (1949) and 14 for Vietnam (1980), all for reserves.
- **Countries at crisis level 2 or worse:** 14.9 (1949) and 52.5 (1980), against 12.8 and 53.2 in the trial arm.
- **The 50% minimum.** Basic goods made above what the metals allow: 50 a month in 1949 (17 countries at some point) and 10 in 1980 (8). Durable goods: 29 and 19. Without orders the trial put this at 890 to 970 basic goods a month.

**Over-ordering.** Electricity holds basic or durable goods below what the metals allow in 88 countries a month in 1949 and 83 in 1980, most of the world. Their need is 208 (1949) and 191 (1980) steel a month, of which the output electricity allows does not use 78 and 70. These countries received 320 and 365 steel a month in all, for lines and recipes, so at most 36 and 41 steel a month was bought and not used: under 9% of world steel deliveries and about 1.5% of trade bills. Aluminium: at most 6 a month.

**Need after electricity, 2026-12-23.** The need is now computed from the plan after the coal cap (see Needs above); the 50% minimum is kept. Rerun of both natural starts and `--inputs`:

- Steel needed by the electricity-held countries (86 a month in 1949, 83 in 1980): 208 to 142 in 1949, 191 to 137 in 1980. They received 286 and 334 steel a month for lines and recipes, against 320 and 365 before.
- Steel those countries still need beyond what their output uses: 42 (1949) and 41 (1980), under half a unit each. This is the round-up of each need to whole units, not electricity.
- Output is unchanged within run-to-run noise (rows above). Countries short of steel for their plan: 1.7 and 1.5. Crisis level 2 or worse: 14.3 and 50.7.
- `trade_settlement.py check` reconciles both runs; `commitments` again finds only Nicaragua's 0.012 D bill of September 1949, covered by its draw. `--inputs` passes unchanged: Israel's lines hold 8, 4 and 0 steel, France builds 33, 16 and 0 vehicles.

**Trade tab, 1280x720.** Checked as the USA (1949, 1980), North Korea (short of steel), Vietnam (short of light metals and petrochemicals), Uruguay and Guatemala. The needs line, its tooltip, red numbers, the tighter order rows, Open Orders and a refusal for reserves under the needs line all show correctly. Two defects were fixed:

- The USA's line ran past the panel and cut off the steel need. The label is now "Goods inputs:".
- A need of 0 showed red when production lines already ran a deficit. A number is now red only when something is needed.

## Firm reservations, 2026-12-23

**Status: live, run in the game on 2026-12-23.** Approved after the measurement below. Raw automatic orders were already firm: they are re-matched every month against a ledger of uncommitted surplus and were never short. Every shortfall was a consumer-goods order.

### Measurement before the change

Natural runs of 410 days from both starts, read from `CWIC_M1;ALLOC`:

- Consumer-goods orders asked for 3,273 units a month in 1949 and got 2,301; in 1980 they asked for 3,816 and got 3,120. Basic goods were 760 of the 972 units missing in 1949. About 52 rows a month were short, and 30 to 40 got nothing.
- The cause was acceptance. A CG order was accepted against `cg_*_offer_applied x 0.8 - promised`, a share of gross output before the seller's own consumption, while delivery uses the surplus left after it. The USA took orders for 159 basic goods a month in 1949 and delivered 23; Britain took 58 and delivered 0. The promise was also released after two months while the row stayed open.
- Older rows lost supply to newer ones through country order for only 30 (1949) and 16 (1980) units a month.

### Rules

- **Acceptance.** `cwic_trade_cg_free` gives what a seller can still accept: its surplus now plus what it already sends (`resource@cg_<good> + cwic_td_cg_<good>`, the quantity the allocation uses), within 80% of its output as before, less the CG units it has promised. Automatic orders and the Trade tab both choose sellers with it.
- **Promises.** `cwic_trade_record_request` holds every accepted CG row's quantity at the seller (all sources). The hold lasts as long as the row and is released when it closes, stops or is reduced by hand.
- **Delivery order.** A row that received something in the last allocation is firm. Firm rows are served before new ones; within each, subject, then targeted, then ordinary rows. Each of the six groups shares a seller's free surplus of an item in proportion to what its rows ask, in hundredths; a final pass in the same order hands out what rounding left. Country order no longer decides who goes short.
- **Release.** A row closes for zero delivery (reason 2) only after two allocations in a row in which nothing was sent to it (`cwic_trq_zer`), so a firm row survives one bad month. Rows waiting for a lost port do not count.

### Results

Same runs after the change (fixtures fresh and after reload: default, `--sea`, `--commitments`, `--succession` all pass):

| Start | Arm | CG asked | CG delivered | Short | Of which got nothing | Basic coverage | Crisis 2+ | Trade bills, D |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1949 | before | 3,273 | 2,301 | 972 | 684 | 81.0% | 14.3 | 29.3 |
| 1949 | firm | 3,323 | 2,567 | 756 | 201 | 83.6% | 11.2 | 29.6 |
| 1980 | before | 3,816 | 3,120 | 697 | n/a | 88.3% | 50.7 | 33.6 |
| 1980 | firm | 4,092 | 3,426 | 666 | 128 | 91.8% | 49.9 | 34.0 |

- Deliveries rose by 266 (1949) and 306 (1980) units a month. Units on rows that got nothing fell from 684 to 201 a month in 1949. What remains short is mostly shared pro rata.
- Accounts reconcile in both runs; `commitments` finds only Nicaragua's 0.012 D bill of September 1949, covered by its draw. No error from the changed files.
- **Remaining shortfall.** Seller output swings from month to month. In a 70-day trace the USA made 1,826 basic goods at the start, then 616, 566 and 931, so a surplus accepted in one month was gone in the next. The allocation runs on the 1st, before sellers' monthly goods production, so it delivers against the previous month's surplus: the USA sent 400 units while its own balance fell to -503. A trial that accepted only the lesser of this month's and last month's surplus cut the shortfall to 474 (1949) and 535 (1980) but delivered less (2,400 and 3,377) and left more countries in crisis (15.9 in 1949), so it was not kept. Moving the allocation after production, or limiting sellers to the surplus after their own consumption, is open.

### Allocation after production, 2026-12-23

A 70-day probe logged every country's `on_monthly`: all 185 fire on the 1st at 01:00, UNS 144th and the USA 61st. Goods production therefore already ran before the allocation, but `resource@` shows the new output only a day later, so the allocation sold last month's surplus. UNS's `on_monthly` now only sets `cwic_trade_tick_due`; `on_daily_UNS` runs the whole world tick (credit work, succession sweep, sea, purchasing, allocation, freight, both markets, Marshall aid and private pools) on the 2nd. Every close now bills the allocation of the 2nd of the previous month; before, countries after UNS billed the same day's.

| Start | CG short a month | On rows that got nothing | Basic coverage | Crisis 2+ | Trade bills, D |
|---|---:|---:|---:|---:|---:|
| 1949 firm (above) | 756 | 201 | 83.6% | 11.2 | 29.6 |
| 1949 after production | 531 | 173 | 83.0% | 10.6 | 28.2 |
| 1980 firm (above) | 666 | 128 | 91.8% | 49.9 | 34.0 |
| 1980 after production | 542 | 122 | 92.4% | 48.8 | 33.6 |

Accounts reconcile in both runs; `commitments` again finds only Nicaragua's 0.012 D bill of September 1949.

Three fixture schedules assumed a same-day allocation and were corrected; the game behaved as designed in each. `--sea` logs the port at day 73, after the 2 August sea update. `--succession` annexes ECU on day 73, after the 2 August allocation, and RYU on day 10, before the first one. The RYU annexation had also been silently dropped: the day-10 war events overwrote it in the overlay. Same-day events are now merged. All four fixtures pass fresh and after reload.

## Trial: consumer goods from leftover supply, 2026-12-23

Recipes that read only what production lines leave over, on `e8f00f1644` with throwaway overlays. **No game code changed.** One hands-off run of 410 days per arm and start. The 50% minimum for basic and durable goods stayed in every arm.

- **Live:** recipes read `resource_produced@`, as now.
- **Leftovers:** steel, aluminium, oil and tungsten pools read `resource@`, floored at 0. Electricity is unchanged, because factories burn it and lines do not.
- **Leftovers and electricity:** the same for `coal` too.
- **Leftovers and orders:** leftovers, and each country's planned recipe inputs, rounded up, are added to its automatic import need and withheld from its exports.

Monthly world averages from the third close on:

| Start and arm | Basic | Durable | Vehicles | Electronics | Basic coverage | No steel for planned basic goods | Trade bills, D |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1949 live | 5,968 | 1,064 | 247 | 248 | 81.1% | 21 countries | 26.7 |
| 1949 leftovers | 5,802 | 1,035 | 246 | 248 | 81.0% | 58 | 27.0 |
| 1949 leftovers and electricity | 5,706 | 1,021 | 244 | 249 | 80.1% | 58 | 26.8 |
| 1949 leftovers and orders | 5,995 | 1,087 | 256 | 248 | 81.6% | 3 | 29.6 |
| 1980 live | 5,384 | 988 | 203 | 237 | 88.0% | 18 | 30.8 |
| 1980 leftovers | 5,218 | 948 | 188 | 213 | 87.5% | 59 | 30.6 |
| 1980 leftovers and electricity | 5,107 | 940 | 180 | 204 | 86.2% | 59 | 30.6 |
| 1980 leftovers and orders | 5,474 | 1,008 | 237 | 211 | 88.3% | 1 | 33.6 |

- **Why leftovers alone fail importers.** `cwic_trade_purchase_need` orders only the production-line deficit, so a deficit country imports up to zero and its recipes get nothing. In these arms about 890 (1980) and 970 (1949) basic goods a month came from the 50% minimum without any steel.
- **Orders repair it.** World recipes need about 510 steel, 210 to 230 aluminium, 40 to 60 oil and 16 to 30 tungsten a month. Unmet production-line needs did not grow. Trade bills rose by 11% in 1949 and 9% in 1980.
- **Electronics in 1980.** Britain (17 a month) and France (8) stopped. Section 2D plans electronics only if the pool already holds tungsten; both have none left over, so they plan none and order none. Let the plan read total supply and only the use read leftovers. Not tested.
- **Stability and crises.** Average stability moved by at most 0.6 points. Countries at crisis level 2 or worse went from 12.5 to 12.8 (1949) and from 51.8 to 53.2 (1980) with orders.
- **Accounts.** All eight runs reconcile, and no overlay file produced an error.
- **Limits.** One run per arm, and AI games diverge, so differences of a percent or two are not proven. Players who buy by hand would have to order recipe inputs themselves, and nothing shows them the need yet.

## Resource rights, 2026-12-23

**Engine behaviour (probes, 1949, PER grants the USA Khuzestan, state 413).**
- `give_resource_rights` moves the state's output from the owner's pool to the holder's. PER fell from 500 to 249 oil, and the USA rose by 223: each country applies its own resource factor to the state's 185.9.
- When the state changes owner, the engine drops the right.
- War ends it for good: PER kept the oil after a white peace.
- `remove_resource_rights = var:x` works in the holder's scope.
- There is no trigger that reads a right.

**Live grants before the change.** Only two moved anything:
- PDG to the SOV: Ipeiros, 185 (8 steel, 2 chromium).
- BRU to ENG: Brunei, 783 (4 oil).

Four grants are on states with no resources: PER to the USA on 411 and 412 (oil), the KMT event on 1580, and BUL to the SOV on 212 (that focus adds tungsten to 212 first). `sd_complete_effect` has no caller. All 38 removals cleared grants from the commented-out `04_mtg_on_actions.txt`. `PER_Nationalize_the_AIOC` removed ENG's rights and left the USA's.

**Rule (approved).** The holder pays the owner a royalty of half the world price on the state's output. The output is the state's `resource@`, before either country's factor.
- Each right is a source 6 row: compulsory, no freight, settled, collected and inherited like any other leg, with FX.
- The allocation books the row's quantity without moving goods, because the engine already moved them.
- While a third country controls the state, the quantity is 0. A row at 0 closes after its last bill, and a new one opens at the current price once the right flows again. Rows also age out after 12 months and reopen at the new price.
- War or an embargo between holder and owner ends the right: the tick calls the native removal and drops the entry. An embargo is approved to end it because the engine would keep moving goods under one.
- An entry whose state has changed owner is dropped.

**Code.**
- `cwic_trade_rights_register` runs after each live grant and records holder entries (`cwic_rr_st`, `cwic_rr_own`, `cwic_rr_k`, `cwic_rr_rid`).
- `cwic_trade_rights_unregister` runs after each removal.
- `cwic_trade_rights_world` runs in the UNS tick, after purchasing and before the allocation.
- `PER_Nationalize_the_AIOC` now removes the USA's right on 413. The no-op removals were dropped: the NGA, LBA, COG and IRQ focuses, and the five French blocks in `ic_pulse`.
- `ordinary_finance_census.py` reads the 11 changed content files at `3180bee5c1` while their contents match `RIGHTS_SHA256`.

**Game test.** In the same probe, a register call opened oil (185.93 at 0.75) and rubber (1 at 0.25) rows on 2 June, and they were billed 0.139 D and 0.00025 D on 1 July.
- A war or an embargo closed the rows with reason 1 at the next close. The next tick removed the right: PER went back to 500 oil.
- A new grant after the embargo was lifted opened new rows.
- Moving the state to IRQ dropped the entries. The last allocation was billed, and the rows then closed with reason 2.
- `trade_settlement.py check` reconciles every run.

**Trade tab.** Royalty rows say "Royalty on resource rights, at half the world price." (`cwic_tov_auto` 2). The PER to USA peace grant (`USA_Persian_War_Ends`) now gives Khuzestan, 413, instead of 411 and 412, which have no oil.

## Calibration, measure only, 2026-12-23

**Method (approved).** Three natural runs of three years at each bookmark, no rule or number changed. `./sandbox.sh calibration [YEARS] [REPS] [STARTS]` builds `trade_runtime.py build DIR --natural --calibration YEARS`, which logs monthly `TRR;cal`, `TRR;pop` and `TRR;price` rows on the 3rd and a daily `TRR;tick`. `calibration_report.py LOG...` writes the tables. All six runs reached the end, every log passes `trade_settlement.py check`, and the error logs have no entries from the new code.

| Measure, mean of 3 runs | 1949 | 1980 |
|---|---:|---:|
| Basic goods short | 42.1% | 44.7% |
| Durable goods short | 44.4% | 40.6% |
| Vehicles short | 34.5% | 67.3% |
| Electronics short | 22.8% | 47.6% |
| Basic coverage | 80% | 84% |
| Durable coverage | 87% | 87.5% |
| Vehicles coverage | 65% | 51.5% |
| Electronics coverage | 67% | 50.5% |
| Countries in a CG crisis of 2+ | 7.1 | 45.3 |
| Ordinary pairs short 3+ months running | 14.6% | 12.3% |
| World cash, start to end | 1377 to 5950 | 4605 to 29100 |
| Countries below 0 X | 0 | at most 1 |
| Orders refused in 3 years | 56-74 | 34-56 |
| ms per day | 586-849 | 600-766 |
| Extra ms on the 1st and 2nd | 210-250 | 255-275 |

**Findings for review.**
- Raw goods are never short and no raw seller ran out. Every shortage is consumer goods.
- The longest streaks last the whole run: SPR, CHI, FRA and HOL basic goods in 1949; TUR, PRC, JAP and HOL basic goods in 1980.
- Prices: in 1949 food falls from 0.50 to 0.20 (floor 0.15) and rare earths rise from 2.0 to 3.77 (5.61 in one run); aluminium ends at 1.31 and steel at 1.14. In 1980 chromium rises from 10 to 19 (27.17 in one run).
- Cash piles up. The SOV goes from 197 to about 2900 (1949) and from 706 to 12447 (1980); ENG, JAP and the USA also accumulate.
- GDP growth per year against Maddison, 1949: USA 2.36 (3.61), RAJ 2.83 (3.74), KUW 0.5 (5.13), SGP 2.8 (7.66); JAP 7.7 and KOR 6.35. In 1980: USA 2.57, RAJ 2.80, KUW 1.1, and SGP 27.5, which goes from 75 to 153 and needs a look.
- The three 1980 runs are almost identical, so repetitions there add little.

No rule or number has changed. Proposals wait for review.

## Player views, 2026-12-23

- **Order history.** A human's closed order stays in the order list for three closes with its reason (`cwic_tov_state_10`-`15`): finished, war or embargo, seller gone, aged out, refused, or cancelled before anything arrived. `cwic_trade_history_add` records up to 20 rows; `cwic_trade_history_age` drops them.
- **Resource rights on the Reserves page.** "Resource rights" shows last month's royalties, received less paid (`cwic_rr_last`); the tooltip gives the amount due at the next close (`cwic_rr_due`).
- **Trade tab and pie.** Both read settled legs: in a 1949 USA game the tab showed exports 1942.2M and imports 141.8M for September, and the log's settle row has 1.94228 and 0.14188 D. The pie's Trade line was 1.94B.
- **Game test** (USA 1949 and POL 1980, at 1280x720 and 1920x1080). A +1 then -1 before delivery left "Your order. Cancelled before anything arrived." It was still listed after the August and September closes and gone after the November close. The rights line showed -0.139B with -0.139 due. POL showed its bloc clearing balance, 0.16B, and the whole page fits at 1920x1080. Tooltips print `$$` literally, so the target and rights tooltips now say "billion".

## Import controls, 2026-12-25

A human with automated purchasing on sets High, Normal, Low or Off for each of the ten goods and one monthly limit for all automatic orders (none, then 1M to 5000M). Defaults, Normal and no limit, buy as before. AI countries never use these rules (`cwic_trade_auto_rules`).

- **Limit.** It covers the price and freight of open automatic orders. Orders placed with `+1` do not count. An order is trimmed to the room left; higher priorities are served first.
- **Off, or automation off,** applies at the next monthly matching, on the 2nd. Delivered goods are still billed. Before this, switching automation off left consumer goods orders open for up to a year.
- **Order list.** Automatic raw orders replaced by the monthly matching no longer show as failed or as a $0 last bill. A stopped goods order says so.

**Evidence.** `trade_runtime.py --automation`: 16 of 16 cases fresh, 4 of 4 after binary reload, ledger clean. `commitments`, `reserves`, `enabled` and `disabled` pass. Real clicks as USA and ITA at 1280x720: a 20M limit cut ITA's July oil order from 44 to 12 units (19.8M); Off billed July and placed no August order. The checker now stops at the done marker and counts events between the checkpoint marker and the save. ITA is no longer short of consumer goods by itself, so the reserve fixture forces one shortage.
