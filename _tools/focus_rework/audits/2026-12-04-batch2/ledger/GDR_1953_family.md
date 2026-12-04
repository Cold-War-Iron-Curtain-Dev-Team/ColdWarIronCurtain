# Ledger: GDR_1953_family

## Shared-file edits

### 1. `events/Hungarian_Revolution.txt` (HUNGARIAN_REV.3, option a, lines 38-47)

Reason: `DDR_1956_hungarian_aftershock` is a DDR-scope effect (it checks DDR's own `DDR_1956_unrest_active` flag and fires DDR_1956.2 on the current scope) but is called in the scope of the country receiving HUNGARIAN_REV.3, so it never does anything. The `Ulbricht_Victory_53` gate also excluded every non-Ulbricht SED cabinet. The effect already checks whether the 1956 unrest is active, so the gate is unnecessary.

old text:
```
		hidden_effect = {
			if = {
				limit = {
					DDR = {
						has_country_flag = Ulbricht_Victory_53
					}
				}
				DDR_1956_hungarian_aftershock = yes
			}
		}
```
new text:
```
		hidden_effect = {
			if = {
				limit = { country_exists = DDR }
				DDR = { DDR_1956_hungarian_aftershock = yes }
			}
		}
```

Without this edit the 1956 crisis still resolves (fallback on 1 January 1957 in `DDR_1950s_on_actions.txt`), but the Hungarian stage (DDR_1956.2, -0.10 government support) never fires, so the Steinhoff/Ackermann outcomes become much rarer.

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `DDR_1956_unrest_active` (country, DDR) | DDR_1956.1 (fired by `on_monthly_DDR` in new `common/on_actions/DDR_1950s_on_actions.txt` from 28 Jun 1956 on an SED cabinet tree) | `DDR_1956_hungarian_aftershock`, `DDR_1956_resolve_unrest`, `DDR_1956_high_unrest` | 1956 bloc unrest has reached East Germany |
| `DDR_1956_hungarian_aftershock` (country, DDR) | DDR_1956.2 (via HUNGARIAN_REV.3 after ledger edit 1) | `on_monthly_DDR` (resolves crisis) | Hungarian rising deepened the crisis |
| `DDR_1956_steinhoff_path` / `DDR_1956_ackermann_path` / `DDR_1956_unrest_contained` | DDR_1956.3 | none yet (GDR_1960s could read them) | 1956 outcome |
| `WGR_Refused_Elections` (global) | Wirth.15 option b; now also `GDR_Call_for_German_Wide_Elections` when West Germany does not exist or is at war with DDR | `GDR_Announce_General_Elections_for_1955` | Bonn refused all-German elections |
| `WGR_Accepted_Elections` (global) | Wirth.15 option a | `GDR_The_Unification_of_Germany` | Bonn accepted all-German elections; wanted reader on WGR side (WGR_Adenauer_53) |
| Wanted: loader for `GDR_1957_Neumann` | none | — | Tree is never loaded (see report) |
