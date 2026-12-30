# Economy rework: International Finance, trade and Industrial Capacity

**Primary workspace: `econ-ic-rework`.** Develop, test and revise this spec on that branch. `development-branch` is release staging for bug fixes and finished content. Its copy of this document is for reference.

Status: [Phase 1 audit complete](economy_phase_1_audit.md). The owner approved [Draft 06](economy_prototype.html) on 2026-12-22. It rebuilds Draft 04 on the live Finance and Trade windows and the Phase 2 rules in force on 2026-12-22. The [Phase 1.5 internal handoff](economy_phase_1_5_handoff.md) is complete; additional developer feedback and its disposition are pending. Phase 2A has begun with an opt-in, non-posting [monthly recorder](economy_finance_trade_inventory.md#production-recorder-cwic_ft1). Native settlement remains authoritative. Numerical weights and rates are calibration candidates. Game paths are relative to `Cold War Iron Curtain/`.

**Resume here:** [First implementation handoff](economy_rework_handoff.md) · [Finance and Trade inventory](economy_finance_trade_inventory.md). Keep B14's single charge and B17's basic-first orders with accumulator locking and a 70% construction floor as test controls. [B20](economy_phase_2_preparation.md#b20-shared-steel-lots) shared one seller reservation across buyers and closes. Compare against live postings without spending or supplying twice. Q7 is approved: retire Disabled only after delegation, content conversion and migration checks pass.

## 1. What a country can afford and what it can produce

A small country must be able to import one unit of steel, buy foreign equipment and keep a domestic construction project running at the same time. The constraints should be money, access to suppliers and delivery capacity. Neither purchase may require a spare civilian factory, even temporarily.

| Measure | Determines | Does not confer |
|---|---|---|
| Real GDP by state and sector | Domestic output, tax base and potential for industrial production | A spendable balance |
| Industrial Capacity (IC) | Domestic construction, consumer goods and military production | Foreign purchasing power |
| Treasury and foreign exchange (FX) | Ability to fund expenditure and settle foreign obligations | Domestic manufacturing capacity |

International Finance owns the accounts. Trade and procurement submit transactions to it. The economy screen shows how output becomes IC and how IC is allocated. Keep the in-game name **Industrial Capacity** and the script prefix `cwic_ic_`; `IC_` in filenames already means Iron Curtain.

```mermaid
flowchart LR
    DEV[Workforce, education, capital] --> POT[Sector potential]
    POT --> GDP[Real state output by sector]
    RES[Extraction] --> GDP
    GDP --> IC[Domestic IC]
    GDP --> TAX[Tax base]
    TAX --> FIN[International Finance]
    FIN --> INV[Investment]
    INV --> DEV
    FIN <--> TRADE[Trade and foreign income]
    FIN --> BUY[Foreign procurement]
    IC --> CIV[Construction]
    CIV --> DEV
    IC --> CG[Consumer goods]
    IC --> MIL[Domestic production]
    MIL --> STOCK[Equipment stocks]
    BUY --> STOCK
```

### 1.1 Phase 1.5: interface design before implementation

Open `docs/economy_prototype.html` locally in a browser. Keep this review copy self-contained and outside the mod. Use CWIC visual assets where portable. No runtime dependency on HTML, save files or online services. The final interface must fit native HOI4 controls, including at 1366×768. The existing `countryfinanceview` in `interface/Finance_Tab.gui` is a 624-wide scrolling panel; evaluate a wider report against that constraint before committing to a native layout.

| Stage | Review deliverable |
|---|---|
| A — Navigation | One country and date context across Overview, Budget, Foreign exchange, Industry, Sectors, Trade, Arms market and World report. Route warnings to the relevant decision. |
| B — Interactive draft | Compare the 11 audited economies at both starts. Keep raw observations separate from scenario assumptions, label units and show the source of derived numbers. |
| C — Scenarios | Try a US allocation shift, Soviet bloc settlement, Ghanaian commodity shock, Kuwaiti concession and Singaporean import shortage. Include a failed purchase, cancellation and a comparison with a rival. |
| D — Owner review | Walk through each task without instructions. Record confusing names, missing explanations, excessive clicks and low-resolution problems. Revise before approving a screen. |
| E — Handoff | For each accepted field record owner, units, update time, saved versus derived status and visibility. For actions record gates, costs, AI equivalent, cancellation and failure feedback. Test any browser interaction that may lack a native equivalent. |

Draft 06 uses two independent audited starts and marks every page as in the game or proposed. Its monthly close follows the live order, hold, locked-price, billing, private-trade, loan and Marshall aid rules. Seller stocks, shortages, loan limits, arms terms, sector readings and political power are samples; GDP and prices stay fixed; private trade covers 11 countries and is shared by GDP. Country switching, the close button, stress tests and reset sit in a review desk outside the game window.

**Architecture for review.** Three top-bar windows, each a 624 px panel docked at the left edge below the 78 px top bar (`show_position x=-6`), with title, Help, Close, balances and tabs fixed and the page scrolling below. The live Finance window scrolls as a whole, so fixed tabs need an inner scrolling container and native proof:

| Window | Top-bar entry | Pages |
|---|---|---|
| International Finance | `finance_topbar_button` in `after_intel_agency_button` (the vanilla `intel_agency_button` is moved off-screen) | In the game: Overview, Fiscal Policy, Economy, Borrowing, Current Debts. Proposed second row: Foreign Exchange, Industry, Sectors, World Report |
| Trade | Vanilla `trade_button`; replaces `countrytradeview` content | Commodity exchange |
| International Arms Market | New CWIC button beside Finance; vanilla reaches `countryinternationalmarketview` only from the Construction screen (`open_market_view_btn`) | Supplier, catalogue and purchase agreement |

All content is single-column; the world report uses metric buttons and a four-column table instead of an eight-metric grid. Cross-window links keep a return route. One accepted contract must appear consistently in every view; navigation, help and display refreshes never post money.

The [native audit and field contracts](economy_phase_1_5_handoff.md) govern screen ownership, timing, units, visibility, controls to retain and native tests. Existing lists, graphs, pie segments and the economy guide provide reusable patterns. The trade overlay parent, scorer ordering, market isolation, UI scaling and hidden-window costs still need native proof. Browser review does not clear those gates.

Close Phase 1.5 after the remaining developers have reviewed the prototype and any accepted changes are reflected in the layouts and contracts. Native runtime checks belong to the phase that implements each control.

### 1.2 World Economic Report

Publish a common annual snapshot after all countries close the same period. Cache rankings rather than sorting the world every frame. Support country search, region and bloc filters, rival comparison, current rank, annual rank movement and change since entry. Annual and decade reports should explain overtaking milestones. Distinguish global rank from filtered rank and show sample size. Tie equal values, exclude unavailable observations rather than treating them as zero, and mark new entrants and territorial breaks. Never splice the two independent bookmarks into a growth series.

| Lens | Candidate comparisons |
|---|---|
| Size and growth | Constant-price GDP, per head, world share, annual and five-year growth, productivity |
| Industry | Effective IC, manufacturing value added, modernisation, energy utilisation |
| Finance and trade | FX, external debt, credit, import cover, exports, imports, balance and commodity concentration |
| Living standards and resilience | HDI, consumption, unemployment, education, food and energy security |

Separate national scale, development relative to starting conditions, and bloc strength. Sum additive measures once per member, weight ratios by their denominators and net internal trade. Show membership changes. Overlapping alliances and economic groups cannot be added together. A small country can lead on living standards or diversification without competing on GDP.

For an optional end-of-campaign Cold War assessment, compare economic output, industrial and technological capability, international economic influence, military capability, diplomacy, living standards and stability. Show component scores and sensitivity to weights; avoid rewarding GDP repeatedly through correlated measures. No automatic winner, agreed weights or victory trigger in this stage. Assess whether the result explains a campaign before tying it to victory.

## 2. International Finance and settlement

### 2.1 One set of accounts

[Phase 2 preparation: accounting, engine evidence and settlement](economy_phase_2_preparation.md) defines the proposed D/X accounting convention, delivery experiments, transaction lifecycle and worked acceptance cases. Use raw domestic and reserve points without redenomination for comparison. The historical scale, safe engine range and live conversion policy remain gates. No gameplay change or delivery architecture is approved by this preparation.

Extend `common/scripted_guis/Finance_Tab.txt` and the existing `CWIC_fx_reserves` account. `IC_Economic_Scripted_Effects.txt` already initialises reserves and handles peg intervention; `IC_Inflation_Effect.txt` also draws on them. Reconcile those flows with the ledger before adding new debits. Preserve the existing reserve graph and show the monthly change by cause.

Keep real output in annualised constant-price units, budget flows in monthly domestic money and external flows in monthly settlement currency. Document conversion from existing script units, price bases and exchange rates before calibrating. Historical PPP dollars are a comparison series, not dollars the treasury can spend. Convert annual flows once, never divide an outstanding balance by twelve.

**Phase 1 accounting baseline.** The [audit](economy_phase_1_audit.md) reconciles raw save units, not real dollars. `grossdomesticproduct` is annual; divide by 12 once for monthly bases. `currentMoney`, `currentDebt` and `CWIC_fx_reserves` are separate stocks. `IncomeCheck` is monthly operating net; `display_balance` already deducts principal and interest. Only principal reduces debt. Include outside-pulse flows such as Soviet COMECON upkeep separately when reconciling cash. Do not post display refreshes or factory adjustments as money.

Capture operating net and service when posted. Policy previews and startup trade resync can rewrite `IncomeCheck` and `display_balance` without posting that difference. `resource_import_bill` covers six raw items; `cwic_import_bill_raw` includes four finished goods too. Only capped `resource_cost` is deducted. Offers discounted by world sales ratios are estimates, not counterparty receipts. Neither trade valuation moves reserves.

Startup comments say millions; treasury helpers and UI labels say billions. The ×1,000 display copies and /1,000 trade valuations do not establish a currency conversion. Resolve the unit, price base and exchange convention before changing postings. Current trade already credits discounted exports and charges capped imports to domestic cash without settling FX. Replace those postings where appropriate rather than adding a second charge. Retain native delivery and compensation until the zero-civ and delivery tests pass.

```
closing FX = opening FX
           + export receipts + inward investment + external aid + foreign loan draws
           - commodity and consumer imports - equipment payments - foreign services
           - external debt service - repatriated profits - capital flight
           + net central bank intervention and other reconciled FX flows
```

- A government purchase requires a budget appropriation and access to FX. The domestic cost and foreign settlement describe the same purchase in two accounts. Do not charge the treasury twice. Private imports use FX but are not automatically government expenditure.
- Domestic borrowing or money creation can fund local expenditure. Neither creates FX. Foreign borrowing supplies FX now and schedules principal and interest. Supplier credit defers payment; it does not also credit cash reserves.
- Separate settled, committed and available balances. Reserve funds for firm orders once, release on cancellation and post actual payment once. Match seller receipts to buyer payments, identifying subsidies, fees and non-cash deliveries separately.
- When funds run short, respect committed obligations and player import priorities. Curtail unfilled orders, show unpaid obligations as arrears and expose options: borrowing, aid, import restrictions, devaluation or reform. Never erase a deficit by clamping the account after granting goods.

### 2.2 Existing policy levers

| System | Channel into the economy |
|---|---|
| Personal and corporate taxes | Revenue, household demand and retained earnings for investment |
| Spending, education, health and infrastructure | Participation, skills and future productive potential |
| Inflation and exchange rates | Real purchasing power, import costs and currency pressure; do not deflate already-real growth again |
| Productivity and employment | Output per worker and utilisation of available labour |
| Foreign corporations and concessions | Capital, technology, ownership shares, taxes and profit remittances |
| Nationalisation | Retained earnings, compensation liabilities and future investment conditions |
| Debt, reserve bank and capital controls | Financing costs, currency defence and capital flows |
| Consumer goods (CG) | Household welfare, shortages, inflationary pressure and black markets |

A foreign-owned plant contributes domestic value added. Only the owner's remitted income leaves through the external account. Changing ownership alone must not create new production. Keep the existing nationalisation pressure mechanism.

## 3. Commodity trade

**Scope for Phase 2.** Settle existing resources and consumer goods first. Keep the accounts independent of the six currently priced raw resources. For each traded item specify its unit, source of supply, delivery destination, price basis, transport requirement and settlement terms. A native resource has one supply path. A scripted commodity need not occupy a native resource slot. Reserve finite goods against inventory or committed production; measure services over a period rather than storing them in a warehouse.

| Later use of the same accounts | What delivery means |
|---|---|
| Cocoa, coffee or other commercial crops | Reduce saleable harvest; credit only sales, not the whole crop |
| Industrial inputs such as metallurgical coal | Release delivered quantities to an eligible process; imports cannot also count as domestic extraction |
| Machinery and capital goods | Supply a named investment project; count imported equipment once, separately from domestic installation work |
| Licences, training, tourism and financial services | Pay for access or services actually provided; no automatic freight charge, equipment stock or permanent capacity grant |

Quotes must distinguish hard currency, agreed bilateral clearing and aid. A restricted clearing credit can offset eligible obligations only; it cannot fund unrelated hard-currency imports. Show the counterparty, outstanding balance, limit and terms for settling or carrying a deficit. This is an accounting requirement, not a requirement to build the full commodity catalogue or bloc system in Phase 2.

**Decision Q5: replace vanilla civilian-factory settlement.** `cwic_update_trade_civ_neutrality` estimates factory use from imports and adjusts offsite factories and CG. Reimbursement cannot guarantee that a buyer with no spare factory can initiate a deal. Retire compensation, corresponding deductions from true factory totals and vanilla trade payments together when monetary trade takes over. No `IC_imports` or `IC_exports` term.

Preserve ordinary, subject and targeted access, price concessions and resource rights separately. Factory transfers bundled with a treaty are not necessarily reimbursement. Resolve coal explicitly: it contributes to compensation but has no legacy import price. The shared cap and factory offset preclude an item-by-item switch without demonstrated separation.

Reuse the world market, commodity shocks, embargoes, seller lists and automatic import logic in `IC_Trade_Scripted_Effects.txt` where compatible. Audit native resource reads and writes first. A replacement must make delivered resources available to actual production and CG without duplicating native supplies or leaving a second purchasable route.

1. Calculate shortages after domestic supply, stock releases and contracted deliveries. Offer single-unit quantities, manual contracts and automatic imports with priority and spending limits.
2. Filter suppliers by exportable surplus, embargoes, access, agreements and transport capacity. Reserve offered quantities so several buyers cannot purchase the same surplus.
3. Quote commodity price, freight and insurance separately. Show supplier, domestic supply, demand, requested and delivered quantities, monthly bill and projected reserve coverage in the trade tab.
4. Settle deliveries through Finance. Reduce seller availability, credit receipts and apply delivered quantities once. Report the cause of any shortfall. Export earnings buy imports or finance investment; they do not add an automatic GDP growth bonus.

Preserve the consequences of naval disruption even if native route lines are lost. Distinguish land agreements from seaborne imports. Model port damage, merchant shipping constraints, wartime disruption, blockade severity and freight costs. If route-level data are unavailable, use a documented aggregate overseas delivery factor. Do not claim native interception parity. A shipping loss must specify who bears the cost under the contract.

**Engine gate:** demonstrate a zero-free-civ purchase, resource delivery to a production line, seller depletion, cancellation and embargo handling without native payment. Establish which convoy, port and route signals are reliable before choosing the transport model.

## 4. Foreign military procurement

Replace the vanilla international market as the primary purchasing route. A minor can maintain a military through foreign purchases without first building a domestic defence industry. Use the same settlement, access and transport rules as trade, with separate contract terms and diplomatic consequences.

| Agreement | Settlement and consequence |
|---|---|
| Commercial sale | Market price, limited political conditions |
| Government-to-government sale | Negotiated price, bilateral conditions and relations |
| Military assistance | Donor-funded or subsidised delivery, influence and eligibility conditions |
| Supplier credit | Instalments, interest, maturity and default risk |
| Surplus sale | Discounted older equipment from finite stocks |
| Licensed production | Licence fees and technology access; buyer uses domestic IC |
| Joint production | Shared investment and agreed production shares |
| Barter or bloc clearing | Committed commodity deliveries or clearing balances in lieu of cash |

Record supplier, buyer, equipment model and generation, quantity, source, currency, price, payment dates, delivery batches, political conditions, cancellation and default terms. Show monthly obligations, deliveries outstanding and the effect on reserves before acceptance. Integrate existing aid, alliances, COMECON and bilateral agreements rather than awarding parallel deliveries.

A quote becomes a contract only when the supplier reserves stock or commits future production and the buyer secures terms. Deduct physical stock once. Future batches cannot ship before production. Track paid and delivered amounts independently so embargoes, delays, partial fulfilment, arrears and cancellation have explicit outcomes. Release unused reservations and settle refunds or penalties on closure. No simultaneous resale of reserved stocks through the native market.

AI buyers compare urgency, affordable monthly payments, reserve coverage, delivery time and diplomatic eligibility against domestic production. Sellers protect their own stock requirements. Verify model-specific transfers, stock reservation and native-market isolation before committing to the catalogue UI.

### 4.1 Civilian capital contracts

Reuse the reservation, payment and default rules for imported machinery, production licences and technical assistance. Distinguish the equipment supplier from the lender and operating company. A licence grants permission for its term; machinery must arrive, and engineers must train local staff. Show which milestones depend on each. If deliveries stop, preserve completed work and identify the missing inputs. Do not give domestic research, a completed plant or an equipment stockpile merely for signing.

## 5. State output, sectors and development

### 5.1 Potential and actual output

`cwic_calc_state_output` in `IC_Econ_2024.txt` currently derives `cwic_bld`, jobs and output partly from civilian and military buildings. Using that output to grant factories would feed the result back into its own inputs. Replace factory-derived jobs and output together. Offsite factories never enter state potential, employment or growth calculations.

Store underlying annualised real output by state, updated monthly. GDP is a flow; the stored level carries productive activity between months. Track extraction separately. One candidate update for non-extractive sectors:

```
P = workforce × real productivity × developed capacity per worker
P_i = P × sector_share_i × sector_productivity_i
normal_i = clamp(previous_normal_i + adjustment_i × (P_i - previous_normal_i), 0, P_i)
actual_i = normal_i × utilisation_i
```

Shares sum to one within the non-extractive economy. Normalise sector productivity against the calibration base. `adjustment_i` is a monthly fraction in [0,1]; utilisation is in [0,1]. Test an annual gap closure of 4% as a starting point, not a guaranteed annual growth rate. Calibrate recovery separately from long-run development. Initialise productive potential consistently with starting output; do not force an unexplained first-month contraction.

- `cwic_wf`, `cwic_pi`, skills, employment, infrastructure and productive investment inform potential. Audit their units and replace the current jobs contribution of removed buildings. Convert development, SEZ and focus bonuses into specific potential or utilisation effects with durations.
- Investment changes future capacity. Idle labour, financial crises, sanctions, input shortages and temporary damage reduce utilisation. Lasting destruction reduces capacity until repaired. Do not compound a temporary shock into permanent decline or charge the same outage twice.
- State output remains attached to the state. Sum controlled output once, with occupation limiting the usable share. A transfer removes access for the previous controller; conquest must not duplicate or reset output. Protect basic subsistence separately from industrial output.

### 5.2 Extraction, prices and concessions

```
real extraction value added = extracted volume × base real unit value added
current extraction income   = extracted volume × current net unit price
real state GDP              = sum(actual_i) + real extraction value added
```

Use consistent annualised volumes for GDP and monthly sales for receipts. Deduct intermediate inputs when valuing extraction and count processing margins separately. Current income replaces last month's income; never add rent to the carried output level. An unchanged well at unchanged prices does not produce compounding growth.

A price crash immediately lowers current income, export receipts on sales and applicable royalties. It does not mechanically reduce physical output at constant prices. IC can subsequently fall through lower utilisation, import shortages, reduced extraction or investment cuts. Show real output and current income separately. Use one price series for trade and producer income, including Suez, the 1973 embargo, the 1979 shock and the 1986 glut.

Concessions split royalties, profits and remittances. Only exports earn external receipts. Retained earnings can finance diversification, housing and infrastructure. Sustained labour demand can attract migrant workers subject to jobs, housing and policy; oil income alone does not create workers.

### 5.3 Sector composition and economic situations

**Decision Q8: global decade events, national situations and smaller content-driven shifts.** Maintain shared modifier groups rather than a curve for each country. Separate the share of workers and capital in a sector from its current profitability and its ability to support domestic industry.

| Decade | Global opportunities and pressures |
|---|---|
| 1950s | Reconstruction, electrification and heavy industry |
| 1960s | Mass manufacturing, consumer durables and petrochemicals |
| 1970s | Energy insecurity, inflation and industrial restructuring |
| 1980s | Automation, electronics, finance and services |
| 1990s | Global supply chains, outsourcing and information technology |

- A global event every ten years sets the era's relative returns and technology opportunities. Replace the previous era's modifiers. Initialise the correct era in each bookmark; reloads must not stack events.
- National economic situations apply groups of sector modifiers based on development, policy and measured composition. Examples: agrarian economy, import substitution, export-led industrialisation, resource dependence, mature industry, commercial centre, planned heavy industry, isolation and stagnation. Use separate entry and exit thresholds to avoid monthly oscillation. Document which situations can coexist.
- Focuses, decisions, plans, laws, technology and foreign investment make smaller shifts in relative returns, capacity or transition speed. Use country-specific overrides for historical exceptions. A Korean export drive should redirect investment over years; a decade event cannot turn existing factories into banks overnight.
- Physical assets and workforce allocation anchor state specialisation. Returns influence where new investment goes. Shift shares gradually within labour, capital and building constraints. Normalise after transfers; provide a starting mix for states with no developed slots. Avoid rewarding a single high-value building as if it employed the entire state.

### 5.4 Physical construction

| Building | Function |
|---|---|
| Industrial districts or parks | Manufacturing potential and employment, never a direct grant of civs or mils |
| Infrastructure | Merge `state_infrastructure` and `infrastructure`; productivity, supply and damage exposure |
| Power plants | Soft utilisation penalty for shortages; severe outages can halt affected production (Q1) |
| Dockyards | Remain physical, coastal and vulnerable to damage (Q3) |
| Extraction sites and processing capacity | Deposits constrain extraction. Locate refineries and processing in real states; develop steelmaking within industrial districts subject to §5.7. |
| Agricultural complexes | Food supply and agricultural output constrained by land and demand; no direct factory grant |
| Office parks and tourism | Commercial, financial and visitor activity; preserve office gates for CG, expose tourism to instability and war |
| Water, housing, schools and hospitals | Health, skills, migration capacity and workforce participation; water stays separate (Q6) |
| Bases, fortifications, radar and nuclear sites | Existing strategic functions |

Remove direct civilian and military factory construction in the reworked economy. Keep real targets for bombing and regional development. Rescale construction costs against net available construction after calibration.

### 5.5 Sector specialisation and advancement

The player chooses national investment priorities, major regional projects and partners. States distribute routine investment, jobs and maintenance according to local assets, skills, inputs and expected returns. Use the same allocation rules for the AI. A player should be able to pursue electronics exports without assigning individual buildings or adjusting every state's workforce each month.

Keep broad building types. A building supplies space and capacity; specialisation determines the activity there. Several branches can coexist, and changing priorities directs new investment rather than converting existing plants for free. Track the mix at state or regional level where location matters, not per building level. Shares within a parent sector sum to one; a new branch must draw on available labour and capital.

| Physical base | Development paths | Constraints and choices |
|---|---|---|
| Agricultural complexes | Staple crops, livestock and ranching, commercial crops, fisheries | Food security versus export receipts; land, water, feed, suitable fishing grounds and market access |
| Industrial districts | Heavy industry and metallurgy, light manufacturing, chemicals, machinery, electronics | Input quality, reliable power, equipment, skills and access to customers |
| Office parks | Commerce and distribution, finance, tourism, administration, scientific and technical services, later computing | Professional labour, education, institutions and stability; tourist receipts depend on visitors |

Use shared advancement trees with national additions. **Research unlocks a method; investment puts it to work.** A country may also gain access through a licence, foreign investment or technical agreement. Each project names its host, prerequisites, domestic expenditure, FX obligations, construction needs, workforce, duration and measurable result. Reserve special projects for exceptional transformations. Ordinary upgrades compete for the investment budget. Focus rewards can fund or accelerate a milestone without awarding the same capacity twice.

Example: an established steel industry can modernise existing furnaces, build an integrated works or obtain foreign machinery and training. Each route can lead to higher-grade output once equipment, power and skilled staff are in place. Expansion raises installed capacity; replacement improves the equipment already there. Neither automatically secures ore, customers or affordable fuel. An economy can retain older works alongside a modern export plant.

Distinguish installed capacity, equipment modernity, workforce expertise, current utilisation and competitiveness. Use the first three to determine potential in §5.1, temporary shortages to constrain utilisation, and relative unit costs and quality to influence sales and new investment. Do not multiply GDP by five independent bonuses. Track capital vintage through a weighted measure of installed equipment, updated as investment enters service or old plant retires. A new decade advances the international frontier; it does not cut an unchanged plant's physical output overnight. Older plant can lose market share through relative labour, energy and maintenance costs. Avoid imposing the same cost again as a generic obsolescence penalty.

Some branches need several sectors. Pharmaceutical production, for example, needs technical services, trained graduates and chemical manufacturing. Count each domestic contribution once, net of intermediates. Scientific offices can support adoption or research when staffed and funded; ordinary office construction gives no blanket research bonus.

In the economy screen show sector shares, installed capacity, modernity, utilisation and the principal constraint. Let the player compare expansion against modernisation, see the next attainable milestones and inspect committed costs, progress and reasons for delays. Plans in §7 constrain these choices. Cache national totals and update project eligibility on relevant changes; avoid monthly checks for every possible branch in every state.

### 5.6 Agricultural development

Land reform, rural credit, cooperatives and commercial estates offer different routes to mechanisation, irrigation, improved varieties, cold storage and processing. Link fisheries to suitable waters and landing facilities. Distinguish increased yields from labour savings: workers released by mechanisation need accessible jobs, housing and training. Without them, record unemployment or underemployment rather than immediately granting industrial output.

Represent regionally important export crops through shared commodity rules and geographic suitability. Examples include cocoa in Ghana, coffee in Brazil, sugar in Cuba, bananas in Central America, tea in South Asia, cotton in Egypt, and natural rubber and palm oil in Southeast Asia. Keep botanical rubber distinct from the current native `rubber` key used for food. Model only commodities that change a development or trade decision.

A Ghanaian government could use cocoa sales to import machinery, expand local processing, diversify cultivation or support staple production. A world price fall reduces realised receipts and applicable taxes. The effect on imports and investment depends on export concentration, reserves, ownership and commitments. Do not also apply an automatic GDP loss for the same price shock. If beans are processed locally, subtract them from raw export availability and count only the additional processing margin.

### 5.7 Resource geography, energy and steel

Separate geological potential, surveyed and commercially recoverable deposits, installed extraction capacity, actual output and ownership. Surveying can reveal an eligible deposit, not create oil in an unsuitable state. Resource gathering operation (RGO) decisions check location, remaining development potential, control, funding and space. Domestic investors, state plans or concession holders can develop a site. Construction, damage, repair and control changes affect the physical asset; ownership determines payment rights under §5.2.

**Engine test:** try a non-menu extraction building (`is_buildable = no`) placed through a state-targeted decision, following the dam precedent in `common/buildings/00_buildings.txt` and `common/decisions/SIA.txt`. Verify native queue progress, slot use, cancellation, AI access and deposit limits. Do not assume an arbitrary state trigger works in the building definition. Compare shared slots per substantial site against a geological cap with ordinary slots for processing and support. Small resource states must retain room to diversify. If native placement fails, test a costed RGO project with equivalent time, capacity and location constraints.

Treat coal as a tradable primary input and electricity as generated supply delivered through connected grids. Thermal generation can use coal, oil or gas; hydro, nuclear and renewables provide alternatives. Test coal suitability modifiers before adding separate native resources: a lignite-rich economy may generate power locally yet depend on imported metallurgical coal. Allocate finite fuel once between competing uses. Conventional integrated steelmaking requires appropriate ore, coke and power; other processes can have different input mixes. Keep steel capacity geographically located, damageable and costly to modernise even if the standalone steel building disappears.

**Migration gate:** `resource@coal` currently contributes to state output, trade shortage checks and `Electricity_history` in `line_graph_scripted_effects.txt`. Trace native energy charges, resource definitions, production, displays and AI demand before changing the key. Prove generation, delivery and costs are counted once under every control preset. Preserve existing steel sites and their production until district-based processing can replace them in both bookmarks.

### 5.8 Mining regions and commercial minerals

Distinguish strategic inputs consumed by production, commercial commodities sold primarily for income, and local utilities such as water and grid electricity. A mineral may serve more than one market, but its physical output has one inventory. Allocate domestic use, processing, stock changes and exports against that inventory. Map existing abstractions before introducing copper, bauxite, cobalt or tin. Gemstones and precious metals can earn export receipts without new native slots. No automatic foreign income for an unsold deposit.

Use named regions where location changes the decision. Examples include Botswana's diamonds, Zambian or Colombian emeralds, South African gold and platinum, and Chilean copper. In an independent Botswana scenario compare a concession, joint venture and public operator. Show survey risk, build time, local jobs, water and land use, domestic processing, royalties, retained profits and foreign remittances. Compare spending receipts locally, investing in education and diversification, and saving a share in a sovereign fund. Fund deposits move existing assets; they do not create income or duplicate liquid FX.

Offer regional revenue sharing and infrastructure commitments where communities, operators and the treasury compete over development. Connect migration, housing pressure, environmental damage, corruption and regional grievances to existing systems and observed conditions. Do not automatically penalise every mine. Test a price collapse, disrupted exports, exhausted deposit and ownership transfer. Check local benefits, outstanding obligations, output and remittances before and after each change.

## 6. Industrial Capacity and allocation

### 6.1 Conversion

```
weighted output = sum(controlled real sector value added × sector IC weight)
domestic IC = weighted output × k × industrial efficiency
usable IC = domestic IC + explicit external industrial grants
```

Apply access and utilisation once upstream. Temporary industrial grants have an owner, duration and expiry. A foreign plant represented in productive capacity must not also grant permanent free IC. Distinguish external grants from locally financed construction.

| Sector | Illustrative IC weight |
|---|---:|
| Manufacturing | 1.00 |
| Heavy industry and processing | 1.10 |
| Construction | 0.80 |
| Agriculture | 0.30 |
| Extraction | 0.25 |
| Commercial services | 0.35 |
| Finance | 0.15 |
| Tourism | 0.10 |

Classify value added once: heavy industry is separate from other manufacturing. Construction represents the underlying sector, not current offsite civ count. Weights express domestic industrial capability, not profitability. Estimate `k` from weighted output and net gameplay targets across countries. The old US gross ratio of 0.246 IC per billion PPP dollars is not transferable to this formula.

### 6.2 Consumer goods and mobilisation

Distinguish delivery to the household pool from recipe consumption. Size purchases from the accepted order after domestic inputs, tier, points and eligibility limits. At close record applied quantities and account separately for excess. Do not reserve domestic material again for the imported share or make it available for resale. B18's fixed bundle balanced cash but routinely supplied unused goods.

For the B19–B20 comparison, a whole seller dispatch can support fractional withdrawals by several households across closes. Pay once on each recipe receipt. The seller retains unapplied inventory; it is not simultaneously native supply. This does not change ordinary arrival terms or establish a general right to store a recurring native rate. Scarce rationing, recovery and sub-tick billing remain open.

1. Calculate monthly CG demand with `cwic_calculate_consumer_goods_monthly_demand`. Account for usable imports and existing stocks once. Reserve domestic points for unmet demand up to available IC; report shortages by category and tier. A lack of inputs or an office gate cannot be solved merely by allocating more IC. Size each household order from the inputs it can actually use and recompute it at each close, so an order whose inputs are gone is released ([B16](economy_phase_2_preparation.md#b16-input-feasible-household-orders)). Fixed shares and compulsory minimum factories left idle holds and stopped small-country construction. Give basic goods the first claim on the household share and keep a construction floor ([B17](economy_phase_2_preparation.md#b17-basic-first-orders-over-three-years)).
2. `cwic_cg_allocate_monthly_production_points` currently sets **25 points per factory**; 10 is the fallback. Use one shared effective rate including modifiers for demand conversion and production. Keep fractional allocations in points. Replace the vanilla factory-count input and caps in `IC_Consumer_Goods.txt`. Preserve the four categories, tiers, resource pools, trade goods and `cwic_apply_consumer_goods_pressure_master`.
3. Allow extra CG for living standards, stability and reduced black-market pressure. Split the remainder between construction and military production with 5-point slider steps. Show requested and effective allocations, constraints and time to target. Disable duplicate vanilla CG deductions in the reworked mode.
4. Test movement toward military production at 5% of the pool per month (Q2), adjusted by economic law, industrial composition and existing defence capacity. Accumulate fractional conversion progress for small countries; never grant a whole factory above the pool. Release military capacity back to civilian use without a mobilisation delay. A shrinking economy cannot retain more assigned IC than it has.

Keep allocations closed-form. Synchronise only changed whole factory targets using `add_offsite_building` deltas against separately tracked held civs and mils. Do not remove unrelated grants. Preserve stable production lines rather than rotating a fractional factory on and off each month.

### 6.3 Small countries and public works

Test the destination directly. In B18 Singapore and Kuwait reached full final basic coverage with dedicated household receipts despite zero feasible basic orders at the first close. A national credit can instead clear an unrelated deficit (B12b). Neither a delivery nor an accumulator guarantees continuous construction staffing.

Provide modest continuous **construction-only** capacity independent of discretionary IC. It represents local labour and public works. It cannot be reassigned to military production, sold, used for settlement or counted in GDP. Fund larger projects through budget spending, development loans or foreign construction contracts. Foreign contractors consume money and, where applicable, FX; their capacity ends with the project.

Charge a fractional household order without rounding it up to a whole factory each month. In B16 a 0.225 IC order locked Singapore's only civ for 61 days; an accumulator that locks a factory once the cumulative order reaches it delivered the same goods without stopping construction. Any balance left when an order ends must be settled or carried, not forgiven. Prototype a stable construction baseline with fractional throughput via construction speed or scripted project progress. Verify the engine can deliver progress with zero ordinary civs and avoid multiplying all large-country construction. Keep fractional IC productive through CG points or construction progress. Do not use stochastic monthly factory appearance as a substitute. At 0, 0.4, 0.9 and 1.7 discretionary IC, a funded basic project must advance even if CG absorbs the entire pool.

## 7. Economic systems and AI

| Model | Allocation | Distinctive constraints |
|---|---|---|
| Market | Flexible shares | Fast investment shifts, exposure to credit and demand shocks |
| Mixed or dirigiste | State-sector commitments with discretionary remainder | Public investment priorities and cost of changing commitments |
| Planned | Targets fixed for the plan term | Coordinated mobilisation and catch-up, shortages and revision costs |

Plan length varies by country, defaulting to five years where content uses five-year plans (Q4). Integrate `COMECON_Effects.txt`. Breaking a plan early costs political support, strands part of committed investment, temporarily disrupts investment and lowers institutional confidence (Q4b). Scale costs by outstanding commitments and show them before confirmation. Avoid charging sunk expenditure twice.

Planning efficiency depends on administrative complexity, information quality, shortages, corruption, technology and institutional rigidity. GDP size alone imposes no automatic penalty.

**Optional cybernetic planning:** Kantorovich methods, regional computing centres and an OGAS-style network can improve forecasting, plan revision and sector coordination. Historical references include Glushkov's OGAS proposals, Chile's Cybersyn and Ogarkov's interest in computerised command. Check route content before tying the system to particular leaders. Require multi-year investment and institutional cooperation. Poor data, resistance, outages and centralisation choices limit the gains. This is not a prerequisite for the core economy.

AI starts by covering essential consumption and preserving public works. Test a peacetime 80/20 split of remaining IC and up to 10% extra CG where affordable. Threat and war raise military targets within conversion limits. Invest where supply constraints, unemployment, low skills or power shortages bind. Replace factory-count targets in construction strategies. Give the AI the same import budgets, credit limits and procurement obligations as the player.

### 7.1 Manufacturers, state enterprises and economic blocs

Let domestic manufacturers, foreign companies and state enterprises sponsor the same sector projects. Reuse MNC presence, investment budgets, risk and concession rules where applicable. An operator can supply capital, training, market access or technology in return for ownership, remittances or contractual guarantees. Record who funds each share and who receives the proceeds. Company presence alone is not productive capacity. Do not pay repatriated profits twice through company accounts and Finance. Nationalisation changes rights and obligations, not the physical quantity of machinery.

COMECON agreements can coordinate plan targets, guaranteed purchases, subsidised inputs, industrial credit, training and restricted clearing (§3). Examples include East German precision engineering, Czechoslovak machinery, Polish coal, Hungarian transport equipment, Bulgarian agriculture or electronics, Romanian petrochemicals and Cuban sugar. These are opportunities, not country locks. Require a real buyer or explicit subsidy for guaranteed sales and a supplier for promised inputs. Keep existing bloc upkeep separate from contract payments.

A member may accept specialisation for cheaper inputs and reliable markets or invest in domestic alternatives at a cost. If support ends, expose lost orders, idle facilities, replacement import costs and outstanding clearing balances. Allow renegotiation and diversification rather than deleting productive assets or applying a second scripted collapse. AI plans should weigh dependence on one supplier or buyer against the benefits of the agreement.

## 8. Monthly order, migration and performance

1. Apply control changes, era and situation updates, completed investment, damage and price shocks. Snapshot opening balances, inventories and commitments.
2. Resolve due contracts and current orders against available funds, export stocks and transport. Use prior closed output and inventories for offers; do not sell this month's production twice. Settle in a consistent order independent of country iteration.
3. Update state potential, utilisation, extraction and sector output. Aggregate controlled output and tax bases. Compute IC, CG requirements and effective allocations. Apply offsite deltas.
4. Close budgets and FX, reconcile transactions, update graphs and carry forward outstanding contracts and investment. New investment affects future capacity, not the output that financed it.

Target one monthly state pass and cached national aggregates. Update situation modifiers on change, index suppliers by commodity and process active contracts rather than every country pair. Avoid per-IC loops. Measure monthly runtime against the current economy; equivalent performance is not assumed.

**Bookmarks:** capture 1949 and 1980 state baselines with the original buildings and dated entries intact. Export the old `cwic_calc_state_output` results, jobs and sector proxies as migration inputs, reconcile units with national benchmarks and seed missing economies explicitly. Separate extraction before seeding underlying output. Persist starting data independently of removed buildings. Verify both starts before retiring any history inputs.

**Q7 decision: one simulated economy.** Retire the Disabled game rule. Control presets change who submits orders, never prices, production, settlement or AI access to funds. Manual leaves decisions to the player. Assisted proposes orders and shows costs and consequences; only explicit acceptance submits a revalidated order. Automated executes within delegated priorities and budgets. Manual is the default; Assisted and Automated are optional (decided 2026-12-16).

Allow a country to delegate taxes and spending, imports, allocation and investment separately. Show the controller and limits for each area. A manual override takes precedence. Keep accepted orders, reservations, budgets and critical alerts across switches, reloads and multiplayer handovers. One controller may submit each order; changing controller cannot replay a transaction. Automation does not reduce the simulation workload.

Keep the existing rule in production until the caller audit and replacement controls pass. Retire its fallback paths together, without duplicate settlement or factory grants. Initialise held values, reservations and era state once.

**Save policy (approved 2026-12-16): fresh campaigns only.** The rework breaks compatibility with saves from earlier economy implementations, including Disabled campaigns. Do not build migration shims, compatibility aliases or reconstruction of old balances; mark breaking commits with `!`. Within the new implementation, saving, reloading and continuing must not duplicate postings or lose balances, schedules or outstanding orders; every phase keeps reload regression tests.

## 9. Calibration and acceptance cases

Historical comparison data: [Maddison Project Database 2023 via OWID](https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database) and [OWID population](https://ourworldindata.org/grapher/population). GDP is billions of 2011 international dollars, with 1950 a proxy for 1949. Factory columns are dated civ/mil/dock counts confirmed at startup, before daily compensation, not usable output.

| Country | 1949 C/M/D | 1980 C/M/D | GDP 1950 | GDP 1980 | Annual total growth | Annual per-head growth |
|---|---:|---:|---:|---:|---:|---:|
| USA | 268/92/37 | 267/92/37 | 2,350.0 | 6,806.3 | 3.61% | 2.24% |
| India | 26/21/2 | 31/22/2 | 341.8 | 1,027.6 | 3.74% | 1.39% |
| Kuwait | 1/0/0 | 1/0/0 | 7.1 | 31.8 | 5.13% | −2.56% |
| Singapore | 1/5/1 | 1/5/1 | 3.6 | 33.2 | 7.66% | 4.56% |

**USA regression benchmarks** ([controlled test](economy_phase_1_audit.md#controlled-usa-construction)): compare like-for-like `state_infrastructure` projects over 11 daily updates. Measure progress from matched project IDs, not free civs or the final day's speed. Starting staffed mils reflect orders, not maximum capacity. CG points are not coverage.

| Start | Staffed mils | Seed CG points | Assigned construction civs | Work per update | Speed per 10-civ project |
|---|---:|---:|---:|---:|---:|
| 1949 | 70 | 6,600 | 184 | 1,297.98 | 70.54 |
| 1980 | 41 | 6,650 | 182–183 | 1,162.80 | 63.95 |

Preserve viable 1949 peacetime output. The 1980 slowdown is a comparison, not a target. Compare net construction progress, active production, CG coverage, reserves and import affordability at startup and year one. Independent bookmarks do not measure campaign growth. Check late-game production, construction speed and division counts before changing global scaling.

| Case | Acceptance question |
|---|---|
| USA | Does net peacetime capacity survive conversion? How long does mobilisation from 92 toward 200 mils take during Korea? Keep 37 dockyards separate. |
| India | Can employment and investment support growth as population rises from 346.3m to 687.4m, without free convergence or unlimited FX? |
| Kuwait | Can oil pay for imports and migrant-led development without excessive domestic military production? Test population growth from 154k to 1.505m, falling per-head GDP and the 1986 income crash. |
| Singapore | Can a small trading hub construct, import and develop manufacturing, then services, without adding states or cycling factories? Separately test a synthetic zero-factory start. |
| USSR | Can a large industrial economy encounter hard-currency constraints and revise a plan at a visible cost? |
| South Korea and Japan | Do export-led investment and imported inputs support industrialisation and later restructuring? |
| Egypt and Brazil | Can external credit support development while debt service eventually constrains purchases? |
| United Kingdom | Can currency pressure constrain imports despite substantial domestic industry? |
| Newly independent low-income African country, e.g. Ghana | Can a commodity-dependent state fund local works and obtain small deliveries through cash, aid or credit after independence? |

Cross-cutting checks: unchanged extraction and prices produce no cumulative rent; ownership changes do not duplicate GDP; a lost state transfers once; decade events survive reload; an embargo interrupts partial deliveries; two buyers cannot exhaust the same stock twice; a cash-poor buyer cannot spend domestic money as FX. Test baseline construction at all four small-country thresholds in §6.3, including a simultaneous one-unit import and equipment instalment. Repeat startup under each preset at both bookmarks. Compare identical accepted orders, decline a recommendation, override a delegated order and transfer control across a close and reload. Require identical postings and no duplicate orders.

Additional sector acceptance cases:

- East Germany: compare expansion of older works with modernisation under restricted access to suitable coal. Local electricity alone must not satisfy metallurgical demand. Frontier changes alone must not destroy output.
- Ghana: compare concentrated and diversified exports under the same cocoa shock. Check food availability, labour displacement, processing margins and FX receipts.
- South Korea: obtain machinery and a licence before the workforce is ready. Production should start only after installation and training. Check that domestic and foreign investors cannot claim the same project twice.
- A COMECON member: withdraw a guaranteed order and interrupt subsidised inputs. Verify idle capacity, clearing limits and the cost of switching partners. Repeat with a state enterprise.
- A small extraction state: reject an unsuitable site, develop a valid one, transfer control and retain space for unrelated construction. Repeat with delegated investment and a manual override.

## 10. Implementation sequence and file scope

| Phase | Deliverable and exit condition | Main surfaces |
|---|---|---|
| 1 | [Complete: source and runtime audit](economy_phase_1_audit.md). Both bookmarks and rule modes sampled; 44 Full monthly windows reconciled. | Finance, FX, trade, GDP, jobs, CG, native queues and net capacity |
| 1.5 | Internal audit and handoff complete. Resolve remaining developer feedback (§1.1–1.2). No gameplay changes. | [Draft 06](economy_prototype.html), [interface handoff](economy_phase_1_5_handoff.md) |
| 2 | Monetary commodity trade and balance of payments with extensible units and settlement terms (§3). Pass the zero-civ and delivery gates before removing compensation. | `IC_Trade_Scripted_Effects.txt`, `Trade_Tab.txt`, resource and CG consumers |
| 3 | Procurement, machinery, licences, assistance, credit and reservations (§4). Prove finite deliveries and correct default handling. | Finance, diplomacy, equipment transfers, native market and aid content |
| 4 | State output, situations, advancement, capital vintage, agricultural diversification and dated migration (§5). Compare both bookmarks before factory removal. | `IC_Econ_2024.txt`, `GDP_Growth_Build_Effects.txt`, `CWIC_spending_policies.txt`, `CWIC_Capital_Controls.txt`, `CWIC_MNC_Effects.txt`, `history/states/` |
| 5 | Weighted IC, CG, public works, districts, extraction and processing. Pass §5.7 engine checks and demonstrate steady minor-country construction and net capacity parity. | `IC_Consumer_Goods.txt`, `00_buildings.txt`, `00__societalbuildings.txt`, `CWIC_Enviroment.txt`, economy GUI, RGO decisions and factory grants including `US_HOUSE.txt` |
| 6 | Economic models, plans, manufacturers, bloc agreements, power, AI and country content (§7). Validate all three presets, mixed delegation, human/AI handover, performance and long campaigns. | `COMECON_Effects.txt`, `CWIC_building_strategies.txt`, `CWIC_dynamic_building_targets.txt`, `IC_Flag_Building_Effects.txt`, focuses, decisions and events |
| Last | [Final GUI polish](#102-final-gui-polish). **Not started.** Comes after Phase 5, Phase 6 and anything else still planned. Layout only. | Finance tabs, `Sector_Pages.gui`, branch pages, World tab |

### 10.0 Content API: effects and triggers

Focuses, decisions, events and country scripts should express the economic outcome they need through shared scripted effects and triggers. The owning system implements it. Changing how industry is represented must not require every focus author to recalculate factories. All controllers use this contract.

| Content intent | Read-only check | Effect owner and result |
|---|---|---|
| Fund a domestic programme | Uncommitted treasury covers the cost | Finance posts one domestic expense. No FX grant. |
| Offer foreign assistance | Eligible recipient, available funds and any required FX | Finance records both parties against one transfer. A pledge is not a receipt. |
| Develop an industry | Eligible site, control, inputs and available capacity | State development records the project or completed capital, as specified. IC derives from operating output; no second factory grant. |
| Procure an import | Supplier stock, access, transport and spending limits | Trade or procurement reserves once, then settles on the contract terms. An order is not delivered stock. |
| Grant temporary industrial support | Eligible recipient and valid duration | Industry tracks source, amount and expiry separately from permanent assets. |

These are contracts, not new script identifiers. Search existing definitions and callers first. Start with `cwic_change_money` in `IC_Economic_Scripted_Effects.txt` and `cwic_add_consumer_industry` in `IC_Consumer_Goods.txt`. Preserve documented calling units until callers migrate together. Use named inputs and explicit scoped effects following existing CWIC conventions, not `$PARAM$` arguments. Keep implementations in the owning files.

For each operation publish the caller scope, explicit targets, input names, units, sign, timing, prerequisites, result, failure tooltip and retry/cancellation rules. Distinguish a grant from a funded purchase. Triggers and previews must not mutate state. Recheck eligibility at execution; reject invalid requests without partial postings. Where the engine cannot hide or refuse a paid choice (special-project reward options), an unfunded choice applies that content's own refusal outcome instead of borrowing or granting the benefit (approved 2026-12-16). Outstanding orders retain their identity across reloads. Clear transient inputs so a second call cannot reuse them. AI and manual actions use the same checks and settlement.

Inventory legacy fallbacks for removal at cutover. Do not add a parallel vanilla API. Do not silently turn money into political power or capital into free factories. Scripts cannot intercept global defines, state history, native queue actions or autonomous purchases. Test those separately.

At each phase, inventory direct writers and readers, migrate callers with their owner and remove superseded paths. Test a real content caller, insufficient funds, lost control, duplicate settlement, expiry and reload as applicable. Verify tooltips against actual results. Start Phase 2 with Finance and Trade; do not build speculative wrappers for later phases.

Use the [minimum Finance and Trade contract](economy_finance_trade_inventory.md#minimum-api-and-ownership). `cwic_change_money` can borrow to cover a shortfall, so it is not an affordability check. Distinguish mandatory obligations from discretionary spending. The recorder observes the existing Full monthly pulse only; §8 describes the target order, not today's hook ordering.

### 10.1 Interface delivery boundaries

Preparation A, B and D can proceed independently of Phase 1.5 review. Test paired country supply and cost adjustments first, with native production as the consumer. A successful resource display is insufficient: demonstrate seller depletion, actual line and CG delivery, zero factory charge, AI isolation, shipping, reversal and reload. Keep existing settlement and compensation until the [native feasibility gates](economy_phase_2_preparation.md#b-native-trade-feasibility) pass.

- **Phase 2:** settle existing commodity and CG orders with the current GDP and factory systems. Resolve units first. Finance owns posted cash, FX, holds and the monthly balance of payments. Trade owns supplier availability, delivered quotes, reservations, import/export orders, cancellation and automation limits. Expose free balances, price components, active contracts, payments, receipts and shortfall reasons to both views. Reconcile both parties and replace old postings exactly once. Do not remove native delivery or compensation before §3 passes.
- **Phase 3:** extend the same contract identity and settlement rules to equipment, aid, credit and capital agreements. Implement stock, delivery and seller controls before retiring native procurement. Phase 2 does not need an arms catalogue.
- **Phase 4:** supply the sector tree, dated state accounts, investment eligibility, ownership and modernisation. Begin comparable report snapshots only when metric definitions are stable. No backfilled growth between bookmarks.
- **Phase 5:** connect effective IC, CG, public works, construction and resource-site limits to Industry and Sectors. Retain old controls until their replacements reconcile.
- **Phase 6:** integrate plans, bloc clearing agreements, power, complete comparative reporting and long-run AI evaluation. Victory scoring remains optional and requires a separate decision. Do not defer basic AI handling of any earlier feature to this phase.

Each phase needs working AI defaults at cutover. Keep trade and procurement usable with the current GDP model while later phases are developed. Remaining decisions are implementation and calibration: resource and equipment transfer support, maritime data quality, fractional construction throughput, sector weights, mobilisation rates and plan penalties.

### 10.2 Final GUI polish

**Not started.** The very last step of this plan: after Phase 5, Phase 6 and anything else still planned.

Playtest note from the mod owner, December 2026: the features are very good, but the GUI is a little rough. Projects, farming and the other views are hard to read inside one tab, and navigation needs improvement.

It covers:

- the Finance tabs;
- the views of the Sectors page (growth, plant, projects, farming, ownership, outlook), which can only be stepped through one at a time with a single button;
- the four branch pages;
- the World tab.

Done when:

- every view can be reached directly;
- projects and farming have enough room to read without paging through small panels;
- the mod owner has approved a mockup before anything is built.

Layout only: no changes to economy rules or numbers.
