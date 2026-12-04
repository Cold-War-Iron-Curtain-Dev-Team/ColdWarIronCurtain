# 1950s_IRAN report (Tier 2)

Tree `1950s_IRAN` (`50s_PER.txt`), PER from 1950 until the 1 Jan 1960 swap to `IRAN_1960s`. 242 focuses, no structural change, no focus added or removed, no id changed. Full findings: `1950s_IRAN_audit.csv` (60 rows).

## Pass 1 summary

- Branches: military (17, x4-20 y0-4); 1950-52 spine (Razmara, Ala, Mossadegh, AIOC); 1952 election fork (National Front vs Emami); Operation Ajax fork (Shah refuses -> Qajar/Fadaiyan theocracy; Shah consents -> Crush the Protests republic / Tudeh hijacking / Salvage -> Pahlavi); republic 1954/1958 elections (Mossadegh / Toilers / Mojaheds); Pahlavi -> Gharani coup -> Concede to America / Assassination -> Gholamreza civil war or Tudeh Fall of Tehran.
- Scores before (0-3): tradeoffs 1, CWIC mechanics 0, modifier range 1, clarity 0 (no descriptions), diplomacy 1 (opinion only, Ajax wired to USA one way), integration 1, AI 1 (strategy plans only), loc/icons 1, layout 2, off-history 1 (no existence checks on foreign gifts).
- Worst defect: `PER_Public_Anger` was `always = no` and nothing completed it, softlocking the Razmara assassination and the 1951 political spine.

## Changes by branch

- **1950-52 spine**: Public Anger unlocked (after 1 Jan 1951); Nationalize the AIOC now sends Britain a boycott-or-talks event, leaves the British sphere, steps the economy towards public ownership; PP/stability trimmed; Tudeh repression raises policing.
- **National Front 1952-53**: Control Over the Military cuts the military budget a step; Parliament Dissolved waits until 1 Jul 1953 and sets `PER_majlis_dissolved`.
- **Emami 1952**: press censorship via the media law (level 2); repression spirits timed; British boycott ends through a consortium offer Britain must accept; Expand the Military raises the military budget.
- **Operation Ajax**: US focuses are completed only if Washington had not refused to work with MI6; the Tudeh hijacking also counts as a failed coup for the USA; coup outcome flags set.
- **Pahlavi**: consortium offer and US alignment request on the Shah's return; corruption through the corruption system; healthcare, education, women's and minorities laws through CWIC levers; land reform replaces Entrenched Aristocracy, Royal Socialism replaces National Monopolies; Soviet Gambit/Concede need the USSR/USA; Assassination of the Shah has a reward.
- **Civil war / Fall of Tehran**: foreign aid needs the donor; Israeli aid now comes from Israel; joining the socialist camp is a Soviet decision.
- **Qajar / Fadaiyan**: BP monopoly offers Britain the consortium; American dependence is a US sphere request; Hazara war now targets Afghanistan.
- **Republic and elections**: US alignment requests; free factories become development progress; social laws via swaps; five-year plans step towards planning.
- **Tudeh**: Warsaw Pact join is a two-ended Soviet event (sphere, COMECON, faction); non-alignment leaves any sphere; oil via Khuzestan/Abadan development.
- **Military**: founding focuses raise the matching spending level; foreign arms need the seller at peace, with bypasses; F-84s 200 -> 75; Khorramshahr base scope fixed.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 242 | 242 |
| Total days (cost x5) | 11,225 | 10,435 |
| Empty rewards | 9 | 0 |
| Missing loc (desc) | 242 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 0 | 58 |
| Diplomacy focuses with a two-ended event | 5 | 15 |
| Permanent `add_ideas` in tree | 88 | 34 (43 timed) |
| Free offsite factories | 8 | 1 |
| Forks with AI weighting | 0/10 | 10/10 |
| Lint FAIL (owned files) | 290 | 0 |
| Permanent spirits start | 4 (Close NATO Ally, AIOC, Entrenched Aristocracy, National Monopolies) | 4 |
| End, Pahlavi historical | ~12 | 5 (Close NATO Ally, Royal Socialism, Land Reform, Imperial Army, SAVAK) |
| End, Republic / Tudeh / Qajar | ~10 / ~14 / ~10 | ~7 / ~9 / ~7 (open) |

