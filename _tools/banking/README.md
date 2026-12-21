# CWIC Banking System — Data Pack, Compiler & Fixed-Point Reference

Phase 1 scaffolding for the *Cold War Iron Curtain* banking module (`cwic_bank_*`).

## Architecture

- **`data/banking.json`**: Single source of truth for the four banking regimes (mapped from CWIC's `economic_x_axis` / `economic_y_axis`), stress tier thresholds, dynamic modifier outputs, policy bounds, syndicate co-financing defaults (generalizing Taiga's `JAP_resource_development` Exim Bank model), and the 11-slot institution catalog preserving legacy `IC_Loans_and_Interest_Rate_Effects.txt` IDs.
- **`banking_reference.py`**: Exact HOI4 fixed-point (`SCALE = 100000`, truncation toward zero) Python twin of `CWIC_Banking_Engine.txt` and `CWIC_Banking_API.txt`.
- **`build_banking.py`**: Compiles `data/banking.json` into generated tables, dynamic modifiers, `on_actions`, scripted localisation, and English localisation. Run with `--check` to verify determinism without writing.
- **`test_banking.py`**: Offline `unittest` suite that parses and executes the real HOI4 script files against `banking_reference.py`, checks formatting (CRLF, UTF-8 BOM, 5-decimal limit, single-condition `NOT`), and validates Finance GUI / scripted localisation bindings.

## Commands

Run from the repository root:

```powershell
py -3.9 -B _tools/banking/build_banking.py
py -3.9 -B _tools/banking/build_banking.py --check
py -3.9 -B -m unittest discover -s _tools/banking -v
```

## Content API (`CWIC_Banking_API.txt`)

- `cwic_bank_api_read_status`: Reads current regime, policy rate, reserve ratio, CAR, NPL, liquidity, and stress tier into `cwic_bank_api_*` temp variables (read-only).
- `cwic_bank_api_apply_shock`: Applies NPL (`cwic_bank_api_npl_delta`), liquidity (`cwic_bank_api_liq_delta`), and capital % (`cwic_bank_api_cap_delta`) shocks, recomputing CAR and stress tier immediately.
- `cwic_bank_api_quote_syndicate`: Generalized public/private co-financing quote (millions UI -> billions `currentMoney`) incorporating host risk appraisal (`cwic_bank_assess_host`).
