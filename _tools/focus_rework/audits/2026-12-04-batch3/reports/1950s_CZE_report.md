# 1950s_CZE report (Tier 1)

Status: **done**. No focuses added or removed, no restructure. 4 shared-file items in the ledger (1 needed: timed-idea tokens).

## Pass 1: what the tree is

- Loaded by the `country` filter (CZE, `default = no`); the only CZE tree, so it runs from the 1949.5.23 start to the end of the game. Nothing in `CWIC_focus_tree_transitions.txt` loads or replaces it; no other file reads its focus ids except `common/ai_focuses/CZE.txt` and `CZE_strategy_plan.txt` (ids kept).
- 106 focuses, 5,300 days, every cost 10. Branches: Sovietization/culture (x0-12), Gottwald's plan and purges (x15-27) ending in the Presidium fork **Purge Gottwald** (alt, Slansky rules) vs **The Slansky Trial** (historical), each with an 8-focus follow-up; the shared First Five-Year Plan centre; the Twentieth Congress (flag-gated) whose event picks **Husak** (reform) or **Novotny** (hardline) branches; a Destalinization branch (needs Purge Gottwald); the Second Five-Year Plan; military (air force, ground forces, security).
- Holes: the 1953 currency reform and Plzen riot were unconnected; the 20th Congress needed a flag only the Stalin Soviet tree sets (softlock under other Soviet paths); no two-ended diplomacy; nothing tied the tree to Comecon or to the 1968 Prague Spring crisis; Gottwald never dies on the hardline path unless the Novotny focus is taken; nothing between ~1960 and 1967.

### Scores (before -> after, 0-3)

| Axis | Before | After | Evidence (after) |
|---|---|---|---|
| Tradeoffs | 0 | 2 | Purge/Slansky fork moves Comecon satisfaction -15/+10; reform path drives Prague Spring risk; spirits with real maluses |
| CWIC mechanics | 0 | 3 | 51 focuses use spending, policy laws, economic axis, development, inflation, corruption, consumer industry or Comecon |
| Modifier range | 1 | 2 | Productivity, education gain, drift, farm/arms construction, arms income, core defence; intel modifiers removed |
| Clarity | 1 | 2 | Tooltips on all flag/event gates; hidden Inflation Crisis removed |
| Diplomacy | 0 | 2 | Tito, Israel, Egypt/Syria answer by event; Comecon satisfaction/dependency on 21 focuses |
| Integration | 1 | 2 | Pilsen chained to Monetary Reform; Comecon crisis 6 (Prague Spring) now responds to the path |
| AI | 1 | 2 | Fork weighted by game rule and historical mode; event already weighted |
| Loc and icons | 1 | 3 | 106 descriptions rewritten, all icons defined |
| Layout | 2 | 2 | Unchanged; fork ends are far apart (proposed) |
| Off-history | 0 | 2 | 20th Congress date floor; SOV/YUG/ISR/EGY/SYR bypasses and existence checks |

Defects found: 2 empty rewards, 12 removed-identifier calls (media temp ideas), 2 idea-file FAILs, ~30 permanent spirits on one path, 20 focuses with instant factories/free slots/resources, oversized tech bonuses (115-150%, 2 uses), research slot, intel spirit, a hidden 700-day Inflation Crisis, a 20th-Congress softlock, a joke description. No flat money, no influence calls, no `cwic_wip_content_enabled`.

## Changes by branch

- **Sovietization/culture:** Stalinist Order (new regime spirit) replaces Total Loyalty; culture spirits timed (730 d); censorship and religion through `swap_media_ideas`/`swap_religious_ideas`; architecture is development progress in Prague and Ostrava; Toufar outcomes have effects.
- **Economy/plans:** Czechoslovak First and Second Five-Year Plan spirits (1,460 d) replace East German ones; economic axis steps (planned x3, public x2, market x2 on reform); all instant factories become development progress or one queued building with slot check; Monetary Reform (from May 1953) lowers inflation and fires the Plzen riot; Industrialize Slovakia now targets the three Slovak states (one old target was North Bohemia).
- **Agriculture ladder:** Agricultural Mismanagement -> Unified Agricultural Cooperatives (JZD) -> Consolidated Cooperatives (Novotny) or Cooperative Reform (reform/Husak), always one at a time.
- **Purges/fork:** proper `mutually_exclusive` fork with AI weights and a 1951.9.1 floor; Purge Gottwald -15 Comecon satisfaction, Slansky Trial +10; Crush the Plzen Uprising needs the riot (bypassed if none by 1954).
- **Succession:** 20th Congress opens on the flag, after 1956.6.1, or without a USSR; marker focuses have rewards.
- **Reform paths:** Destalinization, Tito/Israel events, Israeli arms sale needs accepted ties; Czechoslovak Road to Socialism replaces the regime spirit; Comecon satisfaction falls (feeds crisis 6 in 1968).
- **Hardline path:** Neo-Stalinism swaps the regime spirit; date floors on Majales (1956.5), Hungary (1956.10.23), constitution (1959.6); constitution replaces Slovak Autonomy with Slovak Organs Curtailed.
- **Military:** spending steps instead of flat XP on roots; Soviet equipment cut (75 La-9, 50 MiG-15 + licence, 50 T-55 from 1957 + licence), bypassed without a USSR; security focuses are policing steps; Iron Curtain spirit; Egypt/Syria arms deal event.