New spirit modifiers: `PER_abadan_crisis` uses `fuel_gain_factor_from_states`, `modifier_tax_efficiacy`, `production_speed_buildings_factor`, `trade_opinion_factor`, `nationalist_drift`.

## Mandatory checks

1. Removed paths: no `has_idea` reader anywhere for removed ideas (Resource_Efficiency, KOR_education_reform, access_to_health_care, womens_rights, repress_bahai, repress_minorities, state_atheism, strengthened_labor_unions, capitalism, military_expansion). `comecon_member` still added by `COMECON_member_join`. SOV_government_corruption(_endemic) no longer added or removed by this tree; readers (PHI, EGY, YUG) unaffected. Removed `generic.8` to SOV replaced by `tudeh.2`. Removed direct ENG embargo writes replaced by `iran_oil.2/.3`. No focus ids, flags or loaded trees removed. PASS.
2. Tags: USA, ENG, SOV, ISR, RAJ, AFG, IRQ, KUR, KRD, TMS, AZR, YUG all in `common/country_tags`. PASS.
3. No `has_building`. PASS.
4. No `free_building_slots` on province buildings (naval base and bunker use `add_building_construction` with province only). PASS.
5. No `$PARAM$`, no parameter blocks; temp variables then `= yes`. PASS.
6. No `relative_position_id` in the file. PASS.
7. No `for_each_scope_loop`. PASS.
8. Scopes: `add_to_sphere`/`COMECON_member_join` run in PER scope (FROM) inside USA/SOV events; development progress in state scopes; `remove_resource_rights` in ENG scope. PASS.
9. Transitions: PER block loads `IRAN_1960s` on date only; nothing it reads changed. PASS.
10. No pulse logic added. PASS.

Lint: `focus_lint.py` on all four files: 0 FAIL, 0 WARN (baseline 290 FAIL, 243 WARN).
`check_generated_content.py`: crashes with `ModuleNotFoundError: No module named 'check_unset'` in `_tools/companies/build_companies.py`, outside these files.

## Hooks

See `ledger/1950s_IRAN.md`: 12 created (flags and events), 4 wanted (UK Baghdad Pact gating, UK BP focus, USA Work with MI6 timing, transitions for non-Shah Iran).

## Cuts and merges

None. Secular Education's research slot is replaced by an education spending step and one 50% construction bonus (generosity, not intent). Every free civilian factory except American Heavy Arms' one military factory became development progress or consumer industry.

## Focuses needing art

None pointing at undefined sprites. Generic icons worth replacing: PER_Abolish_the_Monarchy, PER_Request_Azerbaijain (GFX_Commie_Treaty), PER_Assasination_of_the_Shah, PER_Coronation_of_Shah_Gholamreza_Pahlavi, PER_The_Fall_of_Tehran. 19 1970s ideas in `persia.txt` now use generic pictures and need their own art.

## Not verifiable without the game / historical doubts

- Whether major `news_event` immediates run once per recipient (AJAX.20/.100/.300 complete USA focuses idempotently, so harmless either way).
- AI chance balance of `iran_oil.2` (boycott 80, x10 historical) and `iran_political.1600` (accept 80).
- `PER_Request_Azerbaijain` (titled "Exchange Northern Regions for Economic Aid") cedes Gilan, Mazandaran, East Azerbaijan to the USSR and Kurdistan to KRD unilaterally; kept as designed, existence-checked.
- Iran joining the Warsaw Pact / founding NAM in the 1950s is counterfactual by design.
- `cwic_wip_content_enabled`: not used in these files.

## Suggestions (not built)

- A Consortium Agreement (1954) focus on the Pahlavi path tied to `PER_oil_consortium`, with oil revenue as a tax/income lever.
- A Baghdad Pact accession focus answering the UK event instead of the UK adding the idea.
- 1960s trees for Tudeh and clerical Iran, or at least flags read by `IRAN_1960s`.
- PER-specific spirits for the Tudeh and Fadaiyan paths in place of shared Turkish/generic ones.
