# Bug-crawl verifier instructions (Phase 3)

Mod root: `C:\Users\Luke\Documents\Paradox Interactive\Hearts of Iron IV\mod\ColdWarIronCurtain\Cold War Iron Curtain`
Vanilla game: `D:\SteamLibrary\steamapps\common\Hearts of Iron IV` (engine docs: `documentation/effects_documentation.md`,
`triggers_documentation.md`, `script_concept_documentation.md`; vanilla script in `common/`, `events/` shows real usage).

Your batch file is a JSON array of candidate bugs (id, file, line, category, summary, evidence, suggested_fix).
Your job is to **try to REFUTE each candidate**. Be a sceptic. Do NOT edit any mod file.

For each candidate:
1. Read the cited file around the line (at least the whole enclosing focus/event/decision/effect block) with Read.
2. Look for a reason it is NOT a bug. Check, as relevant:
   - Is the flag/variable/event/idea/decision/character actually set or defined elsewhere (Grep the whole mod
     including `common/`, `events/`, `history/`, `interface/`; also dynamic names like `[ROOT.GetTag]`, `@var`, `var:`)?
   - Is the "wrong tag/state" actually intentional (read sibling blocks, loc text, focus name, state history file)?
   - Is the scope correct after all (trace ROOT/FROM/PREV/THIS through the nesting)?
   - Does the engine accept the syntax (check vanilla for real uses of the same key; vanilla usage beats docs)?
   - Is the block unreachable/disabled anyway (commented out, `always = no` by design, behind a WIP flag)?
   - Is the line number wrong such that the cited code is not there?
3. Verdict per candidate:
   - `REFUTED`: you found concrete evidence it is not a bug (or the cited code doesn't exist). Give the evidence.
   - `CONFIRMED`: you tried and could not refute it; the defect is real with the text as evidence.
   - `UNCLEAR`: real oddity but depends on design intent, engine behaviour you cannot prove, or balance.
4. For CONFIRMED, say whether the fix is unambiguous (`fix_clear: true`) and give the minimal edit
   (exact old text -> new text). `fix_clear` is false whenever intent must be guessed (which tag/state/value was meant,
   whether content is unfinished, design choices).

Known facts: vanilla accepts both `autonomy_state` and `autonomous_state` in `set_autonomy`.

Output: write a JSON array to the output path you were given, one object per candidate:
`{"id": "C0001", "verdict": "REFUTED|CONFIRMED|UNCLEAR", "reason": "evidence, 1-3 sentences", "fix_clear": true|false, "fix": "old -> new, or null"}`
Every candidate id in the batch must appear exactly once. Final reply: just `<batch> <verifier>: R refuted, C confirmed, U unclear`.
