# Space Race Redesign

Status: steps 1-6 built 2026-12-01, not yet tested in game. Step 7 (models, animation) still to do.

Where things live:
- Projects and their historical events: `_tools/space_projects/space_projects.toml` -> run `python _tools/space_projects/build_space_projects.py`
- Firsts, decision tiers, goals: `common/scripted_effects/CWIC_space_race_effects.txt`
- Launch decisions, focus goals, Apollo-Soyuz proposal: `common/decisions/space_race_decisions.txt`
- Spirits / temporary bonuses: `common/ideas/CWIC_space_race_ideas.txt`, `common/dynamic_modifiers/CWIC_space_race_modifiers.txt`
- Generic complications (the 396 old events): `common/special_projects/prototype_rewards/cwic_space_complication_rewards.txt`
- Joint programme events: `events/CWIC_space_joint_events.txt`
- Super events: rows 189-214 in `_tools/super_events/super_events.csv` (placeholder pictures)

## Why
The current system feels cheap:
- Rockets are idea slots, which forces them into a "political" category and gives no interesting choices.
- A launch is a 150 PP decision followed by three dice rolls. Success gives `add_stability = 0.5` (+50%, a bug) and failure gives +10,000 manpower.
- The mission money cost is checked but never paid.
- The 397 complication events in `events/CWIC_Space.txt` are never fired, and their risk effects are commented out.
- The "world's first" news fires after phase 2, before the mission has succeeded. Completed missions are never recorded.
- Nothing ties it to the Cold War.

## Principles
- Few clicks, no busywork.
- USA and USSR only.
- No ideology drift for anyone (balance).

## Missions are special projects
- Each milestone (satellite, man in space, man in orbit, spacewalk, lunar probe, Moon landing, Venus/Mars probes, station, shuttle, outer planets...) is a special project in the space facility.
- **Missions only** (decided 2026-12-01): no separate rocket or stage projects. A mission needs techs and the previous mission. Each side sees its own programme name (Explorer / Sputnik, Mercury / Vostok, Apollo / N1-L3...). Rocket events (Vanguard, Saturn V, N1) sit on the mission that rocket flew.
- The old complication events become prototype-reward events: delay, spend money or accept risk.
- Finishing the project is the launch.

## Tech requirements
Projects only become available once specific techs are researched (exact techs to be chosen per project):
- **All projects** need techs from the `rocketry` / `rocketry_missile` and `electronics` / `computing_tech` / `transistor_tech` categories, getting more advanced with each tier.
- **Crewed projects** also need life-support techs: `agriculture` (food and closed-cycle systems), `energy` (power), `synth_resources` (materials, suits), plus medicine or industry techs where they fit.
- **Late projects** (station, shuttle, deep space) need higher tiers of all of the above, plus `nuclear` for outer-planet probes (RTG power).

## Historical project events
Each project's events are the real dilemmas of that programme, not generic "fuel leak" filler. Options trade time, money and risk. Ignoring a known problem raises the chance of failure. Generic events from `events/CWIC_Space.txt` fill the gaps.

**USA**
- Vanguard or Redstone: let the Navy's civilian rocket fly first, or von Braun's Army team (Vanguard TV3 explodes on the pad: "Kaputnik")
- NASA: a civilian agency, or space kept under the military
- Mercury astronaut selection: military test pilots only?
- Mercury-Redstone 1, the "four-inch flight"
- Liberty Bell 7: the hatch blows and the capsule sinks; blame Grissom or the hardware?
- Friendship 7: heat shield warning light during Glenn's re-entry
- Gemini 8: stuck thruster, abort the mission
- Apollo 1 fire: pure-oxygen cabin, ground the programme to redesign?
- Saturn V: all-up testing or stage-by-stage
- Apollo 8: send the first crewed Saturn V around the Moon?
- Apollo 13: "Houston, we've had a problem"
- Challenger: O-ring warnings in cold weather; launch anyway?

**USSR**
- Laika: a flight with no return
- Korolev vs Glushko: the engine feud
- Nedelin catastrophe (R-16): rushing a launch for a political deadline
- Vostok 1: Gagarin ejects and lands outside the capsule; hide it from the FAI?
- Voskhod 1: three men, no spacesuits, to beat Gemini
- Voskhod 2: Leonov's suit balloons during the spacewalk
- Korolev's death: who takes over (Mishin, Chelomei, Glushko)?
- Soyuz 1: Komarov flies a spacecraft with known defects for an anniversary
- N1 design: 30 NK-15 engines and the KORD control system, or Glushko's hypergolic design; test-fire the first stage or not
- N1 failures: keep going or cancel the Moon programme
- Luna 15: try to steal Apollo 11's thunder
- Soyuz 11: crew lost on re-entry; spacesuits during re-entry from now on?
- Buran: copy the Shuttle or design our own?

