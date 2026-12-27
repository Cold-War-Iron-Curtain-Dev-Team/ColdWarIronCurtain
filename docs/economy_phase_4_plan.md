# Phase 4 plan: sectors, state output, modernisation

**Proposed 2026-12-27, not approved. No gameplay has changed.** [Spec §5](economy_industrial_capacity_spec.md#5-state-output-sectors-and-development) stays authoritative. The workbook compared here is the [first draft](economy_sector_modernization_draft.xlsx); no newer revision or playtest notes were supplied. Repeat the comparison when one arrives.

## Decisions needed

| | Question | Recommendation |
|---|---|---|
| D1 | How many sectors does each state keep books for? | Nine: agriculture, extraction, heavy industry, manufacturing, construction, commercial services, finance, tourism, and public and household services. These are the eight of spec §6.1 plus a home for government, housing and informal work. The workbook's 29 become branches inside them. The engine could carry 29; the start data and the player's screen could not. |
| D2 | Is modernisation bought per state or per country? | Per country and branch, each project placed in a host state that must keep the industry. Losing the state loses the plant. |
| D3 | How much of the workbook goes in first? | Four branches: Ferrous Metallurgy, Machinery, Electronics and General Agriculture (70 of 391 rows). Add the rest once the rules work. |
| D4 | Do countries buy the 160 rows dated 1949 or earlier? | Seed them from each country's level at the start. Only countries that lack them buy them, cheaply. |
| D5 | Who gets the output of an occupied state? | The owner loses it; the occupier gets half until it owns the state. |
| D6 | About 360 content bonuses (for example `productivity_factor`) appear on the Finance tab but do nothing. Make them work? | Yes, in step 3, with a cap of 15% per sector. Otherwise the text has to go. |
| D7 | What replaces the automatic yearly growth? | Investment, skills and modernisation, tuned to the same world growth as [now](economy_rework_handoff.md#balancing-2026-12-26): 4.7% a year from 1949, 3.1% from 1980. |

Steps 1 and 2 need only D1 and D5.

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
| Decade change | Modifier swapped once in every country in January 1950, also after reload. Adding the same modifier twice does not stack. Not tested: 1980 to 1990. | Eras are safe |
| Reload | Carried values identical in every state | |
| Speed, all states once | Current formula 28 ms; carrying 6, 12 or 29 sectors 7, 12 or 33 ms | Speed does not limit the sector count |

## Steps

Every step works for the AI when it goes in and leaves Disabled alone. Each one ends with: the checks listed in the handoff, `state_baseline.py check` on Disabled at both starts, a fresh game and a reload at both starts, and a three-year run when growth or money changes.

| | What you will see | Done when |
|---|---|---|
| **1. Books** | A Sectors page in Finance with nine sectors that add up to 100% of GDP, by country and state. GDP, taxes and trade stay the same. | Every state's output equals the baseline at both starts; taxes, exports and company profits still read the old six |
| **2. Output belongs to the state** | Conquest, occupation and bombing have the right effect. Output changes gradually instead of jumping. Mines and wells no longer grow by themselves. Taxes and exports read the new sectors. | Start GDP matches the baseline; a moved state keeps its output; an occupied one is counted once; a fixed well stays fixed; a repaired factory recovers |
| **3. Growth has causes** | Education, infrastructure, investment and content bonuses raise a sector's potential. The automatic yearly growth goes. | World growth near the present figures; a USA, Korea, India and Kuwait comparison; every bonus shown has an effect |
| **4. Modernity** | Each branch shows how modern its plant is. A new decade moves the frontier: old plants still produce but sell less. | Both starts give believable levels; a frontier change alone never lowers physical output |
| **5. First projects** | Four branches with projects: cost, time, host state, and a choice between expanding and modernising. Pay yourself, or use a licence, machinery or technical help from Phase 3. | Paid once; stops cleanly for lack of money, a lost state or a broken contract; the AI invests without going broke |
| **6. Decades and situations** | A world event each decade, and national situations such as resource dependence or export-led growth | No flicker between situations; no stacking after reload |
| **7. Farming and export crops** | Land reform and mechanisation routes. Cocoa, coffee, sugar and similar crops earn foreign money. | A cocoa price fall hits receipts once and does not also cut GDP |
| **8. Ownership** | Foreign shares per branch. Profits leave through the foreign exchange account. Nationalising changes who is paid, not what is produced. | Money leaving hosts equals money reaching companies; GDP unchanged on the day of a seizure |
| **9. Remaining branches and world report** | The rest of the workbook and yearly rankings | Long runs from both starts |

Factories, slots and extraction buildings do not change until Phase 5. Steel, coal and power stay as they are.

**Main risk: step 3.** It replaces the source of nearly all growth, and taxes, loans and prices follow GDP. It gets its own calibration and can be reverted alone.

**Step 1 depends on a judgement.** The 56% (1949) and 67% (1980) of output that is plain workforce must be divided among nine sectors. Proposed: by development and education, from subsistence farming at the bottom to services at the top, checked against published sector shares for the 11 audited countries.
