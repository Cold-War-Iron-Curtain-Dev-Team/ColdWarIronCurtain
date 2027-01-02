# Phase 5 plan: industrial capacity, extraction and steel

**D1 to D9 approved 2026-12-29. Engine tests done; steps 0 to 8 are live.** [Spec §5.4, §5.7 and §6](economy_industrial_capacity_spec.md#6-industrial-capacity-and-allocation) stay authoritative except where a decision below changes them. Earlier engine tests are [B9 to B20](economy_phase_2_preparation.md#b13-factory-independence-and-public-works).

## In one paragraph

Today every factory is either civilian or military for good, and the number hardly moves in thirty years: the USA has 268 + 92 in 1949 and 267 + 92 in 1980, while its output triples. Phase 5 turns both kinds into one pool, Industrial Capacity (IC). The pool grows when the economy behind it grows. The player divides it between households, construction and arms, and it takes time to move. Mines and wells get a limit set by the deposit. Steelworks need the right coal.

## Decisions

| | Question | Decision |
|---|---|---|
| D1 | Where does IC come from? | **Factories standing in a state x how well its economy performs**, not from sector output alone as in spec §6.1. See [below](#why-not-the-formula-in-the-spec) |
| D2 | How fast does IC grow with output? | Half as fast. Output up 40% gives about 18% more IC. To be tuned; the two starts argue for slow growth |
| D3 | Do the factory buildings go away? | No. They stay as places that can be bombed, built and granted, but no longer give capacity themselves (see [T1](#step-0-engine-tests-done)). The civilian or military label only sets the opening split of the pool |
| D4 | What happens to about 1,900 factory grants in content? | They add to the pool. Factories granted in a state need no change. The 433 offsite grants (292 civilian, 141 military) stop working with T1 and are moved by a script to one pool variable. Texts that become wrong are changed |
| D5 | How fast can a country mobilise? | 5% of the pool a month towards arms, more slowly or quickly by economic law. Back to civilian work at once |
| D6 | Dockyards | Stay separate and physical |
| D7 | The rule "Disabled" | **Retired in Phase 5**, as spec Q7 says (user, 2026-12-29). It goes first, because the later steps change building files and defines that both rules share |
| D8 | Merge the two kinds of infrastructure (spec §5.4)? | Not in Phase 5; there is no gain in play |
| D9 | Where does the player see it? | One Industry view, reachable directly, not a seventh step on the Sectors button. You approve a mockup first. The rest of the GUI waits for the [final polish](economy_industrial_capacity_spec.md#102-final-gui-polish) |

## Why not the formula in the spec

The spec takes sector output times a weight times one constant. Applied to the saved starts, with the constant set so that the world total matches:

| Civilian + military factories, 1949 | Now | Spec formula |
|---|---:|---:|
| USA | 360 | 575 |
| USSR | 183 | 189 |
| Japan | 36 | 82 |
| West Germany | 24 | 50 |
| India | 47 | 61 |
| South Korea | 11 | 4 |
| Egypt | 15 | 5 |
| Singapore | 6 | 1 |
| Kuwait | 1 | 0 |

- **Small countries lose their industry.** 113 of 187 countries in 1949 and 126 of 211 in 1980 would have less than one factory. Today 38 and 52 have none.
- **The constant is not a constant.** The two starts need 0.170 and 0.044 IC per billion of weighted output, a factor of 3.9. A game played from 1949 would reach 1980 with several times the factories of a 1980 start.
- **A curve fits no better.** The best power curve explains 59 to 68% of the differences and gives the USA 46 factories.
- **Factory grants would lose most of their value.** One granted civilian factory would add 0.39 IC in the USA, 0.22 in the USSR, 0.15 in Japan and 0.05 in India.

With D1 every country starts with exactly today's factories, a grant is still worth about one factory, a conquered state brings its own capacity, and bombing removes it.

```
state IC   = undamaged civilian and military factories x performance
performance = (state output per unit of plant now / at the start) ^ 0.5
pool       = sum of controlled states + grants from abroad
```

**Open point:** a country with no factories gets nothing from this formula, however rich it becomes. Step 4 gives it public works, and since step 5 these can build its first factory. Output alone creates none.

## What the game has now

| Area | Today | Problem |
|---|---|---|
| Factories in states, 1949 / 1980 | 1,270 / 1,281 civilian, 533 / 551 military, 163 / 168 dockyards | Constant over thirty years |
| Factories in output | 12% of world output in 1949, 9% in 1980 | Growing output brings no capacity |
| Consumer goods | 25 points for each factory the game sets aside, from an estimate that adds at least 10% of all factories | Two factories were counted that did not exist in a test with Singapore |
| Consumer goods modifiers | 1,238 `consumer_goods_factor` and 21 `consumer_goods_expected_value` in 150 files (B14) | Must keep their meaning |
| Grants in content | Focuses: 865 civilian and 382 military in states, 178 and 114 offsite. Decisions, events and ideas: about 380 more | Too many to rewrite; reason for D4 |
| Mines and wells | About 170 `add_resource` lines in 8 decision files | No common limit, no plant, no time to build |
| Steel | 12 mills at the start. A mill gives 3 steel and 1 aluminium for 1 oil | Coal plays no part in steel |
| Power | Built into the game; coal gives energy, factories use it (B9, B10) | Works. Leave it alone |

## Already proven in the engine

- Offsite factories can be added and removed by script in exact numbers, survive a reload and staff both construction and arms lines (B13).
- A state that changes hands moves its physical factory; script must recalculate both sides (B13).
- Public works can finish projects in a country with no factories at all (B13, B14).
- Household orders sized by the materials at hand leave no idle factories; fixed shares do (B15 to B17).
- Closing the game's own consumer goods deduction by defines works (B14). It would have changed Disabled too; that rule is gone.

## Step 0: engine tests, done

Nine new games and five reloads on 2026-12-29, throwaway overlays, 1949 and 1980, AI in control.

| | Question | Result |
|---|---|---|
| T1 | Can script take away factories that stand in a state? | **No.** Offsite numbers stop at zero: the USA kept 92 military factories after a grant of -32, and giving the 32 back left it with 124. **What works:** the state buildings lose `military_production` and `general_production`, and two hidden building types, held offsite, carry all capacity |
| T2 | Can the game's own consumer goods deduction be closed? | Yes. With both minimum defines and all expected values at zero, every civilian factory of the ten sampled countries was free, at both starts |
| T3 | Do arms lines keep their efficiency? | Yes, if moves are small. The USSR moved 3 of 69 every ten days: average 42.7 before, 44.9 and 43.8 during. The USA lost 32 of 92 at once and got them back: total line efficiency on day 48 was 17% below that of an unchanged game on day 35 |
| T4 | Can an extraction site be a building only a decision can place? | Yes. AI countries placed 666 in 78 countries, up to the limit of three per state. Each gives its resource, and damaged ones enter the repair queue by themselves. **A script cannot put it in the construction queue**, so the decision carries cost and time |
| T5 | What does a correction in all countries cost? | Little: ten daily corrections in all countries took at most about a second or two of real time. Monthly is enough |

Hidden capacity, measured (civilian / military):

| | Start | Day 11 | Day 46 | Day 76 on |
|---|---:|---:|---:|---:|
| USA, 1949 | 268 / 92 | 300 / 60 | 268 / 92 | 158 / 202 |
| USA, 1980 | 267 / 92 | 299 / 60 | 267 / 92 | 157 / 202 |
| Singapore, both | 1 / 5 | 6 / 0 | 1 / 5 | 1 / 5 |

A Polish state given to Czechoslovakia took its 1 + 3 factories along and brought them back. Held numbers and later moves survived reloads.

What the tests add to the work:

- **Conversion must go.** AI countries queued about twice as many civilian to military conversions (74 projects against 35), which mean nothing in one pool. Without `base_cost_conversion` there were none, and the AI spent the capacity on farms, offices and power.
- **73 negative offsite grants in content** have the same trap as T1: where they hit zero, a later return gives factories for free. The pool variable fixes this.
- **A country can have more than it holds.** The USSR has 3 and France 1 more than stand in their states, probably from subjects. They are missing on the day after a reload and return the next day.
- **Existing fault, also without these changes:** after a reload the USA and Britain gain 6 civilian factories within days. [Traced and fixed in step 1](#capacity-book-live).

## Steps

As in Phase 4: each step works for the AI when it goes in. Each ends with the checks in the handoff, `state_baseline.py check`, a fresh game and a reload at both starts, and a three-year run when growth or money changes.

| | What you will see | Done when |
|---|---|---|
| **0. Retire Disabled** | The rule disappears from the game rules; the economy is always on | No reader of the rule is left; `state_baseline.py` shows 0 differences in Full at both starts |
| **1. Capacity book** | A mockup, then the Industry view: your IC, where it comes from by state, what limits it. Nothing in play changes | Every country's IC equals today's factories at both starts |
| **2. One pool** | Factories in states stop giving capacity directly; offsite grants move to the pool; conversion goes. You set how much goes to arms and how much to civilian work. Moving towards arms takes time | The USA goes from 92 to about 200 military factories in a believable time during Korea; day-one construction and arms output match today; no factory is counted twice after a conquest or reload |
| **3. Households first** | Basic goods take the first share, sized by the materials at hand; a floor is kept for construction | Coverage of basic goods no worse than now; no idle factories; every consumer goods bonus still has an effect |
| **4. Small countries** | Local public works that never stop, and larger projects paid with money | Singapore, Kuwait, Ghana and a country with no factories all build something at 0, 0.4, 0.9 and 1.7 IC |
| **5. Capacity follows the economy** | Growing countries gain IC, declining ones lose it | Eleven-year runs stay at 4.4 to 5.0% from 1949 and 2.9 to 3.5% from 1980; construction speed and army sizes stay sane |
| **6. Mines and wells** | Each site has a deposit, a cost and a building time. A country cannot dig what is not there | All old decisions go through one rule; a lost state takes its mine with it; an unchanged mine at a steady price earns the same |
| **7. Steel and coal** | Steelworks need power and suitable coal, bought or mined (ore left out, see [below](#steel-and-coal-live)) | Starting steel output unchanged at both starts; East Germany with lignite only cannot run old works at full output |
| **8. AI and content** | The AI invests where it is short; texts say what happens | Building targets read IC, not factory counts; no focus promises something it does not give |

Steps 0 to 5 belong together. All eight steps are live.

### Disabled retired

Live since 2026-12-29. The game rule, its two triggers, the Disabled-only helpers, modifiers and texts, and the "Disabled" boxes in four windows are gone. About 190 places in 54 script files asked for the rule. They were folded by a parser: `cwic_economy_enabled` read as always true, `cwic_economy_disabled` as always false. A second pass compared the meaning of every file before and after; only the files cut on purpose differ.

| Check | Result |
|---|---|
| Start against the saved baseline | 0 differences in 2,113 states, 1949 and 1980 |
| Old and new mod side by side, 1949 | All 2,300 state and country rows equal, including live values; one script error fewer |
| One year from 1949 | World output +3.0%, old mod +2.9% (one run each); trade accounts settle |
| Trade fixtures: default, annexation chain, reserves | Pass, fresh and reloaded |
| Censuses, gift and catalogue checks, unit tests | Pass (138 tests) |

The censuses compare against contents approved long ago. A file whose only change was this retirement is pinned in `retired_rule.json` and read as it was before. After a reviewed change to one of these files, run `retired_rule.py FILE` to pin it again.

The French texts of the rule are left for the French team; nothing reads them. Saves from before this change are not supported.

### Capacity book, live

Live since 2026-12-30. A button in the Construction window opens the Industry panel ([approved design](mockups/industry_panel_final.png)). A triangle shows how industry is split between arms, construction and households, with our history and the four largest rivals as options. A second page lists the states with industry and what holds it back: damage, power, oil, steel. Nothing in play changes.

| Figure | How it is counted |
|---|---|
| Capacity | Working civilian and military factories. The game's own counts include damaged ones, so these are subtracted |
| Households | Working civilian factories minus those the game leaves free; matches the Construction window |
| Outside our states | Capacity minus the working factories in controlled states: grants, subjects, occupation |

| Check | Result |
|---|---|
| Start against the saved baseline | 0 differences, 1949 and 1980 |
| Totals | The panel adds up for every country logged |
| Mouse test | All buttons work |
| Trade and ordinary finance censuses, gift and catalogue checks, unit tests | Pass (138 tests) |

**Extra factories after a reload: production licences.** Scripted licences are granted with `cost_factor = 0`. The engine forgets this when it loads a save and charges the buyer 6 civilian factories, which the seller then receives. In a 1949 game reloaded on day 36, France, Italy and Portugal paid at once; Britain gained 12 and France 5 around day 90. Licences never cost factories here, so `BASE_LICENSE_IC_COST` and `LICENSE_IC_COST_YEAR_INCREASE` are now 0. The same save replayed to day 150 shows no gain. These runs had no DLC.

Left alone: Repair Priority opens on top of the panel, and China shows its fallback five-striped flag in 1980 (an existing gap in the flags).

### One pool, live

Live since 2026-12-30. All civilian and military factories in the states we control, plus granted ones, form one pool. The panel sets how much of it makes arms.

| Rule | Value |
|---|---|
| Opening split | The civilian and military labels of the factories, so day one is unchanged |
| Towards arms | 2.5 to 10% of the pool a month by economic law; 4% for the USA in 1949 |
| Back to civilian work | At once |
| New or captured military factories | Make arms at once |
| Highest arms target for a player | 90% of the pool minus households |
| AI at war | 5 to 45 points above its label by economic law, at most 70% |
| AI great power with ten or more volunteer divisions in another war (pool of 100 or more) | 30 points above its label, at most 70% |
| Subjects' share to the overlord | Unchanged; the game takes it from the pool |

Two hidden offsite buildings carry the pool in the engine, and only `cwic_ic_update` may change them. The first count is made in the bookmark `effect` block. From `on_startup` the game shows 0 factories for countries without troops, such as Japan, until a reload.

Content grants use `add_to_variable = { cwic_ic_gc = N tooltip = cwic_ic_gc_tt }` for civilian factories and `cwic_ic_gm` for military ones. `ic_grants.py` moved 436 grants in 158 files; `--check` must report 0 left. A state building grant needs no change.

Conversion is gone for everyone since [step 8](#ai-and-content-live): `base_cost_conversion` is removed from both factories. Until then the AI converted most countries' first civilian factory into an arms factory.

| Check | Result |
|---|---|
| First day, all countries | Civilian, military and free factories as before: all 187 in 1949 and all 211 in 1980 (North Korea from day two). In a second 1949 run INO and WPA were one factory apart in opposite directions, as when a state changes hands |
| Start against the saved baseline | 0 differences, 1949 and 1980 |
| Korea, AI USA | 99 to 209 military factories in about seven months from mid-1950, and back to 99 within a month of the war ending |
| State handed over, annexation, release, civil war | Capacity moves the same day; nothing counted twice |
| Reload | 1980 identical; 1949 differs only by the war in China and the subjects' share on the first day |
| Three years from 1949, old and new mod | World output 25,088 and 25,111. Military factories 636 and 737, divisions 1,635 and 1,756, 90 of these 121 in Nationalist China (one run each) |
| South Korea | Held on in two long runs and in the old mod, overrun in early 1951 in the third. Watch this when balancing |
| Mouse test | Buttons, target marker, months to go, cap, handing back |

These runs had no DLC.

### Households first, live

Live since 2026-12-30. The game no longer sets factories aside for consumer goods; the monthly goods tick does.

| Rule | Value |
|---|---|
| What households ask | As before: at least 10% of all factories, set by laws, ideas and leaders. The 1,238 `consumer_goods_factor` lines are untouched |
| Base share in laws and ideas | The 21 `consumer_goods_expected_value` lines are now `cwic_household_share`. Use that in new content; the game's own modifier does nothing |
| What is set aside | Only the factories whose output had materials that month. The rest build |
| Fractions | Carried to the next month, so Singapore's only factory works about half the time on goods |
| Floor for construction | A fifth of all civilian factories. None with one or two of them, since step 5: public works build there |
| Basic goods | Get enough points for demand at home before other goods, as far as steel allows |

The factories are held with `civilian_factory_use` (`cwic_hh_lock`), which follows by the next day. The game's own consumer goods share was tested first: it refreshes only about once a month or when the factory count changes. Its row in the Construction window cannot be removed and now points to the Households row.

| Check at day 200 | 1949, step 2 | 1949, step 3 | 1980, step 2 | 1980, step 3 |
|---|---:|---:|---:|---:|
| Civilian factories set aside | 515 | 432 | 516 | 412 |
| Free for construction | 761 | 821 | 769 | 871 |
| Average coverage of basic goods | 99.3% | 99.7% | 98.5% | 99.8% |
| Average coverage of durable goods | 99.5% | 98.0% | 99.1% | 99.6% |

Three years from 1949, one run each: world output 25,044 in step 2 and 25,064 in step 3, 711 and 791 factories free for construction, 1,716 and 1,731 divisions, basic coverage 98.3% and 98.7%, durable coverage 98.4% and 97.3%. Singapore drops from 92% to 79% basic coverage because its only factory now also builds; lifting the construction floor for countries with one or two civilian factories, with step 5, brought it to 100%.

Starting output shows 0 differences at both starts, reloads match, and the panel was tested as the USA. In 1949 basic coverage is lower in Hungary (96%, the construction floor) and Nationalist China (73% against 85%, losing its war). DLC was active in these runs.

### Public works, live

Live since 2026-12-30, in `IC_Public_Works.txt`. Every country builds infrastructure at one site at a time, whatever its industry does. The Works page of the Industry panel shows it.

| Rule | Value |
|---|---|
| What can be built | One level of municipal, state or water infrastructure in an own state that is not occupied |
| Work needed | The building's own cost: 8,000 + 500, 6,000 + 1,000 or 10,000 + 2,000 per level |
| Local labour | 150 a month, as much as one powered factory. Free, the same in every country, and outside Industrial Capacity |
| Hired builders | 600 more a month, paid monthly from the treasury. Without money they stay away and labour goes on |
| Price | Three years of the output the level adds, as for investment projects. Work done by local labour costs nothing |
| Progress | Kept in the state (`cwic_pw_x`) when the site or the owner changes |
| Site | The player's choice. Otherwise the level that adds most output for the work left. When a level is done the work goes on by itself |
| AI | Hires builders with fewer than five factories free to build, a year's pay above the 5% cash reserve, and a bill within 10% of the surplus plus 0.4% of the cash above 6% of GDP |

Works never read the number of factories, so 0, 0.4, 0.9 or 1.7 IC makes no difference to them.

| 200-day games | 1949 | 1980 |
|---|---:|---:|
| Countries without a civilian factory, all building | 41 | 54 |
| Countries that hired builders | 88 | 42 |
| Countries with negative cash | 0 | 0 |

Three years from 1949, one run: 217 levels finished, 90 countries hired builders for 9 billion in all, none had negative cash. World output 25,126 against 25,064 in step 3, 791 factories free for construction in both, 1,728 and 1,731 divisions. Togo and Kuwait finished three levels each. Singapore and Ghana could not afford builders and were about two thirds and three quarters through one level of state infrastructure.

Checked in game: Singapore without its factory; Togo without any; Ghana with an empty treasury; a Kuwaiti site handed to Iraq; a reload; starting output at 0 differences at both starts; the Works page as Togo with every button.

Not included: factories, power stations and other buildings, foreign contractors, and works paid with loans. A first factory came with [step 5](#capacity-follows-the-economy-live).

### Capacity follows the economy, live

Live since 2026-12-31. The state formula (`cwic_update_state_output`) keeps the performance of each state in `cwic_ic_q`, and `cwic_ic_update` multiplies the state's factories by it.

| Rule | Value |
|---|---|
| Performance | (productivity now / at the start) ^ 0.5. Productivity is development, schooling, infrastructure, labour supply and growth: output per unit of plant |
| Why not output itself | A new building adds output and plant alike, so it does not raise performance and there is no loop. Damage counts once, through the factories |
| Labour | More jobs than workers lower it, so building beyond the workforce gives less |
| Pool | Undamaged factories x performance, summed over controlled states and rounded, plus grants at face value |
| Limits | 0.25 to 4 |
| Start and conquest | 100% everywhere on day one. The value stays with the state when it changes hands |
| Split between arms and civilian work | Still set by the labels of the factories, without performance |
| First factory | Public works can build one, 30,000 work, in a state with a free slot, only while the country has no industry at all. Price as for the other works |
| Panel | The list of states has a column Worth |

| Eleven-year games, one run each | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (before) | 4.97 (4.9) | 3.23 (3.0) |
| Average performance at the end | 1.17 | 1.11 |
| Civilian + military factories, start and end | 1,811 / 2,709 | 1,839 / 2,106 |
| of these standing in states | 1,803 / 2,237 | 1,832 / 1,879 |
| Divisions, start and end | 1,785 / 1,737 | 2,121 / 2,125 |
| Countries whose factories are worth less than at the start | 9 of 151 | 2 of 174 |
| Countries with negative cash | 0 | 0 |

The 1949 result is at the top of its range. The exponent proved too weak to tune it; see [step 6](#mines-and-wells-live).

Checked in game: Poland at half its productivity (26 factories to 18) and Belgium at four times (10 to 20); a first factory in Togo; a reload with identical pools in all countries; starting output at 0 differences at both starts; both panel pages as the USA. Not seen by a player: the button of the first factory.

### Mines and wells, live

Live since 2026-12-31, in `IC_Extraction_Effects.txt` and `resource_prospecting.txt`. The 74 old development decisions and the old prospecting decisions are gone. One rule covers oil, light metals, rare earths, ore, uranium and coal in every state.

| Rule | Value |
|---|---|
| Deposit | The state's output at the start. 10% more of it can be opened, and 10% more for each excavation technology, 60% at most |
| Named deposits | 75 rows with 1,553 units, taken from the old decisions with their old amounts. They open with the excavation level nearest to the old technology |
| Site | At most 12 units, one year. A level of a hidden building gives 2 units, so a deposit can be passed by less than 2 |
| Price | Three years of sales at the starting world price. 12 units: coal $0.259B, ore or light metals $0.432B, oil $0.648B, rare earths $0.864B, uranium $4.32B |
| Player | Category Mines and Wells: one entry per state, the five largest deposits per mineral |
| AI | One site at a time, by shortage and price, above its cash reserve |
| Lost state | A finished site goes with it. Work in progress stops and the money is gone |
| Damage | Lowers the yield until repaired |
| Workers | Sites need none, or a new well would slow the rest of a small state |
| Other decisions | Six in `PRC_50s.txt` and two in `HUM.txt` keep their political power cost and draw on the deposit (`cwic_site_grant`) |
| Outside the rule | Food, and the French shipments. Focuses, events, ideas and decisions that grant a mineral give it at once and free, and since [step 8](#ai-and-content-live) it counts against the deposit |

The Chosin deposit was in state 749, which is in Brazil. It is now in 746.

**Performance fix.** Performance never reads staffing below 50%. Qatar's few factories were worth 3.11 times the start after eleven years because its population filled empty jobs; now 1.44.

Found in the engine:
- `custom_cost_trigger` gets no `FROM` in a state-targeted decision, so the price is checked in `available`.
- An offer stays on screen after its state leaves `target_array`; `visible` has to hide it.
- `cancel_effect` did not run when a state was lost.
- The state window has room for nine building types. Every further type in `common/buildings` was drawn over the slots line, also the two from [step 2](#one-pool-live). `hide_if_missing_tech` and `only_display_if_exists` do not hide them; `max_slots_vertical = 3` on the grid does. New script-only types must stay in files after `00_buildings.txt`.

| Eleven-year games | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (step 5) | 5.08 and 5.14 (4.97) | 3.26 (3.23) |
| Site levels opened | 726 and 689 | 1,260 |
| Countries with negative cash | 0 | 0 |

**From 1949 growth is above the 5.0 ceiling in both runs.** Step 5 had one run, so its 4.97 may have been a low draw. The exponent of performance is too weak to correct it: going from none to 0.5 added about 0.07 points. Decided 2026-12-31: tune after step 7, which will probably lower growth; the growth rules (1.7 points a year) are the stronger place. The sites give about a sixth of the raw material units added in 1949 to 1960, or roughly 0.01 points of growth a year.

Checked in game: a finished oil field moving with its state from Romania to Czechoslovakia; a Polish site that stopped when the state was lost; deposits running out; damage and repair; a reload with the same sites; starting output at 0 differences at both starts; as the USA, the list, the tooltip, a purchase and the state window.

### Steel and coal, live

Live since 2026-12-31, in `IC_Steel_Effects.txt`. Steelworks burn coking coal each month, and coal is traded like the other raw materials.

| Rule | Value |
|---|---|
| Steel | Construction Metals also hold ore, copper and other metals. 97 states have works, each with the share of its output that is steel (`cwic_ck_s`: Pittsburgh 1, Lorraine 0.6, the Iron Range none). Foundry districts count wherever they stand; ore mines opened by script do not |
| Need | 5 coal for 100 steel, up to 40% less with modern plant (the average year of the materials branch, full saving at 1989) |
| Lignite | 33 states, among them all of East Germany (`cwic_ck_lig`). It makes power, but no coke, and is not traded |
| Order of use | Power, consumer goods, steelworks. Steelworks never take coal that power needs |
| Stock | Six months at the start and with new or conquered works. A third of what is missing is ordered each month |
| Short of coal or power | The works move a quarter of the way to the share they can run each month, 30% at least, and recover at the same pace. Power counts against the best supply the country has had |
| Trade | Coal is item 12 of the order book, base price 0.6 (11 is arms). A country sells only coking coal its own works and goods do not need. The AI buys for its works by itself; a player with automated purchasing too |
| Player | Coal has a row, a price and a ledger line on the Trade screen; *Goods need* shows what the works take, their stock and what is lost. The Industry panel names slow steelworks |

**Ore is left out** (approved 2026-12-31). It would need its own resource: today ore and steel are one.

From `development-branch`, with this step: coal at 0.6, and lower factory energy use (`ENERGY_SCALING_COST_BY_FACTORY_COUNT` 0.008, stronger power stations). Italy, Sweden and the other countries that started short of power now have enough. Coal sites follow the price: 12 units cost $0.259B.

Found in the engine:
- `resource@X` in a state leaves out national bonuses; the country's `resource_produced@X` has them. The rule scales by the ratio of the two.
- `state_resources_steel_factor` adds to the other factors of the state, so the brake is multiplied by what they make together. That is measured in the first short month (1.07 in East Germany and Japan).
- `country_resource_cost_coal` rounds fractions down, and a negative balance cuts power before anything else.
- `resource@` shows deliveries and charges only on the next day.

| Eleven-year games | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (step 6) | 4.91 (5.08 and 5.14) | 3.17 (3.26) |
| Target | 4.4 to 5.0 | 2.9 to 3.5 |
| Countries with negative cash, or short of power after the first month | 0 | 0 |
| Countries with slow steelworks | 0 | 0 |
| Coal traded, units a month, second month to last year | 44 to 182 | 73 to 129 |

Three small corrections came after the 1949 run: coal need follows national bonuses, new works bring six months of stock instead of three, and the usual share sold is set at the start. Without a shortage they only change how much coal is used and traded. The first one is in the 1980 run.

Tested: East Germany cut off from imports (steel from 77 to 51 in four months, towards 30%, back up when trade resumed); a power loss in Japan; short and working states changing hands; a new foundry in Ireland; a reload in the middle of a shortage with the same figures; starting output at 0 differences at both starts; as Italy, the Trade screen with an order, a refusal and the tooltip, and the Industry panel.

**Also from `development-branch`, in its own commit:** budget and tax changes cost 5 political power instead of 15, and monetary and currency measures about a quarter of before. The education change (`edf6aa88390d`) followed on 2027-01-02, [with slower paces](economy_phase_4_plan.md#education-and-growth-tuning). **Checked, still to merge:** the Vietnam focuses (`63396b684af5`) move inflation, corruption, black market and the productivity penalty, no money, and every effect they use exists here. To check before a full merge: company starting cash (`e252bac6b34d`) and the consumer goods floor (`31e22a4b952a`, `1f91b007a6de`). A trial merge gives 37 conflicts.

### AI and content, live

Live since 2027-01-01. AI countries build what they are short of, and content does what its text says.

| Rule | Value |
|---|---|
| Factories or offices | `ai_economic_planning` chooses each month, if more than 60,000 people are out of work, oil is not short and power is above 95%. Offices up to one for four units of Industrial Capacity in 1950, two for four from 1975; otherwise factories. Short of steel: offices |
| Where | `cwic_ai_queue` queues one in the own state with a free slot where idle workers would produce most |
| Pace | An eighth of the free factories is saved up each month (`cwic_ai_bank`, 20 for each free factory); a factory costs 30,000, an office park 35,000 |
| Shortages | `CWIC_building_strategies.txt` holds positive entries that switch on with a shortage: food, power, steel, rare earths. Steelworks and rare earths only from 10 units of Industrial Capacity, and only until the shortage is covered |
| Nothing short, no one idle | Infrastructure |
| Coal sites | The AI weights coal by 4 when power lacks it or when spare coking coal (`cwic_ck_v`) is below 15% of what its own steelworks need, so that buyers keep their supplier |
| Minerals from content | A grant by a focus, event, idea or decision counts against the deposit of the state (`cwic_dep_og_*`). After adding one, run `site_grants.py`; `--check` must report 0 |
| Trade opinion | `trade_opinion_factor` changes the freight a buyer pays, by half at most |
| Conversion cost | `conversion_cost_civ_to_mil_factor` changes how fast industry turns to arms |

Gone: the old building targets (`CWIC_dynamic_building_targets.txt`, the `ai_*` globals), which were below what already stood; the script that queued one to three water works a month; `base_cost_conversion`; and `min_export`, mil-to-civ conversion, faction trade opinion and `resource_trade_cost` lines without effect.

Found in the engine:
- A `build_building` strategy without a target means *convert* for buildings that have `base_cost_conversion`.
- A building granted to a state without free slots still appears.
- Imports bring a balance to 0, so a strategy that ends at a higher surplus keeps an importer building for ever. The first long run went from 14 steelworks to over 200.

| Long games | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (step 7) | 5.03 over ten years (4.91) | 3.05 (3.17) |
| Target | 4.4 to 5.0 | 2.9 to 3.5 |
| Countries with negative cash | 0 | 0 |
| Divisions, start to end | 1,785 to 1,823 | 2,121 to 2,178 |
| Steelworks buildings, start to end | 14 to 68 | 17 to 44 |

The 1949 figure is at the top of its range. An earlier run with the same pace gave 4.98 over eleven years. Cutting the pace from 37.5 to 30 and then 20 for each free factory changed growth by no more than two runs differ, so growth has to be tuned elsewhere. Jordan, at 84 to 89% of its power, was the only country short for long.

Tested: an oil grant taking 8 units from its deposit; arms speed and freight with the bonuses; Brazil building a farm while short of food; Japan, short of power, queueing a power plant behind older projects; the USA opening a coal site in a forced shortage, after seven months; starting output at 0 differences at both starts; a reload. As Italy: the Construction window without conversion, the bonus texts, the `+1` tooltip, the refusal when no seller has stock, and policy buttons at 5 political power. Not seen: the shortened refusals for cash and reserves.

Known gaps:
- `trade_cost_for_target_factor` (738 lines, 516 of them in hidden customs-union ideas) and `overlord_trade_cost_factor` (22) belong to vanilla trade, which is closed. Script has no known way to read targeted bonuses.
- 1,559 focuses have empty rewards: unfinished content.

## Main risks

| Risk | Guard |
|---|---|
| **A growth loop.** Output gives IC, IC builds factories, factories give output. World growth was settled today | Step 5 comes last of the group and can be reverted alone. `growth_sources.py` shows what factories and offices add; now 0.7 points a year |
| **Arms and armies grow with IC.** Unit costs are set for today's fixed numbers | D2, plus division and equipment counts in the long runs |
| **Mobilising slows growth.** Growth reads the share of civilian factories left free, so arms would lower it | Wanted, but checked: a country at war must not collapse |
| **Players lose track.** Factory numbers in the top bar move by themselves | The Industry view and tooltips name each change and its cause |

## Not in Phase 5

Plans, economic models and COMECON coordination, new resources such as copper and bauxite, sovereign funds, a grid between countries (Phase 6 or later), and any wider GUI rework.
