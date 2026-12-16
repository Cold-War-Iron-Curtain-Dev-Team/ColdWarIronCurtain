# Economy accounting checks

## What Finance shows

CWIC stores cash, GDP, debt and payments in billions of domestic treasury units. A display in millions multiplies the raw number by 1,000. The stock and venture ledgers price transactions in thousandths of a treasury unit. Each keeps its own fractional change. Neither ledger should cause an automatic loan to buy an asset.

| Quantity | Meaning |
| --- | --- |
| `IncomeCheck` | Monthly operating income at the current policy settings, before principal and interest |
| `display_balance` | Live operating income less the next scheduled principal and interest |
| `cwic_settled_operating` | Operating income booked at the last monthly close |
| `currentDebtPayments` | Principal and interest paid at that close |
| `cwic_monthly_balance` | Settled operating income less those payments, before financing |
| `pulse_deficit` | Cash shortfall requiring automatic borrowing after applying available cash |
| `currentDebt` | Outstanding principal across the active contracts |

A country with 5B of cash and a 2B loss after debt service has 3B left and no borrowing need. With only 1B of cash, the same loss requires 1B of new principal. Fiscal crisis thresholds use that need times 12 divided by positive GDP. The interest indicator uses interest alone.

A standard loan charges interest on the balance remaining after the principal installment. The annual rate in the offer is in percentage points. The contract stores a fraction. The next payment is the smaller of the outstanding principal and the scheduled installment, plus interest on the remainder at one twelfth of the annual rate. At least one unit of engine precision goes toward positive principal.

## Offline regression suite

Run from the repository root with Python 3.9.

```powershell
py -3.9 -B -m unittest discover -s _tools/economy_check
py -3.9 -B -m unittest discover -s _tools/stock_market
py -3.9 -B -m unittest discover -s _tools/venture_capital
```

The accounting tests execute selected shipped effects through the stock fixed-point fixture. The venture campaign fixture uses Python numbers. Engine parsing, rendering, on-action order and save persistence require separate game checks.

## Performance regressions

Keep the daily, weekly, monthly and quarterly schedules intact when comparing script costs. The offline suites cover the following boundaries.

- Trade combines all three import rates before rounding, then reads the live factory count after an offsite adjustment.
- Only the monthly payment loop normalizes exhausted balances before calling `cwic_finish_monthly_debt`. Debt transfers and relief still need the full cleanup pass.
- Portfolio totals use the unrounded row marks. A call and put can share distribution inputs for one strike and expiry. Weekend orders require fresh prices at settlement.
- A venture position's previous registry index is a hint. Check the current quarter's issue ID before using it, including after exits or a change in registration order.

For timing, put renamed copies of the original effects in a disposable overlay. Warm up the same inputs and alternate batches of original and revised calls within one game tick. Compare the returned fields as well as elapsed times. Include short loan books, a long book, a missing lender and a paid-off row. Measure campaign pacing separately because repeated calls to a single effect exclude the rest of the simulation.

## Native monthly observations

Use a disposable profile and a separate test overlay. Set the global flag `cwic_ft_obs_enabled` at startup and run through at least three closes for each bookmark to cover cached AI months. Save and exit, preserve the first log, then reload the same save with the same mod names and run past another close. Pass consecutive log segments of one campaign in chronological order.

```powershell
py -3.9 -B _tools/economy_check/check_snapshots.py --strict --check-quotes first.log reloaded.log
```

The checker reconciles trade, operating flows, principal, interest, automatic borrowing, IMF tranches, inherited debt and reserve drains. It compares every continuous opening with the preceding close and the recorded changes between pulses. Transactions between pulses can change the opening balance. `--strict` fails if the monthly pulse itself leaves an unexplained cash, debt or reserve change. `--check-quotes` also requires complete, identical world prices and sold ratios for each good within a month.

For historical logs with just two coal quantities, use `--legacy-coal` without `--check-quotes`. The report counts partially verifiable totals. When coal traded, those logs only establish a lower bound for the raw-resource totals.
