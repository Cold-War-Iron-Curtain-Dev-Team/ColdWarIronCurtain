# Maintaining Private Military Affairs

Start here for a mercenary task in CWIC, whether you are a contributor, Claude, Codex or another coding assistant. The [player guide and scripting API](../../docs/mercenaries.md) describe the design. The [roadmap](ROADMAP.md) tracks open work, acceptance criteria and evidence. This file explains how to change the implementation.

## Starting a session

1. Check `git status --short --branch` and `git log -1 --oneline` from the repository root. The original implementation is `fe25ab8d95` on `mercenaries-dev`. Use that revision as a reference when comparing checkouts. Follow the user's requested branch and preserve unrelated edits.
2. Locate [the core effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/Mercenaries.txt) and [the generator](build.py). If either is missing, check the selected revision before recreating files. For a specific assignment, work on that request. For an open-ended continuation, pick the first applicable unchecked roadmap item and read its completion criteria.
3. Identify the source file below. Run the relevant baseline checks, make the smallest coherent change, regenerate affected outputs and repeat the checks. Record any remaining engine checks in the handoff.

### Example request for Claude or Codex

Adapt the branch and task ID to the assignment. This example targets the first open issue on the original feature branch.

> Work on `mercenaries-dev` in the CWIC checkout. Read `_tools/mercenaries/README.md`, `_tools/mercenaries/ROADMAP.md` and `docs/mercenaries.md`. Take M1.2 only. Cover the four regional sequences in the offline tests, fix what they show and rerun the checks available in this checkout. Record the result and any remaining native checks in the roadmap. Leave the game closed and the changes local for review.

## Which file should I edit?

The mod root is [Cold War Iron Curtain](../../Cold%20War%20Iron%20Curtain/). Paths in the two tables are relative to that directory unless linked directly. HOI4 loads the mod files. Python is only used during development.

### Handwritten game scripts

Most logic lives in [common/scripted_effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/). The suffixes below identify files named `CWIC_Mercenaries_<suffix>.txt`.

| Area | Source | First symbols to inspect |
|---|---|---|
| Founding, national payments, payroll, company totals | [Mercenaries.txt](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/Mercenaries.txt) | `cwic_merc_setup`, `cwic_merc_establish_company`, `cwic_merc_national`, `cwic_merc_spend`, `cwic_merc_monthly_company` |
| Eligibility, caps, opposing clients, intelligence access | [common/scripted_triggers/CWIC_Mercenaries.txt](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Mercenaries.txt) | `cwic_merc_job_valid`, `cwic_merc_ready`, `cwic_merc_can_sign`, `cwic_merc_network` |
| Office, state selection, construction | [management](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_management.txt) | `cwic_merc_next_site`, `cwic_merc_move`, `cwic_merc_construct`, `cwic_merc_recruit` |
| Personnel, squads, recovery, splits, development | [personnel](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_personnel.txt) | `cwic_merc_add_specialist`, `cwic_merc_recover`, `cwic_merc_split`, `cwic_merc_progress` |
| Vehicle records and repairs | [fleet](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_fleet.txt) | `cwic_merc_find_vehicle`, `cwic_merc_receive_vehicle` |
| Offers, signature, payments, duration and renewal | [market](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_market.txt) | `cwic_merc_offer_contract`, `cwic_merc_start_contract`, `cwic_merc_tick`, `cwic_merc_renew` |
| Outcomes, return of assets, refunds, reports | [results](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_results.txt) | `cwic_merc_resolve`, `cwic_merc_reward`, `cwic_merc_return`, `cwic_merc_end_contract` |
| Historical availability, AI budgets, bidding | [ai](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_ai.txt) | `cwic_merc_registry`, `cwic_merc_ai_budget`, `cwic_merc_ai_week`, `cwic_merc_ai_month` |
| Focus rewards, embargo, Kahle Brigade | [content](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_content.txt) | `cwic_merc_contacts`, `cwic_merc_dismiss`, `create_GDR_communist_mercenary_group` |
| What each decision and event option does, the lists the register shows | [orders](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_orders.txt) and [its triggers](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Mercenaries_orders.txt) | Orders and contracts: `cwic_merc_d_order`, `cwic_merc_d_engage`, `cwic_merc_d_answer`, `cwic_merc_d_send`, `cwic_merc_d_found`. The company's own business: `cwic_merc_d_build`, `cwic_merc_d_survey` and `cwic_merc_d_move`, `cwic_merc_d_board` and `cwic_merc_d_hire`, `cwic_merc_d_promotions` and `cwic_merc_d_promote`, `cwic_merc_d_squad_plan` and `cwic_merc_d_squad`, `cwic_merc_d_buy`, `cwic_merc_d_fund`, `cwic_merc_d_design`. What the windows show: `cwic_merc_d_bars`, `cwic_merc_d_register_lists` |
| Startup, clocks, war, peace and annexation | [common/on_actions/CWIC_Mercenaries.txt](../../Cold%20War%20Iron%20Curtain/common/on_actions/CWIC_Mercenaries.txt) | Daily employer tick, weekly registry and AI, monthly company and campaign updates |

