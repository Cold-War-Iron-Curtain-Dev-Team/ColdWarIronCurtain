# Ledger: KOR_1950s_terms

## Shared-file edits

none

## Hooks

| Flag or event | Setter | Reader | Meaning |
|---|---|---|---|
| `kor_leebeomseok` (country flag) | `events/KOR_50s_Events.txt` KOR_52conflict.6 | `KOR_election.1956` option g | Lee Beom-seok took power in 1952; his 1956 tree loads |
| `kor_changtaeksang` (country flag) | `events/KOR_50s_Events.txt` KOR_52conflict.7 | `KOR_election.1956` option h | Chang Taek-sang took power in 1952; his 1956 tree loads |
| `KOR_terms.1` (event to USA) | Chang Myon 1952, Chang Taek-sang 1956, Chough 1956, Chough RD 1956, Jang Joon-ha 1956 | USA (AI or player) | Korea asks for a closer economic partnership |
| `KOR_terms_us_cooperation_accepted` / `_refused` (KOR flags) | KOR_terms.1 | none yet (wanted: USA 1950s FP tree, KOR_60s) | Result of the economic request |
| `KOR_terms.2` (event to USA) | Chough Pyung-ok 1956 Request for More US Military Support | USA | Korea asks for weapons from the US stockpile |
| `KOR_terms_us_military_aid_accepted` / `_refused` (KOR flags) | KOR_terms.2 | none yet (wanted: USA_FP_50s) | Result of the arms request |
| `KOR_terms.3` (event to CHI) | Kim Koo 1952 Strengthen Relationships with the ROC | CHI | Korea proposes closer ties with Taipei |
| `KOR_terms_roc_ties_accepted` / `_refused` (KOR flags) | KOR_terms.3 | none yet (wanted: ROC_50s diplomacy) | Result of the ROC proposal |
| `KOR_terms.4` (event to SOV) | Cho Bong-am 1956 Settle Diplomatic Problems with the Second World | SOV | Korea proposes a quiet channel to Moscow |
| `KOR_terms_soviet_channel_open` / `_refused` (KOR flags) | KOR_terms.4 | none yet (wanted: SOV Khrushchev tree, KOR_60s) | Result of the Soviet channel |
| `kor_kimkoo`, `kor_52coup_dem`, `kor_leebeomseok`, `kor_changtaeksang` | 1952 coup events / 1956 election | none in KOR_60s (wanted) | Non-historical 1950s path, for a path-aware 1960 opener |
