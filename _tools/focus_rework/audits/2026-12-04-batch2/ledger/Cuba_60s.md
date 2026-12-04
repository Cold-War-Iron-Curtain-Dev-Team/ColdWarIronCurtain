# Cuba_60s ledger

## Shared-file edits

### 1. `Cold War Iron Curtain/events/CubanMissileCrisis.txt` (cubamc.27, option a)

Old text:
```
		name = cubamc.27.a2
		SOV = { country_event = { id = cubamc.4 days = 1 } } 
```
New text:
```
		name = cubamc.27.a2
		set_country_flag = CUB_accepted_soviet_missiles
		SOV = { country_event = { id = cubamc.4 days = 1 } } 
```
Reason: the Cuban focus "The Cuban Missile Crisis" opened only while `SOV` held `Cuban_Missiles`. The crisis events clear that flag after about 50 days, so Cuba could miss the window. The focus now also accepts a lasting Cuban flag. Without this edit the focus still works on the old SOV-flag window.

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `CUB_accepted_soviet_missiles` (country, CUB) | cubamc.27 option a (ledger edit above) | Cuba_60s `CUB_the_cuban_missile_crisis` available/bypass | Cuba agreed to host Soviet missiles |
| `CUB_60s_route_counterrevolution` / `CUB_60s_route_exile_government` / `CUB_60s_route_revolution` / `CUB_60s_route_posadist` | Cuba_60s route markers | none yet (for later Cuban content / a 1970s tree) | Which government the 1960s tree started under |
| `CUB_usa_deal_accepted` / `CUB_usa_deal_refused` | cuba.4100 (USA) | none yet; USA trees could read | Whether Washington took Cuba into its sphere |
| `CUB_soviet_guarantee_given` | cuba.4102 (SOV) | none yet; Soviet trees could read | Moscow guaranteed Cuba |
| `CUB_hosts_soviet_missiles` | Cuba_60s `CUB_cuban_missiles` | none yet | Missile bases built |
| `CUB_hosted_olas_conference` | Cuba_60s `CUB_international_meeting_in_havana` | none yet; Latin American guerrilla content could read | OLAS conference held in Havana |
| `CWIC_volunteers_to_COG` | Cuba_60s Ventures in Africa / Support the Congo | `common/ai_strategy/Volunteer.txt` (existing COG block) | AI intent to send volunteers to Congo |
| cuba.4100-4106 | Cuba_60s focuses | USA / SOV / PRC answer | Two-ended requests; replies cuba.4198 / cuba.4199 |

Wanted (not built): USA trees reading `CUB_usa_deal_accepted`; JFK `USA_60s_Launch_the_Bay_of_Pigs` could skip when `CUB_60s_route_counterrevolution` is set (Cuba already anti-communist).
