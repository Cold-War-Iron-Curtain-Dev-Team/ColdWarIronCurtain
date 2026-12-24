# CWIC stock market content API v1

Use these country-scope **scripted effects and triggers** from a focus, event, decision or another CWIC mechanic. The country in scope is the investor. For a host shock it is the country whose listings move. This API runs inside HOI4 and needs no local server.

Start with a preview. The following is a complete effect block for a focus reward that buys IBM only when the order can execute today.

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }
set_temp_variable = { cwic_stock_api_lots = 2 }
cwic_stock_api_preview_order = yes
if = {
    limit = { check_variable = { cwic_stock_api_result = constant:cwic_stock_result.bought } }
    cwic_stock_api_submit_order = yes
}
~~~

Set arguments directly before use. An effect and its caller share temporary variables within the same execution. Set them again in a new trigger, delayed event or decision. In particular, supply **both** shock changes every time, including zero for an unused change. Only the documented outputs of the latest call are meaningful. Copy any result you need before making a second call.

## Identifiers and units

| Use this constant for `cwic_stock_api_asset` | Listing | Host |
| --- | --- | --- |
| `constant:cwic_stock_id.nyse` | New York exchange basket | USA |
| `constant:cwic_stock_id.tokyo` | Tokyo exchange basket | JAP |
| `constant:cwic_stock_id.ibm` | IBM common stock | USA |
| `constant:cwic_stock_id.london` | London exchange basket | ENG |
| `constant:cwic_stock_id.bombay` | Bombay exchange basket | RAJ |
| `constant:cwic_stock_id.johannesburg` | Johannesburg exchange basket | SAF |
| `constant:cwic_stock_id.saopaulo` | Sao Paulo exchange basket | BRA |
| `constant:cwic_stock_id.ge` | General Electric common stock | USA |
| `constant:cwic_stock_id.ford` | Ford common stock (from 1956) | USA |
| `constant:cwic_stock_id.gm` | General Motors common stock | USA |
| `constant:cwic_stock_id.exxon` | Standard Oil (N.J.), from November 1972 Exxon | USA |
| `constant:cwic_stock_id.chrysler` | Chrysler common stock | USA |
| `constant:cwic_stock_id.panam` | Pan American common stock (to September 1991) | USA |
| `constant:cwic_stock_id.unitedfruit` | United Fruit common stock (to June 1970) | USA |
| `constant:cwic_stock_id.anaconda` | Anaconda common stock (to January 1977) | USA |

A share whose listing has ended answers like one that has not opened: result 16, unlisted.

- IDs start at 1. Zero is invalid. The compiler maps each ID to its stable save slot plus one. A screen row can change as listings open.
- Money uses CWIC treasury **billions**, the same unit as `currentMoney`. A negative cash change is a payment. A positive change is a receipt. Totals use full internal precision before conversion, so displayed parts can differ slightly from a displayed total.
- Prices and strikes use index points. Values ending in `_pct` are percentages, so -12.5 means a fall of 12.5%. Shock arguments use signed fractions, so -0.125 requests a negative 12.5% intervention.
- Every public effect sets `cwic_stock_api_ok` and `cwic_stock_api_result`. The first is 1 for successful calls. A successful receipt **read** may report an earlier refusal. Use `cwic_stock_api_executed` for an actual fill and `cwic_stock_api_pending` for an outstanding order. Neither is set by a preview.
- A disabled market, a disabled economy or a market still starting up returns a failure. Keep a fallback for required campaign progression. Reads never open Finance, allocate a position or update saved marks.

## Trigger reference

In the tables below every argument and output uses the `cwic_stock_api_` prefix. For example, `asset` means `cwic_stock_api_asset`. Invoke each trigger with `= yes` in country scope.

