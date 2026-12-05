# shard_060

Files (path relative to `Cold War Iron Curtain/`, line ranges inclusive):

- `common/decisions/JAP_decisions.txt` lines 1-3440
- `common/decisions/JSD_Insurgency.txt` lines 1-290
- `common/decisions/Jebel_Adkhar_War.txt` lines 1-435
- `common/decisions/KLFA_Decisions.txt` lines 1-407
- `common/decisions/KMT_China_decisions.txt` lines 1-4481
- `common/decisions/KOR_Military_Faction_Strength.txt` lines 1-70
- `common/decisions/KOR_Ministry_of_National_Defense.txt` lines 1-1886
- `common/decisions/KOR_National_Assembly.txt` lines 1-3189
- `common/decisions/Kashmir_Decisions.txt` lines 1-5
- `common/decisions/MD4_NATO.txt` lines 1-184
- `common/decisions/MLA.txt` lines 1-20
- `common/decisions/Malayan_Emergency.txt` lines 1-404
- `common/decisions/Morrocco_Decisions.txt` lines 1-189
- `common/decisions/NIC.txt` lines 1-62
- `common/decisions/October_War_Decisions.txt` lines 1-280
- `common/decisions/PHI_Decisions.txt` lines 1-773

## Phase 1 findings touching these files

- [country flags checked but never set] `LDP_Kishi_Retires` checked at `common/decisions/JAP_decisions.txt:2004`, `common/decisions/JAP_decisions.txt:2258`, `common/decisions/JAP_decisions.txt:2379` (+5 more)
- [country flags checked but never set] `CCW_Over` checked at `common/decisions/KMT_China_decisions.txt:583`, `common/on_actions/wars_end_on_actions.txt:259`, `common/on_actions/wars_end_on_actions.txt:277` (+3 more) — set as global flag instead
- [country flags set but never checked] `KMT_concluded_ninety_divisions` set at `common/decisions/KMT_China_decisions.txt:4035`
- [global flags checked but never set] `ROC_Taiwan` checked at `common/decisions/KMT_China_decisions.txt:2209`, `common/decisions/KMT_China_decisions.txt:2235`, `common/decisions/KMT_China_decisions.txt:2261` (+5 more)
- [global flags set but never checked] `KMT_defended_by_SEATO` set at `common/decisions/KMT_China_decisions.txt:1374`
- [global flags set but never checked] `roc_counteroffensive` set at `common/decisions/KMT_China_decisions.txt:706`
- [country flags checked but never set] `the_anticommunism_education_act_enabled` checked at `common/decisions/KOR_National_Assembly.txt:576`
- [country flags checked but never set] `the_cultural_interactions_and_development_act_enabled` checked at `common/decisions/KOR_National_Assembly.txt:620`
- [country flags checked but never set] `NATO_Ratified_@ROOT` checked at `common/decisions/MD4_NATO.txt:136`
- [country flags checked but never set] `aliyah_ended` checked at `common/decisions/Morrocco_Decisions.txt:124`
