# HUN_50s_60s ledger

## Shared-file edits

### 1. 1960 handover from the 1950s tree to the Kádár tree (required)

- **File:** `Cold War Iron Curtain/common/scripted_effects/CWIC_focus_tree_transitions.txt` (`cwic_update_scheduled_focus_tree`, directly after the FRA block, before the RAJ block)
- **Old text:**
```
		load_focus_tree = { tree = FRA_1960s keep_completed = yes }
		set_country_flag = focus_tree_60_reset
	}
	if = {
		limit = { tag = RAJ has_focus_tree = INDIA_50s }
```
- **New text:**
```
		load_focus_tree = { tree = FRA_1960s keep_completed = yes }
		set_country_flag = focus_tree_60_reset
	}
	if = {
		limit = {
			tag = HUN
			has_focus_tree = 1950s_Hungary
			date > 1959.12.31
			has_government = communism
			NOT = { has_completed_focus = HUN_The_Next_Stage_of_Liberalization }
		}
		load_focus_tree = { tree = HUN_60s_Kadar keep_completed = yes }
		set_country_flag = focus_tree_60_reset
	}
	if = {
		limit = { tag = RAJ has_focus_tree = INDIA_50s }
```
- **Reason:** `HUN_60s_Kadar` is never loaded anywhere. Both trees had country weight 10, so the game picked one at random at start; the Kádár tree now has weight 0 and is meant to be reached only by this swap. Communist Hungary that did not take Nagy's revolutionary path gets the Kádár tree from 1960; a revolutionary (trotskyist) Hungary keeps the 1950s tree. HUN is not in the generic Jan–Feb list, so the block does not clash with it. Until this lands, the Kádár tree is unreachable.

### 2. Revolution chain stalls without China (proposed)

- **File:** `Cold War Iron Curtain/events/Hungarian_Revolution.txt` (`HUNGARIAN_REV.11`, option a)
- **Old text:**
```
		name = HUNGARIAN_REV.11.a
		PRC = { country_event = HUNGARIAN_REV.12 }
```
- **New text:**
```
		name = HUNGARIAN_REV.11.a
		if = {
			limit = { country_exists = PRC }
			PRC = { country_event = HUNGARIAN_REV.12 }
		}
		else = {
			SOV = { country_event = HUNGARIAN_REV.14 }
		}
```
- **Reason:** if PRC does not exist the 1956 chain stops at REV.11 and neither `HUN_Nagys_Falling_Out_From_Moscow` nor `HUN_The_Next_Stage_of_Liberalization` is auto-completed. The focus-side fallback (both now open after 1 June 1957 by government) covers it, but the event chain should still resolve. REV.14 is what PRC's option a sends anyway.

### 3. Possible double Kádár leader (optional, unverified)

- **File:** `Cold War Iron Curtain/events/Hungarian_Revolution.txt` (`HUNGARIAN_REV.22`, crushed branch)
- **Change:** set a country flag on HUN (e.g. `HUN_Kadar_Installed_By_Revolution`) where the Kádár leader is created, so the 1950s focus `HUN_Kadars_Rule` can skip leader creation. Not applied on the focus side yet; check in game whether two Kádár portraits appear.

## No change needed

- `common/ai_focuses/HUN.txt`: no focus ids were renamed.
- Readers of HUN focus ids (WGR_Franke_53, WGR_Junta_Gehlen, WGR_Junta_Speidel read Next_Stage / Nagys_Falling_Out; IC_Consumer_Goods reads NEM and Expanding_Goulash; decision categories read Consider_Western_Loans): all ids still exist and are still completable.
- `Loan_Repayment_Enabled` (read by IC_Financial_Decisions) is still set.

## Hooks (new flags, no readers yet)

- `HUN_Moscow_Backs_New_Course` / `HUN_Moscow_Rejects_New_Course` (HUN): Soviet answer to Seek Approval from Moscow.
- `HUN_YUG_Rapprochement` / `HUN_YUG_Rapprochement_Refused` (HUN), `YUG_HUN_Rapprochement` (YUG): Outreach to Yugoslavia outcome. YUG trees could read the YUG flag.
- `HUN_Soviet_Aid_Granted` / `HUN_Soviet_Aid_Refused` (HUN): Expand Soviet Aid outcome.
- `HUN_Joined_Prague_Intervention` (HUN): Hungary took part in the 1968 intervention. CZE 1960s content could read it.
- `HUN_Biszku_Coup` (HUN): Biszku replaced Kádár.
