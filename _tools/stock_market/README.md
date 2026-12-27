# CWIC stock market: data pack and compiler

Everything the game knows about share prices is compiled from this folder. The game reads only the generated script files and runs offline. Run these commands from the repository root with Python 3.9 or later. The compiler and offline tests use the Python standard library.

```powershell
py -3.9 _tools/stock_market/build_baselines.py           # write the game files
py -3.9 _tools/stock_market/build_baselines.py --check   # confirm they match the data pack
py -3.9 -m unittest discover -s _tools/stock_market      # a few minutes
py -3.9 _tools/stock_market/fidelity_report.py --seeds 200
```

Pack 4.0 holds six exchange baskets (New York, Tokyo, London, Bombay, Johannesburg, São Paulo) and nine New York shares (IBM, General Electric, Ford, General Motors, Standard Oil (New Jersey), later Exxon, Chrysler, Pan American, United Fruit and Anaconda), from 28 March 1949 to the end of 1992. Slots are fixed: campaign saves store portfolios by slot.

## VC companies and IPOs

See [Venture IPOs](VENTURE_IPOS.md) for issuer coverage, campaign outcomes, market windows, player controls, benchmark results and remaining native checks. The first nine securities with a price record occupy slots 0–8, the conditional issuer registry slots 9–131, and the six shares added after it slots 132–137. The scripts tell the two kinds apart by the deal, never by the slot: `global.cwic_ipo_deal^slot` is 0 for a security with a record. Use the VC and market generators together after changing a deal identity.

## Linting the stock market

Run the read-only lint pass from the repository root with Ruff installed in the same Python environment. The pass was tested with Ruff 0.16.1.

```powershell
py -3.9 -B _tools/stock_market/lint.py
```

It runs Ruff on this directory with a Python 3.9 target, then runs the shipped-file, content API and Finance screen tests. They check generated files against their sources, CRLF line endings, the English UTF-8 BOM, script blocks and numeric precision, public names and catalogue IDs, localization selectors, decision sprites and their textures. Either stage can fail the command. It leaves game files untouched.

