# shard_108

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/national_focus/SOV_Molotov.txt` lines 1-1587
- `common/national_focus/SOV_Ogarkov.txt` lines 1-1130
- `common/national_focus/SOV_Stalin_Lives.txt` lines 1-1602
- `common/national_focus/SOV_Stalin_tree.txt` lines 1-652
- `common/national_focus/SOV_Troika.txt` lines 1-1704
- `common/national_focus/SOV_Ustinov.txt` lines 1-2693
- `common/national_focus/SOV_WW3_1950s.txt` lines 1-1019
- `common/national_focus/SOV_test_tree.txt` lines 1-164
- `common/national_focus/SWE_50s.txt` lines 1-2040
- `common/national_focus/SWK_RAJ_50s.txt` lines 1-3300

## Phase 1 findings touching these files

- [country flags checked but never set] `StalinLive` checked at `common/national_focus/SOV_Stalin_Lives.txt:18`
- [country flags checked but never set] `stalin_dead` checked at `common/national_focus/SOV_Stalin_Lives.txt:17` — set as global flag instead
- [country flags set but never checked] `SOV_death_penalty_restored` set at `common/national_focus/SOV_Stalin_tree.txt:300`
- [country flags set but never checked] `SOV_inner_circle_purged` set at `common/national_focus/SOV_Stalin_tree.txt:528`
- [country flags checked but never set] `StalinDie` checked at `common/national_focus/SOV_Troika.txt:14`
- [country flags set but never checked] `SOV_UST_Failure` set at `common/national_focus/SOV_Ustinov.txt:1844`
- [country flags set but never checked] `SOV_UST_Partial_Success` set at `common/national_focus/SOV_Ustinov.txt:1841`
- [country flags set but never checked] `SOV_UST_Success` set at `common/national_focus/SOV_Ustinov.txt:1835`
- [country flags checked but never set] `DPRK_Letter_Join_War` checked at `common/national_focus/SOV_WW3_1950s.txt:343`
- [country flags checked but never set] `LUX_Capped` checked at `common/national_focus/SOV_WW3_1950s.txt:623`
- [Focus references to undefined focuses] `SOV_German_Question` (prerequisite.focus) at `common/national_focus/SOV_test_tree.txt:41`
- [Focus references to undefined focuses] `SOV_German_Question` (prerequisite.focus) at `common/national_focus/SOV_test_tree.txt:69`
- [Focus references to undefined focuses] `SOV_Negotiate_German_Reunification` (prerequisite.focus) at `common/national_focus/SOV_test_tree.txt:98`
- [Focus references to undefined focuses] `SOV_Coup_WGR` (prerequisite.focus) at `common/national_focus/SOV_test_tree.txt:99`
- [Focus references to undefined focuses] `SOV_United_Germany` (prerequisite.focus) at `common/national_focus/SOV_test_tree.txt:132`
- [Idea references to undefined ideas] `nordic_union` (add_ideas) at `common/national_focus/SWE_50s.txt:724`
- [Idea references to undefined ideas] `nordic_union` (has_idea) at `common/national_focus/SWE_50s.txt:1397`
- [Idea references to undefined ideas] `nordic_union` (add_ideas) at `common/national_focus/SWE_50s.txt:1400`
