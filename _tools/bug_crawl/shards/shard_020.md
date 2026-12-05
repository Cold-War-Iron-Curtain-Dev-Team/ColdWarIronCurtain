# shard_020

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/scripted_effects/Indochina_Theater_Effects.txt` lines 1-5446
- `common/scripted_effects/Initialization.txt` lines 1-9014
- `common/scripted_effects/JAP_GetJapanesePercentages.txt` lines 1-540

## Phase 1 findings touching these files

- [country flags checked but never set] `FRA_Geneva_Negotiations_Complete` checked at `common/scripted_effects/Indochina_Theater_Effects.txt:237`
- [country flags checked but never set] `USA_Geneva_Negotiations_Complete` checked at `common/scripted_effects/Indochina_Theater_Effects.txt:261`
- [country flags checked but never set] `VIE_Geneva_Negotiations_Complete` checked at `common/scripted_effects/Indochina_Theater_Effects.txt:273`
- [country flags checked but never set] `VIN_Geneva_Negotiations_Complete` checked at `common/scripted_effects/Indochina_Theater_Effects.txt:249`
- [global flags set but never checked] `Laos_Pathet_Released` set at `common/scripted_effects/Indochina_Theater_Effects.txt:3399`
- [global flags set but never checked] `Laos_Raid_Timer_Expired` set at `common/scripted_effects/Indochina_Theater_Effects.txt:3883` (cleared too)
- [Idea references to undefined ideas] `STRUGGLE_INDO_ARMY_LEVEL_[PHASE]` (add_ideas) at `common/scripted_effects/Indochina_Theater_Effects.txt:398`
- [Idea references to undefined ideas] `STRUGGLE_INDO_ECON_LEVEL_[PHASE]` (add_ideas) at `common/scripted_effects/Indochina_Theater_Effects.txt:399`
- [Idea references to undefined ideas] `STRUGGLE_INDO_GOVT_LEVEL_[PHASE]` (add_ideas) at `common/scripted_effects/Indochina_Theater_Effects.txt:400`
- [Idea references to undefined ideas] `STRUGGLE_INDO_DIPL_LEVEL_[PHASE]` (add_ideas) at `common/scripted_effects/Indochina_Theater_Effects.txt:401`
- [state flags checked but never set] `HDI7` checked at `common/scripted_effects/Initialization.txt:36`, `common/scripted_effects/Initialization.txt:438`, `common/scripted_effects/Initialization.txt:500` (+4 more)
- [state flags checked but never set] `HDI8` checked at `common/scripted_effects/Initialization.txt:23`, `common/scripted_effects/Initialization.txt:445`, `common/scripted_effects/Initialization.txt:507` (+4 more)
- [state flags set but never checked] `grid_level_1` set at `common/scripted_effects/Initialization.txt:426`, `common/scripted_effects/Initialization.txt:433`, `common/scripted_effects/Initialization.txt:440` (+13 more)
- [state flags set but never checked] `grid_level_2` set at `common/scripted_effects/Initialization.txt:551`, `common/scripted_effects/Initialization.txt:558`, `common/scripted_effects/Initialization.txt:565` (+9 more)
- [state flags set but never checked] `grid_level_3` set at `common/scripted_effects/Initialization.txt:678`, `common/scripted_effects/Initialization.txt:685`, `common/scripted_effects/Initialization.txt:692` (+5 more)
- [state flags set but never checked] `telecoms_level_1` set at `common/scripted_effects/Initialization.txt:427`, `common/scripted_effects/Initialization.txt:434`, `common/scripted_effects/Initialization.txt:441` (+11 more)
- [state flags set but never checked] `telecoms_level_2` set at `common/scripted_effects/Initialization.txt:496`, `common/scripted_effects/Initialization.txt:503`, `common/scripted_effects/Initialization.txt:510` (+9 more)
- [state flags set but never checked] `telecoms_level_3` set at `common/scripted_effects/Initialization.txt:629`, `common/scripted_effects/Initialization.txt:636`, `common/scripted_effects/Initialization.txt:679` (+4 more)
- [state flags set but never checked] `telecoms_level_4` set at `common/scripted_effects/Initialization.txt:751`, `common/scripted_effects/Initialization.txt:758`, `common/scripted_effects/Initialization.txt:765`