For changes to the price engine, also run the full test suite above. The [in-game fixture](#testing-in-the-game) covers native execution and save handling.

## In-game content API

For focuses, decisions, events and other country scripts, see the [content API guide](CONTENT_API.md).
It covers named asset constants, checks, market shocks, and reads of prices, of the archive and of what a state fund holds. It has no order calls.
The local HTTP API below serves the historical data pack separately.

## The screen in Finance

Open **Finance → Overview → Stock Market**, or use **Open stock market** in Decisions. The screen only shows: there is no order to place.

- **Markets** lists the quotes and charts one year, five years or the whole archive of the selected listing. Below the chart stand its exchange and host, whether it trades, what a purchase and a sale pay there, the week's change, how far the quote stands from the historical record, what the state funds of all countries hold of it, and what the State's ledger says about it.
- **Record** is the weekly record, with a date, signed returns and a jump to the latest week. Every listed share is archived. Unsampled or unrecorded closes do not create price observations.
- **The State** is the country's ledger, [The State and the Market](#the-state-and-the-market). The screen shows what `cwic_st_view_refresh` puts in `cwic_st_view_rows` and `cwic_st_view_notes`. Only the two Workbench looks have this view.
- **Fund** shows the holdings of a state fund, with paid cost, current value, gains and commissions, and with its mandate. In every look a country without a fund reads that it keeps none and sees no figures.
- **Venture** is the venture capital module's panel, also in the Workbench looks only.

## How a price is made

A quote is an index in points, to three decimals. Each point represents USD 10,000 per lot. Each Monday the game computes the week's close afresh from stored state:

```text
close = level x lasting factor x (1 + passing factor) x (1 + growth factor) x (1 + deviation)
```

- **Level** is the historical record: a straight line between two knots. Knots sit on every week with a published figure, on currency par-value changes and at the end of each five-year block, with more added until the line stays within 0.1 percent of constant growth and no stretch is longer than 52 weeks. `CWIC_Stock_Market_Knots.txt` holds them as one lookup tree per asset.
- **Deviation** is the campaign's own course. With `r` weeks to the next sourced week it moves as `e = e - e/r + sigma x z x c(r) x (1 + e)`, where `c(r) = sqrt((r - 1) / r)`. In a sourced week `r` is 1 and the deviation is exactly zero, so every campaign differs between published figures and meets the record on them. The game rule Stock Market Prices, set to Historical record, holds it at zero. A market rule of the host can make `sigma` smaller or larger (`cwic_stock_read_swing`: a stricter margin in New York, exchange control kept in London).
- **Lasting and passing factors** are alternate history. They are 1 and 0 until the campaign gives prices a reason to leave the record (a host's default or capitulation, a world war). The passing factor fades by 4 percent a week. The sizes are in `engine.shocks` in the catalogue and are first proposals.
- **Growth factor** is the host economy's change of pace, [below](#the-economy-and-the-market). It is zero for a campaign that grows as history did, and the Historical record rule holds it at zero with the deviation.

Within the week, each trading day's quote moves a fifth of the way from the last close to the week's close, with a small daily move of its own that is zero again on Friday. The Saturday archive writes one `CWIC_MKT` line per asset to `game.log`, and each holder gets a yearly `CWIC_PORT` line.

Random numbers come from three Lehmer generators per asset (two combined for the week, one for the days), stepped by Schrage's method so that no intermediate value leaves the range the game computes exactly, and mapped through a 1,024-entry normal table. A campaign's seeds are logged as `CWIC_MKT_SEED` lines, so any campaign can be replayed.

## The economy and the market

Once a week, before any close is set, the market looks at every exchange host (`cwic_stock_links_week` in `CWIC_Stock_Market_Links.txt`). It only reads the economy: the yearly growth figure and its roll count, the crisis flags, the peg-break and capital-control flags, and the corporations' open-market trigger. Its one write goes through the economy's own credit helper.

- **Growth.** When the economy rolls a host's year, its real growth is set against the host's growth in history for the year just ended (`data/host_growth.csv`, Maddison Project Database 2023). What counts is the change of pace: the gap less the mean of the last five gaps, so a standing bias of the economy model leaves prices on the record. The target is twice the pace, at most 20 percent either way, and the factor walks to it in 13 weekly steps. The first full year only sets the level. A year the record does not cover walks the factor back to zero.
- **Events.** A condition strikes once, in the week it first holds, through the content API's shock call: a financial or credit crisis, capital flight and a collapse spiral by tier (a rise within one episode pays the difference; an episode ends in a week that finds the condition away for more than 26 weeks), a broken peg, heavy capital controls (while they last, a holder from abroad also pays 15 percent more to sell: `cwic_stock_read_fee`), leaving the market economy (the exchange closes, and reopens at half its level if the host returns), a nuclear strike on the host's soil, and the first nuclear use anywhere (every listing). For its first eight weekly looks at a host the market only takes stock: the economy seeds its crisis flags country by country through the first day of a campaign and settles them over its first monthly rounds, and none of that is news (India, South Africa and Brazil begin 1949 in a medium financial crisis).
- **Contagion.** A spreading move reaches every other host as `beta x size`, a passing change only. Beta is the slope of the reached exchange's monthly changes on the origin's over the months both have a published figure, kept between 0 and 1. A fall of 5 percent or more leaves the reached host the idea Market Tremor for 180 days, 12 percent or more Financial Panic for a year and a cut in credit progress, once. The origin gets no idea from its own event.

Every size is a design value in `links.py` (`DEFAULTS`; `engine.links` in the catalogue overrides it) and is compiled by `build_links.py` into `CWIC_Stock_Market_Link_Tables.txt` and `common/ideas/CWIC_Stock_Market_Ideas.txt`. The twin of the script is `links.HostLinks` with `Engine.hosts_week` in `engine_reference.py`. `CWIC_LINK` lines in `game.log` record every growth step, event, reach and world event for replay; their fields are listed at the top of the script.

What a fund holds on a closed exchange still counts at its quote: the managers cannot deal there, and the quote goes on.

### Company shares

A company share (every New York share but IBM) has no path of its own. Its level is its exchange's historical level times a ratio:

```text
level(share, week) = level(exchange, week) x ratio(week) / 1000
```

The ratio has a knot at every week with a published close of the company and runs straight between them, so the share moves with its exchange inside a year (a crash is there) and stands on its own record at each published close. It has the six values of any stretch and is written by the same tree writer; `cwic_stock_read_level` reads the share's stretch, asks the generated `cwic_stock_read_base` for its exchange, reads the exchange's stretch through the exchange's own cache cells and multiplies. A share takes its exchange's record only, never the exchange's deviation in a campaign: it has a deviation, a lasting and a passing factor of its own, and events at the host reach it like any listing there. `relative_path.py` holds the builder and explains the choices; the twin is `Engine.read_level`.

Closes are per share of their day and are restated by the company's splits (`corporate_actions` in the catalogue). The share is an index of the restated price: `initial_points` at its `base_week`. The volatility of its deviation is solved, per five-year block, from the printed lowest and highest sale of each year: it is the weekly volatility at which a walk pinned at both ends of the year, on top of the level the share already has, is expected to range as far as the share did. A block with fewer than three ranges takes the nearest block's. The fidelity report's fifth section prints both sides.

`data/share_closes.csv` and `data/share_ranges.csv` hold the figures, each with its source, the place in it and how well it could be read. To add a company: its closes and ranges there, an asset with `relative: {base, volatility_scale}` and its split table in the catalogue, a listing at its exchange's venue, the next free slot. A share needs a base with an earlier slot and the same currency, and it cannot be the base of another.

Engine 4 adds only this; a campaign of engine 3 keeps every stored value and gains the new slots as unlisted assets that open at their record.

A firm that changed its name lists the later ones under `names` in the catalogue, each with its date and source. The compiler writes a scripted text that reads the market's day, so Standard Oil (N.J.) becomes Exxon on 1 November 1972 wherever the share is named.

### Listings that end

A listing with `until` in the catalogue (the first day the share was no longer traded) closes at the end of the week of its last trading day, after the week is archived. The market has one price a week, so the week's close is the published last price and the days after the last trading day still show a quote. `ending` says what became of the share, in a sentence for the player with its source, and whether the holders are paid.

`cwic_stock_find_endings` (generated) lists the slots. `CWIC_Stock_Market_Endings.txt` then takes every lot from the funds that hold it, without commission, clears the quote, moves an open screen to another asset and writes a `CWIC_MKT_END` line. A player whose fund held lots gets the report `cwic_stock_market.4`. The archive keeps the weeks in which the share was listed. No later start or save opens the listing again. No mandate buys single shares today, so the payment waits for one that does. The twins are `Engine.end_listings` and `Portfolio.pay_out`.

| Share | Last trading day | Holders |
| --- | --- | --- |
| United Fruit | 30 June 1970 | paid the last close, 36 1/2: the merger gave United Brands shares worth 35.2 to 36.6 dollars the next day |
| Anaconda | 12 January 1977 | paid the last close, 32 3/8: the merger gave half an Atlantic Richfield share and 6 dollars, 33.19 that day |
| Pan American | 24 September 1991 | paid nothing: the company said that its shares would be cancelled |

The last close is paid in cash, in place of the merger's shares, and the listing closes at the weekend after its last trading day (both ruled on 2026-12-24).

### What "follows history" means here

`fidelity_report.py` measures it, and the unit tests assert the first three:

1. A published **closing figure** is the level of its week, to the fifth decimal.
2. A published **period average** (most monthly series) equals the mean of the game's own daily quotes over that period with record-only prices. The knots are solved for this; a plain line through the averages would not do it.
3. The **weekly volatility** of simulated campaigns matches, per asset and five-year block, the volatility of the changes between published figures (averages corrected by Working's factor of 1.5). The deviation's own volatility is solved week by week so that it and the knot-to-knot line together give the target.
4. The falls of 1962, 1973 to 1974 and 1987 in New York are printed for inspection.

Currencies are converted at par values with their dated changes, then at monthly average rates. A week containing a par-value change is left out of the volatility figures.

## The State and the Market

A ledger in one decision category, for the United Kingdom, the United States and Kuwait. It took the place of the lot ticket and the options page: governments did not deal in shares (ruling of 2026-12-16). It keeps what they did about companies and markets, with the dates and sums of the record. An entry is one of five kinds:

| Kind | What it is | Entries so far |
| --- | --- | --- |
| `stake` | A holding: money is put in year by year as the record has it, and it is sold in tranches | Rolls-Royce, British Leyland, BP, British Telecom |
| `guarantee` | The Treasury answers for a firm's loans and takes a fee | Lockheed, Chrysler |
| `support` | Falling banks or a falling share are caught, at the record's cost | The lifeboat of 1973, the floor under the BP shares, the Federal Reserve in October 1987 |
| `rule` | A rule under which an exchange deals | Stamp duty, exchange control, margin requirements, the Interest Equalization Tax, fixed commissions |
| `fund` | A state fund with a mandate | The Kuwait Investment Board, from 1965 the Kuwait Investment Office |

How the ledger works:

- **Steps.** A player takes an entry, refuses it, sells a tranche, ends a rule, sets a mode, steadies a falling market or draws on the fund. Each step is one decision, open from its own date, for political power. An entry with a last day that nobody took by then lapses, and that costs what refusing it costs.
- **The record.** An AI country takes the record's steps on the record's days. A campaign that begins later finds them taken, and no money moves for them.
- **Settlement.** Once a year, in January, for the year that has ended. A holding gets its year's money, or gives nothing until a later year is paid. Fees and taxes come in, losses are paid or owed (`cwic_fin_owed`), and the later instalments of past sales arrive.
- **Sales.** A sale brings the record's sum times the quote of its listing over the record's own level in the week of the record's sale, between a tenth and five times. Sold into a fall, a holding brings less. What the state's own stamp duty has done to London's prices is taken out, a change of the same week included: that one still waits in the market's queue. A fixed sum (Rover, to British Aerospace) stays as it is. The Chrysler warrants, rights to buy at 13 dollars, move faster than the share and bring nothing at 38 percent of the record's share price.
- **Guarantees.** At a settlement a guarantee is called if the firm's own share stands under half the record's level while its loans are out. Lockheed has no listing here, so only Chrysler's can be called. Refusing Chrysler sends its share down for good and lengthens the corporation's shock timer.
- **Support.** Not given, it sends the host's prices down for a time. A market can be steadied only while the country carries Market Tremor or Financial Panic.
- **Rules.** The market reads three country variables, set only while a rule differs from the record: `cwic_st_swing` scales the weekly moves of the host's listings, and `cwic_st_fee_buy` and `cwic_st_fee_sell` replace its charges. A change of the stamp duty also moves every London price once and changes the yield, by the elasticities of an Institute for Fiscal Studies paper.
- **The fund.** Each January its cash earns interest, and the Treasury pays in a tenth of the year's revenue, but never more than half of its free cash. Every thirteenth week, at the close, its managers bring three baskets (London, New York, Tokyo) back to the mandate: sales first, then purchases, each only where a basket stands more than five percent of the fund away from its share. The Treasury can draw a quarter of the fund at a time. Shares at cost and cash together stay under a tenth of the national product, which keeps the fund far below the record's size.
- **Effects.** The entries that are in force and paid add up to one national spirit, "The State and the Market".
- **The focus tree.** Taking and selling British companies steps the tree's own `Privatisation_Level` through the tree's effects, so that tree and ledger agree.

| File | Role |
| --- | --- |
| [state.json](data/state.json) | The data: entries, steps and sales, the sources with links and quotations, the tables of rates, and the design values |
| [state_reference.py](state_reference.py) | Checks the data and models every step in the game's fixed-point arithmetic. Run alone, it prints the record's course, one line a year |
| [build_state.py](build_state.py) | Writes the tables, decisions, categories, national spirit, ledger headers and English text (`CWIC_State_Market*`) |
| [test_state.py](test_state.py) | Runs the game's script files through the offline interpreter and compares every step with the model, on the record's course, on courses of chance and with a fault planted in each part of the script |
| [fixture_state.py](fixture_state.py) | The same courses inside the game: see [Testing in the game](#testing-in-the-game) |

The hand-written engine is `CWIC_State_Market.txt` under `common/scripted_effects`, with triggers and on_actions of the same name. A change to it needs the same change in `state_reference.py`. Its pulse runs once a day, after the market has set its day. The ledger shares the venture module's money scale, its carry of fractions and its payout step, and sends price moves through the content API.

A sum marked `sourced` stands in its source. A sum marked `derived` is worked out from the source's figures, and its note says how. Everything under `design` (political power, effects, what refusing costs, the price moves, the fund's interest and shares) is a proposal for play, except where the entry there names a source.

To add an entry, give it the next slot in `entries`, its decisions in `steps` and its sizes in `design`, run `build_state.py`, and let `test_state.py` say what is missing. An entry that costs money says what the money is for in `paying`, a later name goes in `renamed`, and a step whose source gives no day says so in `record_words`. Keep the slots, the ids of the sales and the order of the steps, because saves and the journal hold them; arrays of an older save grow by themselves (`cwic_st_ensure`). A new country also needs its tag in `ledgers` and its titles in `build_state.py`.

Not found in the sources read so far:

- What the state paid for the British Leyland shares it bought at ten pence, up to 65 million pounds. It is not charged.
- What the state held of Anglo-Iranian Oil and BP before 1975. The row says "held in part" until the sale of 1977.
- Who owned the telephones in 1949. "Wholly the state's" is a design entry.
- Chrysler's fees year by year. They are derived from the total.
- What became of the BP shares the Bank of England bought under its floor.
- The lifeboat's final loss. The Bank's yearly provisions are charged, and it took some of them back later.
- What refusing Chrysler would have done to its share and its plants. Both sizes are design.
- The day in 1974 on which Kuwait's managers turned to shares. The game uses 1 July and prints the year.

Every text the player reads was checked against the saved sources on 24 December 2026, in a review separate from the writing.

```powershell
py -3.9 -B _tools/stock_market/build_state.py --check
py -3.9 -B _tools/stock_market/state_reference.py
py -3.9 -B -m unittest _tools/stock_market/test_state.py
```

### Cash that is held for trade bills

The economy sets cash aside for trade bills that are not yet paid (`cwic_trade_held` in `IC_Trade_Scripted_Effects.txt`). No purchase, yearly payment or decision of the market, the venture module or the ledgers may spend it (ruling of 2026-12-23). [CWIC_Finance_Cash.txt](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Finance_Cash.txt) is the one file that names the economy's routine:

- `cwic_fin_free_cash` sets the temporary `cwic_fin_free`, the treasury less the held cash. It only reads, so a price or a preview may call it. Every step that prices or pays tests its sum against `cwic_fin_free`, never against `currentMoney`.
- `cwic_fin_keep_held` does the same and keeps the held sum in `cwic_fin_held`. Triggers cannot run the economy's loop, so a decision's condition (`cwic_fin_can_spend`, `cwic_fin_has_free_cash`) reads that kept figure. It is refreshed once a day for a player and for every country that keeps a book, a ledger or a vehicle, and by every step that pays. A condition can therefore be a day behind; the step that pays always tests the figure of its own moment.
- `cwic_fin_charge` takes a fixed sum for a decision already taken: what free cash covers at once, the rest owed (`cwic_fin_owed`) and collected from free cash on later days. Held cash is never spent and no loan is opened.

In the reference models the held cash is `trade_held` (zero unless a test sets it); in the offline fixtures `cwic_trade_held` is a stand-in that returns it. [test_finance_cash.py](test_finance_cash.py) holds the steps' tests and a guard that fails if any script of the market, the venture module or the ledgers reads `currentMoney` except to take the held cash from it.

## A fund's orders

`cwic_stock_execute_order` in `CWIC_Stock_Market_Orders.txt` is the one step that deals in shares. Only the managers of a state fund call it, once a quarter, from and into the fund's own cash. An order covers 1 to 1,000 whole lots. One lot costs (quote / 100) times the week's conversion factor, in thousandths of a treasury unit. The step multiplies this by the quantity and adds the buying charge or subtracts the selling charge.

The conversion factor multiplies CWIC's productivity scale (42.04 / 15.24) by the 2011 US GDP deflator divided by the historical price level. The quarterly BEA series supplies the fitted price-level knots. The fidelity report compares the result with USA bookmark GDP divided by nominal US GDP.

A country's shares at cost stay within 10% of GDP. All funds together can hold up to 2% of an asset's sourced market value where a figure exists. Nothing is bought in default, and nothing is dealt on a closed exchange.

Older campaigns move to the current engine on their next market day (`CWIC_Stock_Market_Migration.txt`). Engine 3 converted positions to its new lots at their saved value. Engine 5 pays out every position a government still holds, once, at the week's quotes and without commission, and every open option at what using it would bring; the player reads `cwic_stock_market.5`, and the log has one `CWIC_MKT_CLOSED` line a country. Archived quotes and asset slot numbers survive every change.

## The screen's looks

Until 7 December 1954 the stock screen is the classic ledger. From 8 December 1954, the day IBM delivered the first 650 (to John Hancock Mutual Life), it is the console and printer of an IBM 650. From 23 September 1974 it has the look of Workbench 1.x (blue, white, black and orange), and from 24 April 1990, the day Commodore introduced the Amiga 3000 with AmigaDOS 2.0, the look of Workbench 2.x (grey, with raised and sunk edges). The gadget at the right of the screen's title bar goes round the four looks (ledger, 650, 1.x, 2.x), and the choice stays. All four looks only read. The two Workbench looks have all five views; the ledger and the 650 have the quotes, the weekly record and the fund's holdings. `cwic_stock_look_mf`, `cwic_stock_look_wb1` and `cwic_stock_look_wb2` in `common/scripted_triggers/CWIC_Stock_Market_Screen.txt` decide which shows; the 650's date sets the global flag `cwic_stock_mainframe_era` in `CWIC_Stock_Market_Era.txt`, whose comment gives the sources.

### The IBM 650 look

`build_mainframe.py` writes it (`interface/CWIC_Stock_Market_Mainframe.gui` and `.gfx`, `common/scripted_guis/` and `common/scripted_effects/CWIC_Stock_Market_Mainframe.txt`, `gfx/interface/stock_market/mainframe/`, and the printer face `gfx/fonts/cwic_printer_16`). It reuses the element helpers of `build_workbench.py`. It has no State or Venture view; the gadget goes on to a Workbench look for those.

- **Console.** The display lamps show the selected asset's close as a ten-digit word in bi-quinary (two "bi" lamps and five "quinary" lamps a digit) with its sign; the address lamps show its slot. `cwic_stock_mf_readout` splits the close times 1000 into the variables `cwic_stock_mf_d0` to `d9` and `a0` to `a3`, and each lamp column is a frame of one strip. A close above 899,999.999 shows as 899999999, so that the product stays inside the game's arithmetic; `test_mainframe.py` runs the effect through `fixedpoint.py`. The six operating lamps carry the 650's labels and stand for game states: DATA ADDRESS a quote, PROGRAM a weekday, INSTRUCTION ADDRESS a weekend, PUNCH a week in which the state fund dealt (`cwic_st_fund_dealt_week`), ACCUMULATOR lots held by the fund, READ the weekly record shown. The mapping is a design choice, not the machine's meaning. The `<` and `>` keys step the selection through the listed assets.
- **Printer.** LIST, RECORD and HOLDINGS put the quote listing, the weekly record and the holdings on continuous forms. The face is drawn by `printer_font.py`: 5 by 7 dots, capitals only (small letters print as capitals, accented letters as plain ones), 8 pixels a character. Red ink marks headings and losses, blue pencil the selected row.

The console's layout follows IBM's 650 Manual of Operation (Form 22-6060-1); its colours are not sourced.

### Decision headers

The headers of The Covert Book (every service), Technical Programmes, The Sponsor's Ledger and The State and the Market follow the screen's look: printer paper in the 650 look, the Workbench pens from 1974, the plain header before 1954. `header_looks.py` draws their strips (`gfx/interface/stock_market/headers/`, `interface/CWIC_Stock_Market_Header_Looks.gfx`) and gives `build_state.py` and, in `_tools/venture_capital`, `build_covert.py` and `build_sponsor.py` one text set and strip set per look, shown by `_visible` triggers. Titles take the look's fixed-width face; lines keep a proportional game face (garamond_14 in dark ink, hoi_16mbs in white), because the longest lines would not fit a fixed-width one.

### The Workbench looks

An element's font is fixed in a `.gui` file and the two looks need different text colours, so each has its own windows (`cwic_stock_wb1*`, `cwic_stock_wb2*`). `build_workbench.py` writes both from one layout, with their sprites, their fonts and the art itself (`interface/CWIC_Stock_Market_Workbench.gui` and `.gfx`, `common/scripted_guis/` and `common/scripted_effects/CWIC_Stock_Market_Workbench.txt`, `gfx/interface/stock_market/workbench/`). Change the layout or the drawing there and run the compiler; `--check` compares the pictures pixel by pixel. Both looks bind to the same click effects as the ledger. Column headings sit on a band in the heading pen (font `cwic_wb*_16_hdr`), and a chosen button is filled and written in the inverse pen (`cwic_wb*_16_inv`), so that headings, figures and choices read apart (team feedback of 2026-12-17). The width of each window title's plain patch on the 1.x drag bar is read from `CWIC_wb_title_*` in the text template.

The views are Markets, Record, The State, Fund and Venture; the generator still calls the first `quotes` and the fourth `portfolio`. The State and Fund views have two windows each: one for a country that keeps the ledger or the fund, and one with a single text for a country that does not. The texts `CWIC_st_*` belong to the State's ledger. `test_finance_screen.py` holds their greatest lengths and fails when one is missing.

The typeface is Topaz Unicode KS13 by Screwtape (ISC licence, <https://gitlab.com/Screwtapello/topaz-unicode>), built from the font's bitmap source in `data/fonts/topaz-unicode/` into `gfx/fonts/cwic_topaz_16.fnt` and `.dds`. Its notice ships beside them as `cwic_topaz_LICENSE.txt`. Every character is 8 pixels wide: count characters to size a text box.

The Venture view is the venture capital module's panel (`_tools/venture_capital/`), drawn by `build_workbench.py` so that both looks have it: per look a strip of five tabs (window `cwic_stock_wb1_venture`, `cwic_stock_wb2_venture`) and one window per page, elements `vc_*`. Since 2026-12-18 the pages are Funds, Companies, Decisions, Hubs and Record (the government sponsors vehicles and no longer buys shares: see `_tools/venture_capital/README.md`). Their windows keep the old suffixes: `..._venture_deals` is Funds, `_port` Companies, `_board` Decisions, then `_hubs` and `_record`. The Companies page's status mark is one five-frame strip (`status`, 14 by 14 a frame) chosen by `cwic_fv_ui_status^i`. Each page is a scripted window of its own because the game does not hide a window nested inside a scripted window: on 1.20.1 five nested pages were all drawn at once, whatever their `_visible` triggers said. For the same reason a text box is made wider than its longest text (a text exactly as wide as its box wraps); `_tools/gui_preview/lint_fit.py` checks that. Its lists, clicks and gates are the module's own effects and triggers (`CWIC_Venture_Capital_Screen.txt`, `CWIC_Venture_Capital_Triggers.txt`, and for the vehicles `CWIC_Venture_Capital_Vehicles.txt` and `CWIC_Venture_Capital_Vehicle_Triggers.txt`, whose texts `build_vehicles.py` writes). Its text keys are written by `_tools/venture_capital/build_vc.py` in the pens both Workbench fonts share: plain text takes the look's ink, `H` marks, `G` is a gain, `R` a loss or a refusal, `L` is the ink on a selected row. `W` is not used, because it is white and the 2.x ground is grey. The view's icon shows once the module has set the global flag `cwic_vc_ui_mounted`.

The ledger look has no State or Venture view. The module's decision brings up a Workbench look before it opens the view (`cwic_vc_open_terminal_direct`), and the look gadget leaves the view when it goes round to the ledger.

A Teletext screen stood between the ledger and the Workbench screen for a few days of development. It is gone; `RETIRED` in `build_baselines.py` lists its files and the Venture panel's old windows, and the compiler removes them from a checkout that still has them. The global flag of the 1974 milestone keeps its name, `cwic_stock_teletext_era`.

## Files

| File | Purpose |
| --- | --- |
| `data/catalog.json` | Assets, slots, venues and their commissions, currencies and par values, series, sources with links, engine constants |
| `data/observations.csv` | Every published figure used: series, period, close or average, value, source |
| `data/transcribed.csv` | Figures read by hand from scanned bulletins; copied into `observations.csv` unchanged |
| `data/source_files.json` | Size and SHA-256 of each downloaded source file, to compare a later import with this one |
| `import_sources.py` | Rebuilds `observations.csv` from the downloads (which are not in the repository) |
| `market_data.py` | Loads and validates the pack |
| `history_path.py` | Turns the figures into knots and volatilities |
| `data/share_closes.csv`, `data/share_ranges.csv` | Published closes and yearly ranges of the company shares |
| `relative_path.py` | A company share as its exchange's level times a ratio; the yield path |
| `fixedpoint.py` | The game's arithmetic as measured on 1.20.1 (`data/engine_probe_*.csv`, `engine_probe.py`) |
| `engine_reference.py` | The price engine and a fund's book, step for step as the game scripts run them |
| `data/state.json`, `state_reference.py`, `build_state.py` | [The State and the Market](#the-state-and-the-market): data, model and compiler |
| `data/host_growth.csv` | Real GDP growth of the exchange hosts by year, with its source |
| `links.py`, `build_links.py` | The economy's side of the market: growth factor, event table, contagion, and the compiler of their game tables |
| `build_workbench.py`, `data/fonts/` | The Workbench screen: layout, art and font, written by the compiler |
| `build_mainframe.py`, `printer_font.py` | The IBM 650 look: layout, readout effect, art and printer face |
| `header_looks.py` | The ledgers' decision headers in the screen's looks |
| `build_baselines.py`, `build_catalog.py`, `templates/` | The compiler. Generated game files (knots, tables, catalogue, random numbers, decisions, scripted localisation, English text) are changed through the pack or a template, never by hand |
| `fidelity_report.py` | The report described above |
| `fixture.py`, `fixture_state.py` | The in-game tests, below |
| `export_history.py` | Exports a campaign's weekly archive from an HOI4 text save as CSV |
| `api.py` | The pack as JSON on localhost |

Hand-written game files (`CWIC_Stock_Market_Quotes.txt`, `_Orders.txt`, `_History.txt`, `_Endings.txt`, `_Migration.txt`, `_Calendar.txt`, `_Links.txt`) hold the engine. Each step in them has a twin in `engine_reference.py` (for `_Links.txt`, in `links.py` as well) with the same operations in the same order: change both together.

## Testing in the game

```powershell
py -3.9 _tools/stock_market/fixture.py write <folder>     # a small test mod
py -3.9 _tools/stock_market/fixture.py check <game.log>   # compares the log with the reference
py -3.9 _tools/stock_market/fixture_state.py write <folder>     # the State's ledger, a test mod of its own
py -3.9 _tools/stock_market/fixture_state.py check <game.log>
py -3.9 _tools/gui_preview/render_stock_screen.py <folder> --bookmark 1949  # also accepts 1980
py -3.9 _tools/gui_preview/render_stock_screen.py <folder> --style wb1      # or wb2; the ledger without --style
```

Load a test mod after Cold War Iron Curtain, one at a time, in a disposable campaign: both change it beyond use.

**`fixture.py`**: start a 1949 game as the United States. On the first day it places a fund's orders at fixed prices, migrates a first-engine campaign, steps the market through every day to the end of 1991 with fixed seeds, opens a 1980 market, goes through the screen's views, and pays out the shares, options and queued orders of a fourth-engine campaign once. Part H checks list navigation. Part I compares the content API's reads, shocks and archive with the reference. Part J plays the economy by hand (`fixture_links.py`): it sets growth figures, crisis tiers and the other conditions on the hosts over 119 weeks from January 1989, and the checker compares every `CWIC_LINK` line, every weekly close and the ideas left on the hosts with the reference. Part K tests the issuers at both bookmarks. Part L holds lots of United Fruit and Pan American into the end of their listings. `check` replays all of it in `engine_reference.py` and prints PASS or FAIL per case; every weekly close must be equal to the last decimal.

**`fixture_state.py`**: start in 1949 or 1980 as the United States and let three days pass. On the first the fixture logs the ledgers as the game's own pulse has opened them and takes each of them through its courses: the record's own, two of chance, and the rare cases. It logs every figure of a ledger after every move, about 250,000 in all. On the second the pulse has opened the ledgers afresh, and on the third it settles a year. A run is finished when the log has the line `CWIC_STFX;complete`. The mod lifts the date gates of the decisions (`--dates` keeps them) and adds "TEST MOD: settle the next year" to each ledger, for a look at the screens. `test_state.py` runs the same test mod offline.

For the market-off run, use the same fixture with the market or economy disabled and run its checker with `check-disabled <game.log>`.
For save persistence, generate a separate mod with `write-reload <folder>`. Follow the [save and reload procedure](CONTENT_API.md#verification) before running `check-reload <game.log>`.

For offline previews, set `HOI4_DIR` to the directory containing `hoi4.exe` so the renderer can find the game fonts and button textures. Without it the renderer looks in the default Steam folder and silently leaves out every sprite only the game ships. The previews use historical weekly data and an illustrative fund at the end of the selected bookmark year.

## Adding to the pack

Add the source (with its link) and the series to `data/catalog.json` and the figures to `data/observations.csv` (or `transcribed.csv` and the importer). Give each asset a `chain` of series with the dates each one covers and how it is linked to the one before (a company share has no chain: see [Company shares](#company-shares)). Keep existing slots. The next free slot is behind the last one of either kind (now 138), whether it goes to a security with a record or to an issuer; the compiler refuses a gap and a slot with two owners. New historical series on existing assets still use this pack. Raise the pack version, rebuild, run the tests and read the fidelity report: a new series that cannot be fitted, or that breaks a volatility block, fails there.

## Local API

<code>/v1/issuers</code> returns permanent issuer IDs, home tags, assigned venues, deal links and source evidence. The historical observations, baselines and listings endpoints continue to describe the original data pack. Only a campaign knows which issuers have opened trading.

```powershell
py -3.9 _tools/stock_market/api.py
```

| GET endpoint | Response |
| --- | --- |
| `/v1` | Routes, pack version and first covered date |
| `/v1/catalog` | The catalogue |
| `/v1/listings?on=YYYY-MM-DD` | Listings eligible on that date; `asset` filters |
| `/v1/baselines?week_ending=YYYY-MM-DD` | For the week labelled by that Saturday: each listed asset's level, whether the week is sourced, and the series and source if it is |
| `/v1/observations?series=ID` | The published figures of a series; `from` and `to` bound the range |

An unknown asset, series or route returns 404; an invalid parameter returns 400.

## Historical coverage

IBM uses its own weekly closes from the week of 29 June 1959 through 30 June 1960, and its own closes from March 1962 through December 1992. The quarter-end closes to November 1985 are read from the *Bank and Quotation Record* on FRASER, one issue per quarter. The year-end closes from 1986 to 1992 come from the first *Financial Times* of the following year. They are per contemporary share. The chain restates them with IBM's own table of splits and stock dividends (chain items marked `per_share`, events in `corporate_actions`). Cash dividends are excluded. The catalogue entry of the series lists the substitute months, the missing quarter (March 1966) and the uncertain readings. The New York benchmark covers 1949 to June 1959 and July 1960 to February 1962. The asset cap uses a market value computed from primary figures: IBM's 1992 year-end share count (Form 10-K for 1993) times the 31 December 1992 close.

The Sao Paulo basket opens on 2 February 1968, the first weekly grid point of the Ibovespa series. Its market-value cap remains open pending an exchange-specific observation. The IFC country total includes other Brazilian exchanges. Bombay uses the IFC's 1990 BSE figure.

London models buyer stamp duty. Tokyo models customer sales tax from August 1953. The available schedules exclude full broker charges in both venues. For New York in 1964–74 the model divides the exchange-wide effective commission between both sides. Other New York years, Tokyo before August 1953, Bombay, Johannesburg and Sao Paulo use the provisional rates marked in the catalogue.

General Electric and Ford follow New York between their own year-end closes: 1948 to 1984 and 29 November 1985 from the *Bank and Quotation Record* on FRASER, 1985 to 1992 from the first *Financial Times* or *International Herald Tribune* of the following year. Neither has a close for the end of 1965 (the issue prints only the last day's range), so 1964 to 1966 is one stretch. Four of Ford's closes are marked uncertain by a fraction of a point. Ford's listing day was not found in the pages read: the pack uses 12 March 1956, the earliest day of sale in the yearly table. No company share but IBM has a sourced market value, so none of them has a cap of its own yet. The newspaper ranges of 1986 to 1991 are twelve-month ranges, taken as restated for the year's splits by the newspaper.

The six shares of pack 4.0 follow the same sources. No close was found for the end of 1965 for any of them. These closes are read from blurred or doubtful print: General Motors 1982, 1985 and 1987, Exxon 1988, Chrysler 1988, Pan American 1984, 1985, 1989 and 24 September 1991 (5/8; 3/8 cannot be ruled out), Anaconda 1958 (60 3/4 or 60 3/8). United Fruit's close for 1951 is printed as 53 5/8, against the issue's own range; 63 5/8 is used. The day of Pan American's split of 1967 is inferred. Exxon's rights of November 1957, worth about 0.3 percent, are left out, and so are its ranges of 1976 and 1981, which mix old and new shares. Small stock dividends after 1961 were looked for and not found, which does not prove there were none. The clause of Pan American's final plan on the common stock was not found.

The alternate-history shock sizes remain proposals. Source and rights notes are recorded in the catalogue.
