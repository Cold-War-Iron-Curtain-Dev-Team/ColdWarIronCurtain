# Spain_1950s (SPR), Tier 2: report

Status: **done**. Audit table: `Spain_1950s_audit.csv` (57 rows). Ledger: `ledger/Spain_1950s.md`.

## Pass 1 summary

- Loaded by `country` factor for SPR (default tree). No transition block; `Spain_60s` is commented out in the SPR history, so this tree runs to the end of the game.
- 86 focuses, all cost 10 (4,300 days). Branches: military (army/air/navy), regime and foreign policy, economy (autarky to opening), Pact of Madrid trunk, culture/control subbranch to Opus Dei, Neo-Liberal vs Falange fork, colonies (Morocco, Ifni, Sahara, Cape Juby, Guinea). Exclusive pairs: 4.
- Scores before (0-3): tradeoffs 1, CWIC mechanics 0, modifier range 1, clarity 0 (no descriptions), diplomacy 1 (opinion only), integration 1, AI 1 (no `ai_will_do`; strategy plans only), loc/icons 1 (icons fine, no descs), layout 2, off-history 0 (US aid before any agreement, Rif to a French puppet, unchecked transfers).
- Plan stayed under the approval threshold: no focus added or removed, no restructure (two prerequisite pairs made OR).

## Changes by branch

- **Military:** first-tier focuses now move the army/air/navy budgets; US aid focuses wait for the Pact of Madrid and fall back to domestic tech bonuses; dockyard focuses actually build (Ferrol, Cartagena); naval logistics builds infrastructure in the Canaries and Fernando Po.
- **Regime / foreign policy:** timed spirits instead of permanent ones; policing, media and minorities laws through the swap system; UN application queues a real admission vote; Discreet Aid, Concordat and Pact of Madrid are two-ended events (USA, VTC, USA); the Pact moves Spain into the US sphere and adds a 10-year spirit and a US aid loan.
- **Economy:** economic-model steps, inflation, corruption, consumer industry (SEAT) and development progress in Biscay, Asturias and Catalonia replace generic ideas and free factories.
- **Technocrats:** corruption, workers law (1958 collective bargaining), corporate tax, development spending, spending cuts, IMF credit progress, a costly Stabilisation Plan (date floor June 1958) and a Spanish Miracle spirit.
- **Falange:** one-party state kept; church law, workers law and public-sector step replace removed policy ideas; Maronite stub filled; expat/Blue Legion/fanaticism spirits timed.
- **Colonies:** Morocco forks need an independent Morocco and answer through Morocco's own events; Ifni and Cape Juby check ownership with bypasses; Sahara and Guinea use development progress and infrastructure.

## Counts

| Metric | Before | After |
|---|---|---|
| Focuses | 86 | 86 |
| Days (all focuses) | 4,300 | 2,770 |
| Empty rewards | 0 | 0 |
| Missing loc (desc) | 86 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 3 | 48 |
| Distinct modifier tokens in spain_ideas.txt | 19 | 26 |
| Permanent spirits at start | 4 (memories, autarky, neutrality, Close_NATO_Ally) | 4 |
| Permanent spirits at end, Technocrat path | ~15 | 3 (memories, Close_NATO_Ally, Spanish Miracle) |
| Permanent spirits at end, Falange path | ~14 | 4 (+ one_party_state) |
| Two-ended diplomacy focuses | 0 | 6 (Pact, Exim credit, Concordat, UN admission, Accept/Resist Morocco) |
| Forks with AI weighting | 0/8 | 8/8 |
| Lint FAIL (baseline -> now) | 111 | 0 (0 WARN) |

## Mandatory checks

