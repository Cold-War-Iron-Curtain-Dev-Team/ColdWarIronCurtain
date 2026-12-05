# shard_078

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_guis/US_CONGRESS.txt` lines 1-4536
- `common/scripted_guis/VIN.txt` lines 1-535
- `common/scripted_guis/WGR.txt` lines 1-534
- `common/scripted_guis/WMD_Chemical.txt` lines 1-24
- `common/scripted_guis/WMD_Tab.txt` lines 1-475
- `common/scripted_guis/YUG_opinions.txt` lines 1-25
- `common/scripted_guis/arab_league_mines_gui.txt` lines 1-123
- `common/scripted_guis/custom_bg.txt` lines 1-28
- `common/scripted_guis/demographics_gui.txt` lines 1-13
- `common/scripted_guis/eu_stuff.txt` lines 1-14
- `common/scripted_guis/influence_scripted_gui.txt` lines 1-448
- `common/scripted_guis/map_mode_GUI.txt` lines 1-30
- `common/scripted_guis/parliament_sample_scripted_gui.txt` lines 1-98
- `common/scripted_guis/pie_chart_scripted_gui.txt` lines 1-127
- `common/national_focus/00_titlebar_styles.txt` lines 1-60
- `common/national_focus/1950s_Afghanistan.txt` lines 1-3440
- `common/national_focus/1950s_Albania_Anti_Communist.txt` lines 1-1147

## Phase 1 findings touching these files

- [country flags checked but never set] `Dem_Negotiations` checked at `common/scripted_guis/US_CONGRESS.txt:3566`
- [state flags checked but never set] `Dem_Primary_Held` checked at `common/scripted_guis/US_CONGRESS.txt:1262`
- [global flags checked but never set] `influence_sphere_mapicons_disabled` checked at `common/scripted_guis/map_mode_GUI.txt:19`
- [global flags set but never checked] `afghan_paki_war` set at `common/national_focus/1950s_Afghanistan.txt:3057`
- [country flags set but never checked] `Is_In_Sphere` set at `common/national_focus/1950s_Albania_Anti_Communist.txt:252`, `common/national_focus/50s_NIC.txt:1621`, `common/national_focus/60s_KEN.txt:3930` (+162 more) (cleared too)
- [country flags set but never checked] `non_aligned_movement_member` set at `common/national_focus/1950s_Albania_Anti_Communist.txt:887`, `common/national_focus/50s_PER.txt:3279`, `common/national_focus/50s_SRT.txt:3610` (+7 more)
- [global flags set but never checked] `non_aligned_movement_founded` set at `common/national_focus/1950s_Albania_Anti_Communist.txt:888`, `common/national_focus/50s_PER.txt:3280`, `common/national_focus/50s_SRT.txt:3611` (+4 more)
