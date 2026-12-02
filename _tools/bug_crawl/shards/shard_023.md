# shard_023

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_effects/KMT_China_scripted_effects.txt` lines 1-1249
- `common/scripted_effects/KOR_Scripted_Effects.txt` lines 1-276
- `common/scripted_effects/LIB_scripted_effects.txt` lines 1-96
- `common/scripted_effects/MLA_scripted_effects.txt` lines 1-1076
- `common/scripted_effects/Mercenaries.txt` lines 1-26
- `common/scripted_effects/Missionary_Special_Scripted_Effects.txt` lines 1-135
- `common/scripted_effects/Morrocco_Faction_UI.txt` lines 1-465
- `common/scripted_effects/NATO_scripted_effects.txt` lines 1-1046
- `common/scripted_effects/NEP_scripted_effects.txt` lines 1-124
- `common/scripted_effects/PHI.txt` lines 1-29
- `common/scripted_effects/POR_scripted_effects.txt` lines 1-42
- `common/scripted_effects/PRC_49_66_scripted_effects.txt` lines 1-1758
- `common/scripted_effects/PRC_70s_scripted_effects.txt` lines 1-548
- `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt` lines 1-1988
- `common/scripted_effects/PRC_scripted_effects.txt` lines 1-736
- `common/scripted_effects/Pensions.txt` lines 1-53
- `common/scripted_effects/RCO_effects.txt` lines 1-143

## Phase 1 findings touching these files

- [country flags checked but never set] `NMC_INTEGRATED` checked at `common/scripted_effects/Morrocco_Faction_UI.txt:370`
- [country flags checked but never set] `NMC_REBELLION` checked at `common/scripted_effects/Morrocco_Faction_UI.txt:371`
- [global flags set but never checked] `WARLORD_ERA_2` set at `common/scripted_effects/Morrocco_Faction_UI.txt:269`
- [state flags checked but never set] `NMC_PRESENT` checked at `common/scripted_effects/Morrocco_Faction_UI.txt:380`
- [state flags set but never checked] `Red_Spear_Base` set at `common/scripted_effects/Morrocco_Faction_UI.txt:271`, `common/scripted_effects/Morrocco_Faction_UI.txt:272`
- [global flags set but never checked] `NATO_Aegean_Shield_Failed` set at `common/scripted_effects/NATO_scripted_effects.txt:593`
- [country flags set but never checked] `allowance_less` set at `common/scripted_effects/PRC_70s_scripted_effects.txt:23`
- [country flags set but never checked] `allowance_more` set at `common/scripted_effects/PRC_70s_scripted_effects.txt:6`, `common/scripted_effects/PRC_70s_scripted_effects.txt:59`
- [country flags set but never checked] `PRC_Major_Pop1_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1702`
- [country flags set but never checked] `PRC_Major_Pop2_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1709`
- [country flags set but never checked] `PRC_Major_Pop3_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1716`
- [country flags set but never checked] `PRC_Marginalized_Pop12_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1779`
- [country flags set but never checked] `PRC_Marginalized_Pop13_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1786`
- [country flags set but never checked] `PRC_Marginalized_Pop14_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1793`
- [country flags set but never checked] `PRC_Ordinary_Pop10_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1765`
- [country flags set but never checked] `PRC_Ordinary_Pop11_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1772`
- [country flags set but never checked] `PRC_Ordinary_Pop4_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1723`
- [country flags set but never checked] `PRC_Ordinary_Pop5_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1730`
- [country flags set but never checked] `PRC_Ordinary_Pop6_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1737`
- [country flags set but never checked] `PRC_Ordinary_Pop7_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1744`
- [country flags set but never checked] `PRC_Ordinary_Pop8_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1751`
- [country flags set but never checked] `PRC_Ordinary_Pop9_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1758`
- [country flags set but never checked] `PRC_Pop_visible_flag` set at `common/scripted_effects/PRC_Generic_GUI_scripted_effects.txt:1700`
