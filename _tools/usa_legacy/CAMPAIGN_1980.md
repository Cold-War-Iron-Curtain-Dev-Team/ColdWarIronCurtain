# 1980 U.S. campaign and in-game review

## Normal AI replay from October 1998

**The corrected branch passed January 2001 with normal AI.** The game ran continuously from October 1, 1998 at 02:00 through the February 1, 2001 autosave. It wrote 28 consecutive monthly saves with no crash, no second load and no `:3461 (SubUnitDef)` assertion.

The naval UAV equipment defaulted to `fighter`, although both its allowed role and the unit requiring it specified `naval_bomber`. Only the equipment default changed in the playable mod. The observer script checker now checks the unit, equipment, research unlock and inherited roles for all three generations of naval and close-air-support UAVs. Before the correction it rejected all three naval models. Afterward both families passed.

| Run | British naval UAV research | Result |
| --- | --- | --- |
| Control at `4962bd4207` | Completed October 9, 1998 | Crashed October 24 at 04:00 with `:3461 (SubUnitDef)` and a Windows access violation |
| Corrected default | Completed October 9, 1998 | The November save contained a British `naval_uav_equipment_1` model. The campaign passed the previous October 1998, November 1998 and November 2000 failure dates. |

Both launches used the same unedited October save, hands-off mode, speed five, normal AI and identical test overlays. The overlay selected the 1980 bookmark, uncapped game speed and recorded checkpoints and research. Neither launch used `-noai` or changes to military AI settings. The save's SHA-256 was `86d7bc8ec7086174020b44df00c40f554698aeff8912659636dfad9c5e674918`.

The ballot opened November 7, 2000. The count was challenged and the court stopped it. George W. Bush took office on January 20, 2001. The handover and retrospective checks passed on January 21 and 25. The February 1 save showed Bush and Dick Cheney, trust 87, 42 editions and eight completed movements. Joining the source profile through October 1 to this one continuation verified 253 monthly samples, six installations and 45 votes, including one across administrations. Any crash report printed for the source profile predates this replay.

The replay still logged one separate `:83` warning while resetting the variant builder on October 15, 1999. The game continued. The log does not identify the model behind that warning. This test covers the archived campaign and the hands-off outcome. The player-selected Gore ending below was tested separately with diagnostic settings.

## Original setup

I ran the January 1980 USA bookmark in HOI4 1.20.2.1 (0f3f) on Windows. The initial run used branch revision `261c7ff045` with a separate user directory, historical AI, speed five, text autosaves and a logging overlay. The overlay selected the bookmark and removed the speed cap. The world advanced hour by hour. I did not run the 1949 bookmark in this review.

I used copies of the campaign saves in player mode at 1440 × 900 to check the interface and exercise choices. I kept these replays and the Senate diagnostic separate from the main timeline. Changes to country history take effect in a new campaign. Loading old saves preserves their existing Congress and voting history.

## Original timeline

The first 225 monthly samples run from February 1980 through October 1998 without a gap. Jimmy Carter and Walter Mondale handed over to Ronald Reagan and George H. W. Bush. The game installed Reagan in January 1981 and 1985, Bush with Dan Quayle in 1989 and Bill Clinton with Al Gore in 1993 and 1997. Each handover fired once on January 20 and passed its January 21 check.

The October 1, 1998 save contained 37 newspaper editions, all eight organizing drives and 45 distinct votes. All seven vote arrays agreed on the number and order of records. Of these, 29 passed and 16 failed. One bill came to a vote under a different president from the one who proposed it. These totals describe the original run, including the opening congressional errors corrected below.

## Visual checks and fixes

* Carter's Congress opened with 96 senators and queued legislation from the Eisenhower years, including statehood. The 1980 bookmark now clears eleven obsolete proposals and preserves their permanent effects. It includes four senators for [Alaska](https://www.senate.gov/states/AK/senators.htm) and [Hawaii](https://www.senate.gov/states/HI/senators.htm) in their actual classes. The Ethics and Comprehensive Crime Control proposals each have a single canonical vote. Pending votes in older saves can still conclude.
* The Senate drifted to 3 Democrats and 97 Republicans. A foreign caller supplied the national inputs to state elections. Repeating all three Senate classes from a foreign scope on a disposable 1993 save after the fix produced 57 Democrats and 43 Republicans. This was a controlled scope test, not a forecast of a new campaign.
* Both Congress arrows now move the labels, vote bars, map and hit targets together. I checked the compact and expanded positions in the game.
* I opened the Reagan, Bush and Clinton agendas. The first screen now centers on the incumbent's agenda. Each agenda uses seven distinct focus icons. I completed Reagan's tax focus, chose local witnesses at the hearing, saw political power fall from 295 to 285 and checked the two paths that opened.
* I checked American public life in 1980 and 1993. The early text no longer assumes home internet or a public AIDS response. The 1993 panel matched the save at 80 trust, 24 laws passed and 12 defeated. I paused and resumed newspaper delivery, then checked that the three June 1981 stories and their controls fit the window.
* The game log also exposed an extension missing from the IPF order of battle, two divisions referencing a mismatched LPC template, four Salvadoran support slots using a line battalion, and Liberian war declarations with invalid faction targets. These were corrected separately. The log does not establish a link to the October crash.