| Trigger | Inputs | True when |
| --- | --- | --- |
| `cwic_stock_api_ready` | None | Both rules allow the market, engine 3 has started, and the catalogue and conversion rate are available. |
| `cwic_stock_api_is_listed` | asset | A valid listing has a positive quote. |
| `cwic_stock_api_venue_open` | asset | Its host exists and has not capitulated. The venue can be healthy on a weekend. |
| `cwic_stock_api_trading_open` | asset | A healthy listing is on a trading weekday. |
| `cwic_stock_api_host_has_listings` | None | The scoped country hosts a quoted asset. |
| `cwic_stock_api_has_position` | asset | The government holds at least one lot. |
| `cwic_stock_api_has_minimum_lots` | asset, min_lots | It holds at least this positive whole number of lots. |
| `cwic_stock_api_has_portfolio` | None | The government holds shares or open options. |
| `cwic_stock_api_has_options` | None | The government has open options. |
| `cwic_stock_api_has_pending_order` | asset | Any order is pending on the asset, including a manual one. |
| `cwic_stock_api_can_submit_order` | asset, lots | The investor, listing, quantity, holdings and queue permit submission. Check a preview for cash, fees and caps. |
| `cwic_stock_api_price_above` | asset, threshold | Today's price is strictly higher than the threshold in points. |
| `cwic_stock_api_price_below` | asset, threshold | Today's price is strictly lower than the threshold in points. |

### Venture issuers

The nine original constants retain their values. The additional names in
`CWIC_Stock_Market_API.txt` follow the permanent keys in [issuers.csv](data/issuers.csv).
Set `cwic_stock_api_asset` and call the effect `cwic_stock_api_read_issuer = yes`.
It accepts private and public issuer IDs. Code 15 means the ID does not identify an issuer.
Read the temporary outputs immediately. The prefix is `cwic_stock_api_`.

* `deal` is the primary historical VC deal ID. `home` and `host` identify the company's home and the exchange country.
* `listed` marks a completed listing. `open` reports venue availability independently of the weekday.
* `listing_day` uses the stock calendar's zero-based ordinal. Zero denotes an unknown pre-campaign date or no listing.
* `origin` is 0 before trading, 1 for the historical calendar and 2 for a completed campaign IPO.
* `ipo_signal` is the quarterly market score from -2 to +2. Prices are simulated. Use normal order effects after listing.

A prerequisite for a government stake can go directly inside `available` or `limit`.

~~~hoi4-trigger
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }
set_temp_variable = { cwic_stock_api_min_lots = 10 }
cwic_stock_api_has_minimum_lots = yes
~~~

## Read effects

Call effects in an effect block, then test the results in an `if` limit. Use the triggers above directly in prerequisites. These calls never expose the current week's future close or the random generator state.

| Effect | Inputs | Outputs in addition to status |
| --- | --- | --- |
| `cwic_stock_api_read_asset` | asset | `listed`, `host` (country reference), `open` (venue status), `price`, `prior_close`, `week_change_pct`, `volatility_pct` (weekly), `buy_fee_pct`, `sell_fee_pct` (for the calling country: a holder from abroad pays 15 points more to sell while the host holds heavy capital controls), `float_limit` and `float_room` in lots. Both float outputs are -1 when there is no sourced cap. |
| `cwic_stock_api_read_history` | asset, weeks_ago | `observed`, `date` (game date of the last session), `close`, `return_pct`. Zero weeks ago is the newest completed archive week and one is the previous week. Negative, fractional, pre-listing and missing observations return code 20. |
| `cwic_stock_api_read_position` | asset | `held` in lots, `position_cost`, `position_value`, `position_gain` and signed `pending_lots` for any queued order on this asset. |
| `cwic_stock_api_read_portfolio` | None | Government totals below. Empty books return zero holdings. |

The portfolio includes `stock_lots`, `stock_value`, `stock_cost`, `option_contracts`, `option_value` and `option_cost`. Option value uses today's contract pricing. The contract count sums quantities across open positions. Venture capital is accounted for separately.