## "First" bonuses (one time, first of USA/USSR only)
Each one also fires a super event with a USA and a USSR version (`_tools/super_events/super_events.csv`; placeholder pictures until the art is done).

| Milestone | First bonus |
|---|---|
| Artificial satellite | Rocketry + ICBM research bonus. The rival gets "Sputnik Shock" for 6 months (stability down, research up) |
| Communications satellite | Electronics / computing research bonus |
| Reconnaissance satellite | Permanent small intel bonus against the rival |
| Man in space | Political power + national hero |
| Man in orbit | Better opinion from non-aligned countries |
| Spacewalk / multi-crew | Research bonus to the next crewed project |
| Lunar probe | Materials / computing research bonus |
| Moon landing | Permanent national spirit (stability, PP). The rival takes a temporary stability / war support hit |
| Venus / Mars probe | One-off research burst |
| Space station | Permanently extends the satellite and crewed decision bonuses |
| Space shuttle | Permanently cheaper repeatable launches |
| Outer planets / telescope | PP + research |

## Repeatable decisions (money, temporary bonus, cooldown)
| Decision | Unlocked by | Bonus | Upgraded by |
|---|---|---|---|
| Satellite launch | First satellite | Intel, encryption/decryption, lower air/naval weather penalty | Better satellite projects |
| Crewed mission | Man in orbit | PP, stability | Spacewalk, lunar, station (stronger); shuttle (cheaper) |
| Science probe | First probe | Research speed | Mars, Venus, outer planets |

## Focus tree hooks
Three reusable scripted effects:
1. **Timed mission**: a focus starts a vanilla mission with a timer ("Reach the Moon before 1970"). Finish the project in time for a bonus; let the timer run out for a failure penalty.
2. **Push programme**: add progress to a mission project or give space breakthrough points.
3. **Unlock project**: a focus enables a specific project (e.g. N1 after a Soviet Moon focus, Shuttle after a US focus).

Placeholders to fill:
- `SOV_accelerate_the_space_race` (Khrushchev), empty reward
- `SOV_prepare_a_soviet_moon_landing` (Ustinov), "WIP"
- Kaganovich
- about 20 US trees

## Joint projects
- **Allies help a superpower** (Interkosmos / Western partners such as Ariel, Alouette, San Marco, ESA). A faction member gets one event to join a programme and pays money. The superpower's project gains progress; the ally gets a research bonus, opinion and a guest cosmonaut/astronaut. AI allies decide automatically.
- **Apollo–Soyuz (détente)**: only available at low tension with decent relations. Starting it asks the rival to accept. Completion rewards both and lowers world tension. War or refusal cancels it.

## Map visuals (later, assets)
Built 2026-12-01 (untested in game): `_tools/space_facility/` makes 3 models - generic `building_space_facility`, Cape Canaveral LC-39 (NASA public-domain Mobile Launcher + Saturn V) and Baikonur Gagarin's Start (R-7), placed in `map/ambient_object.txt`. Launch animation and orbiting Sputnik: shelved by the user (2026-12-01).
- Static 3D launch pads at Cape Canaveral and Baikonur.
- A launch animation plays at the pad when a "first" milestone completes.
- A Sputnik model in orbit high above the map, beeping for a few minutes and then removed.

## Removed
- Space idea slots: `common/ideas/engine_list_space_project_unlocks.txt`
- Launch decision and its 3 phases: `common/decisions/space_race_decisions.txt`
- `Space_Phase_Prompt` (`common/scripted_guis/CWIC_Space.txt`)
- Dead `research_space_tech_*` / `calculate_ln` code in `common/scripted_effects/space_race_scripted_effects.txt`

## Build order
1. Mission projects + complication events
2. First bonuses + repeatable decisions
3. Super events (text, USA/USSR versions, placeholder pictures)
4. Focus hooks + fill the placeholders
5. Joint projects
6. Remove the old system
7. Pads, launch animation, Sputnik
