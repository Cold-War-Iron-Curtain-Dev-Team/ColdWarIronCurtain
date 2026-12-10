# Economy rework spec: GDP-driven Industrial Capacity

Status: design draft. No code written. Nothing here is committed.
CWIC code it replaces: `common/scripted_effects/IC_Econ_2024.txt` (`cwic_calc_state_output`, `gdp_calculation_effect`), `IC_Consumer_Goods.txt` (`calculate_civilian_factory_production_total_factories`), `IC_Trade_Scripted_Effects.txt` (trade-network offsite civs).

Naming: the in-game term is **Industrial Capacity (IC)**. Script variables use a `cwic_ic_` prefix (`cwic_ic_total`, `cwic_ic_civ`, …), because the `IC_` file prefix already means Iron Curtain (`IC_Econ_2024.txt`, `IC_Consumer_Goods.txt`). Variable names written as `IC_*` below are shorthand.

## 1. Goal

Countries stop building civilian and military factories. Each month a country's GDP gives it a pool of **Industrial Capacity (IC)**, which it splits between consumer goods, civilian factories and military factories. The game grants those factories as offsite buildings. Construction goes to buildings that shape growth: infrastructure, power, housing, education, offices, extraction.

Problems this solves:
- Small rich economies (Gulf, Singapore, Hong Kong) can grow without new states or one state packed with civs.
- Consumer goods respond to economic policy instead of to how many civs a country happened to place.
- Booms, busts, oil shocks, sanctions and war damage show up as gains or losses of industry.

## 2. Current model and why it can't just be extended

Right now `cwic_calc_state_output` computes each state's output from scratch every month:

```
state_output = productivity(cwic_pi) × employment(cwic_E) × building_weight(cwic_bld) × start_productivity
```

`cwic_bld` counts `industrial_complex`, `office_park`, `arms_factory`, `dockyard`, steel, tungsten and agri. GDP is a function of buildings. If buildings become a function of GDP, the loop feeds itself. So the rework turns GDP into a stored value (a stock) that buildings help grow, rather than something buildings produce directly.

## 3. Model

```mermaid
flowchart LR
  POT[Potential per state<br/>population × productivity] --> G
  POL[National growth terms<br/>taxes, debt, investment, trade, inflation] --> G
  SHK[Shocks<br/>war damage, occupation, sanctions, oil price] --> G
  G[state growth rate] --> Y[state GDP stock Y_s]
  Y -->|next month| G
  RENT[Resource rent<br/>extraction × price index] --> Y
  Y --> SUM[national GDP<br/>controlled states]
  SUM -->|× k + free IC| IC[Industrial Capacity]
  IC -->|trade| IC2[usable IC]
  IC2 --> CG[CG floor first]
  IC2 --> SL[sliders: civ / mil]
  SL -->|add_offsite_building delta| OFF[offsite factories]
  CG --> CGP[existing CG pipeline<br/>4 categories × tiers]
```

### 3.1 State GDP stock

Per controlled state, monthly:

```
P_s  = workforce_s × productivity_s × sector_mix_s        # potential output; sector_mix_s from §3.10
gap  = clamp(P_s / Y_s − 1, −0.5, +1.0)
g_s  = g_conv × gap  +  g_nat  +  g_state_mod  −  damage_s
Y_s += Y_s × g_s / 12
Y_s += rent_s                                             # resource rent, see 3.2
Y_s  = max(Y_s, floor_per_capita × population_s)
```

- `workforce_s` and `productivity_s` come from the current inputs: `cwic_wf`, and `cwic_pi` (development, education mix, infrastructure). They are already computed, but they now set the ceiling (potential) instead of GDP itself. `sector_mix_s` is the slot-weighted sector value of the state (§3.10).
- `g_conv` is the convergence speed (starting value 0.04/yr at gap = 1). Because the gap shrinks as GDP approaches potential, growth flattens on its own.
- `g_nat` is national policy and macro terms: tax level, deficit and debt ratio, inflation (real growth = nominal − inflation), investment spending and trade balance. They map onto existing CWIC levers: `CWIC_spending_policies.txt`, `IC_Inflation_Effect.txt`, `CWIC_Capital_Controls.txt`, `CWIC_MNC_Effects.txt`.
- `g_state_mod` is a new state modifier, `state_gdp_growth_factor`, used by content such as SEZs, development decisions and regional events.
- `damage_s` is the damaged share of infrastructure and power. It works as both a multiplier and a flat penalty.
- Occupied states drop out of the national sum because the sum loops over `every_controlled_state`.

