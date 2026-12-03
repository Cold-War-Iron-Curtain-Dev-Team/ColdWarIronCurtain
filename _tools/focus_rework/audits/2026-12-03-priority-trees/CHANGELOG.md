# Focus tree audit fixes: plain-English changelog

This covers the 30 `fix(focus): <TREE> audit fixes` commits (`b0ed27e6b2`..`a955ba93d6`, development-branch). Their commit messages have been rewritten from audit IDs into these plain-English summaries (force-pushed 2026-12-03). The original audit-ID messages are kept in `ORIGINAL_COMMIT_MESSAGES.txt` next to this file.

**Review result:** we checked 100 random claims and 92 were correct. The remaining claims were then hand-checked. Four regressions were found and fixed (see *Follow-up fixes*).

## Common changes across all trees

- **No more free money or free factories:** cash rewards and project charges become capped budget or policy steps, development progress in named states, credit rating progress, or inflation and corruption relief.
- **Foreign deals ask first:** aid, treaties and loans are accept/decline events. Each checks the other country exists and, where relevant, is at peace. Loans are real debt through the credit system.
- **Permanent spirits are timed:** most focus spirits now last 365, 540 or 720 days, or replace earlier versions instead of stacking.
- **Policy changes** use the shared policy swap effects instead of adding or removing ideas directly.
- **Markers:** event-driven focuses complete from their events and get bypasses when the event can no longer happen. Tree swaps keep completed focuses.
- **Costs:** many narrative and milestone focuses cut to 3–5 points.
- **AI and UI:** historical AI weights on exclusive pairs, missing descriptions written, empty duplicate blocks removed, placeholder icons and overlaps fixed.

---

## ROC_50s — Republic of China on Taiwan (`a955ba93d6`)

- **Taiwan Strait crises:** both crises now start on their historical dates and territorial conditions. The first one has a 250-day fallback trigger; the second pauses domestic business for 125 days.
- **US aid is now a request:** surplus aircraft (100 fighters) and landing ships (30 convoys) are sent by the USA from its own stockpile, and only if it accepts. The free money and free planes are gone.
- **Evacuations are real population moves:** Dachen moves 40,000 people to Taichung or Taipei, and Cho Lon brings 10,000 civilians. Dachen is handed over only after a successful evacuation.
- **Economy:** cash, building slots and free factories are replaced with development progress in Taipei, Kaohsiung, Taichung or Hualien. Currency stabilisation lowers inflation by one step. The second four-year plan raises development spending.
- **Growing Tiger** now upgrades the existing light-industry spirit instead of stacking a new one.
- **Diplomacy:** South Vietnam and Japan now get accept/decline events (Saigon contact, Japanese electronics deal). Burma support goes through the existing Yunnan struggle meter.
- **Fixes:** the IJN fleet and American destroyer order of battle are restored (they were an orphaned tooltip), a broken "Service_Minus" preview is removed, and duplicate reward blocks are removed.
- **UI:** AI weights on all 10 exclusive pairs (historical AI goes US-aligned), 52 descriptions rewritten, overlapping focuses moved, and tooltips explaining requirements.

## VIE_Bao_Dai_50 — State of Vietnam (`63f9cb2c8f`)

- **Money removed throughout:** cash rewards are replaced with credit-rating progress, corruption reduction, capped spending steps (services, healthcare, welfare, education) and development in Saigon or the capital.
- **Foreign help is a request:** French, American and Japanese aid now asks the other country. Acceptance delivers goods or influence, and refusal is recorded. Both outcomes move the story forward.
- **Spirits:** the three standing spirits now upgrade into permanent successors (Post-Protectorate, Reconstruction Council, Labour Institutions) instead of being removed. Can Lao replaces the NRM spirit. Other Diem spirits last 365 days.
- **Geneva and elections:** removed a premature bypass on Geneva attendance. Refusing the reunification ballot now needs the delayed campaign to be open.
- **Korean War volunteers:** only accepting the Korean request sends them, and the AI's extra desire to send them ends when the war does.
- **Alternate history:** the AI strategy plan only runs in historical mode. The alternate plan lists Vinh, Toan and Quang in order.
- **UI:** AI weights on missing pairs, expanded descriptions, a Hinh follow-up tooltip, and layout overlaps cleared.

## GDR_Initial_Political — East Germany, 1949 (`8a643e7853`)

