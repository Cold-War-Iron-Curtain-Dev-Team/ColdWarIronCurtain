# KOR_1950s_terms: Pass 3 report

## Changes by branch

- **Shared 1950s branches (Economy, KACIC, Korean War, diplomacy, military)**: these are still shared with KOR_Syngman_Rhee_1948, so their structure and costs are unchanged. Marker tooltips were added to the war-marker focuses (the_war_of_625, the_fate_of_jeju, fall_of_jeju, battle_toward_the_ridge) and to proposal_accepted. The broken seat tooltip key in Economy was fixed.
- **The 15 term trees (1952 and 1956 presidents)**:
  - All 34 empty rewards were filled.
  - Rewards now use CWIC mechanics: spending and tax steps, development progress, corruption, inflation, credit rating, economic-model steps, education, media policy and Assembly seats. 166 focuses use a mechanic now, up from 65.
  - Costs changed: openers take 3 weeks and the rest take 4. The Rhee trees keep 5.
  - Idea removals are guarded with has_idea checks. The unconditional adds of foreign spirits (Free_Market_Economy, total_loyalty) were replaced.
  - Every missing description was written.
- **Diplomacy**: 8 focuses now send a request (US economic ties, US arms, ties with the ROC, a Soviet channel). The other country gets an accept or refuse event, so each request has two outcomes. Each focus checks that the other country exists and is not at war with Korea, and is bypassed if that fails.
- **Events**:
  - 11 broken event pictures were fixed.
  - keep_completed was added to every term-tree load.
  - The 1952 election now only fires on the historical path.
  - The 1956 election now fires only once, checks which path is active, and has new options g and h, so the Lee Beom-seok and Chang Taek-sang 1956 trees are reachable.
- **National Assembly**: the public housing, retail trade and foreign investment bills give development progress instead of instant factories.
- **on_actions**: KOR_60s_on_actions now uses on_monthly_KOR.

## Counts

| Metric | Before | After |
|---|---|---|
| Focuses (family) | 314 | 314 |
| Term-tree days | 2,600 | 4,480 |
| Shared-branch days | 1,065 | 1,065 |
| Empty rewards | 34 | 0 |
| Missing loc keys | 207 | 0 |
| Term-tree focuses using a CWIC mechanic | 65 | 166 |
| Money/influence-only rewards | 0 | 0 |
| Diplomacy focuses with two outcomes | 0 | 8 |
| Forks (all AI-weighted) | 10 | 10 |
| focus_lint FAIL / WARN | 296 / – | 0 / 0 |

## Mandatory checks

1. Removed paths: no focuses or paths were removed. Idea removals are now guarded but still happen. 15 `#news_event` design-note comment lines were deleted.
2. Tags: every tag used exists (USA, SOV, PRC, CHI, JAP, ENG, NOR, DEN, SWE, ITA, WGR, RAJ).
3. has_building: none.
4. free_building_slots: none.
5. `$PARAM$` effects: none; all effects use temp variables.
6. relative_position_id: unchanged.
7. for_each_scope_loop: none.
8. Scopes: OK. The new events are sent in the receiver's scope and answer through FROM.
9. Transitions: unaffected. KOR_60s still loads for every KOR in 1960.
10. on_actions: on_monthly_KOR is used.

## Hooks

See `ledger/KOR_1950s_terms.md`.
- The KOR_terms_* result flags have no reader yet.
- kor_leebeomseok and kor_changtaeksang are read by the 1956 election.

## Cuts and merges

None. 15 comment lines were removed.

## Art needs

New or changed icons all reuse existing KOR or generic GFX. These need their own art:
- the US/ROC/Soviet diplomacy focuses
- the Lee Beom-seok and Chang Taek-sang trees
- the Assembly-bill focuses

## Unverifiable without the game

- How the step effects' tooltips look in game; the custom_effect_tooltip text was written to match them.
- Whether send_equipment from the US stockpile works if the US has no stock (KOR_terms.2).
- Whether current_media_policy is set for KOR when a term tree starts.
- The AI chance balance on the new 1956 election options g and h.

## Open issues and suggestions

1. Each Assembly bill adds a permanent spirit. Suggestion: give them timers or fold them into one dynamic modifier.
2. The 1950s path spirits carry over into the 60s tree. Suggestion: clean them up in the KOR_60s opener.
3. The KOR_terms_* flags are unread. Suggestion: make USA_FP_50s, the ROC 50s tree, the Khrushchev tree and KOR_60s react to them.
4. KOR_60s ignores the 1950s path. Suggestion: a path-aware opener event.
5. The shared branches still use the 1948 pacing. Rework them together with the KOR_Syngman_Rhee_1948 owner.
6. The diplomacy and new-tree focuses need their own icons.
7. The term-tree reward text is unchecked in game.
