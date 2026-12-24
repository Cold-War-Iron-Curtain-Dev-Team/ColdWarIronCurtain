# CWIC banking and overseas investment

The confirmed delivery order is central banking followed by overseas project finance. The earlier "Integrate Market System" discussion proposed banking and customs and named three starting institutions. It gave no approved rules or balance values. **The implementation choices below are provisional for review.** The existing code supplies the four regimes, baseline banking simulation, lender schedules, and Japan's resource project rules. This work leaves customs, International Markets, country campaigns, and individual commercial-bank balance sheets outside the change.

## 1. Central banking

Open **Finance → Banking → Central Bank**. Japan sees the Bank of Japan, the USA the Federal Reserve System and the UK the Bank of England. France, West Germany and Switzerland have named authorities as well. Other countries see National Monetary Authority. These are national names for a shared rule set. A country changing regimes keeps its chosen policy settings.

| Regime | Economic axes | Normal rate | Normal reserves | Transmission |
| --- | --- | ---: | ---: | ---: |
| Command monobank | x below 7 | 2% | 15% | 0.25 |
| State-guided | x from 7 to below 13, or 13 to below 19 with y below 7 | 4.5% | 10% | 0.75 |
| Commercial | x from 13 to below 19 with y at least 7 | 4% | 8% | 1.00 |
| Traditional | missing x or x at least 19 | 6% | 12% | 0.40 |

- Change the policy rate by 0.5 percentage points (0.5–25%) or reserves by 2 points (2–30%). The instruments share a 90-day lock. The real rate subtracts annualized monthly inflation. Credit impulse updates at the financial close.
- New domestic offers use `max(0, Interest_Rate + (policy - normal rate) × transmission)`. The 5/10/15/20-year multipliers are 1, 1, 1.2 and 1.44. For example, a 6% baseline with commercial policy raised to 4.5% yields 6.5%, 6.5%, 7.8% and 9.36%. Reserve credit stays at 80% of baseline. Existing fixed contracts and foreign schedules keep their rates.
- The domestic ceiling is the existing office-park and technology base times `(100 - reserves) / (100 - normal reserves) × (1 - 0.15 × stress tier)`, with a $1B floor. Repricing may cap available funds. Only the monthly calculation replenishes them, at 6.5%, 5% or 3.5% of the adjusted pool based on the original $100B and $500B bands. The existing minimum-liquidity safeguard runs monthly.
- A changed rate, term, lender, amount or available limit refreshes a draft on confirmation. Review it and confirm again. A successful draw books once. Service pays principal first and then charges the remaining balance times annual interest divided by 12.

### Banking Sector and crisis support

The most severe matching row wins. Any one condition is sufficient.

| Tier | Capital ratio below | Bad loans at least | Liquidity below |
| --- | ---: | ---: | ---: |
| 1 · Strained | 8% | 8% | 12% |
| 2 · Credit crunch | 5% | 15% | 6% |
| 3 · Systemic crisis | 2% | 25% | 3% |

**Recapitalize** injects the smaller of 1% of deposits and $500B when stress is positive. The treasury must have more than the cost. This uses the elective spending path and cannot borrow. It adds capital, raises liquid reserves by the injection as a percentage of deposits and cuts non-performing loans by 1.5 points for a full injection. A smaller scripted payment scales this last benefit. Support has its own 90-day lock.

AI countries prioritize support in a crunch or crisis, then lower reserves if support is unavailable. In calmer conditions they raise rates above 0.5% monthly inflation. Healthy countries return gradually to normal below 0.4%. These thresholds and the reserve and stress response are tuning assumptions.

### Finance integration

`ic_financial_monthly_pulse` runs banking after income, borrowing and IMF processing. The startup hook seeds defaults. Newly formed countries initialize on opening Banking or at their first financial close. Existing initialized countries rebuild the new derived fields without clearing balances. The economy rule and `cwic_debug_skip_econ` gate banking. No campaign data or save conversion is required to initialize the new fields.

`IC_Loans_and_Interest_Rate_Effects.txt` shares current schedules across manual and automatic borrowing. The five arrays hold principal, installment, owner, lender status and annual fraction. Keep different maturities separate even when lender and rate match. Manual payoff and creditor relief return only principal to applicable credit lines. Default restructuring still halves each balance and installment. The reduction in principal after rounding is the amount released. For mismatched legacy columns, principal determines the number of rows. Extra tail entries are trimmed and absent fields are padded with zero. Ownerless balances count toward invalid debt removed. Domestic funds replenish separately. Bilateral statuses 11 and 12 stay separate from the banking catalog's slot 11 (national Exim). `currentDebtPayments`, `cwic_service_paid` and `cwic_monthly_balance` describe a closed month. `cwic_next_debt_service` and `display_balance` are projections.

## 2. Overseas project finance

