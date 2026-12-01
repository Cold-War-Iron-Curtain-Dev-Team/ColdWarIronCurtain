# shard_003

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_effects/CWIC_Demography_State_Display_Effects.txt` lines 1-1687
- `common/scripted_effects/CWIC_Econ_Change_scripted_effects.txt` lines 1-122
- `common/scripted_effects/CWIC_Enviroment.txt` lines 1-780
- `common/scripted_effects/CWIC_GDP_Growth_Effects.txt` lines 1-132
- `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt` lines 1-5005

## Phase 1 findings touching these files

- [state flags set but never checked] `Cultural_Region_NorthAmerica` set at `common/scripted_effects/CWIC_Demography_State_Display_Effects.txt:1567`, `common/scripted_effects/CWIC_Demography_State_Display_Effects.txt:1681`
- [country flags checked but never set] `global_enviro_treaty` checked at `common/scripted_effects/CWIC_Enviroment.txt:253`, `common/scripted_effects/CWIC_Enviroment.txt:267`
- [country flags checked but never set] `green_funding_program` checked at `common/scripted_effects/CWIC_Enviroment.txt:254`, `common/scripted_effects/CWIC_Enviroment.txt:268`
- [country flags set but never checked] `gdr_engaged_foreign_outreach` set at `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:881`, `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:892`, `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:924` (+5 more)
- [country flags set but never checked] `gdr_fln_arms_support` set at `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:666`
- [country flags set but never checked] `gdr_recognized_fln` set at `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:634`
- [country flags set but never checked] `gdr_sag_joint_reform_initiative` set at `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:3703`
- [country flags set but never checked] `gdr_support_bamileke` set at `common/scripted_effects/CWIC_GDR_Card_Game_Effects.txt:716`
