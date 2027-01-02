# Phase 4 plan: sectors, state output, modernisation

**Approved 2026-12-27 with every recommendation below. All nine steps are live and playtested. [Long-run growth](#long-run-growth) was fixed on 2026-12-29.** [Spec §5](economy_industrial_capacity_spec.md#5-state-output-sectors-and-development) stays authoritative. The workbook compared here is the [first draft](economy_sector_modernization_draft.xlsx); no newer revision or playtest notes were supplied. Repeat the comparison when one arrives.

## Decisions (approved)

| | Question | Decision |
|---|---|---|
| D1 | How many sectors does each state keep books for? | Nine: agriculture, extraction, heavy industry, manufacturing, construction, commercial services, finance, tourism, and public and household services. These are the eight of spec §6.1 plus a home for government, housing and informal work. The workbook's 29 become branches inside them. The engine could carry 29; the start data and the player's screen could not. |
| D2 | Is modernisation bought per state or per country? | Per country and branch, each project placed in a host state that must keep the industry. Losing the state loses the plant. |
| D3 | How much of the workbook goes in first? | Four branches: Ferrous Metallurgy, Machinery, Electronics and General Agriculture (70 of 391 rows). Add the rest once the rules work. |
| D4 | Do countries buy the 160 rows dated 1949 or earlier? | Seed them from each country's level at the start. Only countries that lack them buy them, cheaply. |
| D5 | Who gets the output of an occupied state? | The owner loses it; the occupier gets half until it owns the state. |
| D6 | About 360 content bonuses (for example `productivity_factor`) appear on the Finance tab but do nothing. Make them work? | Yes, in step 3, with a cap of 15% per sector. Otherwise the text has to go. |
| D7 | What replaces the automatic yearly growth? | Investment, skills and modernisation, tuned to the same world growth as [now](economy_rework_handoff.md#balancing-2026-12-26): 4.7% a year from 1949, 3.1% from 1980. |

## Workbook against the spec

| | |
|---|---|
| **Matches** | Office, industrial, agricultural and extraction families. A separate economy screen instead of normal research. Research or a date opens a method and investment puts it to work. Effects change the sector, not national GDP directly. Results are cached when a project ends. Deposits, skills, power and policy limit what is possible. |
| **Conflicts** | |
| Stacking | 264 rows raise physical output and 221 raise sector value, up to 23 rows in one sector. The spec wants one measure of how modern the plant is. Each project should move that measure, not add its own bonus. |
| Start | Every country begins with the oldest method of each sector, so the USA of 1949 would start with moneylending and market stalls. The spec asks for a dated start for each bookmark. |
| Extraction | The workbook lets extraction sites use building slots. The spec wants that compared with a limit set by the deposit (§5.7, tested in Phase 5). |
| Sector list | Refining and petrochemicals are one industrial sector; the spec leaves the location of refineries and steel to Phase 5. |
| **Missing** | Construction, housing, government and informal work. Expansion against modernisation. Decade events and national situations. Usage and damage. Foreign routes (licence, machinery, technical help, company). Ownership. AI rules. Start levels. All 361 purchasable projects lack a cost and a length; 255 of 391 dates are unchecked; 43 rows are dated 2010 or later. |

## What the game has now

| Area | Today | Read by |
|---|---|---|
| State output | `cwic_calc_state_output` rebuilds it every month from buildings, workforce, education and development, times one productivity number for the whole country. Nothing carries over. AI countries refresh every third month. | GDP, HDI, debt that moves with a state, INO, MAL and DDR maps |
| Sectors | Six: civilian, services, military, mills, extraction, food. They cover 44% of world output in 1949 and 33% in 1980. The rest is workforce in no sector, so the pie chart shows shares of a minority. | Tax mix (`cwic_tax_sector_mix`), private export strength (`cwic_fxp_w`), company profits (`CWIC_*_index`), rentier crisis checks, Finance pie |
| GDP | Sum of owned states / 10 | Taxes, spending, private imports, loan and arms credit limits, aid, technical help, grant cap |
| Growth | 1% a year for all from 1950 to 1973, plus catch-up for poorer countries, on the whole country including mines and wells | |
| Buildings | Factories, office parks, farms, mills, docks. No district or construction sector. | Goods: civilian factories and office parks. Trade: raw output through `resource@`. Machinery: civilian factories. None of them reads state output. |
| Ownership | Companies have a presence of 0 to 5 per country, not per state. Their profits go to company cash and nothing leaves the host's treasury or reserves. Seizing one pays cash. | Company AI, nationalisation decisions, unrest |
| Modernisation | None. Nearest: state development 0 to 5, eight farm technologies, 74 resource site decisions, technical help and machinery from Phase 3. | |

## Engine tests, 2026-12-27

Fresh games from both starts, one binary reload each, no DLC, and separate Disabled runs. The overlay was disposable. The day-2 capture is kept: `state_baseline.py`, with `sim/state_baseline_1949.csv` and `state_baseline_1980.csv`.

| Question | Result | Consequence |
|---|---|---|
| Can both starts be captured exactly? | Yes. All 2,113 states; country sums equal GDP. The formula recomputed outside the game agrees within 1%; Kangwon in 1980 does too once its four arms factories, moved in after the startup calculation, are left out. | Safe to migrate from |
| Is the start the same every time? | Stored output and sectors: yes, digit for digit in repeated runs at both starts. Live readings on day 2 can differ: one unit of food in one state in 1949, four arms factories moved between two North Korean states in 1980. The check compares stored figures only. | Disabled can be checked number for number |
| Does Disabled use the state formula? | Yes, once at startup, then the values stay frozen (no change in 72 days) | A new formula must leave the old one in place for Disabled |
| A state changes owner | Counted once, by the new owner, from the next close. Its output jumps to the new owner's productivity: Hainaut to Spain 127 to 91 in 1949, South Brabant to Spain 1,797 to 2,234 in 1980. | Productivity must belong to the state |
| A state is occupied | The owner keeps all of its output and the occupier gets none | D5 |
| Buildings are damaged | `building_level@` ignores damage (7 levels with 3 damaged reads 7); `non_damaged_building_level@` reads 4 | Bombing does not touch output today |
| Same wells, same volume, over New Year 1950 | Value rose in all 306 states checked, by 1.5% in the middle case | This is the compounding the spec forbids |
| Extraction held apart at a fixed price and volume | No drift after 10 closes | The spec's split works |
| Output carried between months, closing 0.34% of the gap | Correct, except that values below 0.1 stop moving: 78 states in 1949 and 60 in 1980 stuck | Store sector values times 100 |
| Large numbers | 1,400,000 x 1,000 wraps to a negative number without an error | Times 1,000 is unsafe for country totals; keep those unscaled |
| Decade change | Modifier swapped once in every country in January 1950, also after reload. Adding the same modifier twice does not stack. 1980 to 1990: see [step 6](#step-6-decades-and-situations). | Eras are safe |
| Reload | Carried values identical in every state | |
| Speed, all states once | Current formula 28 ms; carrying 6, 12 or 29 sectors 7, 12 or 33 ms | Speed does not limit the sector count |

## Steps

Every step works for the AI when it goes in and leaves Disabled alone. Each one ends with: the checks listed in the handoff, `state_baseline.py check` on Disabled at both starts, a fresh game and a reload at both starts, and a three-year run when growth or money changes.

| | What you will see | Done when |
|---|---|---|
| **1. Books** (live) | A Sectors page in Finance with nine sectors that add up to 100% of GDP, by country and state. GDP, taxes and trade stay the same. | Every state's output equals the baseline at both starts; taxes, exports and company profits still read the old six |
| **2. Output belongs to the state** (live) | Conquest, occupation and bombing have the right effect. Output changes gradually instead of jumping. Mines and wells no longer grow by themselves. Taxes and exports read the new sectors. | Start GDP matches the baseline; a moved state keeps its output; an occupied one is counted once; a fixed well stays fixed; a repaired factory recovers |
| **3. Growth has causes** (live) | Education, infrastructure, investment and content bonuses raise a sector's potential. The automatic yearly growth goes. | World growth near the present figures; a USA, Korea, India and Kuwait comparison; every bonus shown has an effect |
| **4. Modernity** (live) | Each branch shows how modern its plant is. A new decade moves the frontier: old plants still produce but sell less. | Both starts give believable levels; a frontier change alone never lowers physical output |
| **5. First projects** (live) | Four branches with projects: cost, time, host state, and a choice between expanding and modernising. Pay yourself, or use a licence, machinery or technical help from Phase 3. | Paid once; stops cleanly for lack of money, a lost state or a broken contract; the AI invests without going broke |
| **6. Decades and situations** (live) | A world event each decade, and national situations such as resource dependence or export-led growth | No flicker between situations; no stacking after reload |
| **7. Farming and export crops** (live) | Land reform and mechanisation routes. Cocoa, coffee, sugar and similar crops earn foreign money. | A cocoa price fall hits receipts once and does not also cut GDP |
| **8. Ownership** (live) | Foreign shares per branch. Profits leave through the foreign exchange account. Nationalising changes who is paid, not what is produced. | Money leaving hosts equals money reaching companies; GDP unchanged on the day of a seizure |
| **9. Remaining branches and world report** (live) | The rest of the workbook and yearly rankings | Long runs from both starts |

Factories, slots and extraction buildings do not change until Phase 5. Steel, coal and power stay as they are.

**Main risk: step 3.** It replaces the source of nearly all growth, and taxes, loans and prices follow GDP. It gets its own calibration and can be reverted alone.

## Step 1: how output is split

`cwic_calc_state_sectors` fills `cwic_sec^0` to `^8` in each state right after the state formula, and in each country as the sum. The order is the one in D1. The last sector is what remains, so the nine always equal output. The Sectors page, the Overview pie and, since step 2, corporate tax and private exports read them. Disabled does not compute them.

Buildings go to their own sectors: mines and wells to extraction; mills, arms factories and docks to heavy industry; civilian factories 25% heavy, 55% manufacturing and 20% construction; office parks 45% commerce, 35% finance, 5% tourism and 15% public; farms to agriculture, less up to 80% counted as food processing in rich states. The rest of output, which is plain workforce, is divided by the state's income per head (`cwic_state_gdp_pc`):

| Share of the rest, % | Poor (2.7) | Middle (12.2) | Rich (54.6 or more) |
|---|---:|---:|---:|
| Agriculture | 48 | 16 | 0 |
| Heavy industry | 2 | 7 | 7 |
| Manufacturing | 9 | 13 | 7 |
| Construction | 3 | 8 | 12 |
| Commerce, transport | 19 | 28 | 29 |
| Finance | 1 | 4 | 8 |
| Tourism | 1 | 2 | 4 |
| Public, household | 17 | 22 | 33 |

Values between the columns are interpolated on the logarithm of income. The plan named development and education; income per head already contains both and was the only driver fitted.

The table is fitted to value added by sector in the [GGDC 10-Sector Database](https://www.rug.nl/ggdc/docs/10sd_jan15_2014.xlsx) (January 2015 release): 55 country-years for 33 countries near the two starts. Outside mining, the average miss is 6 points of GDP per sector group. The source has five usable groups: agriculture, industry, construction, commerce with transport, and finance with public services. **The splits inside a group (heavy against light industry, commerce against tourism, finance against public services) and every building split are estimates.** The source has no USSR and no Kuwait, and it has Brazil only from 1990. These three were not checked.

| In-game share at the start, % | Agr. | Extr. | Heavy | Manuf. | Constr. | Comm. | Fin. | Tour. | Public |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| USA 1949 | 6 | 4 | 9 | 24 | 7 | 22 | 12 | 3 | 15 |
| USSR 1949 | 19 | 4 | 9 | 18 | 6 | 21 | 5 | 2 | 16 |
| UK 1949 | 14 | 6 | 9 | 16 | 5 | 23 | 10 | 2 | 15 |
| Japan 1949 | 17 | 2 | 8 | 18 | 8 | 23 | 5 | 2 | 19 |
| Brazil 1949 | 30 | 1 | 8 | 15 | 6 | 20 | 3 | 1 | 16 |
| Korea 1949 | 50 | 0 | 4 | 11 | 3 | 16 | 3 | 1 | 12 |
| Egypt 1949 | 39 | 0 | 6 | 14 | 4 | 18 | 7 | 1 | 12 |
| India 1949 | 47 | 0 | 3 | 9 | 3 | 18 | 1 | 1 | 16 |
| Ghana 1949 | 38 | 6 | 7 | 15 | 5 | 15 | 1 | 1 | 12 |
| Kuwait 1949 | 51 | 20 | 6 | 13 | 5 | 2 | 0 | 0 | 2 |
| USA 1980 | 3 | 4 | 9 | 22 | 8 | 23 | 11 | 3 | 18 |
| USSR 1980 | 9 | 3 | 9 | 18 | 8 | 23 | 6 | 3 | 21 |
| UK 1980 | 3 | 6 | 9 | 16 | 7 | 25 | 12 | 3 | 19 |
| Japan 1980 | 2 | 1 | 8 | 15 | 11 | 25 | 7 | 3 | 27 |
| Brazil 1980 | 11 | 0 | 8 | 14 | 9 | 26 | 6 | 3 | 23 |
| Korea 1980 | 17 | 0 | 7 | 18 | 7 | 24 | 5 | 2 | 19 |
| Egypt 1980 | 25 | 0 | 7 | 16 | 6 | 23 | 5 | 2 | 17 |
| India 1980 | 39 | 0 | 4 | 10 | 4 | 21 | 2 | 1 | 18 |
| Ghana 1980 | 23 | 3 | 8 | 17 | 7 | 21 | 3 | 1 | 17 |
| Singapore 1980 | 4 | 0 | 25 | 11 | 9 | 21 | 5 | 2 | 21 |
| Kuwait 1980 | 53 | 9 | 3 | 10 | 4 | 10 | 1 | 1 | 9 |

Known errors, all for step 2 or later because fixing them would change GDP or needs data the state does not hold: oil and mining countries show too little extraction (Kuwait 20% in 1949) and too much farming, because the state formula undervalues raw output; the USSR shows no lean towards heavy industry.

## Step 2: output belongs to the state

`cwic_update_state_output` replaces `cwic_calc_state_output` when the rule is on; both start from `cwic_calc_state_inputs`. The old formula still runs once for Disabled. Starting figures match the saved baseline digit for digit at both starts.

| Rule | How |
|---|---|
| Productivity stays with the state | `cwic_prod` in each state. The owner's yearly growth moves it in proportion. A new owner's level does not. |
| New capacity takes effect over months | `cwic_cap` carries six groups (civilian, services, military, mills, farms, workforce) and closes a quarter of the gap each month. AI countries close three months at once on their quarterly pass. |
| Demolished levels go at once, damaged ones while damaged | `cwic_lvl` holds last month's levels; `non_damaged_building_level@` gives the share still working, infrastructure included |
| Mines and wells do not grow by themselves | Volume times a unit value fixed at the start (`cwic_rgo_v`) |
| Occupied land (D5) | `cwic_state_occupied`: the owner gets nothing, the controller half. A controller that is an ally, overlord, subject or fighting on the same side does not count as an occupier. Greece's one occupied state in 1949 counts from June, so the starting target holds. |
| Corporate tax | Mix = half of (commerce + finance + tourism - farming, as a share of GDP, less 0.19) |
| Private exports | Weight = 0.75 x (extraction + heavy industry + manufacturing + a quarter of farming) + tourism. The USA's share of the 1949 weight falls from 38% to about 32%; India's rises from 0.5% to about 3%. |

Company profits and the rentier checks read the new sectors since [step 8](#step-8-ownership).

| Test, 2026-12-27 | Result |
|---|---|
| Belgian state to Spain | 284.0 to 284.1 in 1949, 1,796.7 to 1,797.0 in 1980 (it used to jump) |
| Venezuelan states held by Colombia | Eight of nine held in 1949: Venezuela's GDP 80 to 6, Colombia's 319 to 356. Venezuela's cash stayed positive. |
| Two damaged factories in Canada | 162.7 to 0 while damaged, back in step with the repair. An AI country can notice up to three months late. |
| Two factories razed in Sweden, three built in Italy | 114.4 to 0 at the next close; 183.8 to 245.1 at the first, measured at the slower trial rate below |
| Save and reload, both starts | Carried capacity the same in every state 25 days later, except one state in 1980 |
| Unit value of raw materials over 255 days and New Year 1950 | No drift in any state |
| World growth over three years, old and new | 4.5% and 4.8% from 1949 (one run each; China's war went differently), 3.1% and 2.9% from 1980 |

A rate of 8% a month was tried first and cost 0.3 to 0.8 points of growth a year over the first three years.

## Step 3: growth has causes

Live. `cwic_apply_catch_up_growth` is gone. Every monthly pass (`cwic_growth_inputs` for the country, `cwic_state_grow` for each state) moves the state's growth index `cwic_grw`, which starts at 100 and multiplies its output. Raw materials keep their fixed unit value and do not take it.

Growth in % a year = investment x stability x infrastructure x (new methods x education + pace x gap x education), at most 8.

| Part | Rule |
|---|---|
| Education | (10 college + 6 secondary + 4 primary + 2 literate) / 660, in percent of people, at most 1.2. Kept apart from `HDI_EDU`, which weighs literacy more since [2027-01-02](#education-and-growth-tuning). Technical help adds half as much again to what a state can copy, at least 0.25 |
| Infrastructure | 0.85 + 0.05 per level of the three kinds, at most 1.15 |
| Investment | 0.4 + (civilian factories free for projects + imported machinery + 2) / (civilian factories + 4), from 0.5 to 1.5 |
| Stability | 0.85 + 0.2 x stability |
| New methods | 0.5 (0.65 until 1973 and 0.26 after, before the [tuning](#education-and-growth-tuning)) |
| Pace | 1.5 until 1973, 1.25 after (1.7 before the tuning) |
| Gap | ln(best US GDP per head so far / own), at most 4; half for planned economies |

**Content bonuses** work now. Each counts the change since the start, because starting GDP already contains the starting values. The target is capped at 15% either way per sector and the economy follows by 0.15 points a month. A country's start lasts until its first monthly pass; for AI countries until their third, because they set taxes and leave opening shortages in that time. `food_income_bonus` counts too.

The contraction, stagflation and collapse-spiral crisis ideas lost their output penalties. They fire when GDP falls, so a working penalty kept them going: India lost 10% in its first year. Their other penalties stay.

The Sectors page has a third panel with the causes of growth and each bonus, now and where it is heading.

Three-year runs, growth in % a year:

| | world | USA | SOV | JAP | BRA | RAJ | ENG | KUW |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1949, step 2 | 4.82 | 3.01 | 5.60 | 9.58 | 2.88 | 3.90 | 5.54 | |
| 1949, step 3 | 5.16 | 3.92 | 6.45 | 9.09 | 3.89 | 2.39 | 6.41 | -0.41 |
| 1980, step 2 | 2.91 | 2.34 | 3.91 | 3.22 | 3.92 | 2.72 | 2.85 | |
| 1980, step 3 | 3.33 | 2.77 | 3.95 | 4.07 | 3.89 | 3.13 | 3.35 | 2.18 |

South Korea grew 4.29% from 1980. From 1949 its figure depends on how the Korean War goes.

Checked: all four starting baselines at 0 differences; each bonus at +15% raises its own sector by 15% and no other (metallurgy has no plant in the three countries tested); technical help fresh and after reload (`trade_runtime.py --industry`); the page in a player game.

Open: Kuwait's oil is still undervalued, so it barely grows. Longer runs led to two changes, see [long-run growth](#long-run-growth).

## Step 4: modernity

Live. Each country started with four branches: metallurgy, machinery, electronics and farming; [step 9](#step-9-remaining-branches-and-world-report) made them sixteen. `cwic_plant^0-15` holds the average year of the equipment in use. `cwic_plant_update` moves it after every full economy pass.

| Rule | How |
|---|---|
| Start | Ten years old in the USA. Older by 8 years for each step of income gap (natural logarithm) and by up to 15 for low schooling, at most 50. In 1980 also: US steel -8; Japanese steel and electronics +6, machinery +3; Soviet steel -4, electronics -8, farming -6; West German machinery +4; Korean steel +8, electronics +6 |
| Renewal | 6% of the plant a year, times investment from step 3. New plant is up to 20 years behind the frontier where schooling is poor. Plant never gets older by itself |
| Frontier | The first year of the current decade, worked out from the date. Nothing is stored, so a reload cannot apply it twice |
| Modern | 100% less 1.5 points for each year behind the frontier, at least 10% |
| Sales | Private export weight x (0.6 + 0.4 x modern). Heavy industry uses metallurgy and machinery, manufacturing uses machinery and electronics, farming its own. Raw materials and tourism are not affected. World payments are a fixed pool, so this moves shares |

GDP and physical output do not read plant age; projects in step 5 will. The Sectors page switches its lower panel between growth and plant, and names the typical method from the workbook.

| Modern, % (metallurgy) | USA | UK | West Germany | France | Japan | USSR | Brazil | India |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| July 1949 | 99 | 87 | 84 | 90 | 86 | 84 | 64 | 45 |
| April or May 1980 | 73 | 81 | 82 | 82 | 90 | 66 | 57 | 29 |

Checked: starting output at 0 differences at both starts; over New Year 1950 the UK's plant went from 87% to 73% modern and no country's plant got older or lost output for it; plant after reload the same in 1980 and within 0.1 year in 1949; three-year growth 5.2% and 3.4%, no negative reserves; the page in a player game.

Not covered: conquest does not mix the two countries' plant ages, which waits for host states in step 5.

## Step 5: first projects

Live, in `IC_Projects_Effects.txt`. Metallurgy, machinery, electronics and farming each take one project at a time, on the third view of the Sectors page.

| Rule | How |
|---|---|
| Payment | One strict payment a month (`cwic_try_elective_spend`), after deliveries in the world tick. Each payment installs that month's share, so a stopped project keeps what was paid for and nothing is paid twice |
| Size | 3% of the country's branch, or a quarter of what the host state has if that is less |
| Cost | Three years of the output that expanding adds, over 24 months; down to half for the older methods a country with little schooling can use |
| Expand | Adds the full output, at the year of the new plant |
| Modernise | Replaces 20% of the branch's plant at full size. Output rises 0.8% of the replaced part for each year gained, so it beats expanding when plant is more than about 19 years behind |
| Host state | Holds the added output (`cwic_pj_out`) and plant years (`cwic_pj_yr`). Both go with the state. The player hosts in the state picked in the list |
| Own funds | Plant up to 20 years behind the frontier where schooling is poor |
| Licence | Newest plant, 25% more, paid monthly to the richest country that would sell arms licences and has twice the income per head |
| Technical help | Newest plant in 18 months, while a Phase 3 contract runs |
| Imported machinery | Half the schooling lag. Lots from a Phase 3 contract cover up to half the bill at $50M each and no longer speed up construction |
| Trouble | Without money or a contract, or with the host occupied, it waits and stops after six months. A lost host ends it at once. AI countries go on with their own money when a contract ends |
| AI | After a full economy pass, one new project at most, in the largest free branch it can pay for. All instalments stay within 30% of the monthly surplus plus 1% of the cash above 6% of GDP, and a year of the new one leaves the 5% cash reserve whole. It modernises when plant is more than 15 years behind |

Each branch follows one line of 8 or 9 methods taken from the workbook, not all 70 rows: with one measure of plant age, parallel methods in a branch would do the same thing.

| Three-year run | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (step 4) | 5.1 (5.2) | 3.2 (3.4) |
| Projects started / finished | 693 / 344 | 718 / 285 |
| Countries that invested | 124 | 165 |
| Paid, D | 94 | 186 |
| Countries without cash at the end | 0 | 0 |

Checked in game: no branch paid twice in a month; six months without money; a host state handed to Spain; a stop by hand; a licence broken by war, and technical help and machinery without a contract, for a human USA; reload (plant within 0.04 year); accounts balance; all four starting baselines at 0 differences; start, stop, route and state clicks in a player game. Not run: an occupied host.

## Step 6: decades and situations

Live, in `IC_Eras_Effects.txt` and `IC_Eras_Triggers.txt`, with the news in `CWIC_Economic_Eras.txt`. The decade and the national situation change what each sector earns relative to the others. The fourth view of the Sectors page, Outlook, shows both.

| Decade | Returns up | Returns down |
|---|---|---|
| Before 1950, Postwar Recovery | none | none |
| 1950s, Reconstruction | heavy industry 6, construction 5, extraction 2, manufacturing 2 | finance 3, farming 2.5, commerce 1.5, public 1.5 |
| 1960s, Mass Production | manufacturing 5, tourism 4, construction 3, heavy industry 2 | farming 3, commerce 2, finance 2, public 2 |
| 1970s, Energy and Inflation | extraction 8, farming 3, public 2.5, finance 2, commerce 0.5 | heavy industry 6, manufacturing 3, construction 2, tourism 2 |
| 1980s, Automation | finance 6, tourism 3, manufacturing 2, commerce 2 | extraction 6, heavy industry 5, farming 3, public 2, construction 1 |
| 1990s to the end, Global Supply | finance 5, commerce 4, tourism 4 | farming 4, extraction 4, heavy industry 4, public 2, construction 2, manufacturing 1 |

Figures are percent of the sector's output. Each table adds between -0.2% and +0.1% to world GDP, so a decade moves output between sectors and does not raise growth.

| Slot | Situation | Begins | Ends |
|---|---|---|---|
| Structure | Resource dependence | extraction above 5% of GDP, or more than 10 oil per civilian factory; low schooling | 3.5%, or 7 oil, or better schooling |
| | Agrarian economy | farming above 33% of GDP | 27% |
| | Commercial centre | services above 40% (Hong Kong and Singapore always) | 36% |
| | Mature industry | income above 55% of the leader's and industry above 22% of GDP | 47% or 18% |
| Policy | Planned heavy industry | a planned economic system | another system |
| | Import substitution | industry above 12% behind Limited Exports or Closed Economy, or a poor state-led economy | 10%, or a change of policy, schooling or income |
| | Export-led growth | open trade law, industry above 24%, schooling above 0.6, income below 80% of the leader's; also Japan from mid-1952 and Korea, Taiwan, Hong Kong and Singapore from 1962 | 20%, 0.5, 90%, or a closed trade law |
| Trouble | Isolation | Closed Economy law | another law |
| | Stagnation | investment times stability below 72% | 82% |

| Rule | How |
|---|---|
| Coexistence | One situation per slot at most, the first that fits in the order above. Any combination across slots is allowed and their returns add up |
| No flicker | Separate begin and end limits. After a slot changes it cannot change again for 12 months |
| Slow change | Decade returns move 0.2 points a month. A situation takes two years to come in or fade. Output follows at 0.15 points a month at most, inside the 15% cap on bonuses from step 3 |
| No feedback | No condition reads growth or returns. Shares of GDP do move with returns, but by less than the gap between the begin and end limits |
| No stacking | The returns in force are saved values that move towards a table; nothing is added on load or on a decade change |
| Start | A 1980 campaign starts in the 1980s. What a country starts with is already in its GDP; only changes after that move it |
| Projects | 3% cheaper for each point of return, 3% dearer for each point lost. AI countries favour the branch |
| Content | A focus can set the country flag `cwic_export_drive_flag` to open export-led growth |

Embargoes and sanctions do not count as isolation: Japan carries 199 embargo entries in 1980. A decade does not change how fast plant wears out.

| Three-year run, with DLC | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (step 5 code, same day) | 5.2 (5.2) | 3.4 (3.4) |
| Net effect of returns on world GDP at the end, % | 0.01 | 0.01 |
| Situation changes after the start, all countries | 60 | 38 |
| Projects started / finished | 684 / 339 | 749 / 298 |
| Countries without cash at the end | 0 | 0 |

An unbroken game from 1980 to January 1991 grew 3.8% a year, was still at 3.8% in its last year and changed 101 situations. The 1990s replaced the 1980s once in January 1990, 0.2 points a month. Heavy industry kept its 8% of world output, finance went from 7.5% to 8.9% and farming from 9.7% to 7.3%. Portugal, Yugoslavia and Ghana went back into a situation they had left, each a year or more later. The step 5 code was not run that long, so whether it also stays near 3.8% is not known.

Checked in game: 1949 to 1950 fresh and after a reload in December 1949, with identical decade returns every month; a simulated change after the 1980 start, fresh and reloaded; accounts balance; all four starting baselines at 0 differences; the Outlook view, its tooltips and the 1950s news in a player game. The 12-month wait after a situation ends came after the reload and player games and is covered by the long runs. Not run: a change to the 1960s, 1970s or 1980s in a natural game.

## Step 7: farming and export crops

Live, in `IC_Farming_Effects.txt` and `IC_Farming_Triggers.txt`, with two events in `CWIC_Export_Crops.txt`. The fifth view of the Sectors page, Farming, shows both halves.

**Crops.** 379 states grow one of eight export crops: coffee, cocoa, sugar, tea, cotton, bananas, rubber or vegetable oils. The crop is part of the farm output the state already had, so starting GDP does not change.

| Rule | How |
|---|---|
| World price | Follows real prices of 1949 to 2000, where 1 is their average, a sixth of the way each month. Sources: the Jacks real commodity price series; World Bank for bananas, whose 1960 price is held before 1960 |
| Receipts | A crop counts 70% at its world price in the export pool, other farming 25%. The pool is fixed, so a price moves foreign money between countries and never creates it |
| GDP | No price enters output or GDP |
| Export duty | A quarter of the receipts above or below what the average price of about the last four years would bring, in domestic money. Zero at that price, never more than the cash at hand |
| Planting | One at a time, 24 months, in a state with a crop: ten more points of farming to the crop, ten points back to food, or plants that process a fifth of the crop. Processing adds a quarter to its value and halves the effect of a price |
| Food | Land moved from food to crops lowers food production, and back |
| Overplanting | When countries plant more of a crop than at the start, its price falls for all, to 40% at most |
| News | Told to a human country when its main crop, worth over 0.5% of GDP, is 25% below or a third above its recent average; once in two years |

**Farm policy.** One programme at a time, 36 months. Every payment installs its share; a new policy replaces the old ones.

| Policy | Effect when complete | Cost, of a year of farm output | Needs |
|---|---|---:|---|
| Land reform | farm output +3%, crops sold -10% | 9%, half after a land reform focus or date | none |
| Rural credit | farm output +1%, farm projects 25% cheaper | 6% | not a planned economy |
| Cooperatives | farm plant renewed twice as fast, farm output -2% | 6% | a planned or mixed economy |
| Estates | crops sold +20%, farm output +1%, food -5% | 3% | not a planned economy |

The output effects go through the returns of step 6: slow, and inside the 15% cap. A focus can set the country flag `cwic_land_reform_flag` for the half price. AI countries use the same money rules as for projects, except that a land reform that is due comes first.

| Three-year run, with DLC | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (before) | 5.2 (5.2) | 3.4 (3.4) |
| Farm programmes / plantings started | 128 / 59 | 162 / 67 |
| World crop receipts at the end, billion a year | 27 | 42 |
| Countries without cash or below zero reserves | 0 | 0 |

Checked in game: a cocoa price fall against a control run. By day 185 cocoa was 23% down, Ghana's GDP was the same to the last digit, its receipts were 22% lower and its export duty negative. Later the two runs drift apart politically, in countries without cocoa too. Also checked: a reload in December 1949, a host state that changed hands, all four starting baselines at 0 differences, and the Farming view, its buttons, tooltips and the slump event in player games as the USA and Ghana. The price boom event was not seen in game.

Not included: labour that leaves farming gives no industry by itself, and export crops do not come from livestock or fisheries, which are branches of their own since [step 9](#step-9-remaining-branches-and-world-report). Rubber and cotton earned here are separate from the resources of the trade screen.

## Step 8: ownership

Live, in `IC_Ownership_Effects.txt` and in the generated company files (`_tools/companies`). The sixth view of the Sectors page, Ownership, shows it.

Before this step the 67 companies earned nothing. Their profit unit, budgets and sector indices were read but never set, so nobody invested, and there were no companies at all at the 1980 start.

| Rule | How |
|---|---|
| Branches | Oil, mining, plantations, manufacturing, electronics. Each is a part of the nine sectors |
| Foreign share | 10, 8, 6, 3 or 3% of the branch per level of presence of a foreign company; at most 90, 90, 80, 60 and 60% |
| Profit sent home | Branch value x margin x part sent home (35, 21, 10, 6 and 9%), and a quarter of that in foreign money, the scale of private trade |
| Who pays | The host's reserves, once a month, at most a tenth of them unless others hold its currency. Light capital controls stop half of the profits, heavy ones all |
| Who receives | The company keeps a quarter until it holds 3 billion; the rest goes to the reserves of its home country (`home` in `companies.csv`). Companies also take money out of their home country for the first steps abroad |
| New investment | One level costs eight years of the profits it sends home, more where the risk is high, and is paid into the host's reserves |
| Nationalising | The share moves from the foreigners to the state, which receives its profits in the treasury. Output, sectors and GDP do not change. The decisions take one level of one company, the Ownership view and 22 focuses a whole branch or all five |
| Compensation | The player's choice. With it, the old profits are paid for 60 more months. Without it, nothing is paid, the home country is angry and companies stay away for five years. There is no cash for a seizure any more |
| AI | Communist governments that did not authorise concessions seize one branch at a time without paying. Others use the decisions and focuses, and pay |
| 1980 start | `seed_1980.csv`, 58 countries, by hand from general knowledge. Estimates, not sourced figures |
| Rentier checks | Raw materials as a share of GDP x 3.5, so that only economies like Kuwait's pass the crisis limits |

Not included: ownership per state, companies outside the list of 67, and dividends of foreign shares in branches without a listed company.

| Three-year run, with DLC | 1949 | 1980 |
|---|---:|---:|
| World growth, % a year (same measurement, one control run without step 8) | 5.3 (5.4) | 3.6 (3.5) |
| Sent abroad at the end, billion a year | 16 | 107 |
| New investment over three years, billion | 18 | 80 |
| Months in which money sent equals money received plus the change in company cash | 36 of 36 | 36 of 36 |
| Countries without cash or below zero reserves | 0 | 0 |

`trade_settlement.py ledger` now checks that balance every month. It still reports contracts of a fractional size as shipped in part, because the log writes their size without decimals.

Checked in game: seizures in Kuwait, Chile and Guatemala with GDP, all nine sectors and cash the same to the last digit on the day; compensation that ends; heavy capital controls; a tenth of the reserves as the limit; a reload in December 1949; all four starting baselines at 0 differences; the Ownership view, its buttons and tooltips and the Reserves row in a player game as Brazil. Not seen in game: the nationalisation decisions, most of the 22 focuses (Iran's fired by itself in 1951) and a home country that disappears.

**Timed flags need a value.** `set_country_flag = { flag = X days = N }` never sets the flag; it needs `value = 1`. All company cooldowns had this fault and work since this step. The other 179 uses in the mod (160 flags in 26 files) were fixed on 2026-12-28.

## Step 9: remaining branches and world report

Live, in `IC_Projects_Effects.txt` (`cwic_branch_table`), `IC_World_Report_Effects.txt` and the generated texts of `_tools/sector_branches/build_sector_branches.py`.

**Branches.** The 25 workbook sectors left over became twelve branches, so there are sixteen, on four pages of the plant and project views.

| Page | Branch: part of its sector |
|---|---|
| Heavy | Metallurgy 40%, machinery 30% (and 10% of manufacturing), chemicals 20% of heavy industry; raw materials 50% of extraction |
| Light | Electronics 15%, consumer goods 40%, vehicles and aircraft 20% of manufacturing; building materials 25% of construction |
| Land | Farming 30%, livestock 20%, fisheries 5% of agriculture; tourism 40% of its sector |
| Services | Commerce 20%, telecoms 10% of commercial services; finance 30%, engineering 15% of finance |

| Rule | How |
|---|---|
| Methods | One line of 7 to 12 workbook methods a branch. The rest of the 391 rows are parallel methods of the same age or dated after 2010, and would do the same thing |
| Four projects at once | For the player and the AI. Sixteen at a time would have quadrupled investment |
| Raw materials | Modernising only. The deposit sets the volume until Phase 5 |
| Fisheries | The host state needs a coast |
| Output | Goes to the sector of its branch (`cwic_pj_sec`), not to the old building groups |
| Exports | Chemicals, consumer goods, vehicles, livestock, fisheries and tourism now count. Raw materials keep a fixed price; the other services are not sold abroad |
| AI | Prefers large branches, favoured ones and those with old plant. It spends within 25% of the monthly surplus plus 0.8% of the cash above 6% of GDP (30% and 1% before), because there is more to buy |
| 1980 start | A few known strengths and weaknesses by hand: Japanese cars, German chemicals, British and Swiss banks, Soviet consumer goods and services |

**World report.** A new tab in Finance. Every January, and once at the start, the world tick stores eight figures for each country and ranks them: output, output per head, growth, industry, modern plant, private exports, reserves and living standards. The page reads that copy only.

| Rule | How |
|---|---|
| Page | Your figures, ranks and places won or lost, next to a country of your choice. Below it the list for one figure: world, continent or faction |
| Ranks | Always world ranks, also in a filtered list. Equal figures share one |
| Left out | Countries without a figure are not ranked as zero. Growth skips countries whose number of states changed, and ranks only economies above $10 billion |
| First period | Shorter than a year, so growth and exports are put on a yearly basis |
| News | The highest change of place among the twenty largest is on the page. Once a decade a news item names the five largest, the three richest and the best climber |
| Effect | None. No victory points, modifiers or AI use |

Not included: search by name, and the ranks of a chosen region other than your own continent.

| Runs with DLC (one each) | 1949 | 1980 |
|---|---:|---:|
| World growth over three years, % a year (control without step 9) | 5.3 (5.2) | 3.6 (3.6) |
| World growth over eleven years, % a year | 6.0 | 3.9 |
| Output added by all projects in eleven years, % of starting output | 0.8 | 0.3 |
| Projects started / finished in eleven years | 2153 / 1735 | 2699 / 2179 |
| Countries below zero reserves / without cash at the end | 0 / 1 (Central African Republic) | 0 / 0 |

**Balance question, settled 2026-12-29.** See [long-run growth](#long-run-growth).

Checked in game: ranks, places and yearly figures in every January of both runs; the decade news with the data of 1990; a save and reload in June 1950 (same ranks, output within 0.1% six months later); all four starting baselines at 0 differences; the World tab with its filters, comparison, scrolling and tooltips, the four branch pages, four projects at once, stopping one and a month of payments in a player game as Brazil. Not seen in game: the faction filter and a finished project of a new branch on a player's page.

## Long-run growth

Settled 2026-12-29. World growth from 1949 rose from 5.3% a year over three years to 6.0% over eleven, with 8.1% at the peak. `growth_sources.py` now splits every state's output into its factors each quarter and adds the changes up. The parts sum to world growth.

| Points of world growth, 1949 start | Mean before | Highest year before | Mean after |
|---|---:|---:|---:|
| Growth rules of step 3 | 1.67 | 1.73 | 1.71 |
| Schooling | 1.38 | 1.47 | 0.54 |
| Bonuses | 0.80 | 1.27 | 0.77 |
| Office parks | 0.60 | 1.01 | 0.58 |
| State development | 0.48 | 2.42 | 0.23 |
| Population | 0.47 | 0.50 | 0.47 |
| Infrastructure | 0.31 | 1.33 | 0.30 |
| Farms, factories, arms, projects, raw materials and the rest | 0.37 | | 0.34 |
| Total | 6.08 | 8.15 | 4.94 |

Territory adds nothing to the world figure: land that changes hands keeps its output. Occupied land counts half, at most 0.08 points in a year.

### Causes

| What | Cause |
|---|---|
| Schooling | It counted twice. Step 3 made it decide how fast a state grows, but the older formula still raised the level of all output with it, by 1.4% a year almost everywhere |
| 1952-54 peak | Every state starts with empty development progress and fills it at the same 2% a month, so the first levels arrived together after 50 months. A level raised a state's output by 29 to 68% within a few months. The same happened in 1983-84 from the 1980 start |
| USSR +14% and +12% | Development, 13 points. About 110 of its developing states gained their level in the same months |
| Colombia +38% and +19% | Development, 47 points: 25 states at once |
| USA +8% in 1953-54 | The highway bill adds one level of infrastructure to every state: 4 points. That is content and stays |
| Lebanon +208% | Not a growth fault. Raid-like damage had shut its two factories and its only office park, and output fell from 18 to 6 billion. In 1952 the park was repaired and a focus added two more. The damage source was not identified. Damage takes 0.1 to 0.4% of world output |
| China, Austria, North Vietnam | Land changing hands |

### Fix

Both changes are in `cwic_update_state_output`. The rule Disabled does not run it.

| Rule | How |
|---|---|
| State development | `cwic_dev` follows `state_development` by a tenth of a level a year. A new level still gives its building slots at once and its full output after ten years. A lost level counts at once |
| Schooling | Schooling gained since the start raises the level of output by 40% of what it did. Its effect on the speed of growth is unchanged. `cwic_Y_start` holds the start |

Growth rules, bonuses with their 15% cap, construction and taxes did not change.

### Result

Growth in % a year, eleven-year games, one run each. All with DLC except the 1949 run before the fix, whose years match the earlier run with DLC within 0.2 points.

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Whole run |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1949 before | 3.9 | 5.7 | 6.4 | 7.7 | 8.1 | 6.4 | 5.7 | 5.9 | 5.5 | 5.6 | 6.0 |
| 1949 after | 3.4 | 4.9 | 5.4 | 5.1 | 6.1 | 5.4 | 4.7 | 4.9 | 4.7 | 5.0 | 4.9 |
| 1980 before | 2.5 | 4.3 | 3.6 | 4.5 | 4.7 | 4.3 | 4.0 | 3.8 | 4.1 | 4.0 | 3.9 |
| 1980 after | 2.1 | 3.4 | 3.0 | 3.1 | 3.4 | 3.1 | 3.0 | 3.1 | 3.1 | 3.1 | 3.0 |

| Ten years, % a year | USA | USSR | Japan | West Germany | UK | France | India | Brazil | Colombia | South Korea |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1949 before | 4.5 | 7.1 | 7.5 | 6.3 | 6.5 | 5.7 | 4.5 | 5.0 | 8.8 | 7.4 |
| 1949 after | 3.7 | 5.4 | 6.4 | 6.0 | 5.7 | 4.6 | 3.6 | 4.1 | 6.9 | 6.5 |
| 1980 before | 3.4 | 5.6 | 4.2 | 3.1 | 3.7 | 4.0 | 4.5 | 4.0 | 3.2 | 4.4 |
| 1980 after | 2.6 | 3.7 | 3.4 | 2.5 | 2.8 | 3.1 | 3.6 | 3.2 | 2.6 | 3.4 |

These include land won and lost. The 1949 average sits near the upper end of its range (4.4 to 5.0) because a weaker schooling effect would push 1980 below 2.9.

| World at the end | 1949 before | 1949 after | 1980 before | 1980 after |
|---|---:|---:|---:|---:|
| Cash, % of GDP | 6.3 | 6.1 | 5.4 | 5.6 |
| Debt, % of GDP | 18.8 | 20.9 | 5.3 | 5.7 |
| Reserves, billion | 2329 | 2301 | 6726 | 6481 |
| Countries without cash / below zero reserves | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Checked: all four starting baselines at 0 differences; a save and reload in December 1949 with one state raised and one lowered a level (development the same to the last digit, output within 0.25% six months later); accounts of both long runs balance.

`trade_settlement.py ledger` stopped at the first resource-rights order whose size had changed, although that size follows the state's output. It now follows it too. It is clean from 1980. From 1949 it still reports contracts of a fractional size, as before, and hold differences of up to 0.012 D in months when such an order changes size; the run before the fix shows both.

## Education and growth tuning

Live since 2027-01-02; the last growth setting still needs its long games. Takes in the education change of `development-branch` (`edf6aa88390d`) with slower paces, gives the 1980 start the education of 1980, and tunes growth with both.

| Rule | Value |
|---|---|
| Education index `HDI_EDU` | 30% literacy, 30% primary, 25% secondary, 15% college |
| Yearly growth | Secondary 0.05 and college 0.015 times the national gain rate (`edf6aa88390d` has 0.08 for both). A level keeps 30% of its pace however low the level below it is. None can exceed the one below |
| Result | USA college 22% in 1990 and 30% in 2010. With 0.08 the world would have gone from 1.3% to 23% in eleven years |
| Rules that read national HDI | Taxes, credit, starting money, consumer goods, foreign companies and AI goods strategy use `cwic_hdi_rule` = (HDI + 0.02) / 1.16, HDI on the scale they were set for |
| State development | Needs HDI 0.32, 0.57, 0.79 and 0.89 (0.30, 0.50, 0.70 and 0.80 before), which about the same states reach |
| Religion | Costs and mission strength follow the HDI shown, so they moved with it |

**Education in 1980.** State history holds the levels of 1949, and the 1980 start used them unchanged. `cwic_seed_education_1980` now raises every country to its level of 1980 before the economy is set up, keeping the differences between its states. The figures are in `reference_education_1980.csv` (literacy from Our World in Data, schooling from Barro and Lee); change them there and run `sim/gen_education_1980.py`. Countries without data use a neighbour; the literacy of the USSR and North Korea and the schooling of Nigeria are estimates. World literacy at the start went from 50 to 68%. GDP of countries with a target of their own stays within about 1%; 67 without one moved, Angola by -28%. 113 countries start with a better credit rating. `state_baseline_1980.csv` was saved again.

**Growth.** With real schooling the USA has little left to gain from it, and grew 1.6% a year from 1980. So new methods count more and catching up less.

| Growth, % a year | 1949, ten years | 1980, eleven years | USA from 1980 |
|---|---:|---:|---:|
| Target | 4.4 to 5.0 | 2.9 to 3.5 | |
| Education change, new methods 0.4 until 1973 and 0.26 after, pace 1.7 | 4.86 | 3.33 | 1.6 |
| Now: new methods 0.5, pace 1.5 and 1.25 | about 4.85 expected | about 3.3 expected | about 2.0 expected |

No country had negative cash at a sample in the two measured games. **Not run yet:** both eleven-year games with the settings of the last row.