## Counts

| Metric | Before | After |
|---|---|---|
| Focuses | 106 | 106 |
| Total days | 5,300 | 3,560 (historical path ~2,680, reform path ~2,990) |
| Empty rewards | 2 | 0 |
| Missing loc (titles/descs) | 0 (many wrong or joke) | 0 (all 106 rewritten) |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 2 (both broken) | 51 |
| Distinct modifiers in family spirits | 32 (incl. intel) | 31 (no intel) |
| Permanent spirits at start | 3 (+ Fiscal Collapse crisis) | 3 (+ Fiscal Collapse, removed by Monetary Reform) |
| Permanent spirits at end, historical (Slansky/Novotny) | ~22 | 4: Neo-Stalinism, Consolidated Cooperatives, Slovak Organs Curtailed, State Corruption |
| Permanent spirits at end, reform (Gottwald purge/Husak) | ~24 | 4: Czechoslovak Road to Socialism, Cooperative Reform, Slovak Autonomy, State Corruption |
| Diplomacy focuses (two-ended) | 6 (0) | 13 (4: Tito, Israel, Egypt/Syria arms, Israeli arms transfer) |
| Forks with AI weighting | 0/0 (fork had no ME) | 1/1 (+ congress event weighted) |
| Lint FAIL / WARN | 16 / 1 | 0 / 0 |

## Mandatory checks

1. **Removed paths:** no focus ids, flags or events removed. `Czechoslovakia.1` moved from Crush the Plzen Uprising to Monetary Reform (still fired). Every `remove_ideas` kept or covered: `fiscal_collapse_1` (Monetary Reform), `agricultural_mismanagement` and `peoples_communes` (agriculture swaps), `total_loyalty` (`CZE_end_personality_cult`), `gulag_politic`/`_expanded` (Liberalize the Regime), `high_quotas` (Reduce Quotas). Ideas no longer granted: only generic readers exist (`gulag_politic_expanded` in UN voting/Arab League/UN tab; `paramilitarism_focus` in an Indochina removal) and none depend on CZE having them.
2. **Tags:** CZE, SOV, YUG, ISR, EGY, SYR, HUN, all in `common/country_tags/`.
3. **No `has_building`.** 4. **`free_building_slots`** only on `steel_factory`, `arms_factory`, `synthetic_refinery` (state buildings); `anti_air_building` queued without a slot check. 5. **No `$PARAM$`**; helpers `CZE_comecon_shift` (temp vars), `CZE_end_personality_cult`, `CZE_add_reform_socialism` take none. 6. **No `relative_position_id`.** 7. **No `for_each_scope_loop`.**
8. **Scopes:** development effects inside state scopes; `send_equipment` in CZE scope (focus) or FROM = CZE (event); Comecon shifts in CZE scope (events call it inside `FROM`); opinion effects guarded by `country_exists`; `create_production_license` in SOV scope.
9. **Transitions:** `CWIC_focus_tree_transitions.txt` has no CZE entry; nothing to break. The IC monthly pulse that fires `Czechoslovakia.999` (July 1960) and `prague_spring.1` (late 1967) is untouched.
10. **No pulse logic added.**

## Hooks

Created: `CZE_pilsen_uprising`, `CZE_YUG_rapprochement`/`_refused`, `CZE_ISR_ties`/`_refused`, `CZE_arms_deal_received`/`_concluded`/`_refused`; Comecon satisfaction now feeds crisis 6 (Prague Spring). Wanted: YUG and EGY/ISR trees reading the flags. Details in `ledger/1950s_CZE.md`.

## Cuts and merges

None. All 106 focuses kept with their ids and positions.

## Focuses needing art

- `CZE_Increase_Consumer_Goods_Production` reuses `GFX_generic_focus_trading_merchant_shipping` (same as Increase Foreign Trade).
- `CZE_Empower_Workers_Councils` and `CZE_Increase_Worker_Control_of_Industry` share `GFX_Workers_Councils`.
- `CZE_Empower_the_StB` uses `GFX_generic_revolutionary_women`.

## Not verifiable without the game

- `set_politics` with only `ruling_party` and `elections_allowed` in Liquidate the Opposing Political Parties.
- Tooltip display of the `if`-guarded swaps (workers/media) and Comecon custom tooltips.
- `send_equipment` behaviour when the stockpile is short.
- `check_generated_content.py` fails from the repo root (`ModuleNotFoundError: check_unset`); with `PYTHONPATH=_tools/companies` it **PASSES** (11 files, 680 effects). The failure is a tool import path, not content.

Historical doubts: Husak as 1956 leader (game-rule alt path, kept); Slansky as a reformer after purging Gottwald (kept, existing alt path); the Warsaw Pact idea at the 1949 start (history file, proposed).

## Suggestions (not built)

- A 1960s CZE tree (Third Five-Year Plan collapse 1962-63, Sik reforms, Slovak federalisation, Dubcek) loaded by a transition entry; the 1950s core ends around 1960.
- A Gottwald death event (March 1953) that completes First Secretary Novotny on the hardline path.
- Move the Slansky Trial subtree next to Purge Gottwald so the exclusive pair is adjacent.
- Give Agricultural Mismanagement a real malus (ledger #2, needs BUL/PER owners).
