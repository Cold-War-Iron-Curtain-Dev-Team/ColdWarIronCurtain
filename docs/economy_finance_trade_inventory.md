# Finance and Trade: caller inventory and migration order

`econ-ic-rework` · `46e4d32792` · static census baseline; production recorder documented below. **Start by capturing the existing close, not by matching sellers.** The native route, daily factory offset, monthly D valuation and household recipe are four different records. None identifies both a paid shipment and its final consumer. A shadow report can reconcile national totals now; it cannot infer bilateral settlement.

[Specification](economy_industrial_capacity_spec.md) · [Phase 1 formulas and observations](economy_phase_1_audit.md) · [Display contracts](economy_phase_1_5_handoff.md) · [Accounting and B1–B20 evidence](economy_phase_2_preparation.md)

Paths below `Cold War Iron Curtain/`. Under `common/`: E = scripted_effects, T = scripted_triggers, G = scripted_guis, O = on_actions, F = national_focus, D = decisions, M = dynamic_modifiers, I = ideas. Bare aliases in tables: **Budget** = `E/IncomeGenerator.txt`, **Market** = `E/IC_Trade_Scripted_Effects.txt`, **Goods** = `E/IC_Consumer_Goods.txt`, **Cash** = `E/IC_Economic_Scripted_Effects.txt`, **Loans** = `E/IC_Loans_and_Interest_Rate_Effects.txt`, **Content** = `E/IC_Financial_Scripted_Effects_for_Content.txt`. D in amounts = domestic raw money, X = raw reserves, CIC = civilian factories. No dollar conversion assumed.

## Literal census

References include definitions, checks, log strings and writes. Write rows are subsets (direct scalar mutations, including clamps and qualified targets). Columns after files split occurrences by folder; other includes triggers, diplomacy, ideas, on-actions and special projects. Counts are not transactions, active benefits or a number of edits. For example `resource_cost` also names project inputs. The five effects `cwic_change_money`, `cwic_take_loan`, `cwic_forgive_debt`, `cwic_add_consumer_industry`, `cwic_cg_grant_aid_shipment` each have one definition and respectively **1,395 / 77 / 7 / 92 / 71** literal `= yes` uses.

| Symbol | Kind | Hits | Files | Focus | Events | Decisions | Effects | GUI | History | Other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `CWIC_fx_reserves` | ref | 31 | 7 | 0 | 0 | 3 | 12 | 1 | 0 | 15 |
| `CWIC_fx_reserves` | write | 6 | 2 | 0 | 0 | 0 | 6 | 0 | 0 | 0 |
| `IncomeCheck` | ref | 39 | 11 | 0 | 0 | 0 | 10 | 1 | 0 | 28 |
| `IncomeCheck` | write | 4 | 3 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| `IncomeTotal` | ref | 20 | 3 | 0 | 0 | 0 | 19 | 0 | 0 | 1 |
| `IncomeTotal` | write | 14 | 2 | 0 | 0 | 0 | 14 | 0 | 0 | 0 |
| `add_loans_effect` | ref | 27 | 3 | 0 | 0 | 0 | 27 | 0 | 0 | 0 |
| `add_offsite_building` | ref | 551 | 173 | 341 | 25 | 7 | 5 | 2 | 5 | 166 |
| `automatic_loan_setting` | ref | 3 | 3 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| `cg_basic_coverage` | ref | 7 | 1 | 0 | 0 | 0 | 7 | 0 | 0 | 0 |
| `cg_basic_promised` | ref | 2 | 1 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `cic_to_overlord_factor` | ref | 10 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| `cic_to_target_factor` | ref | 510 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 510 |
| `consumer_goods_expected_value` | ref | 24 | 8 | 0 | 0 | 0 | 3 | 0 | 0 | 21 |
| `consumer_goods_factor` | ref | 1257 | 155 | 0 | 0 | 8 | 17 | 2 | 0 | 1230 |
| `create_import` | ref | 12 | 3 | 1 | 0 | 0 | 11 | 0 | 0 | 0 |
| `currentDebt` | ref | 32 | 14 | 0 | 1 | 0 | 23 | 3 | 0 | 5 |
| `currentDebt` | write | 19 | 9 | 0 | 1 | 0 | 15 | 3 | 0 | 0 |
| `currentMoney` | ref | 873 | 115 | 16 | 0 | 288 | 69 | 15 | 76 | 409 |
| `currentMoney` | write | 112 | 85 | 0 | 0 | 0 | 35 | 1 | 76 | 0 |
| `custom_expenses` | ref | 71 | 12 | 62 | 5 | 0 | 3 | 0 | 0 | 1 |
| `custom_expenses` | write | 67 | 10 | 62 | 5 | 0 | 0 | 0 | 0 | 0 |
| `custom_income` | ref | 4 | 2 | 3 | 0 | 0 | 1 | 0 | 0 | 0 |
| `custom_income` | write | 3 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| `cwic_add_consumer_industry` | ref | 93 | 38 | 90 | 2 | 0 | 1 | 0 | 0 | 0 |
| `cwic_auto_import_native` | ref | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `cwic_cg_auto_import` | ref | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `cwic_cg_ensure_office_parks` | ref | 6 | 6 | 3 | 0 | 2 | 1 | 0 | 0 | 0 |
| `cwic_cg_grant_aid_shipment` | ref | 72 | 29 | 55 | 15 | 1 | 1 | 0 | 0 | 0 |
| `cwic_cg_set_strategy` | ref | 17 | 11 | 5 | 0 | 7 | 1 | 4 | 0 | 0 |
| `cwic_cg_sync_trade_display` | ref | 3 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 1 |
| `cwic_change_money` | ref | 1396 | 111 | 248 | 34 | 213 | 494 | 8 | 0 | 399 |
| `cwic_clear_dead_country_arrays` | ref | 2 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| `cwic_compact_debt_arrays` | ref | 4 | 3 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| `cwic_economy_disabled` | ref | 60 | 22 | 12 | 8 | 3 | 22 | 4 | 0 | 11 |
| `cwic_economy_enabled` | ref | 58 | 23 | 6 | 2 | 10 | 15 | 10 | 0 | 15 |
| `cwic_forgive_debt` | ref | 8 | 5 | 6 | 0 | 0 | 1 | 0 | 0 | 1 |
| `cwic_import_bill_raw` | ref | 4 | 2 | 0 | 0 | 0 | 3 | 0 | 0 | 1 |
| `cwic_import_consumer_vehicles` | ref | 6 | 4 | 4 | 1 | 0 | 1 | 0 | 0 | 0 |
| `cwic_loan_lender` | ref | 32 | 21 | 10 | 20 | 0 | 2 | 0 | 0 | 0 |
| `cwic_money_print_large` | ref | 3 | 3 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| `cwic_money_print_medium` | ref | 3 | 3 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| `cwic_money_print_small` | ref | 3 | 3 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| `cwic_seed_starting_fx_balance` | ref | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `cwic_seed_starting_money` | ref | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `cwic_sync_native_embargo` | ref | 4 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 2 |
| `cwic_take_loan` | ref | 78 | 31 | 30 | 21 | 26 | 1 | 0 | 0 | 0 |
| `cwic_tn_export_civs` | ref | 9 | 2 | 0 | 0 | 0 | 9 | 0 | 0 | 0 |
| `cwic_tn_offsite` | ref | 5 | 2 | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| `cwic_transfer_state_debt` | ref | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `cwic_update_market_refunds` | ref | 4 | 3 | 0 | 1 | 0 | 3 | 0 | 0 | 0 |
| `cwic_update_true_factory_display` | ref | 3 | 2 | 0 | 1 | 0 | 2 | 0 | 0 | 0 |
| `debtInterestArray` | ref | 17 | 6 | 0 | 0 | 0 | 13 | 4 | 0 | 0 |
| `debtOwnerArray` | ref | 30 | 7 | 1 | 0 | 0 | 23 | 6 | 0 | 0 |
| `debtOwnerDomesticStatusArray` | ref | 39 | 6 | 0 | 0 | 0 | 36 | 3 | 0 | 0 |
| `debtPaymentArray` | ref | 44 | 9 | 0 | 1 | 0 | 40 | 3 | 0 | 0 |
| `debtTotalsArray` | ref | 57 | 9 | 2 | 2 | 0 | 43 | 10 | 0 | 0 |
| `display_balance` | ref | 14 | 7 | 0 | 0 | 0 | 8 | 2 | 0 | 4 |
| `display_balance` | write | 5 | 4 | 0 | 0 | 0 | 4 | 1 | 0 | 0 |
| `extra_trade_to_overlord_factor` | ref | 19 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 19 |
| `extra_trade_to_target_factor` | ref | 474 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 474 |
| `give_market_access` | ref | 9 | 3 | 8 | 1 | 0 | 0 | 0 | 0 | 0 |
| `give_resource_rights` | ref | 8 | 7 | 2 | 2 | 1 | 3 | 0 | 0 | 0 |
| `has_market_access_with` | ref | 2 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| `min_export` | ref | 30 | 15 | 0 | 0 | 0 | 8 | 0 | 0 | 22 |
| `overlord_trade_cost_factor` | ref | 22 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| `remove_resource_rights` | ref | 49 | 6 | 44 | 0 | 0 | 5 | 0 | 0 | 0 |
| `resource_cost` | ref | 70 | 5 | 0 | 0 | 0 | 8 | 0 | 0 | 62 |
| `resource_exported` | ref | 49 | 6 | 0 | 1 | 0 | 42 | 0 | 0 | 6 |
| `resource_imported` | ref | 50 | 6 | 0 | 1 | 0 | 43 | 0 | 0 | 6 |
| `trade_automation` | ref | 8 | 3 | 0 | 0 | 0 | 4 | 4 | 0 | 0 |
| `trade_cost_for_target_factor` | ref | 732 | 15 | 0 | 0 | 8 | 0 | 0 | 0 | 724 |
| `trade_embargo_check` | ref | 136 | 19 | 29 | 26 | 0 | 55 | 0 | 10 | 16 |
| `trade_income` | ref | 6 | 3 | 0 | 0 | 0 | 6 | 0 | 0 | 0 |

<details>
<summary>Reproduce counts or print every path:line for a symbol</summary>

From the mod root, run as Python 3 with no argument for totals or one symbol (e.g. `currentMoney`) for its complete literal index. Script text only; strip from first `#` on each line. Includes multiline operations; `ref` is not a read-only classification. Singletons and individual shock names omitted above. No claim of complete dynamic/meta expansion, indirect reachability, external overrides, engine-generated trades or exhaustive GUI/localisation strings. The tables group shared contracts; individual content terms, bookmark activation and live recipients still need review at migration. The workspace lookup of `ic_financial_monthly_pulse` also reported incomplete indexing; counts below the hood use files, not its usage limit.

