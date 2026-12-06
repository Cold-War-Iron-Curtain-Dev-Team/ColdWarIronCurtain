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
```

| GET endpoint | Response |
| --- | --- |
| `/v1` | Routes, pack version and first covered campaign date |
| `/v1/catalog` | Stable asset IDs, game slots, venues, listing windows, series and source links |
| `/v1/listings?on=YYYY-MM-DD` | Pilot listings eligible on that date. Opening dates are inclusive and an optional `until` date is exclusive. Campaign conditions such as capitulation can still suspend trading. |
| `/v1/baselines?week_ending=YYYY-MM-DD` | One input per distinct asset listed at Friday's close. Supply the Saturday that labels the source week. |
| `/v1/observations?series=sec-nyse-composite` | Original observations in date order. Optional `from` and `to` dates bound the range inclusively. Each row includes its bulletin source. |

Listings and baselines accept an optional `asset` filter, such as `&asset=ibm-common`. A known asset outside its listing window returns an empty list. An unknown asset, series or route returns HTTP 404. Invalid parameters, listing queries before coverage begins and non-Saturday week labels return HTTP 400. Each successful response includes `pack_version` and `data`.

## What a weekly result means

The pilot covers three assets. New York and IBM are available from the start of catalogue coverage, May 23, 1945. Tokyo becomes eligible on May 16, 1949. The basket entries are CWIC instruments. The catalogue records each underlying asset separately from its venue.

The first pack contains 13 consecutive weekly observations from April 9 through July 2, 1949. Each row preserves the SEC's published composite index level and signed percentage change. For the week ending May 28, the composite was 115.5 and its published return was −1.4%. Both the NYSE basket and IBM use this series as a broad U.S. equity benchmark. An IBM observation would take precedence. Source references and FRASER's rights metadata are in the catalogue. [SEC July 1949 bulletin, printed page 13](https://fraser.stlouisfed.org/files/docs/historical/sec/sec_statBulletin_1949v8n7.pdf#page=15) · [FRASER publication record](https://fraser.stlouisfed.org/title/9137)

`basis` is `direct` for a matching asset series, `comparable` for a benchmark and `simulation` when CWIC must generate the return. Missing historical values are JSON `null`. A published flat week returns zero. The SEC index is measured in index points. The game applies its percentage change to the previous campaign quote, then applies the existing host-country adjustments and price rounding. Campaign history can be read from a text save with `export_history.py`.

## Updating the offline pack

Add sources, series and listing information to `data/catalog.json` and sourced observations to `data/weekly.csv`. Update the pack version when changing historical inputs. Preserve existing asset slots because campaign saves use them. Adding a new tradable asset also requires a game slot in CWIC's quote and order scripts. For listings present before the pilot's coverage, `from` is the first supported campaign date. Run the compiler and tests from the repository root.

```powershell
py -3.9 _tools/stock_market/build_baselines.py
py -3.9 _tools/stock_market/build_baselines.py --check
py -3.9 -m unittest discover -s _tools/stock_market
```
