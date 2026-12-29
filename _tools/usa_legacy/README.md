# American public life, 1980–2001

This branch starts at development revision `429f70d67fbd6d08ebaf86bcf98a5db763ba13da`. The playable content is checked into the mod. No generator or test overlay is needed to play.

## What to try

* Carry a 1949 campaign into 1980, or start directly in 1980. The existing election events still choose nominees and winners. Select the next delegation to see additional candidates. The guided calendar still handles its designated AI elections. The new monthly pulse never appoints a president.
* Try Reagan in 1980 and 1984. Watch the farm credit petition in **American public life**, then use the subsidy focus. Compare the result in Congress with the December edition of **Across America**. Elect Bush or Dukakis in 1988 and try to pass relief. The original vote remains on file.
* In 1987, decide whether Biden continues his campaign. The separate Trump event offers a Republican bid over trade and defense or a fictional early break toward Democratic labor politics. In 1992 and 1996, independent petitions can keep Perot on the ballot.
* After 1996, withholding donor records can prompt an investigation. The House balance affects the confrontation. The donor log and alternate trial are fictional. Public figures in alternate paths are characters in the simulation.
* Try a direct win in 2000 or withhold the call. Accept the provisional result, agree on a count, or challenge it. A court can stop the review or allow it to continue. A recount uses the actual nominees. The Florida-specific text requires Bush, Gore and an electoral college. The sitting administration continues until January 20. There is no post-inauguration term tree.
* Use **American public life** to meet organizers, reopen blocked trade talks, seek farm relief and pause or resume newspaper editions. Eight organizing drives expire without intervention. June and December editions contain three stories each. Organizing, voting, and trust updates run independently of those popups.

## Coverage

| Election | Democratic entries | Republican entries | Other entries |
| --- | ---: | ---: | ---: |
| 1980 | 8 | 10 | 1 |
| 1984 | 15 | 10 | 1 |
| 1988 | 22 | 16 | 3 |
| 1992 | 17 | 14 | 4 |
| 1996 | 13 | 8 | 1 |
| 2000 | 13 | 9 | 3 |

These 168 entries include all 51 original outcomes. Multiple runs and party changes are counted separately. The roster includes 58 people, of whom 55 have potential governing agendas before 2001. Availability depends on prior service, the party, independent organizing and campaign choices. The original national branches remain shared. Alternative first and second terms use distinct issues, delegations, bills, victory and defeat paths within a common seven-focus structure. The branch connects 95 of the 98 existing 1980s tree definitions. Two additional Mondale variants remain unused. The Kissinger tree is not a presidential route.

The three new presidential entries without corresponding local portraits use the mod’s silhouette for Bill Bradley, Patrick Lucey and Ralph Nader. Vice presidents without matching art also use existing placeholders. The branch reuses CWIC and installed game sprites. There is no new music. County families, local news vignettes, alternative tickets, interventions and policy consequences are authored scenarios.

## Editing

| Source | Purpose |
| --- | --- |
| [tickets.py](tickets.py) and [stock.json](stock.json) | Fields, historic flag spelling, prior wins, eligibility, portraits, party and running mates |
| [profiles.tsv](profiles.tsv) and [agendas.py](agendas.py) | Presidential conflicts and legislation for each term, shared national branches and original tree hooks |
| [elections.py](elections.py) | Conventions, elections, historical AI weights, installs and vice-presidential selectors |
| [politics.py](politics.py) | Roll calls, sponsor and receiving president, farm and trade responses, recount and inauguration |
| [culture.py](culture.py) and [roundups.tsv](roundups.tsv) | Monthly scheduling, interviews, organizing windows, decisions and 126 short stories |

Append new profile rows to preserve existing event numbers. Run `python _tools/usa_legacy/build.py` from the repository root. It rewrites the 1980–2000 section of USA.txt, civic scripts, VP selectors, Kuwait tree list and agenda references. Hand-maintained game hooks live in the original congressional vote effects, guided calendar, 1990s events and effects, legacy party branches and their localization. Keep those files alongside the generated output.