- **Founding:** the founding result (Ulbricht or Grotewohl) is now set by the event and can't be picked by hand. Bookmarks auto-bypass to the right leader.
- **1953 uprising:** only fires on the initial tree, with the July deadline removed. Three unrelated policy requirements removed.
- **Soviet reparations:** fixed the Soviet reply event's option keys. Accepting now removes the reparations spirit straight away. Refusing is recorded.
- **Oder–Neisse (Zgorzelec):** Poland now accepts or refuses. DDR cores are removed only on states Poland actually owns.
- **Economy:** Indian-economy calls that didn't belong here are replaced with steps on DDR's own economic axes. Universal building slots become 20 development in the capital or a core. Steel modernisation adds a resource bonus and development.
- **Spirits:** most permanent spirits (Young Pioneers, cult stages, military spirits) now last 365 days; Iron Curtain lasts 730. Each cult stage replaces the one before.
- **Policies:** religion, media and women's-rights changes now use the proper policy swaps. A duplicate judiciary step is removed.
- **Costs:** 11 congress, founding, election and negotiation nodes now cost 4.
- **UI:** 40 descriptions rewritten, and weights on all 13 exclusive pairs.

## ROC_50s_Civil_War — Chinese Civil War, KMT side (`77de7cdb3e`)

- **Retreat to Taiwan:** the handoff to the Taiwan tree now goes through a single event (`bss.221`). Both options set up the same Taiwan spirits and modifiers, and option B switches to Yan Xishan's tag if it exists.
- **Western aid is a request:** guns (1,000 rifles and 100 support equipment) and planes (50 fighters) come out of the USA's or UK's stockpile only if they accept. The arms-embargo appeal needs a living, non-hostile USA.
- **Operation Paper:** bypasses if the PRC is gone, and only damages sites the PRC owns and controls.
- **Economy:** cash and Taiwan construction removed. Military spending, inflation, corruption and Sichuan development effects replace them.
- **Warlord armies** become Centralized Command. Relocating to Taipei now checks that you own and control it, and evacuation only moves troops from areas you control.
- **Victory spirits:** banditry and education last 540 days. Organised crime becomes corruption instead of a spirit.
- **AI:** every pair is weighted. Historical AI retreats before a stalled offensive and holds Taiwan.

## USA_Nixon_1968 (`6db7b0b541`)

- **Costs:** the opening focus costs 3, environment, cancer and OSHA cost 8 each, and the other 17 cost 5. The whole tree is 112 points.
- **Acts work through Congress:** passing an act gives its effect. Political-power payouts on proposal are removed, and act spirits last 540 days.
- **Health:** the administration focus opens Public Health, which opens Cancer research. Cancer research raises healthcare spending instead of giving a research slot.
- **Crime Control** turns the existing organised-crime problem into crime control. Without the problem it's a 540-day spirit.
- **Taxes** lower the lower-middle income rate by one step instead of adding a 5-year tax spirit.
- **Urban and transit:** these focuses raise spending steps and stop costing money. Water Pollution gives development to Springfield or a US core.
- **UI:** descriptions for all 21 focuses.


## FRA_1960s — France (`3a41f542f6`)