Combined outputs are `total_value`, `total_cost`, `unrealised`, `realised` and `fees`. Costs include purchase commissions. The investment ceiling counts shares and option premiums at cost. `gdp_limit` and `gdp_room` return zero when GDP is missing or nonpositive. This blocks purchases, including queued purchases at execution. Sales remain available. `gdp_used_pct` measures the percentage of the ceiling used, returning zero without a ceiling.

## Trading

Set `asset` and signed `lots` before `cwic_stock_api_preview_order` or `cwic_stock_api_submit_order`. Use 1 to 1,000 whole lots to buy, or -1 to -1,000 to sell. A preview never spends money. A submission rechecks the order using the normal treasury, commission, carry, 9,000-unit gross order limit, 10% GDP cap and any asset cap. A defaulted government can sell its existing holdings. Players-only mode blocks AI submissions. Orders cannot open a loan.

| Effect | Meaning of the result |
| --- | --- |
| `cwic_stock_api_preview_order` | Today's estimate. A weekend preview returns `queued` when eligible, `will_queue = 1` and the current pricing outcome in `quote_result`. The eventual opening quote and available cash can change. |
| `cwic_stock_api_submit_order` | The immediate execution result, a refusal or `queued`. A queue reserves no cash. A failed eligibility check leaves the last accepted receipt intact. |
| `cwic_stock_api_read_order` | Set only `asset`. Reads the most recent API submission to reach the order engine for that country and asset, including settlement or withdrawal. Later manual and AI trades leave this receipt intact. A newer accepted API order replaces it. |

The shared order outputs are `order_lots` (signed), `quantity` (absolute), `order_price`, `commission`, `cash_change` and `order_date` (game date). Prices, fees and cash transfers on queued or unsuccessful receipts are zero. Preview calculations are indicative, including when an order is unaffordable. Only act on confirmed fills. The existing cancellation action withdraws all queued orders.

### Result constants

Use `constant:cwic_stock_result.` followed by the name below. Codes 11 and 12 belong to the private options system.

| Code | Name | Meaning |
| ---: | --- | --- |
| 0 | success | Successful non-order read or intervention. |
| 1 | bought | Bought, or would buy in a weekday preview. |
| 2 | no_cash | Insufficient available treasury funds. |
| 3 | in_default | Purchases blocked by default. |
| 4 | venue_closed | Host unavailable at execution. |
| 5 | no_lots | Insufficient holdings. |
| 6 | sold | Sold, or would sell in a weekday preview. |
| 7 | gdp_cap | Country investment ceiling exceeded. |
| 8 | float_cap | Aggregate asset ceiling exceeded. |
| 9 | invalid_size | Invalid quantity or excessive gross amount. |
| 10 | withdrawn | Queued order cancelled. |
| 13 | disabled | Market or economy disabled. |
| 14 | unready | Engine, conversion or intervention arrays unavailable. |
| 15 | invalid_asset | Invalid or missing public asset ID. |
| 16 | unlisted | Known asset without a current listing. |
| 17 | duplicate | A pending order already occupies that asset. |
| 18 | ai_blocked | The AI trading rule prevents this order. |
| 19 | queued | Awaiting the next opening, or would queue in a preview. |
| 20 | no_observation | Requested week unavailable. |
| 21 | no_order | No API receipt for this asset. |
| 22 | invalid_shock | Both changes are zero or a change is outside the supported range. |
| 23 | no_targets | No quoted listings in the requested group. |

## Market interventions

Use `cwic_stock_api_shock_asset` with `asset` for one listing, `cwic_stock_api_shock_host` for all listings hosted by the scoped country, or `cwic_stock_api_shock_global` for every quoted asset. The result `affected` counts the selected listings at call time. A US host intervention includes the NYSE basket and every New York share. A later listing receives no earlier intervention.

Each call takes `temporary_change` from -0.9 through 9 and `lasting_change` from -0.95 through 19. The former adds to the passing factor. The latter multiplies the lasting factor by one plus the change. Both can be negative or positive. These are inputs to pricing, never a promise of an exact percentage change in today's quote.

