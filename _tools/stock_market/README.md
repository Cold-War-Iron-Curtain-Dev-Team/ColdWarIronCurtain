# CWIC historical market API

Run the following from the repository root with Python 3.9 or later. The server uses the standard library and listens on your computer's loopback interface. CWIC itself reads the compiled data pack and can run offline.

```powershell
py -3.9 _tools/stock_market/api.py
```

In a second PowerShell window, query the week of the May 1949 bookmark.

```powershell
$market = 'http://127.0.0.1:8765/v1'
(Invoke-RestMethod "$market/baselines?week_ending=1949-05-28").data
(Invoke-RestMethod "$market/listings?on=1949-05-16").data
(Invoke-RestMethod "$market/baselines?week_ending=1949-05-28&asset=sao-paulo-basket").data
```

| GET endpoint | Response |
| --- | --- |
| `/v1` | Routes, pack version and first covered campaign date |
| `/v1/catalog` | Stable asset IDs, game slots, venues, listing windows, series and source links |
| `/v1/listings?on=YYYY-MM-DD` | Listings eligible on that date. Opening dates are inclusive and an optional `until` date is exclusive. Campaign conditions such as capitulation can still suspend trading. |
| `/v1/baselines?week_ending=YYYY-MM-DD` | One input per distinct asset listed at Friday's close. Supply the Saturday that labels the source week. |
| `/v1/observations?series=sec-nyse-composite` | Original observations in date order. Optional `from` and `to` dates bound the range inclusively. Each row includes its bulletin source. |

Listings and baselines accept an optional `asset` filter, such as `&asset=ibm-common`. A known asset outside its listing window returns an empty list. An unknown asset, series or route returns HTTP 404. Invalid parameters, listing queries before coverage begins and non-Saturday week labels return HTTP 400. Each successful response includes `pack_version` and `data`.

## What a weekly result means

Pack 1949.2 has six exchange baskets and IBM common stock. New York, London, Bombay, Johannesburg, São Paulo and IBM are eligible from the catalogue's May 23, 1945 coverage boundary. Tokyo first opens on May 16, 1949. London, Bombay, Johannesburg and São Paulo each use a starting game valuation of 100 million dollars per lot. Venue names and country hosts are in the catalogue.

The SEC series has 39 consecutive weekly observations from April 9 through December 31, 1949. Each row preserves the published composite index level, signed percentage change and source page. The May 28 composite stood at 115.5 (−1.4%). The December 31 composite stood at 133.9 (+0.4%). New York and IBM use it as a comparable. [May observations](https://fraser.stlouisfed.org/files/docs/historical/sec/sec_statBulletin_1949v8n7.pdf#page=15) · [December observations](https://fraser.stlouisfed.org/files/docs/historical/sec/sec_statBulletin_1950v9n2.pdf#page=23) · [Source rights](https://fraser.stlouisfed.org/title/9137)

London, Bombay, Johannesburg, São Paulo and Tokyo use the campaign simulation. The UK series is quarterly, the Indian index uses monthly averages and the Tokyo yearbook reports monthly data. Nikkei has separate redistribution terms. [UK series](https://fred.stlouisfed.org/series/SPPUKQ) · [India survey](https://digitallibrary.un.org/record/3940156/files/Survey1949.pdf#page=165) · [Tokyo yearbook](https://www.toukei.metro.tokyo.lg.jp/tnenkan/1961/tn61qa0121.pdf#page=13) · [Nikkei terms](https://indexes.nikkei.co.jp/nkave/data/index.en.html)

The South African Reserve Bank's historical share-price tables give period averages. B3's downloadable quote history starts in 1986. Both venues appear in the 1949 catalogue with simulated weekly returns. [South African Reserve Bank tables](https://www.resbank.co.za/content/dam/sarb/publications/quarterly-bulletins/quarterly-bulletin-publications/1950/5376/03Statistical-tables---September-1950.pdf#page=9) · [B3 historical quotes](https://www.b3.com.br/en_us/market-data-and-indices/data-services/market-data/historical-data/equities/historical-quote-data/)

A direct IBM weekly return requires two verified closing prices for comparable share units. The monthly quotation record alone cannot establish that return. [Bank and Quotation Record](https://fraser.stlouisfed.org/title/bank-quotation-record-5571)

`basis` is `direct` for a matching asset series, `comparable` for a benchmark and `simulation` when CWIC must generate the return. Missing historical values are JSON `null`. A published flat week returns zero. The SEC index is measured in index points. The game applies its percentage change to the previous campaign quote, then applies the existing host-country adjustments and price rounding. Use `export_history.py` on an HOI4 text save to export the campaign history as UTF-8 CSV.

On the next market pulse, an older campaign gains the new slots while keeping its treasury, positions, queued orders and dated archive. If the campaign has already processed that day's market update, the new quotes appear on the next daily update. New basket records start with their first eligible completed week. The exporter reads both the original three-slot format and later catalogues.

## Updating the offline pack

Add sources, series and listing information to `data/catalog.json` and sourced observations to `data/weekly.csv`. Update the pack version when changing historical inputs. Preserve existing asset slots because campaign saves use them. For a new basket, append a consecutive slot, a unique UI key, its initial game valuation, a venue with a CWIC country tag, and its dated listing. Each playable asset currently has one open-ended listing with a single host. The build generates the quote setup, buy and sell decisions, localisation, order receipts, history bindings and weekly pricing effects. For listings present before the pilot's coverage, `from` is the first supported campaign date. Run the compiler and tests from the repository root.

```powershell
py -3.9 _tools/stock_market/build_baselines.py
py -3.9 _tools/stock_market/build_baselines.py --check
py -3.9 -m unittest discover -s _tools/stock_market
```