```python
from pathlib import Path
import re, collections, sys
keys = r'''
currentMoney currentDebt CWIC_fx_reserves IncomeTotal IncomeCheck display_balance
custom_income custom_expenses debtTotalsArray debtPaymentArray debtInterestArray
cwic_change_money cwic_take_loan cwic_forgive_debt generate_reserve_debt
cwic_add_consumer_industry cwic_import_consumer_vehicles create_import
add_offsite_building cwic_tn_offsite resource_cost trade_income resource_import_bill
cwic_import_bill_raw trade_embargo_check trade_automation cwic_economy_enabled
cwic_economy_disabled cwic_cg_grant_aid_shipment cwic_cg_set_strategy
cwic_cg_ensure_office_parks cwic_trade_tier_calc cwic_transfer_state_debt
cwic_clear_dead_country_arrays automatic_loan_setting cwic_compact_debt_arrays
cwic_money_print_small cwic_money_print_medium cwic_money_print_large min_export
extra_trade_to_overlord_factor extra_trade_to_target_factor trade_cost_for_target_factor
trade_cost_for_overlord_factor give_resource_rights remove_resource_rights
has_resource_rights can_access_market set_market_access cwic_sync_native_embargo
cwic_change_money_trigger cwic_price_shock_\w+ cwic_tn_export_civs cg_basic_coverage
cg_basic_promised units_basic_test cwic_cg_sync_trade_display cwic_add_money
cwic_has_money resource_imported resource_exported consumer_goods_factor
consumer_goods_expected_value cwic_loan_lender debtOwnerArray debtOwnerDomesticStatusArray
cwic_seed_starting_money add_loans_effect cwic_seed_starting_fx_balance
cwic_update_market_refunds cwic_update_true_factory_display give_market_access
has_market_access_with revoke_market_access overlord_trade_cost_factor
cic_to_target_factor cic_to_overlord_factor cwic_cg_auto_import cwic_auto_import_native
'''.split()
pat = re.compile(r'\b('+'|'.join(keys)+r')\b')
wr = re.compile(r'\b(?:(?:set|add_to|subtract_from|multiply|divide|modulo|clamp)_variable\s*=\s*\{\s*(?:var\s*=\s*)?|(?:round|clear|floor|ceil)_variable\s*=\s*)(?:[\w:@]+\.)*('+ '|'.join(keys[:8])+r')\b')
hits=collections.defaultdict(list)
for folder in ['common','events','history']:
 for f in sorted(Path(folder).rglob('*.txt')):
  s=re.sub('#[^\n]*','',f.read_text('utf-8-sig',errors='replace'))
  for regex,kind in [(pat,'ref'),(wr,'write')]:
   for m in regex.finditer(s):
    p=str(f); g=next((i for i,t in enumerate(['common/national_focus/','events/','common/decisions/','common/scripted_effects/','common/scripted_guis/','history/']) if p.startswith(t)),6)
    hits[m[1],kind].append((p,s.count('\n',0,m.start(1))+1,g))
for (k,kind),a in sorted(hits.items()):
 if len(sys.argv)>1:
  if k==sys.argv[1]:
   for p,n,g in a: print(kind,p+':'+str(n))
 else: print(k,kind,len(a),len(set(p for p,n,g in a)),*(sum(g==i for p,n,g in a) for i in range(7)))
```

</details>

## Actual clocks

Order is local to each hook. **UNS is not a global barrier.** No assumption that the Vatican, Soviet, UNS, yearly and ordinary country hooks run in that order. Live means a source path exists, not that every bookmark invokes it.

| Entry | Scope, inputs → effects and readers | Disposition |
|---|---|---|
| `O/on_startup_defines.txt:2610–2667,3301`, `O/wars_on_actions.txt:222` → `events/IC_Influence_events.txt:81–125` | Global initial prices, then country `resource.1250`: Full adds market refunds and neutrality, schedules `trade.50` +2 days; **both** seed; Full forces modifiers, refunds and human totals. Insurgency conversion or reparations follow. | Finance: classify as setup/rebase, not a close. Re-entry can replace balances. |
| Other `resource.1250` calls | `F/FRA_SOV_50s.txt:3341,3607,3653`, `F/SOV_Stalin_tree.txt:859,1750`, `E/IC_scripted_effects.txt:16027,16255,16409`, `events/MLA.txt:964,1386`, `events/SovietUnion_Focus_Events.txt:67`, `events/Stalin_Events.txt:81,126`. `E/VIE_Effects.txt:1169–1175` can write .5 D/zero debt or enter seed directly. | Content API: check new versus existing owner, preserve reconstruction and avoid replaying initial grants. These are references, not fourteen guaranteed extra starts. |
| `E/IC_Economy_Effects.txt:786–819` `cwic_seed_conventional_economy` | Inflation/ideas, drift, productivity → **income_effect including CG and service** → industry, per capita → money, FX, dated debt → CG again → GDP record/crises, drift/GDP, Disabled freeze. `Market:801–810` +2 resync calls refunds and export calculator (refunds again, possible human order), adjusts display income/net and IncomeCheck by revenue delta, not cash. UNS quietly syncs embargoes. | Do not instrument generic `income_effect` as monthly or run resync as a preview. Baseline after seed, invalidate spanning observations. |
| `O/00_on_actions.txt:2–15,35–87`; `E/IC_scripted_effects.txt:20807–20826` | Daily modifier holders update neutrality; enabled humans sync CG display. Monthly VTC or missing-VTC 27-day fallback: enabled MNC rollover/invest/invites, world `ic_pulse_monthly` loop and human manual defaults. SOV runs COMECON; country finance unless debug skip, then eligible education, MLA grant; UNS treaty lifecycle and embargoes even Disabled, then Full credit, raw and CG markets. | Keep UNS country scope for world pricing. Do not move `ROOT` to the first iterator. Capture actual per-country quote vintage; stale/missing UNS is not a zero price. |
| `E/IC_scripted_effects.txt:2–18` `ic_financial_monthly_pulse`; `E/IC_Econ_2024.txt:63–171` | Full: income → industry on full pass → borrowing/rates → IMF eligibility/tranche. After initial full pass and July 1949 threshold, AI state work staggered by ID modulo three; GDP/12 and operating cash still monthly. Disabled: insurgency PP upkeep. | Finance observation boundary. Do not triple the monthly flows or treat a cached state sum as a current survey. |
| `E/IC_Industrial_Pulse.txt:3–5,145–192,330`, `events/IC_Food_Pulse.txt:5–75`, `O/00_on_actions.txt:88–193` | Food uses rubber imports/offers; +1 day recalculation overrides constructed balance with rounded native net, adjusts negatives and reruns shortage. Human calendar, warm-up, debt ratio, YoY and graphs; pending flag defers food and coal/electricity samples. | Industry/UI: convert physical supply and graphs together, not a second food bill. |
| `O/CWIC_Economy_Log_on_actions.txt:10–48` | First monthly tick per year: growth/catch-up, AI fiscal rule on balance, `CWIC_ECON/BUDGET/REV` including raw and capped costs. | Keep diagnostics; yearly reads cannot substitute for close receipts. |

## Finance and exceptions

