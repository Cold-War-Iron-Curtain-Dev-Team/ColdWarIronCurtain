# Venture capital, 1949–2004

[Venture IPOs and stock trading](../stock_market/VENTURE_IPOS.md) covers the issuer calendar, quarterly exchange conditions, delayed cash exits, links from the Record and simulation results. Use fresh campaigns to test the joint lifecycle. The standalone vehicle comparisons below use the old neutral window as a baseline.

Open **Finance → Venture** in either Workbench style. The **Venture Capital** decision opens the same terminal from the ledger. Both entry points share a portfolio.

## The government as sponsor (ten hosts so far)

Since 2026-12-18 a government does not buy shares in companies. It sponsors **vehicles**, funds whose managers pick the companies. This follows the record that batch k collected: governments licensed and lent, co-invested as a minority partner, guaranteed losses or set up a state body. Those that picked companies themselves did worse than those behind a private lead. [vehicles.json](data/vehicles.json) holds the vehicles, with sources. [build_vehicles.py](build_vehicles.py) compiles them. The hand-written steps live in `common/scripted_effects/CWIC_Venture_Capital_Vehicles.txt`. [vehicle_reference.py](vehicle_reference.py) is its twin in exact fixed point, and [test_vehicles.py](test_vehicles.py) compares the two.

