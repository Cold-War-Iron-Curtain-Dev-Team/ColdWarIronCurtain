---
name: cwic-focus-worker
description: Rework one CWIC focus family within an explicit file list and write its report and ledger.
argument-hint: "[family] [owned files] [report folder] [restructure approval]"
disable-model-invocation: true
context: fork
agent: cwic-focus-worker
background: false
---

Carry out the focus rework assignment below. If the family, owned files or report folder is missing, return a request for the missing details before writing anything. Treat restructuring as unapproved unless explicitly approved in the assignment.

$ARGUMENTS
