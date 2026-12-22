# Private Military Affairs roadmap

**Current state, 2026-12-21** · The implementation at `fe25ab8d95` on `mercenaries-dev` has offline coverage. Native acceptance is open for both 1949 and 1980. The first actionable code task is **M1.1, prototype rewards**. The first in-game task is **M2.1, opening the office** once an isolated playtest is authorized.

**Later the same day** · An authorized isolated playtest ran on the working tree after that revision. It found and fixed four engine faults, and the core loop was rebuilt as decisions and events with a read-only register (see [Decisions first](README.md#decisions-first)). The results are under [Results, 2026-12-21](#results-2026-12-21). The old desk named in M2.1 is being retired, so its ten tabs are no longer an acceptance target. The rest of the company's business (buildings, recruitment, squads, stores, programmes) moves into decisions next.

[Maintainer guide and commands](README.md) · [Player guide and content API](../../docs/mercenaries.md) · [Native test checklist](../../docs/mercenaries.md#native-acceptance-still-required)

The goal is to let a country hire, sponsor and export military services in the same campaign. A player should be able to follow a named specialist and squad through recruitment, assignments, recovery and promotion while the national campaign continues. Protect the distinction between the employer's treasury and the company's accounts, the separate Black Operations roster and the consequences of losing control of a company.

## Baseline

These checks describe the source revision above. Repeat the relevant checks on later revisions and record the new results below.

| Evidence | Result | What remains unverified |
|---|---|---|
| Code-only copy without game assets | 27 tests passed | Texture paths, generated asset bytes and rendering |
| Full mercenary suite | 28 tests passed, including the 27 above | Native scripting behavior, engine clocks and serialization |
| Generator comparison | 1,098 English strings, 95 actions and 125 sprites matched | Actual game localization and interaction |
| Intelligence regression suite | 25 checks passed | Live network access and sponsor exposure during play |
| Offline GUI review | 11 sample pages, zero missing sprites, 778 texts checked in 212 boxes with no fit failures | In-game scaling, click targets and changing live values |

The current scope includes one employer order, one to four sponsor slots, one formation per field order, a lead officer with an optional aide and aggregate independent firms. Injuries and equipment damage use company estimates. Battalion counts use dedicated unit types. Prices, AI budgets and progression thresholds are initial balance choices.

## M1 · Correctness work that can run offline

- [ ] **M1.1 — Separate prototype rewards.** Reproduce the issue below. Extend the tests for programs 6–11 across all four statuses. Apply internal bonuses only to retained designs. Verify that a license grants one research bonus and a sale pays $50M once. Repeat each action after settlement to test duplicate rewards. Update the warning in the [development guide](../../docs/mercenaries.md#development) after the fix.
- [ ] **M1.2 — Exercise each regional sequence.** Cover the four [campaign hooks](../../docs/mercenaries.md#independent-firms-and-campaign-hooks) in the offline fixtures. Verify stage progression only on success, the 180-day offer interval, Katanga's peace fallback, termination when a conflict ends and the absence of a fourth stage. Record which event options still require the engine.
- [ ] **M1.3 — Check continuity across state changes.** Exercise outstanding invitations, two simultaneous sponsor slots and domestic service across a change in employer eligibility. Confirm one refund, one return of each stored asset, no stale board entry and no duplicate report. Include a check for a company becoming dormant and returning.

### Reproducing M1.1

The interface stores program status as 0 available, 1 retained, 2 licensed or 3 commercialized. In [the market script](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_market.txt), several checks accept every positive status. The deployment cost calculation subtracts the numeric status of program 8. [The results script](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_results.txt) also checks program 10 during fatigue recovery. The existing license test counts research awards. It does not check whether internal benefits leak into the other outcomes.

Run the following in Python from the repository root. It uses an in-memory company, a convoy protection offer and full contingency support. Vary one program at a time.

```python
import sys
sys.path.insert(0, "_tools/mercenaries")
from simulate import Game

for program in (6, 8):
    for status in range(4):
        game = Game()
        game.run(1, "establish_company")
        game.run(2, "setup")
        game.db[2]["cm_job"] = 3
        game.run(2, "offer_contract")
        company = game.db[1]
        company["cm_tech"][program] = status
        company["cm_protection"] = 3
        game.run(1, "read_offer")
        print(program, status, company["cm_cost"], company["cm_odds"])
```

| Status | Program 6 convoy odds observed | Program 8 cost observed | Expected internal effect |
|---|---:|---:|---|
| Available | 65.5% | $6M | Baseline |
| Retained | 77.5% | $5M | Keep the respective company benefit |
| Licensed | 77.5% | $4M | Same odds and cost as baseline |
| Commercialized | 77.5% | $3M | Same odds and cost as baseline |

Use comparisons against the baseline in regression tests so future price changes do not invalidate the test. Keep the stored status codes stable for existing saves.

## M2 · First native sessions and persistence

Use an authorized isolated profile and disposable saves. Confirm the loaded mod directory, revision, game version and bookmark before collecting results. Keep the two starts separate in the evidence record.

- [ ] **M2.1 — Open the office in 1949 and 1980.** Check the startup log, decisions, all ten tabs, founding, closing and reopening at 1366×768 and 1920×1080. Test hiring without a company. Verify the default, historical and disabled rules, plus economy-off and espionage-off behavior. Capture any failing button and its trigger.
- [ ] **M2.2 — Follow one contract from each side.** Use the [worked training example](../../docs/mercenaries.md#a-first-assignment-without-a-foreign-bidder) and a foreign employer. Compare treasury, company balance, escrow, personnel, lot and report before posting, after signing and after closure. Ensure domestic work cannot farm foreign wins or standing.
- [ ] **M2.3 — Save and reload.** Cover an open invitation, an active deployment, two sponsor slots, construction, screening, wound recovery and a field trial. Compare identifiers, amounts, remaining days, locks and reports before and after reload. Check that loading an older save initializes data once without duplicating start-up funds.

## M3 · Field deployments and exceptional endings

- [ ] **M3.1 — Validate all four packages.** At a controlled employer capital, verify one client-controlled formation with 3, 4, 5 or 6 dedicated battalions respectively. Check template locks, equipment draw, replacement manpower, division caps and two countries using the same package at once. Capture the actual counts.
- [ ] **M3.2 — End service safely.** Exercise normal expiry, final-month renewal, recall, destruction, peace, new enemy relationships, civil war, capitulation and annexation. Verify a single settlement, release of reservations, no windfall from removal and no deletion of unrelated units. Repeat a contract of the same grade after cleanup.
- [ ] **M3.3 — Preserve CWIC content.** Check the Indochina wartime cap and existing Malayan, Simba and Dominican formations. Verify the East German focus still fires its civilian event and the separate Kahle decision respects the selected rule.

## M4 · Campaign integration and balance

- [ ] **M4.1 — Play the regional briefs.** In the 1949 campaign follow eligible Malayan, Katangese and Simba sequences as events develop. In 1980 check Saudi training, Vinnell eligibility and the absence of obsolete conflict offers. Verify one early end and one completed three-stage chain, including local choices, for each region.
- [ ] **M4.2 — Test growth and failure.** Occupy and recover an HQ, relocate, recruit a rescued specialist, promote a veteran, lock an assignment, repair a vehicle, complete a trial and exercise every disposition. Drive payroll into arrears. Compare intervention during the warning period with a split. A deployed officer must remain assigned until return.
- [ ] **M4.3 — Check intelligence and exposure.** Compare ordinary public work without intelligence, discreet work around 20 standing and covert work around 30 standing and 40% network strength. Verify sponsor exposure, diplomatic consequences and unchanged Black Operations personnel.
- [ ] **M4.4 — Measure the AI before tuning.** Run comparable observer periods with the feature enabled and disabled. Record elapsed time, save size, sponsor count, active postings, completed jobs, defaults and insolvencies. Check the 24-founder limit, the AI posting check when the board reaches 32 and the per-order budget. Player postings can take the board above that threshold.
- [ ] **M4.5 — Check multiplayer settlement.** Have two sponsors bid on one posted serial, then save and reload. Verify one winning sponsor, one charge and matching host and client ledgers. Record desync evidence or explicitly leave multiplayer unverified.

## M5 · Release review and future options

- [ ] Repeat the full offline checks on the candidate revision. Link results for both bookmarks and identify outstanding defects, uncovered configurations and any save compatibility limits. Update the player guide and API for changes in prices, IDs, outcomes or entry points.
- [ ] Review in-game English text and tooltips against the tested behavior. Check an early company with an empty register as well as a large company with multiple tours, casualties and a long archive.

Possible follow-ups after the first release include translated localization, more regional story chains, richer independent-firm histories and additional recruitment pools. These are proposals. Expanding employer capacity would require changing the current one-order model, escrow ownership and formation cleanup together.

## Results, 2026-12-21

```text
Date and revision      2026-12-21, working tree on fe25ab8d95 (uncommitted)
Evidence type          native, HOI4 1.20.1, isolated profile, full CWIC, bookmark 1949, default rules,
                       economy on

Faults found and fixed, each with a source check in test_mercenaries.py (NativeFaults):
  manpower > 0 is no trigger (has_manpower); scripted effects called from on_startup had no scope;
  num_battalions_with_type@cm_detachment_N needed common/synchronized_dynamic_tokens; a single dollar
  sign in text opened a key reference ($$ is written now). A fifth check guards a known trap: the game
  reads NOT = { a b } as "neither", simulate.py as "not both", so each NOT holds one condition.

M2.2 partial           fixture.py, played as USA. Foreign tender (MEX, military training): escrow 8, signed,
                       ticked to the last day, settled, 8 paid, report filed. Invitation (CAN): signed,
                       recalled at 45 days, 2 paid, 5 refunded. Independent firm (CAN): hired, settled,
                       busy flag released. Domestic work by the country's own company, by decision: 2 paid
                       on signing, recalled, one report.
                       Missing: the 1980 bookmark; the farming check for domestic wins and standing.
M3.1 partial           Light package: MEX 6 to 7 divisions, 4 battalions of cm_detachment_2 counted; GUA
                       held the same package at the same time, counts separate. By decision as PRC:
                       439 to 440 divisions, fee 48 with 12 paid and 36 held.
                       Missing: the other three packages, template locks, equipment draw, caps.
M3.2 partial           Recall of a field formation by decision: formation removed (440 to 439), 36
                       refunded, firm free again, one report. Missing: every other ending.
M2.1 superseded        The decision layer was checked instead, in two click runs (USA, PRC): both
                       categories and their headers, the order decisions (training and foreign combat
                       service taken), the grade event, the order event (own company and a named firm
                       taken; open tender offered, not taken), chartering (five forms offered, two
                       taken), the staff's proposal with three packages and its refusal, answer and
                       recall as targeted decisions, subsidy, dividend and pay settlement, the register's
                       two pages opened from the header, from an event and from the Black Operations tab.
                       error.log held no line naming a mercenary file in either run.
                       Found in these runs and fixed: a sixth event option below the frame; a 500 by 250
                       picture used as a decision icon.
                       Not seen in the game: the decision icons after that last fix, the invitation
                       decision, the security review, renewal, events 24 and 25, the rules other than
                       default, economy off, espionage off, other screen sizes, save and reload.
Offline on the same tree: 59 tests; generator comparison 1,459 strings, 95 actions, 130 sprites;
                       25 intelligence checks; 302 and 778 texts fit their boxes.
```

## Recording results

Check an item only when its stated outcome is supported. Keep a partial result under the item with the missing case named. For a fix, record the failing case and the same case after the change. Use revision-relative links to shareable evidence where available. Keep private saves and local machine paths out of this file.

```text
Date and revision
Item and status (open / partial / verified / blocked)
Evidence type (source / offline test / offline render / native / multiplayer)
Command or game build, bookmark, countries, rules and dates
Steps, expected outcome and observed outcome
Before and after counts, relevant log lines or evidence link
Remaining cases and next action
```
