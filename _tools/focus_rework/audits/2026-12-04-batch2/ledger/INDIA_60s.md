# INDIA_60s ledger

## Shared-file edits
none

## Hooks for other owners
- INDIA_70s.txt: writes kashmir_* variables with inverted sign, and these have no reader. INDIA_60s no longer writes them.
- INDIA_70s.txt: reads/sets office_park_penalty. INDIA_60s no longer sets it, so the 70s check starts from no flag.
- INDIA_70s.txt: the gulag/repression variables tied to india_political_repression become live because INDIA_60s repression focuses now apply that modifier. Review the values.
- ai_focuses/RAJ.txt (shared): the strategy weights still reference the old 10-day costs. They could be updated to the new historical picks (NAM, Continue the Model, Arm Mukti Bahini, Pivot to Left).
- events/Indian_Elections.txt (not owned): still completes the election marker focuses. No change needed.
