# shard_077

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_guis/ROC_50s_Warlord_scripted_gui.txt` lines 1-3921
- `common/scripted_guis/ROC_Taiwan_50s_scripted_gui.txt` lines 1-248
- `common/scripted_guis/ROM_diplomacy_scripted_gui.txt` lines 1-1
- `common/scripted_guis/SIA_gui.txt` lines 1-289
- `common/scripted_guis/SOV_andropov.txt` lines 1-17
- `common/scripted_guis/Secret_Swf_Project.txt` lines 1-2157
- `common/scripted_guis/South_Vietnam_gui.txt` lines 1-2737
- `common/scripted_guis/Soviet_Leadership_gui.txt` lines 1-90
- `common/scripted_guis/Special_News_Events_scripted_gui.txt` lines 1-22
- `common/scripted_guis/State_Category.txt` lines 1-342
- `common/scripted_guis/TUR.txt` lines 1-18
- `common/scripted_guis/Trade_Tab.txt` lines 1-125
- `common/scripted_guis/UN_Tab.txt` lines 1-1425

## Phase 1 findings touching these files

- [country flags set but never checked] `selected_area_manchuria_independent` set at `common/scripted_guis/ROC_50s_Warlord_scripted_gui.txt:1539` (cleared too)
- [country flags set but never checked] `Binh_Xuyen_Facilities_Seized` set at `common/scripted_guis/South_Vietnam_gui.txt:61`
- [country flags set but never checked] `Cao_Dai_Facilities_Seized` set at `common/scripted_guis/South_Vietnam_gui.txt:110`
- [country flags set but never checked] `Harmonist_Facilities_Seized` set at `common/scripted_guis/South_Vietnam_gui.txt:159`
- [country flags set but never checked] `Hoa_Hao_Facilities_Seized` set at `common/scripted_guis/South_Vietnam_gui.txt:214`
- [country flags set but never checked] `Lien_Minh_Facilities_Seized` set at `common/scripted_guis/South_Vietnam_gui.txt:298`
- [country flags set but never checked] `UMDC_Facilities_Seized` set at `common/scripted_guis/South_Vietnam_gui.txt:268`
- [country flags checked but never set] `Special_News` checked at `common/scripted_guis/Special_News_Events_scripted_gui.txt:9`
- [global flags checked but never set] `un_sec_reform` checked at `common/scripted_guis/UN_Tab.txt:101`, `common/scripted_guis/UN_Tab.txt:115`, `common/scripted_guis/UN_Tab.txt:124` (+9 more)
