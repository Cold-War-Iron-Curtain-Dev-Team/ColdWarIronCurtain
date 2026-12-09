# Ledger: 50s_PAK

## Shared-file edits

### 1. `common/national_focus/50s_IRQ.txt` (IRQ family owns it; apply only if the IRQ worker agrees)
Reason: the Baghdad Pact focus gives Pakistan CENTO membership even if Pakistan is communist (Rawalpindi coup path) or at war with Iraq.

old text:
```
			PAK = {
				add_ideas = CENTO_member
			}
```
new text:
```
			PAK = {
				if = {
					limit = {
						NOT = { has_government = communism }
						NOT = { has_idea = CENTO_member }
					}
					add_ideas = CENTO_member
				}
			}
```

No other shared-file edits. `CWIC_focus_tree_transitions.txt` is unchanged and still valid (PAK block reads only `tag = PAK` and `has_government = communism`).

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `RAJ_DELHI_PACT_ACCEPTED` (RAJ) | `india.52` option a (India's Liaquat-Nehru Pact focus) | `PAK_Engage_India` | India accepted the Delhi Pact; Engage with India gives +2% stability |
| `PAK_50s.1` (OMA event) | `PAK_Discuss_Gwadar` | Oman | Oman sells or refuses Gwadar |
| `PAK_Gwadar_Purchased` / `PAK_Gwadar_Refused` (PAK) | `PAK_50s.1` | none yet (wanted: Oman tree, 60s PAK Gwadar port content) | outcome of the Gwadar offer |
| `PAK_50s.2` (USA event) | `PAK_Most_Allied_Ally` | USA | Pakistan asks for a US guarantee |
| `PAK_US_Defence_Agreement` / `PAK_US_Defence_Refused` (PAK) | `PAK_50s.2` | none yet (wanted: USA_FP_50s South Asia focuses, 60s PAK `PAK_Reassess_American_Relationship`) | whether the US committed to Pakistan's defence |
| `Establish_SEATO.2` / `CENTO_member` | USA_FP_50s `USA_50s_Establish_SEATO`, 50s_IRQ Baghdad Pact | `PAK_Join_CENTO_and_SEATO` (bypass when both held) | membership already granted by the founding trees |
| `balanced_development` (PAK) | `PAK_ECON.1-5` East options | `Ayub_Khan.1` | decides civil-military alliance vs East Pakistan revolt in 1958 |
| `PAK_50s.5` (SOV event) | `PAK_Soviet_Advisors` | USSR | communist Pakistan asks for advisors and Soviet sphere entry |
| `PAK_Soviet_Advisors_Accepted` / `PAK_Soviet_Advisors_Refused` (PAK) | `PAK_50s.5` | none yet (wanted: Soviet trees' South Asia content) | outcome of the request |
| `PAK_50s.7` (hidden, PAK) | `PAK_Join_CENTO_and_SEATO` | itself (30-day re-check) | adds CENTO_member on/after 23 Sep 1955 |
