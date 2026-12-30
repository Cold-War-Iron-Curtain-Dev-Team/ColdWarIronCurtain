# 00 · What is already in CWIC?
[Roadmap](README.md) · [All tags](coverage.md) · [Calendar index](calendar.md) · [Campaign checks](checks.md)

**Baseline.** The audit uses [development-branch at 429f70d67fb](https://github.com/swf541/ColdWarIronCurtain/tree/429f70d67fbd6d08ebaf86bcf98a5db763ba13da). Source links point at this snapshot unless the branch is named explicitly. The audit reads the scripts. It cannot prove that a player reaches every event in a live game. The local development worktree is one Iceland portrait commit behind this snapshot. The compared scripts are unchanged between the two.

## How to read the evidence

| Evidence | What it establishes | What remains open |
| --- | --- | --- |
| [1980s writing audit](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/_tools/focus_rework/audits/1980s-focus-writing/README.md) | 3,714 country and focus pairs in 137 files, including 3,094 for the U.S. across alternative administrations. | Which trees load and which choices a single campaign can reach. A focus preview is not a playable branch. |
| [Leadership records](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/_tools/observer_1980/leadership.csv) | 873 terms for 187 tags. Of these, 301 rows are reference only, 172 point to an existing leader whose timing needs review, 67 point to a country system and 333 fall in the other succession categories. | Which office the game displays, whether a person actually assumes it and who governs after an earlier divergence. |
| [Direct-start schedule](calendar.md) | 139 countries have a daily dispatcher. There are 186 log sites in the 1980s and 292 in the 1990s. Seven later markers fall beyond the period. | AI requirements, player choices, competing dates, skipped conditions and outcomes. An inauguration and its ballot can both be logged. |
| [Observer checks](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/_tools/observer_1980/checkpoints.csv) | 70 dated expectations, including 67 that begin before 2000, for leaders, territories, flags and trees. | An expectation is not a passed playtest. Historical expectations should not override a deliberately divergent campaign. |

### Coverage by writing assignment

| Chapter | Tags | With terms | Focus pairs | Shared leads | Calendar |
| --- | --- | --- | --- | --- | --- |
| [Americas](americas.md) | 39 | 32 | 0 | 12 / 10 | 21 / 21 |
| [Middle East and North Africa](middle-east.md) | 25 | 21 | 62 | 8 / 4 | 7 / 6 |
| [Asia and Pacific](asia.md) | 46 | 32 | 110 | 10 / 7 | 18 / 23 |
| [Major powers](02-powers.md) | 4 | 4 | 3383 | 3 / 2 | 3 / 4 |
| [Europe](europe.md) | 48 | 37 | 61 | 17 / 11 | 25 / 27 |
| [Republics and regional authorities](republics.md) | 22 | 14 | 0 | 0 / 0 | 0 / 13 |
| [Sub-Saharan Africa](africa.md) | 65 | 47 | 98 | 32 / 40 | 19 / 23 |

Each tag belongs to one chapter here. Major powers are counted separately from their geographic neighbors. **Tags** counts the 249 identifiers in individual or closely paired entries. The records include all 187 tags in the leadership data, all 139 named calendar dispatchers and every tag in the observer checkpoints. Another [227 named identifiers](contexts.md) get contextual guidance. The 75 temporary civil-war slots follow the conflict that created them.

**Shared leads** and **Calendar** count distinct tags with a match, in **1980s / 1990s** order. For example, a republic may have no shared lead in the selected file yet have extensive content in the Union events. A zero is a reason to inspect another source. It is not a recommendation to start over.

## What changes with the starting date

The 1 January 1980 bookmark in [1980.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/bookmarks/1980.txt#L1-L8) has an opening history and its own daily calendar. The 23 May 1949 campaign in [the_gathering_storm.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/bookmarks/the_gathering_storm.txt#L1-L9) retains its own path even after crossing January 1980. [CWIC_bookmark_bridge_triggers.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_bookmark_bridge_triggers.txt#L1-L21) and [CWIC_bookmark_bridge_effects.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_bookmark_bridge_effects.txt#L1-L54) identify the original start. Check player control before treating an AI date as an opportunity for interaction.

| Assignment | Arriving from 1949 | Beginning in 1980 | First gap to investigate |
| --- | --- | --- | --- |
| Soviet Union and Eastern Europe | Inspect the incumbent and succession in [IC_scripted_effects.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_scripted_effects.txt#L8592-L8621). Trace Polish and Soviet conditions before scheduling a coup. | The calendar owns its sequence for succession and the later Union settlement. | Separate a country leaving the Pact from a cabinet changing. Give both starts a route to a coherent alliance map. |
| Former republics | Check the government and territory after any earlier release. Trace the shared 1990s events from Russia. | Follow the seats, treaty votes, exit votes and the player's choice of a successor. | Trace an independent Ukraine's election if the USSR remains. Keep reconstruction obligations with the affected population. |
| United States and China | Determine the incumbent, who controls the mainland, and which reforms or elections have already occurred. | Inspect Carter setup and the separate U.S. election and Chinese succession calendars. | Connect 1988 candidate content without duplicate inaugurations. Reconcile a future PRC tree with the existing calendar. |
| Western Europe and Balkans | Check who controls Berlin and what federation survived. Finland has explicit 1990s policy alternatives. | Inspect German and Yugoslav choices, Czech and Slovak identities and the conditions for Dayton. | A settlement reached voluntarily needs consequences. Avoid a second German unification report. |
| Middle East and North Africa | Inspect the outcome of the Iranian revolution, diplomatic alignments and the existing Kuwait events. | Iraq has a tree repair and a dated Gulf route. Southern Yemen has a unity choice. | A mediated dispute needs creditor responses. A human government should be able to make a political choice where an AI transfer is the only dated route. |
| Asia and Pacific | Start from the actual Koreas, Vietnam and the governments that can negotiate over Cambodia and the islands. | Japan has an opening repair. Indonesia, Britain, Portugal and the U.S. own several territorial decisions. | Check the receiving authority in East Timor, Hong Kong, Macau and Palau. Give financial exposure a domestic consequence. |
| Sub-Saharan Africa | Keep the actual colonial settlements, civil wars and parties. Liberia has a late national tree. | Check the Liberian opening, the South African calendar, the releases under ETH and SOM and independently controlled neighbors. | Verify a route to office and a consequential choice after independence. Treat the end of a mission and the end of conflict separately. |
| Americas beyond the U.S. | Read Cuban and Nicaraguan paths against existing governments and the canal's actual owner. | The South Atlantic sequence has two owners. The canal handover is under the U.S. tag. | Give the other government a decision. Retain a bilateral trade or transit arrangement when a larger pact fails. |

## Work found outside the baseline

These are comparisons with specific revisions. Each integration remains a separate decision. Recheck the touched files before coding.

| Work | Baseline and comparison | Integration question |
| --- | --- | --- |
| China | The [author guide](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/skills/cwic-prc-reform-era/references/roadmap.md) exists on development. The [1980s tree](https://github.com/swf541/ColdWarIronCurtain/blob/ffa8f642056e291646e24e272eb85e5683b2767c/Cold%20War%20Iron%20Curtain/common/national_focus/PRC_80s.txt), [effects](https://github.com/swf541/ColdWarIronCurtain/blob/ffa8f642056e291646e24e272eb85e5683b2767c/Cold%20War%20Iron%20Curtain/common/scripted_effects/PRC_80s_scripted_effects.txt) and post-Mao events are present on the game-test snapshot. | Review the full set together, including ideas, actions and localization. Avoid replaying the plenum in a 1980 start. Agreement checks for Hong Kong and Macau and leadership checks for the new tree change who handles those dates. |
| U.S. industry | The Biden and Trump trees already exist. The [game-test Silicon Valley branch](https://github.com/swf541/ColdWarIronCurtain/blob/ffa8f642056e291646e24e272eb85e5683b2767c/Cold%20War%20Iron%20Curtain/common/national_focus/USA_Silicon_Valley_Board_focus.txt) adds shared material. | Separate access to the ballot from access to industrial content. Check decisions, effects, companies and associated interface together. No new industrial branch is needed to establish the candidates' historical plausibility. |
| Civilian technology | [Commit 5f841403ac3](https://github.com/swf541/ColdWarIronCurtain/commit/5f841403ac34826a71bc548c74efe4f0b9bff78e) touches 57 country histories. | Compare actual 1980 research before proposing catch-up grants. Avoid awarding the same progress both at opening and through an earlier campaign. |
| Iraq | Development has [IRQ_80s.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/national_focus/IRQ_80s.txt) and a calendar. [Separate September crisis work](https://github.com/swf541/ColdWarIronCurtain/commit/7f55a670a793bcea1a0c8390d7dbfbc1aba6d644) adds a playable crisis and supporting logic on the Iraq feature branch. | Compare the trigger, effect, opening, event and calendar as a unit. A negotiated September must not be followed by an unconditional declaration of war. |
| Safeguards worth keeping | The game-test version at [ffa8f642056](https://github.com/swf541/ColdWarIronCurtain/tree/ffa8f642056e291646e24e272eb85e5683b2767c) lacks four direct-start exclusions present in the development IC effect file. | Check the three Soviet leader transitions and the German reunification report. Preserve one owner for each event rather than replacing the whole file. |

## Reproducing the audit

1. Use the pinned tree and match the [registry audit](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/_tools/focus_rework/audits/1980s-focus-writing/country_coverage.csv) to the [history file list](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/_tools/observer_1980/country_coverage.csv) by tag. Count named entries and dynamic slots separately. Read history names as filenames. They can disagree with modern country names.
2. Use the supplied focus count. Count each leadership record once in each decade its date interval touches. A long term can appear in both columns. Check effective ruler against the office represented in the game.
3. In [IC_scripted_effects.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_scripted_effects.txt), inspect limits with a direct `tag` or `original_tag` test and an explicit `date >` in 1980–89 or 1990–99. Exclude nested conditions for this count. This deliberately narrow index finds 82 and 74 distinct tags respectively, 99 across both decades. It does not count decisions, indirect conditions, other event files or proof of dispatch.
4. Match [CWIC_1980_campaign.txt](https://github.com/swf541/ColdWarIronCurtain/blob/429f70d67fbd6d08ebaf86bcf98a5db763ba13da/Cold%20War%20Iron%20Curtain/common/on_actions/CWIC_1980_campaign.txt) to the seven country calendar files. Count the `CWIC80` dispatch log lines within each country block by their nearest preceding lower date bound. The [calendar index](calendar.md) exposes all 478 in-period sites. This counts script locations, including alternate entries on the same day.
5. Read the caller, event options, effects and later consumers of each consequential outcome together. For an early test, compare `cwic80_yug_republics` with `cwic80_yug_federation`. Record when a script sets a flag that no later condition reads. Follow changes in countries and borders even when no flag is read.

**Boundary of the evidence.** The inventory is comprehensive for those measured inputs. It is not a full reachability proof for every script. The chapters label possible content as author choices. In-game observations and unresolved questions belong in the [test record](checks.md).