Without HOI4 logarithms, the linear gap term with a clamp is the closed-form option.

### 3.2 Resource rent (the Gulf lever)

Oil and other extraction add value that productivity alone doesn't explain. In 1950 Kuwait had about 154,000 people and Maddison puts its GDP per head at roughly three times the USA's (§6.3), almost all of it oil rent.

```
rent_s = Σ_r extracted_r,s × price_index_r × rent_coeff_r / 12
```

- `extracted` is state resource output (`resource@oil` etc. already feed `cwic_ru`).
- `price_index_r` is a global variable that history and events move: the 1956 Suez crisis, 1973 embargo, 1979 revolution and the 1986 glut. `increase_global_oil_insecurity` / `decrease_global_oil_insecurity` already exist in `IC_Econ_2024.txt` and can drive it.
- Rent goes into the GDP stock, so a price spike builds up over months and a crash takes it away the same way.
- Nationalisation versus a foreign concession sets the share of rent kept at home (`rent_share`). This ties into the existing nationalisation pressure index (`cwic_calc_nationalization_pressure_index`).

### 3.3 GDP → IC

```
IC_raw = round(Σ_controlled Y_s × k × (1 + ic_ratio_modifier)) + free_IC
IC     = IC_raw + IC_imports − IC_exports
usable = min(IC, power_cap)          # only if the power rework lands; otherwise IC
```

- `k` is a single global constant. It is set once by matching the USA's start IC to its current built civs + mils (579) at its 1950 GDP: `k ≈ 0.246 IC per $1 bn` (2011 international dollars). See §6.
- `ic_ratio_modifier` is for content only (war economy, planned economy). It is not a per-country calibration knob.
- `free_IC` covers aid, MNC plants and Marshall Plan blocks; this replaces direct `add_offsite_building` calls like those in `US_HOUSE.txt`.
- **Granularity floor:** tiny countries round to 0–2 IC. Rounding is stochastic, carrying the remainder month to month (`ic_carry`), so a country at 0.4 IC still gets 1 IC 40% of the time on average and never rounds down to nothing forever.

### 3.4 Allocation

Closed form with no per-IC loops:

1. `cg_floor = ceil(CG demand points ÷ points_per_IC ÷ (1 + consumer_goods_production modifiers))`, using demand from `cwic_calculate_consumer_goods_monthly_demand`. CG takes `min(cg_floor, usable)`.
2. The rest goes to civs and mils by slider shares (`share_civ + share_mil = 1`). Shares are stored as country variables and changed with scripted GUI buttons in 5% steps.
3. Shifting toward mils is capped at `mil_shift_max` IC per month (starting value 5% of the pool). Shifting toward civs is unlimited. This creates real war-mobilisation lead time.
4. CG above the floor is a third slider. It raises stability and HDI and lowers black-market pressure through the existing `cwic_apply_consumer_goods_pressure_master`.

Sync, reusing the `cwic_tn_offsite` pattern from `IC_Trade_Scripted_Effects.txt:919`:

```
delta_civ = target_civ − held_civ   → add_offsite_building = { type = industrial_complex level = delta_civ }
delta_mil = target_mil − held_mil   → add_offsite_building = { type = arms_factory level = delta_mil }
```

### 3.5 Consumer goods

`calculate_civilian_factory_production_total_factories` is replaced: `Actual_Civilian_Factories = IC_consumer_goods`. Everything after that stays the same: four categories, producible tiers, office-park gates, resource pools, the `cg_*` trade resources and the black market. Vanilla's `consumer_goods_factor` is set to 0 for everyone, because IC allocation now does that job.

### 3.6 Buildings after the rework

