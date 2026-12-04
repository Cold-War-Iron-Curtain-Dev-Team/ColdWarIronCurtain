# Ledger: Poland_1949

## Shared-file edits

none (proposals without exact edits are rows 46, 47, 49, 50 in `Poland_1949_audit.csv`).

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `POL_october_leader_set` (POL) | `Polish_October.1` both options; Gomulka Thaw / Zawadzki focus fallback | Gomulka Thaw / Zawadzki focus | Leader already set by the event; focus must not create another |
| `POL_1950s.1` (to SOV) | Request Further Soviet Economic Aid | SOV (any tree) | Credit request; answer sets `POL_soviet_credit_granted` or `POL_soviet_credit_refused` on POL |
| `POL_1950s.3` (to USA) | Expand Western Ties | USA (any tree) | Credit request; accept sets `USA_credits_to_POL` (USA) and `POL_us_credit_granted` (POL), refuse sets `POL_us_credit_refused` |
| `POL_soviet_credit_granted`, `POL_us_credit_granted` | events above | wanted: `POL_60s.txt` (Comecon Aid, Western focuses) | Which patron financed Poland in 1957-59 |
| `COMECON_satisfaction` (POL) | Resist Comecon Demands (-10) | `COMECON_crisis_check_windows` | Below 35 between June and December 1956 starts COMECON crisis 2 (Poland) |
| `COMECON_member_join` | Increase Trade within the East Bloc | COMECON system | Rejoins Comecon if Poland left it |
| `POL_Radical` | Deny the Katyn Massacre (unchanged) | `POL_60s.txt` | Natolin path carried into the 1960s tree |