1. Select a foreign state and choose **Invest** to open **Finance → Banking → Projects**. The host must own and control the site. Pick a state below development level 5. Food is available broadly. Other sectors require the matching resource on site.
2. Cycle the size, sector and private partner count. Review the public share, time and chance. Use **Propose** to send an offer. No cash moves. Every country can sponsor one project and host another at the same time.
3. The host receives a notification and opens **Banking → Incoming**. It may accept or decline before 30 days elapse. Acceptance rechecks the sponsor, state, route, offer identity, deadline and cash. Only then does the sponsor pay the public share once. The host pays nothing. Neither side incurs sovereign debt.
4. Check the Projects and Incoming pages for progress. At completion one roll determines success. The host receives development progress once, subject to the existing level cap. The sponsor receives a separate supply modifier for 1,825 days. Failure or cancellation after funding gives no refund. Losing ownership or control, annexation, bilateral war or an embargo ends the arrangement. An already granted development gain stays with the state.

| Size | Budget | Base days | Supply | Host progress |
| --- | ---: | ---: | ---: | ---: |
| Small | $50M | 180 | 1 | 5 |
| Standard | $150M | 360 | 3 | 10 |

Each of 1–4 private partners covers 20%, adds 45 days and improves the chance by 8 points. Starting chance is 55% plus the host assessment. The quote locks at proposal. With four partners a small food project costs the sponsor $10M (0.01 in treasury units), takes 360 days and has an 87% chance before host adjustments. The public share must be strictly below cash at proposal and acceptance. Sponsors in default or systemic crisis cannot underwrite new work.

AI hosts consider opinion (above −25) and room for development. Each healthy, funded, idle AI sponsor has one 10% opportunity per year to propose a small food project with two partners. This limits world scans and offers. The proposal, support and supply numbers need campaign balance testing.

### Japan and the shared quote

Japan keeps all 30 JRD missions, original interface, firms, host assessment, output bonuses, spending rules, 365-day refresh and original supply modifier. Only the arithmetic inside `jrd_quote` calls the general temporary-variable helper. Japan may still quote zero partners and use the helper with the economy disabled. General projects use their own slots, deadlines, outcome and modifier. The syndicate spread is informational. Neither a general project nor its quote creates a loan.

## 3. Domestic lending

Open **Finance → Banking → Lending** or **Decisions → Domestic Lending**. The Treasury and a partner institution lend to domestic firms. The U.S., U.K., Japan, France, West Germany and Switzerland each have two national programmes. Other countries have two general options. The screen tracks repayments, interest, losses and time to maturity. See [Domestic lending](LENDING.md) for the catalogue, historical sources, settlement rules, content hooks and test plan.

## Content author guide

Use country scope for the following effects in decisions, events and focuses. All public fields use temporary variables prefixed with `cwic_bank_api_`. Set inputs in the same effect chain and read the outputs immediately. A successful call sets `cwic_bank_api_ok = 1`. Quotes and status reads perform no campaign writes. The project and loan systems store their own persistent state. Do not edit their arrays or lifecycle fields from content.

### Read the sector and use the policy instruments

```text
cwic_bank_api_read_status = yes
if = {
    limit = {
        check_variable = { cwic_bank_api_ok = 1 }
        check_variable = { cwic_bank_api_stress_tier > 1 }
        cwic_bank_can_lower_reserve = yes
    }
    cwic_bank_click_reserve_down = yes
}
```

Status includes `regime`, `policy_rate`, `reserve_ratio`, `real_rate`, `deposits`, `credit`, `car_pct`, `npl_pct`, `liquidity_pct`, `stress_tier`, `rate_spread`, `domestic_apr`, `capacity_factor`, `available_liquidity`, `outcrowding_limit`, `policy_cooldown_day`, `support_day` and `support_cost`. Policy buttons use the same cooldown and bounds as the GUI. The internal step result is `cwic_bk_policy_ok`.

```text
# Example shock. NPL and liquidity use points. Capital uses relative percent.
set_temp_variable = { cwic_bank_api_npl_delta = 5 }
set_temp_variable = { cwic_bank_api_liq_delta = -3 }
set_temp_variable = { cwic_bank_api_cap_delta = -10 }
cwic_bank_api_apply_shock = yes

# Optional, separately funded response.
cwic_bank_api_read_status = yes
set_temp_variable = { cwic_bank_api_amount_b = cwic_bank_api_support_cost }
cwic_bank_api_recapitalize = yes
```

### Sponsor a project

The Projects and Incoming headings use the national development bank catalog entry. Provide an actual state scope for the target. This example starts in **state** scope with the sponsoring country as ROOT. It requests a quote, checks affordability and then sends an offer. Quoting alone ends before the `if` block.

```text
ROOT = {
    set_temp_variable = { cwic_bank_api_state = PREV }
    set_temp_variable = { cwic_bank_api_size = 1 }
    set_temp_variable = { cwic_bank_api_sector = 1 }
    set_temp_variable = { cwic_bank_api_partners = 4 }
    cwic_bank_api_quote_project = yes
    if = {
        limit = {
            check_variable = { cwic_bank_api_ok = 1 }
            check_variable = { currentMoney > cwic_bank_api_public_b }
        }
        cwic_bank_api_propose_project = yes
    }
}
```