| Stays physical | Why |
|---|---|
| `infrastructure` (merged with `state_infrastructure`, decided) | Productivity input and supply; can be bombed |
| Power plants | Possible IC cap; productivity input; bombing target |
| `dockyard` | Stays physical (decided): coastal geography and naval war |
| Refineries, steel, tungsten | Extraction/processing sector (§3.10); feed rent and CG resource pools |
| Agri (`agri_industrial_complex`) | Separate food sector (`cwic_s_food`); feeds the food system; never converted to IC |
| `office_park` | Financial/service sector (§3.10); CG vehicle/electronics gates |
| New: tourism | Service sector (§3.10); tied to stability and war exposure |
| Water infrastructure | HDI and life expectancy (`water_access_life_expectancy`) |
| New: housing, schools, hospitals | Raise workforce participation, education and health, and with them potential output |
| Military: air base, naval base, bunkers, radar, nuclear facilities | Unchanged |

| Removed from construction | Replaced by |
|---|---|
| `industrial_complex` | Offsite civs from IC |
| `arms_factory` | Offsite mils from IC |

Each remaining building affects GDP either by raising potential (`P_s`) or by adding a growth term. None of them adds GDP directly, which keeps the loop from §2 from coming back.

### 3.7 Construction economics

Offsite civs still build. Civ count now comes from GDP and the slider, so construction capacity scales with the economy, not with past civ spam. Building costs need rescaling once the civ count per country is known from calibration (§6).

### 3.8 AI

A closed-form system:
- Peace: civ share 0.8, mil share 0.2, CG at the floor plus 10% (more for democracies).
- Threatened or at war: mil share increases inside the `mil_shift_max` cap, using the same war-tension weights as `CWIC_building_strategies.txt`.
- Construction AI drops factory targets and targets potential: infrastructure where `gap` is highest, power where the cap binds, housing where unemployment `cwic_idle` is high.

### 3.9 Performance

- One pass per country per month over controlled states, replacing `cwic_calc_state_output`, which already does the same pass. Net cost is about the same.
- No `while_loop_effect` in allocation.
- `add_offsite_building` runs only when a delta is non-zero.

### 3.10 Specialized states (sector slots)

States specialise through which sector buildings fill their shared slots. Sectors: industrial, financial/services (office parks), tourism, extraction/processing (steel, tungsten, refineries), agri.

```
sector_mix_s = Σ_sector slots_sector,s × sector_value_sector,country,era ÷ max(1, used_slots_s)  +  base_s
```

- `sector_value` changes with era and tech. For developed economies industry slowly loses value against finance and services from the 1960s on, so a state like London is pushed over time to swap industrial slots for financial ones. Developing economies keep a high industrial value longer.
- **Rule: sector buildings raise potential, never GDP directly.** Building a bank changes where the state's economy is heading; the gap closes at the normal convergence speed. This is what stops "build civs for 50 years and forget" from coming back as "build banks".
- This replaces the existing sector split in `cwic_calc_state_output` (`cwic_s_civ`, `cwic_s_srv`, `cwic_s_mic`, `cwic_s_mill`, `cwic_s_rgo`, `cwic_s_food`) and the national multipliers `cwic_mciv` / `cwic_mofp`, which become `sector_value` inputs.
- Slots freed from civs can hold farms, but farm value scales with arable land and the national food balance, so farms are not a default filler.
- Agri and extraction stay physical: they feed the food system, the CG resource pools and resource rent (§3.2).

### 3.11 Economic models

The existing economic laws become rules on allocation and efficiency, using existing corruption and productivity values rather than new custom modifiers.

| Model | Allocation | Efficiency | Trait |
|---|---|---|---|
| Market | Free sliders | Normal | Fast sector shifts; exposed to shocks |
| Mixed / dirigiste | Sliders with a state-sector floor | Slightly lower | Stable, slower growth |
| Planned | Shares locked for each economic plan | Lower, falling as the economy grows | Faster mil conversion (`mil_shift_max` raised), CG starvation risk, high early catch-up |

Plan length is variable per country. It defaults to 5 years for countries whose content (focus trees) already uses five-year plans. Planned economies tie into `COMECON_Effects.txt`. Mil conversion speed per model answers part of Q2.

### 3.12 Optional extension: cybernetic planning

Optional, not part of the core rework. A thought experiment for routes such as Kaganovich–Ogarkov in the USSR; the route content itself has not been checked against this.