| Vehicle | Host | Kind | From | The state's money |
| --- | --- | --- | --- | --- |
| Small business investment companies | USA | licensed | the lending law (Sponsor's Ledger) | what the law lends each year |
| National Enterprise Board | UK | state body | 12 November 1975, to 19 July 1979 | £50 million a year (design: no series of its spending was found), at the year's average rate |
| UK High Technology Fund | UK | partner | 10 November 1999 | a 15.86 per cent share |
| Deutsche Wagnisfinanzierungsgesellschaft | West Germany | guarantee | 9 June 1975, to 31 December 1984 | none; the state pays 75 per cent of each loss (sourced as "up to 75") |
| Inbal-guaranteed funds | Israel | guarantee | 1 January 1992 | none; the state pays 70 per cent of each loss (derived). Its private money is design: 10 million dollars a year for three years |
| Yozma | Israel | partner | 1 January 1993 | one commitment of 100 million dollars for a 40 per cent share; the managers may buy the state out after five years |
| Korea Technology Development Corporation | South Korea | partner | 1 May 1981 | a 30 per cent share; 2.6 to 3.1 million dollars a year, 1982 to 1985 |
| Small Business Investment Companies (Tokyo, Nagoya, Osaka) | Japan | partner | 15 November 1963 | one commitment of 1.66 million dollars for a 10 per cent share (the law's ceiling for three companies) |
| Federal Business Development Bank | Canada | state body | 2 October 1975 | its venture investments by fiscal year, 1976 to 2003, at the year's average rate: 1.6 to 81.4 million dollars a year. Eight years are carried from a neighbour (design) |
| Fonds public pour le capital-risque | France | partner | 1998 (the day was not found) | one commitment of 101.7 million dollars (600 million francs) for a 9.7 per cent share (derived) |
| Development Fund venture programmes | Taiwan | partner | 17 September 1985 | a 19.5 per cent share (derived). What the Fund put into each venture company it still held at the end of 2006, by year of entry: 1.4 to 74.6 million dollars a year, at the year's average rate |
| BNDE share companies (Fibase, Embramec and Ibrasa; BNDESPAR from 1982) | Brazil | state body | 1974 (the year only) | what the three paid out from 1974 to 1981, at the Central Bank's yearly rate: 197 to 447 million dollars a year, the first three years in one sum. For 1982 to 1985, 126.55 million a year (BNDESPAR's new investments in four equal parts: design). None after 1985: no figure was found |

- **Money.** The Treasury pays the yearly sum at the January settlement. Exits flow back into the vehicle. The state's share of what comes back returns to the Treasury. Private managers take a 2 per cent fee and a 20 per cent carry (sourced). A state body takes a 1 per cent fee (design).
- **Settlement.** The year Y is settled in January Y+1, and only a whole year after the set-up is paid. A vehicle set up on 1 January 1993 gets its first money in January 1995.
- **A vehicle calls only what it lacks** (design, 2026-12-23). The year's sum is the most a settlement calls. The money a vehicle still holds uninvested counts against a ceiling: the year's sum with its private match, or 50 million dollars where that is more (`design.call.floor_usd_m`; the floor lets a small vehicle save for a dear company). A vehicle that holds the ceiling calls nothing, and one that holds part of it calls the same part less. The private match and a guarantee's private money shrink with it. Without this rule the Canadian bank drew 664 million dollars and left 352 idle.
- **One commitment.** A vehicle has either yearly sums (`yearly_usd_m`) or one `commitment`. A commitment is called in four equal yearly parts (`design.commitment.years`, design), at the settlements of the first four whole years in force, so a vehicle set up later than the record still gets its money. Each part is a ceiling like any year's sum. A part the Treasury cannot pay, or the vehicle does not need, is not called later.
- **Guarantee.** The Treasury puts no money in. The vehicle draws private money each year. When a holding closes at a loss, the Treasury pays its guaranteed share of the loss, also while the vehicle is winding down. A claim the Treasury cannot pay is lost to the vehicle.
- **The managers' option.** A partner vehicle may carry a `buyout` in years. At the settlement where that many years have passed since the set-up, the managers buy the state's share for what the state paid in and has not had back, with 5 per cent interest a year (design; the source says 5 to 7). After that the state gets nothing more from the vehicle and pays nothing more.
- **Winding down.** A vehicle that is wound down makes no new picks and gets no more money. The state's share of its unspent cash returns to the Treasury on the day. Its holdings run off.
- **Picking.** Each quarter a vehicle's managers make up to two picks from the open board, inside its mandate. They rank offers by home and the visible signal, never the hidden quality, and pick only above their bar. Private managers count home 1 and signal 1, above 2. A board the government appoints counts home 3 and signal 0.5, above 1, so it takes weak home companies that private managers pass over (design).
- **Mandate.** Set on the Funds page, at most once a year. It covers the stage (any, first rounds or second rounds), up to two sectors, and home only or abroad allowed.
- **Questions.** A human player is asked about a vehicle's stake at three points. A foreign buyer may bid (consent, or keep it home for less money and a research bonus). A state body's company may be ready to float (float now, or wait a quarter). A state body's company may fail (take it over at half its cost, or let it fail). An unanswered question takes the first answer when the next quarter begins.
- **Decisions.** Setting up, topping up and winding down a vehicle sit in the Sponsored Venture Funds category. An AI country enacts its record's vehicles at the record dates. A vehicle is not offered once its record's yearly sums have ended, since it would never be paid. An AI country does not set one up after the record's end. The top-up is hidden once no settlement can pay it. Each host has its own category and header (`CWIC_fv_decisions_<TAG>`, `CWIC_fv_header_<TAG>`), so a header lists that country's vehicles and no other's. A vehicle that opens with a law of the Sponsor's Ledger has no decision here; a host with only such vehicles has no category, and the Funds page names the law.

The player no longer audits, chooses tickets, votes on boards, draws venture debt or buys on the secondary board. Stakes held before the change stay in the country's own book until they exit. Nothing new enters it. Five hosts are still to come: India, Singapore, Sweden, Finland and China. France's Sofinnova (1972) is not built: no state share or guarantee was found for it, only a tax advantage for buyers of its shares.

In the decision list the category sits between Economic Decisions and the Angolan War of Independence (priority 57), not at the end.

## The Venture view

- **Funds** lists the country's vehicles: kind, year set up, paid in and cash to invest. The chosen vehicle shows three lines and its mandate as toggle buttons. Below is the open board its managers pick from, read only.
- **Companies** lists every stake with who holds it (a vehicle, or the state's own book), its stage, cost and mark. A small mark shows how it stands: rising, near cost, falling, an exit offered, or a question waiting.
- **Decisions** shows the open question with its two answers, one consequence line each, and what happens if it is not answered.
- **Hubs** and **Record** are as before.

The engine below still runs every company: one outcome a quarter, IPO windows, exits and the research bonuses of domestic exits. The text in the rest of this section describes the engine and the legacy book.

### Exit choices

| Choice | Effect |
| --- | --- |
| Take cash | Bank the full quote. An unanswered managed offer settles at that quote next quarter. |
| Domestic rights | Take 80% and a one-use sector research bonus. A sector has a 180-day cooldown. A qualifying fivefold home exit may also build an office park. |
| Hold out | Settle automatically next quarter at 70% or 130% of the offer. Better quality and market climate raise the chance of the higher price. One delay only. |

Automatic stakes settle immediately and retain their existing eligible IPO benefits. Proprietaries cannot list publicly. The 1975 ban closes the channel and liquidates outstanding proprietary stakes. The six-year cap forces resolution at 24 quarters.

Commercial investment requires the existing market or mixed economy conditions. Sovereign default blocks new commitments. **No AI trading** blocks AI purchases. Under normal trading an eligible AI can take one half-ticket per quarter and hold up to two positions. It avoids proprietary deals and deficits, caps exposure at 0.5% of GDP and keeps at least 90% of pre-purchase cash. It scores visible signals and home advantage. It cannot select a deal by hidden quality.

## Host programmes

Each eligible player host receives three hearings. After the opening event, a one-time local programme costs 35 political power under Decisions. A year after the opening, choose research cooperation or a trade agreement. Two years later the final hearing reflects that choice. Funding the programme allows a hub upgrade. Also backing the named company opens a shared office park option, subject to the annual construction cooldown. The fund remembers the investment if the company subsequently exits.

| Host | First year | Local company | Programme |
| --- | ---: | --- | --- |
| United States | 1952 | Transitron | Semiconductor fellowships |
| United Kingdom | 1959 | Oxford Instruments | Cambridge licensing office |
| Japan | 1963 | Tokyo Electron | Supplier training |
| West Germany or Germany | 1969 | Software AG | Industrial software consortium |
| Canada | 1979 | WATCOM | Waterloo spin-offs |
| Brazil | 1979 | Itautec | Regional enterprise network |
| Taiwan | 1980 | UMC | Hsinchu design grants |
| France | 1981 | Dassault Systèmes | Industrial design bureau |
| India | 1981 | Infosys | Graduate enterprise scheme |
| Singapore | 1981 | Creative Technology | Electronics design centre |
| Sweden | 1984 | Axis Communications | Nordic export laboratory |
| Finland | 1988 | Data Fellows | Independent software bursaries |
| China | 1988 | Legend / Lenovo | Commercial software institute |
| Israel | 1993 | Check Point | Returning founders fund |
| South Korea | 1997 | NCsoft | Independent studio fund |

Backing Fairchild reduces the audit cost for National Semiconductor, Intel and AMD. Acorn or VLSI Technology helps with ARM. UMC helps with TSMC and MediaTek. These connections work across borders.

## The covert book (sample: United States)

A second ledger beside the fund, in two decision categories, for the United States only, once the venture module is ready. It is separate from the fund's own proprietary deals, which are unchanged.

- **The Covert Book**: the companies the Central Intelligence Agency owned and the bodies it paid for, 1949 to 1976, each with its dates and sums from the record.
- **Technical Programmes**: the secret contracts with private firms (ATLAS, the U-2, CORONA, HARVEST, OXCART, HEXAGON) and the venture body of 1999 (In-Q-Tel). No page read shows a technology firm the Agency owned before 1999, so these are contracts, not holdings of shares. Itek is such a contractor and has no line of its own: its record stands among CORONA's facts, and the question of 1965 decides who builds HEXAGON.

How the book works:

- **Opening and ending.** One decision enters each holding from its historical date and one ends it. The four companies need the President's leave (the module's event of 1 August 1950). The four conduits do not. The 1975 ban closes the book to new entries, and the two airlines and Intermountain Aviation are sold at the next yearly settlement.
- **Money.** The book is settled once a year. Subsidies come from the Treasury. Profits and sale proceeds stay in the book from 1958 and go to the Treasury from 1975. A holding whose subsidy the Treasury cannot pay keeps its place but gives no effect that year.
- **Effects.** The holdings that are held and paid for add up to one national spirit, "The Covert Book".
- **Exposure.** Every holding adds to the module's exposure meter each year, and ending one takes some off. The meter decides the module's press event of 1967 and its Senate event of 1975.

How a programme differs:

- **Stages.** A programme is paid for at the yearly settlement, one payment for each full year after the year of its contract. A year the Treasury cannot pay is a year lost. A programme signed later than in the record takes as long.
- **Service.** With the last payment the programme comes into service. Only then does it add its effects to the national spirit.
- **Hand-over.** On delivery the country gets one research bonus, used once, in the programme's field (for example reconnaissance aircraft for the U-2).
- **Dated results.** CORONA in service hands on one smaller bonus in the year each of Itek's camera generations first flew (1961, 1962, 1963 and 1967; `yields` in the data, as in the Soviet book). A camera that flew before the programme served, or after it was ended, is lost.
- **The inquiry.** The 1975 ban does not close the programmes, and they add nothing to the exposure meter.
- **In-Q-Tel** is not paid in stages: it serves from its charter and is paid its contract every year.

How a question works (the first is Itek's withdrawal from the FULCRUM camera, 24 February 1965):

- **Asked once.** The data file's `questions` list gives each question its day, the holdings it needs in service, two answers and its sources. On or after the day, the book's daily step puts it once to a book that holds what it names. A player is shown a page (`events/CWIC_Covert_Book_Events.txt`, ids `cwic_cb.<service number x 100 + question number>`). An AI country takes the record's answer at once.
- **Answered once.** The first answer stands. A question still unanswered at the next yearly settlement takes the record's answer. An answer may carry one payment: it is made if the Treasury can make it, and the answer stands either way.
- **What an answer opens.** A holding with `opens_on` is offered only to a book that gave that answer, and its ledger row says so when the other answer was given. HEXAGON has two such lines: Perkin-Elmer's from the record's date, and Itek's, which the record did not take. A line that only an answer off the record opens has no service date of the record and is marked "This step is not taken from the record."
- **Order.** `order` places a holding in its ledger without changing its slot, so a new holding never moves the stored state of an old one.

| File | Role |
| --- | --- |
| [covert_book.json](data/covert_book.json) | The data: sixteen holdings (eight of the book, eight lines in the second ledger, of which the two HEXAGON lines stand for one programme), one question, the rules, the sources with links and quotations, and the design values |
| [covert_reference.py](covert_reference.py) | Checks the data and models every step in the game's fixed-point arithmetic. Run alone, it prints the record's course, one line a year, and then one course for each answer the record did not give |
| [build_covert.py](build_covert.py) | Writes the tables, decisions, the two categories, national spirit, the two ledger headers and English text, and one events file with the question pages of every service |
| [test_covert.py](test_covert.py) | Runs the game's script files through the offline interpreter and compares every step with the model |
| [covert_fixture.py](covert_fixture.py) | `write <folder>` makes a test mod that takes a programme through its stages, replays the record and takes each question through both answers inside the game and, the day after, makes the game's own daily pulse meet a new year. `check <game.log>` compares its log lines with the model. A game run is finished when the log has the line `CWIC_CBFX;after` |

The hand-written engine is `CWIC_Covert_Book.txt` under the mod's `common/scripted_effects`, with one trigger file and one on_actions file of the same name. A change to it needs the same change in `covert_reference.py`. The book's pulse runs once a day by the market's own day number (`global.cwic_stock_day`). The game's date variable moves every hour, so it cannot mark a day.

Each date and sum names its source in the data file. A sum marked `derived` is worked out from a sourced total. A sum marked `design`, and everything under `design` (the exposure weights, the relief on ending, the effects, the list of companies sold by the ban, the research field and size of each hand-over, the choice to keep programmes off the meter), is a proposal for play and does not come from the record. The stage payments of HARVEST are `design`: no page that could be opened gives what it cost. CORONA's two payments are the sums approved in October 1958 and April 1959. HEXAGON's are the cost to its first launch, 899 million dollars, as the camera contract's first 30 million and four equal parts of the rest; the yearly sums are deleted in the releases, and the whole programme's 3,262 million is recorded and not charged. The line Itek would have built carries the same sums as `design`.

```powershell
py -3.9 -B _tools/venture_capital/build_covert.py --check
py -3.9 -B -m unittest _tools/venture_capital/test_covert.py
py -3.9 -B _tools/venture_capital/covert_reference.py
```

The test mod lifts the date gates of the decisions and gives the President's leave, so that every decision can be looked at from the first day. It carries a copy of the tables with the day of each question lifted too: once CORONA is in service the question's page comes on the next day, by the book's own daily step. The test mod itself shows a player no page. It adds one decision of its own among the programmes, "TEST MOD: settle the next year", which runs the yearly settlement for one more year each time it is pressed. Its replay of the record also leaves the country every programme's research bonus. Use it only in a separate copy of the game.

## The covert book of a second service (sample: Soviet Union)

The same engine keeps a book for the Soviet Union, from its own data file. A country that keeps a book has a number in `cwic_cb_service` (0 the United States, 1 the Soviet Union), and every step of the engine reads its figures from the tables of that service. A country with no number reads as 0, so a campaign saved before this keeps the American book. Nothing of the module's older Soviet play (its events on the banks abroad, Directorate T and the gas pipeline) has been taken out or changed.

- **Banks, Funds and Fronts**: four banks abroad (Eurobank in Paris, Moscow Narodny Bank in London, Wozchod Handelsbank in Zurich, Donaubank in Vienna), the International Fund that paid foreign parties, and the World Peace Council.
- **Scientific and Technical Intelligence**: Directorate T of the KGB, the trade diversion channel, the Leningrad Design Bureau, and the propeller milling machines contracted in 1981.

What differs from the American book:

- **No leave and no inquiry.** No holding needs leave to open, and no ban closes the book.
- **Profits.** The banks' profits stay in the book from 1960 and go to the State Bank from 1981.
- **Bodies paid by the year.** Directorate T and the diversion channel are of a new kind, `service`: they stand in the second ledger, work from the day they are set up and are paid at every yearly settlement. The design bureau is a `venture`, as In-Q-Tel is.
- **Results.** A holding at work hands on the dated results of the record (`yields` in the data): one research bonus, used once, in the settlement of the result's year, for example the IBM 370 documents in 1975. A year that was not paid for loses its result, and so does a year of silence.
- **Exposures.** Three dated exposures of the record (`exposures` in the data): the London expulsions of 1971, the Farewell papers and the French expulsions of 1983, and the propeller machines affair of 1987. At the settlement of its year an exposure strikes the holdings it names that are held. Each gives no effect and no result for some yearly settlements, more of them when the meter stands above the exposure's mark, and the meter falls. An exposure can also need a holding (`needs`): the affair of 1987 strikes only a book that bought the machines. The first ledger shows the last exposure.

| File | Role |
| --- | --- |
| [covert_book_sov.json](data/covert_book_sov.json) | The data: ten holdings (six of the book, four in the second ledger), three exposures, the rules, the words of its ledgers (`words`), the sources with links and quotations, and the design values |
| [test_covert_sov.py](test_covert_sov.py) | The Soviet book against the model, the two books side by side (one country each, and both settled in one pass), and the Soviet test mod |

The other files are shared. `covert_reference.py` lists the data files in `PACKS`, and their order gives each service its number. `build_covert.py` writes one set of files a service: the American ones keep their names, the Soviet ones are `CWIC_Covert_Book_Sov_*`, with effects named `cwic_cb_sov_*` and text keys `CWIC_cb_sov_*`. It also writes `CWIC_Covert_Book_Dispatch.txt`, which seats each book and sends every call of the engine to the tables of the country's service. Every line the engine logs ends with the service's number.

To add a service: write its data file, add it to `PACKS`, give `covert_fixture.py` a cast in `CASTS`, and write its test file on the helpers of `test_covert.py` (`BookCountry` and `Pair` take any service's data). The engine file does not change.

In the game one effect settles every book in turn, and the temporary variables one country's settlement leaves are still there for the next. So every step must set a temporary variable before it reads it. `test_covert_sov.py` settles the two books one after the other with the first one's leavings, in both orders.

As in the American book, each date and sum names its source in the data file, with a quotation. What is `design` or `derived` in the Soviet data, and so a proposal for play:

- **Sums.** The yearly cost of Directorate T (no budget was found), of the diversion channel (the source says "perhaps billions of dollars" over two decades; read as two billion and spread evenly), of the design bureau, and of the World Peace Council before 1979. The International Fund's yearly sums before 1969 are the study's total for its life, 500 million dollars, less the sourced years, divided evenly.
- **Dates.** Eurobank and Moscow Narodny Bank are older than the campaign and enter with a date of 1 January 1949. The fund is closed in the data in mid-1991 so that its last year is paid. Where a source dates a result only to a span of years, the year is a choice.
- **Exposures.** The marks, the years of silence, the fall of the meter, and the link of the London expulsions to Directorate T. The marks are set so that the record's own course meets 1971 below its mark and 1983 and 1987 above theirs.
- **Everything under `design`**: the exposure weights, the relief on ending, the effects, and the field and size of each research bonus.

Left out of the sample, on purpose: the Ryad computers (no service date was found; the IBM 370 documents are a result instead), the party's trading firms abroad, the military-industrial commission's own fund, the Singapore losses of Moscow Narodny Bank (who bore them is not in the sources), and the East German trading network.

```powershell
py -3.9 -B _tools/venture_capital/build_covert.py --check
py -3.9 -B -m unittest _tools/venture_capital/test_covert_sov.py
py -3.9 -B _tools/venture_capital/covert_reference.py sov
py -3.9 -B _tools/venture_capital/covert_fixture.py write <folder> --service sov
```

The Soviet test mod works as the American one does and ends with the log line `CWIC_CBFS;after`. `check <game.log> --service sov` reads only the lines of its own service, so both test mods can be loaded in one game and each checked on the same log. A test mod lifts the date gates, and a keeper run by the AI then opens holdings at once (in the proving run, thirteen game hours after its test mod ran). If it does so before the next day's settlement, that test mod's last check finds a book that is no longer empty and fails. Play the keeper whose result matters, or load one test mod a game.

## The sponsor's ledger (sample: United States)

A third ledger, in one decision category, for the United States only, once the venture module is ready. In it the government picks no company: it makes measures, and private managers do the rest. It stands beside the fund and the covert book. Nothing of the older play has been taken out or changed for it.

A measure is one of four kinds:

- **Lending.** The Small Business Investment Act of 1958: the Treasury lends to licensed private investment companies year by year, is repaid with interest and writes off what is lost.
- **First orders.** The integrated circuits of the Apollo guidance computer, from 1962: paid for in three yearly payments.
- **Grants.** The research awards of the Small Business Innovation Development Act of 1982, and the Sematech grants from 1987: paid year by year.
- **Rules.** The Revenue Act of 1978, the Labor Department's prudence regulation of 1979 and the Small Business Investment Incentive Act of 1980: no money moves.

How the ledger works:

- **Enacting.** One decision enacts each measure, from the date of its record, for political power. No money moves that day.
- **Settlement.** Once a year, in January, for the year that has ended. Under a lending law a share of what is out on loan is repaid with interest and a share is written off; then the year's sum is lent. An order gets one payment for each full year after it was placed. Grants are the year's sum. A year the Treasury cannot pay, nothing is lent, an order loses a year, and grants give no effect.
- **Mandates.** A decision puts the lending law under the amendments of 1966, for political power: less is written off each year. The record takes the step in November 1966, and the AI takes it then.
- **Delivery.** With its last payment an order is delivered: the country gets one research bonus, used once, in the order's field, and only then does the order add its effects.
- **Winding up.** A lending law or grants can be wound up by a decision. Nothing more is lent or paid; what is out on loan goes on being repaid and written off, and the last of it is repaid whole.
- **Effects.** The measures that are in force and paid add up to one national spirit, "Sponsor of New Industry".
- **Reports.** Sixteen dated lines from the record, 1963 to 1992. A report is filed in the settlement of its year if the measures it rests on are then in force and paid; one report also needs the lending law to be under the 1966 amendments. A report that is not filed is counted as missed. Two reports hand a research bonus on. The header shows the three newest.

| File | Role |
| --- | --- |
| [sponsor.json](data/sponsor.json) | The data: seven measures, sixteen reports, the sources with links and quotations, and the design values |
| [sponsor_reference.py](sponsor_reference.py) | Checks the data and models every step in the game's fixed-point arithmetic. Run alone, it prints the record's course, one line a year |
| [build_sponsor.py](build_sponsor.py) | Writes the tables, decisions, category, national spirit, ledger header and English text |
| [test_sponsor.py](test_sponsor.py) | Runs the game's script files through the offline interpreter and compares every step with the model, on the mod's own data and on data made up to reach every branch. Also holds the data to its sources: the dates of the statutes, the yearly sums, and the fit described below |
| [sponsor_fixture.py](sponsor_fixture.py) | `write <folder>` makes a test mod that takes the ledger through its steps and replays the record inside the game and, the day after, makes the game's own daily pulse meet a new year. `check <game.log>` compares its log lines with the model. A game run is finished when the log has the line `CWIC_SPFX;after` |

The hand-written engine is `CWIC_Sponsor.txt` under the mod's `common/scripted_effects`, with an on_actions file of the same name. A change to it needs the same change in `sponsor_reference.py`. The ledger shares the venture module's money scale, its carry of fractions and its payout step. Its pulse runs once a day by the market's own day number (`global.cwic_stock_day`).

Write every `NOT` with one condition inside. The game reads `NOT = { a b }` as "neither a nor b"; the offline interpreter reads it as "not both", so the tests cannot see the difference. The first game run filed reports for measures that were not in force because of it. `test_sponsor.py` now fails on a `NOT` that holds more than one condition.

Each date and sum names its source in the data file, with a quotation. A sum marked `sourced` stands in the source. A sum marked `derived` is worked out from the source's figures, and its note says how. A sum marked `design`, and everything under `design` (the effects, the political power, the research field and size of each bonus), is a proposal for play and does not come from the record.

The lending law has the most design in it, because no yearly series of its money was found:

- **From the record:** the sums lent in 1966, in 1970 to 1976 and from 1990; the average of 1959 to 1965; the rate of interest (the mean of the 1970 to 1976 rates).
- **Design:** the sums for 1967 to 1969 and for 1977 to 1989, the share repaid each year, and the share written off under each mandate.
- **The fit.** The design values were chosen so that the record's course meets four figures the sources give: about 18 million dollars expected lost in mid-1966, about 467 million out on loan in March 1976, about 1,100 million in fiscal 1990, and between 365 and 487 million lost from 1967 to 1996. `test_sponsor.py` fails if the course leaves them. The course does not follow the fall to 806 million by fiscal 1994.

The research awards of 1982 are a share of money the agencies already spent on research. The ledger charges them to the Treasury as grants all the same; that too is a proposal.

```powershell
py -3.9 -B _tools/venture_capital/build_sponsor.py --check
py -3.9 -B -m unittest _tools/venture_capital/test_sponsor.py
py -3.9 -B _tools/venture_capital/sponsor_reference.py
```

The test mod lifts the date gates of the decisions, so that every decision can be looked at from the first day. It adds two decisions of its own, "TEST MOD: settle the next year" and "TEST MOD: settle the next ten years", which run the yearly settlement without waiting. Its replay of the record also leaves the country the research bonuses. Use it only in a separate copy of the game.

## Authoring and compatibility

- [deals.json](data/deals.json) stores the original 85 named IDs, 48 additions in 201–248, and generated archetypes 101–124. Each new named company has a source link for its historical background. Offer dates are gameplay windows. Investment sizes, prospects, board discussions, policy choices and outcomes are fictional scenarios.
- [stories.json](data/stories.json) holds the 15 national paths, 12 recurring dilemmas and nine news reports. [build_stories.py](build_stories.py) selects 24 companies for dedicated hearings. All 48 have tailored decisions in the terminal. [boardroom.json](data/boardroom.json) supplies its English copy.
- [build_vc.py](build_vc.py) compiles the catalogue, events, host decisions, selectors and English text. The hand-written engine, syndicates and screen effects live in the mod's `common/scripted_effects` directory. The Workbench generator lives in [the stock market tools](../stock_market/build_workbench.py).
- Schema 2 extends the hub arrays and preserves the old cost, age, mark and realised totals. When several legacy positions in a named firm disagree, the oldest supplies the shared operating history on the next pulse. Legacy costs include fees because separate voting principal was unavailable. Legacy generated stakes receive separate serials. Old generated offers expire and refresh. The detailed closed history starts with the upgrade.
- No payment of the venture module, the vehicles, the covert books or the sponsor's ledger spends cash the economy holds for trade bills: each tests its sum against free cash. See [Cash that is held for trade bills](../stock_market/README.md#cash-that-is-held-for-trade-bills). The old fixed-price decisions (hub steps, the Soviet bureaus and Line X) charge through `cwic_fin_charge`.
- The review fixture interprets selected scripted effects with a synthetic clock, treasury and countries. Fixed-point rounding, flag expiry, native event handling and save serialisation require engine checks.

## Reproduce the checks

Run from the repository root.

```powershell
py -3.9 -B _tools/venture_capital/build_vc.py --check
py -3.9 -B -m unittest discover -s _tools/venture_capital
py -3.9 -B _tools/venture_capital/vc_reference.py
py -3.9 -B _tools/stock_market/build_baselines.py --check
py -3.9 -B -m unittest discover -s _tools/stock_market
py -3.9 -B _tools/gui_preview/render_stock_screen.py _local/vc2/offer --venture-only --style wb2 --bookmark 1980 --vc-year 2003 --vc-scenario offer
```

Omit `--check` to regenerate after changing an input. Preview scenarios are `empty`, `managed`, `offer` and `full`, with either `wb1` or `wb2`. They use synthetic portfolios.

### Reference runs: the vehicles

`py -3.9 -B _tools/venture_capital/vehicle_runs.py` runs 500 seeds for each row. It compares who picks (private managers or a state body) and the mandate (stage, home or abroad) on the same deal flow, with cash not limited. MOIC is proceeds plus carrying value over cost. Quality is the mean hidden quality of the companies picked, from 1 to 4. The table shows the "any stage" rows (2026-12-19).

| Start, host | Private, home | State body, home | Private, abroad | State body, abroad |
| --- | ---: | ---: | ---: | ---: |
| 1949, USA | 2.680x (quality 3.02) | 2.671x (2.68) | 2.590x (3.22) | 2.524x (2.99) |
| 1949, UK | 1.989x (2.73) | 1.709x (2.24) | 2.507x (3.23) | 2.397x (2.97) |
| 1980, USA | 2.995x (3.13) | 2.766x (2.79) | 2.675x (3.31) | 2.592x (3.15) |
| 1980, UK | 2.273x (2.81) | 1.775x (2.32) | 2.609x (3.28) | 2.525x (3.10) |

A state body picks worse companies in every row. It returns less in most rows. In three US home-only rows it returns about as much: 1949 first rounds (3.046x against 3.015x), 1949 second rounds (1.470x against 1.471x) and 1980 second rounds (1.308x against 1.274x). There, the historical US winners carry both. Second-round mandates return much less than first rounds (1.27x to 2.06x against 1.81x to 3.50x). The UK does better abroad than at home, and the USA better at home.

`vehicle_runs.py --courses` prints each vehicle's own course on the record's dates, with the mandate it starts with (500 seeds, million dollars of the day, means, 2026-12-23). Net is what came back, plus the state's share of what is still held at the end of 2004, less what the state paid in and paid on claims.

| Vehicle | Host | State in | Claims paid | Private money | Picks | Back | Net | Net, lowest tenth | Net, highest tenth |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| National Enterprise Board | UK | 173.80 | 0 | 0 | 7.3 | 172.22 | -1.58 | -73.89 | 153.18 |
| UK High Technology Fund | UK | 30.31 | 0 | 160.64 | 3.9 | 11.45 (and 26.30 held) | 7.44 | -15.80 | 44.93 |
| Deutsche Wagnisfinanzierungsgesellschaft | West Germany | 0 | 7.04 | 29.19 | 6.7 | 0 | -7.04 | -12.80 | -1.80 |
| Inbal-guaranteed funds | Israel | 0 | 8.94 | 30.00 | 2.3 | 0 | -8.94 | -16.80 | 0.00 |
| Yozma | Israel | 65.74 | 0 | 98.61 | 5.1 | 118.12 | 52.38 | 4.20 | 156.62 |
| Korea Technology Development Corporation | South Korea | 11.34 | 0 | 26.45 | 2.1 | 16.08 (and 1.35 held) | 6.09 | -10.91 | 40.05 |
| Small Business Investment Companies | Japan | 1.66 | 0 | 14.94 | 14.9 | 1.76 (and 0.02 held) | 0.12 | -0.71 | 0.98 |
| Federal Business Development Bank | Canada | 340.49 | 0 | 0 | 31.5 | 363.28 (and 87.01 held) | 109.81 | -57.92 | 317.83 |
| Fonds public pour le capital-risque | France | 27.57 | 0 | 256.23 | 3.6 | 1.08 (and 25.18 held) | -1.31 | -3.51 | 0.58 |
| Development Fund venture programmes | Taiwan | 110.55 | 0 | 457.37 | 14.2 | 62.98 (and 72.66 held) | 25.08 | -16.70 | 81.38 |
| BNDE share companies | Brazil | 457.30 | 0 | 0 | 32.3 | 684.68 (and 17.71 held) | 245.09 | -161.18 | 746.76 |

What is held is the state's share of the companies still open and of the cash not placed. A partnership formed in 1981 to 2000 pays what a finished exit brings times that year's factor, and does not take the fee or the carry again. The Korean vehicle makes no pick before 1997, when Seoul's hub opens in the catalogue; its cash waits out those years. The Canadian bank likewise waits for Toronto's hub (1979). The National Enterprise Board's yearly sums (design) are more than it can place, so it calls about two thirds of them. Yozma calls about 66 of its 100 million dollars and the French fund 28 of 102, because their boards offer fewer companies than the record's funds found; the French fund's first part with its private match is 262 million dollars, and most of it stays idle to the end of the catalogue. The Brazilian companies wait for São Paulo's hub (1979) and call 457 of the record's 2,493 million dollars: their sums were for heavy industry, far more than the board's young firms can take. Taiwan's Fund calls 111 of the record's 218 million; the large sums of 2002 to 2004 arrive too late to be placed before the catalogue ends. `--hosts` prints the mandate comparison for each host with a hub.

The game fixture (`vehicle_fixture.py`) has a part G for the guarantee and for Yozma's commitment and option: a part lost to an empty treasury, the next called at a larger sum, a later one called only as far as the fund lacks money. It passed 25 of 25 in the game on 2026-12-23, before and after the rule that a vehicle calls only what it lacks.

### Reference runs: the old fund

Mean gross proceeds plus remaining marks divided by invested cost, with 500 seeds for each strategy and start. The automatic and managed strategies buy new named offers and up to one generated offer per quarter, subject to available seats. Management chooses patient or growth policies using market climate. Domestic restricts the model fund to the US. Diversified limits exposure to four concurrent stakes per hub.

| Start | Named offers in range | Automatic | Managed | US domestic | Diversified |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 May 1949 | 133 | 1.8154x | 1.8655x | 2.0286x | 1.8178x |
| 1 January 1980 | 85 | 1.9388x | 2.0455x | 2.5696x | 1.9495x |

These are single-fund comparisons with nominal tickets, ample cash, scheduled hub development and every host and channel available when eligible. They exclude the budget feedback of a live campaign, co-investor competition, discretionary follow-ons and player-selected exit policies. The domestic result depends on the US deal mix. Actual deal availability changes with territorial control, economic policy and investment decisions.

### Native verification still needed

1. Start both bookmarks. Check the opening board, eligible hosts, era, news and absence of expired events. Test the normal, no-AI and disabled stock rules.
2. Open Finance and the decision shortcut, switch both Workbench looks and inspect all five pages. Check controls on an empty fund and scrolling with 16 active stakes.
3. Save and reload a legacy fund, a shared investment, an open meeting and a deferred sale. Compare cash, cost, mark, vote, age, country flags and record totals before and after a quarter.
4. Exercise a host programme and a cross-border stake. Check research timing, state ownership, office park placement, the 1975 liquidation and the crash. Confirm one company exit and one payment per investor. Review the engine log and quarterly performance.
