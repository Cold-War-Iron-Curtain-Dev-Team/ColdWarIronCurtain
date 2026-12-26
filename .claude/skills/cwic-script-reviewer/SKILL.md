---
name: cwic-script-reviewer
description: Review CWIC script changes for logic bugs and report precise fixes without editing files.
argument-hint: "[commit, diff or files]"
disable-model-invocation: true
context: fork
agent: cwic-script-reviewer
background: false
---

Review the changes specified below. If no target was supplied, review `git diff HEAD`. Return findings without changing files.

$ARGUMENTS
