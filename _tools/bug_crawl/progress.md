# Bug crawl progress (orchestrator notes)

Readers launched: shards 001-120. Next to launch: 121.

Rate-limit interrupted, resumed (2026-12-01): 048 056 066 067 070 071 072 073 075 076 077 078 079 080

All rate-limited readers 081-094 RESUMED (messages sent). Next: launch 095+ as slots free.
(old list kept for reference:)
- 081 adea168849c81ae34
- 082 a3fac67c7a5660326
- 083 a5c4584ede30fe104
- 084 a37f22e544808e7c1
- 085 a3124e4ff94b706c4
- 086 a6541ffa252bb8035
- 087 af28743cf87f31579
- 088 a155b85abe634aec8
- 089 a6f588fffe7f7114b
- 090 a2bb4228debb13aaf
- 091 a67417a2b9812c27b
- 092 a77d8d27c1c9fca60
- 093 a4adf13949ec21f04
- 094 a14cf7d35b3248589

Partial-read shards re-run: 017 020 030 033 (all completed full read).
Script-checked generated content (acceptable): 066(rgo_northamerica), 008-013, 031, 063, 064, 038(part), 045(part), 057(part).

Notes for Phase 1 checker improvements (for REPORT):
- events fired via start_border_war on_win/on_lose/on_cancel not indexed -> false "never fired".
- flag case sensitivity questions (ROC_Taiwan vs ROC_taiwan, XSM_Revolt).
- Recurring unverified pattern: duplicate `immediate = {}` blocks in events (needs in-game check).
- Conflict: set_autonomy key autonomy_state vs autonomous_state -> verify against vanilla.

Verification plan: candidates batched ~15 per batch by file; 2 independent refuter agents per batch (medium effort).

Orchestrator fact check: vanilla uses BOTH `autonomy_state` (525x) and `autonomous_state` (60x) inside set_autonomy; docs show autonomy_state. Treat findings claiming either key is ignored as REFUTED unless proven otherwise.
- Recurring unverified: duplicate completion_reward / available blocks in one focus (which one wins?). Needs vanilla evidence or in-game test.