## Election and inauguration replays

* All five midterms in the original save recorded 232 Republican House seats. The election-year tables had no active caller. I restored the existing adjustments at the regular House vote, including the state table for the Senate class that follows. In the November 2000 normal-AI replay, the Democratic House probability changed from 0.49 to 0.47, the Democratic caucus from 203 to 191 and the Senate from 3 to 18 Democrats. Only one Senate class was up. The original midterms remain in the archive.
* The first ballot appeared on November 4, 2000. The first inauguration fired at 22:00 on January 19 even though the January 21 probe passed. The regular hook now respects November 7, and a daily check offers the ballot if the hook fired early. The handover waits until January 20. The auditor checks both timestamps in the save and each installation date in the log.
* In the revised player replay I withheld the call, requested a manual count, challenged the standards, allowed a uniform review and certified Gore and Lieberman. The Florida text and shortened choices fit. I saw the closing event identify Clinton as outgoing president and Gore as the incoming president. The screen correctly showed 29 successes, 16 defeats and 91 public trust.
* The last December issue still offered to skip future editions. I removed the option and retired the two delivery decisions once issue 42 was recorded. I also replaced an unresolved industrial subsidies icon and gave the second 3dfx report a distinct headline and lead about sales. The two existing reports and their effects remain in place. These last edits received source checks only.

## Earlier crash and diagnostic continuations

Before the naval UAV correction, the original game stopped at 24:00 on October 19, 1998 with `Important assertion failed: :3461 (SubUnitDef)` and a Windows access violation. The same save reproduced the failure in late October on the edited branch, including with a human USA. Replaying from January 1998, disabling the AI division design targets, restricting its equipment upgrades or changing its headquarters limit did not fix the crash. The log does not identify a particular unit or country.

To reproduce the old crash at `4962bd4207`, load the October 1, 1998 text autosave with the normal AI enabled, unpause at speed five, and watch the last lines of `logs/error.log` and the generated `crashes/*/exception.txt`. On the test system, a separate launch with just `-noai` passed October. Turning normal AI back on in a new process failed on November 14, 1998. Restarting with normal AI from the November 2000 checkpoint failed on November 17, 2000. The branch contains no changes to global military AI settings. Other game errors, including missing portraits and resource exchange assertions, remain in the logs.

| Segment | Settings and evidence |
| --- | --- |
| January 1980 through the October 1, 1998 checkpoint | Original hands-off run with normal AI. The failed days after the checkpoint are excluded from the joined timeline. |
| October 1, 1998 through November 1, 2000 | Diagnostic continuation using `-noai` with temporary limits on headquarters deployment and equipment design in a test overlay. |
| November 1, 2000 through February 1, 2001 | Two replays using `-noai` without the extra military defines. One was hands-off and one used player choices. |

The audit compared the two reload files byte for byte with the preceding checkpoints. Each timeline contained all 253 monthly samples, six January 20 installations, five midterm records, 42 distinct issues, eight completed movements and the same 45 votes. The January 21 and January 25 checks passed in both endings. These earlier diagnostic runs are separate from the normal AI replay above.

| Ending | President and vice president on February 1, 2001 | Public trust |
| --- | --- | ---: |
| Court stopped the count | George W. Bush and Dick Cheney | 87 |
| Uniform count, player certified the Democratic ticket | Al Gore and Joe Lieberman | 91 |

The first campaign began before the fixes. A separate fresh 1980 player start on the edited branch reached February 1 with 58 Democratic and 42 Republican senators and no obsolete bills in the queue. Earlier concurrent fresh starts crashed in the first week with a different stack trace. The successful solo launch does not establish the cause of those crashes. I did not rerun the entire 21 years from a fresh bookmark after the edits.

## Repeating the audit

Run `native.py 1980` with a fresh profile as described in the README. Archive the February 1, 2001 text autosave before the next monthly save. For each reload, keep the earlier profile with the source save at `checkpoints/YYYY-MM.hoi4` and keep the single original input file alongside the autosaves in the next profile. Pass earlier directories in chronological order. For an uninterrupted run omit both `--previous` arguments.

```powershell
python -B _tools/usa_legacy/campaign.py D:/Test/Final --previous D:/Test/Start --previous D:/Test/Middle --save D:/Test/Final/checkpoints/2001-02.hoi4
```

## Limits

This review sampled historical trees at one resolution. It did not visually inspect every alternative ticket or test multiplayer. Dan Quayle still uses an existing silhouette.