Planned economies in §3.11 lose efficiency as they grow, because planners can't process the information a large economy produces. Soviet cybernetics claimed computers could solve that. In game terms, computing slows the efficiency loss rather than adding a flat bonus.

Historical hooks:
- **OGAS (Glushkov, 1962–1970):** a national network of computing centres linking enterprises to Gosplan. Glushkov estimated the cost at about 20 billion rubles. Blocked by the ministries, the Central Statistical Administration, and party concern over control of the data.
- **Kantorovich:** linear programming for resource allocation (shared Nobel, 1975), little used in practice.
- **Cybersyn (Chile, 1971–73):** Stafford Beer's real-time factory network, used during the 1972 truckers' strike.
- **Ogarkov:** the "military-technical revolution" of computerised command, a natural pairing with a computerised economy.

Tiers: Kantorovich methods → regional computing centres → full OGAS.

| Spec lever | Effect |
|---|---|
| Planned efficiency loss with economy size (§3.11) | Each tier lowers the rate of loss; full OGAS flattens it |
| Locked plan shares (Q4b) | Mid-term revisions cheap or free, or rolling 1-year plans |
| Consumer goods (§3.5) | Better demand forecasting: lower shortage pressure, better category and tier matching, less black-market pressure |
| Mil conversion (`mil_shift_max`, Q2) | Further increase |
| Sector shifts (§3.10) | Faster slot conversion; computing/electronics as a sector |

Costs and risks:
- **Build-out cost:** a multi-year investment that ties up IC.
- **Institutional resistance:** ministries and Gosplan factions lose power; played through the faction or balance-of-power system.
- **Bad data:** corruption scales the gain down, so high corruption cancels it. Uses the existing corruption value.
- **Single point of failure:** espionage, sabotage or system-failure events cause a nationwide planning crisis that hits CG and output.
- **Control choice:** party-controlled network (smaller gain, more stability) or opened to enterprises (bigger gain, decentralisation and political risk).

Intended outcome: a planned economy that stays competitive through the 1970s–80s at a real price, instead of stagnating.

## 4. Starting data

`Y_s` at 1949 and 1980 has to exist for all ~2,500 states.

Recommended: a **one-time conversion**. Run the current `cwic_calc_state_output` once at game start and set `Y_s = cwic_state_output`. The current building layout already encodes the team's GDP calibration, so the initial balance carries over without a new historical dataset. Then remove civs and mils from state history in a separate cleanup, after the conversion has been checked.

Optional pass: country-level checks against Maddison Project 1950 figures, to fix outliers.

## 5. Calibration constants (starting values)

| Constant | Start value | Tuned against |
|---|---|---|
| `k` (GDP → IC) | 0.246 IC per $1 bn (USA 1950 GDP → 579 IC) | USA case |
| `g_conv` | 0.04 / yr at gap 1.0 | India 1950→1980: 3.7%/yr total, 1.4%/yr per head |
| `rent_coeff_oil` | Kuwait 1950 GDP/head ≈ 3 × USA | Kuwait case |
| `mil_shift_max` | 5% of pool / month | Korea 1950 mobilisation |
| `floor_per_capita` | Poorest 1949 states at current values | No collapse below starting GDP/capita |
| `points_per_IC` | Same as current points per civ (10) | CG coverage unchanged at start |

## 6. Test countries

Current 1949 build counts come from `history/states` (base owner block, before dated entries).