The files named `CWIC_Mercenaries.txt` under `common/game_rules`, `common/dynamic_modifiers` and `common/opinion_modifiers` are also handwritten. Existing focus hooks live in `common/national_focus` in `BFR_60s.txt`, `COG_60s.txt`, `DOM_49.txt`, `GDR_1953_Dahlem.txt` and `RHO_Smith_1965.txt`. Preserve the existing national formations and East German civilian route.

### Generated game files

Edit the Python source and regenerate. A manual fix to any output in this table disappears on the next build.

| Source in this folder | What it controls | Outputs |
|---|---|---|
| [catalogue.py](catalogue.py) and [common.py](common.py) | Stable item order, IDs, fees, names, localization and shared script helpers | Used by the generators below |
| [tables.py](tables.py) | Quotes, development, promotions, prerequisites, locked unit packages, deployment and removal | `common/scripted_effects/CWIC_Mercenaries_tables.txt`, `common/scripted_triggers/CWIC_Mercenaries_tables.txt`, **`common/scripted_effects/CWIC_Mercenaries_field.txt`**, `common/units/CWIC_Mercenaries.txt` |
| [catalogue.py](catalogue.py) (`FIRM_TABLE`, `OWN_NAMES`) through [tables.py](tables.py) | The firms for hire: years on the list, the work each takes, whom it serves, the name a country's own company takes, and `cwic_merc_today` (the day of the month for a paper's date line) | `common/scripted_effects/CWIC_Mercenaries_firms.txt`, `common/scripted_triggers/CWIC_Mercenaries_firms.txt` |
| [texts.py](texts.py), [texts_fr.py](texts_fr.py), [texts_sov.py](texts_sov.py) | The papers: title, text, option labels and sources of every event, by family and period, and the game-rule texts. The French and Soviet versions are in files of their own, taken in by `adopt()` at the end of [texts.py](texts.py) | Read by [build.py](build.py), [decisions.py](decisions.py) and [register.py](register.py); nothing is written from them directly |
| [catalogue.py](catalogue.py) (`CAMPAIGNS`, `COMMANDERS`, `UNITS`) through [tables.py](tables.py) | The campaigns of the record: who is asked for which contract and when, the formation a case names, the papers or scenes that tell it, the formations with a name of their own and the foreign officers who command them | `common/scripted_effects/CWIC_Mercenaries_campaigns.txt` (`cwic_merc_campaigns`, `cwic_merc_case_hire`, `cwic_merc_case_firm`, `cwic_merc_case_result`, `cwic_merc_lead_<key>`, `cwic_merc_unlead_<key>`), `common/scripted_triggers/CWIC_Mercenaries_campaigns.txt` (`cwic_merc_case_valid`, `cwic_merc_garrison`), `common/characters/CWIC_Mercenaries.txt` |
| [tab.py](tab.py) | The decisions tab: the names of the categories, every title, description, heading and tooltip, and the short name a sentence calls a firm by (`[CM_short]`). [print_tab.py](print_tab.py) prints the tab as a country would read it | Read by [decisions.py](decisions.py) and [register.py](register.py) |
| [scenes.py](scenes.py) | The scenes: text, pages, options, sources, the country and days each belongs to, and what an answer sets off later (`later()`) | `events/CWIC_Mercenaries_scenes.txt`, `common/scripted_effects/CWIC_Mercenaries_scenes.txt` (`cwic_merc_scenes`) |
| [words.py](words.py) | The word for each number in the ledgers (a person's name and status, a squad's trade, a lot, a vehicle's call sign, a building, a programme), as scripted texts that papers, decisions, headers and register rows all share | Read by the modules below; nothing is written from it directly |
| [decisions.py](decisions.py) | The four decision categories, every decision, and the events the decisions open (20 to 25 and 30 to 35) | `common/decisions/CWIC_Mercenaries.txt`, `common/decisions/categories/CWIC_Mercenaries.txt`, `events/CWIC_Mercenaries_orders.txt` |
| [register.py](register.py) | The headers under the four categories, the read-only company register (six pages) and its tab on the Black Operations window | `interface/CWIC_Mercenaries_register.gui`, `common/scripted_guis/Mercenaries_register.txt` (named to load after `IC_Espionage_Expansion.txt`, which holds the parent window), `gfx/interface/cwic_mercenaries/{register,row,report,folder}.dds` |
| [art.py](art.py) | Compound, emblems, controls and references to CWIC portraits | `gfx/interface/cwic_mercenaries/*.dds`, `interface/CWIC_Mercenaries.gfx`. The portraits under `gfx/leaders/_espionage` are existing dependencies. |
| [build.py](build.py) | Build order, events 1 to 13, 15, 16 and 26, story text and collection of English strings and scripted texts from every module | `events/CWIC_Mercenaries.txt`, `common/scripted_localisation/CWIC_Mercenaries.txt`, `localisation/english/CWIC_Mercenaries_l_english.yml` with UTF-8 BOM. A dollar sign in a string is written `$$`, as the game needs. |

The first interface was a ten-tab desk with 95 click actions (`desk.py`, `roster.py`, `trading.py`; Codex, `fe25ab8d95`). It left the build on 2026-12-22, when the decisions had taken over all of its functions. Its four outputs are named in `RETIRED` in [build.py](build.py): a build deletes them and `--check` reports one that has come back. The modules are in git history.

### Decisions first

Play happens in decisions and events. A window only shows. This is the team's interface rule (2026-11-30) and the reason for the rebuild that began on 2026-12-21.

- Every `complete_effect` and every event option calls one `cwic_merc_d_*` effect from the handwritten orders file, with the choice in `cm_pick`. [simulate.py](simulate.py) can then test it. Put no logic in [decisions.py](decisions.py).
- A decision opens its event at once, also while the game is paused. An event shows five options at most: the frame has no room for a sixth. Gate the options so that no state of the ledgers offers more.
- Four categories. `CM_affairs` (every eligible country): orders, invitation, cancelling, renewal, the charter. `CM_company`: tenders, recall, staff, accounts, the company's form, director and site, the register. `CM_compound`: the twelve works, the squads, drill. `CM_stores`: the eleven lots, repairs, rifles from the army, the eleven programmes, the design board. Each has a header (`scripted_gui`) with its own figures.
- The staff proposes and the director chooses. A job's team comes as three packages (`cwic_merc_d_propose`). Recruits come before a board of three candidates (event 30), promotions as a list of four (31), sites as a survey of four (32), a squad as a proposal with the trades the compound can keep (35). Given up with the old desk, on purpose: choosing one officer, squad and vehicle by hand for a job, locking or moving one member of staff, naming a squad's leader, choosing which squad drills and which lot is repaired.
- A line that costs money shows its price at the right: `cost()` for the treasury's money, `own()` and `own_cost()` in [decisions.py](decisions.py) for the firm's.
- What cannot be ordered is not listed: conditions of place, crew, building, technology and class stand in `visible`. Only a shortage of money (or of rifles) greys a line. A category with nothing to list stays on the screen with its heading (`visible_when_empty = yes`).
- Standing orders on postings are four decisions of which only the next in turn is shown. Prototype programmes are shown only to a company of class 5.
- Name only sprites that the mod's own `interface/decisions.gfx` defines as a decision's or a category's `icon`: the mod replaces the game's file, and a missing name draws nothing. A test holds this.
- Name only icon-sized sprites as a decision's `icon`. The game draws the sprite at its full size, and `GFX_decision_mercenaries` is a 500 by 250 picture.
- The same holds for a category's `icon`: about 52 by 40. The mod's `GFX_decision_category_equipment_purchasing` is 110 by 100 and covered the heading (seen 2026-12-22). The icon test measures every category picture that is in the mod's folders.
- **A flag set for a number of days needs a value.** `set_country_flag = { flag = x days = 30 }` sets nothing in 1.20.1: `has_country_flag = x` stays false, on that day and after. Write `days = 30 value = 1`. The same holds for global flags. Proved in the game on 2026-12-22 by [fixture_company.py](fixture_company.py) after a headquarters move left every decision open; ten settings of eight flags in the mercenary scripts were dead until then (`cm_moving`, `cm_wait`, `cm_grace`, `cm_contacts`, `cm_recent_tender`, `cm_reform`, `cm_board_sat`, `cm_demobilization`). [simulate.py](simulate.py) follows the game's rule and a test in `NativeFaults` reads every script for it.
- **Foreign officers are characters recruited in the country's history file and given a command by effect.** `add_corps_commander_role` and `remove_unit_leader_role = { character = X }` work on a character recruited that way, also for a country that did not exist at the start and for a character without a portrait; `X = { is_corps_commander = yes }`, `any_army_leader = { is_character = X }` and `army_leaders^num` all read the result. `add_resource` takes a negative amount and the state's `resource@chromium` shows it at once. Proved in the game on 2026-12-23 by [fixture_katanga.py](fixture_katanga.py).
- A delayed event (`days = 1`) arrives 24 game hours after the answer that sent it, and an AI country reads both pages of a scene in the hour it arrives (same run).
- A decision just taken stays in the list, hatched, at the end of its category until the game's daily refresh, also when its `visible` no longer holds. This is the game's own behavior and needs no fix.
- A targeted decision (`target_array`) appears a game day after its target qualifies and is listed after the category's other decisions. A country is not offered itself as a target.
- One scripted window per register page. A window nested inside another ignores its own `visible`.
- Only a design the company keeps (`cm_tech` status 1) serves the company. A licensed design gives the country one research bonus, a sold one $50M, and neither changes a job's cost, odds or risks afterwards (roadmap M1.1, fixed 2026-12-22).

### Writing

Every event is one document of the country and the date that reads it: a memorandum, a loose minute, a telegram, a report. The lead approved this form on 2026-12-22 after rejecting narrated prose. All 29 events are written so (the six papers of the company's own business, 30 to 35, in all four forms; Britain reads the general form of those, as of papers 8, 9 and 25); a tooltip states the effect and nothing else. The lead has since ruled that events become scenes (below); until an event is rewritten as one, its paper stands.

**Scenes** (ruled 2026-12-22, night) live in [scenes.py](scenes.py): long-form fiction in close third person, wry and worldly, dense with fact. "The Green Ledger" (event 40) is the reference; read it before you write one.

- **Who watches.** The real principals where a state decides; invented witnesses where the event is about what it cost.
- **Length.** A one-off event has two pages, 450 to 600 words. The first ends on a turn, and its only button is a word or two from the scene. A recurring event has one page, 200 to 280 words, and varies with the work and the result.
- **What every scene carries.** Figures and terms, places and things, people with a past, and what each answer sets off. Fees, odds and names are read out, argued over or lie on the desk; the tooltip has the exact effect.
- **Speech carries the argument:** two people who disagree, each for a reason of his own. Plain double quotes work inside an event text (seen in the game 2026-12-22); the build lets them through for scenes only.
- **The narrator is amused, not cruel.** No jokes about the dead, the wounded or hostages.
- **Real people:** no invented crimes, contested claims as alleged, and a last source line that names everything invented, spoken words included.
- **Season and figures follow the date.** No figure stands in a scene before its time. Where the game's own script moves history (it ends Katanga on 1 December 1962, seven weeks early: `KATANGA_ENDS`), a scene is brought forward, carries no date that the game contradicts, and says so in its last source line.
- **Dated and called.** A dated scene has a country, a first and a last day and a test. The month's check (`cwic_merc_scenes`) sends it ahead so that it is read on its first day, or at once at a later check up to its last. A scene without a country is called: by a stage of a campaign (`scene=` in `CAMPAIGNS`) or by another scene's answer (`then(n, days)`). A test holds that every called scene is named and every named scene exists.
- **What an answer may use.** `tip()` for a line of the tooltip (plain text, no colour codes; `[?cm_quote|0]` prints a value), `quiet()` for what needs no line, `take(case, k)` to engage the formation of a campaign's stage (with `CAN_HIRE` on the option, so that it shows only while the treasury can pay), `then()` for the next scene, `later()` for what follows months on. A paragraph that depends on an earlier answer is a `selector()`; the page test measures its longest reading.
- **The page** holds about 32 lines of 80 characters with two options on a 1080 screen; in a 900-high window the last option of a full page lies below the edge. An option label has 44 characters at most, quotes included.

**The decisions tab** has its own standard, ruled the same night after the lead rejected the first texts ("the compound, the company, really?!"). It lives in [tab.py](tab.py) and is held by the tests in class `Tab`:

- A title is an order in plain words: a verb, one act, no label ("Build More Barracks Huts", never "Works: Barracks").
- A firm is called by its name and a place by its town. No line says "the company" or "the compound".
- A description is two or three sentences by the same amused narrator, about people, then the function in plain words. Medical matters, ransoms and the memorial are told straight.
- Everything is written once, the British way; `us()` makes the American reading, by swaps of spelling and of trade (lorries, trucks; quartermaster, supply officer). Where a swap is not enough, the line is a pair (general, American).
- Read it before you ship it: `python -B _tools/mercenaries/print_tab.py us new` (or `gen`, and `grown` or `trouble`).

The rest of this section is about the papers.

- **Versions.** [texts.py](texts.py) keeps a text by family (`us`, `uk`, `fr`, `sov`, and `gen` for everyone else; `FAMILIES` in [catalogue.py](catalogue.py)) and period (`a` to 1959, `b` 1960 to 1979, `c` from 1980). The game shows the most particular version that exists: family and period, family, general and period, general. A general version is required. A tag joins a family only when its own offices are written.
- **What a paper holds.** A heading as the form had it, numbered paragraphs, a signature with an office. Something happens: a named person, a place and an hour, what went wrong, who wants what by when, and one office that disagrees with another. The options answer the paper. Fees, terms and odds stand in the paper; the tooltip states the effect and nothing else. No sentence explains the game.
- **Names.** Real companies and real people, each only in the years the source gives. A firm's line and years are in `FIRM_TABLE`, an office's name in the dated texts at the top of [texts.py](texts.py). No crime is invented for a real person, and a contested claim is written as alleged. Invented staff are listed in `INVENTED` and share no family name with the pools the game draws staff from.
- **Sources.** `paper()` takes the source lines; they are written as `# Sources:` directly above the event, where [sources_index.py](../intelligence/sources_index.py) reads them. `(W)` marks what rests on Wikipedia alone. A line in brackets says what is invented.
- **Plain typescript.** ASCII only, no double quotation mark, no colour codes, no columns lined up with spaces. Write one dollar sign; the build doubles it.
- **The page** (measured in the game on 2026-12-22, house event frame, Poynter 14). About 80 characters to a line, 18 pixels a line, 41 an option. The frame prints the title as the heading and stamps the sheet CONFIDENTIAL, so a paper carries no classification line and no subject line that only repeats its title. On a screen 1080 high a paper with five options has room for 26 lines, with two options 32. The tests fill every scripted text with its longest reading and hold each paper to that. A firm's line is at most 140 characters, so its entry in the order paper takes three lines. An option label stays under 42 characters or it breaks into two lines.
- **The date line.** `[GetDateText]` prints the hour ("23:00, 24 May, 1949"), `[GetYear]` and `[GetMonth]` work, and the game has no word for the day alone. Write `[DATE]` in a paper: it becomes `[?global.cm_dd|0] [GetMonth] [GetYear]`, and the paper's event runs `cwic_merc_today` first.
- **Country names.** From a variable, `GetName` gives the formal name ("United Mexican States"), `GetNameDef` the name for a sentence ("Mexico", "the United States of America"), `GetNonIdeologyName` the plain name for a heading. A capital city cannot be reached from a variable; `[Root.Capital.GetCapitalVictoryPointName]` works for the reader's own.
- **Recurring papers** (the final account, the order, the staff plan) take their incident from a table keyed by the kind of work and the result, so one anecdote does not return every month.
- **A family's file.** [texts_fr.py](texts_fr.py) and [texts_sov.py](texts_sov.py) hold `OFFICES` (texts that change on given days, each with its source), `TITLES`, `TEXTS`, `OPTIONS`, `SOURCES` and `NOTES` (what could not be confirmed). A family's paper carries the same facts, values and options as the general one and names only its own offices (`[CM_fr_...]`, `[CM_sov_...]`); two tests hold that. To add a family, write such a file, add its tags to `FAMILIES` and call `adopt()` on it.
- **Signatures that change with the years.** A paper is signed by an invented officer of the period (`US_ACTION`, `US_OPS`, `UK_AS` in [texts.py](texts.py); the staff rows of the two family files, whose source is `https://invented.invalid`). No real minister or head of service signs an invented paper: the French and Soviet papers are signed P.O. and For the Minister.
- **The cases** (events 11 to 13, 15 and 16) are written for one client each, in that client's form, and have one version. Katanga's case has no paper: its scenes tell it (41 and 45 ask for the contracts), and paper 14 left the build on 2026-12-23. Their heading, addressee and signature are picked by `cm_doc_case`, not `cm_case`: the contract's end clears `cm_case` before a closing paper is read. `cwic_merc_campaigns` and `cwic_merc_reward` set `cm_doc_case` just before they send a paper.
- **Spelling.** The game names the kinds of work in American spelling. A paper outside the American family is written in British spelling, so `paper()` and `adopt()` give it `[CM_job_gb]`, `[CM_logjob_gb]` and `[CM_brief_gb]` (Emergency Defence).

## How a contract moves between countries

| Step | Country in scope | State to check |
|---|---|---|
| Post | Employer | `cm_phase` goes from 0 (idle) to 1 (open). Reserve the fee in `cm_escrow`, increment `cm_serial` and add the employer to `global.cm_board` for up to 30 days. |
| Preview and sign | Sponsor | `cwic_merc_read_offer` copies the serial to `cm_seen`. Recheck the live employer, serial, invitation, eligibility and resources at signature. Reject stale offers before spending. |
| Mobilize | Employer | `cwic_merc_activate` removes the board entry, sets phase 2 and pays the first installment. A sponsored order stores `cm_provider`, `cm_bound`, `cm_officer`, optional `cm_aide`, `cm_asset` and `cm_serial_no`. Independent firms use `cm_vendor` and the global busy flag. |
| Serve | Employer | `cwic_merc_tick` owns the remaining days. Field jobs count the dedicated battalions. A valid final-month renewal funds an extra term and settles the old one. |
| Close | Employer, then sponsor for asset return | `cwic_merc_end_contract` uses phase 3 during active settlement. `cwic_merc_return` reads the employer through `PREV`. Release the stored deployment, refund the unearned balance and return to phase 0. Repeated closure must have no further effect. |

### Compatibility and accounting

- The board stores employer references. Each employer has one order. A sponsor tracks up to four active clients in `cm_clients`. A domestic contract exercises both roles in the same country. Test this separately from a foreign pair.
- Keep company amounts in millions. Pass receipts (refunds, dividends) through `cwic_merc_national`, which takes signed millions, converts to billions for `cwic_change_money` and borrows a shortfall. Buy anything optional through `cwic_merc_spend`: set `cmt_price` to the positive price in millions, then read `cwic_elective_paid` at once and give nothing unless it is 1. It calls the national `cwic_try_elective_spend`, never borrows, and with the economy off takes political power. Gate every such purchase with `cwic_merc_d_can_pay` (set `cmt_bill`) or a trigger that calls it, so that the button and the payment ask the same question. For a closed contract, all funded terms combined must equal payments plus refunds. Deduct the company's deployment costs separately. Keep preview effects such as `mercenary_calc` free of payments and clock updates.
- Keep the original indices for personnel, squads, vehicles and reports. These arrays start at zero. Each row spans several arrays. Use status fields for retirement, death or loss. Settlement uses the dispatch records even when the player has since changed the selection.
- Most catalog IDs start at one. Append new entries and check explicit ID limits, cycles, array initialization and migration of existing saves. Independent IDs 9 and above can already belong to splinter companies. Reserving another historical ID requires a migration strategy. Check `cm_version_1` and `cm_registry_1` before changing startup data.
- Keep Black Operations and company personnel separate. The sponsor queries `cwic_esp_has_service` and `cwic_esp_network_at_least` for covert work. Test ordinary contracts with espionage unavailable.
- Keep a field formation tied to its employer, dedicated template and `cm_detachment_1` through `cm_detachment_4`. IDs 881901–881904 are generated in [tables.py](tables.py). Verify concurrent clients and cleanup in the engine before declaring these IDs safe across countries.

## Checks from the repository root

### Code-only checkout

This subset runs with Python and the repository's [Clausewitz parser](../intelligence/pdx_parse.py). It needs no portraits, DDS files, Pillow or game installation.

```sh
python -B _tools/mercenaries/test_mercenaries.py Transactions Sources.test_all_files_and_api Sources.test_legacy_units_isolated
```

It skips `Sources.test_rendering_contract`, which checks texture paths as well as interface bindings. The full generator also compares DDS bytes in check mode. Report those checks as pending when assets are absent. If a generator changed, identify the outputs that still need regeneration in a full checkout. Keep the checkout's asset policy intact.

### Full local checkout

Use Python 3.12 with Pillow. Run the first command **only when intentionally regenerating** after a generator change. It writes all generated outputs. Review the resulting file list, including untracked files.

```sh
python -B _tools/mercenaries/build.py
git status --short
```

For verification, run the read-only generator comparison, full mercenary suite and existing intelligence checks.

```sh
python -B _tools/mercenaries/build.py --check
python -B _tools/mercenaries/test_mercenaries.py
python -B _tools/intelligence/check_merge.py
git diff --check
```

For a GUI change, set `HOI4_DIR` to the local game installation if the previewer's default differs. These PowerShell commands use the offline renderer.

```powershell
python -I -B _tools/gui_preview/lint_fit.py CWIC_Mercenaries_register.gui
python -I -B _tools/gui_preview/render_mercenaries.py "$env:TEMP\cwic-merc-register"
```

[render_mercenaries.py](../gui_preview/render_mercenaries.py) draws the six register pages, the four category headers and the Black Operations tab from sample ledgers. Check the missing-sprite list, clipping and the meaning of the displayed values. The renderer cannot follow a state held in a variable, so every render reads as a company whose headquarters is lost. [simulate.py](simulate.py) interprets selected effects with controlled inputs. Neither exercises actual HOI4 scheduling, save files, combat or multiplayer.

### Native fixtures

Five scripts write run-only mods for an authorized isolated playtest. None is part of CWIC, and all expect an isolated copy of the game and of the mod at the paths named at the top of [fixture.py](fixture.py). [fixture.py](fixture.py) drives the lifecycle from a daily on_action and writes one `CWIC_MERCFX` line per check to `game.log`. [fixture_ui.py](fixture_ui.py) prepares a campaign for clicking through the decisions (`--tag` names the country played) and writes that country's ledger every day as `CWIC_MERCUI`. [fixture_papers.py](fixture_papers.py) is for reading the papers (`--tag=USA --date=1976.3.3 --start=1949`, each with an equals sign): it answers every test of the date in the mercenary scripts as on the day given, makes the three periods a matter of a variable, and adds hidden events `cwic_run.N` that each set up and open one paper (the script prints the list). They are fired from the console (`event cwic_run.12`); a paper that needs nothing set up is opened by its own number (`event cwic_merc.3`). `--start=1980` empties the 1949 bookmark so that `-start_tag` begins in 1980. The console command `tag FRA` changes the country played, so one game shows several families: wait about ten seconds after it before typing again (the country screen takes the keyboard, and letters typed then go to the game as hotkeys, the space among them), then fire `cwic_run.10` and found a company with `cwic_run.20`. A hidden event fired from the console leaves a short page with one Ok over the paper it opened. The date line of a paper still shows the run's real date. [fixture_company.py](fixture_company.py) proves the company's own business with no hand on the game: on the first day it founds a company for five countries (one of each family and one of the general form), runs every `cwic_merc_d_*` effect of the company, compound and stores categories with a `CWIC_MERCFX|own_*` line after each, and prints papers 30 to 35 and 9 whole into `game.log` with their live values (a `log` line may name a `defined_text` whose `localization_key` is an event's `desc` key, and the game writes the paper as that country reads it). Start it with any other country as the player and stop at the line `CWIC_MERCFX|own_done`. Use it where a paper's wording matters and its layout does not; the click runs remain the proof of the page. [fixture_katanga.py](fixture_katanga.py) proves the engine under the Katanga scenes the same way: on the first day it makes Katanga as `congo.3` does, puts it at war with a country that cannot reach it, and runs in its scope what the answers of scenes 45, 46 and 47 run, taken from the generated events (`CWIC_MERCFX|kat_*` lines; complete at `kat_day1`). It prints those pages as Katanga reads them, makes each of them log its arrival and the answer taken, and adds `cwic_run.1` (the February offer) and `cwic_run.2` (the state of things) for a run with clicks after `tag KAG`. A scene's first page opens its second, so a click driver must expect a new page after the press. The 1949 bookmark begins on 23 May 1949, so the first month's call of a new game is on 1 June. The click driver counts only option buttons that lie wholly inside its capture, so its last-option press takes the fourth option of a page whose fifth is cut by the window. Check `system.log` for the expected active mod count before trusting a run: the game drops a mod whose descriptor name repeats another's without an error.

## Finishing a task

For a behavior change, add a regression in [test_mercenaries.py](test_mercenaries.py) and update [the public guide](../../docs/mercenaries.md) if a player or content author would notice. For a new campaign, add a row to `CAMPAIGNS` in [catalogue.py](catalogue.py) and regenerate; `cwic_merc_job_valid`, `cwic_merc_reward`, the AI's choice and the papers all read the generated effects. A stage without dates follows the one before it and is asked by paper 11, as Malaya, the Congo of 1964 and Saudi Arabia are ([campaigns_before.txt](campaigns_before.txt) holds the effect as it was kept by hand, and a test compares those three with it). A stage with dates is asked once, in its days, by its scene. A named formation (`UNITS`) arrives under its own name with its commander (`COMMANDERS`), who must be recruited in his country's history file: recruiting from an event floods error.log. Test both the normal outcome and the situation ending early.

Use the [roadmap evidence record](ROADMAP.md#recording-results) to report the tested revision, changes, commands, results and outstanding work. The [native checklist](../../docs/mercenaries.md#native-acceptance-still-required) is for an authorized isolated playtest. A documentation or offline task leaves the launcher, normal playset and saves alone.
