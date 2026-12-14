# Venture capital, 1949–2004

Open **Finance → Venture** in either Workbench style. The **Venture Capital** decision opens the same terminal from the ledger. Both entry points share a portfolio.

## Running a fund

- **Deals** shows the current offers. Audit an issue for 15 political power or 5 with a qualifying network. An audit covers just that issue. Choose half, one or two times the displayed ticket. The treasury pays a 1.5% domestic or 2.5% foreign fee. The ceiling is 16 stakes and 3% of GDP at cost.
- **Holdings** shows the cost and current mark. Select the company name to visit its board. An up-round opens a one-quarter window to add half the current cost. A secondary sale returns 70% of the mark for Series B or later. Divesting a proprietary follows its own rules.
- **Hubs** shows the host's development and IPO count. A hub needs an eligible economy, the relevant territory and the opening date. The fund can invest abroad even if it has no home hub.
- **Boardroom** allows up to three managed stakes. Choose a company policy directly or call a hearing. The first opportunity arrives on taking a seat. A new opportunity can appear every four quarters. An unanswered vote expires next quarter. The number on the tab counts meetings and open exit offers.
- **Record** keeps the last 64 completed stakes, oldest first. Net gain includes the original fee. The total realised result continues beyond the visible history.

Each quarter starts at most two named offers. They last up to four quarters and close earlier at their historical deadline, host closure or company exit. The board reserves space for at least two short-lived generated offers when hosts are available. Multiple countries can subscribe to the same issue. Each country can sell its own stake independently.

A company has one quarterly outcome. A patient majority lowers failure and growth chances. A growth majority raises both. Voting weight comes from invested principal. Abstentions and ties leave the baseline unchanged. The six original interventions are for sole investors under automatic management. The first option leaves the matter to the directors without a treasury commitment.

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

## Authoring and compatibility

- [deals.json](data/deals.json) stores the original 85 named IDs, 48 additions in 201–248, and generated archetypes 101–124. Each new named company has a source link for its historical background. Offer dates are gameplay windows. Investment sizes, prospects, board discussions, policy choices and outcomes are fictional scenarios.
- [stories.json](data/stories.json) holds the 15 national paths, 12 recurring dilemmas and nine news reports. [build_stories.py](build_stories.py) selects 24 companies for dedicated hearings. All 48 have tailored decisions in the terminal. [boardroom.json](data/boardroom.json) supplies its English copy.
- [build_vc.py](build_vc.py) compiles the catalogue, events, host decisions, selectors and English text. The hand-written engine, syndicates and screen effects live in the mod's `common/scripted_effects` directory. The Workbench generator lives in [the stock market tools](../stock_market/build_workbench.py).
- Schema 2 extends the hub arrays and preserves the old cost, age, mark and realised totals. When several legacy positions in a named firm disagree, the oldest supplies the shared operating history on the next pulse. Legacy costs include fees because separate voting principal was unavailable. Legacy generated stakes receive separate serials. Old generated offers expire and refresh. The detailed closed history starts with the upgrade.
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

### Reference runs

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