Size 1 is small and size 2 is standard. Sector codes are 1 food (`rubber`), 2 petrochemicals (`oil`), 3 light metals (`aluminium`), 4 rare earth metals (`tungsten`), 5 construction metals (`steel`), 6 nuclear materiel (`chromium`) and 7 coal. A project quote returns `host`, `budget_m`, `base_term`, `host_score`, `supply`, `progress` and the syndicate fields below.

For arithmetic alone call `cwic_bank_api_quote_syndicate` with positive `budget_m` and `base_term`, plus `partners` and `host_score`. It rounds and clamps partners to 0–4. Outputs are `public_b` (billions), `public_m`, `private_m` (millions), `public_pct`, `private_pct`, `days`, `chance` and `spread_pct`. The worldwide proposal path requires an integer partner count from 1 through 4.

### Host review and lifecycle

In host scope call `cwic_bank_api_read_project` to get `sponsor`, `id`, `in_phase` and `in_due`. The same read returns the country's outgoing `phase`, `result`, `due`, `host` and `state`. Save the reviewed sponsor and serial together for delayed decisions. A later answer must refer to that exact pair. For example, after explicit host consent to a previously recorded offer, run the following in host scope.

```text
set_temp_variable = { cwic_bank_api_sponsor = my_reviewed_sponsor }
set_temp_variable = { cwic_bank_api_id = my_reviewed_serial }
set_temp_variable = { cwic_bank_api_accept = 1 }
cwic_bank_api_answer_project = yes
```

Use 0 to decline. Proposal and answer failures expose `reason` codes 1 unavailable sponsor, 2 invalid terms or site, 3 unavailable host or invalidated deal, 4 insufficient cash, 5 stale or invalid reply. A timely decline counts as a processed reply. A delayed notification itself cannot commit funds.

| Phase | Meaning of the saved day |
| --- | --- |
| 0 | Idle |
| 1 | First day a reply is too late |
| 2 | Single construction roll |
| 3 | End of deliveries |

The sponsor's daily hook compares absolute deadlines against `global.num_days`. It rechecks the bilateral route and ownership while active. Completion results are 1 declined, 2 expired, 3 invalidated, 4 failed and 5 delivery term completed. The host stores incoming terms separately from outgoing terms. A proposal has no reservation on cash. A failed funding recheck closes it.

## Files, generation and verification

- [banking.json](data/banking.json) holds names, defaults, regimes, thresholds, modifiers and the institution catalog. [build_banking.py](build_banking.py) writes the tables, modifier, startup hook, lending triggers and decisions, scripted localization and English text. Edit these sources and regenerate them together.
- [Banking engine](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Banking_Engine.txt) owns the monthly simulation, policy and syndicate math. [API](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Banking_API.txt) exposes sector reads, shocks, support and standalone quotes.
- [Project effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Banking_Projects.txt) own the project API, project sizes, lifecycle, AI and buttons. Matching files under `scripted_triggers`, `dynamic_modifiers` and `on_actions` gate the work and supply. The window is in `interface/CWIC_Banking_Screen.gui` and `common/scripted_guis/CWIC_Banking_Screen.txt`.
- [banking_reference.py](banking_reference.py) models banking in hundred-thousandths with truncation toward zero. [test_banking.py](test_banking.py) runs the shipped scripts against it. [test_projects.py](test_projects.py) exercises scripted effects with simulated country and map scopes, controlled rolls and a copy of persistent state. The Japan comparison covers 30 projects × 5 partner counts × 4 host scores.

Run from the repository root. The first command rewrites generated files and can be omitted for a read-only check.

```powershell
py -3.9 -B _tools/banking/build_banking.py
py -3.9 -B _tools/banking/build_banking.py --check
py -3.9 -B -m unittest discover -s _tools/banking -v
py -3.9 -B -m unittest discover -s _tools/economy_check -p test_accounting.py -k debt -k capacity -k different_schedules -k stale_quote -k emergency_borrowing -k creditor_specific -k domestic_spread -v
py -3.9 -B _tools/gui_preview/lint_fit.py CWIC_Banking_Screen.gui
```

### Native acceptance still required

1. Check the error log at startup and after two financial closes. Compare a fresh game with a pre-change save. Check that one close updates the banking simulation once, including months with cached AI inputs.
2. Open the six named authorities and a generic one. Verify Banking, Stock Market and Finance window switching at different UI scales. Verify that a rate change between quote and confirmation requires review and that an existing installment stays fixed.
3. Test a small country sending a four-partner food project and receiving an offer at the same time. Verify state-button placement, host notification and expiry. Try war, embargo, occupation, annexation, insufficient funds and a decline. Confirm neither treasury acquires debt.
4. Save and reload pending, funded and delivering projects. Verify one spend, one roll, one development gain and removal of only the temporary supply. Run a Japan mission in parallel and check company selection, original supply and refresh.
5. Repeat with the economy disabled and debug skipping enabled. Check AI frequency and world tick cost over several years. Offline fixtures cannot validate engine scope resolution, native rendering, multiplayer synchronization, save serialization or campaign balance.