- **Algiers putsch:** fixed the parent focus never completing. The coup event now completes it, then picks one lasting result (failure or generals' coup), and the two are now mutually exclusive. The coup only fires on the 1960s tree from April 1961, while Algeria is still French.
- **Algerian independence:** the referendum needs a controlled Algerian core and no Évian deal yet, and it moves the independence balance. The Évian focus now opens the settlement mission, and that mission alone handles peace, territory and insurgency cleanup. The PP grant, oil requirement and unrelated releases are removed.
- **Elections and the move to the 1970s tree:** the 1965, 1967 and 1969 election pulses only run on this tree and no longer double-fire. Moving to the 1970s tree keeps completed focuses and needs a real 1969 winner (or a peaceful catch-up after April 1974).
- **NATO:** leaving integrated command asks NATO through the existing event and keeps membership in sync. Rejoining asks the Council. Full departure uses the existing NATO-leave effect.
- **Economy:** industry, oil, dirigisme, Keynesian and Paris focuses give development progress in metropolitan France instead of free factories. TGV and infrastructure need France to own and control both ends. Shipyards are only built where there's a free slot.
- **Social:** minimum wage and welfare use capped spending steps, and one flag stops the welfare branches paying out twice. The Pleven Law moves minority rights one step.
- **Timed spirits:** Population Boom (730 days), consumer consumption (365), Arianespace (730), State Security Court and RTF (365).
- **UI:** 179 descriptions written, tooltips on 32 hidden conditions, and AI weights for the May 1968 responses (historical AI negotiates).

## VIN_1950s — North Vietnam (`bbc2e26013`)

- **Foreign aid asks first:** Soviet, Chinese, US and Yugoslav help only arrives if that country exists and is at peace. COMECON membership comes from the Soviet answer only.
- **Money removed:** five cash rewards and a 50-PP grant are gone. Construction is replaced with development in Hanoi or the capital, or one building where there's a free slot.
- **Railways:** the Hanoi–Lao Cai and Hanoi–Dong Dang lines are only built if you control every province on the route. Otherwise the capital gets 15 development.
- **Fortifications:** one level of border or coastal bunkers on a suitable controlled state, instead of on every state.
- **Southern recruitment:** NLF recruitment (10,000 men, 500 rifles) needs a live NLF–South Vietnam war.
- **Spirits:** paramilitarism and four focus spirits last 365 days. The peace settlement trades the war-economy spirits for reconstruction ones.
- **Policies:** religion, labour, women's, LGBT and media changes use the synchronised policy effects.
- **UI:** 14 more exclusive pairs weighted and 37 descriptions expanded.

## SOV_Brezhnevite — Soviet Union (`7c33c79f6b`)

- **Money removed everywhere:** about 70 cash charges now become capped steps in the matching budget (health, education, services, welfare, development, military). Foreign-aid payouts give development progress in the recipient's capital, but only if the recipient exists and is at peace.
- **Nomenklatura:** one shared effect advances the Nomenklatura spirit by exactly one tier per focus. Ten duplicate corruption recalculations are removed.
- **Security services:** the KGB and MVD routes give 365-day administration spirits. Andropov's succession clears them.
- **Policies:** media and women's-rights changes use the real policy swaps instead of hidden idea removals.
- **Afghanistan:** intervention is event-only. Civilian aid completes if you decline the war event.
- **1980 bookmark:** history flags are seeded so the Brezhnev roots and the Eighth to Tenth Five-Year Plans bypass correctly, and the Eleventh Plan opens after 1 January 1981.
- **Other:** 500 instant convoys removed. The alcohol tax lump sum becomes a 365-day tax spirit.
- **UI:** weights on all 23 pairs (historical AI 10:0 on the five main forks), 206 empty duplicate blocks removed, and descriptions everywhere.

## USA_Johnson_1964 (`84115fd767`)

- **Great Society** opener now costs 15 days and gives 25 PP (was 150 PP).
- **Education acts** raise education spending and attainment, then give a 540-day assistance spirit. Cash and research slots are removed.
- **Voting Rights** follows Great Society and funds 540 days of enforcement. The 1968 act supersedes the 1964 one. Fixed a sign error in the segregation penalty.
- **Cuban Adjustment** needs Cuba to exist (otherwise it bypasses). Housing gives development to cores 357 and 361.
- Congress programme spirits last 540 days.
- **UI:** descriptions for all 21 focuses.

## WGR_60s — West Germany (`07070ce6bc`)

- **Elections reworked:** the 1961, 1965 and 1969 elections now run through one ballot event (`WGRElection.60`) that sets the winner and ruling party. Historical AI picks CDU, CDU, SPD. The 1980 bookmark and old saves are repaired.
- **1965 recession:** the recession spirit is removed. The recovery focuses need stagflation and raise services spending.
- **Diplomacy is two-sided:** the Élysée Treaty, Moscow, Warsaw and Erfurt treaties, Berlin transit and Polish steel talks are now requests the other side can accept or refuse.
- **Aircraft:** the F-104 and F-4 come from US stock, and only if the USA consents. Otherwise you get a research bonus. Starfighter safety no longer blocks the Phantom.
- **Policies:** union, press and LGBT laws use the supported policy swaps. Godesberg and deregulation move the economy toward markets, and mining nationalisation moves it toward public ownership.
- **Development:** regional, Bavarian and housing support give 15 development to one eligible state.
- **GSG 9** follows the Bundeswehr and opens after Munich 1972.
- **Costs:** narrative and treaty focuses cost 4, budget focuses 6, major projects 10.
- **UI:** 65 missing descriptions added, 35 placeholder icons replaced, 91 empty blocks removed.


## PRC_60s — People's Republic of China (`2509292458`)

- **Cultural Revolution:** the charter now actually raises the revolution meter. The 12 protest states are only affected if China owns and controls them. Revolutionary Fervor lasts 360 days. The Code of Conduct and the two executions are mutually exclusive, and historical AI picks moderation.
- **Mao's return:** fixed the approval flag never being set. After May 1966 the campaign needs Mao to be recruited, ruling or approved.
- **Great Leap and famine:** the collapse event only fires during an active Leap or famine. Famine relief raises welfare and services and gives development, and the cash threshold is removed. Grain exports give development spending instead of four off-map factories. *(Post-audit fix: Import Wheat also eases the 1959 famine spirit again; see Follow-up fixes.)*
- **Sino-Indian War:** both governments now share one set of pending and final results, so negotiation, refusal and combat can't double up. India's border root is reachable again.
- **Foreign deals ask first:** North Korea and the Soviet Union get consent events (KPA development and Soviet arms from stock). The UN action targets the first eligible Algeria, Ghana or Somalia.
- **Chaos meters:** fixed several values with the wrong sign or never read. 78 empty duplicate blocks removed.
- **Costs:** 8 openers cost 4, 8 meetings or purges cost 5, both congresses cost 8. Total 1,700 → 1,240 days.
- **Tree swap:** the 1970 swap keeps completed focuses.

## USA_JFK_1960 (`06ddf32e10`)

- **Foreign aid stops sending money:** aid to Korea, Taiwan, Iran, Saudi Arabia, Oman, Cambodia, Laos, Thailand, South Africa, Portugal and Rhodesia keeps its equipment. Cash is replaced by a 180-day civilian-goods shipment, and every package checks the recipient exists and is at peace with the USA. Two offsite factories for Rhodesia are removed.
- **Domestic:** the opener costs 3 and gives 25 PP. Area Redevelopment gives development in Appalachia and the steel states instead of instant buildings. The minimum-wage focus sets the workers' law to level 4. Food Stamps raises welfare spending.
- **Congress:** Voting Rights has its own vote flags (it used to clash with Kennedy's Civil Rights bill). Programme spirits last 540 days, and only Civil Rights is permanent.
- **Apollo** costs 8 and gives one +2 space breakthrough.
- **Korea and Vietnam:** the DMZ milestone is bypassed by the Blue House raid result. Strikes only hit KPA-held states. Tonkin gets a bypass if its event window is missed.
- **UI:** 46 descriptions rewritten and weights on all 13 pairs.

## SOV_Beria_Malenkov — Soviet Union (`f579cca418`)

- **Money removed:** 29 project start fees, refinery grants and the 300bn and 500bn charges are replaced with capped development-budget steps and development progress in named Soviet states.
- **Foreign projects ask first:** Japan, the USA, North Korea, Burma, West Germany and East Germany now accept or refuse through events (`SOV_BERMAL.10`–`.15`). Each signed project develops the partner's capital once.
- **German question:** the unified Deutschemark asks West Germany and then East Germany, and both must agree before the currency decision opens.
- **Reparations:** "Transform Reparations into FDI" settles Romanian and Hungarian reparations and freezes East Germany's through the shared reparations system. *(Post-audit fix: it also removes the old reparations spirits again; see Follow-up fixes.)*
- **Indochina neutrality** adds de-escalation points and bypasses once the war is over. Postwar aid gives development to the Vietnamese, Cambodian and Laotian capitals.
- **Zhukov:** `SOV_BERMAL.20` offers army experience or removing him.
- **Champion tiers** last 730 days and replace each other.
- **UI:** 134 descriptions written.

## FRA_1950s — France (`4dfd6de514`)

- **Fifth Republic and the 1960s tree:** the referendum event (`ALG_Comp.7`) proclaims the Fifth Republic. A monthly check after 1 January 1960 then removes War Exhaustion and loads the 1960s tree, keeping completed focuses. Education Reform no longer loads it directly. *(Post-audit fix: a France that refused de Gaulle can still move on via Education Reform; see Follow-up fixes.)*
- **Money removed everywhere:** cash is replaced with policing, tax, welfare, services and army budget steps, development progress (Lorraine, Lacq, Tigné, Donzère and other metropolitan states) and inflation cuts (Pinay–Rueff).
- **Colonies:** African development programmes develop one subject capital. Tunisia is only released if it's still a French subject. Cameroon's decolonisation only applies to a surviving subject. Algerian counterparts get at most 500 rifles each.
- **Foreign deals ask first:** the US loan ($5bn over 10 years at 2%) and Malayan reconstruction aid can be accepted or refused.
- **Europe:** all four ECSC, EDC, EPC and EEC ballots start when the focus completes and can't overlap. The Treaty of Rome needs a formed ECSC. The Saar settlement needs confirmed Saar ownership.
- **Suez** needs an active crisis and a living Egypt. The ceasefire only makes peace if France is at war with Egypt.
- **Indochina:** accepting Diem and backing the anti-Diem coup are mutually exclusive.
- **Fixes:** the finance focus no longer fires the Tunisia bombing event when selected. NATO ratification bypasses if France is already a member.
- **UI:** 121 descriptions filled and 151 empty duplicate blocks removed.

## WGR_Adenauer_49 — West Germany, 1949 (`af107ff14a`)

- **1953 election:** a daily fallback opens the ballot from 7 September 1953 if the preparation focus hasn't. Coalition concession focuses bypass when talks were skipped.
- **Europe:** the Schuman debate needs a formed ECSC and a living France. The EDC treaty bypasses if the French parliament rejects it.
- **London Debt Agreement:** only the UK's answer completes it. It then forgives half the debt owed to each surviving creditor (USA, UK, Netherlands, Switzerland) and gives credit progress.
- **Money removed:** IMF, Bundesbahn, insurance and compensation focuses give credit progress, services and welfare steps and corruption cuts. Currency conversion lowers inflation.
- **Israel reparations** need a living Israel. The Stalin Note needs a living, peaceful Soviet Union.
- **Spirits:** Disorganized Navy now expires after 730 days and Anti-Nazi Sentiment after 365.
- **Costs:** 12 milestones cost 4.


## KOR_60s — South Korea (`ec19a383f4`)

- **Elections:** the three random election entries are gone. A monthly check runs the 1963, 1967 and 1971 elections in order, and each result completes its focus and records the winner. Added Yun Posun outcomes. Historical AI picks Park.
- **April Revolution and May 16 coup:** the monthly check starts both event chains. Park only becomes a recruited leader on the historical route.
- **1980 bookmark:** loads this tree with the historical elections pre-completed.
- **Vietnam:** sending advisers needs South Vietnam's consent. Staying out costs a little US opinion. US aid is a request.
- **DMZ and Blue House raid:** these are now markers driven by the incident events.
- **Economy:** construction is replaced with development progress, electronics capacity, welfare and market steps. Chaebols replace corporations. German consent gives the corporations precursor.
- **UI:** 87 Korean and 20 shared descriptions written, layout overlaps fixed.

## PRC_National_Focus — People's Republic of China, 1949 (`881020e57e`)

- **1960 tree swap:** moved to a monthly check gated by the civil-war result, keeping completed focuses.
- **Sino-Soviet alignment:** Washington is now an option. The friendship treaty is a Soviet request, and acceptance joins the Soviet sphere and moves the balance of power by 0.15. The 20th Congress and 1956 crisis focuses open on their historical dates while the USSR exists.
- **Great Leap Forward:** famine relief and escalation use the shared famine effects. Overreach is reduced with a visible tooltip.
- **Tibet, Xinjiang, Korea:** Tibet gets a consent event. Xinjiang needs a neighbouring, peaceful Sinkiang. The Korean War entry asks North Korea for access.
- **Money removed:** 4 cash wrappers and 13 project charges are replaced with development progress, inflation and corruption relief, welfare and education steps. The research slot is replaced by a development-policy step.
- **Policies:** the media law uses the common swap. Party and intellectual spirits last 540 days.
- **UI:** 108 descriptions revised, 151 written, and 39 requirement tooltips.

## USA_Eisenhower_1952 (`52148cee30`)

- **Opener:** 15 days and 25 PP. Congress decides bills.
- **Balance the Budget:** now cuts public services during a fiscal crisis instead of granting a 900-day spirit, and bypasses otherwise.
- **Brown v. Board** opens after May 1954 and reduces the segregation penalty.
- **Acts:** lump sums become a services step per bill, and programme spirits last 540 days. The firearms and Social Security laws replace older versions.
- **Order:** Refugee Relief, Interstate and space planning are re-chained after the administration focus.
- **UI:** 12 pairs weighted to the historical plan.

## INDIA_50s — India (`555f9bccb2`)

- **Elections:** a monthly check opens the 1951 and 1957 ballots and records the winner. Overdue saves recover, and the 1960 tree keeps completed focuses.
- **Foreign loans are real debt:** Soviet and American offers create a 1bn, 15-year loan at 3% through the standard debt system. Both can be declined.
- **Integration:** Tripura may decline. Kashmir annexation needs India to have a subject there. The islands need British consent. Nagar Haveli is separate from Pondicherry.
- **Economy:** factory grants and research slots are replaced with development in Delhi and other owned states, plus capped education. The five-year plans raise development spending.
- **Policies:** religion, women's and labour laws use the current policy system.
- **Costs:** trunk focuses cost 3–5. Extreme AI weights are replaced by a historical strategy plan.
- **UI:** 170 descriptions written and 158 empty blocks removed.

## YUG_50sR — Yugoslavia (`3fea839f9d`)

- **Balkan Pact:** Ankara (after Feb 1953) and Bled (after Aug 1954) now ask Greece and Turkey separately. Two Bled ratifications create mutual guarantees and the pact flag.
- **Tito–Stalin split:** Soviet reconciliation is a request. Acceptance lifts the embargoes, and Belgrade reads the result. The External Security milestone is event-only and bypasses on Stalin's death.
- **Loans:** the USA and USSR can each offer a 1bn, 15-year loan (3% and 2%). Rescheduling prewar debt gives credit progress.
- **Five-year plans:** the 588-day plan mission is visible. Plan openers raise development spending, and annual projects develop states 107, 109 and 1495.
- **Many empty focuses got real effects:** stability, corruption cuts, credit, internal defence, ethnic opinion, media and worker policy steps, public ownership and market steps.
- **Spirits:** ORA, collectivisation, Goli Otok and Energoprojekt now expire. Martial law lasts 180 days.
- **1960 tree swap:** checks the current tree and ideology and keeps completed focuses.
- **UI:** 210 descriptions and 33 requirement tooltips.


## SOV_Kaganovich — Soviet Union (`85bbc5ad09`)

- **Stalin's death** is announced when the focus completes. The −5 stability penalty only applies on the Fragile Kaganovich Rule route.
- **Recreate the Komintern:** now fires its news event correctly (it was being fired as a country event) and sets a Komintern flag. It no longer renames the faction "Komintern". *(Note: nothing reads the new flag yet.)*
- **Money removed:** project charges become education, policing and development spending steps. Cash grants become inflation and tax changes. Five rewards cut domestic debt payments by 10%.
- **Food and factory targets** compare against Soviet output at 2× and 2.2×, and hitting the target exactly counts as success.
- **Irrigation** uses the Soviet irrigation effect in states 196 and 137.
- **Costs:** the COMECON audit, Komintern, the 21st and 23rd Congresses and the Fifth Plan review cost 5.
- **UI:** 54 descriptions written.

## KOR_Syngman_Rhee_1948 — South Korea (`6bbd994b7b`)

- **1952 election** loads the next tree and keeps completed focuses.
- **Korean War and Jeju:** retreating to Jeju needs war, the loss of both mainland positions and control of Jeju. The Jeju fall and survival routes resolve on actual control.
- **Spirits:** five political spirits last 365 days (the crackdown replaces Bodo League). The student corps lasts 365 days. Occupation becomes Post-Occupation Institutions.
- **US relations are requests:** the post-armistice treaty, recovery aid and factory grants are now US replies, giving development or healthcare on acceptance.
- **Assembly:** the administration and amendment focuses give Assembly votes. The new Korea Development Bank Act gives credit rating progress.
- **Economy:** Jeju industry and other construction become development progress.
- **UI:** 121 descriptions written and a layout overlap fixed.

## USA_Truman_1948 (`9d6ee5df6f`)

- **Opener:** 15 days and 25 PP, with the free NATO grant removed.
- **Korean War:** the marker is automatic only during a real KOR–KPA war. The UN resolution and invitee notices fire on passage.
- **Event markers:** Hungary, East Turkestan and Egypt (Free Officers) markers now complete or bypass from their event results.
- **Foreign aid stops sending money:** 14 foreign cash grants become a civilian shipment plus US-made equipment, each checking the recipient exists and is at peace. Economic loans to four partners are 1bn, 10-year, 2% loans they can refuse.
- **Domestic:** bills become capped policy and spending steps. Four plants become development progress. Proposal PP is removed. Programme spirits last 540 days.
- **Order:** tax relief, Mutual Security and the capstone are re-chained.
- **UI:** 150 descriptions rewritten and 41 written.

## Japan_historical_focus_tree — Japan (`15f8f7fc0e`)

- **Peace treaty and UN:** the Overall Peace news completes its own marker. UN admission goes through UN action 17, and Japan's "unrecognised state" status is removed only after admission.
- **Okinawa:** the USA must consent, and Okinawa transfers once after an ownership recheck. Sato-era negotiation positions (bases, nuclear transit, compensation) are now recorded choices that the US negotiation reads.
- **Foreign deals ask first:** US economic aid, PRC LT Trade, Korean normalisation, Vietnamese investment and Indonesian reparations are accept/decline events.
- **Economy:** cash is replaced with development (Tokyo, Kansai, rural states), capped budget steps, tax-bracket changes, a 1bn domestic bond through the credit system, and inflation easing.
- **Occupation spirits:** starting Shame of Defeat is merged into occupation strain, later Shame is timed, and GHQ Influence is replaced by one Post-Occupation spirit.
- **Content:** rewards added to 55 empty focuses. The Hatoyama party merger opens on 15 November 1955.
- **UI:** 205 descriptions written, placeholder icons replaced, and 30 focuses weighted for historical AI.

## SOV_Khruschev — Soviet Union (`52c03a3b61`)

- **Seven-Year Plan review:** fixed the thresholds (equal now counts as meeting them) and clears stale tier flags. The 1964 succession no longer needs metro, fertiliser, gas or pensions.
- **Succession:** the explicit game rules guarantee the chosen leader at any plan tier. Historical Default gives Brezhnev the deciding AI weight.
- **Anti-Party Group:** the coup and retained-leadership outcomes are event-driven markers.
- **New effects on placeholders:** Mineral Survey (180-day trade spirit), Flying Submarine (365-day trial spirit), aircraft production (air spending or a research bonus), minimum wage (730-day wage spirit), and pensions (welfare).
- **Regional choices** add water infrastructure or +15 development, with a defer option.
- **Cominform** dissolution sets a flag instead of renaming the faction.
- **Costs:** eight narrative focuses go from 40 to 25 days.


## KPA_50s_Political — North Korea (`a46829fe27`)

- **Succession:** opens on Stalin's death, the USSR being gone, or a different ruling leader after 5 March 1953.
- **Korean War milestones:** Seoul capture is tied to controlling state 750. Holding Seoul costs stability and adds resistance and compliance. Operation Storm, the tactical retreat, the exile contingency and the armistice are now real wartime markers with bypasses for peace or a missing South Korea.
- **Patrons ask first:** Soviet or Chinese sponsorship, PRC command and consumer-goods aid are requests to one patron, rewarded once.
- **August faction incident:** Kim and the coalition outcomes are mutually exclusive. The coalition installs Kim Tu-bong, removes the personality cult for Collective Leadership, and reopens Soviet diplomacy. Historical AI picks Kim.
- **Spirits:** three starting spirits last 730 days. Party-strength variable names fixed.
- **Literacy:** education focuses add literacy through the current education system. *(Post-audit fix: they also remove the old illiteracy penalty again; see Follow-up fixes.)*
- **Economy:** Chollima and reconstruction raise development spending or add 15 development in Pyongyang or a home core.
- **POWs:** reeducation and repatriation are exclusive. Historical AI repatriates.
- **1960 tree** keeps completed focuses.
- **UI:** 18 duplicate arrival events removed, religion uses the policy effect, 50 descriptions written.

## Indonesia_50s (`b935df5e64`)

- **Netherlands–Indonesia Union:** asks the Netherlands. The Dutch reply decides the union, sphere and concessions, and a timed pending flag stops it stalling.
- **Debt:** 1bn Dutch debt at 3% over 15 years, or domestic bonds. No cash payout.
- **Sovereignty and Hatta:** keeps completed focuses and federal status. Transfers and subjects check ownership and consent. A late Susanto event can't replace the Hatta cabinet.
- **West Papua** claims need a peaceful Dutch or Papuan owner.
- **Spirits:** Roem–Van Roijen expires after 365 days or at sovereignty. Generic stability and war-support grants removed.
- **Costs:** negotiations 5, sovereignty 8, restoration 3.

## Cuba_50s (`d89cbb9360`)

- **Election and revolution:** one election sets the route. Historical default is revolution. The revolution result applies once and loads the next tree, keeping completed focuses. Alternate capstones also load it.
- **Post-coup election** costs 3 and opens after 3 November 1958. Agüero takes office as a neutral government first.
- **USA asks first:** amnesty mediation (−15 insurgency if accepted), intervention and arms purchases need a living, peaceful USA.
- **Money removed:** hotel, casino and Riviera cash become corruption and Havana development. Sugar districts develop individually.
- **Policies:** worker, media and corporate-tax changes use the policy effects. Paramilitarism, revolution and early liberties last 365 days. Investments, public works and advisers last 730.
- **Costs:** six narrative focuses cost 4.
- **UI:** all 79 missing descriptions written.

## SOV_Stalin — Soviet Union (`a78495bc8d`)

- **Prerequisites:** removed procurement, military and service gates that didn't belong. Political prerequisites redrawn for the Pavlovian Session, Leningrad, Khabarovsk, the Death Penalty, the Committee and the Mingrelian affair.
- **Events:** seven events fired with the wrong command are fixed. Turkey and Israel outcomes are guarded.
- **World Peace Council:** no longer completed from history or automatically. COMECON stays seeded.
- **Sixth Plan** is playable and raises development spending.
- **Money removed:** one-time credits and charges removed, with their spirit changes kept.
- **Succession:** a tooltip names the three successor trees. A duplicate 2,672-day timer is removed. The Khrushchev review still runs.
- **Costs:** seven narrative focuses cost 5 (215 days saved).
- **UI:** AI weights on all seven pairs, 79 descriptions written and 24 expanded.

## EGY_50s — Egypt (`b0ed27e6b2`)

- **Revolution:** the RCC choices keep the 80/10/10 historical AI split. Election branches set their own flags. Opening historical order and a Nasser-only plan added, with old-save recovery.
- **Suez:** nationalisation opens after July 1956 while Britain still owns the canal. Only British-owned canal states transfer, and events fire only after a successful transfer.
- **UAR** follows the National Union, checks Syria, and records acceptance or refusal.
- **Sudan:** request and outcome are separate. Refusal is recorded. Partition and annexation need an existing British subject.
- **Alignment:** consent event, Soviet aid fallback, and an independent Arab Socialism payoff.
- **Money and buildings removed:** off-map or global buildings become 10–20 development in Cairo or the capital, state 801, or Sinai oil (552). Aswan raises development spending (cap 4). A real steel factory is built where there's space.
- **Policies:** healthcare, police, media, worker and women's-rights changes use capped steps and policy swaps. Corruption uses CWIC corruption.
- **Israel:** the war goal and event are guarded. The Syrian adviser spirit becomes 10 army XP.
- **UI:** 136 empty duplicate blocks removed and 75 descriptions written or rewritten.


---

## Follow-up fixes (post-audit cleanup)

The audit left four regressions where an old code path was removed without a replacement:

- **North Korea illiteracy:** the KPA education focuses (Han Sorya, Russian-language education) no longer removed the starting `asian_illiteracy_3` spirit, so KPA was stuck with −25% research. A new effect, `lighten_asian_illiteracy`, steps it down one tier per focus.
- **PRC 1959 famine:** Import Wheat only recognised the new famine system. China could be stuck with `famine5` from `prc.125`. It now also accepts and eases the legacy famine spirits.
- **Beria: Transform Reparations into FDI:** the focus no longer removed Hungary's `soviet_reparations` spirits or East Germany's `war_reparations`. Both removals are restored, with guards.
- **France 1950s → 1960s:** the 1960s tree only loaded after the Fifth Republic was proclaimed. A France that refused de Gaulle was stranded. Education Reform without de Gaulle also triggers the move again.

## Known minor issues (not fixed)

- **Kaganovich, Recreate the Komintern:** no longer renames the faction, and nothing reads its new `SOV_Komintern_Reestablished` flag.
- **Changes the commit messages don't mention:** Great Society PP cut from 150 to 25, prerequisite changes in the Stalin Leningrad purge and Egypt healthcare, and the Khrushchev anti-party marker.
