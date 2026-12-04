# TIB_1950s report (Tier 2)

Tree `TIB_1950s` (`TIB_1950s.txt`), loaded for TIB by default (`country = { tag = TIB }`), with no later tree. TIB_KMT_50s comes from KMT_1950s_Victory and was not touched. 204 focuses: none added, removed or renamed. Full findings are in `TIB_1950s_audit.csv` (34 rows).

## Changes by branch

- **Civil-war markers and invasion**: Outcome of the Chinese Civil War, White Sun Over China, Red Star Over China and Chinese Invasion lost their always-true bypasses. They now gate on world state (CCW_Over, owner of state 1569) and have rewards. Encourage Tibetan Uprisings in China adds Kham_Warlords to Chinese-held Kham. Tibet Defiant and Annexation of Tibet now use real gates instead of `always = no`.
- **Negotiations**: Compromise Reached fires TIB_CCW.6 on PRC. Ratifying gives white peace, `autonomy_China_Local_Government` and the global flag `TIB_Seventeen_Point_Signed`. Expel, Token and Successful Negotiations set flags.
- **Western diplomacy**: Lend-Lease (USA.6/.7), Cooperate with the CIA (USA.8/.9) and Approach the West (ENG.8/.9) are two-ended. USA.1, ENG.1 and ENG.4 set accept or refuse flags that gate CIA in Lhasa, Reopen the British Expedition and Observer Status. Seek Recognition and Join the United Nations queue UN action 17, gated on `cwic_un_votes_enabled`.
- **Himalayan diplomacy**: Officiate the Himalayan Accords sends RAJ.10 to India, which forms the faction. Treaty of Kula Khari sends BHU.5 to Bhutan, which transfers state 1898 for guarantees. Great Himalayan War is gated on the Accords and 1959. Wrong tags fixed (SIK→SKK, KOR→VIE, BHU→RAJ, ROC removed).
- **Economy and reform**: 11 money grants removed. Free offsite factories became development progress. Instant buildings became queued construction with slot checks. The Increase_Domestic_Influence stub became consumer industry. Western reform flags with no reader became Tibet modernization scripted effects. Removed `policy_*_temp` ideas became swap effects.
- **Military**: purchases became spending steps plus equipment. Khampa Auxiliaries defines its template. Unit spawns were cut. Spirits are timed or swapped.
- **Spirits (`tibet.txt`)**: Atomic Age, Mountain Warfare, Defense of the Kingdom, Guardians of Buddhism, Vinaya Laws and Commonwealth Observer were rebalanced, and invalid modifier tokens removed.
- **Events**: 74 undefined pictures remapped, ai_chance added, 10 new events (CCW.6, USA.6–.9, ENG.8/.9, BHU.7, RAJ.11), missing loc added.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 204 | 204 |
| Total days (cost x5) | 10,158 | 4,798 |
| Empty rewards | 6 | 0 |
| Empty focus descriptions | 203 | 0 |
| Flat money / influence calls | 11 / 0 (+1 influence stub) | 0 / 0 |
| Forks with AI weighting | 0/38 | 38/38 |
| Diplomacy focuses with a two-ended event | ~3 | 10 |
| Undefined event pictures | 74 | 0 |
| Permanent spirits at start | 6 | 6 (ledger proposal: 5) |
| Lint FAIL (owned files) | 99 | 0 (0 WARN) |

## Mandatory checks

1. Removed paths: no focus, event or idea removed. `Enable_Kashag_UI` has no reader anywhere. `TIB_High_Anglo_Indian_Influence` is still defined but no longer removed by an unreachable effect. `Increase_Domestic_Influence_10` is only in the placeholder file. No `policy_*_temp` or `add_money` remains in the tree. PASS.
2. Tags: every tag used (USA, ENG, RAJ, BHU, NEP, MUS, SKK, SAG, PRC, CHI, VIE, KOR, VTC, ELS, PAK and others) exists. ROC was removed. PASS.
3. No `has_building`. PASS.
4. `free_building_slots` is used only for state buildings (industrial_complex, power plants, office_park, arms_factory). PASS.
5. No `$PARAM$`. PASS.
6. The one `relative_position_id` (line 3324) points to Strengthen Ties with Nepal and Mustang, defined at line 3298. PASS.
7. No `for_each_scope_loop`. PASS.
8. Scopes: development progress runs in state scope. `add_to_sphere`, `give_guarantee` and `set_autonomy` run in the event country, using FROM for Tibet. The coalition loop runs in RAJ. PASS.
9. Transitions: TIB has no next tree, and the default load is unchanged. PASS.
10. No pulse logic added. PASS.

`check_generated_content.py`: crashes with `ModuleNotFoundError: No module named 'check_unset'` in `_tools/companies/build_companies.py`. This is outside these files and existed before.
`cwic_wip_content_enabled`: not used in these files.

## Hooks

See `ledger/TIB_1950s.md`. PRC_50s_Launch_The_Chamdo_Battle needs a bypass on `TIB_Seventeen_Point_Signed` or when Tibet is a PRC subject. Flags exposed: TIB_Seventeen_Point_Signed, TIB_US_Recognition, TIB_CIA_Support, TIB_Himalayan_Accords, TIB_Great_Himalayan_War.

## Cuts and merges

None. Pacing was fixed through costs only.

## Focuses needing art

Many focuses reuse generic icons (Western reform, Kashag, Himalayan diplomacy, Korea/Vietnam leaves, Namtso Lake Navy). No new icon keys were added.

## Unverifiable without the game

- Whether `set_autonomy` to `autonomy_China_Local_Government` from TIB_CCW.6 works while the war is ending in the same event (white peace runs first).
- How the UN queue looks for action 17 when CHI holds the seat.

## Suggestions

- Kuomintang Coup is still `available = { always = no }`. Its trigger needs a design decision.
- Accept the Demands (ROC path) should make Tibet a CHI subject through a CHI event.
- Give the Kashag influence variables and the *_Kashag_Disabled flags a reader, or drop them.
- Make Indian Advisors, RAF Advisors and Purchase American Blueprints two-ended.
- Consider a 1959 uprising / Chushi Gangdruk branch.
