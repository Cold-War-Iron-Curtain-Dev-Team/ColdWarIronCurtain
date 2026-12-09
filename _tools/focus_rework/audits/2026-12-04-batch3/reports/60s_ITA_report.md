# 60s_ITA report (ITA_1960s)

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 216 | 216 |
| Total days (cost x5) | 10,515 | 4,610 |
| Lint FAIL | 105 | 0 |
| Lint WARN | 218 | 0 |
| Empty rewards | 8 | 0 |
| Missing descriptions | 96 | 0 |
| Undefined ideas | 1 | 0 |
| Forks with AI weights | 1/27 | 26/26 |
| Money / influence grants | 0 / 0 | 0 / 0 |
| Shared building slots added | 74 | 0 |
| Flat building grants | 88 | 32 (slot-checked) |
| Development progress grants | 0 | 32 |
| Equipment from nothing | 70 | 0 (request event) |
| Permanent add_ideas | 46 | 6 |
| Timed ideas | 16 | 41 |

## Changes by branch
- Generic industry/army/air/navy: costs 10 -> 4-5; free factories -> development progress in Lombardy, Piedmont, Liguria, Emilia-Romagna; motorways -> slot-checked infrastructure (Autostrada del Sole, Salerno-Reggio Calabria); Atomic Power queues one reactor; research slot -> college education; Army and Aviation Effort are roots.
- Alignment: 3-way mutex; Soviet line needs SOV partner and not NATO and fires ita_diplo.10; American line fires ita_diplo.1 when outside US sphere.
- Soviet/American aid (about 25 focuses): equipment gifts replaced by event ita_60s.1 to the patron with 11 packages; doctrines/experience kept smaller.
- Economic Miracle (moved to x36-44): development progress in the North and South, consumer industry, credit rating, Anti-Mafia Commission (corruption -3%), tourism -> ITA_mass_tourism.
- DC politics: historical date floors (1963 election 27 Apr 1963, Piano Solo 1 Jun 1964, Moro 30 Nov 1963, 1968 election 18 May 1968, Rumor 11 Dec 1968, Hot Autumn 1 Sep 1969, Piazza Fontana 11 Dec 1969, Golpe 6 Dec 1970, Regions 31 Dec 1969); Moro reachable after Piano Solo; REPUBLIC guard on elections; new timed ideas for Legge Ponte, wage round, Dolce Vita, strategy of tension.
- MSI/junta/monarchy: costs cut, generic permanent ideas -> timed; Golpe focus no longer creates Borghese itself; MSI claim events guard ownership.
- PCI: Five Year Plans -> planned-economy steps and development; NAM/Warsaw Pact/COMECON leave NATO properly and bypass if SOV gone; Eurocommunism leader Luigi Longo; Yugoslav ties -> ita_60s.2.

## Mandatory checks
1. Removed paths still reached: PASS. Flags naval_effort_built / aviation_effort_AB / aviation_effort_2_AB were self-read only; dropped generic ideas have no ITA readers; no focus ids or events removed.
2. Tags exist: PASS (lint).
3. No has_building: PASS.
4. No free_building_slots on province buildings: PASS.
5. No $PARAM$: PASS.
6. relative_position_id earlier: PASS (none used).
7. No limit directly in for_each_scope_loop: PASS (none used).
8. Scopes: PASS; ita_60s.1 runs in patron scope with FROM = ITA, ita_60s.2 in YUG scope.
9. Transitions: PASS; ITA_1960s still loaded unconditionally, ids unchanged.
10. Pulses: PASS; none added.
- Lint on 6 touched files: 0 FAIL, 0 WARN.
- check_generated_content.py: PASS (11 generated files reproduce, 680 effects one definition each). Needed `PYTHONPATH=_tools/companies`; without it the script fails on `import check_unset` (tool issue, not this family).

## Cuts / merges
- None cut. Duplicate empty reward blocks removed. Borghese leader creation removed from the Golpe focus (events handle it).

## Art needs
- Umberto II leader portrait (placeholder silhouette used).
- Fixed paths to existing portraits: Aldo_Moro_60s, Mariano_Rumor_60s, Junio_Valerio_Borghese_70s, Augusto_De_Marsanich_50s, Luigi_Longo_60s.

## Unverifiable in text
- AI acceptance balance of ita_60s.1 (SOV/USA refuse when at war, not friendly, or Italy in the rival sphere).
- Exact factory output of development progress vs old flat factories.

## Suggestions
- Ledger: guard the Golpe pulse in IC_scripted_effects.txt.
- Fill or drop the empty ITA_spread_socialism decision category; itacw.1-6 and ITA_spread.1-9 are uncalled.
- A 1970s Italy tree could read ITA_60s_* flags (see ledger hooks).