The next weekly step decays the old temporary factor by 4%, checks automatic shocks, applies queued changes once, then clamps the factors and computes the weekly target. Fresh temporary effects first decay in the following week. Multiple temporary changes add and lasting factors compound. Extreme pending multipliers are bounded to 0.0025 through 400 before use. The final factors retain the engine's limits. The Historical Record rule permits these campaign interventions.

Default, capitulation and world war already have built-in reactions. Avoid applying a second reaction to the same event. A global intervention should run **once** from one country. Guard repeatable events with an appropriate content flag.

## Cookbook

Each snippet belongs in a country effect unless labelled as a trigger. The sample flags stand in for your own rewards or follow-up events. Set your own one-time guards for repeatable decisions. All examples below are exercised by the offline script tests and have no campaign callers.

### 1. Government investment programme

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.london }
set_temp_variable = { cwic_stock_api_lots = 5 }
cwic_stock_api_submit_order = yes
~~~

### 2. Strategic investment with a confirmed purchase

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }
set_temp_variable = { cwic_stock_api_lots = 10 }
cwic_stock_api_submit_order = yes
if = {
    limit = { check_variable = { cwic_stock_api_executed = 1 } }
    set_country_flag = example_stake_acquired
}
~~~

### 3. Emergency liquidation

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }
set_temp_variable = { cwic_stock_api_min_lots = 5 }
if = {
    limit = { cwic_stock_api_has_minimum_lots = yes }
    set_temp_variable = { cwic_stock_api_lots = -5 }
    cwic_stock_api_submit_order = yes
}
~~~

### 4. A temporary New York panic

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.nyse }
set_temp_variable = { cwic_stock_api_temporary_change = -0.20 }
set_temp_variable = { cwic_stock_api_lasting_change = 0 }
cwic_stock_api_shock_asset = yes
~~~

### 5. Financial liberalization in Japan

~~~hoi4
JAP = {
    set_temp_variable = { cwic_stock_api_temporary_change = 0.08 }
    set_temp_variable = { cwic_stock_api_lasting_change = 0.05 }
    cwic_stock_api_shock_host = yes
}
~~~

### 6. International recession

~~~hoi4
set_temp_variable = { cwic_stock_api_temporary_change = -0.25 }
set_temp_variable = { cwic_stock_api_lasting_change = -0.05 }
cwic_stock_api_shock_global = yes
~~~

### 7. Investor confidence

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.nyse }
cwic_stock_api_read_asset = yes
if = {
    limit = {
        check_variable = { cwic_stock_api_ok = 1 }
        check_variable = { cwic_stock_api_week_change_pct < -15 }
    }
    set_country_flag = example_confidence_crisis
}
~~~

### 8. Review combined exposure

~~~hoi4
cwic_stock_api_read_portfolio = yes
if = {
    limit = {
        check_variable = { cwic_stock_api_ok = 1 }
        check_variable = { cwic_stock_api_gdp_used_pct > 80 }
    }
    set_country_flag = example_review_investments
}
~~~

### 9. Respond to losses larger than one treasury billion

~~~hoi4
cwic_stock_api_read_portfolio = yes
if = {
    limit = {
        check_variable = { cwic_stock_api_ok = 1 }
        check_variable = { cwic_stock_api_unrealised < -1 }
    }
    set_country_flag = example_portfolio_losses
}
~~~

### 10. Compare the two most recent recorded weeks

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.london }
set_temp_variable = { cwic_stock_api_weeks_ago = 1 }
cwic_stock_api_read_history = yes
if = {
    limit = { check_variable = { cwic_stock_api_observed = 1 } }
    set_temp_variable = { example_previous = cwic_stock_api_close }
    set_temp_variable = { cwic_stock_api_weeks_ago = 0 }
    cwic_stock_api_read_history = yes
    if = {
        limit = {
            check_variable = { cwic_stock_api_observed = 1 }
            check_variable = { cwic_stock_api_close < example_previous }
        }
        set_country_flag = example_falling_market
    }
}
~~~

