# VIE_60s ledger

Shared-file edits: none.

Proposed only if the tree is revived (needs approval; do not apply otherwise):

- file: `common/scripted_effects/CWIC_focus_tree_transitions.txt`, inside `cwic_update_scheduled_focus_tree`, as a new top-level `if` after the RAJ block
- new text:
```
	if = {
		limit = {
			tag = VIE
			date > 1959.12.31
			NOT = { has_country_flag = focus_tree_60_reset }
			OR = {
				has_focus_tree = VIE_Bao_Dai_50
				has_focus_tree = VIE_CuongDe_50
			}
		}
		load_focus_tree = { tree = VIE_60s keep_completed = yes }
		set_country_flag = focus_tree_60_reset
	}
```
- reason: the only loader was removed in commit 11a589dca9 (2019).

Hooks: none created. Wanted, if revived: VIE reads `Diem_Coup.1` / the `VIE_Duong_Van_Minh` leader set by `USA_CIA_Shared_60s.txt:1595` to bypass its own coup focuses.