`usl_record_*` handles both routes into office. It preserves the winner and running mate before the convention flags clear. `usl_begin_vote` records sponsorship when a bill starts its congressional timer. The seven parallel arrays in `usl_finish_vote` store bill, sponsor, receiving executive, result, House and Senate support, and closing day. Original congressional decisions apply their real effects. The ledger starts in 1980 and cannot infer unrecorded earlier roll calls. Public trust starts at 50. A saved committee concession adds three House supporters on the next vote without changing the threshold. An unresolved recount at the inauguration deadline retains the provisional lead.

## Verification

Run these from the repository root with Python 3 and Pillow available for the Congress audit.

```powershell
python _tools/usa_legacy/build.py
python _tools/usa_legacy/check.py
python _tools/observer_1980/check_scripts.py
python _tools/observer_1980/check_choices.py
python _tools/check_us_congress_gui.py --game-dir "D:\SteamLibrary\steamapps\common\Hearts of Iron IV"
```

The civic checker reads the generated Clausewitz scripts and exercises them with a small interpreter. It checks nominee selection from the convention pages, independent qualification, winner effects, both guided calendar variants, existing game rules, prior service, the handover date, four recount paths, cross-term sponsorship, eight combinations of farm policy outcomes, and repeated monthly pulses with and without newspapers. Its two starting histories are fixtures. A copied in-memory state is not an HOI4 save and reload. The Congress checker models temporary ideas at the moment of passage and compares the CIA tooltip against the three modifiers in the underlying game idea.

### Results on the implementation branch

* The script checker reports zero errors. The observer’s 253 AI cases and the Congress audit’s 537 bill thresholds passed.
* The civic checker parsed 275 events and 4,932 English keys. All 168 entries reached the winner event through a simulated convention or independent candidacy. Both calendar variants and the separate House and Senate scenarios passed. Regeneration produced a clean diff.
* All three test profiles were generated and parsed. Live verification is incomplete. The first launch reported a DirectX texture allocation failure. The isolated retry was stopped during loading as available system commit fell below 5 GB. Neither attempt reached the accelerated assertions. The two long campaigns, real saves and reloads, popup pacing, focus layout and multiplayer still need native verification.

### Native profiles

`python _tools/usa_legacy/native.py smoke D:/CWIC_USL_smoke` creates a new profile at an unused path and prints the game arguments. Use `1949` or `1980` instead of `smoke` for uninterrupted observation through February 2001, with a different unused directory per run. The profile references this worktree and adds a separate testing overlay. The smoke profile accelerates successive administrations into 1980, fixes two vote totals and invokes the transition early. It is unsuitable for a normal campaign. The long profiles log opening history, six results and the retrospective without changing election outcomes. Inspect the profile’s game log for `USLQA|PASS` and `USLQA|FAIL`, and check the error log for new script errors. Separately inspect focus layout, event text, interrupted votes and saves reloaded during a recount in the game.

## Historical references

* The [Federal Reserve’s account of the 1981–82 recession](https://www.federalreservehistory.org/essays/recession-of-1981-82), [HIV.gov timeline](https://www.hiv.gov/hiv-basics/overview/history/hiv-and-aids-timeline) and [NSF internet history](https://www.nsf.gov/impacts/internet) inform the sequence of economic and cultural stories.
* [The 1987 Biden campaign](https://time.com/5636715/biden-1988-presidential-campaign/) informs the withdrawal event. The continued candidacy is an alternative.
* The [National Archives returns](https://www.archives.gov/electoral-college/2000) and [Bush v. Gore in the United States Reports](https://www.loc.gov/item/usrep531098/) inform the historical contest. A uniform review and a changed winner are alternative outcomes, not a prediction of the missing count.