### 11. Submit at the weekend and check the result later

Run this once. Keep the asset's API receipt free of other scripted orders until the follow-up. The player can still cancel through Finance.

~~~hoi4
set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.bombay }
set_temp_variable = { cwic_stock_api_lots = 2 }
cwic_stock_api_submit_order = yes
if = {
    limit = { check_variable = { cwic_stock_api_pending = 1 } }
    set_country_flag = example_waiting_bombay
}
else_if = {
    limit = { check_variable = { cwic_stock_api_executed = 1 } }
    set_country_flag = example_bombay_filled
}
~~~

Use this in an existing country follow-up after the opening. If the order is still pending, check again on a later day. Clear the waiting flag on any final receipt so the reward fires once.

~~~hoi4
if = {
    limit = { has_country_flag = example_waiting_bombay }
    set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.bombay }
    cwic_stock_api_read_order = yes
    if = {
        limit = {
            check_variable = { cwic_stock_api_ok = 1 }
            check_variable = { cwic_stock_api_pending = 0 }
        }
        clr_country_flag = example_waiting_bombay
        if = {
            limit = { check_variable = { cwic_stock_api_result = constant:cwic_stock_result.bought } }
            set_country_flag = example_bombay_filled
        }
    }
}
~~~

### 12. Disabled simulation fallback

~~~hoi4
if = {
    limit = { cwic_stock_api_ready = yes }
    cwic_stock_api_read_portfolio = yes
}
else = {
    set_country_flag = example_non_market_route
}
~~~

## Adding another listing

1. Follow [the data pack instructions](README.md#adding-to-the-pack) for historical assets or [the issuer registry instructions](VENTURE_IPOS.md) for VC companies. Keep all existing slot numbers and public constants.
2. Rebuild with `py -3.9 -B _tools/stock_market/build_baselines.py`. Check the generated ID and localized asset name. Update this guide and extend the catalogue tests.
3. Run the generator check and both test suites below. Exercise the listing date, old saves, receipts and host shocks. Never write engine arrays, treasury balances, marks, saved prices or shock factors from country content.

## Verification

From the repository root, run the following offline checks.

~~~powershell
py -3.9 -B _tools/stock_market/build_baselines.py --check
py -3.9 -B -m unittest discover -s _tools/stock_market
py -3.9 -B -m unittest discover -s _tools/venture_capital
~~~

For native checks use [the disposable fixture](README.md#testing-in-the-game) after CWIC. Its ordinary run alters the test campaign permanently. Part I compares a Friday purchase, a weekend order, the opening, archive and two weekly pricing steps with the Python reference. With either simulation disabled, run a separate new test campaign and use `fixture.py check-disabled <game.log>`. Inspect the engine error log and English tooltips separately.

For persistence checks use a disposable campaign with the normal daily clock and the fixture's separate `write-reload` mode. Do not enable the fast-forward fixture alongside it.

- Begin in 1949 or 1980 as USA with both simulations enabled. Wait for the Saturday marker `CWIC_API_RELOAD;queued`. Save on that Saturday, exit the game, and load the save in a fresh process before advancing to Sunday. Keep the initial log separately. The queued purchase and IBM shock must remain pending. At the next opening check the `settled` line, then check the `following` line one week later. Run `py -3.9 -B _tools/stock_market/fixture.py check-reload <game.log>` on the fresh post-load log. It requires the Sunday pending marker and two Monday markers. Use a quiet week with no concurrent automatic US shocks or other IBM trades.
- Repeat from a **copy** of an existing engine-3 campaign saved before the API was installed. Record existing holdings, option contracts, commissions, cost, rounding carry and the latest archived week before loading. Check them after the first catalogue sync and before the fixture's weekend submission. Start with no open IBM order and enough cash and cap room for one lot.
- Keep normal saves, playsets and the player's original campaign separate. Offline tests and a generated test mod cannot establish native acceptance.
