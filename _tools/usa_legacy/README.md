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

The first native 1980 run exposed a data loss bug. The election and vote results looked correct, but HOI4 reported 176 unregistered presidential tokens. All four sponsors and the incoming president were stored as zero. The generator now registers those identifiers at game load, and the checker requires one registration per identifier. Existing zero entries in saves from before this fix cannot identify a sponsor reliably.

The corrected mod ran in HOI4 1.20.2.1 under historical AI. See [native run summaries](native_results.txt) for the election order, saved identifiers and vote outcomes. In those summaries, 1 means a bill passed and 2 means it failed. Numeric identifiers are local to this build.

| Profile | In-game checks passed | Installations | Result |
| --- | ---: | ---: | --- |
| 1949, Truman | 41 | 6 | Regular conventions in all six cycles |
| 1980, Carter | 36 | 6 | Guided elections through 1996, regular conventions in 2000 |
| 1949, reloaded after certification | 5 | 1 | Bush and Cheney took office once, with prior elections and all vote arrays intact |

Both starts returned Reagan twice, George H. W. Bush, Clinton twice and George W. Bush with Dick Cheney after a disputed count. Neither installed a second president when the inauguration check ran twice. Each save contained four distinct sponsors, two enacted bills, two failed bills, five midterm records, eight movement reports and 42 editions. Reversing the four controlled vote outcomes between starts exercised passage and defeat for every tested bill. No expansion-specific errors appeared in the corrected game logs. Other CWIC warnings remain, including missing textures and generic engine assertions.

The reload produced 12 British aircraft upgrade errors and three AI strategy errors. A separate CWIC June 1, 1949 baseline reload produced the same 15 diagnostics after normalizing save names and line numbers. The report identifies those records directly in the save and lists them separately. Unexpected save records still fail the check. No British equipment or AI definitions were changed.

The script checker also passed all 168 ticket entries, four recount routes, cross-term sponsorship, eight farm vote and transfer combinations and both newspaper settings. The observer checks found zero script errors and passed all 253 AI cases. The Congress audit passed all 537 vote thresholds.

The table covers the accelerated tests. The [1980 campaign report](CAMPAIGN_1980.md) covers the full calendar, focus trees, Congress, newspaper and recount screens, including the October 1998 crash and the naval UAV correction. The normal AI replay ran from the archived October save through February 1, 2001 with Bush and Cheney in office. The separate Gore and Lieberman replay used diagnostic settings. Multiplayer remains untested.

### Reproduce the engine checks

Choose fresh directories and run one instance of HOI4 at a time. Each profile uses this checkout, a private settings directory and a temporary testing mod. It leaves the launcher profile and playable scripts alone. Start the game executable in its installation directory with the arguments printed by the generator. Wait for `OK - usl_complete` in the profile’s `logs/tests` directory and for the text save to finish writing, then close that test instance. Run the corresponding report from the repository root. A nonzero exit means the report found a problem.

```powershell
python _tools/usa_legacy/native_cycles.py 1949 D:/USL49
# Launch using the printed arguments, then check the completed run.
python _tools/usa_legacy/native_report.py 1949 D:/USL49

python _tools/usa_legacy/native_cycles.py 1980 D:/USL80
# Launch and check the second run.
python _tools/usa_legacy/native_report.py 1980 D:/USL80

python _tools/usa_legacy/native_cycles.py 1949 D:/USL49Reload --resume-from D:/USL49
# Launch using the printed continue-save arguments.
python _tools/usa_legacy/native_report.py 1949 D:/USL49Reload
```

The separate `usl_capture_save_only` sentinel deliberately triggers HOI4’s failure snapshot after the last assertion. Its `TEST_FAIL_usl_capture_save_only_*.hoi4` is the input to the save inspector. The actual scenario test is `usl_complete`. The report checks this result, every required game marker, installation counts, relevant engine errors and the saved ledger. A snapshot by itself cannot pass the test.

The observer uses the real bookmark, country history, AI and election options. A disposable overlay advances U.S. date gates through January 2001 in about eleven game days. It calls the convention or historical calendar events, runs 252 monthly pulses, suppresses newspaper popups and supplies four controlled pairs of chamber totals to the regular congressional effects. The recount retains the original event delays. The 1949 profile autosaves on June 1 during the certified transition. The reload profile copies that file and checks the pending president-elect, outgoing term and all seven vote arrays against the final save.

For uninterrupted observation use `python _tools/usa_legacy/native.py 1949 D:/USL49Long` or `python _tools/usa_legacy/native.py 1980 D:/USL80Long`. These profiles log the opening, elections and retrospective through February 2001 on the world calendar. Their markers differ from the accelerated suite. Inspect their game and error logs directly. For 1980, archive the February 1, 2001 text autosave and [audit the timeline and vote history](CAMPAIGN_1980.md#repeating-the-audit) with `campaign.py`.

## Historical references

* The [Federal Reserve’s account of the 1981–82 recession](https://www.federalreservehistory.org/essays/recession-of-1981-82), [HIV.gov timeline](https://www.hiv.gov/hiv-basics/overview/history/hiv-and-aids-timeline) and [NSF internet history](https://www.nsf.gov/impacts/internet) inform the sequence of economic and cultural stories.
* [The 1987 Biden campaign](https://time.com/5636715/biden-1988-presidential-campaign/) informs the withdrawal event. The continued candidacy is an alternative.
* The [National Archives returns](https://www.archives.gov/electoral-college/2000) and [Bush v. Gore in the United States Reports](https://www.loc.gov/item/usrep531098/) inform the historical contest. A uniform review and a changed winner are alternative outcomes, not a prediction of the missing count.
