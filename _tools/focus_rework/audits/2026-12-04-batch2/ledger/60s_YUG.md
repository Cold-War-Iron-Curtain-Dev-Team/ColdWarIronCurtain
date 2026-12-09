# Ledger: 60s_YUG

## Shared-file edits (optional, none required for the tree to work)

### 1. `common/ai_focuses/YUG.txt` (unreferenced list; align with history)
- old text: `		YUG_60s_Centralize_Yugoslav_State_Television`
- new text: `		YUG_60s_Allow_Greater_Press_Freedom`
- old text: `		YUG_60s_Support_the_Invasion`
- new text: `		YUG_60s_Denounce_Soviet_Imperialism_in_Eastern_Europe`
- reason: the tree's `ai_will_do` now follows history (press liberalisation after 1966; Tito condemned the 1968 invasion). Nothing reads this list today, so this only keeps it consistent.

### 2. `localisation/english/YUG_events_l_english.yml:202`
- old text: ` YUG.58.c2:0 "FUCK ITALY, DO IT IN THE ADRIATIC!!!"`
- new text: ` YUG.58.c2:0 "Over the Adriatic Sea."`
- reason: the event now uses `YUG_60s_ev.58.c`; the old key is unused but still ships profanity.

### Not ledgered (suggestions, need a design decision)
- `common/scripted_effects/CWIC_focus_tree_transitions.txt:111` requires `has_government = trotskyism`; a non-Titoist Yugoslavia stays on `YUG_50sR` for the rest of the game.
- `common/scripted_effects/IC_scripted_effects.txt:8749-8754` adds the PDG idea `Economic_Recession5` to YUG in Oct 1959. The 60s tree now removes it in The Third Five-Year Plan; a YUG that never reaches the 60s tree keeps it.
- `common/national_focus/YUG_70s.txt:474` uses `DDR_idea_first_five_year_plan` (YUG_70s family, not loaded outside debug).

## Hooks created

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `YUG.300` (+ replies `YUG.301`/`YUG.302`) | YUG_60s aid focuses | any recipient | Yugoslav development aid offer; accept gives the recipient's capital +10 development progress |
| `YUG.303` (+ `YUG.304`/`YUG.305`) | Norway / Poland / Soviet nuclear focuses | NOR, POL, SOV | Nuclear cooperation proposal |
| `YUG_60s_nuclear_partner` (YUG) | YUG.304 | YUG_60s_Heavy_Water_Agreement | Partner accepted; doubles the heavy-water bonus |
| `YUG.306` (+ `YUG.307`/`YUG.308`) | YUG_60s_Join_The_Warsaw_Pact | SOV | Warsaw Pact accession request |
| `YUG_60s_in_warsaw_pact` (YUG) | YUG.306 accept | none yet (for SOV/WTO trees) | Yugoslavia joined the Warsaw Pact |
| `YUG_60s_warsaw_pact_refused` (YUG) | YUG.308 | none yet | Moscow refused |
| `YUG.309` (+ `YUG.310`/`YUG.311`) | YUG_60s_The_Non-Aligned_Movement | EGY, RAJ, INO, GHA | Belgrade Conference invitation; accept sets `non_aligned_movement_member` + idea |
| `YUG.312` (+ `YUG.313`/`YUG.314`) | YUG_60s_A_Deal_With_the_Devil | USA | Credit request; accept = USA loan + Extensive_American_Economic_Aid |
| `YUG_60s_us_credit_accepted` / `YUG_60s_us_credit_refused` (YUG) | YUG.312 / YUG.314 | none yet (USA FP trees could read) | Outcome of the US credit request |
| `CWIC_volunteers_to_VIN` (YUG) | YUG_60s_Send_Advisors_to_Vietnam | common/ai_strategy/Volunteer.txt | AI volunteer intent for North Vietnam |

Hooks wanted: USA 1960s foreign-policy tree could fire YUG.312-style credit on its side; SOV 1960s tree could read `YUG_60s_in_warsaw_pact`.
