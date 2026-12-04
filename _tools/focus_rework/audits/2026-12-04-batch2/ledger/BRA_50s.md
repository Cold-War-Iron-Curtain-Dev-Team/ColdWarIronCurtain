# BRA_50s ledger

## Shared-file edits

none

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `BRA_Plano_de_Metas` (country) | focus `BRA_Kubitschek_50_Years` | `brazil.16` (events/Brazil.txt) | Kubitschek's Target Plan started; brazil.16 schedules Brasília's inauguration (brazil.19) after the 1960 tree swap if the capital has not moved |
| `BRA_Brasilia_Built` (country) | scripted effect `BRA_move_capital_to_brasilia` | `brazil.16`, `brazil.19`, `news.1647`; wanted: `BRA_60s.txt` | Capital is in Brasília |
| `BRA_Vargas_Martyr` (country) | focus `BRA_Vargas_Suicide` | wanted: `BRA_60s.txt` Goulart branch (PTB heir of the Carta-Testamento) | Vargas died in office |
| `BRA_Joined_US_Sphere` / `BRA_US_Sphere_Refused` | `brazil.23` (USA answer) | wanted: `BRA_60s.txt` Quadros "independent foreign policy" focuses | Brazil entered / was refused the US sphere |
| `BRA_South_American_Pact_member` (on the invitee) | `brazil.24` | `BRA_Machado_Economic_Block`, `BRA_invite_south_american_pact`; wanted: ARG/CHL/URU trees | Country signed Brazil's South American NAP |
| `BRA_US_Development_Loan` / `_Refused` | `brazil.21` | wanted: `BRA_60s.txt` / USA FP trees | US development credit granted or refused |
| `BRA_US_Military_Assistance` / `_Refused` | `brazil.22` | wanted: USA FP trees | 1952-style military assistance agreement |
| `BRA_Italy_Trade_Accord` / `_Refused` | `brazil.20` | wanted: ITA tree | Italo-Brazilian trade accord |
| `BRA_Interior_Link`, `BRA_OAS_Charter_Ratified`, `BRA_Gomes_US_Alignment` | Kubitschek roads/railways, OAS Charter, Always with America | none yet | Story state for later trees |