1. **Removed paths:** `spr.1` and `spr.5` now fire from spr.11 (Pact accepted). `spr.4` lost its caller (wrong-timed "Spain joins UN" news; proposed hook, audit #27). Flag `naval_effort_built` no longer set here: readers are only CAN/FIN/PER's own focuses. `fascist_expats` still set (no readers anywhere). `remove_ideas = catholic_missionaries` replaced by a religion-law swap; the tree no longer adds that idea. Generic ideas no longer added (Campaign_Finance_Reform, Fight_Crime, una_grande_libre, Expert_Guerilla_Fighters, reformed_bureacracy, banned_strikes, Central_Planning, tax_increase, embrace_free_trade, National_Export_Import_Corporation, ITA_italian_economic_miracle, american_loans, industrial_subsidies, economic_growth, reduce_spending, martial_law): grep shows no SPR reader. No focus ids removed; `SPR_strategy_plan.txt` and `ai_focuses/SPR.txt` ids all still exist.
2. **Tags:** USA, ENG, ARG, DOM, LEB, EGY, SYR, IRQ, JOR, SAU, FRA, ITA, POR, WGR, VTC, ISR, MOR all in `common/country_tags/`.
3. No `has_building`.
4. `free_building_slots` used only for dockyard and agri_industrial_complex (state buildings); bunkers have none.
5. No `$PARAM$`; all scripted effects set temp variables first.
6. No `relative_position_id` in the file.
7. No `for_each_scope_loop`.
8. Scopes: `add_to_sphere`, the loans, `give_military_access` run in SPR (FROM) scope inside spr.11/12; `transfer_state` in MOR scope; development progress in state scope; UN queue in SPR scope.
9. `CWIC_focus_tree_transitions.txt` has no Spain block; nothing to break.
10. No pulse logic added.

Lint: 0 FAIL / 0 WARN on all four touched files (baseline 111 FAIL, 8 WARN). `check_generated_content.py`: PASS (11 files, 680 effects); note it only runs with `PYTHONPATH=_tools/companies` because `build_companies.py` cannot import `check_unset` otherwise. That import problem is outside my files.

## Hooks

See ledger table: `SPR_pact_of_madrid_signed/refused`, `USA_SPR_bases_agreement`, `SPR_exim_credit_granted/refused`, `SPR_concordat_signed/refused`, `SPR_rif_returned`, `SPR_kept_northern_protectorate`, `SPR_holds_ifni`, `SPR_joined_IMF`. Wanted readers: USA 1950s trees (bases), MOR_1950s (Rif and Ifni), Ifni War events.

## Cuts and merges

None cut or merged. Candidates for a later merge: Address Labour Issues in Guinea, Influence Lebanese Maronites, Denounce the Judeo-Masonic Conspiracy (weak rewards).

## Art

No new focus icons needed; all icons unchanged. New spirits reuse existing sprites (generic_usa_conflict, una_grande, Currency_Devaluation, generic_production_bonus, idea_generic_free_trade).

## Not verifiable without the game

- `cwic_take_loan` scale: amounts 2 and 1 (billions) are guesses against Spain's starting cash of 14.
- Whether `step_towards_*` and the spending steps show their own tooltips (I added custom ones; may double up).
- `swap_*_ideas` level choices: media 1, minorities 1, religion 3 (or 4 on Falange path), workers 4 (technocrats) / 3 (Falange).
- Whether UN members vote Spain in before 1955.
- `common/ai_focuses/` may not be loaded by the engine.
- Historical doubts: Recruit Fascist Expatriates creates commanders for Ustaše war criminals (kept as existing intent; flag for review).

## Not finished / open

- `spr.4` orphaned (proposed hook).
- Ledger items 1-4 need the coordinator.
- `cwic_wip_content_enabled`: not used in this family.

## Suggestions (not built)

- Ifni War response chain answering `MOR_Launch_the_Assault_on_Ifni` (Operation Écouvillon with France).
- Gibraltar: queue UN action 9 on state 118.
- A Spain_60s tree (development plans, tourism, succession of Juan Carlos), loaded through the transitions file.
- A step wrapper for development spending (I used a temp-variable +1 on `development_level_value`).
