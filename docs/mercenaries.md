# Private Military Affairs

The feature is played from the **Decisions** screen, in both the 1949 and the 1980 start. There is no desk window any more: a decision opens a paper from your own ministry or from the company's office, the paper offers up to five answers, and one read-only window, the **company register**, shows the files. What has been seen in the game and what has not is recorded in the [roadmap](../_tools/mercenaries/ROADMAP.md). Contributors can find the [source map and test commands](../_tools/mercenaries/README.md) alongside the development tools.

You play a country. As an employer you buy a service; as a sponsor you own a company that sells one. A government can do both in the same campaign. A company has its own account, payroll, staff and stores. Its sponsor pays to found it, can subsidize it and carries the political risk if a client relationship becomes public.

| Game rule | What is available |
|---|---|
| Open International Market (default) | Countries found companies of their own, hire firms and answer each other's tenders |
| Historical Contractors Only | Only firms of the historical record can be hired. No country founds a company except through its own content, such as the Kahle Brigade. An early start can have few firms on the list. |
| Disabled | No contracts and no companies. Formations already in a country's history remain. |

## The four categories

| Category | Who sees it | What it holds |
|---|---|---|
| **Private Military Affairs** | Every eligible country | The twelve orders (**Hire ...**), offering a tender by name, withdrawing it, ending or renewing a contract, placing orders through agents, the charter |
| The firm's own name, such as **Transocean Air Lines** | Sponsors | Tenders to answer, recalls, subsidy, dividend, the staff's claims, the security review, the recruiting and promotion boards, postings, the company's form, director and site, the register |
| The firm and its town, such as **Transocean in Albany** | Sponsors | The twelve works, the squads, the training ground |
| **Transocean: Supply and Engineering**, or **... Stores and Workshops** outside the United States | Sponsors | The eleven lots of equipment, repairs, rifles from army stocks, the five programmes and six prototypes, the design board |

Each category has a header with the figures that matter there, in sentences: cash in hand and wages, contracts in hand, the building crews, squads and staff against the establishment, what is on the engineers' bench. Every line that costs money shows its price at the right: green for the treasury's money, yellow for the firm's own. A line is listed only when it can be ordered; what stays in the list greyed is short of money (or, for the rifles, of rifles). A decision just taken stays in the list, hatched, until the next day.

## Buying a service

1. Take one of the **Hire** decisions. For foreign combat service and emergency defense a first paper asks which grade of formation you want.
2. The order paper names who could do the work: your own company if you have one, the firms on the list for that date and kind of work, or an open tender. Choose one. Money for the fee is set aside at once.
3. An open tender waits thirty days for a sponsor. **Offer the Tender to the ... Firm** puts it before one country's company by name. **Withdraw the Tender** releases the money.
4. **End the Contract Early** closes a running contract on notice; instalments already paid stay with the contractor. **Keep the Formation Another Term** appears in the last thirty days of a field formation's term.
5. **Place Orders Through Agents** makes every later order discreet at $3M more; **Place Orders in Our Own Name** ends it.

