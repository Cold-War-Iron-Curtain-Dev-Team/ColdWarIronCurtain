---
name: cwic-logs
description: Triage HOI4 crash and playtest logs for CWIC, group repeated errors and trace them to source lines.
argument-hint: "[log path or symptom]"
---

# Read HOI4 logs for CWIC

## Find the log

Log path or symptom: $ARGUMENTS

Use the supplied path if present. Otherwise start with the latest `error.log` and use any symptom to narrow the investigation.

Logs are in the `logs/` folder of the HOI4 user directory. On Windows that is usually `Documents/Paradox Interactive/Hearts of Iron IV/logs/`; on Linux, `~/.local/share/Paradox Interactive/Hearts of Iron IV/logs/`. An isolated test profile has its own.

| File | Holds |
|---|---|
| `error.log` | Script, text, texture and interface errors |
| `game.log` | `log = "..."` output from script |
| `setup.log`, `system.log` | Start-up, versions and hardware |
| `../crashes/` | One folder per crash, often with copies of the logs |

Check first:

- **Is it from the right run?** The game overwrites logs at each launch. Compare the file's modified time with the change being tested. An older log says nothing about a newer edit.
- **Which mod was loaded?** There may be several CWIC copies (development, Workshop, worktrees). `../dlc_load.json` names the enabled mods.

Do not delete or truncate logs. Copy one to a temporary folder if a new run might overwrite it.

## Group before reading

Repeated errors bury unique ones. From the log folder:

```bash
sed -E 's/^(\[[^]]*\])+: ?//' error.log | grep -v 'mod/ugc_' | sort | uniq -c | sort -rn | head -60
```

`mod/ugc_*` lines are about descriptors of installed Workshop mods, not this code. If the user plays CWIC from the Workshop, keep the line for that copy.

One mistake often logs twice, for example `Invalid effect` and `Unknown effect-type`. A missing brace can also cause a run of errors further down the same file. Fix the first error in a file, then judge the rest.

## Priority

1. Crashes, and files that failed to parse.
2. Unknown effects or triggers, and wrong scopes: the script silently does nothing.
3. Missing ids: events, ideas, characters, focuses, technologies.
4. Wrong equipment or type categories.
5. Text encoding, then missing text and textures.
6. Audio sample rates, duplicate music and similar noise.

## Trace each one

1. Open the named file at that line. The engine often reports the end of a block, so read the whole enclosing block.
2. If it calls something unknown, grep for the definition. It may be renamed, commented out, in `_disabled/`, or on another branch.
3. Check age with `git log -L <start>,<end>:<file>` or `git blame -L`. Say whether the change being tested introduced it.
4. If a DLC may be missing, check whether the error is only about content behind that DLC.
5. If no line is given, grep for the id quoted in the message.

A clean log does not prove a feature works. Logic errors, such as an event that never fires, log nothing.

## Feature runs

- Burma unattended runs: `python _tools/burma_afk/summarize_log.py "<path to game.log>"`. It needs the "Burmese Struggle Test Logging" game rule on.
- 1980 observer campaigns: `_tools/observer_1980/README.md`.
- Economy snapshots: `_tools/economy_check/README.md`.

## Report

Give the log's date, total lines and distinct errors. Then list real errors by priority, each with count, `file:line`, cause, fix, and new or existing. Put noise in one line. Fix errors only if the user asked for fixes.
