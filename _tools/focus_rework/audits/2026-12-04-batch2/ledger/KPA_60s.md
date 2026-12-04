# KPA_60s ledger

## Shared-file edits

none

## Hooks (flags and events other trees can read)

| Flag / event | Setter | Reader (wanted) | Meaning |
|---|---|---|---|
| `KPA_60s_treaty_SOV`, `KPA_60s_treaty_PRC` (KPA country flags) | KPA_60s.7 accept (Emphasize Neutrality in the Sino-Soviet Split) | SOV / PRC 1960s trees | 1961 Treaty of Friendship, Cooperation and Mutual Assistance signed |
| `KPA_60s_soviet_dispute`, `KPA_60s_soviet_thaw` | Soviet-Korean Dispute; KPA_60s.8 accept (Soviet Rapprochement) | SOV Khrushchev/Brezhnev trees | Moscow-Pyongyang cooling 1962-64 and Kosygin thaw 1965 |
| `KPA_60s_sided_with_soviets`, `KPA_60s_sided_with_mao` | Side with the Soviets / Side with Mao | PRC_60s, SOV trees | North Korea's side after the Anti-Juche coup |
| `KPA_60s_alignment_accepted` | KPA_60s.2 accept | SOV / PRC | Patron took KPA into its sphere |
| `KPA_60s_accepted_partition` | Accept the Partition of Korea | KOR_60s | North drops claims on the South (cores removed) |
| `KPA_60s_unit_124_formed` | Commando Training | KOR_60s (Blue House Raid response) | Unit 124 exists; raid success weight raised |
| `KPA_60s_vin_pilots_accepted`, `KPA_60s_vin_aid_accepted` | KPA_60s.4 / .5 accept | VIN 1960s tree | Korean pilots in North Vietnam; Korean aid received |
| `KPA_60s_cuba_ties` | KPA_60s.6 accept | Cuba_60s | Cuba-DPRK friendship |
| `KPA_60s_ddr_cooperation`, `KPA_60s_rom_cooperation` | KPA_60s.9 accept | DDR / ROM trees | Technical cooperation agreed |
| `CWIC_volunteers_to_VIN` | Send Pilots to North Vietnam, Send Expeditionary Force | `common/ai_strategy/Volunteer.txt` (existing block) | AI volunteer intent for Vietnam |
| `KOR_RAID.1` / `KOR_RAID.2` (existing) | Initiate the Blue House Raid | KOR_60s Blue House marker (existing) | unchanged |
| `dmz_conflict.1` (existing) | Initiate the DMZ Conflict | KOR_DMZ_Conflict.txt (existing) | now gated after 1 Oct 1966 |