A government can hire without owning a company. A named firm must be free, inside its years and willing to take that kind of work; see the [firm table](#independent-firms-and-campaign-hooks).

## Founding a company

**Charter a Firm of Our Own** costs 25 political power and $25M and opens the founding paper, which asks for one of five legal forms. The company starts with $20M, six staff, two squads and an office in the capital. The form decides its first director and what it is good at.

Where the record has a real company for the country and the date, yours takes that name and that firm leaves your hire list: Transocean Air Lines, Dynalectron, Vinnell or MPRI for the United States (Civil Air Transport or Air America for a company chartered as an intelligence front), Airwork, WatchGuard, KMS or Defence Systems Limited for Britain, Aigle Azur or COFRAS for France, Safair or Executive Outcomes for South Africa, Levdan for Israel. Every other country gets a plain official title.

## Running the company

The staff proposes and you choose. You no longer pick one officer, one squad and one vehicle by hand, lock a member of staff to a post or name a squad's leader.

- **Answer the ... Tender**, with the client's adjective, appears a day after a client's tender reaches the board. The staff put up three teams with their cost and risk; choose one or decline. **Recall the Squad in ... Service** brings a team home early.
- **Convene the Recruiting Board** (**Hiring Board** in the United States) sits once in thirty days and has three candidates with their age, country, record and trade. A hire costs $2M. A candidate marked for examination does no work for two months.
- **Convene the Promotion Board** lists up to four staff who have completed a tour since their last promotion. A promotion costs $2M.
- **Buy Back ...** returns a missing or captured member of staff for $4M; he is fit for duty two months later. **Retire ...** makes room when the establishment is full.
- **Give the Squads First Call on Staff** and its three fellows (the workshops, the office, where they fit best) are standing orders on postings. Only the next in turn is offered.
- **Vote a Subsidy** moves $10M from the treasury to the company. **Take a Dividend** moves $5M the other way, needs a balance of $10M and costs six loyalty. **Settle the Staff's Back Claims** costs the company $3M and returns ten loyalty. **Order a Security Review** lowers exposure.
- **Change the Form of ...** (**Reorganize ...** in the United States) costs $8M and ten loyalty and can be done once in twelve months. **Replace ...**, with the director's name, costs $3M; three retired officers are named, each favoring one department. **Move ... out of ...** costs $5M after a survey of four sites; for thirty days the company can build nothing, buy nothing and sign no contract.
- **Read the Register** shows six pages: staff, squads, stores, compound, reports of closed contracts and the memorial. The same window opens from the header and from the Black Operations tab.

### The compound

Twelve buildings of five levels each, built a level at a time for $3M times the level; the text names what a level gives. The airstrip needs helicopters among the country's own technologies, and the laboratory a company of class 5. One crew builds at a time, and a second from level 3 of the operations room; while no crew is free, no building is listed. The sponsor must own and control the headquarters state: occupation suspends works and new contracts, and an evacuation paper can move the compound to the capital on credit.

A squad decision (infantry; armour, scouts and air; advisers and services) brings a proposal from Operations: a further squad for $5M while the establishment allows one, otherwise a change of trade for an existing squad for $3M. An armoured detachment needs the motor pool and an aviation detachment the airstrip. **Send Squad ... to the Range** costs $2M and gives the least experienced squad a fortnight on the range, at the price of some fatigue.

### Stores and workshops

Eleven lots can be bought, from small arms to aircraft. Armoured cars, carriers and tanks need the motor pool, and aircraft need the airstrip; weapons, trucks, light vehicles and radios need neither. Ordinary arms are pooled; vehicle lots have callsigns, service records, repairs and write-offs. **Repair the Damaged ...** returns a lot to issue. **Draw a Hundred Rifles from the Army** turns 100 units of `infantry_equipment_1` from the national stockpile into one lot of small arms.

One programme is worked on at a time. Five standard programmes improve the company directly. Six prototypes are offered to a company of class 5 with a development lab, ten engineering points and the relevant technology. A prototype must then be proved on one kind of contract: the armored car on a convoy escort, the field hospital on an evacuation, the support truck on a relief contract, the radio suite on a reconnaissance, the tropical kit on a counterinsurgency contract and the scout car on a recovery. A failed trial means rework, a partial success leaves the trial open, and a success brings the report of the field test and the **Design Board** decisions:

| Course | Result |
|---|---|
| Keep the pattern | The company keeps the benefit named in the programme |
| License it to the State | One national 25% research bonus; the company no longer uses the design |
| Sell the rights | $50M to the company; the company no longer uses the design |

No course grants national technology or bypasses the national special-project system.

### A first assignment without a foreign bidder

With the open market rule, charter a company, then take **Hire Instructors for an Army Course** and give the order to your own company in the order paper. The staff put up three teams; choose one. The standard public job lasts 60 days. The client reserves $8M at the order, pays $2M from that reserve at mobilization and holds $6M. A success pays the remaining $6M. A partial success pays $3M and refunds $3M. A recall returns the full unearned $6M. Company expenses are separate. These figures assume no procurement discount. Work for your own government earns experience but does not advance foreign wins or standing.

### When a decision is greyed or missing

| Symptom | What to check |
|---|---|
| No charter decision | The game rule, and whether a company already exists or lies dormant (**Reopen ...**). Capitulation, an embargo or a country restriction can also block founding. |
| Charter greyed | 25 political power and more than $25M in the treasury. With the economy off, allow 50 political power in total. |
| No **Hire** decisions | An employer has one order at a time. Withdraw the tender or end the contract first. Release a regional brief to choose a different job. |
| A firm is missing from the order paper | The date, the kind of work and whether another employer has the firm under contract. Covert work requires a sponsor. |
| No tender to answer | A tender appears a day after it is posted. Check the sponsor's free contract slots, the headquarters, loyalty of at least 20, a squad at 60% strength with fatigue below 70%, a free lead officer, equipment and company funds. Opposing employers cannot share a sponsor. |
| **Hire a Formation for the Front** or **Hire a Reserve for a Threatened Sector** is missing | They need an employer at war with a controlled capital and room under the division limits. A sponsored company needs class 3. |
| Buildings, squads, purchases and programmes are gone from the list | The headquarters is moving (thirty days) or its state is occupied. Buildings alone: every crew is at work. Programmes alone: one is on the bench, or no engineer is in the yard. |
| A programme stalls | The lab, funding, the prerequisite technology and engineers still at headquarters. A deployed engineer stops contributing. A prototype that needs testing waits for its kind of contract. |

### Accounts and risk

Company balances and offers use millions. National cash uses billions. Founding, contracts, renewals and subsidies are optional spending: the treasury must hold more than the price, nothing is borrowed, and an order that cannot be paid changes nothing. Refunds and dividends return through `cwic_change_money`. With the economy disabled, national transfers use one political power per million. Monthly arrears, resignations and exposure are distinct. At less than 40 loyalty the sponsor gets a warning. Below 20 after the grace period, available veterans may leave and register a rival. The registry admits up to 48 such rivals.

The client holds one pending or active order. Each sponsor has one to four concurrent slots. An open offer expires after 30 days. A quarter of the quoted fee, rounded to whole millions, is due at mobilization. Field tours pay additional installments at 120 and 60 days remaining. Completion transfers all remaining money, partial success pays half of the outstanding amount, failure and recall return the unearned balance. Renewal prepays a new term and settles the previous one. Closing is idempotent.

After a tour, read the report in the register. Wounded staff recover over time. A specialist in the field stops contributing at headquarters. A contract formation is a separate locked client template. Its supply and reinforcement use normal engine behavior. The reported battalion count uses the company's dedicated subunit type. Individual injury, equipment damage and squad-strength changes are estimates. Company promotion to a higher class needs standing, foreign successes, combat staff and $10M on hand.

Discreet orders pay $3M more and require 20 standing. Covert assignments require 30 standing, Black Operations services and a 40% sponsor network in the client. Network access is read through the existing espionage API. A public assignment remains possible without espionage. An international volunteer charter checks ideology or alliance. Class 3 is required to supply a field formation.

## Content author API

Use country scope. Inputs are temporary variables set immediately before the call. Roster, fleet, squad and report offsets start at zero. Catalog IDs start at one. Never remove a row from the personnel or equipment history. Never change a client's selected job, fee, grade or escrow once posted.

| Interface | Scope and inputs |
|---|---|
| `cwic_merc_setup` | Initialize a country once. It does not purchase a charter. |
| `cwic_merc_establish_company` | Sponsor. Uses the selected founding papers or defaults and charges the normal cost if eligible. |
| `cwic_merc_unlock_company` | Set `cm_unlock` to a firm's number from the [firm table](#independent-firms-and-campaign-hooks). This explicitly overrides the availability date. Client restrictions still apply. |
| `cwic_merc_add_specialist` | Sponsor. Set `cm_expert` to 1–6 for combat, engineering, intelligence, medicine, logistics or administration. The recruiting board separately enforces payment and the candidates' origins. |
| `cwic_merc_add_experience` | Set `cm_delta` to the signed amount. Applies to the selected squad. |
| `cwic_merc_change_loyalty`, `cwic_merc_change_reputation` | Set `cm_delta` to the signed point change. Values are clamped to 0–100. |
| `cwic_merc_change_funds` | Set `cm_delta` in millions. A company award does not implicitly deduct from a government. |
| `cwic_merc_add_equipment` | Set `cm_type` to 1–11 and `cm_delta` to a positive integer quantity. This is an award. Charge a separate source before making a transfer. |
| `cwic_merc_offer_contract` | Client. Set `cm_order` to 1–12 and `cm_package` to 1–4. Omit both to use the current selection. National funds are reserved on success. |
| `cwic_merc_start_contract` | Sponsor. Sign the current board selection with the team in the working variables (the decisions fill them from the package the player chose). The preview must have been populated by `cwic_merc_read_offer`. |
| `cwic_merc_end_contract` | Client. Cancel its pending or active order. Returns reserved assets and unearned funds. |
| `cwic_merc_has_company`, `cwic_merc_has_active_contract` | Country checks. The latter includes either side of an active contract. |
| `cwic_merc_company_available`, `cwic_merc_can_afford_contract` | Client checks for the selected independent firm and current quote. |

Example focus reward for a workshop specialist and an armored car

```text
if = {
    limit = { cwic_merc_has_company = yes }
    set_temp_variable = { cm_expert = 2 }
    cwic_merc_add_specialist = yes
    set_temp_variable = { cm_type = 5 }
    set_temp_variable = { cm_delta = 1 }
    cwic_merc_add_equipment = yes
}
```

Example decision or event option posting a funded evacuation request

```text
set_temp_variable = { cm_order = 5 }
set_temp_variable = { cm_package = 1 }
cwic_merc_offer_contract = yes
```

### Contract reference

These are base prices in millions from [the catalog](../_tools/mercenaries/catalogue.py). A field job adds $6M times the package ID. Packages 1–4 are militia, light, mobile and professional. Discreet service adds $3M except on covert orders. Procurement contacts reduce the quote by $1M while active.

| Order | Assignment | Days | Base fee | Preferred squad |
|---|---|---:|---:|---|
| 1 | Military training | 60 | $8M | Military advisers |
| 2 | Infrastructure security | 45 | $7M | Light infantry |
| 3 | Convoy protection | 45 | $8M | Mobile infantry |
| 4 | Equipment recovery | 30 | $9M | Engineering |
| 5 | Personnel evacuation | 21 | $8M | Medical |
| 6 | Reconnaissance | 14 | $6M | Reconnaissance |
| 7 | Military advisers | 90 | $14M | Military advisers |
| 8 | Counterinsurgency | 60 | $15M | Professional infantry |
| 9 | Humanitarian logistics | 28 | $6M | Medical |
| 10 | Foreign combat service | 180 | $36M | Professional infantry |
| 11 | Emergency defense | 90 | $24M | Armored detachment |
| 12 | Covert sponsorship | 42 | $20M | Special operations |

### Independent firms and campaign hooks

Every firm is one of the historical record, with its sources in [the catalog](../_tools/mercenaries/catalogue.py). The years below are gameplay conditions. Availability also depends on game rules, existing commitments and the kind of work: the last column gives the order IDs from the table above that a firm accepts. No firm is limited to a bloc. A country's own company can carry one of these names (see [Founding a company](#founding-a-company)); that firm is then off that country's list. A scripted unlock overrides the opening condition. The client and assignment restrictions still apply.

| ID | Firm | Home | On the list | Orders taken |
|---:|---|---|---|---|
| 1 | Civil Air Transport | USA | To 1959 | 5, 6, 9 |
| 2 | Airwork Limited, later Airwork Services Limited | ENG | To 1993 | 1, 4, 7, 8 |
| 3 | Transocean Air Lines | USA | To 1960 | 1, 5, 9 |
| 4 | Les Affreux | none | From 1960 while Katanga exists, has seceded and has yet to reintegrate | 1, 5, 7, 8, 10, 11; KAG only |
| 5 | 5 Commando | none | From 1964 during war between DOC and COG | 4, 5, 8, 10, 11; DOC only |
| 6 | WatchGuard International | ENG | 1967–1972 | 1, 2, 7 |
| 7 | Vinnell Corporation | USA | From 1975 | 1, 2, 7 |
| 8 | Executive Outcomes | SAF | 1989–1998 | 1, 2, 4, 8, 10, 11 |
| 9 | Aigle Azur | FRA | To 1955 | 5, 9 |
| 10 | California Eastern Airways, later Dynalectron Corporation, later DynCorp | USA | Throughout | 4, 9 |
| 11 | Flying Tiger Line | USA | To 1989 | 5, 9 |
| 12 | Southern Air Transport | USA | To 1998 | 5, 9 |
| 13 | Air America | USA | 1959–1976 | 5, 6, 9 |
| 14 | Intermountain Aviation | USA | 1961–1975 | 5, 6 |
| 15 | COFRAS | FRA | From 1972 | 1, 7 |
| 16 | KMS Limited | ENG | 1975–1988 | 1, 2, 7, 8 |
| 17 | Control Risks | ENG | From 1975 | 5, 6 |
| 18 | Safair Freighters | SAF | From 1970 | 9 |
| 19 | Defence Systems Limited | ENG | From 1981 | 2, 3, 5 |
| 20 | Gurkha Security Guards | ENG | From 1990 | 1, 2 |
| 21 | MPRI | USA | From 1987 | 1, 7 |
| 22 | Sandline International | ENG | From 1996 | 1, 4, 8, 10 |
| 23 | Saladin Security | ENG | From 1978 | 1, 2 |
| 24 | Levdan | ISR | From 1993 | 1, 2, 7 |
| 25 | Spearhead Limited | ISR | 1988–1989 | 1 |
| 26 | SECRETS | FRA | From 1988 | 2, 7 |
| 27 | Security Advisory Services | ENG | 1975–1976 | 10 |
| 28+ | Breakaway companies | | Created through a split under the open market rule | Standard eligibility |

The monthly regional check offers a brief to an idle employer. Each offer starts a 180-day wait before another brief. Success advances one stage. The following numbers are order IDs from the table above. The table is `CAMPAIGNS` in [the catalog](../_tools/mercenaries/catalogue.py); the script is generated from it.

| Employer | Starting condition | Assignments | Follow-up event |
|---|---|---|---|
| MAL | Malayan Emergency contest active | 3 → 6 → 5 | `cwic_merc.13` |
| KAG | Katanga seceded and still separate | 7 in February or March 1961; 10 in February 1962, at war (Bataillon Leopard under Jean Schramme) | None: asked by scenes `cwic_merc.41` and `cwic_merc.45` |
| DOC | From 1964, at war with COG | 10 → 5 → 4 | `cwic_merc.15` |
| SAU | From 1975, including the 1980 start | 1 → 1 → 1 | `cwic_merc.16` |

The player's briefing is `cwic_merc.11`. The third success also triggers `cwic_merc.12`. Katanga has neither: its story is told in scenes, long-form events of two pages (`cwic_merc.40` to `cwic_merc.47`, the second page at the number plus 100).

| Scene | Read by KAG | What the answers decide |
|---|---|---|
| 41 A Stop at Teheran | February or March 1961 | Engage the first volunteers (order 7), or keep to the Belgian officers |
| 42 The Colonel from Nice | 1 March 1961 | Roger Trinquier or Roger Faulques as a general (`cm_kat_trinquier`, `cm_kat_faulques`) |
| 40 The Green Ledger | June to August 1961 | The list of foreign officers sent or denied (`cm_ledger_sent`, `cm_ledger_denied`) |
| 43 Before Breakfast | 28 August 1961 | Every officer home (`cm_kat_bowed`), or the French gone to ground (`cm_kat_hid`) |
| 44 Major Irlandais | 17 September 1961, after `cm_kat_hid` | The Irish company held or let go (`cm_jadot_held`, `cm_jadot_freed`) |
| 45 The Eighty-Nine | February 1962, at war | The volunteers back in civilian clothes (order 10, Bataillon Leopard), or gone |
| 46 Whether I Am Here or Not | 28 November 1962, historical game at war | The charges lifted, or the dams blown: state 1430 loses half its resources (global flag `cm_kolwezi_blown`) |
| 47 The Train for Dilolo | A day after 46 | The men kept in Angola (`cm_kat_angola`: 2,000 men and army experience for DOC once `DOC_PM_Tshombe` is done) or paid off (`cm_kat_paid`); both end the foreign officers' service |

The game's own script ends Katanga at the first monthly check of December 1962, so the last two scenes are read in the days before it. Malaya uses the existing emergency momentum effect. East Germany has a separate route through `create_GDR_communist_mercenary_group` and the **Authorize the Kahle Brigade** decision. Its civilian solidarity event remains separate.

## Maintenance and acceptance

The game reads the checked-in mod files. See the [maintainer guide](../_tools/mercenaries/README.md) for regeneration, code-only checks, full asset checks and offline preview instructions. Record results against the [roadmap](../_tools/mercenaries/ROADMAP.md) so the next contributor can tell which scenarios still need an engine test.

### Native acceptance still required

Use a separately authorized isolated profile and disposable saves. Preserve the normal playset, settings and saves. Confirm the loaded mod path and bookmark before testing. Record the tested revision, dates, options, relevant log lines, screenshots and before/after treasury, roster, battalion and inventory counts.

1. Launch 1949 with a sponsor and a minor employer. Open the four decision categories and the register's six pages at 1366×768 and 1920×1080. Check the eligibility tooltips, the papers with five options (on the longest the fifth lies below a window 900 high) and the register after accepting the first order.
2. Repeat with historical only, disabled, economy off and espionage off. Confirm no duplicate startup funding on an older save. Save and reload during construction, screening, an open tender, simultaneous contracts, wound recovery and a prototype field trial.
3. For each field grade, check deployment at the client capital, template lock, engine reinforcement costs, destruction, renewal, peace, civil war, annexation, and sponsor withdrawal. Verify legacy Simba, Malayan and Dominican units survive. Watch for manpower or stockpile gains from removal. Inspect the Indochina cap.
4. Exercise each regional sequence and its early termination. Confirm 1980 availability without retroactive Katanga offers. Occupy and recapture a headquarters, run down payroll, resolve a split, return a vehicle and compare all ledger entries.
5. Run a long observer comparison with the system enabled and disabled. Record AI sponsor count, postings, insolvency, active slots, save size and timing. In multiplayer submit simultaneous bids and verify exactly one winner, one charge and identical host/client records after reload.
