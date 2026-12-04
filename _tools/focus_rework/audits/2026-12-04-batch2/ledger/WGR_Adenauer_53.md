# Ledger: WGR_Adenauer_53

## Shared-file edits

none

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `WGR_Government_Confidence` balance of power | `WGR_Adenauer_53_A_Second_Adenauer_Government` (activates if absent) | `common/bop/WGR.txt`; wanted: WGR_Adenauer_57, Ollenhauer/Franke 53/57, WGR_60s | First activation of the existing WGR balance; later West German trees can move it with `add_power_balance_value` |
| `WGR_1955_Moscow_Agreement` / `WGR_1955_Moscow_Refused` (WGR country flags) | `Adenauer53.131` (SOV answer) | `WGR_Adenauer_53_Receive_the_Last_German_POWs_From_Soviets`; wanted: SOV Khrushchev/Malenkov trees | USSR opened relations and released POWs / refused |
| `WGR_1956_Saar_Treaty_Ratified` / `WGR_1956_Saar_Treaty_Refused` (WGR) | `Adenauer53.132` (FRA answer) | wanted: FRA_1950s | France ratified / refused the Saar return |
| `WGR_1953_EDC_Aid_Received` / `WGR_1953_EDC_Aid_Refused` (WGR) | `Adenauer53.130` (FRA answer) | none yet | French EDC arms delivery |
| `WGR_1957_Election_Dispatched` / `WGR_1957_Election_Resolved` (WGR) | `WGRElection.3`, prep focus, `on_daily_WGR` | `WGR_Adenauer_53_Prepare_for_the_1957_Federal_Election`; wanted: Ollenhauer_53/Franke_53 prep focuses (same pattern) | 1957 ballot started / decided |
