# SOV_Molotov ledger

## Shared-file edits

none

(common/ideas/soviet.txt and the new localisation/english/SOV_Molotov_l_english.yml are owned by this family; SOV_focus_l_english.yml was not changed.)

## Hooks created

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| country flag `SOV_MOL_cuba_patron` (SOV) | SOV_Molotov.19 option a (CUB accepts) | SOV_help_cuba_industrialize, SOV_prepare_cuba_for_us_invasion | Cuba accepted Soviet patronage and joined the Soviet sphere |
| country flag `SOV_MOL_cuba_refused` (SOV) | SOV_Molotov.19 option b | SOV_Molotov.20 desc | Cuba declined |
| country flag `SOV_MOL_soviet_ally` (CUB) | SOV_Molotov.19 option a | none yet (Cuba_60s could read it) | Cuba sided with Molotov's USSR |
| global flag `SOV_MOL_cuba_fortified` | SOV_prepare_cuba_for_us_invasion | none yet (wanted: events/CubanMissileCrisis.txt) | Soviet arms delivered to Cuba |
| global flag `SOV_MOL_yugoslavia_reconciled` / `SOV_MOL_yugoslavia_condemned` | SOV_Molotov.22 | none yet (wanted: YUG_60s.txt) | Yugoslavia's answer to Molotov |
| country flag `SOV_MOL_defied_molotov` (bloc member) | SOV_Molotov.21 option b | none yet (wanted: POL/HUN/ROM/CZE/DDR/BUL 60s trees) | Bloc party refused Moscow's anti-revisionist line |
| country flag `SOV_MOL_cultural_exchange` / `_refused` (PRC, ALB) | SOV_Molotov.11 | none yet (wanted: PRC_60s, Albania) | Answer to Soviet cultural exchange |
| global flag `SOV_MOL_peaceful_coexistence_denounced` | SOV_denounce_peaceful_coexistence_doctrine | none yet (wanted: PRC_60s split content) | Moscow dropped peaceful coexistence |
| country flag `SOV_Komintern_Reestablished` (SOV) | SOV_revive_the_komintern (also Kaganovich) | none yet | Komintern revived |
| country flags `CWIC_volunteers_to_VIN`, `CWIC_volunteers_to_COG` | SOV_support_communist_and_anticolonial_insurgencies | common/ai_strategy/Volunteer.txt | AI volunteer intent |
