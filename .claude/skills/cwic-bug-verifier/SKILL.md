---
name: cwic-bug-verifier
description: Check reported CWIC bugs against the code and return a verdict for each report.
argument-hint: "[file:line and suspected bug, or report path]"
disable-model-invocation: true
context: fork
agent: cwic-bug-verifier
background: false
---

Try to disprove each report below. Return the verdicts and supporting file locations without editing anything. If no report was supplied, ask for the suspected bug and its location.

$ARGUMENTS