GDP data: Maddison Project Database 2023 (GDP per capita, 2011 international dollars), via Our World in Data, [GDP per capita, Maddison](https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database). Population: Our World in Data, [population](https://ourworldindata.org/grapher/population) (HYDE/UN WPP). Total GDP = GDP per head × population. The game starts in 1949, so 1950 stands in for the start. Target IC = GDP × `k`.

| Country | GDP/head 1950 | GDP/head 1980 | Pop 1950 | Pop 1980 | GDP 1950 ($bn) | GDP 1980 ($bn) | GDP growth/yr | Per-head growth/yr | Target IC 1950 | Target IC 1980 |
|---|---|---|---|---|---|---|---|---|---|---|
| USA | 15,240 | 29,611 | 154.2 M | 229.9 M | 2,350.0 | 6,806.3 | 3.61% | 2.24% | 579 | 1,677 |
| India | 987 | 1,495 | 346.3 M | 687.4 M | 341.8 | 1,027.6 | 3.74% | 1.39% | 84 | 253 |
| Kuwait | 46,031 | 21,154 | 0.154 M | 1.505 M | 7.1 | 31.8 | 5.13% | −2.56% | 1.7 | 7.8 |
| Singapore | 3,572 | 13,601 | 1.013 M | 2.437 M | 3.6 | 33.2 | 7.66% | 4.56% | 0.9 | 8.2 |

What the data tells the model:
- **India's current build already matches.** 82 built civs + mils against a target of 84 IC, so the one-time conversion (§4) should land close for large poor countries.
- **Kuwait is overbuilt today and grows the wrong way for a rent model.** It has 3 built factories against a target of 1.7. More importantly, its GDP per head *fell* from 1950 to 1980; total GDP grew 4.5× because population grew 10× (immigrant labour). A rent model that raises GDP per head misses this. Kuwait's growth has to come mostly from workforce growth that oil money pays for.
- **Singapore is the fastest grower of the four.** At 7.7%/yr, convergence alone can't produce it; it needs the trade and policy terms.
- **The USA grows to 1,677 IC by 1980** with a fixed `k`. Whether that is acceptable for the game (construction speed, division counts) is a balance decision. The alternative is a `k` that slowly drops over time, applied to everyone equally.

### 6.1 USA: the anchor

| | Now (built) | Under spec |
|---|---|---|
| States | 166 | 166 |
| Civs / mils / docks | 487 / 92 / 36 | 579 IC at start (docks stay physical) |
| Office parks | 116 | 116 (unchanged) |
| Target IC 1980 | — | 1,677 |

- `k` is set here, so start IC equals 579 by construction. Initial split: civ 0.84, mil 0.16, matching today's civ/mil ratio.
- Growth target: 3.6%/yr total, 2.2%/yr per head (1950–1980). The USA is the productivity leader, so `gap` is small and almost all of it has to come from `g_nat` plus potential rising through education and infrastructure. If those are weak, the USA stalls while everyone else catches up.
- What to check: from 1950 (Korea), the mil share can rise only 5% of the pool per month, so going from 92 to about 200 mils takes about 4 months. Compare with how fast the USA AI mobilises today.

### 6.2 India (RAJ): convergence case

| | Now | Under spec |
|---|---|---|
| States | 57 | 57 |
| Civs / mils / docks | 58 / 24 / 2 | 84 IC at start (data) vs 82 from conversion |
| Office parks | 1 | 1 |
| Target IC 1980 | — | 253 |

- Large population and low productivity, so potential is far above actual and `gap` hits its cap of +1.0 → `g_conv` alone gives up to 4%/yr.
- Growth target: 3.7%/yr total but only 1.4%/yr per head, with population doubling (346 M → 687 M). Most of the growth is more workers, not higher productivity, so the potential term must scale with `workforce_s` as population grows.
- With Nehru-era planning (a high investment `g_nat`, closed trade), India should land near the target. Without education and infrastructure investment, potential barely moves and growth fades once the gap closes. That's the "Hindu rate of growth" outcome, coming out of the model rather than being scripted.
- Failure to watch for: if `g_conv` is too high, per-head growth goes well past 1.4%/yr with no effort. Tune `g_conv` here.

### 6.3 Kuwait (KUW): resource-rent case

| | Now | Under spec |
|---|---|---|
| States | 2 | 2 |
| Civs / mils | 3 / 0 | 1.7 IC at start (data) vs 3 from conversion |
| Oil | 98 | Rent source |
| Target IC 1980 | — | 7.8 |

- In 1950, almost all of Kuwait's GDP is oil rent: GDP per head is about 3 × USA with a tiny workforce. `rent_coeff_oil` is calibrated to reproduce that.
- Growth target: 5.1%/yr total, but −2.6%/yr per head. Population grew 10× (154 K → 1.5 M), mostly immigrant labour, while output per head fell. The model needs a **migration term**: workforce growth in rent states scales with rent income, so oil money buys workers instead of raising GDP per head forever.
- Price shocks (1973 embargo, 1979, the 1986 crash) move `price_index_oil` and so GDP. Over 1950–1980 the long-run growth has to come mainly from that larger workforce; 1980 GDP per head being lower than 1950 is the check.
- What to check: IC rises from about 2 to about 8 by 1980 without any new state or civ, and at least half of the gain goes to CG (imports for a small population). The 1986 price crash should cut IC within a year.
- Failure to watch for: rent too large makes Kuwait a military-industrial power. Cap with the oil rent IC share (e.g. rent GDP converts to IC at 0.5 × k), reflecting that oil wealth mostly funds imports and services rather than heavy industry.
- Applies the same way to QAT (3 states, 5 civs, 14 oil) and SAU (21 states, 12 civs, 186 oil).

### 6.4 Singapore (SGP): trade-hub case

| | Now | Under spec |
|---|---|---|
| States | 3 | 3 |
| Civs / mils | 0 / 0 | 0.9 IC at start (data) vs 0 from conversion |
| Oil | 0 | none |
| Target IC 1980 | — | 8.2 |

- No resources, small population. Growth has to come from productivity (education, office parks) and trade (`g_nat` trade term, port throughput).
- Growth target: 7.7%/yr total, 4.6%/yr per head, the fastest of the four. Convergence alone can't reach it (`g_conv` tops out at 4%/yr), so the trade and export-policy terms after 1965 must add about 3–4 points.
- What to check: IC rises from about 1 to about 8 by 1980, roughly 9×, without new states. Office parks are the main building, so the service sector matters (they already gate CG vehicles and electronics).
- Failure to watch for: rounding. At under 1 IC, the carry mechanism in §3.3 has to produce steady output, or Singapore gets nothing for decades. This is the main test for the granularity rule.
- The conversion gives 0 IC, but the data says 0.9. Early IC has to come from `free_IC` (British base spending) or a hand-set starting GDP for SGP's states.

## 7. Open questions

Decided:
- **Q3. Dockyards:** stay physical buildings.
- **Q4. Plan length:** variable per country; 5 years where focus trees already use five-year plans.
- **Q6. Infrastructure:** `state_infrastructure` and `infrastructure` are merged as part of this work. Water infrastructure stays separate.
- **Q7. Game rule:** with `cwic_economy_disabled`, the game falls back to vanilla civ and mil building.

Open:
- **Q1. Power cap.** Use power as a hard IC cap, or only as a productivity input? A hard cap means every country needs power-plant data to be balanced at start.
- **Q2. Mil conversion speed.** Is 5%/month right as the base rate, before the per-model adjustment in §3.11?
- **Q4b. Breaking a plan.** What does abandoning an economic plan early cost?
- **Q5. Trade-network civ compensation.** Today `cwic_update_trade_civ_neutrality` (`IC_Trade_Scripted_Effects.txt`) adds offsite civs to cancel the vanilla civ cost of trade deals, so trade is civ-neutral. Under IC, either (a) keep it as is, compensating on top of the IC civ pool, (b) fold it into IC, so trade cost and export gains are counted inside the IC allocation, or (c) remove it and let vanilla's civ cost of trade apply.
- **Q8. Sector values.** Who owns the `sector_value` curves by era, and are they per country group (West, East bloc, developing) or per country?

## 8. Files affected (for scoping, not to change yet)

| Area | Files |
|---|---|
| GDP core | `IC_Econ_2024.txt`, `GDP_Growth_Build_Effects.txt`, `IC_Inflation_Effect.txt`, `StartupMoney.txt` |
| CG | `IC_Consumer_Goods.txt` (entry point only) |
| Trade | `IC_Trade_Scripted_Effects.txt` |
| Environment | `CWIC_Enviroment.txt` (reads `office_park` levels) |
| Buildings | `common/buildings/00_buildings.txt`, `00__societalbuildings.txt` |
| AI | `ai_strategy/CWIC_building_strategies.txt`, `CWIC_dynamic_building_targets.txt`, `IC_Flag_Building_Effects.txt` |
| Content granting factories | Every `add_building_construction` / `add_offsite_building` for `industrial_complex` / `arms_factory` in focuses, decisions and events, e.g. `US_HOUSE.txt` |
| History | `history/states/*` (civ/mil removal after conversion) |
| GUI | New IC panel in the economy screen |