Country unless specified. Retain policy calculations; migrate the posting boundary, not every coefficient. [Detailed formula audit](economy_phase_1_audit.md#domestic-finance-units-ownership-and-posting).

| Source and owner today | Movement, timing and consumers | Replacement and risk |
|---|---|---|
| `history/countries/ACH - Aceh.txt:5` and 75 other history writes; `E/StartupMoney.txt:8–365,377–435,436–993` | History cash can be overwritten by `cwic_seed_starting_money`: 3.5% annual GDP × country/development factors, 5–50,000 D rounded. Generic debt before July 1949 via profiles, instalments ×.4; guarded Full 1980 before Jan 2 fills opening gap, adjusts service/display. | Finance retain dated seeds; no loan cash for book opening. 1980 flag does not guard cash or FX. |
| `Budget:160–309,831–1023,1380–1461,1486–1628`; `E/IC_Econ_2024.txt:70–71,170–171,234–271`; `E/CWIC_spending_policies.txt:235–295` | GDP pass resets `IncomeTotal/IncomeCheck`. Tax on monthly base by four classes, collection, HDI, corruption, leakage and policy; tourism × credit/tech/stability /12, custom income and exports → gross `display_income`. Deduct imports, custom expenses, insurgency, military incl. strategic/space, welfare, police, education, health, services and development. | Finance retain. `totalexp` includes custom/imports but omits development and insurgency; `total_expenses` is policy only; `domestic_cost` repeats components. Never sum these displays. |
| `E/War_Reparation_Effects.txt:11–103`, `M/0_dynamic_modifiers.txt:425`, `Budget:289–369` | Signed `modifier@war_reperations` enters net; due/paid counters are not another payment. `Soviet_Subsidies` adds 25% of land plus five social costs to beneficiary net and directly debits `var:subsidy_payer.currentMoney` (default SOV). | Finance convert paired leg; observe at recipient pulse even if payer already closed. Distinguish reparation duration/counters from actual D. |
| `Budget:368–497,563–773` | Add operating `IncomeTotal` to `currentMoney` once; `IncomeCheck` before service. Borrower pays capped principal then remaining principal × annual rate /12; `currentDebtPayments` includes both. Status 12 credits both to lender, other foreign branches incl. GER credit principal only. Restore liquidity, compact, rebuild `currentDebt`. `display_balance` and `cwic_monthly_balance` already net of service. Deficit/default/austerity tests, possible automatic draw, pie, AI plan, reset, controls/black market, peg then inflation and reserve currency. | Finance retain schedule. Log interest separately; do not infer matching external interest or X. `pulse_deficit` is not proof of a draw. |
| `Loans:1–21,150–277,1048–1571,1676–1851,2081–2157`; `Cash:613–981,1920–1954` | Rating, domestic liquidity, rates and terms → `add_loans_effect` book entry; `automatic_loan_setting` adds deficit cash and debt, `automatic_loan_setting_spending` finances a purchase shortage. Monthly borrowing pulse refreshes rates, not another disbursement. | Finance consolidate origination, preserve bank liquidity, term and domestic status. No implied X draw or supplier credit. |
| `Content:122–243`; `D/Hungary_60s.txt:24`, `events/America_1950s_Expansion.txt:4236`, `F/COG_70s_Communism.txt:3041–3072` | `cwic_take_loan`: borrower `purchase_amount_temp`, lender code 11 → `event_target:cwic_loan_lender`, years ×12, percent /100, new status 12 not legacy 11. No-payout suppresses cash; GER exempt from lender debit. `cwic_forgive_debt` reduces selected principal/schedule; optional sponsor pays. | Finance retain, validate lender and free funds. `common/scripted_diplomatic_actions/influence_scripted_diplomatic_actions.txt:144–166` checks ROOT cash vs target debt and funds forgiveness; distinguish unfunded relief (`F/WGR_Adenauer_49.txt:788`, 50% USA share, payer flag zero). |
| `G/Finance_Tab.txt:39–72,2881–2950`; `E/IC_Economy_Effects.txt:1–22` | Confirmation credits `purchase_amount` through money helper, appends priced loan independently. `Generate_Current_Creditor_List` compacts and copies `debtTotalsArray`, `debtPaymentArray`, `debtOwnerArray`, `debtInterestArray` into display arrays. Payoff rechecks row, spends, credits eligible owner, adjusts liquidity/debt/balance, removes row. | UI → Finance; preserve `debtOwnerDomesticStatusArray` alignment. A list refresh can change row indices. Trade and this UI both write `purchase_amount`; isolate drafts and revalidate amounts. |
| `E/CWIC_GDP_Growth_Effects.txt:64` → `Loans:2158–2308`; `O/CWIC_save_cleanup_on_actions.txt:8` | `cwic_transfer_state_debt` redistributes debt/schedules with state change, `cwic_compact_debt_arrays` removes exhausted rows; dead-country cleanup clears caches. `events/Economic_Penalties.txt:59–71` halves principal/schedule; `F/SOV_Kaganovich.txt:370,467,533,553,575` → `E/SOV_scripted_effects.txt:225–251` reduces status 2 by 10%. | Finance convert restructures without creating cash. Settle ownership before matching; never use array position as agreement ID. |
| `Cash:1957–2191,984–1038`; `E/IC_Inflation_Effect.txt:33,232–290,348–476,761–768` | Starting inflation by tag, FX seed 2% GDP with multipliers and clamp 5–25,000 X. Missing reserves initialise zero. Adoption costs 2 X; monthly peg drains 40 × positive inflation after .001 relief + 8 × black-market pressure. Both floor reserves at zero. Break below 1 X with adjusted inflation >.008. | Finance retain; six literal reserve mutations including floors and seeds, **no trade X**. Record actual decline and unfunded intervention, not full requested drain. Controls and CPI are not exchange rates. |
| `D/CWIC_Capital_Controls.txt:289,308,327,432–460`; `G/Finance_Tab.txt:2290–2303,2841–2856`; `E/IC_Inflation_Effect.txt:527–574` | Printing +2/6/15 D, cooldown and inflation effects; peg gates >5 X. `T/CWIC_macro_crisis_scripted_triggers_v2.txt:458–520,564–565,600–601`, `E/line_graph_scripted_effects.txt:96,227–230`, `interface/Finance_Tab.gui:5068,5264` read stocks. | Finance/UI retain gates and alerts, use free X for new commitments. No FX from printing. |
| `E/IMF_effects.txt:467–545`; `E/COMECON_Effects.txt:276–300,905–1032,1047` | Programme +8 D then three +4 tranches with 90-day waits, no automatic loan rows. Soviet upkeep via `cwic_change_money`, AI looks at Soviet funds, promotion −2. | Finance classify programme grants and off-pulse bloc costs separately from operations, merchandise and clearing. |
| `Budget:1629–1685`; `G/Finance_Tab.txt:2372–2423`; `E/pie_chart_scripted_effects.txt:8,35`; `common/scripted_localisation/CWIC_Income_Display_scripted_loc.txt:1–28` | Policy projection adjusts `IncomeCheck`/balance, not treasury. ×1,000 display copies, pie reads `trade_income`. `Cash:2217` and `T/IC_Economic_System_Triggers.txt:90` consume balance. | UI separate forecast from dated close; changing projection sources can affect fiscal AI. |

### Content migration queues

| Source | Contract and example | Disposition |
|---|---|---|
| `Cash:1075–1100,1470–1520,1874–1902` `cwic_change_money` | Signed `money_change_temp` D, recipient scope. Positive grant; negative spends, can exhaust cash and borrow automatically; Disabled tooltip. `F/50s_PAR.txt:1105` +5, `F/GPLA_1950s.txt:3780` −50, `events/America_1950s_Expansion.txt:3257` −3, `D/Beijing_pact_decisions.txt:312` −200. | Keep existing entry, distinguish mandatory funded deficit from discretionary purchase. Never call it unguarded for a trade hold. Clear transient input after execution once dependent reads migrate. |
| `common/special_projects/prototype_rewards/cwic_space_complication_rewards.txt:19` (395), `common/special_projects/projects/cwic_space_special_projects.txt:497` (4; [classified](#phase-2b-special-project-outcomes)); `E/CWIC_GDR_Card_Game_Effects.txt` (census 242; now 0), `E/IC_Malaya_Effects.txt:967–969` (79), `E/VIE_Effects.txt:1388` (74; [classified](#phase-2b-conflict-financing-mlavie)), `E/CWIC_Enviroment.txt:626` (18; [classified](#phase-2b-environment-spending)) | Project outcomes, legacy card costs, conflict financing and environmental spending use that same API. Malaya can credit MLA .06 and debit ROOT .12: do not assume equal paired transfers. `T/DDR_scripted_triggers.txt`, `T/MLA_scripted_triggers.txt:111`, `T/VIE_Triggers.txt:178` account for 259/60/81 cash references (DDR now 0). | Content API preserve separate benefits, sinks and conditions. Migrate purchase checks to free D alongside spend; leave genuine wealth thresholds on stock. Classify each before enforcing holds. |
| `F/Trees for 0.35/PRC_50s_New.txt:1356`, `F/SOV_Brezhnev.txt:62,66`, `events/Breznev_Events.txt:113`, `events/SovietUnion_Focus_Events.txt:1375` | Three `custom_income` writes and 67 `custom_expenses` writes. Expense focuses also `50s_SRT`, `SOV_Kaganovich`, `SOV_Khruschev_extended`, `SOV_Mikoyan`, `SOV_Ogarkov`, `SOV_Stalin_tree`, `SOV_Ustinov` (index above). Negative expense is monthly relief. | Finance retain recurring signed D/month, not one-off grants. Audit stacking and duration. |
| `E/CWIC_1980_calendar_SOV.txt:503`, `E/CWIC_1980_republics.txt:438–566,583–591`, `events/cwic80_union.txt:1072–1107` | `cwic80_settle_union` computes shares off union cash, reduces global remainder, credits republics; `cwic80_transfer_union_assets` credits residual. | Finance investigate predecessor retirement and repeat entry before transferring holds. Not normal receipts. |
| `E/CWIC_MNC_Generated_Effects.txt:8–25,1282–1339,5236–5285,8788–8812` (67 money calls file-wide); `E/CWIC_MNC_Effects.txt:427–438`; `T/cwic_mnc_triggers.txt:4–33` | Host presence → global corporate profit/cash and investment budget. Exxon seizure reduces corporate cash and credits host D; concessions affect eligibility and pressure. | Keep corporate books, risk and nationalisation benefits. Finance classify actual seizures; no extra FX or presumed compensation from repatriation proxy. |

## Trade and physical supply

| Source | Scope and current movement | Disposition |
|---|---|---|
| `common/resources/00_resources.txt:5–60`, `O/on_startup_defines.txt:2610–2615,2648–2667` | Oil, aluminium, rubber (food), tungsten (rare earth), steel, chromium (nuclear), coal cost .125 CIC/unit; basic .20, durable/vehicles/electronics .25. Raw price seeds in that order 1.5/1/.5/2/1/10/**none**; CG .09/.24/.8/.75. | Trade registry: preserve unit-month vs inventory, product aliases, period and destination. Coal enters CIC, food/energy UI and recipes but not legacy cash. Missing price ≠ free. |
| `Market:431–687,1013–1212` `cwic_update_world_resource_market`, `cwic_update_world_cg_market` | UNS scans country offers and imports. `*SoldRatio` = world imports/max(offers,1), clamped 0–1. Reference ratio, start/bounds and smoothed market price (oil .7 previous + .3 target), shock → `*BasePrice`, `*PriceDisplay`. CG tier and production/demand feed quality and global demand scales (.4–1.5). | Keep price history and feedback, version it. Replace inferred sales with actual matched quantities only at cutover. `Market:688–800` tier calculator (subject/bloc/faction) and 15 shock setters/endings are definition-only in census; do not promise active preferential ranking or historic shocks. |
| `Budget:1244–1327` `ic_calc_trade_exports` | After refunds and optional buying, snapshot six `cwic_nt_*_imported/exported`. Import value = imported × BasePrice /1000. Export revenue = **offered** × SoldRatio × BasePrice /1000, also for four CG. `resource_import_bill` raw six only, per-item `*_trade_net`, `resource_trade_net`, `resource_income`, `consumer_goods_export_income`. | Finance replace credits at `Budget:263–277` together. `trade_income` already sums both, not another credit. `resource_import_bill` has no other literal script use. No identified payer for any imputed sale. |
| `Budget:1329–1376,282–309` `ic_calc_trade_imports` | Reuses six import values, reads CG imports separately → `consumer_goods_import_cost`; ten-item `cwic_import_bill_raw` → `resource_cost` capped at .30 × monthly GDP, deducted once. `cwic_tb_imp/exp/net` ×1,000 **uncapped**; `cwic_tb_cap_used` raw/cap when positive. | Finance replace expense with actual public incidence, report cap relief and unfilled demand separately. Cap neither limits delivery nor discounts seller earnings; no bilateral conservation identity. |
| `Market:72–143`, `M/0_dynamic_modifiers.txt:251–257` `cwic_update_market_refunds` | Country controlled-state base excluding own adjustment and costs; law share clamped .01–.90 and agricultural quantity → `cwic_rubber_market_refund`, `cwic_chromium_market_refund`. Adds domestic native resource, no D, X or factories. | Trade/Industry recalculate domestic retention when offers change, separately from reimbursement. Preserve food and nuclear exceptions ([formula](economy_phase_1_audit.md#commodity-trade-three-different-adjustments)). |
| `Market:833–966` `cwic_update_trade_civ_neutrality`, `M/0_dynamic_modifiers.txt:259–270` | Daily sum weighted imports, round once, add shortage buffer 1 or 2. Infer export CIC from civ + mil + naval less controlled, floor zero. Net against export CIC retained after expected CG excluding own prior add. Positive gap → grossed-up offsite target, signed delta vs `cwic_tn_offsite`; excess → `cwic_tn_cg_add`. `cwic_tn_res_*` offsets extra resource burdens on six keys including coal, not food. | Trade **atomic** retirement: stop daily grant and attachment, reverse held count once, remove CG/resource offsets and related deductions together. Rounded estimate ≠ per-route charge; can neither unlock a zero-civ order reliably nor identify unrelated concessions. |
| `Market:967–1002`, `Goods:307–348`, `G/Trade_Tab.txt:116–121`, `localisation/english/custom_trade_stuff_l_english.yml:4,49–54` | Human `cwic_true_total` subtracts held and inferred export factories; owned non-damaged count → extra; available less buffer → in use. `common/scripted_localisation/IC_localisation.txt:13769–13807,13874` uses live raw counters and CG valuation. | UI convert to dated totals; keep live availability separate. `localisation/english/CWIC_core_l_english.yml:32` and `CWIC_laws_l_english.yml:580` show capped expense. Do not remove all 551 offsite references. |

### Purchase entry points (12 script sites plus native orders)

Each `create_import` asks the **importer** to contract with the exporter. Engine CIC is lent on the route (minimum one per positive deal); monthly Finance values observed imports and imputed sales separately. No direct script invoice, guarantee of arrival or reliable scripted cancellation. Migrate at **entry**, before list mutation, cooldown or promise, and retire native routes only with their whole settlement path.

| Caller → site | Selection, timing and benefit | Replacement |
|---|---|---|
| `O/on_startup.txt:10`, `Market:1003–1011`, `G/Trade_Tab.txt:85–115` → `Budget:1252–1258` → `Market:145–430` | Human `trade_automation` unset → 1, click toggles 1/2. At 2, `cwic_auto_import_native` in export calculation incl. resync: oil **293**, aluminium **318**, rubber **343**, tungsten **368**, steel **393**, chromium **418**. Negative net → rounded deficit capped at largest `*ExporterInfo`, paired `*Exporters` IDs, `currentPurchaser` actually seller. Excludes war and buyer embargo; produced × min_export minus **offers** is not unsold stock. | Controller submits needs, Trade matches one indexed surplus. Preserve opt-in, not scratch arrays or assumed capacity. |
| `Goods:1619–1622` → `Market:1214–1414` `cwic_cg_auto_import` | AI or automation 2, prior basic balance <−2, others <−1.5, readiness for vehicles/electronics. Basic **1262** in fives, durable **1310**, vehicles **1359**, electronics **1408** in fours. `cg_seller_list/info`, highest .8 × applied offer less promised, war/buyer embargo and tried-seller exclusions. Books `*_promised` and 45-day cooldown **before** route result. | Controller preserve priorities/readiness. Only subtraction from candidate availability and increment found per promise, no literal unwind; clearing tried sellers is not a release. Replace with expiring reservations reconciled to fills. |
| `F/HUN_60s_Kadar.txt:922–923` DDR, `events/HUN_60s.txt:506–507` SOV, `F/VIN_50s.txt:5053–5073` SOV/PRC or USA → `Goods:1981–2010` **2003** | `cwic_import_consumer_vehicles`: Full, `ci_import_from`, offered >3, both embargo flags → four vehicles. Separate from auto promises. VIN checks integration, existence and war. | Content → Trade named supplier, preserve branch and quantity; recheck stock, war, payer, duplicate auto order. No silent substitute. |
| `F/Trees for 0.35/PRC_50s_New.txt:2372–2399` **2387** | `PRC_50s-Aid_to_North_Korea`: KPA orders 30 rubber from PRC without helper; separate ten offsite civs and .3 collaboration each way. | Convert only purchase. Recommend explicit donor-funded food if aid intended; approval required vs preserving KPA-paid order. |
| `common/defines/IC_Defines.lua:158,190–202`, `interface/Trade_Tab.gui:452`, native trade window | Engine AI thresholds six zero, coal 10, CG 100000; opinion factor 5. Human orders independent of scripted toggle. B12/B12b found early player orders, persistent deals and transient lent CIC despite zero sampled imports. | Trade must close native entry as well. Changing AI thresholds, hiding UI or waiting a day is insufficient. |

### Access is not a single export percentage

| Owners and examples | Effect and conversion |
|---|---|
| `I/_economic.txt:301–364`, `I/BRU.txt:121`, `I/brazil.txt:51,464`, `I/nicaragua.txt:110`, `common/country_leader/Minister_Traits.txt:657–721`, `M/0_dynamic_modifiers.txt:240–250`, `M/CWIC_PRC_Generic_dynamic_modifiers.txt:21`, `M/FRE_special_dynamic_modifiers.txt:57`, `M/IC_dynamic_modifiers.txt:203` | Free/export/limited/closed still offer .70/.60/.40/.20. Preserve signed and variable adjustments. AI deficit attaches austerity +.15 and −.5 trade opinion; positive `IncomeTotal` removal test reads a reset accumulator (timing unproven). B12b's 11 positive/variable ordinary terms are not all mentions. |
| `common/autonomous_states/puppet.txt:18–19`, `dominion.txt:13–14`, `Expeditionary_Force.txt:30–31`, `Eastern_Bloc.txt:12–13,50–51,88–89` in same folder | 19 overlord quantity entries (16 positive); price terms separate, e.g. puppet +1 and −.9, expeditionary −1 cost, Eastern Bloc zero. Recompute named rights on release, independence, annexation and status change; no automatic zero-X invoice. |
| `I/Various_Scripted_GUI_Hidden_Ideas.txt:145` (364), `I/French_Colonial_Ideas.txt:4–103` (100), `I/thephilippines.txt:374–414` (4), `I/VIE_ideas.txt:859` (2), `I/KOR_bills.txt:530`, `I/MAL_ideas.txt:6`, `I/New_Ideologies_Ideas.txt:13443`, `common/country_leader/cold_war_traits.txt:1045` (one each) | All 474 targeted quantity references. Bell Act +.5 quantity and −.5 cost. **732** target-cost references, not a one-to-one mapping. Preserve price-only benefits too. Track `cic_to_target_factor`/`cic_to_overlord_factor` separately from trade CIC, e.g. `I/COMECON.txt:230`. Trade needs active party, term, access priority, discount beneficiary and funding source, not blanket suppression. |
| `D/SOV.txt:423`, `F/SOV_Stalin_tree.txt:1608`, `F/SOV_Ustinov.txt:1233`, `E/IC_State_Decisions_Effect.txt:142`, `E/WAR_on_actions_scripted_effects.txt:235–240`, `events/KMT_China_Events.txt:5590`, `events/SWK_events.txt:642` | Eight `give_resource_rights` references; 49 removals including `F/50s_NGA.txt:690`, `F/COG_60s.txt:2600`, `E/IC_scripted_effects.txt:3097`. Resolve origin entitlement before listing surplus; do not resell as both controller and receiver. Verify native attribution. |
| `common/scripted_diplomatic_actions/scripted_diplomatic_actions.txt:2–91`, `T/00_diplo_action_valid_triggers.txt:15–16`, `Market:1–71,812–831`, `common/modifiers/00_static_modifiers.txt:603` | Immediate set/lift and UNS pair sweep: directional `trade_embargo_check^partner` → guarded native send/break; either direction → bilateral relation block, `cwic_emb_block` and human `trade.51/52`. Keep diplomacy; Trade rechecks both flags, native restrictions and war at quote, acceptance, dispatch and settlement. Mirror may lag. |
| `O/on_startup.txt:585–820`, `history/countries/JAP - Japan.txt:275`, `history/countries/RYU - Ryukyu Islands.txt:200`, `events/JAP_Event.txt:258`, `events/Yugoslavia.txt:3261`, `events/_UN.txt:525`, `F/USA_FP_50s.txt:7024` | Preserve scripted sanctions and lifting. Separate native market access: `F/60s_KEN.txt:4172`, `F/SIA_50s.txt:1679,2346–2347,2422,2702–2705,3186,3417`, `events/Indonesia.txt:1733–1734` (nine grants). Keep procurement eligibility for Phase 3; no evidence of a commodity receipt. |

## Household loop and rules

| Source | Movement and dependencies | Disposition |
|---|---|---|
| `Goods:1557–1645`, `T/cwic_cg_unlocks_scripted_triggers.txt:1–4` | Heavy-industry ideas/reforms, strategy eligibility → native read → buyer → demand → production → conditional calibration → native push → pressure, black market and crisis (`events/CWIC_CG_Crisis_Events.txt:4`). | Industry retain eligibility, separate buyer from refresh and startup. No independent money charge for producing CG. |
| `Goods:1344–1489` `cwic_cg_sync_trade_display`, `cwic_cg_read_native_supply` | Today's native balance vs applied demand → `*_coverage_now` clamped 0–1, imports, offers and tier mix. Monthly read blends old and now 50:50 with positive applied demand, else 1. `Goods:3–306`, `M/IC_dynamic_modifiers.txt:931–967` feed pressure effects. | UI display now vs smoothed policy signal; Industry replace supply read once, never add both delivered CG and its raw inputs as finished output. |
| `Goods:349–612,1842–1914` | Population, HDI, tier, demand modifier, anchors and world scales → four monthly demands. Absent basic anchor and positive prerequisites → calibrate from actual production and retained share, fallback category anchors, initialise coverage to one. | Preserve demand inputs; startup production changes demand itself. Compare frozen anchors before recalibration, include never-anchored tags. |
| `Goods:307–348,613–900,1714–1840` | `Actual_Civilian_Factories` = available + estimated locked with own .10 floor excluding trade adjustments from base, capped by civs. `cwic_cg_allocate_monthly_production_points` sets 25 (10 fallback), strategy, shortages, HDI and office/tungsten gates → rounded category points. | Industry replace estimator only with single explicit reservation and B14 modifier migration (1,238 factor, 21 expected assignments, 22 reads). Not part of first Finance change. |
| `Goods:901–1343,1714–1739` | `cwic_res_*_pool` from produced + imported steel, aluminium, oil, coal, tungsten, floored zero. Tier costs, output factors and sequential caps/debits → `*_produced_this_month`. These pool subtractions are not proof of native depletion. | Industry own recipe receipt before clamps. B11 hybrid comparator: no CG electricity cap/debit, multiply points once by .8 + .2 × energy ratio. B17 feasible basic first, 70% construction comparator, accumulator locks, day-14 recompute. No production change implied. |
| `Goods:1490–1556`, `M/IC_dynamic_modifiers.txt:960–967` | Applied output, tier, demand, rounded offer = output × export rate. Native production = rounded offer / clamped law share (rounded again); cost = max(0, production − output + demand). | Trade + Industry atomic replacement. Native production is a bridge, not another stock. Exclude imports from domestic holds, GDP and resale. Keep carried material seller-owned until application. |
| `Goods:1916–1979,2012–2042`, `I/New_Ideologies_Ideas.txt:3382–3389`, `M/IC_dynamic_modifiers.txt:988–999` | `cwic_cg_set_strategy` 180-day cooldown (`D/IC_Financial_Decisions.txt:111–163`); `cwic_cg_grant_aid_shipment` actually a nonstacking +.08 basic output idea for 180 days (`F/50s_FIN.txt:915`), not cargo. `cwic_add_consumer_industry` accumulates capability/output; `cwic_cg_ensure_office_parks` adds physical parks (`D/SGP.txt:60,84`). | Keep content benefits, timed bonuses and sites. No new shipment, payment or duplicate IC. |
| `common/game_rules/00_game_rules.txt:166–178`, `T/CWIC_game_rule_triggers.txt:88–94`, `E/CWIC_game_rule_effects.txt:40–81`, `M/CWIC_game_rule_modifiers.txt:6–18`, `Budget:1466–1485` | 118 direct enabled/disabled references in 42 scripts incl. definitions. Disabled sets cash 1,000,000, debt/service scalars zero, removes simulation modifiers, clears crises, skips money helpers, substitutes −.01 CG factor per industry grant down to −.10 and PP gain −.05 × insurgency funding. Not a write barrier around direct effects. | Retire together under Q7. Do not infer empty debt arrays or migrate frozen balances by flipping a flag. Keep tax/spending, corruption, development and system rewards. |
| `D/categories/00_decision_categories.txt:38–45,380–389,444–452,1179–1210`, `D/space_race_decisions.txt:16,46,76`, `F/GDR_50s_ECON.txt:187`, `F/POL_60s.txt:1134,1146,3123`, `F/USA_FP_50s.txt:2347–2359`, `E/Tibetan_Region_Effects.txt:118–180`, `E/IC_literacy_calculations.txt:211` | Category visibility, alternative gates, industry, finance and country-specific effects. `G/CWIC_topbar_gui.txt:9`, `G/Finance_Tab.txt:153,2906,3307`, `G/Trade_Tab.txt:19`, `G/State_Category.txt:358`, `G/influence_scripted_gui.txt:79–125`, `common/scripted_localisation/CWIC_economy_rule_loc.txt:5–50`, `localisation/english/game_rules_l_english.yml:1882–1889` mask controls/values. | UI/content migrate positive, negated and `= no` tests, not just lobby options. Run both census keys for remaining callers. Manual/Assisted/Automated change submission only. |

**Not live APIs:** `Content:14` `generate_reserve_debt` has no literal caller (its nested `automatic_loan_setting` is independently called at `Budget:751`). `Goods:879` `units_basic_test` is write-only in script census. No second settlement service inferred from a matching variable name. Dynamic invocations remain unproven.

## Phase 2B domestic spending

The census above predates this change. Country scope owns all amounts in raw domestic D, not display millions or FX. No live holds exist. Do not use `cwic_can_afford_upkeep` (budget or Disabled PP), wealth thresholds or loan limits as cash purchase tests.

- **Legacy receipts and obligations:** `Cash` `cwic_change_money` adds nonnegative `money_change_temp`. It flips negative input to a positive cost and leaves that magnitude available to subsequent reads in the same execution. Exact cash pays down to zero. Zero cash finances the cost; short or negative cash finances cost minus cash and sets cash to zero. `automatic_loan_setting_spending` books the deficit and schedule without a second cash credit. Monthly `Loans` `automatic_loan_setting` instead credits `pulse_deficit` and books the loan. Neither path was replaced. Disabled shows the inactive tooltip without posting or flipping input.
- **Elective:** set fresh positive temp `cwic_elective_cost` in payer scope. `T/IC_Economic_System_Triggers.txt` `cwic_can_afford_elective` reads cost and `currentMoney` only; strict surplus required. `Cash` `cwic_try_elective_spend` resets `cwic_elective_paid`, repeats the check, then uses only the funded debit and existing M/B tooltip shared with legacy expenses. It clears the cost on every return and clears the funded tooltip scratch amounts after elective posting. Read `cwic_elective_paid` immediately: 0 rejects without posting, 1 authorizes dependent effects (Disabled: inactive tooltip, no posting). No borrowing, X, persisted receipt or controller branch. Never call the internal `cwic_post_funded_spend` as an eligibility API.
- **DDR cards (decisions 1–262).** `G/East_Germany.txt` still calls `gdr_card_decision_enabled` for preview and `gdr_card_state_pseudo_decision_effect` on click. No GUI consumption, activation, cooldown or new AI path. The 42 populated builders contain 242 paid actions, 17 PP-only actions and three disabled rows. No DDR card `cwic_change_money` callers or direct preview treasury comparisons remain.
- **Claim and eligibility.** `T/DDR_scripted_triggers.txt` owns the whole dispatcher; there is no fallback. `gdr_card_decision_claimed` bounds the live index before reading the row. `gdr_card_decision_eligible` requires DDR, a shown window in card view and the selected card in hand. For each populated builder it bounds `i` by the builder length, adds it to the first ID and compares that expected `gdr_card_decision` to the live row. Cards 0, 6 and 8 still leave the previous list intact but cannot use it. Card 1 has twelve rows, cards 12, 22, 27 and 32 seven each, the rest six.
- **Prices.** The PP table whitelists implemented decisions; missing effects 18, 66 and 67 are disabled without consumption. Require PP strictly above the actual 5–25 PP charge (15 for card 1). The D table uses the actual legacy debit, not the old preview: 84 of 233 newly paid rows disagreed (e.g. 13 showed .05 but charged .07). Positive prices require `currentMoney > cwic_elective_cost` even in Disabled. IDs 3, 6, 9, 19, 20, 25, 234–236, 238–244 and 261 require no D, even at negative cash.
- **Execution.** `E/CWIC_GDR_Card_Game_Effects.txt` reruns eligibility. Temps set in the limit survive into the body in 1.20. For positive costs only, call `cwic_try_elective_spend` once and require its paid result. `gdr_card_decision_reward` selects the card and row, preserving the original order except for moving the debit first. Only then does `gdr_consume_selected_card` clear the list and selection and replace the hand entry. Every dispatcher exit clears the cost. Replay rejects; drawing and selecting again permits another purchase.
- **Content left intact.** IDs 4, 7, 11, 23, 24, 26, 76, 141, 202, 250 and 262 clear `flag_name_here`. ALG targets (4, 7, 106) are absent in 1949. ID 6 applies opposite stability changes; ID 10 at education 20 gives +50 PP instead. No production opener sets `show_gdr_gui = 1`. See [runtime evidence](economy_phase_2_preparation.md#phase-2b-east-german-cards).
- **Separate queues:** `Budget` operating post, subsidy payer debit, scheduled service and lender credits; `Content` and `Loans` proceeds, forgiveness and restructuring; `G/Finance_Tab.txt` treasury payoff (inclusive, revalidated creditor row); intervention and paired transfers. Seeds, reconstruction and Disabled freezes initialize or replace stocks. Keep grants, mandatory outcomes and policy/wealth gates distinct from elective orders. Special projects, MLA/VIE and environment are classified below; classify parliament, focuses, events and decisions before conversion.

### Phase 2B special-project outcomes

Classified at `57a001e474`; migrated on `econ-ic-rework` after approval (2026-12-16). Reproduce from the repository root: `python _tools/economy_check/special_project_census.py` (families, classes, price check), `--rows [--money]` (one TSV row per option: file, line, project, reward, option, index, default, once, allowed, API, D price, displayed D, call line, PP, progress, other effects, projects, class), `--rev worktree|REV` and `--compare` (worktree against the oracle and the approved bodies). `test_special_projects.py` reconciles the parser against a literal `cwic_change_money = yes` count and rejects free, repriced or legacy migrations. Paths below `common/special_projects/`; **CX** = `prototype_rewards/cwic_space_complication_rewards.txt`, **SP** = `projects/cwic_space_special_projects.txt` (generated from `_tools/space_projects/space_projects.toml`).

| Family (rewards) | Options and default | Treasury | Class |
|---|---|---|---|
| CX `sp_cwic_space_cx_*` (395) | a: hidden `cwic_change_money`, `cwic_space_costs_*_tt`; b: `add_political_power` −5…−120; **c default**: `FROM` loss .05 | 395 calls, .05–1.5 D | a elective funded; b PP alternative; c refusal fallback |
| SP:492 `sp_ev_usa_four_inch_flight` | **a default** loss .05; b .3 D | 1 | b elective; a refusal fallback |
| SP:967 `sp_ev_sov_n1_design` | **a default** 1.5 D and loss .15; b gain .05 | 1 | Default expenditure, dominated (content defect) |
| SP:991 `sp_ev_sov_n1_failures` | **a default** 1 D and loss .10; b loss .15 and +50 PP | 1 | Default expenditure with independent alternative |
| SP:4211 `sp_ev_usa_apollo13` | **a default** 1 D and stability +.02; b loss .10 | 1 | Default expenditure, mixed benefit |

- **Totals:** 420 rewards, 1,235 options, 399 calls, all debits. Classes: 396 elective funded, 3 default expenditure, 395 PP alternatives, 397 refusal fallbacks, 2 unpaid alternatives. No grants, receipts, paired legs, loans or external financing in special projects. Other special-project files contain no treasury calls; the shared generic scientist XP, political interference and air breakthrough rewards have none.
- **CX prices (D: rewards):** .05: 9, .1: 43, .15: 36, .2: 41, .25: 30, .3: 45, .35: 34, .4: 32, .45: 16, .5: 12, .55: 9, .6: 14, .65: 5, .7: 8, .75: 6, .8: 6, .85: 5, .9: 8, .95: 2, 1: 10, 1.1: 7, 1.15: 1, 1.2: 7, 1.25: 1, 1.3: 5, 1.4: 2, 1.5: 1. All 395 displayed prices equal the debit. Before migration the four SP calls had no price line; Full showed only the legacy helper tooltip.
- **Selection and repeat:** CX rewards are repeatable (`fire_only_once = no`), threshold 0–100, weight 1, no `allowed`. SP exceptions fire once and are gated by `original_tag`. No option-level trigger or AI weight exists (engine rejects them). Defaults resolve automatically at the next iteration or project completion.
- **Scope:** `country_effects` runs in the project owner's country scope, which pays; `FROM` is the project. Before migration, Full made a legacy debit and borrowed any shortfall; Disabled showed the tooltip only, so option a was free and strictly dominant.
- **Implemented:** the 395 CX options a and Four-Inch Flight b keep their price tooltip, add `cwic_space_unfunded_setback_low_tt`, set `cwic_elective_cost` and call `cwic_space_pay_complication` (`common/scripted_effects/CWIC_space_race_effects.txt`). The helper calls `cwic_try_elective_spend` and applies loss .05 when unpaid. N1 "Keep going" and Apollo 13 a revalidate inline; unpaid, they take the alternative's outcome (loss .15 and +50 PP; loss .10). N1 test stand a keeps compulsory legacy borrowing. Options b and c, reward headers, selection and defaults are unchanged. Disabled authorizes above the price without posting; at or below it, the setback applies in both modes.
- **Reachability:** every CX reward is listed by at least one project (368 by one, 9 by three, 18 by all 42). All 42 space projects allow USA/SOV (40 both, one each). USA and SOV space facilities come from 1944–1955 state history behind `has_dlc = "Gotterdammerung"`. No production script calls `complete_prototype_reward_option` or `complete_special_project` with `iteration_output`; debug completions skip iteration rewards.
- **Unsafe direct swap:** replacing only the call with `cwic_try_elective_spend` would make an unfunded option a avoid the setback for free. Hiding, disabling or reweighting an option is impossible; removing a reward when broke would also avoid the setback.
- **Content defects, not fixed:** N1 test-stand default is strictly worse than its alternative. Option b text sometimes promises money while charging PP (`CWIC_SPACE_RACE.2623.b` "pay the fuel cost"). Every CX refusal costs 5% whatever the price. `localisation/english/CWIC_Space_l_english.yml` has 873 non-ASCII lines (smart quotes, dashes, degree signs, accents); `CWIC_space_race_l_english.yml:50` has one accented character.
- **Related, separate queues:** `D/space_race_decisions.txt` launches gate preview on `currentMoney >` 2/5/3 D (halved by reusable launches) or Disabled and pay through `E/CWIC_space_race_effects.txt:191` legacy debit (ordinary decisions). `events/CWIC_space_joint_events.txt:17` joining costs .5 D with a free decline (ordinary events). Debug `cwic_dbg_space_money` grants +50 D, AI weight 0.

**Approved 2026-12-16**, implemented in `d2976ac85c`: strict `cwic_try_elective_spend` for the 395 CX options a and Four-Inch Flight b; when unfunded at resolution, apply that reward's own refusal setback with no debit or loan; PP options unchanged and unconditional; add a fixed "loses 5% progress instead" preview line beside the existing price; N1 "Keep going" and Apollo 13 elective with the alternative option's outcome when unfunded; N1 test stand stays compulsory legacy with borrowing; runtime acceptance in a Steam-connected sandbox so the DLC is active.

### Phase 2B conflict financing (MLA/VIE)

Migrated 2026-12-16. The table and census below describe the pre-migration oracle `d2976ac85c`. Reproduce: `python _tools/economy_check/conflict_finance_census.py` (summary) and `--rows` (one TSV row per action: system, ID, actors, file, line, debit, gate, shown funds, PP gate, row PP, other legs, gate relation, class), `--rev worktree|REV`. `test_conflict_finance.py` reconciles the parser against a literal `cwic_change_money = yes` count (79 + 74). **M** = `E/IC_Malaya_Effects.txt`, **V** = `E/VIE_Effects.txt`.

| Family | Entry and actor | Treasury | Class |
|---|---|---|---|
| M:948 `mla_malaya_state_pseudo_decision_effect`, 79 state actions 1000–1909 | `G/MLA_gui.txt:270` click (any player owning the list) and `E/MLA_scripted_effects.txt:373` monthly AI turn (MLA and MAL only). State scope, ROOT = actor, row from `ROOT.malaya_gui_decisions_list^i`. The wrapper spends 25 PP and sets a 5-day flag before calling the effect. | 77 ROOT debits .05–.2 via legacy `cwic_change_money` (can borrow); two other-party legs | 55 reachable elective purchases, 22 unreachable, 2 free (1010, 1110) |
| V:5038 `VIE_OpenDiplomacy_effect`, V:5678 `VIE_PromiseFunds_effect`, 36 states each | `G/South_Vietnam_gui.txt:2434–2441`, VIE human or GUI AI (`ai_enabled` `original_tag = VIE`). Each branch's limit reruns `VIE_Can_*_trigger`, which needs cash above the shown price. | 72 debits: .25/.499999 and .0499999/.15 | Gated elective purchases; never borrow |
| V:1373 `TRP_pay_commissariat_remittance` | `O/VIE_on_actions.txt:145` monthly TRP subject of VIE with the remittance idea | TRP pays .8 × its corporate and personal tax; VIE receives the same | Paired transfer (equal legs); payer can borrow |

- **Malaya actors:** startup lists give 1000–1010 to MLA and 1100–1110 to MAL and ENG (`O/on_startup_defines.txt:1767–1805`). The MLA victory focus adds 1600–1609 to MLA and 1200–1204 to NBO; the Thai/Islamist branch adds 1900–1909 to SIA and 1800–1809 to SRM (`F/MLA_50s.txt:24–29,2331,2340`). Families 1300, 1400, 1500 and 1700 have builders without callers (22 paid rows). Only MLA and MAL have an AI turn (`O/MLA_on_actions.txt:29–39`); ENG, NBO, SRM and SIA act only when human.
- **Malaya gates:** 60 rows test `ROOT.currentMoney > X` in `T/MLA_scripted_triggers.txt:1` (all 60 trigger cash references). Only 16 gates equal the debit; 20 are below it (e.g. 1101 gate .05, debit .10, so borrowing is possible), 24 above. Seventeen paid rows have no cash gate (MLA 1000–1009 except 1008, 1600 family 3, SRM 5). Every one of the 54 "Funds above $X" requirement lines shows the gate, not the debit. 1008 tests cash only outside an insurgency and PP > 40 inside one.
- **Preview:** `MLA_DECISION_PSEUDO_TT` shows the description, the static requirement text and `[!MLA_decision_item_bg_click]`, the engine tooltip of the click, which includes the legacy M/B debit line. Disabled: tooltip only; cash 1,000,000 passes every gate.
- **Other legs:** 1000 (MLA): ROOT pays .12; when MLA is not an insurgency it first receives .06 "diverted revenue" (same country, net .06); as an insurgency it gets 10 PP and 50 rifles instead. 1104 (MAL/ENG): ROOT pays .12 and MLA loses .08 through `cwic_change_money`, borrowing if short. Debit amounts are not paired: no leg transfers between treasuries.
- **VIE:** gates equal the shown price ($250M/$500M; $50M/$150M). Eight Open Diplomacy debits are .000001 below it (.499999) and 28 Promise Funds debits .0000001 below (.0499999). A strict gate at or above the debit means Full never borrows. After paying, Open Diplomacy reevaluates `VIE_Can_Open_Diplomacy_trigger` to decide the Indochina struggle award (pro-ethnic grant 15, de-escalation 25), so the award requires PP, cash and a free slot for a second purchase.
- **Wealth gates, not spending:** VIE sect pseudo-decisions 202, 203, 303, 402, 403, 502, 503, 602, 603 require cash above 5, 10 or 15 D (all 9 `vietnam_sect_pseudo_decision_enabled` references) and spend none. `V:1169` sets cash .5 directly in the Binh Xuyen spawn (seed write, separate queue).
- **Runtime census** (Steam sandbox, 1949 hands-off to June 1952): MLA took 24 AI actions, MAL 4; MLA cash stayed at or above 3.26 D with no debt; MAL acted at 4.16 and 2.12 D. No Malaya action borrowed. VIE bought only above the price; its debt (0 → 3.06) has other sources. TRP never existed in the window; the NBO, SIA and SRM lists stayed empty. See [evidence](economy_phase_2_preparation.md#phase-2b-conflict-financing).
- **Content defects, not fixed:** the Malaya AI loop's `break = MAL_emergency_ai_done` did not stop it: one monthly turn took 5–7 actions and drove MLA PP to −88. `common/scripted_localisation/IC_Malaya_Scripted_loc.txt` defines `GetMalayaFactionDecisionDesc` twice; the first references `*_StateDec_DESC_*` keys of which only 1010 and 1110 exist.

**Implemented as approved, 2026-12-16.** `python _tools/economy_check/conflict_finance_census.py --compare` checks the worktree against the oracle. The GUI and AI use the same state entry. It rechecks the row, requires strict surplus at the displayed legacy debit and calls `cwic_try_elective_spend` before the 25 PP charge, five-day cooldown and rewards. All 77 paid actions, including 22 without callers, follow this rule. Rows 1010 and 1110 retain their non-cash requirements. Row 1000 pays .12 before the non-insurgent .06 grant. Row 1104 attempts a separate .08 elective debit from MLA; refusal does not cancel the action. Disabled checks the same thresholds without posting.

VIE pays the displayed .25/.50 or .05/.15 before PP and state effects. Open Diplomacy caches eligibility before payment and awards the struggle points on success while the war is active. TRP remittance remains in the paired-transfer queue. Sect wealth gates and the Binh Xuyen seed are unchanged. See [runtime evidence](economy_phase_2_preparation.md#conflict-purchase-verification).

### Phase 2B environment spending

Classified at `62e6a99a4f`; migrated 2026-12-16 after approval. The table and notes below describe the oracle. Reproduce: `python _tools/economy_check/environment_finance_census.py` (summary) and `--rows` (one TSV row per branch: family, tier, file, line, call line, payer, debit, PP, campaign write, click cash and PP gates, gate relation, English price text, callers, other effects, class), `--rev worktree|REV` and `--compare` (worktree against the oracle and the approved form). `test_environment_finance.py` reconciles the parser against the 18 literal `cwic_change_money = yes` lines and rejects free, repriced, legacy, PP-first and unchecked migrations. **EN** = `E/CWIC_Enviroment.txt`, **SC** = `G/State_Category.txt`.

| Family | Entry and actor | Treasury | Class |
|---|---|---|---|
| EN:620 `start_local_land_pollution_campaign`, 5 tiers | SC:87 `land_pollution_campaign_click` in `sd_window_access` (`selected_state_context`, `ai_enabled = no`); button `interface/money.gui:1663`. State scope; ROOT = player; payer `var:owner` (the state's owner; visible only when ROOT owns and controls the state). | Legacy debit .3/.7/1.5/3/5 D and −15/−30/−50/−75/−100 PP; sets campaign counter 12 | 5 elective purchases (human only) |
| EN:663 `start_local_water_pollution_campaign`, 5 tiers | SC:90 `water_pollution_campaign_click`, same window; button `money.gui:1674` | .2/.6/1.2/2.5/4.5 D and −10/−25/−45/−70/−90 PP; counter 12 | 5 elective purchases (human only) |
| EN:706 `religion_prosyletization_cost`, 8 State_HDI bands | No caller in `common`, `events`, `interface` or `history` | .1–2 D and −5…−50 PP; no reward | 8 unreachable (dead duplicate) |

- **Gates and price text:** each enabled clause (`SC:279–336`) requires no running campaign, the tier flag, `ROOT has_political_power >` PP and `ROOT.currentMoney >` D, all equal to the branch's debit and PP. The English price lines (`localisation/english/CWIC_Culture_l_english.yml:1941–1951`) show the same numbers. Exact funds is already refused in the GUI; the effect itself has no gate.
- **Reward and cooldown:** the counter `local_{land,water}_recovery_initiative` is the cooldown and the reward. `apply_pollution_recovery_effect` (EN:237) removes one per state pollution pass and adds −10 land or −8 water (plus tech/policy scaling) per pass. That pass runs in `industrial_pulse` only under `cwic_economy_enabled`. Players run it monthly; AI countries after 1 July 1949 run it every third month (`IC_Econ_2024.txt:74–107`), and `lao_convert_to_normal_economy`/`MLA_transition_to_postwar_government` call it again once. Land disturbed adds 12 while the other tiers set 12; the enabled clause makes both 12.
- **Reachability (1949, runtime):** at start no state is catastrophic or dead zone. Full: land disturbed/degraded/severe 87/64/31 states (USA 13/23/14), water 70/32/36 (USA 15/11/16). The top two tiers need later pollution growth.
- **Disabled:** cash 1,000,000 passes every gate; the helper only shows the inactive tooltip, but PP is charged and the counter set to 12. The counter never decreases because the pulse is off, so the state is locked out permanently and gets no recovery.
- **Not spending, separate queue:** the live religion campaign (`E/CWIC_Religion_GUI.txt:296` price, `:380` legacy debit after `SC:20–25`) uses an inclusive `NOT currentMoney < cost` gate. No other treasury writes, debt operations, wealth gates, grants or paired transfers occur in EN.

**Implemented as approved, 2026-12-16.** In each of the ten tiers the owner (`var:owner`) first requires PP strictly above the tier PP and no running campaign on the state, then sets `cwic_elective_cost` to the legacy debit and calls `cwic_try_elective_spend`. Only when paid does the state get its counter (land disturbed still adds 12, the rest set 12) and the owner lose the PP. Unpaid or prechecked-out clicks change nothing. Disabled authorizes above the price without posting; its frozen counter is unchanged and reported for the Q7 rule retirement. The dead `religion_prosyletization_cost` was deleted. GUI gates, prices, text and the countdown are unchanged; the live religion debit stays in the ordinary-spending queue. See [runtime evidence](economy_phase_2_preparation.md#environment-implementation-and-runtime-evidence-2026-12-16).

## Minimum API and ownership

Proposal, not new script symbols. Use existing owner files and named temps/event targets, not parameter syntax or an adapter per controller. Helpers that mutate state cannot implement a preview. No generic money wrapper around `cwic_change_money`.

| Intent / sole writer | Read-only gate and named inputs | Execution, failure and lifetime |
|---|---|---|
| Domestic change / Finance (`Cash`) | Signed legacy D versus positive elective cost above. Free D ≥ cost remains a proposal, not the pilot's strict rule. | Retain grant/mandatory deficit semantics. Recheck optional spend before any reward. No X. Existing explicit loan and forgiveness helpers remain the debt API. |
| Foreign assistance / Finance | Explicit payer and recipient targets, request ID, positive `amount_x`, channel, public share, valid rates, access and free D/X. In-kind goes to Trade. | One funded pair by ID or neither; no pledge receipt. Donor pays supplier directly **or** transfers cash. Preserve unfunded content grants as explicit sources, not fictitious debits. |
| Quote/submit / Trade (`Market`) | Buyer scope, named seller, payer, destination, `item`, `qty`, `min_fill`, priority, period, route and spending ceilings. Read stock, restrictions, capacity and free funds. | Quote includes goods/freight/premium, D/X, expiry and revision. Accept rechecks, records request ID once, not delivery. Controller owns permissions only. Stale → requote; no minimum fill → reject without holds. |
| Reserve/release / Trade + Finance | Trade proposes batch, eligible quantity and route. Finance validates all payer legs, public D appropriation and X or clearing headroom. | Validate entire group before writing; Trade holds stock/transport, Finance alone holds funds. Cancel by ID releases only unused claims; blocked earned amounts remain due. No separate content-facing hold API. |
| Receive/settle / destination + Finance | Consumer identifies batch, destination, actual applied amount and date. Check remaining accepted quantity, custody, risk and prior leg marker. | Consumer alone applies goods. Trade reconciles dispatch, loss and inventory. Finance mirrors each earned X leg once and converts D per public party. Return prior result on duplicate, quarantine uncertain receipt. Reverse by reference. |

Expose status, accepted quantity, due amounts, missing constraint and next review to AI and UI. Clear temporary inputs/targets on every exit; retain IDs/markers, not GUI selection. Reject invalid targets before changing scope. Preserve non-economic rewards on independent branches. Do not automatically convert legacy automatic borrowing into permission to finance imports.

### Target monthly sequence

1. **Freeze** one dated input set: prior closed output, stock, existing commitments, submitted requests, shocks, legal changes, funds and transport. Country ticks consume only published epochs. No same-pass recycling of receipts. Queue late orders for next period.
2. **Protect** due releases, essential obligations and firm orders. Trade matches prior surplus by stable item/seller key, contract priority then date, pro rata with stable largest remainders per [D2](economy_phase_2_preparation.md#d2-monthly-sequence). Finance approves all legs together. No per-country world sweep for each request.
3. **Dispatch** once from origin. Record arrived, lost, blocked and unshipped separately. Consumer reports usable delivery. Keep native rates distinct from finite lots. Industry consumes from held domestic inputs and applied imports once, reports receipts, updates current output and publishes only future offers.
4. **Settle** earned goods/services, release excess holds, book arrears and interventions. Finance closes operations, debt, external flows and financing once. Reconcile all countries before publishing totals, histories and next forecasts. Retry only unapplied legs. Keep world trade in UNS; no second VTC matcher. Exact calendar barrier needs engine proof.

## Non-posting shadow contract

**First commit is a recorder, not a simulator.** Reuse the actual Full country pulse in `E/IC_scripted_effects.txt:2–13`. Opt-in diagnostic switch off by default. Snapshot before `income_effect`, take source values at the original calculations in `Budget`, finish after IMF. Never invoke calculation effects again. Prior observation end → next opening is a separate interval. Capture rebase invalidation in `E/IC_Economy_Effects.txt:786` if persisting across seeds. No new on-action or click path. No observation on Disabled, debug skip, seed, resync or forecast. Never early-return from live logic on a duplicate diagnostic.

The implemented `cwic_ft_obs_` record format and saved state are specified below. The following field contract describes the accounting meaning, not literal saved variable names.

| Key / capture point | Value and reconciliation |
|---|---|
| `period`, `tag`, `epoch`, `stage`, `valid`, `reason` | Calendar year/month independent of human graph counters, current country, seed generation, capture stage. Commit marker last. Reject duplicate completed key, missing stages, changed owner or partial input. Mark first/gapped period unknown, not zero. |
| `open_d`, `open_debt_d`, `open_x`, `end_d`, `end_debt_d`, `end_x` | Copy `currentMoney`, `currentDebt`, `CWIC_fx_reserves` at actual boundaries. Record signed opening minus previous end as `gap_*` (content, other countries, adoption, resets). Do not silently assign unexplained differences to trade. |
| `item`, `import_q`, `offer_q`, `price`, `sold`, `in_d`, `out_d` | Capture quantities and exact global values **at valuation** (`Budget:1259–1298,1336–1339`), not a later UNS snapshot. `in_d` seller imputation, `out_d` uncapped buyer cost, positive magnitudes. Keep raw and CG separate. Record coal as unpriced; unknown seller, intended use and delivered-to-consumer quantity stay unknown. |
| `raw6_d`, `cg_d`, `raw10_d`, `charged_d`, `cap_gap_d`, `seller6_d`, `seller_cg_d` | Copy six bill, CG cost, raw ten, capped cost and both export income components before net/reset. Check `raw6 + cg = raw10`, `raw10 − charged = cap_gap`, `seller6 + seller_cg = trade_income`. `legacy_net_d = seller6 + seller_cg − charged`. No second `/1000`. |
| `op_d`, `service_d`, `interest_d`, `draw_d`, `tranche_d`, `peg_x`, `residual_*` | Sample actual operating add, service before later draws, interest, actual loan/tranche deltas and funded reserve decline around peg. `end_d − open_d − op_d + service_d − draw_d − tranche_d` is unexplained within-pulse cash until other observed legs are classified. `op_d` already contains `legacy_net_d`; never subtract again. Check debt delta vs booked principal additions − principal paid − write-offs; X delta vs actual interventions. Surface clamps/other movements separately. |
| `held_cic`, `export_est_cic`, `buffer_cic`, `cg_add`, `coverage_now`, `coverage`, `skip` | Observe existing compensation and category state only; record sample date and cached-pass flag. Native routes/lent CIC and line application require independent evidence. No forced modifier update, resource sync or state pass. |

**Comparison, separate from the recorder.** Replay dated records offline. Start with A1 parity and price/1000 for comparison only. National uncapped revaluation is not a matched invoice. Align epochs and item units before comparing world quantities; no summing domestic currencies. For a separately evidenced match use D1 contract/batch/leg IDs, locked rates and one seller lot. Compare hypothetical public net minus `legacy_net_d` by cap, imputation, quantity/price, private share, fees and rounding. Show projected X change separately from actual peg flows. No claimant → unmatched, not a made-up partner. Never feed hypothetical balances back into next month's live openings.

For B20-style consignment record `lot_id, seller, item, opening, dispatch, applied_by_buyer, loss, returned, closing`. Shares are claims within one lot. `closing = opening + new dispatch − applied − loss − returned`; sum of claims ≤ usable custody. Forecast is neither dispatch nor withdrawal. One receipt per batch/buyer/use/sequence; receipt ID plus beneficiary and leg guards payment. One X amount mirrored, independent local conversions. Whole native dispatch does not require a whole household application. No silent native return. Reverse registration fixture: 1 → .79 → .58, .15 + .06 used twice, .00420 total **fixture cash**, no June goods bill. This is not proof of .001-tick or FX settlement.

**Isolation invariant:** diagnostic writes only to its namespace/log. No changes to treasury, debt, reserves, existing arrays, orders, promises, flags controlling gameplay, modifiers, factories, resource costs, recipes, prices, route access, RNG or scheduling. No calls to buyer, refund, display, money or settlement helpers from diagnostics. Compare enabled/disabled runs on the same inputs, ignoring diagnostic keys only; separately check reload markers and save growth. A mismatch blocks expansion, not the live pulse.

### Production recorder: CWIC_FT1

Full economy only. In a diagnostic overlay or console `eval_effect`, run `set_global_flag = cwic_ft_obs_enabled`; use `clr_global_flag = cwic_ft_obs_enabled` to stop. Absent by default. Collect `logs/game.log` separately per campaign, bookmark and branch. From the repository root:

```sh
python _tools/economy_check/check_snapshots.py START.log
python _tools/economy_check/check_snapshots.py --run june-a --bookmark 1949 START.log RELOAD.log --country USA --period 1949-07 --json
python _tools/economy_check/check_snapshots.py --run feb-b --bookmark 1980 FEB.log --country USA
python -m unittest discover -s _tools/economy_check -p 'test_*.py'
```

One invocation declares one lineage. Multiple complete segments require `--run`, oldest first. For a fork, run the common prefix and each continuation separately with distinct labels. No branch or bookmark ID exists in FT1; matching balances cannot prove provenance. Preserve newline-terminated rows and whole observations. English month names and month numbers 1–12 are recognised; for another language pass `--months` with twelve exact comma-separated names from January. Unknown names fail. Use decimal points and optional comma thousands groups.

Filters limit output, not validation. JSON uses exact decimal strings, `observed` rows, `unavailable` quote inputs, link status, residuals and failed identities with source and expected/observed values. Counts only across countries. Exit 0: reconciled supplied records (inspect gaps and unavailable inputs separately); 1: identity mismatch or unexplained residual, including outside filters; 2: input, chronology, duplicate, incomplete or no matching records. On error discard partial results. Missing periods count calendar holes between supplied observations of a tag, not proven missed live pulses. A continuous close can carry a saved prior from an omitted log. Compare prior stocks only for adjacent same-epoch closes. Startup, debug skip, collection off, duplicate suppression and absent logs can all leave no row. Rebase does not identify the cause.

Recompute imports as `trunc(trunc(imports × price) / 1000)` and exports by substituting `trunc(offers × ratio)` for imports, truncating toward zero at five places. Validate the charged minimum against the recorded cap. FT1 omits monthly GDP: add `--country TAG --period YYYY-MM --monthly-gdp VALUE` with the independently sampled `cwic_gdp_monthly` to check `trunc(.30 × VALUE)` too. Otherwise `monthly_gdp` is null. Check automatic draw against booked principal and funded intervention against opening X and request. FT1 does not carry individual tax, expense or schedule rows, inflation inputs, or shipment receipts. Control identities cannot independently authenticate those inputs.

`IC_scripted_effects.txt` opens before income and commits after IMF. Only this caller arms the temporary capture. `IncomeGenerator.txt` samples gross before deductions, net at the treasury add, service and interest before compaction, and cash and principal changes around automatic borrowing. `IC_Loans_and_Interest_Rate_Effects.txt` observes positive principal dropped without merging. `IC_Economic_Scripted_Effects.txt` copies the actual peg request and measures reserves after the floor. IMF is the cash delta across monthly payout, not an estimate from eligibility. Programme entry outside this pulse belongs to the gap. No resync, calibration, UI refresh, Disabled or debug-skipped pulse opens a record.

Each row starts `CWIC_FT1;tag;year;month;epoch;kind;` after the engine prefix. Month is `[GetMonth]` in the running language. Use one locale per series. Epoch starts at 1 on first observation. The key is run + tag + year + month + epoch. Five-place raw values, semicolon-separated, in this order:

| Kind | Columns |
|---|---|
| `oil`, `steel`, `aluminium`, `tungsten`, `chromium`, `rubber` | imported units, offered units, BasePrice, SoldRatio, uncapped buyer D, imputed seller D, quote mask (1 price present + 2 ratio present). Tungsten uses rareEarth, rubber uses food. An absent input reads as engine zero, not a known zero quote. |
| `cg_basic`, `cg_durable`, `cg_vehicles`, `cg_electronics` | Same seven, then coverage now, smoothed coverage, produced units, demand. Electronics uses `cg_consumer_electronics_*` for household fields. |
| `coal` | imports, offers only. No price, seller or consumer receipt inferred. |
| `trade` | raw six D, CG D, uncapped ten D, cap D, charged D, relief D, raw seller D, CG seller D, combined seller D, legacy net D. |
| `flows` | gross, expenses (including charged imports), signed reparations, subsidy received, operating net, principal paid, interest paid, service, automatic cash draw, booked principal, IMF tranche, discarded positive principal, state debt received within this pulse (all D). |
| `reserves` | requested X, funded X, unfunded X, cash residual D, principal residual D, reserve residual X. |
| `capacity` | held offsite CIC, inferred export CIC, buffer CIC, CG adjustment, `cwic_tn_civ_use`, `cwic_tn_fac` (share), cached state pass (1 cached, 0 full). Last existing compensation values, not measured lent CIC. |
| `gap` | Prior closing treasury D, debt D, reserves X, then opening minus prior close in the same order. Present only on a continuous close. |
| `close` | status, opening treasury D, debt D, reserves X, then closing stocks in that order. Commit marker: require exactly one of each mandatory row and no duplicate key. Status 0 first, 1 continuous, 2 missed interval, 3 rebased. Missing gap is unknown. |

Valuation rows are emitted inside the import calculation immediately after the cap. The six saved quantities per direction and ten per-item postings come from the live calculation. CG quantities and globals are read in that same synchronous valuation sequence, with no intervening purchase, resource refresh or market update. No recomputation from end-of-month world prices. No identified bilateral receipts, freight, use, trade FX or route data. `gross − expenses + reparations + subsidy = op`. Principal is service less its interest component. Cash residual follows the identity above; debt residual = end − open + principal paid − booked + discarded − state debt received. FX residual = end − open + funded. A positive discard is a schedule observation, not necessarily a booked write-off. Keep mismatches visible.

Only epoch, three closing stocks and a dated completion flag persist per observed country. The sole caller runs on the first of the month: under 28 days suppresses only repeat collection, 28–31 days links the prior close, longer gaps break continuity. This is not a general daily event API. `cwic_seed_conventional_economy` and annexation cleanup clear the marker and advance an existing epoch even with collection off. A fresh released tag needs no initialization. An unhooked same-tag reconstruction without either signal is indistinguishable from outside postings. A skipped interval never produces a synthetic zero month. Unchanged saved markers resume after reload.

## Decisions and implementation gates

| Approval needed | Recommendation and reason |
|---|---|
| Incidence, scale, cap | Use raw D/X and parity only for comparison. Require explicit payer class by item/use, funded private budget or no private fill. Replace 30% write-down with pre-order limit if desired. Approve rates, coal pricing and sponsor terms before posting. |
| Precision | Keep unrounded evidence. Basic at .09/1000 = .00009 X, food .0005 and B19 .00060 are below proposed .001. Aggregate by agreement/beneficiary with signed residuals; approve minimum billing interval or finer safe tick. Never round each share up or donate a zero invoice. |
| Custody, risk, preference | Recommend seller consignment payable on recipe application for household inputs only; D3 arrival default otherwise. Approve scarce-share rule, expiry, interrupted cargo, native recovery, loss bearer, transport proxy and who funds preferential discounts. Preserve PRC/HUN/VIN intent. |
| Rollout | **Approved 2026-12-16: fresh campaigns only.** Saves from earlier economy implementations are unsupported, including active native deals and frozen Disabled accounts; no migration, alias or reconstruction code. New campaigns must still save, reload and continue without duplication, lost balances or corrupted schedules. One atomic commodity switch unless shared cap, offsets and access can be partitioned. Manual is the default control preset and Assisted and Automated are optional (decided 2026-12-16); per-country delegation remains a choice. Q7 retirement itself is approved. |

| Commit order (proposed) | Independent exit check |
|---|---|
| 1. `feat(economy): record non-posting monthly finance and trade snapshots` | Above recorder only. Guard/validate changed files, inspect diagnostic write set; exercise Full/Disabled, first/repeated period, seed/resync exclusion and skipped state work. Reconcile raw/capped and seller totals on both bookmarks before enabling wider collection. |
| 2. Reconcile snapshots offline | Parse the same records, reproduce Phase 1 identities and classify residuals. Deterministic D4, cap, zero FX, missing prices, rounding, duplicates and B20 regression. No second economic simulation. |
| 3. Consolidate Finance mutations by family | Separate commits for treasury eligibility and direct bypasses, loans/payoff, then intervention and paired transfers. Preserve legacy postings and deficit semantics, no live trade holds yet. Test real content, insufficient funds, restructuring and outside-pulse cash. |
| 4. Separate Trade intent from execution | Index entitlement, embargo and committed quantity. Convert controllers and named buyers behind existing native execution, preserving one route per accepted request. Compare all twelve sites, terms and independent rewards; no parallel purchase path. |
| 5. Add destination receipts and Finance settlement behind exclusive activation | Implement one record per D1, holds, cancellation and delivery per destination. Validate offline then isolated integration; never run two delivery writers. Leave release path native until gates pass. |
| 6. Switch settlement and readers together | Replace valuation, native offers/purchases, CG bridge, compensation and displays in one release boundary for fresh campaigns. Reconcile bookmark openings, UI, AI and failure paths. Remove retired code, not compatible content benefits. |

| Evidence needed before cutover | Pass condition |
|---|---|
| Static | Resolve remaining dynamic callers, classified costs vs wealth gates, active treaty/subject and state rights, every direct bypass and reward; no legacy payment/offer/offset left for a switched item. Keep B14 full household conversion separate until Phase 5. |
| Deterministic offline | A3, B3 and all D4 cases; no unbalanced X leg, negative free allocation, duplicate principal, reused grant or lost residual. Scarce stock below combined .21, reverse order, partial minimum, lost access, cancellation twice, arrears, split/annex and interrupted/restarted records. |
| Short engine checks only where script arithmetic or native effects matter | A2 range/precision/reload, common cutoff and diagnostics neutrality. Both starts: pre-pulse AI/player access incl. coal and Bell Act, releases and subjects, zero-total and zero-free CIC, close morning and +1 routes/lent CIC, partial convoy disruption, actual line and household receipt, seller depletion under **real** scarcity, retained or returned inventory, interruption/reload. Require no native duplicate, no idle compensation, no unrelated lost grants or GDP credit. |
| Release, not recorder scope | Human/AI delegation, decline/override, multiplayer transfer, new-campaign save/reload, UI totals and performance against baseline. Later long-run calibration only after correctness. B20 alone clears none of these gates. |
