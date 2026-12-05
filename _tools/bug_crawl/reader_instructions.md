# Bug-crawl reader instructions (Phase 2)

Mod root: `C:\Users\Luke\Documents\Paradox Interactive\Hearts of Iron IV\mod\ColdWarIronCurtain\Cold War Iron Curtain`
(HOI4 mod, Cold War 1950+). Vanilla game for reference: `D:\SteamLibrary\steamapps\common\Hearts of Iron IV`
(engine docs in `documentation/effects_documentation.md`, `triggers_documentation.md`).

Your shard file lists files + line ranges and the Phase 1 (deterministic) findings for them.

0. MANDATORY: you are not done until every listed range has been read with the Read tool. Do not stop
   after a regex sweep or a sample. Script checks are only acceptable for long runs of generated,
   near-identical blocks, and you must still Read every hand-written section.
1. Read EVERY listed file range fully with the Read tool (use offset/limit chunks of ~1500 lines). Do not skim.
   You may Grep elsewhere in the mod to confirm a suspicion (e.g. whether a scripted effect, flag, event or
   character id exists), but stay focused on your files.
2. Report LOGIC bugs only, each with exact `file:line`:
   - wrong scope, or ROOT/FROM/PREV/THIS mixups (e.g. FROM in a decision without a target, PREV at wrong depth)
   - conditions always or never true (e.g. `NOT = { tag = X }` inside a block only for X, impossible AND, has_country_flag on a global flag)
   - effects that cancel out (add then immediately remove the same idea/flag/value)
   - dead-end event chains (option fires an event that is missing, or a chain that can never progress)
   - copy-paste errors (wrong tag, flag name, event id, idea, state id compared with its siblings)
   - variables used before they are set / read from the wrong scope
   - silently ignored keyword typos (misspelled effect/trigger/key the engine ignores, e.g. `has_coutnry_flag`, `ai_chace`, `limit` missing inside `every_*` so it applies to all)
   - Phase 1 findings in your files that you can confirm are real bugs (not just missing loc/gfx)
3. Ignore style, formatting, balance, missing localisation/sprites, and commented-out code.
4. Be precise; prefer fewer, solid findings. No speculation without evidence in the text.

Output: write a JSON array to `C:\Users\Luke\Documents\Paradox Interactive\Hearts of Iron IV\mod\ColdWarIronCurtain\_tools\bug_crawl\findings\<shard>.json`
(write `[]` if none). Each item:
`{"file": "common/…/x.txt", "line": 123, "category": "copy-paste|scope|always-true|always-false|cancel-out|dead-end|var-unset|typo|other", "summary": "one sentence", "evidence": "the relevant line(s) quoted, plus why", "suggested_fix": "minimal concrete edit, or null if intent unclear"}`
Paths are relative to the mod root above. Do NOT edit any mod file. Your final reply: just `<shard>: N findings` (and note any range you could not read).
