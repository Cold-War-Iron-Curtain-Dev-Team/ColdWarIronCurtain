# Venture IPOs on the CWIC exchanges

## How to play

In Finance, the left heading on the quote list cycles through all venues, recent issues and the six exchanges. The **IPOs** button shows the last 13 market weeks, newest first. Click again to restore the full list. A plus sign marks news in the past seven days. The tooltip names the latest company and the number of issues in its session. Workbench also prints the notice on the wire.

Select a company for its home, sector and assigned exchange. The selected-name tooltip gives the listing date and origin. On the IBM 650 use the display tooltip. Its printer remains read-only. An empty filter leaves the existing ticket selected. Check its name before placing an order.

In either Workbench look, **Venture → Funds** shows the recent total and the New York and London windows. Hover over a name in **Companies** for its intended venue. **Hubs** shows the default venue for each hub. **Decisions** shows the terms of a pending government sale. A marked exit in **Record** opens the quote for that company. The Venture tab returns to the Record. A stock bought from that ticket is a separate treasury investment.

## Coverage and evidence

[issuers.csv](data/issuers.csv) is the source ledger. Read the evidence column alongside each link. For an unresolved row the link is a research lead only.

| Evidence | Count | Calendar policy |
| --- | ---: | --- |
| listing | 56 | Use a documented day for the issue or start of trading. |
| offer | 17 | Use the [University of Florida IPO dataset](https://site.warrington.ufl.edu/ritter/files/IPO-age.xlsx) offer day. It can differ from the first exchange trade. See the [dataset notes](https://site.warrington.ufl.edu/ritter/files/founding-dates.pdf). |
| partial | 11 | Cambridge Instruments, Wipro and Plessey were public before 1949. Seed them as existing shares. The other eight have no scheduled day. |
| unresolved | 13 | No automatic listing. Retain venture eligibility where applicable. |
| private | 14 | No documented public issue in the campaign. |
| later | 12 | The historical issue is outside the 2004 horizon. |

Of 135 named opportunities, nine are covert. Deal 10 is a fund, 78 is a network and 83 finances a programme of Ericsson (77). That leaves **123 issuer identities**. Eight existing-company or project deals cannot cause another flotation. The other 115 can list through a completed campaign IPO while private. The 24 repeatable archetypes can still pay out under VC rules and do not create share IDs.

The calendar has 76 entries, including five pre-1949 companies. A late start seeds earlier issues without sending notices or reconstructing pre-start prices. The 21 remaining partial or unresolved dates are a research gap. Do not substitute January 1, a founding day, an SEC filing date or a later cross-listing. BBN has only year-level evidence for its earlier float. Its ARPANET project cannot open trading.

Baidu and Ferranti keep IDs 52 and 64. Tencent and Plessey use 249 and 250. The calendar follows [Tencent’s 2004 listing](https://www.tencent.com/en-us/articles/1600069.html) and leaves [Baidu’s later issue](https://ir.baidu.com/shareholder-services/investor-faqs) outside the campaign. [Sony](https://www.sony.com/en/SonyInfo/IR/stock/information.html) opens in 1958 independently of its 1962 project. SAP can be a venture or a project depending on whether it is already public when funded.

## Venue assignments

Home is the original VC hub country. The assigned market supplies prices, fees, capital controls, shocks and closures. A venue can represent more than one real exchange.

| Default market | Home hubs |
| --- | --- |
| New York | United States, Israel, Canada |
| London | United Kingdom, West Germany, France, Sweden, Finland |
| Tokyo | Japan, Taiwan, mainland China, South Korea, Singapore |
| Bombay | India |
| São Paulo | Brazil |
| Johannesburg | Existing basket, no matching VC hub in this pack |

Check Point, Business Objects, QIAGEN, Dassault Systèmes, ILOG, Genset, Sohu, OpenText, Creative and Chartered use New York as their overseas venue. A modeled home market takes priority. [issuers.py](issuers.py) holds the hub mapping and company exceptions.

## Execution and accounting

1. The market synchronizes the issuer arrays, activates core quotes and checks host conditions before opening scheduled issues. A sorted cursor advances once. A retry list holds only companies blocked by a closed or unpriced venue. Backing received during the wait takes precedence.
2. A named investment claims the issuer for the campaign. Its calendar date can no longer force an IPO. Each quarter the VC registry draws one outcome per company, then prices each investor’s stake. A takeover or write-off keeps the historical listing suppressed. Rescue restores a failed company to backed status.
3. The first completed IPO sale seeds a single quote and puts the company in the trading list. Other holders settle their own offers, including the existing one-quarter gamble of 70% or 130%. If a venue closes before the first sale, that sale is cancelled and the holding returns to quarterly resolution. Once public, later sellers can receive their agreed cash without reopening the listing.
4. Existing VC settlement distributes cash. The stock side creates no treasury holdings. A completed project uses its cash valuation without a takeover vote or duplicate IPO. Later mergers, bankruptcies, buyouts and delistings are outside this implementation.

The state array uses the permanent zero-based stock slot. States 0 through 6 mean private, backed, offered, public, acquired, failed and queued. Origin 1 is historical and 2 is a completed VC sale. The first nine market slots and constants are unchanged. Issuers occupy 9–131, with one-based public IDs 10–132. The slots behind them, from 132, belong to later shares with a price record. Append new identities at the next free slot and retain existing keys. See [the in-game API](CONTENT_API.md) for metadata and ordinary orders. The local `/v1/issuers` endpoint describes the registry independently of any save.

## Pricing and the IPO window

Each quarterly window uses two completed weekly closes 13 weeks apart. Until both are available the score is zero. Divide the fractional return by the greater of 0.05 and 3.60555 times the basket’s weekly sigma. Clamp the result to −2 through +2. IPO probability scales by 1 + 0.15 times the score and proceeds by 1 + 0.075 times the score. At the extremes the factors are 0.70–1.30 and 0.85–1.15. A closed venue has zero IPO probability. Takeover probability remains available and the six-year resolution rule uses an acquisition for a strong company unable to float.

A new issue starts at 100 index points. Its benchmark is the venue level times one plus the venue deviation, relative to that value on opening. Each share has independent seeded daily and weekly moves and a design volatility of 3% weekly. The standard engine applies host growth and shock factors once. The historical-path rule removes random deviations. The VC treasury conversion continues after week 2477. Prices are simulated through 2004. The original sourced observations still end in 1992.

Daily pricing and AI selection use the active list. The weekly archive stores listed company closes even without a holder. Each issuer starts at its own archive offset. Pre-listing weeks produce no issuer observations. The comparison retains all original rows and adds issuers with a record for that week.

## Offline comparison

Run `py -3.9 -B _tools/stock_market/ipo_runs.py --seeds 500`. Each row pairs the same 500 VC seeds before and after the exchange adjustment. The model uses private managers, home-only mandates, unconstrained cash, the same deal pack and one shared exchange path with seed 931. Each sponsor is modeled separately. The comparison excludes sponsor budgets, player responses and multi-fund interactions. MOIC includes unsold marks.

| Bookmark and sponsor | Mean MOIC before → after | Mean named IPO exits before → after | Mean total IPO exits before → after |
| --- | ---: | ---: | ---: |
| 1949 USA | 2.680 → 2.742 | 11.754 → 10.728 | 32.768 → 32.212 |
| 1949 UK | 2.013 → 2.032 | 1.700 → 1.374 | 17.162 → 16.906 |
| 1980 USA | 2.995 → 2.955 | 5.196 → 5.224 | 9.312 → 9.174 |
| 1980 UK | 2.273 → 2.274 | 0.946 → 0.944 | 4.926 → 4.886 |

A 52-week Python pricing pass starting 7 January 1980 produced 468 weekly records in 0.028 s with the original universe, 1,278 in 0.079 s with the calendar and 6,864 in 0.299 s with all 132 slots forced active. These one-run timings vary by machine. They do not measure the HOI4 interpreter, UI, logging or saved file size.

## Contributor handoff

Edit the CSV, VC data, templates and generator sources. Keep the hand-written IPO, screen, pricing and settlement effects synchronized with the reference and fixtures. The controls for both Workbench looks share one layout. The ledger is hand-authored. The 650 uses its own generator.

```powershell
py -3.9 -B _tools/venture_capital/build_vc.py
py -3.9 -B _tools/venture_capital/build_vehicles.py
py -3.9 -B _tools/stock_market/build_baselines.py
py -3.9 -B _tools/stock_market/build_baselines.py --check
py -3.9 -B _tools/stock_market/lint.py
py -3.9 -B -m unittest discover -s _tools/stock_market
py -3.9 -B -m unittest discover -s _tools/venture_capital
py -3.9 -B _tools/gui_preview/render_stock_screen.py _local/ipo-preview --style wb2 --vc-scenario ipo
py -3.9 -B _tools/stock_market/fixture.py write _local/ipo-fixture
```

## Prioritized next checks

1. **Native acceptance.** Use disposable fresh campaigns for an authorized playtest. The fixture rewrites campaign state. Part K exercises both bookmark dates and repeated sale callbacks. Run the fixture checker on the game log. Separately try one historical opening, a closed exchange, a campaign sale, a second sponsor waiting, a weekend buy, a sale and options. Save before the first sale and again after it. Reload each and verify the issuer cursor, quote, opening date, history offset, order queue and number of cash credits. Old saves lack reliable records of earlier VC failures.
2. **UI and cost.** Inspect the four looks at supported resolutions, the VC Record round trip and long lists. Compare daily tick time, weekly game-log size and save growth in 1949, 1980 and 2004. Offline previews use sample VC holdings and cannot establish native click handling.
3. **Source work.** Resolve incomplete IPO dates, distinguish first trades from offer days and verify pre-campaign status before changing any route. Keep each row’s citation with its evidence.
4. **Separate corporate actions.** Define treatment of open orders, options, holdings, cash, archival prices and competing campaign outcomes before adding mergers or delistings.
