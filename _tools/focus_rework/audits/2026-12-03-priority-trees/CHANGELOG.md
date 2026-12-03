# Focus tree audit fixes: plain-English changelog

This covers the 30 `fix(focus): <TREE> audit fixes` commits (`48e1c16be4`..`dd2485d201`, development-branch). Their commit messages have been rewritten from audit IDs into these plain-English summaries (force-pushed 2026-12-03). The original audit-ID messages are kept in `ORIGINAL_COMMIT_MESSAGES.txt` next to this file.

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

## ROC_50s — Republic of China on Taiwan (`dd2485d201`)

Reworks the 1950s Taiwan tree so the Strait crises actually fire, foreign help arrives only when the other country agrees, and flat cash and free factories become development progress in named Taiwanese states. It also times most spirits, adds AI weights to every exclusive choice, and rewrites descriptions and requirement tooltips.

### Taiwan Strait crises
- The Taiwan Strait Crisis: can now be taken after 2 September 1954 if we hold Fujian-Jincheng (Kinmen) and the PRC holds East Hunan or Guangdong. Before, it was locked and never fired. It pauses domestic focuses for up to 250 days and is bypassed if the PRC is gone or we lose Kinmen.
- The Taiwan Strait Crisis: no longer queues the day-145 crisis event itself. That event now follows the US convoy delivery instead.
- Second Taiwan Strait Crisis: can now be taken after 1 August 1958 under the same territorial conditions. It pauses domestic focuses for 125 days and only fires its events if those conditions still hold.
- Fortify Kinmen and Matsu: the two coastal bunkers are only built if we control Fujian-Jincheng, and the focus is bypassed if we do not.
- Request American Assistance: now sends the USA event Strait_Crisis.3 asking for 30 convoys from its own stockpile. Before, it gave 100 convoys plus 10 army and 10 navy experience for free.
- Request American Assistance: if the USA accepts, the convoys are sent and the original Taiwanese and Chinese reaction events and arrival notices follow. A refusal is recorded, and the focus is bypassed if the USA is gone, at war with us, or has already answered.
- Operation Pullback: needs Zhejiang-Dachen owned and controlled, a living PRC, and Taichung or Taipei in our hands. It moves 40,000 people from Dachen to Taichung, or Taipei if Taichung is lost, and only then hands Dachen to the PRC. It is bypassed if these conditions fail.
- Refuse Evacuation of the Dachen Islands: now needs a living PRC and our control of Dachen, and is bypassed otherwise.

### American aid
- Surplus American Aircraft: now sends the USA event KMT_Taiwan50s.56 asking for 100 fighters from its stockpile. Before, it cost 10 money and gave 400 free US fighters.
- Surplus American Aircraft: the USA only sends the planes if it accepts and has them in stock. Either answer is recorded, and the focus is bypassed if the USA is gone, at war with us, or has already answered.
- American Arms: replaces 5 building slots and 5 instant arms factories in Hualien with 10 development progress in Hualien, or a random core state if Hualien is lost. The infantry weapons research bonus drops from 2 uses to 1.
- American Arms: the 1,000 US rifles now arrive only if the USA is at peace with us and defends Taiwan. The focus is bypassed if the USA is gone or at war with us.
- Commissioning of Former IJN Destroyers: now loads the former Japanese destroyer fleet (Man the Guns or legacy version). Before, it only showed a tooltip for a decision that did not exist.
- American Landing Ship Procurement (was Purchase American Destroyers): now unlocks the existing decision to buy 200 American-built convoys. The American destroyer fleet stays switched off.

### Regional diplomacy
- Offically Establish Relations with South Vietnam: now sends South Vietnam the event KMT_Taiwan50s.37, which it can accept or decline. Before, it simply gave South Vietnam 50 political power and required Vietnam to have finished its Vinh Resign focus.
- Offically Establish Relations with South Vietnam: the request stays open for 45 days. The focus is bypassed if South Vietnam is gone, at war with us, or has already answered.
- Allign Closer to Saigon: now requires South Vietnam to have accepted contact, and only then gives both sides a small opinion boost. It no longer sends a second contact request.
- Denounce Diem's Sinophobic Laws: can be taken once Saigon has answered or the 45-day request has run out. The opinion penalties only apply if South Vietnam exists and is at peace with us.
- State Visit from Saigon: now shows the visit as a news event and no longer sends another contact request.
- Evacuate Assets from Cho-Lon: replaces 30,000 manpower and 2 money with 10,000 civilian arrivals in Taipei, or Taichung if Taipei is lost. It is bypassed if South Vietnam is gone or we hold neither city.
- Continue to Support Operations in Burma: now also needs Burma to exist. Yunnan anti-communist forces keep their 400 support equipment and now gain 5 strength and lose 2 friendship with Burma on the existing Yunnan struggle meter.
- Continue to Support Operations in Burma: removes the 50 army experience, 5,000 manpower and 10 money they used to get.
- External Support Channels (was CIA Connections): a peaceful Qinghai Ma that controls its capital gets 10 development progress there, otherwise the focus is bypassed. The USA requirement and the 50 transport planes and 100 support equipment are gone, and the icon changed.
- Cooperate with Japanese Technocrats: now sends Japan the event KMT_Taiwan50s.57. If Japan agrees, both sides record the deal and we get one 25% electronics research bonus. Before, it gave two 100% bonuses and opinion boosts for free.
- Cooperate with Japanese Technocrats: a refusal is only recorded, with no opinion payout. Japan's Increase Chinese Trade focus now notes the agreement when both sides have it.

### Economy
- The Taiwanese Economy: currency stabilisation now lowers the inflation rate by one step. The exchange event and crisis lock are unchanged.
- Chen Chengs Land Reform Proposals: no longer needs the Central Reform Committee focus. It still needs new exchange rates, and the tooltip now explains that Chen Cheng must still be in office.
- Chen Chengs Land Reform Proposals: the land reform spirit replaces Insufficient Agricultural Sector where present instead of stacking on top.
- Sell Public Land: replaces 10 money, 2 building slots and 2 random farm complexes with 10 development progress in Taipei, Kaohsiung or Taichung, the first one we own and control.
- Funds for New Landowners: replaces the 1 money cost and 5% war support with 20 development progress in Taipei, Kaohsiung or Taichung, in that order. The unrest reduction stays.
- Export of Agricultural Goods: replaces 50 money, a building slot and a farm complex with 20 development progress in Kaohsiung, or Taipei if Kaohsiung is lost. It is bypassed if we hold neither.
- Focus on the Textile Sector: replaces 10 money and 2 building slots with up to 2 civilian factories where there is room. If no state has room it gives 10 development progress to a core state.
- Commence the Second Four-Year Plan: replaces 10 money and 5% war support with one step up in development spending. At the top level it gives 10 development progress in Taipei, Kaohsiung, Taichung or Hualien.
- Manufacturing Hub of the East: removes the 50 money. Growing Tiger now replaces the existing light-industry, land-reform or agriculture spirit, and if none exists it is a 720-day spirit.
- No flat cash grants or costs are left anywhere in the tree.

### National spirits
- Agriculture, land reform, light industry and Growing Tiger now share one spirit slot that upgrades in place. Introduce Land Rent Caps reduces unrest if there is no farm spirit to upgrade.
- Purge Japanese Remnants: swaps Japanese Remnants for the new Taiwan Teacher Training spirit (+1.5% education gain).
- The Model Governor event and Begin the Separation of Party and State now swap Government Corruption for the lighter Fading Government Corruption instead of simply removing it.
- Army doctrine spirits (Political Commissars, US-Styled Military and their upgrades) and the air academy spirits now last 1,080 days. The Victory Plan and Triumph Plan spirits last 720 days and Operation Black Magic lasts 120 days.
- Calls for Education Reforms and Protected by the Seventh Fleet now last 540 days. The Kuomintang Reborn lasts 720 days.
- Lift the Martial Law: removes either Martial Law spirit and adds nothing in its place. The coup and elected paths keep their three non-political spirits.
- The Formosan Revolution now clears the whole Taiwan spirit set (corruption, martial law, teacher, farm, light industry and Growing Tiger spirits) when the country leaves this tree.

### Media and politics
- Reduce Censorship: now sets the media policy to level 3 through the normal policy system. Intensify Newspaper Censorship sets it to level 1 and keeps its 80-day follow-up event.
- Purge Japanese Remnants: only lowers public services spending if it is above the minimum level. The broken "Service_Minus" tooltip is gone.

### AI
- Historical AI now weights all ten exclusive pairs. It prefers Support Sun Li-jens Reforms, Fall of Hainan, Listen to the Chief of Staffs, Allign Closer to Washington, Allign Closer to Saigon, Operation Pullback, Repress Taiwanese Activists, Continue Dang Guo and Intensify Newspaper Censorship.
- Sinicization of Hainan and Retaliate with the Natives get equal weights and keep their scripted requirements.

### Descriptions and UI
- Rewrote 52 focus descriptions, including all overlong ones and the renamed External Support Channels.
- Added plain-language requirement tooltips across the Strait, military, political and diplomatic focuses, including the Fangong Dalu branch.
- Added effect tooltips for the Republic of China Army reorganisation, both Strait crises, Operation Black Magic and the censorship follow-up. Removed hidden news calls and old media spirit handling that misled the tooltip.
- Removed empty duplicate reward blocks from many military, naval and diplomatic focuses.
- Refuse Evacuation of the Dachen Islands uses the Dachen evacuation icon.
- Moved The Road to Democracy, Allow Formation of New Parties and The Importance of Tridemism to free columns so they no longer overlap other focuses.

*Checked, no change needed: South Vietnam event and flag checks, US fighter and convoy reply paths, Japan and Taiwan both recording the investment deal.*

## VIE_Bao_Dai_50 — State of Vietnam (`f35d416e08`)

This commit takes free cash and instant buildings out of the South Vietnam 1949-55 tree and replaces them with capped policy steps, credit rating, corruption cuts and development. Foreign aid, Phu Quoc, the northern war and Geneva now check that the other side still exists and is at peace, and three old national spirits now turn into permanent successors instead of vanishing.

### Foreign aid and requests
- Request Further Financial Aid From France: now needs France to exist and be at peace. France gets the request (VIE_Huu.5) 12 hours later, and the focus bypasses if both France and the USA are gone or at war.
- French aid answers (VIE_Huu.6, .12, .13): acceptance now gives an aid shipment and moves domestic influence to 25, keeping each answer's political power and opinion effects. The old cash, office park and infrastructure are gone, and refusal (.11, .14) or a France that has since vanished is recorded as declined.
- Accept Financial Aid From the USA: now asks the USA with a new event (VIE_Huu.101, 85% AI acceptance). Acceptance (VIE_Huu.102) gives an aid shipment, sets domestic influence to 60, +5 main favour and -10 opposition favour, and refusal (VIE_Huu.103) is recorded.
- Accept Financial Aid From the USA: lost the free civilian factory and cash. It bypasses when the USA is gone or at war, France is still available and Open the Vietnamese VoA Radio is done.
- Both aid focuses start Huu's countdown whether the answer is yes or no, and also when they are bypassed. The old one-off 25/75 and 60/40 influence starting values are removed.
- Demand Japanese War Reparations: needs Japan to exist and be at peace, and bypasses otherwise. Japan's acceptance now gives 15 development in the controlled capital, +5 influence and -5 opposition favour instead of cash, and the follow-up events only fire if Vietnam is still there and at peace.
- Demand Japanese War Reparations: the refusal still costs 5% stability, and the opinion penalty only applies if Japan still exists.
- Permit American Investments: needs the USA to exist and be at peace, and bypasses otherwise. The USA now approves the deal by event (VIE_Econ_SelfDem.101, 85% AI acceptance), and only acceptance gives the 2/2/2 consumer industry sectors, the American companies and MIO funds, and +10 influence.
- Permit American Investments: lost the free civilian factory, 10 cash and the aid shipment.
- Import American Technology: needs American companies to be unlocked and the USA at peace. It bypasses if the USA declined the investment deal or is gone or at war.

### Economy and money
- Legalize Casinos & Prostitution: no more cash, building slot or office park in the capital. It now raises corporate tax one step, up to a cap.
- Form the Cong-Xa Biet-Dien: the cash cost is gone. It now raises public services one step, up to a cap.
- Winning Over French's Favoritism: the cash is gone. It now gives pro-France diplomatic points in the Indochina struggle while that war is still running.
- Small-Scale Industrial Build Up: keeps its light industry. The two free civilian factories, building slot and cash are gone.
- Incorporate the Cao-Dai & National Armies: the free arms factory and cash cost are gone. It now raises military policy one step, up to a cap.
- Push for Religious Co-Existence: the cash cost is gone. The sect loyalty effects stay.
- Incorporate Other Sects' Assets: the two free civilian factories, infrastructure in every state and 15 cash cost are gone. It now gives 15 development in the capital if it is owned and controlled.
- Expand Cao-Dai's Influence: the infrastructure and cash cost in state 1755 are gone. It now gives 15 development in state 1755 if Vietnam owns and controls it.
- Destroy Drugs & Prostitution: the 1.5 cash is gone. It now cuts corruption by 2 points and keeps Toan's radicalism and Dan Xa effects.
- Reform the Civil Services: the cash cost is gone. It now raises public services one step, up to a cap.
- Raise Workers' Salaries: the cash cost is gone and the wages spirit now lasts 365 days instead of forever.
- Reform the Health System: now only a capped healthcare step. The cash, 10,000 manpower, 5% stability and 150 political power windfall is removed.
- Expand Saigon Radio: the 5 cash cost is gone. The radio industry stays, and the neutrality boost to the North and the NLF only applies if they still exist.
- Auction Off Imperial Treasures: the 5 cash is replaced with +3 credit rating progress.
- Expand Our Local Technical Colleges: the cash cost and the free research slot are gone. It now raises education one step, up to a cap.
- Sign the Autonomous Foreign Exchange Agreement: the free civilian factory, naval base in Saigon and 15 cash are gone. It now gives 10 development in the capital if France accepted Vietnamese economic self-determination (either answer to VIE_Econ_SelfDem.2).
- Accept New Administrative & Foreign Affair Duties: the cash is gone. It gives the same French-backed 10 development in the capital.
- Small-Scale Agricultural Reforms: stability drops from +5% to +2% and the 5 cash is gone. It now gives 10 development to a controlled non-capital core state with an agricultural complex, or to the capital if there is none.
- Open the IBM Service Office in Saigon: the computing research bonus is now one +20% use instead of three, and the cash cost is gone.
- Invest Further in Saigon: the building slot, civilian factory and infrastructure are gone. It now gives 15 development in Saigon (state 286) and bypasses if Vietnam no longer owns it.
- Establish the National Office of Tourism: the cash cost, Saigon building slot and office park are gone. It now raises public services one step, up to a cap, and keeps its 12-hour event.
- Promote Pan-Asianism: the naval base, cash, and the cash and factories for Cambodia and Laos are gone. It now gives pro-independence diplomatic points while the Indochina war is still running.
- Allow Japanese Investments: the 15 cash and civilian factory are gone. It now gives 10 development in the capital if Japan exists and is at peace.

### Diem's republic
- The National Bank of Vietnam: the cash is replaced with +5 credit rating progress.
- Nationalize the Royal Estate: the 1.5 cash is replaced with a 1-point corruption cut.
- Passage to Freedom, Court the Cao-Dai and Win Over the Francophile Elites: their cash gains and costs are removed. Their other effects stay.
- Cut the Sect Subsidies: the cash is gone. It now lowers welfare one step if welfare is above the minimum.
- Pass Sac-Lenh No. 7 and No. 57: the cash cost is gone. It now gives 15 development in the capital if it is owned and controlled.
- Settle the Refugees: stability drops from +20% to +3% and the cash cost is gone. It now raises welfare one step, up to a cap.
- Mend Relations with the Minorities: the cash cost and the extra building slot and compliance in state 1757 are gone. It now gives 15 development in state 1757 if controlled, otherwise in the capital.
- Found the Can-Lao Party: Can Lao now replaces the Phong Trao Cach Mang Quoc Gia spirit instead of stacking on top of it.
- The spirits from Issue the National Security Chi-Thi, Promote the Revolutionary Officers, Purge the Francophile Officers, Nhan-Vi the Press and Found the Army of the Republic now last 365 days instead of forever.
- The Cabinet of Eighteen: the tooltip now explains the 45-day follow-up. If the Hinh crisis is still on, a caretaker-cabinet event costs 25 political power and cuts the standoff by 15.

### Geneva, Phu Quoc and the North
- The Geneva Conference: the focus no longer bypasses just because the conference is currently available. It still bypasses when the conference is moot or the war is over, and the Bao Dai alternative remains.
- Refuse the All-Vietnam Vote: now only available during the open campaign for a delayed election, and not once the refusal was granted automatically. It bypasses if Saigon already refused the delayed ballot in the election dialogue, and immediate ballots are left to the conference decision.
- Demand Ownership Over Phu-Quoc: now also bypasses if Phu Quoc no longer exists. The demand only goes to Phu Quoc if it still exists, and China's follow-up only fires if China exists.
- Launch the Invasion: lost its own bypass, so it is only completed by the event outcome. Begin Focusing on Other Matters now also bypasses on a Nationalist Chinese victory or if Phu Quoc is gone.
- Phu Quoc events: peaceful annexation (VIE_PQC.3) only happens if Phu Quoc still exists. The war answer (VIE_PQC.4) only declares war on a living Phu Quoc you are not already fighting, and if Phu Quoc is gone it completes Begin Focusing on Other Matters instead.
- Liberation of the North?: the war option (VIE_Northern_Question.1.b) only shows if North Vietnam exists and is at peace with you. If it has gone stale, it completes Let's Wait... and applies its -15 influence instead of declaring war.

### National spirits
- Three new permanent spirits: Post-Protectorate Institutions (+5% autonomy gain), Reconstruction Council (+2% productivity) and Labour Institutions (+2% workforce).
- The Treaty of Matignon: the associated-state and protectorate spirits now become Post-Protectorate Institutions instead of being removed.
- Repair the Saigon-Mytho Railway: the Industrial Reconstruction spirit at levels 3, 4 or 5 now becomes Reconstruction Council, and Reconstruction Progressing lasts 365 days. Reaching the top reconstruction level by policy also gives Vietnam Reconstruction Council instead of just removing the spirit.
- Legalize Worker Unions and event CuongDe.12: Poor Worker Rights now becomes Labour Institutions instead of being removed, and only if Vietnam has it.

### Military and Korea
- Contact Dai-Viet's War Bases: the 15 cash cost is gone. It now raises military policy one step, up to a cap.
- Korean War volunteers: only the acceptance answer to VIE_KOR.1 marks Vietnam as sending volunteers. It no longer sets a 5,000 volunteer desire, a volunteer allowance or a special send-volunteers rule.
- A new AI strategy gives Vietnam +500 desire to send volunteers to South Korea only while South Korea is at war with North Korea. The 1,000 desire in the historical plan is removed.
- Send the Dai-han Expedition Force: its preview tooltip is replaced with a plain note that Vietnam backs South Korea while the war lasts and that normal volunteer rules apply.

### AI
- The historical AI plan now only runs when the AI prime-minister rule is on default or historical.
- A new alternate cabinet plan runs under the alternate rule until 1960 and picks Vinh, Toan and Quang as prime ministers in that order.
- Missing AI weights added to paired choices, including Propose the Quoc Gia Solution, Stabilize the Bao Dai Regime, Recognize the Malayan Federation, Denounce Chin Peng's Victory, and the French Equipment and Traditional Tactics choices. Event-only focuses such as Toan's assassination or success, the Rhee proposal answers, Tran Ninh, Phu Quoc and Liberation of the North outcomes get a weight of zero so the AI never picks them.

### Descriptions and UI
- Expanded the short descriptions of 22 focuses with branch outcomes and historical context, including Legalize Casinos & Prostitution, Promote Pan-Asianism, Form the Phong-Trao Cach-Mang Quoc-Gia, Claim Tran Ninh, the IBM focuses and the paratroop and airborne school focuses.
- Many flag-based requirements (Hinh coup, Northern revolt, Long's retirement, Chinese and Malayan outcomes, Korean War results, Jeju and Samoa, Cuong De, the Viet Quoc republic and Liberation of the North) now show one readable tooltip instead of raw flag checks. The logic is unchanged.
- New result tooltips for the Japanese reparations, French aid, US aid, French economic development and American industry offers.
- Cach-Mang Dan-Toc is now placed relative to Prime Minister Nguyen-Bao-Toan instead of Prime Minister Tran-Quang-Vinh, so Toan's chain no longer overlaps Vinh's branch.

## GDR_Initial_Political — East Germany, 1949 (`6bdb279a4a`)

Fixes across the East German initial political tree and its shared economy and military branches. The founding result, the 1953 crisis, the reparations and Oder-Neisse diplomacy now work as intended, permanent spirits become timed, and descriptions and AI weights are filled in.

### Founding and leadership
- Establish the German Democratic Republic: now sets a marker for the winning founder (Ulbricht or Grotewohl) before completing that leader's focus. A new tooltip says the candidate with more standing takes office, with a tie going to Grotewohl.
- Ulbricht Consolidates Power and Grotewohl Victorious: can no longer be picked by hand, and the AI never picks them. They are skipped automatically on the 1950 bookmark, or on an older save where the founding is done, when the matching leader is in power and the other result was not taken.
- The 1950 bookmark now marks East Germany so the correct founder result can be bypassed.

### 1953 crisis
- The Issue of Unrest: the June 1953 auto-completion now only runs on the initial tree and only if the crisis has not fired yet. The 16 July 1953 cutoff is removed, so a late game still gets the crisis.
- The Issue of Unrest: no longer requires Join COMECON, Adopt Women's Rights Legislation or Eliminate Regional Government. The Ulbricht or Grotewohl precursor and the May date floor stay.
- The Issue of Unrest: the one-shot crisis marker is now set before any events fire, and the focus is skipped once that marker exists.
- The Issue of Unrest: on the Reimann route the West German, US and Soviet events each fire only if that country exists. The FCB and East German events are unchanged.
- The Issue of Unrest: with government support below zero, Grotewohl gets the gdr_1953.3 crisis if support is below -0.25 or the Soviet Union is gone. Otherwise a living Soviet Union decides whether to sack Ulbricht, and with no Soviet Union the 1953 Ulbricht tree loads directly.
- The Issue of Unrest: every direct switch to the 1953 Grotewohl or Ulbricht tree now keeps completed focuses. A new tooltip explains the Reimann and support-based outcomes.

### Soviet Union and Poland
- Seek Re-Evaluation of Reperations: needs a living Soviet Union at peace with East Germany, and only then sends the request. It is skipped if the Soviet Union is gone, and the domestic event still fires.
- The Soviet reply event (GDR_Initial.15) used the wrong option names and now shows its own. Accepting removes War Reparations at once and records the relief, and refusing records the refusal.
- Ratify the Treaty of Zgorzelec: now asks Poland through a new event instead of removing claims outright. It needs Poland alive, at peace with East Germany and owning at least one of states 795, 66, 68 or 63, and is skipped if Poland is gone.
- Ratify the Treaty of Zgorzelec: if Poland accepts, both countries record it, the news event fires and East German cores are removed only in those four states Poland owns. A refusal is recorded for East Germany, and the old +100 political power and +2% stability are gone.
- Delay Militarization Efforts: the Soviet reply goes only to a living Soviet Union at peace with East Germany. With no Soviet Union, East Germany records the delay and lowers military spending one step if it is above zero.

### Economy
- Ignore Soviet Concerns, Investigate Future Industrial Nationalizations, Tolerate Small & Medium Level Businesses and Provide Incentives for Agricultural Collectivization: Indian economy effects replaced with one step towards planned, public, market and private economy respectively.
- Continue Autarky Projects, Establish the State Planning Commission and Strengthen the Planning Commission: the permanent Autarky, 5-Year Plans and Planned Economy spirits are replaced with a step towards planned economy. Offer Partnerships to Private Enterprise swaps People's Enterprises for a step towards private economy.
- Accelerate Economic Collectivization (Agrarian Reform), Heavy Industry Emphasis (COMECON Heavy Industrial Focus) and Aktion Storfreimachung (Economic Isolationist) now give their spirits for 365 days.
- Halt Shopfloor Competition Policies: replaces Industrial Corruption with the new Planning Reform spirit (+3% productivity), only if Industrial Corruption is present.
- Emphasize Reconstruction & Housing: one shared building slot in every state is replaced by 20 development progress in the capital, or in one eligible East German core if the capital does not qualify.
- Embrace Modern Steel Making Technology: no longer costs 25 cash or needs it to start. It now gives one 50% resource research bonus and 15 development progress in one eligible core state with a steel factory.
- Empower the Technocrats: no longer needs or costs 100 cash and no longer gives a permanent research slot. It raises education spending one level if below 20, and the tooltip explains the cap.

### Domestic policy
- Increase Income & Artisan Taxes only raises taxes below level 19. Slash Social Service Spending and Strip Self-Employed Workers of Benefits only cut welfare above level 1, and Mass Surveilance on the CDU & the Clergy only raises policing below 20.
- Escalate Class Conflict, Demolish the Berlin Palace, Increase Income & Artisan Taxes, For the Construction of Socialism, Slash Social Service Spending, Strip Self-Employed Workers of Benefits, Aktion Vermin and Firmly Enshrine a Partisan Judiciary: their government support loss (-0.05) is now shown in the tooltip. The loss still applies when the tax or welfare change is capped.
- Declare War on the Church now sets religion policy to level 2, Ensure Right to Government Criticism sets media to level 4, and Adopt Women's Rights Legislation sets women's rights to level 4. Each uses the proper policy swap and only fires if not already at that level.
- Enshrine an Independent Judiciary: removed a second hidden judiciary step, so only the shown step applies.
- Establish the Stasi: keeps its event but drops the Stasi modifier and its five old variables. It now raises policing (if below 20) and shows one government support loss.
- Emulate Stalin's Personality Cult: adds the personality cult modifier once instead of twice, and sets its three values only if the modifier is not already there.
- The German Worker's Son: the personality cult tooltip now points to the existing English text.

### Spirits
- Promote the Young Pioneers (Pionierorganisation Ernst Thälmann), Escalate Class Conflict (Ideological Fanaticism) and Hike Working Hours (High Quotas) now last 365 days.
- Lionize the Spartacist Uprising, Promote Socialist Heroes and Enshrine the Cult of the Spanish Civil War: each Cult of Socialist Heroes stage lasts 365 days and removes the one before.
- The Waldheimer Prozesse: Death Squads now lasts 180 days.
- Military branch spirits now last 365 days: Expand Paramilitary Operations, Expand The Volkspolizei, Identify Rising Talent, Militarization of the Society, Install Strong Discipline, Ideal Marxist Institution, Seek Help From Soviet Naval Advisors and Frontline Against NATO. Crackdown On The Republikflucht (Iron Curtain) lasts 730 days.

### Costs and AI
- Convene the Third German People's Congress, Ulbricht Consolidates Power, Grotewohl Victorious, The Problem of the Church, both Election Problem focuses, The Second Party Conference, The Foundations of State, Establish the National Front Coalition, Ratify the Treaty of Zgorzelec and Seek Concessions now cost 4 instead of 10.
- The historical AI plan now only runs on the initial tree and stops if the tree changes or East Germany stops being communist. Later plans keep their priority.
- All 13 exclusive focus pairs now have AI weights on both sides. With historical focus on, the Ulbricht-line choice is favoured and the alternative is zero.
- Ratify the Treaty of Zgorzelec and Seek Concessions now follow the East German claims game rule. Keeping claims blocks the treaty, dropping claims blocks Seek Concessions, and human players are unaffected.

### Descriptions
- Rewrote 40 focus descriptions as short period-specific entries, including the Five-Year Plans, the Volksmarine and the Stasi. Seek Help From Soviet Naval Advisors now describes naval training.
- Added descriptions of the founding decision and the conditional Reimann or support-based crisis outcomes.
- Establish the Eisenhuttenkombinats Ost: added an English description of the Eisenhüttenstadt steel combine and its housing and transport needs.

*Checked, no change needed: permanent spirit count before and after reparations relief, cult and Waldheim spirit slot count, axis and timed ideas taking no lasting slot.*

## ROC_50s_Civil_War — Chinese Civil War, KMT side (`8be8fffaae`)

Reworked the Nationalist Civil War tree so the retreat to Taiwan always goes through one event, Western aid becomes a request the donor can refuse, and the free cash and factories are replaced with economy mechanics. Foci now check that the countries and states they touch still exist and are held, the AI follows the campaign state, and every focus explains its requirements and hidden results.

### Retreat to Taiwan
- The handoff to the Taiwan tree now always goes through event bss.221, and it can only be queued once. Our Darkest Hour, a Communist victory and the old capitulation fallback all queue it instead of loading the tree directly.
- When the Communists win, Our Darkest Hour is only forced if the country is still on this tree and has not completed it. The retreat event is queued anyway, so the handoff still happens on the defence route or after the focus was bypassed.
- The old capitulation fallback no longer loads the Taiwan tree directly. It queues bss.221 only if the country is still on the Civil War tree.
- On defeat the capital moves to Taipei if the Republic owns and controls it, or to Hainan if only Hainan is held. Before, it always moved to Taipei.
- bss.221: both choices now apply the same setup. It opens the Taiwan tree and sets the war-over and Taiwan flags. It also adds Remnants of the Japanese Bureaucracy, Government Corruption and Insufficient Agricultural Sector, the three party-unity, influence and native-unrest modifiers, and the same popularities and portraits.
- bss.221: the setup also clears leftover civil-war spirits (Warlord Armies, Centralized Command, Major Peasant Revolts, Peasants Appeased, the Chiang-Li conflict, American advisors and others) and sets political power to 0.
- bss.221: only the first choice gives Calls for Education Reforms, now for 540 days instead of permanently. The second choice switches to Yan Xishan's tag and is only offered if that country exists.
- Our Darkest Hour and Ever 'Victorious'! stay locked to manual picking. They now say they complete automatically when the Communists or the Republic win the war.

### Evacuation and the island refuges
- Reform the Taiwan Garrison Command: needs the Republic to own and control Taipei. It is bypassed if Taipei is lost and Hainan is held, and the capital move, stability, experience, command power and follow-up events only fire if Taipei is still held.
- Evacuate Civilians: needs a held refuge on Taiwan or Hainan, and is bypassed without one. Each of the four mainland districts (210,000 people each from three, 10,000 from the fourth) only loses manpower if the Republic still controls it, and the same number goes to Taiwan, or to Hainan if Taiwan is not held.
- Evacuate Civilians: before, it took manpower from those districts even if they were lost and spread it over four other states.
- Fortify Taiwan now needs the Republic to own and control Taiwan, and Fortify Hainan needs it to own and control Hainan.
- Relocation of the Gold Reserves and Move Academic Institutions only give the PRC its 365-day penalty spirits if the PRC exists.

### Foreign aid
- An End to the Arms Embargo: needs a living USA at peace with the Republic, and is bypassed if the USA is gone or hostile. The appeal event is only sent to a valid USA, and its reply still lifts the embargo as before.
- Request Arms from the Western Nations: no longer adds 3,000 rifles, 500 support equipment and 400 trucks each from the USA and the UK for free. It now asks each eligible donor for 1,000 rifles and 100 support equipment, which come out of that donor's own stockpile only if it agrees.
- Request Arms from the Western Nations: needs the embargo lifted and the USA or UK at peace with the Republic. It is bypassed if neither donor is available, or if the embargo is still on and the USA cannot lift it.
- American Fighter Planes: no longer adds 200 free fighters. It asks the USA for 50 fighters from its stockpile, needs the embargo lifted and a peaceful USA, and is bypassed if the USA is gone or hostile.
- The USA cannot have a rifle request and a plane request open at the same time.
- New event KMT_Civilwar.55 lets the USA or UK approve or decline each request. Approving needs enough equipment in stock, sends it once and raises opinion both ways, and the AI approves 85% of the time.
- Each request is tracked as pending, fulfilled or declined, so it can only be answered once. Declining closes the request with no shipment.
- Leverage the Red Scare in Washington: the Republic still gets its own copy of the notice event. The USA copy is only sent if the USA exists and is at peace, and the focus is bypassed otherwise.
- Operation Paper: bypassed if the PRC no longer exists, and the PRC event only fires if it does. The Republic gets an information-only copy.
- Operation Paper: the PRC applies the effects once (5% stability loss and 2 factory damage in four states). Each state is only damaged if the PRC owns and controls it.

### Economy
- Funds for the Armed Forces: no longer gives 20 money and two instant arms factories in a Taiwan state. It now raises military spending by one level, needs spending below level 20 and is bypassed at the cap.
- Halt Money Printing Presses: now lowers the inflation rate by 1 through the standard inflation mechanic instead of the old flat inflation reduction.
- Combat the Black Market: no longer gives 10% stability, costs 20 money or costs 5% war support. It now cuts corruption by 0.03 and costs 2% war support.
- Mobilise Sichuans Industry: no longer builds instant factories. It gives 20 development progress to each of the two Sichuan states the Republic owns and controls, or to one held core state if neither is held.
- Mobilise Sichuans Industry: now bypassed when the war is over or the Republic holds no core state it controls. Before, it was bypassed only when both Sichuan states were lost.

### Leadership and the army
- Centralise Army Command: now checks that Chiang Kai-shek himself leads the government, instead of matching the leader's name.
- Centralise Army Command: replaces Warlord Armies with Centralized Command. If Warlord Armies is already gone, it adds Centralized Command for 540 days instead of permanently.
- Reapproach Li Zongren and Coup Li Zongren: their requirements now explain the compromise, refusal and no-talks outcomes of the mediation. The confrontation is bypassed if Yan keeps the two apart without talks.
- Crush the Peasant Revolts: removes the Major Peasant Revolts spirit and now costs 5% stability instead of 10%. It no longer gives 200 political power.
- Concessions to the Peasants: unchanged in effect. It still swaps Major Peasant Revolts for Peasants Appeased and disbands the Landowner Militia, and now says so.
- Offer Amnesty to Communist Deserters: needs the PRC to exist, is bypassed if it is gone, and only applies the PRC war support, manpower and unit transfer if it exists.

### Victory
- On a Nationalist victory the four permanent recovery spirits (land reform, disorganised Kuomintang, US army structure legacy, economic aftermath of the war) stay.
- Banditry and Widespread Illiteracy now last 540 days instead of being permanent.
- Organized Crime Problems is no longer added. The Republic gains 0.03 corruption instead.

### AI
- Every either-or pair now has weights. With historical focus on, the AI is 10 times more likely to pick Preparation for the Inevitable before the Communist offensive stalls, and to defend the mainland after it stalls.
- With historical focus on, the AI is 10 times more likely to fortify Taiwan when it holds Taiwan, to reapproach Li when the compromise was reached, and to make concessions to the peasants while the revolts last.
- The AI is 10 times more likely to fortify Hainan when Hainan is its only held refuge.
- Removed the two old unconditional AI priorities for Preparation for the Inevitable and Fortify Taiwan.

### Descriptions and UI
- Every focus now has a tooltip explaining its requirements, such as the war still being underway, holding Taipei, Taiwan, Hainan or Shanghai, spending being below the cap, or the PRC's surrender progress being above 40%.
- The nine foci with hidden effects now show what they do, such as the retreat conference after 20 days or the leadership event after a coup.
- Rewrote 15 focus descriptions to match the new outcomes, including the Li Zongren foci, the aid requests, the economy foci, Evacuate Civilians and the propaganda foci.
- Added text for the new arms request event and the Taiwan setup tooltip.

*Checked, no change needed: the arms-embargo reply event still sets the original embargo flag; the three force-integration decisions keep their own response events.*

## USA_Nixon_1968 (`7b7a0632ce`)

Reworked Nixon's first-term tree so that act rewards come only when Congress passes the bill, with shorter focuses, 540-day act spirits and a clearer route through the tree. Every focus now has a description, and each act focus previews what passage will give.

### Costs and pacing
- The Nixon Administration: now costs 3 instead of 10 and gives 25 political power instead of 150. Its tooltip explains that it opens the agenda and that Congress decides each bill.
- National Environmental Policy Act, Declare War on Cancer and Establish OSHA now cost 8 each. The other 17 focuses cost 5 instead of 10.
- The whole tree now costs 112 points (560 days) instead of 210.

### Tree layout
- Restore Order to Urban Areas now follows The Nixon Administration instead of the Tax Reform Act.
- Public Health Service Act now follows The Nixon Administration. Before, it needed both Restore Order to Urban Areas and the Foreign Military Sales Act.
- Declare War on Cancer now follows the Public Health Service Act instead of the Organized Crime Control Act.
- Urban Mass Transit Act now needs only the Housing and Urban Development Act. Before, it needed Declare War on Cancer and the Office of Minority Business Enterprise.
- Fight Water Pollution now follows the National Environmental Policy Act instead of the Equal Employment Opportunity Act.
- Housing and Urban Development Act: the focus is skipped if a Housing bill was ever introduced before, whether still in Congress or already voted down. Johnson's and Nixon's Housing bills share the same decision and introduction record, so it cannot be put to Congress twice.

### Congress and acts
- Foreign Military Sales Act: proposing the bill no longer sets the arms sales restrictions or cuts threat by 5. Passage now sets the restrictions and raises strategic-forces spending one level unless it is at maximum.
- Foreign Military Sales Act: passage no longer gives the unrelated Gun Control spirit. A failed vote clears any arms sales restriction that was set early.
- Tax Reform Act: passage lowers the lower-middle income tax rate by one step unless it is at minimum. This replaces the 1,825-day tax cuts spirit.
- Public Health Service Act: passage gives medical investments for 540 days instead of permanently. The 30 political power on passage is removed.
- Organized Crime Control Act: passage now swaps the existing organised crime problem for crime control. If that problem is absent, crime control lasts 540 days instead.
- Organized Crime Control Act: the 30 political power on passage is removed. Federal organised crime trials are still unlocked.
- Urban Mass Transit Act: passage now raises public services spending one level unless at maximum, and the transit spirit lasts 540 days. The 1.5bn treasury cost is removed, while the 25 political power and four infrastructure levels stay.
- Equal Employment Opportunity Act: passage now reduces the segregation penalty by up to 1 percentage point, never past zero. Before, it made the penalty worse.
- The Coal Act, Postal Reorganization Act, Controlled Substances Act, Equal Employment Opportunity Act, National Environmental Policy Act and Establish OSHA spirits now last 540 days instead of being permanent. Their other passage rewards are unchanged.

### Domestic focuses
- Restore Order to Urban Areas: still fires event USAUrban.1, but no longer gives 3% stability. It now adds up to 1 point of segregation penalty and raises policing spending one level unless at maximum.
- Declare War on Cancer: now raises healthcare spending one level unless at maximum, instead of giving a research slot.
- Establish the Office of Minority Business Enterprise: its spirit now lasts 540 days instead of being permanent.
- Fight Water Pollution: no longer gives the environmental regulation spirit. It now adds 15 development progress to Springfield (state 395), or to another owned and controlled US core below development 5 if Springfield is not eligible.

### AI
- The AI follows its historical Nixon focus order only while it actually has the Nixon 1968 tree. The plan stops after 20 January 1973 or if the tree changes. The 21-focus order itself is unchanged.

### Descriptions and UI
- Wrote descriptions for all 21 Nixon focuses.
- Act focuses now show what Congress passage will give, matching the actual vote results, including cap and floor notes for spending and tax steps.
- Updated the Congress result tooltips for these acts to show the 540-day durations and the new effects.

*Checked, no change needed: the inherited CIA opening description, focus icons for the six former placeholder focuses.*

## FRA_1960s — France (`d35cb8806e`)

Fixes the French 1960s tree's Algeria, election, NATO and Elysee chains so they fire once, on this tree only, and in the right order. Free factories and permanent spirits are replaced with development progress, spending steps and timed spirits. Every focus now has an English description.

### Algeria and the Algiers coup
- The Algiers Coup: event algeirs.2 now completes this focus straight away, before the failure or generals' coup outcome is picked. Before, the parent focus never completed.
- The coup event now fires only on this tree, any time after 20 April 1961, if no outcome has happened yet and France still controls an Algerian core or has Algeria as a subject. Before, it only had a 1 April to 30 May 1961 window.
- The Algiers Coup is skipped if France has no hold on Algeria and Algeria is gone or independent.
- Failure of the Coup and Generals Coup are now mutually exclusive. Event algeirs.1 records the generals' coup result as soon as that option is picked, not in the later follow-up options.
- Create the FAAD in Algeria: now needs France to control an Algerian core or hold Algeria as a subject, instead of Increased Standards of Living. It gives one policing spending step (if below the cap) instead of -300 political power and +25% stability.
- Algerian Referendum: now needs a controlled Algerian core and no Evian Accords yet, instead of Total Oil Investments. It records the self-determination vote and moves the African independence balance 0.05 toward independence, creating the balance if the bookmark lacks it.
- Algerian Referendum: removed the 300 political power and the release of 13 African colonies (Senegal, Madagascar, Cameroon and others) with its news event.
- Accords d'Evian: now needs the referendum and the usual Evian conditions (FLN uprising, war support under 1% or after 8 March 1963, not fascist or nationalist), instead of just a 1962 date. It now only opens negotiations and no longer releases Algeria, sets the global flag or clears war exhaustion itself.
- Evian Accords mission: on this tree it now opens only after the referendum and the Evian focus. It alone makes peace with Algeria, releases it if needed, hands over Algerian cores, clears insurgency in them, sets the settlement flags for the world and both countries, clears French war exhaustion and fires the news event.
- The Harkis decision now checks the world-wide Evian settlement, and the Evian event option no longer sets its own separate marker.

### Elections and the 1970s tree
- The 1965 presidential election now fires on this tree after 4 December 1965 unless it already ran. The 1,698-day callback from Failure of the Coup, which could fire it a second time, is removed.
- The 1969 presidential election now fires on this tree after 14 June 1969 unless it already ran. Before, it only had a June 1969 window and any former French tag could get it.
- The 1967 legislative election event and its pulse now need this tree. Historical AI no longer strongly favours Left Victory and Stalemate (weight 0 instead of x100), so it takes the URP outcome.
- Announce our Promised Social plan and Rehabilitate Gramisici: loading the 1970s tree now keeps completed focuses. Both need a 1969 election winner after 1969, or peace (no civil war) after 1 April 1974.
- Mai 68: Negotiation with Protestors and Repress the Protestors now have AI weights. Historical AI strongly prefers negotiation and never represses.

### NATO and Germany
- Withdraw from NATO Integrated Commandment: now needs NATO membership and fires event twrta.8001 for NATO to respond, instead of a small opinion drop. It is skipped if France is already outside the integrated command or not in NATO.
- Event twrta.8001: accepting now keeps NATO membership in sync. Historical AI always accepts; other AI keeps the 90/10 split.
- Remove fleets from the NATO Integrated command: now lowers navy spending one step (if above zero) instead of a small opinion drop.
- Rejoin NATO integrated commandment: a NATO member returns to the integrated command, otherwise France asks the NATO Council for membership. It needs membership or a free Council, and replaces the large opinion boost.
- Announce France will leave NATO: now only needs Enact the Empty Chair Policy (Mont Blanc Tunnel and Military Service Reformation dropped). A member actually leaves NATO, losing 10% stability and 100 political power, and non-members skip it.
- Friendship Treaty with West Germany: now waits for West Germany to ratify the Elysee Treaty and gives no opinion boosts. It is skipped once ratified or if West Germany doesn't exist.
- Resignation of de Gaulle, Withdraw from NATO Integrated Commandment, Rejoin NATO, the Friendship Treaty and Announce France will leave NATO now cost 4 (20 days) instead of 10.

### Economy and industry
- Industrialization and Heavy Industry Investments: +20 development in one metropolitan French core instead of free factories.
- Military Industry Investments and Domestic Air Industry: +20 development in one metropolitan core, plus one army or air spending step (if below the cap), instead of free factories.
- Total Oil Investments: +20 development in Paris if France owns and controls it, otherwise in another metropolitan core. Before, it added 50 oil in Paris.
- Trente Glorieuses: now blocked during stagflation instead of needing the 1962 Assembly dissolution and suffrage referendum. It gives +20 development in one French core instead of extra building slots in three states.
- Continue Economic Dirigisme and Economic Dirigisme: each moves one step toward a planned economy and gives +15 development in one metropolitan core, instead of free factories.
- Keynesian Economics: one public-services spending step (if below the cap) and +10 development in one metropolitan core, instead of extra slots and three instant factories.
- Nationalization Program: moves ownership one step toward the public sector and gives +10 development in one industrial metropolitan core, instead of extra slots and three instant factories.
- Industrialization of Paris, Modernization of Paris and Development of Paris: each gives +15 development in Paris if France owns and controls it. Industrialization also queues one civilian factory and Modernization one infrastructure level, if there is a free slot, replacing the old instant 5 factories and 2 infrastructure.

### Infrastructure and shipyards
- Build the Paris-Lille Autoroute: states 16, 29 and 735 each queue one infrastructure level only if France owns and controls that state and it has room.
- TGV Project: builds a level-2 Paris-Lyon railway when France owns and controls both cities, with a tooltip if one is missing. Before, it instantly added 2 infrastructure to every owned state.
- DCNS Naval Contracts: queues one dockyard in a coastal French core with a free slot and raises navy spending one step (if below the cap). Before, it could instantly build up to three level-3 dockyards.
- Dockyard Expansion: queues one dockyard in a coastal French core with a free slot, replacing the old instant level-3 dockyards.

### Science, social policy and spirits
- Plan Calcul: now follows Create the IUT instead of the Pacific nuclear test, costs 6 instead of 10 and gives one 25% computing bonus instead of two.
- Create the IUT: costs 5 instead of 10 and raises education spending one step (if below the cap) instead of 50 political power and a research slot.
- Expand the Nuclear Program: no longer needs the 1962 Assembly dissolution and suffrage referendum. It gives one 50% nuclear reactor research bonus and one strategic-forces spending step instead of two reactors.
- Raise the Minimum Wage: one welfare spending step (if below the cap) instead of the wages spirit.
- The French Welfare State and Social Welfare: share one French Welfare Act that raises welfare spending once, so the two branches can't both pay out. Before, each gave the American welfare spirit.
- Pleven Law: moves minorities policy up to equal rights if it is lower, instead of adding the anti-racist law spirit.
- The Fouchet Plan: no longer needs Total Oil Investments and Increased Standards of Living. It gives small mutual opinion boosts with the USA and UK if they exist and are at peace with France, instead of large ones.
- Population Boom and Arianespace spirits now last 730 days. Increased Consumer Consumption, the State Security Court and Reformed RTF spirits now last 365 days. All were permanent before.

### Descriptions and UI
- Wrote 179 English focus descriptions covering the political tree and both shared branches.
- Added tooltips to the event-only and hidden requirements of 32 focuses, including the elections, coup outcomes, Mai 68, referendum and censure results, Algeria, NATO, the Elysee treaty and the 1970s transition.

*Checked, no change needed: coup outcome ordering, West German Elysee treaty dispatch.*

## VIN_1950s — North Vietnam (`69481b1159`)

Audit pass on North Vietnam's 1950s tree. Foreign aid, COMECON and Chinese deals now depend on a living, peaceful partner who answers. Flat cash and free buildings are replaced with development or one checked building, and several permanent spirits become 365-day spirits.

### Foreign aid and COMECON
- Request Economic Aid from Socialist Countries / from America: the focus now needs a living, peaceful USSR or US and only sends the request. The donor answers by event. Acceptance gives the aid shipment, one Industrial Reconstruction step and a 365-day aid spirit, with no cash. Refusal costs 3% stability.
- Economic aid: before, the focus itself gave the shipment and reconstruction step, the donor paid you 3 (USSR) or 5 (US) cash, and the donor and its subjects took an opinion penalty for being asked. All of that is gone.
- Economic aid: if neither the USSR nor the US is available, both focuses are bypassed so the domestic reforms below stay open.
- Channel Foreign Aid into Development: the decision now appears only after a donor actually accepted. It builds one office park in Hanoi if there is a free slot, otherwise 15 development in the capital. The 0.1 cash reward is removed.
- Join COMECON and the Soviet Faction / Integrate with COMECON: both need a living, peaceful USSR and send one shared application, so it can only be sent once. Existing members and refused applicants skip the focus.
- COMECON application: only a Soviet yes makes you a member, turns on Soviet subsidies and gives a 365-day COMECON Member spirit. Before, membership, subsidies and an aid shipment were granted on completion whatever Moscow did.
- Join COMECON and the Soviet Faction: no longer pulls you and your allies into the Soviet faction, and the large mutual opinion boosts are removed.
- Integrate with COMECON: no longer hands the USSR a COMECON Integration spirit. The old Soviet reply that gave 0.5 cash, a factory in Hanoi, an industry research bonus and 2% stability is gone.
- Invite Western Companies: the US offer only goes to a living, peaceful US, and accepting it no longer pays 0.4 cash.
- The Hanoi-Nanjing Trade Agreement: needs a living, peaceful Republic of China, which now gets a consent event (VIN_FORPOL.558). Acceptance gives you a 365-day trade treaty and mutual opinion. Before, you got 10 cash and both sides got permanent trade treaties automatically.

### Diplomacy and the war
- The Beijing-Moscow Journey / The Nanking-Moscow Journey: each needs its own China to exist with its civil-war victory. The Soviet and Chinese visit events only fire for countries that exist and are at peace with you.
- The Beijing-Moscow Journey: if neither China exists, the focus is bypassed and campaign supply is set up only if it was not already.
- The Geneva Peace Conference: can no longer be skipped just because the conference is available. It is bypassed only once the conference is concluded or the war is over.
- Preparation for Reunification Election: needs a living South Vietnam and an open election campaign to start and to pay out. If South Vietnam is gone after Geneva, the focus is bypassed without firing either election event.
- Recruit the Binh Xuyen and Sectarians: needs a live NLF-South Vietnam war to select or pay out, otherwise it is bypassed. The NLF now gets 10,000 manpower and 500 rifles instead of 50,000 and 1,000, and Saigon's 5% stability loss and notice only happen under the same check.
- PLA-PAVN Military Exchange: needs a living, peaceful PRC and is bypassed otherwise. Both sides get 15 army experience instead of 50, and the 25 command power each is removed.

### Economy and construction
- Mobilize Patriotic Donations, Collectivize Collaborator Property, Implement Financial Reforms, Establish the National Bank: the 3, 5, 3 and 5 cash rewards are removed. Credit, reconstruction and fiscal steps stay.
- Issue the Tax-Reduction Decree: the 50 political power and the 1 cash cost are removed. Tax cuts here and in Collectivize Collaborator Property only apply if the tax is above its lowest level.
- Repairing Key Infrastructures: gives 15 development in Thanh Hoa, or the capital if Thanh Hoa is not held. Before, it cost 4 cash and added infrastructure to every state plus power plants in Thanh Hoa and Cao Bang. Its follow-up event no longer builds water infrastructure.
- Expand the Bo Ho Power Plant: gives 15 development in Hanoi, or the capital. Before, it cost 6 cash and built power plants in Hanoi and Dong Bac Bo. Its follow-up event no longer builds a factory in Hanoi.
- Modernize the Autonomous Zones: gives 15 development to one controlled subject capital, or your own capital. Before, it cost 8 cash and built 2 civilian and 1 military factory in every subject capital.
- Rebuild the Ha Noi-Lao Cai Railway / Ha Noi-Dong Dang Railway: the level-2 line on its original route is built only if you control every province on it. Otherwise the capital gets 15 development. The 4 cash cost is removed.
- Open the Lao Cai Apatite Mine: adds 5 steel to Hoang Lien Son only if you own and control it. Before, it gave 25 steel and 4 cash.
- Reopen the Thai Nguyen Tea Plantations: gives 10 development in Dong Bac Bo, or the capital, instead of 2 cash. Its follow-up event keeps the stability but no longer builds an agricultural complex.
- Popularize Modern Agricultural Methods: one 15% agriculture research bonus instead of two uses plus two agricultural complexes. The 4 cash cost is removed.
- Rebuild the Hai Phong Cement Factory: the refinery in Dong Bang Song Hong is built only if held with a free slot, otherwise 15 capital development. The 5 cash and the follow-up event's extra factory are removed.
- Build the Thai Nguyen Steel and Iron Works: one steel mill in Dong Bac Bo if held with a free slot, otherwise 15 capital development. The 4 cash and 20 steel are removed.
- Build Hung Yen and Bac Ninh Electronics Works: keeps its consumer-industry programme, spirit and research bonus. The 8 cash is removed.
- Rebuild the Nam Dinh Textile Factory: keeps its consumer-industry programme. The 4 cash and 2 civilian factories are removed.
- Rebuild Bach Mai and Phu Bai Airfields: one air base level in Hanoi if there is a free slot, otherwise 15 capital development. Before, it cost 6 cash and built 3 levels.
- Fortify the Sino-Vietnamese Border: builds one bunker level on the Chinese border in one owned, controlled core state next to Chinese-held land, otherwise 10 capital development. Before, it built 2 levels on every state and also on Meo land.
- Expand Coastal Fortifications: one coastal bunker level in one owned, controlled coastal core state in Asia with room, otherwise 10 capital development. Before, it built on every state.

### Military
- Import Foreign Vehicles: keeps civilian car capacity and the Motorised Infantry II tech. The import comes from a living, peaceful USSR, PRC or US that has vehicles to offer and no embargo, and only that supplier gets the notice. The 400 military trucks and 2 military factories in Hanoi are replaced with 15 development in Hanoi or the capital.
- Research Foreign Designs: keeps the two-use research bonus. The 10 US and 20 Yugoslav vehicle samples and their notices only come from a living, peaceful sender.
- Utilize the Chien Si Viet Nam Moi: spawns one division at 35% experience and 70% equipment, only if you own and control your capital. Before, it spawned two full-strength veteran divisions.
- Smuggling Weapons: a living, peaceful PRC sends 100 trucks and 1,000 rifles and gets the notice. Before, it sent 500 trucks and 5,000 rifles even if China was gone. The domestic follow-up and struggle progress still happen either way.

### Spirits
- Paramilitarism at game start, Socialist Realism (Do Not Be Deceived), Mobilize the Youth, Vietnam Railways (Form Vietnam Railways) and the Hong Ve Army (Form the Hong Ve Guards) now last 365 days instead of forever.
- The Third Party Congress: removes any other congress line before adding the new one, so only one line is ever active.
- End of the war: the Resistance War Economy is swapped for a new Peace Reconstruction spirit (+2% productivity, +2% public services). The wartime People's Army becomes a new Regularised People's Army spirit (+3% organisation, -3% training time).
- Army spirits: Form the Hong Ve Guards now regularises the People's Army. The Deep Battle / Defence in Depth choice (Danh.52) replaces any existing army spirit, so only one is held at a time.

### Policies
- Integrate Patriotic Religious Organizations, Cultivate the Cult of Uncle Danh, Intensify the Class Struggle, The Enemies in Our Mind, The Counterrevolutionary Betrayal, Accept Democratization and Individualization, Cultural Liberalization: religion, labour, women's, LGBT and media changes now use the standard policy effects, so the policy screen stays in sync. Where the old swap only happened from a specific policy, that policy is still required.

### AI
- The historical AI strategy plan now only runs on this tree.
- Historical AI strongly picks socialist aid, Prioritize Agriculture and Light Industry and Integrate with COMECON, and never the opposite options while those remain possible.
- 14 more exclusive pairs are weighted. Historical AI leans to Unity for Independence, Follow a Flexible Path, The Chien Thang Automobile, Promote a Peaceful Laotian Coalition and Reapproach Sihanouk. Le Duan's Orthodoxy or Nguyen Binh's United Front is favoured by whichever southern line was prioritised.
- The rest (Mimic French / Maintain Domestic Weapon Programs, Bac Tien / Victory in the South, the De Gaulle pairs, Survival Through Diplomacy / Stand with Asian Socialist Revolution and others) get explicit equal weights. Remaining pairs are settled by events or by world state.

### Descriptions and UI
- 37 focus descriptions expanded to two sentences, and the COMECON and vehicle-import texts now match what the focuses do.
- New outcome tooltips for Import Foreign Vehicles, Research Foreign Designs, Utilize the Chien Si Viet Nam Moi (political or training follow-up), Smuggling Weapons and Recruit the Binh Xuyen and Sectarians.
- Campaign, leadership, faction and diplomacy requirements across the tree (Danh coup branch, Stalin, Geneva, offensives, China patronage) now show readable tooltips. The conditions themselves are unchanged.

*Checked, no change needed: the final rescan of all 323 focuses.*

## SOV_Brezhnevite — Soviet Union (`da577383b2`)

Reworks the Brezhnev domestic tree, the shared Eighth to Eleventh Five-Year Plans and the mid-era foreign policy tree. Flat cash payments and charges are replaced with budget steps, timed spirits and capital development, foreign aid is guarded against dead or hostile recipients, the 1980 start no longer replays finished focuses, and missing descriptions and tooltips are filled in.

### 1980 start and leadership
- 1980 start: the history file now records the new constitution, the collective leadership and the 8th, 9th and 10th Five-Year Plans as already done. Before, a 1980 game had to replay them.
- Inaugurate the Collective Leadership: costs 5 days instead of 10 and is skipped in the 1980 start. Its event Brezhnev_Pol.10 now records that the collective leadership is in place.
- Draft a New Constitution: costs 5 days instead of 10, records the constitution as enacted and is skipped in the 1980 start. Its +75 political power is removed and the news event still fires.
- Improve Civil Implications in Political Matters, Legalize Party Supremacy, Pursue Peaceful Management and Face the Nationalities Particularism now show Draft a New Constitution as a normal prerequisite. Before, they were hidden and locked until it was done.
- Promote Ideological Policy Making: costs 5 days and its Ideological Fanaticism spirit now lasts 365 days instead of forever.
- Revisit Prior Educational Norms: costs 5 days and raises the education budget one level if below 20. It no longer adds the Marxist schools spirit.
- Crackdown on Intellectual Reformism: costs 5 days and its Socialist Realism spirit now lasts 365 days instead of forever.
- Brand the Regime as a 'Developed Socialist Society': welfare is raised to level 3 only if it is below 3. Before, it could cut higher welfare down to 3.

### Security and repression
- Renew KGB Officials: gives a new 365-day Security Reorganisation spirit (+2% policing spending, +1% compliance growth). It replaces 2,250 days of Increased Encryption.
- Appoint Andropov as Head of the KGB: refreshes the same 365-day Security Reorganisation spirit instead of adding the old Andropov advisor. Both focuses clear the old encryption spirit, the Andropov advisor and any earlier copy of the spirit first.
- Brezhnev's death: when Andropov takes over, the Security Reorganisation spirit is removed along with the old Andropov advisor.
- Follow KGB's Lead to Tackle Opposition: gives a 365-day KGB Administration spirit (+2.5% policing spending, +1.5% compliance growth). Before, it added a Semichastny advisor that did not exist.
- Let Schelokov Handle Repression: raises the policing budget one level if below 20 and gives a 365-day MVD Administration spirit (-2% resistance target). Before, it added a Shchelokov advisor that did not exist.
- Increase Police Numbers: now raises the policing budget one level if below 20 and keeps a single alcoholism reduction. Before, it stepped policing only up to 5 and then gave a second alcoholism cut and harsher sentencing at the cap.
- Expand the Asylums: its tooltip now uses the existing labour camp text instead of a tooltip with no text. Its effects are unchanged.
- Open New Television Programs: removes the old public and state media spirits and sets the media law to level 3. Tighten Controls over TV Broadcast does the same but sets level 2.
- Favor Socialist Cultural Policies: sets the women's policy to level 5 through the visible policy change. Before, it silently removed the old women's policy spirits and added one directly.

### Nomenklatura, corruption and prices
- Rely on a Powerful Nomenklatura, Continue Reliance on Entrenched Nomenklatura, Multiply Special Rewards, Encourage Nepotism and Feudalize the Officials now share one effect that moves the Nomenklatura spirit up exactly one tier. Each still adds +0.05 corruption once.
- Before, three copies of the Nomenklatura step were broken and could skip or double up tiers. The first tier now takes the political spirit slot, and anything that clears that slot removes all five tiers.
- Ten corruption focuses no longer trigger a second, redundant corruption recalculation.
- Integrate Illegal Traders into the Party and Use the Black Market as a Security Cushion: add +0.025 corruption only if the Black Market spirit is below tier 5. At tier 5 they now just show the spirit; before, they added +0.075 corruption.
- Tolerate Corruption to Promote Stability: now gives +3% stability for +0.04 corruption instead of +10% for +0.1.
- Implement a Harsh Monetary Reform: now cuts inflation by 0.5 and costs 2% stability. It replaces a 2,250-day Inflation Crisis spirit.
- Reject Price Increases: now adds 0.25 inflation. It replaces +3% stability and +50 political power.
- Deal with the Sakharov Case: now requires Rely on a Powerful Nomenklatura, the focus it sits under. Before, it required one of the three alcohol focuses. Its event is unchanged.

### Alcohol and social policy
- Raise Alcohol Taxes: gives a 365-day Alcohol Excise Revenue spirit (+1% lower-class tax) and reduces alcoholism. It replaces a lump sum of 200 cash.
- Set up Sensible Prevention Programs: raises the healthcare budget one level if below 20. Before, it showed a 200 billion cost that was never charged.
- Criminalize Intoxication: now also raises the policing budget one level if below 20. Its alcoholism and sentencing effects are kept.
- Establish New Prevention Campaigns and Provide Psychological Support: raise the healthcare budget one level if below 20, replacing cost previews that never charged anything.
- Fund Social Integration Programs: raises the public services budget one level if below 20, replacing a 300 billion preview that never charged anything.
- Link Crime Rise to Intoxication: its 250 billion preview, which never charged anything, is removed. No cost is added.

### Five-Year Plans
- 1980 start: Launch the Liberman Reform, Inaugurate the 9th Five Year Plan and Launch the 10th Five Year Plan are skipped. The 10th and 11th plan branches accept the earlier plans as done, so Draft the 11th Five Year Plan opens after 1 January 1981.
- Forty-one project focuses (farming, oil and gas, power plants, nuclear plants, railways, roads, factories and similar) no longer charge 100 to 1,000 cash. Each now raises the development budget one level if it is below 4, and keeps its construction and plan progress.
- Increase Medical Capabilities, Widespread Secondary Education, Enact New Housing Programs, Household Consumption Stimulation, Seaside Tourism Cities Development, Increase Programing School Funding, Build Broadcasting Stations, Increase Cultural and Sports Infrastructures, Develop Domestic Flights, Start New Housing Programs and Increase Hospital Care Quality: their cash charges become one step in the healthcare, education, public services or welfare budget, below 20. Other rewards stay.
- Expand the Central Economic Mathematical Institute, Form Highly Skilled Engineers, Increase Education Ministry Budget, Advanced IT development, Fund Computer Producers and Consequently Increase Applied Research Funding: their cash charges become one education budget step below 20. Their research bonuses and progress are unchanged.
- Maintain Electronics Efforts, Develop & Sell Affordable Personal Computers, Reward Private Discoveries and Distribute Computers to Soviet Companies: their cash charges become one development budget step below 4. The Affordable Personal Computers electronics research bonus drops from 80% to 25%.
- Follow Kosygin's Lead: the 2,000 cash charge is removed. The heavy industry change and decision unlocks are kept.
- Increase Consumer Goods Production and Heavily Emphasize Consumer Goods Production: their cash charges are removed and each raises the development budget one level below 4.
- Military-Industrial Complex Expansion now raises the army budget, and Expand Merchant Fleet raises the navy budget, each one level below 20. Expand Merchant Fleet no longer gives 500 instant convoys.
- Improve our strategic AA umbrella now raises the air budget, and Advanced Ballistic Forces Buildup the strategic forces budget, one level below 20. Their radar, long-range SAM and nuclear missile research bonuses drop from 100% to 25%.
- Attempt to Overcome the Labor Shortage, Birthrate Encouraging Policies, Meliorate the Workplace's Quality and Increase Farmers' Purchasing Power: their cash charges become one public services or welfare budget step below 20.
- Take the Cost of the Reform Upon the Gossplan Funds: moves the economy one step towards a planned economy. It replaces a 200 cash charge and -100 political power.
- Avoid Discontentment in the CPSU With Compensations: gives a 365-day CPSU Compromise spirit (+2% stability, +2% public services spending). It replaces a 100 cash charge and +150 political power.
- Institute Nationwide Democratic Committees: gives a 365-day Committee Administration spirit (+2% political power gain, +2% public services spending). It replaces a 100 cash charge and +200 political power; the -2.5% stability is kept.

### Foreign aid and Afghanistan
- Aid Afghanistan Communist Regime: gives 15 development progress in Kabul instead of free building slots, two factories and 100 cash. It needs a communist Afghanistan at peace with the USSR that holds its capital, and is skipped otherwise.
- Afghanistan Intervention can no longer be taken as a focus. It now comes only through the Afghan war events.
- Expand Aid Covert Ops is renamed Civilian Aid Without Intervention. It now needs Afghanistan to exist at peace with the USSR and gives 10 development progress in Kabul.
- Declining the intervention in event AFG_War.12 now completes Civilian Aid Without Intervention, if the Brezhnev tree is active and Afghanistan exists at peace with the USSR.
- Aid our Somalians Comrades, Fund Mengitsu's Regime, Grant Assistance to Benin and Aid the Democratic Republic of Vietnam: each gives 10 development progress in the recipient's capital. This replaces free buildings, building slots and 100 to 150 cash.
- Send Industrial Aid to Sankara, Complete Yemen's International Airport, Invest in North Korea, Designate Bulgaria as Eastern Bloc's Breadbasket, Invest in the GDR, Support Kadar's Goulash Communism Policy, Support Allende's Socialism and Increase Cuban Economic Dependency: each gives 10 development progress in the recipient's capital instead of free buildings and cash.
- Hungary keeps its +10% stability and +50 political power, and Chile keeps its 1,250-day economic growth spirit and government condition.
- Contain the Chinese Hordes: gives 10 development progress in India's capital instead of three arms factories and 150 cash.
- Support Indian Claims: the USSR and India gain a small opinion boost of each other and India gets +1% stability. This replaces +3% war support, +3% stability and 100 cash for India.
- Divert Saudi Oil Towards the Union's Market: the trade treaty now needs Saudi Arabia to exist at peace with the USSR. The 300 cash payout is removed.
- Invest in the Western European Countries: the Netherlands, France, West Germany, Italy and Belgium each get 10 development progress in their capital. This replaces free factories, building slots and a 250 cash payout.
- All of these aid focuses are skipped when the recipient no longer exists, is at war with the USSR, or does not own and control its capital.

### AI
- A new historical AI plan, used when historical focuses are on, makes the AI pick Follow KGB's Lead, Set up Sensible Prevention Programs, Reject Price Increases, Abandon the Cohesion Dream, Continue Limited Russification and Establish New Prevention Campaigns. It never picks their alternatives.
- Both sides of all 23 either-or focus choices across the domestic, military, foreign policy and plan trees now have an even base AI weight, so non-historical games can go either way.

### Descriptions and UI
- Wrote English descriptions for about 210 focuses that had none, including the whole Brezhnev military tree and most of the domestic and foreign policy trees.
- Rewrote about 175 existing descriptions, including six one-line ones, so each runs two to four sentences.
- Added text for the Slavic Nationalism tooltip, which now states its stability, political power and population growth penalties, and for the policing discount tooltip on Pursue Peaceful Management.
- The Slavic Nationalism focuses now update their effect immediately. Four tooltips that promised breakup protection that never happened are removed from Counter Ukrainian Nationalism, Intensify Slavic Nationalism, Deport Central Asians Through the Ural and Incite Russian Cross-Ural Migration.
- Added tooltips that explain the Afghan war requirement on Lessons from the Opening of the Afghan Campaign and the date and earlier-plan requirements on each Five-Year Plan's opening focus.
- Added names and descriptions for all the new spirits and budget-step tooltips.
- Removed 206 empty reward blocks across 105 plan focuses. Nothing changes in-game.

*Checked, no change needed: the scan for remaining cash payments and charges found none.*

## USA_Johnson_1964 (`63bd32e0b5`)

Reworks the Johnson 1964 Great Society tree so each Congress bill gives effects that fit the act, previews what passage will do, and no longer hands out flat cash, research slots or permanent spirits. Also reorders several prerequisites, fixes segregation-penalty sign errors and adds descriptions for every focus.

### Tree layout and costs
- The Great Society: now takes 15 days instead of 25 and gives 25 political power instead of 150. It adds a tooltip explaining that it opens the presidential agenda and that Congress decides the bills.
- Voting Rights Act: now follows The Great Society directly. Before, it needed both the Social Security Act of 1965 and the Elementary and Secondary Education Act.
- Voting Rights Act: is bypassed if the act is already in force or already passed.
- Cuban Adjustment Act: now needs only the Immigration and Nationality Act of 1965, not the Higher Education Act.
- National Park Foundation Act: now follows The Great Society instead of Prosecute the Klan, and takes 15 days instead of 25.
- National Endowment for the Arts and Humanities: now follows The Great Society instead of the Department of Transport, and takes 15 days instead of 25.
- Crime Control and Safe Streets Act: now follows Prosecute the Klan instead of the Public Broadcasting Act.

### Education, health and welfare
- Elementary and Secondary Education Act: passage now raises education spending one level (unless at the cap), adds 0.5 points of secondary attainment and gives the school assistance spirit for 540 days. Before, it cost 2 billion, gave a research slot and a permanent spirit.
- Higher Education Act: passage now raises education spending one level (unless at the cap), adds 0.5 points of college attainment and gives the higher education spirit for 540 days. Before, it cost 1.5 billion, gave a research slot and a permanent spirit.
- Social Security Act of 1965: passage still replaces all older Social Security laws with the 1965 act, and now also raises healthcare spending one level unless capped. The flat 30 political power is gone.
- Public Works and Economic Development Act: passage now raises public services spending one level unless capped. Before, it gave a 900-day economic growth spirit.
- Housing and Urban Development Act: passage now adds 15 development progress to Massachusetts and Baltimore if the US owns, controls and cores them and they are below development level 5. If neither qualifies, one other eligible US core gets it instead. Before, every owned state got an extra building slot.

### Civil rights and law enforcement
- Voting Rights Act: passage now permanently records the act and gives the voting rights spirit for 540 days instead of permanently. The flat 100 political power and 1% stability are gone.
- Voting Rights Act, Civil Rights Act of 1964 and Civil Rights Act of 1968: these now reduce the segregation penalty toward zero (by up to 5, 5 and 1.5 points) and never push it past zero. Before, a sign error made them worsen it.
- Civil Rights Act of 1968: passage now replaces the 1964 civil rights spirit with the 1968 one. The flat 100 political power and 1% stability are gone.
- Civil Rights Act of 1964: passage no longer adds its spirit if the 1968 act is already in force, so only one civil rights spirit is kept on either path.
- Prosecute the Klan: now reduces the segregation penalty toward zero instead of making it worse.
- Crime Control and Safe Streets Act: passage now raises policing spending one level, or shows the cap when already at the maximum. The flat 4% stability is gone.

### Congress programme spirits
- Cuban Adjustment Act: can only be selected while Cuba exists and is bypassed if Cuba is gone. The vote only opens if Cuba still exists on completion.
- National Historic Preservation Act, Cuban Adjustment Act, Freedom of Information Act and National Park Foundation Act: their spirits now last 540 days instead of being permanent. Their other passage rewards are unchanged.
- Arts and Humanities: the arts spirit now lasts 540 days instead of being permanent.

### AI
- The historical Johnson AI plan now only runs when the country has the Johnson 1964 tree, and stops if the tree changes or after 20 January 1969.

### Descriptions and UI
- Every Congress bill focus now shows "If the act is passed by Congress" followed by the real outcome of passage.
- Rewrote the Congress outcome text for the education, Social Security, Public Works, Housing, Voting Rights, civil rights, Crime Control, Cuban Adjustment, Freedom of Information, Historic Preservation and National Park acts to match their new effects.
- Wrote English descriptions for all 21 Johnson focuses.

*Checked, no change needed: separate Kennedy and Johnson Congress handling, spelling of the Elementary and Secondary Education Act name, The CIA description.*

## WGR_60s — West Germany (`b00f32bcae`)

Reworks the West German 1960s tree so elections, treaties and aircraft deals actually happen through events, and swaps permanent or long timed spirits for bounded policy steps. Also cleans up costs, descriptions and empty reward blocks.

### Elections
- The 1961, 1965 and 1969 elections now run through one ballot event, WGRElection.60. It opens after 16 September 1961, 18 September 1965 and 27 September 1969, one at a time, earliest unresolved year first.
- Each ballot has a CDU and an SPD option for its year. The choice completes that year's election focus and winner focus, records the result and sets the ruling party with elections allowed.
- Historical AI picks CDU in 1961, CDU in 1965 and SPD in 1969. Non-historical AI picks 50/50, and the CDU Victory and SDP Victory focuses use the same AI preference.
- Elections of 1961/1965/1969 and the six CDU Victory and SDP Victory focuses now cost 4 and are skipped once their result is recorded.
- A 1980 start now marks CDU 1961, CDU 1965 and SPD 1969 as already decided without changing the government. Older 1980 saves are repaired by the daily check and the tree repair, and the scheduled switch to this tree now keeps completed focuses.
- The Succession of Adenauer: now follows CDU Victory 1961 and opens from 16 October 1963. It costs 4, records the succession and improves Party Cooperation one step.
- The Formation of the First Grand Coalition: now follows CDU Victory 1965 and opens from 1 December 1966. It costs 4, records the coalition and improves Party Cooperation one step.

### Economy and budget
- Elections of 1965 no longer adds a 2,250-day economic recession spirit.
- 1960s Economic Recovery and Combat the Recession now need stagflation and are skipped when there is none. Each raises services spending one step below level 20, instead of removing the old recession (Recovery also used to add a 600-day recession spirit).
- Seek Budgetary Reforms: lowers services spending one step instead of a 750-day budget cuts spirit.
- Increase Government Spending: raises services spending one step instead of a 1,250-day spirit.
- Appease the FDP: lowers services spending one step instead of a 2,250-day spirit.
- Increase Taxes and Cut Taxes: move upper-income tax one step up or down instead of 1,250-day spirits.
- Enact the Godesberger Program and Economic Deregulation now step the economy toward markets. Nationalize the Mining Industry steps it toward public ownership. These replace their old spirits.
- Strengthen the Economy: Export Champion now replaces Western Occupation if present. Otherwise it is added for 730 days instead of permanently.
- Deepen ECSC Integration: needs the ECSC formed and West German membership, and gives one Wirtschaftswunder step. The large opinion boosts from France, Belgium, Luxembourg, the Netherlands and Italy are gone, and the focus is skipped if no other member survives.

### Health, welfare and development
- Establish the Ministry of Health: raises healthcare spending one step below 20 instead of 2% stability and 75 political power.
- Expand Healthcare Access: raises healthcare spending one step instead of a 1,250-day spirit.
- Expand Welfare Programs and Increase Pension Insurance: each raise welfare spending one step instead of a permanent spirit.
- Establish Sick Pay and Enact Sick Pay Legislation: one step of welfare spending instead of the welfare state spirit. Taking either one skips the other, so the grant can't stack.
- Strengthen Regional Economies: 15 development progress in one controlled core state instead of 2 building slots in every state.
- Invest in Bavaria: 15 development progress in one controlled Bavarian core instead of slots, a factory and infrastructure in every Bavarian state. It is skipped if West Germany holds no Bavarian core.
- Expand Housing: 15 development progress in the capital, or another eligible core, instead of 1 slot in every state.
- Water Infrastructure Investments: builds one level in Hamburg, or in another controlled core with room, instead of one in every state. It is skipped if no state has room.
- Urban Development: the urban planning spirit now lasts 365 days instead of being permanent.

### Laws and internal security
- Empower Unions: raises workers' rights to tier 5 only if lower. Before, it forced tier 4 regardless.
- Strengthen Press Freedom: raises press freedom to tier 4 only if lower.
- The Spiegel Affair: previously did nothing. It now costs 4 and raises press freedom to tier 4 if lower.
- Promote Christian Morality: sets the LGBT law to tier 2 only if it is higher. Reform Section 175 of the Penal Code raises it to tier 4 only if lower.
- Reform Section 175 and Radikalenerlass now follow the 1969 SDP Victory instead of the Ostpolitik treaties. Radikalenerlass now lasts 365 days instead of being permanent.
- The Emergency Acts and Pass the Emergency Acts: centralization now lasts 365 days instead of being permanent.
- Crackdown on the Red Army Faction: raises policing spending one step below 20. The old hidden RAF strength change and broken tooltip are removed.
- Grenzschutzgruppe 9: now follows the Bundeswehr instead of the Marder IFV. It opens after the Munich Olympics news or from 27 September 1972, and raises policing one step (it previously did nothing).
- The Munich Olympics news now fires between 10 September and 1 October 1972, after the attack, instead of August.

### Diplomacy
- The Elysee Treaty: now sends France an offer (WGR_Diplomacy.2) instead of instant mutual large opinion boosts. If France ratifies, both sides get a small opinion increase and France records the treaty.
- The Elysee Treaty needs France alive and at peace, and is skipped if France is gone or already ratified. Historical AI France ratifies.
- Ostpolitik: no longer needs the Federal Training Assistance Act and no longer gives 50 political power or -5 threat. It marks the opening and gives mutual Soviet opinion only with a living Soviet Union at peace.
- The Moscow Treaty, Warschauer Vertrag and The Erfurt Summit previously did nothing. They now send the Soviet Union, Poland or East Germany a request (WGR_Diplomacy.3) that they can accept or reject.
- Each of those three needs the other country alive and at peace and is skipped if it is gone. The Moscow Treaty no longer needs Increase Pension Insurance.
- The Transit Agreement: now needs Moscow and Erfurt accepted, West Berlin owned by West Germany and East Berlin owned by a peaceful East Germany. It no longer builds infrastructure in both Berlins.
- Transit is now a request to East Germany. Acceptance grants military access, records the agreement on both sides and restores relations if coal deliveries were suspended, while refusal grants nothing.
- Call for a European Nuclear Free Zone: previously did nothing. It now costs 4 and invites a peaceful Poland to talks (WGR_Diplomacy.5), with a small mutual opinion increase if Poland agrees.
- Steel Subsidies no longer requires the Nuclear Free Zone focus.

### Military
- Purchase the F-104 and Import F-4 Phantom II: now ask the USA (WGR_Diplomacy.4) for 50 aircraft from its own stockpile instead of granting 150 free. A transfer also raises air policy one step below 20.
- If the USA refuses, lacks 50 in stock or is gone or hostile, West Germany gets one 50% multirole fighter research bonus instead. Neither focus can start while a request is still open.
- Import F-4 Phantom II now follows Purchase the F-104 instead of Reduce F104 Accident Rates, and costs 4.
- Reduce F104 Accident Rates: needs the Starfighters to have arrived, and its spirit now lasts 365 days instead of being permanent.
- Deepen NATO Integration: needs NATO membership and a living USA, and is skipped if the USA is gone. American advisors now last 365 days instead of being permanent.
- WDR-3 Public Radio: the public media spirit now lasts 365 days. European Space Operations Center keeps its news event but loses a duplicate space breakthrough point.

### Costs, descriptions and UI
- Narrative and treaty focuses now cost 4: Protest the Berlin Wall, Political Mediation, Promote Electoral Reform, Separate the Party from the SDS and Seek Rapprochement with the East, plus those named above.
- The seven budget and recovery focuses cost 6. Major projects keep 10.
- Fixed the Spiegel Affair's title (was "Spiegal") and description.
- Added 65 missing descriptions. Shortened 19 long ones and rewrote the two aircraft descriptions to explain US consent and stockpiles.
- Added tooltips for every new gate and effect, including dates, peace, acceptance and policy steps.
- Removed 91 empty reward blocks.

*Checked, no change needed: placeholder icon replacement (no icon changes in this commit).*

## PRC_60s — People's Republic of China (`3a6be9c17e`)

Audit pass over the 1960s Chinese tree and its shared famine, foreign policy, army and industry branches. It gates the Cultural Revolution on Mao, splits moderate and radical paths, moves famine relief onto welfare and development, links the Indian border focuses on both sides into one negotiation, and makes several foreign deals ask the partner first.

### Cultural Revolution and Mao
- The Great Proletarian Cultural Revolution: after 16 May 1966 it now also needs Mao alive and either ruling or approved by the PLA through "PLA Supportive of Mao's Return". The approval option in that event now actually records the approval, and it doesn't count if the game rule has Mao retire.
- The Great Proletarian Cultural Revolution is skipped if Mao no longer exists. Hai Rui Literary Offensive now needs the Cultural Revolution to have actually started.
- Cultural Revolution Charter: it gave nothing before. It now raises the Cultural Revolution meter by 0.2.
- Violent Urban Protests: the factory sabotage and anarchy marker on the 12 city states (Beijing, Shanghai, Guangzhou and others) now only apply to states China owns and controls.
- Crush the Reactionary Rural Countryside: Revolutionary Fervor now lasts 360 days instead of forever.
- Create a Code of Conduct for the Red Guards is now mutually exclusive with Execute Liu Shaoqi and Execute Deng. Before, a player could take the moderate and radical paths together.
- Deploy Lin Biao's PLA now follows Create a Code of Conduct instead of The Threat of Anarchy.
- The moderate IXth Congress now needs the Code of Conduct. The radical IXth Congress now needs both executions.
- Historical AI now picks the Code of Conduct (weight 10) and never picks the two executions.

### Chaos meters
- Removed a second political chaos value from nine focuses, because nothing in the game reads it. Send Deng Xiaoping to the Countryside, Throw Liu Shaoqi in Prison, Crackdown on Useless Violence, Protect Archaeological Treasures, Moderate the Red Guards, Strengthen the Army's Grip on Politics, Deploy the Red Guard to Xinjiang and Tibet, Mobilize the Youth to Support Mao and Purge Senior Members of the CPC keep their main political chaos change.
- Crackdown on Useless Violence and Promote the Good Officials now really lower industrial chaos by 0.05, as their tooltips say. Denounce Spontaneous Capitalist Tendencies now really raises it by 0.05; before, all three moved it the opposite way.
- The three focuses above also lost a second industrial chaos value that nothing read. Their political chaos and army experience effects are unchanged.
- Moderate the Red Guards now lowers political chaos by 0.1 with a matching tooltip. Before, it raised it, the same as the radical focuses.

### Great Leap, famine and industry
- Total Failure of the Great Leap Forward: Industrial Collapse, the "Failure of the Great Leap Forward" event and removal of the Great Leap Forward spirit now only happen if the Leap or a famine is active. On a stable start the focus says so and Industrial Collapse is skipped.
- Industrial Collapse: Underway Reconstruction now lasts 720 days instead of forever, and only on the crisis path.
- Dealing with the Famine and Ration the People: they no longer step the old famine spirits down. During a famine, each raises welfare by one level while it is below 20.
- Send the PLA to the Fields and Give Every Farmer a Plot of Land: they no longer step the old famine spirits down. Each now gives +15 development progress to one controlled core state with an agricultural complex, and needs such a state to be available. Send the PLA to the Fields keeps its -10 army experience.
- Import Wheat: no longer needs or costs 50 money and no longer steps the old famine spirits down. It now needs a famine, is skipped once the famine is over, raises public services by one level while below 20, and gives +10 development progress to the first controlled core state with an agricultural complex.
- Export Wheat to Support Industrial Investments: four off-map civilian factories replaced by one development spending level, if spending is below 4. During a famine it also costs 2% stability, and historical AI won't pick it.
- A Return to the Status Quo no longer needs The First Chinese Atomic Bomb. It still needs Re Equip The Households and Open the Daqing Oil Fields.

### Sino-Indian border
- Increasing Tensions with the Tiger: instead of large mutual opinion penalties, it now sends India a boundary proposal ("A Chinese Boundary Proposal"). It is skipped if India is gone or the border is already settled.
- Both countries now share one pending, agreed or refused result, lasting 90 days while pending. This stops talks, refusal and combat from firing twice or out of order.
- Accepting the proposal, or accepting India's talks in the existing Sino-Indian event chain, applies the same settlement once: Aksai Chin goes to China if India holds it, both sides drop their claims on Aksai Chin and Arunachal Pradesh, and the "Border Talks are Successful" news fires. India's three refusal options and refusing China's proposal all mark the talks as refused for both and open India's Forward Policy.
- The Indian negotiation events now only fire while talks are actually pending.
- Strike a Deal Over the Contested Territories and Reissue a Treaty of Friendship now need an agreed boundary. Trigger A Border Conflict Over the Mac Mahon Line now needs a refused boundary, Chinese troops in Hotan, Indian troops in Aksai Chin and no border war already running there.
- Trigger A Border Conflict: if the clash is called off, both sides now get "The Himalayan Clash Is Called Off", which ends the conflict. Before, it fired an unrelated Indochina War event; win and loss outcomes are unchanged.
- India: Chinese Border Dispute could never be taken before. It is now open while China exists and the border is unsettled, and unlocks both the diplomatic and military paths.
- India: Attempt Diplomatic Effort and Implement Forward Policy are no longer mutually exclusive. Diplomacy closes once Forward Policy is done, and Forward Policy needs no pending or agreed talks, or a refusal if diplomacy was tried.
- India: Open Talks With China now only sends its offer when talks can open, and starts the shared pending result. It no longer uses the old opening events that handed over the disputed state early.

### Foreign relations
- Increase Ties with North Korea: the three stacked opinion modifiers, including one China gave itself, are replaced by an offer North Korea can accept at peace. Accepting gives +15 development progress to its controlled capital and marks cooperation for both countries; the focus is skipped if North Korea is gone or at war with China.
- Continue Soviet Weapon Imports: no longer creates 250 light tanks, 150 jets and 2,000 rifles from nothing. It now needs a living Soviet Union at peace with China that signed the 1950s friendship treaty or shares China's sphere, and asks it to send 500 infantry equipment and 50 light tank chassis once, from its own stock.
- Continue Soviet Weapon Imports is skipped when the Soviet Union isn't a valid partner, so the domestic production branch stays open.
- Lobby for UN Recognition for our Friends: the 50 political power is replaced by a real UN membership vote for the first eligible non-member of Algeria, Ghana or Somalia. The lobbying news now only fires with that vote, and the focus is skipped if UN voting is off or none of the three are eligible.
- Ten foreign focuses had their rewards split across two blocks. The partner's small opinion boost toward China now sits with the rest of the reward: The Albanian Satellite, Increase Ties with North Korea, Spread Anti-Revisionist Thought to Eastern Europe, Become the Champion of the Oppressed, Offer Pakistan Weapons and Loans, Subsidize the Vietcong, Increase Ties with the ANC, Aid the Indonesian Communists, Fund the Communist Party of Kampuchea and Infiltrate Indochina.

### Costs and AI
- The eight opening Cultural Revolution focuses, up to the Charter, now cost 4 points. Eight party meetings and purges cost 5, and both IXth Congresses cost 8. The tree's own focuses fall from 1,700 to 1,240 days at 5 days per point.
- New historical AI plan for 1960s China during a famine: it prioritises Total Failure of the Great Leap Forward, Try To Revert All Economic Changes, Dealing with the Famine, Ration the People and Import Wheat. Historical AI also strongly favours Import Wheat while the famine lasts.
- Historical AI weights Strike a Deal (agreed) or Trigger A Border Conflict (refused) at 5 to match the border result. Annex Aksai Chin and Liberate the Indian Peasantry are never picked by hand, since the battle outcome completes them.

### Tree swap
- The 1970 swap to the 1970s tree now keeps completed focuses, and only applies to China on one of the three 1960s trees. The 15 May 1970 cutoff is gone.
- If the Cultural Revolution is still running on this tree, the swap waits until it is curbed or the radical congress ends it. From 1971 it happens regardless.

### Descriptions and tooltips
- Removed 78 empty duplicate reward blocks across the shared branches. Real rewards were kept.
- Every one of the 124 focuses now has a two-sentence description.
- The Threat of Anarchy: its tooltip now names the Limit the Red Guards decision it unlocks.
- Try To Recover From Departure of PRC Advisors now shows that it removes the Soviet Technical Advisors spirit.
- Settle the Issue now shows its hidden requirement that the Sino-Soviet border isn't already settled.

### Later fix
- This commit accidentally made Import Wheat work only with the new famine system, so China could be stuck with the famine5 spirit from event prc.125 (1959). A later commit ("restore paths dropped by priority-tree audit") made Import Wheat accept and ease the old famine spirits again.

## USA_JFK_1960 (`a1149ebd93`)

This commit stops US foreign aid from handing out cash and makes every aid package check that the recipient still exists and is at peace with the USA. It also rebuilds Kennedy's domestic branch around Congress bills, 540-day programmes and development progress, and fixes the Korea, Vietnam and AI logic around it.

### Foreign aid
- All aid below now gets a civilian aid shipment in place of cash. The shipment lasts 180 days, does not stack with one already running, and only happens when the budget economy is on.
- Every focus below can only be taken while the recipient exists and is at peace with the USA. If the recipient is gone or at war with the USA, the focus is skipped.
- Increase Aid to the Republic of Korea: South Korea keeps 5,000 rifles, 500 M48 tanks, 50 jets and the opinion boost. The 250 cash grant is gone.
- Increase Aid to Taipei: Taiwan keeps 5,000 rifles, 500 M47 tanks, 150 jets and the opinion boost. The 250 cash grant is gone.
- Expand Aid to South Korea: South Korea keeps its military aid. The 250 cash grant is gone.
- Aid the Pahlavi Regime: Iran keeps 2,000 rifles and the opinion boost. The 150 cash grant is gone.
- Subsidize the Iranian Armed Forces: Iran keeps 500 M47 tanks and 50 jets. The 100 cash grant is gone.
- Saudi Aid: Saudi Arabia keeps 250 tanks, 25 jets and 2,000 rifles. The 150 cash grant is gone.
- Aid Oman: Oman keeps 250 tanks, 25 jets and 2,000 rifles. The 150 cash grant is gone.
- Arm Lon Nol: needs Lon Nol to be ruling a Cambodia at peace with the USA, both to take it and when it pays out. Cambodia keeps 150 tanks, 50 jets and 5,000 rifles, and the 200 cash grant is gone.
- Intervene in Cambodia: Cambodia keeps 5,000 rifles, 500 tanks and 50 jets. The 100 cash grant is gone.
- Increase Arms to the Hmong: Laos keeps 5,000 rifles, 500 tanks and 50 jets. The 100 cash grant is gone.
- Encourage Further Thai Intervention in South East Asia: Thailand keeps 5,000 rifles, 500 tanks and 50 jets. The 250 cash grant is gone.
- Tacit Support of South Africa: the opinion changes between the two countries stay. The 200 cash grant is gone.
- Aid Portugal Colonial Conflicts: Portugal keeps 5,000 rifles, 500 tanks and 50 jets. The 250 cash grant is gone.
- Increase Arms Sales to Saudi Arabia and Iran: each country gets its 150 tanks, 50 jets and 5,000 rifles only if it exists and is at peace with the USA. The USA no longer gets 300 cash back, and instead gains one strategic forces spending level if that budget is below its cap.
- Circumvent Rhodesian Embargo: a Rhodesia at peace with the USA gets the embargo-breach news event and a civilian aid shipment. The 100 cash grant and the offsite civilian factories (level 2) are gone, and the embargo stays in force.

### Kennedy's domestic agenda
- The Kennedy Administration: now costs 3 instead of 5 and gives 25 political power instead of 150. Its tooltip now explains that it opens the agenda and that Congress decides the bills.
- Area Redevelopment Act: now opens Increase the Minimum Wage, Invest in the Appalachian Region, Federal Transit Act and Roll back Steel Prices.
- Increase the Minimum Wage: no longer needs Betray Organized Crime. It now raises the workers' law to level 4 if it is lower, or says the wage floor is already met, in place of the 1,625-day wage spirit.
- Invest in the Appalachian Region: now only needs Area Redevelopment Act. Instead of instant building slots, factories and infrastructure in Charleston and Louisville, each gets 20 development progress if it is a US-held core below development 5, with one other eligible core as a fallback.
- Federal Transit Act: now only needs Area Redevelopment Act. Instead of one instant state infrastructure in every state, Massachusetts and Baltimore each get 20 development progress, with one other eligible core as a fallback.
- Roll back Steel Prices: now only needs Area Redevelopment Act. The steel resource research bonus (2 uses) is replaced by a 0.3 percentage point cut to the annual inflation rate.
- Fund the Apollo Program: now opens straight from The Kennedy Administration and costs 8 instead of 5. It keeps the Moon landing goal but gives one +2 space breakthrough instead of two.
- Food Stamp Act: if passed, it raises welfare spending by one level if below the cap. The permanent food stamp spirit, 100 political power and 1% stability are gone.

### Civil rights
- Deploy Troops to Ole Miss: now opens from The Kennedy Administration. It needs the USA to own and control the Mississippi Delta while segregation is still in force, and is skipped otherwise.
- Executive Order 11063: no longer needs the Migration and Refugee Assistance Act. It now reduces the segregation penalty by up to 0.5 points without going past zero. Before, it made the penalty worse.
- Civil Rights Act of 1964: now only needs Executive Order 11063, instead of Fund the Apollo Program and Roll back Steel Prices.
- Voting Rights Act: the Congress vote now only starts from its own Voting Rights flags. Before, Kennedy's Civil Rights bill also triggered it, so the two bills clashed. The Johnson focus still sets the flag.

### Congress bills
- Programme spirits from passed bills now last 540 days instead of being permanent. This covers Peace Corps, Area Redevelopment, Manpower Development and Training, Migration and Refugee Assistance, Foreign Assistance, Equal Pay and Drug Efficacy. Civil Rights stays the only new permanent spirit.
- Peace Corps, Area Redevelopment and Migration and Refugee Assistance no longer cost 0.5bn, 1.5bn and 0.5bn. Each now raises public services spending by one level if below the cap.
- Manpower Development and Training no longer costs 1bn and now raises education spending by one level if below the cap.
- Migration and Refugee Assistance keeps its immigration increase. Area Redevelopment keeps its +1 building slot in every state.
- The focuses for these bills now show what the bill will do if Congress passes it. The Congress result texts were updated to match.

### Korea and Vietnam
- The Korean DMZ Crisis: it was an empty focus. It now completes on its own once South Korea resolves the Blue House raid, whether the raid succeeded or failed, and says so in its tooltip.
- Fortify the Border: needs a South Korea at peace with the USA that still holds Seoul or Sokcho. Each of those states it holds gets one bunker queued for construction, instead of three built instantly.
- Approve Retaliatory Strikes: needs North Korea to hold at least one of Kaesong, Kangwon and Hwanghaebuk-do. Only the states it still owns and controls take the damage, and if none are left the focus shows that no strikes happen.
- The Gulf of Tonkin Incident: still opens from the dated event. If the event never fired and both Vietnams exist, it is skipped after 10 September 1964, and the tooltip explains this.
- Vietnamization: the requirement now says plainly that the Vietnam War must have begun.

### AI
- The Kennedy historical AI plan now only runs on the Kennedy tree and stops if the tree is swapped. It still stops after 20 January 1965.
- 13 either-or focus pairs now have equal base AI weights. With historical focus on, the historical choice is weighted x4 and the other x0.25. This covers the Korea, Vietnam, containment, outreach, MBT-70, bomber, Diem, PHOENIX and Castro choices.

### Descriptions
- Rewrote 46 English focus descriptions in a period voice, across the diplomatic, military, CIA and Kennedy domestic branches.
- Added a description for The CIA.

*Checked, no change needed: final rescan of all 172 focuses, focus icons for the six placeholder spots.*

## SOV_Beria_Malenkov — Soviet Union (`0c4abd5df5`)

Removed every flat cash charge from the Beria-Malenkov tree and paid projects out through the development budget, public services and state development instead. Foreign partners now have to exist, be at peace and agree through events before Soviet projects touch them, and the empty or WIP focuses got real outcomes.

### Soviet development budget
- Increase Agricultural Investments: no longer needs 300bn in the bank or charges 300bn on start. On completion it raises the Development Budget one level (up to level 4) and keeps its farm bonuses.
- 29 industry, transport and consumer projects no longer charge a fee (50bn to 1,000bn) when started, so cancelling no longer loses the money. Each now raises the Development Budget one level on completion (up to level 4) and keeps its other effects.
- That covers Transform Machine-Tractor-Stations, Invest in Cutting-Edge Sectors, Intensify Electronics Developments, Build-Up a Chemical Industry, Encourage Civilian Use for Computers, Create High-Quality Machine-Tools Production Lines, Heavily Support IT, Further Subsidy Pharmaceutical Companies, Build Petrochemical Plants in Baku and Create the Acron Group. It also covers Encourage Synthetized Fabric Innovations, Insert the Conglomerates in the Global Economy, Restart Public Works Projects, Increase Socialized Housing Capacities, Improve Inter-Oblast Highways, Connect the Caucasus Republics, Modernize Train Engines from Coal to Fuel, Expand Black Sea Shipyards, Lay Ground for a Baikal-Amur Mainline, Develop Public Transport in Central Asia, Develop the GAZ Group, Allow More Funds for Moskovitch, Encourage IZHMASH Truck Production, Modernize Automobile Factories, Begin International Market Research, Unlock Funds to Adjust Quality, Enhance Appliance Production, Create Subsidiaries in the Baltics and Develop Consumer Hubs.
- Encourage Synthetized Fabric Innovations: the three instant synthetic refinery grants (state 232 got two of them) are gone. States 232 and 798 each get +20 development progress once, if the USSR owns and controls them.
- Modernize Train Engines from Coal to Fuel: the 500bn start charge became a Development Budget step. State 239 also gets +15 development progress if Soviet owned and controlled, otherwise the Soviet capital gets it.
- Kickstart Oil Prospection: the oil tooltip that did nothing is gone. The first Soviet owned and controlled state of 403 or 249 gets +20 development progress; if neither qualifies, the Development Budget rises one level instead.
- Draft Huge Stimulus Package: was an empty focus and now costs 8 points instead of 4. It raises the Development Budget one level and gives the Soviet capital +15 development progress if owned and controlled.

### Consumer goods and tourism
- Develop State-Run Private Market Networks, Prevent Kulakism Resurgence, Promote Red Tourism, Develop Black Sea Resorts, Increase Skiing Capabilities in the Caucasus and Form Cruise Agencies Networks: no start fees. Each now raises Public Services one level on completion (up to level 20) and keeps its farm or tourism effects.
- The Great Consumer Goods Shift: Create Soviet Conglomerates is now a normal prerequisite, and the 500 political power requirement and cost are gone. War support loss drops from 25% to 3%, it raises Public Services one level (up to 20) and it keeps the +0.02 consumer goods share.
- One Family, One Car: the +10% stability, +150 political power and old consumer goods tweak are replaced by one automotive consumer industry capacity and +3% vehicle output.
- Create Joint Comecon Touristic Commissions: no longer shows WIP. The Soviet capital gets +5 Tourism Infrastructure if owned and controlled, and each eligible COMECON partner gains opinion of the USSR.

### Asian diplomacy
- Japanese Peace Treaty Compromise: was empty. If Japan exists and is at peace with the USSR it now fires the Japanese negotiation event jap_hatoyama.33 once, and Japan's existing event chain decides the outcome; it bypasses if Japan is gone or talks already started.
- Mediate for Peace in Indochina: the +100 political power and -5 world tension are gone. While the Indochina war is running it adds 50 de-escalation points to the existing Indochina struggle and records Soviet neutrality; it bypasses once the war is over.
- Fund Indochinese Development: the 1,500bn fee and the nine instant factories in the Vietnamese, Cambodian and Laotian capitals are gone. After the Indochina war ends, each of those countries that exists, is at peace and is in the Soviet sphere gets +10 development progress in its capital.
- Help Mongolian Agriculture: the 500bn fee and the farm complexes and water infrastructure in four Chinese states are gone. The Chinese capital now gets +10 development progress, only if the PRC exists, is in the Soviet sphere, is at peace with the USSR and holds its capital; otherwise the focus bypasses.
- Develop Chinese Cross-Border Infrastructure: the 500bn fee for no effect is gone. Under the same PRC conditions the Chinese capital gets +15 development progress, and the focus now follows Help Mongolian Agriculture instead of the Japanese peace treaty.
- Joint Soviet-US Korean Peninsula Civilian Development: the 2,000bn fee for no effect is gone, and the focus now follows Mediate for Peace in Indochina instead of the Japanese treaty. The USA is asked first (SOV_BERMAL.14), then North Korea (SOV_BERMAL.12); if both agree, the North Korean capital gets +15 development progress and all three record the accord.
- Fund Burmese Shipyards and Ports: the 1,000bn fee, the Soviet dockyard in state 408, dockyards on every Burmese coastal state and the two Burmese naval bases are gone. Burma is asked through SOV_BERMAL.13, and on acceptance both sides record the accord and Burma's capital gets +15 development progress.
- Renounce Chinese Border Claims: the 200 political power gift to China is gone. It now needs an existing PRC at peace with the USSR (bypass otherwise), gives mutual opinion between the two, and gives the USSR +1% stability and -2% war support.
- Propose a Fleet Limitation Treaty: no longer grants a permanent treaty spirit or -0.5 world tension on its own. Japan is asked through SOV_BERMAL.15, and if it accepts both countries get the Pacific naval treaty spirit for 730 days and the treaty stays open for 730 days; it bypasses if Japan is gone or at war with the USSR.
- Countries that later join the Pacific naval treaty through the existing decision now get the treaty spirit for 730 days instead of permanently. The existing leave decision is unchanged.

### Reparations and Germany
- Turn Reparations into Foreign Direct Investments: Romania and Hungary, if still paying, now have their reparations settled through the shared reparations system, and East Germany's are frozen the same way, so Soviet reparation income drops to match. Each settled country gets +15 development progress in its capital.
- Turn Reparations into Foreign Direct Investments also lost its three 500bn fees, the instant factories in states 79, 43 and 744, and the three office parks in random Soviet states.
- Propose an Unified Deutschemark Zone: was empty. It asks West Germany and then East Germany (SOV_BERMAL.10); if both agree, all three gain opinion of each other and record the accord, and a refusal gives nothing.
- The Deutschemark Unification decision now needs that accord, and both Germanys must exist and be at peace with the USSR.
- Propose Border Demilitarization Accords with West Germany: now needs the Deutschemark accord in place of Normalize Yugoslavian Relations, and bypasses if West Germany is gone, at war, or the currency talks failed. West Germany is asked through SOV_BERMAL.11; on acceptance both sides gain opinion and get a 180-day German Border Freeze spirit (-2% army spending).
- The Demilitarizing Germany decision now needs the border accord from that event.

### Eastern Europe projects
- Develop Black Sea Merchant Traffic: the 1,500bn fee is gone and it raises the Development Budget one level. Its dockyards and naval bases are now only built in states the USSR owns and controls.
- Increase Bulgarian Agricultural Capabilities: the 1,000bn fee is gone. It needs Bulgaria to exist, be at peace and be in the Soviet sphere (bypass otherwise), then raises the Development Budget one level and adds farm complexes in states Bulgaria controls.
- Finance Polish Conglomerates, Fuel a Hungarian Civil Aviation Giant, Create a Joint Czech-Soviet Automobile Venture and Develop East German Chemical Industry: the 500bn Soviet fee and 250bn partner fee are gone. Each needs its partner to exist, be at peace and be in the Soviet sphere (bypass otherwise), then raises the Development Budget one level.
- On those four, the partner's first Champion spirit now lasts 730 days instead of forever. The Hungarian and Czech factory grants now happen on completion and only in a state the partner owns and controls (Hungary's used to be built at start).
- Form an Industrial Electronics R&D Hub: the 500bn Soviet fee and 100bn fees on six satellites are gone, and it raises the Development Budget one level. Each eligible partner's second Champion tier lasts 730 days and replaces its first tier.
- Form an Industrial Electronics R&D Hub now shows the Czech automobile and East German chemical focuses as real prerequisites, next to the existing Hungarian one.
- Develop a Paris-Berlin-Warsaw Railway: the 1,000bn fee and the 13 instant infrastructure grants are gone. It raises the Development Budget one level, and each of the 13 states gets +10 development progress if its owner is in the Pan-European union and controls it.

### Politics and military
- XXth Congress of the CPSU: still completed by the Stalin transition event. It now costs 0, cannot be picked by hand, and bypasses once the Congress has happened.
- Purge Hardliners Middle-Members: no longer needs or spends 300 political power. It now cuts the party apparatus contribution to stability by 2 points and stability by 1%.
- Decide Zhukov's Fate: was empty and now fires SOV_BERMAL.20. Keep Zhukov for +10 army experience, or remove him (if recruited) and take a 365-day cabinet review spirit with -5% political power gain.
- Escalate into Full Scale Purge: no longer shows WIP. It now cuts corruption by 2 points and stability by 3%, with English text explaining the purge.

### Descriptions and UI
- Wrote two-sentence English descriptions for all 134 focuses in the tree, including the Congress marker and the purge.
- Normalize Yugoslavian Relations: its hidden 5% Soviet stability loss now has a tooltip saying so.
- Added tooltips for the new budget, public services, development and partner checks.

*Checked, no change needed: Household Well-Being Committee icon (it exists).*

### Later fix
- This commit accidentally stopped Turn Reparations into Foreign Direct Investments from removing Hungary's soviet_reparations spirits and East Germany's war_reparations spirit. A later commit ("restore paths dropped by priority-tree audit") put those removals back.

## FRA_1950s — France (`88f730fda7`)

This commit applies the audit fixes to the French 1950s tree. It removes cash rewards in favour of policy steps and development progress, adds guards and consent events to foreign deals, and moves the switch to the 1960s tree to the Fifth Republic.

### Fifth Republic and the 1960s tree
- The referendum event ALG_Comp.7 now proclaims the Fifth Republic once. It swaps the A Fragmented National Assembly spirit for Fifth Republic Stabilization (+3% political power).
- A monthly check from 1 January 1960 moves a non-communist France that has proclaimed the Fifth Republic to the 1960s tree. It removes War Exhaustion and keeps completed focuses.
- Education Reform: now only raises education spending. Before, it loaded the 1960s tree directly and removed War Exhaustion.
- Promulgate the New Constitution: now follows Call back De Gaulle instead of the Tripartite Directorate and colonial referendum focuses. It needs de Gaulle's return and a date from 1958, is skipped if the Republic is already proclaimed, and its tooltip explains the 1960 handoff.
- France now starts with four real spirits: Housing Crisis, Monnet Plan, A Fragmented National Assembly (-5% political power) and Freight Reconstruction (-5% infrastructure repair speed).

### Economy
- Form Anti-Gangs Police: the 100 cash cost is replaced by one step up in police spending.
- End Rationing System: the 150 cash reward is gone. It now removes the rationing spirit if France has it.
- Pass Fiscal Reforms: the 25 cash reward is replaced by a higher upper tax rate.
- Solve the Housing Crisis: the 200 cash cost is gone. Housing Crisis becomes Housing Reconstruction (+5% public services spending), and one metropolitan state gets 20 development progress.
- Implement National Rail Electrification: Freight Reconstruction now becomes Rail Modernization (+5% infrastructure repair speed).
- Subsidize Sidelor Creation: three instant steel plants and the 100 cash cost are replaced by 20 development in Lorraine, or another metropolitan state if Lorraine is not French. It also raises services spending one step.
- Empower Trade Unions: labour policy now goes to level 6 if lower, and the economy steps toward planning. The 100 cash cost and the State Directed Economy step are gone.
- Favorize Employers: now cuts the lower income tax rate and steps toward the market. The Free Market idea and 100 cash reward are gone.
- Propose Rearmament Policy, Create a Manpower Reclassification Fund and Extend Welfare: their cash costs (100, 25 and 150) are removed. Their army, services, welfare and war-exhaustion effects stay.
- Scholarship Subsidies for Private School: the 50 cash cost is replaced by higher education spending. The school reform spirit stays.
- Natural Gas of Lacq Exploitation: 25 oil, two power plants and the 150 cash cost are replaced by 20 development in state 19 (Lacq), or another metropolitan state.
- Tigne Hydroelectric Dam: two power plants and the 100 cash cost are replaced by 20 development in state 21. It also builds water infrastructure there only if a slot is free.
- Donzere Dam: one power plant and the 25 cash cost are replaced by 20 development in state 32, plus water infrastructure if a slot is free. Both dams fall back to another metropolitan state.
- Nuclear Five Year Plan: the research bonus is now one 50% use instead of two 80% uses. Inflation and the 250 cash cost are replaced by a step up in strategic forces spending.
- First Moselle Channelization: builds one water infrastructure in Lorraine if French and a slot is free. Otherwise one metropolitan state gets 15 development, and the 50 cash cost is gone.
- Economic Centralization of the Government: 150 cash and a 150 domestic loan are replaced by a step toward planning.
- Full Government Economic Power: the 150 cash reward is replaced by a step toward public ownership. It no longer requires Donzere Dam.
- Economic Recovery Plan: 75 cash and a 75 domestic loan are replaced by one step up in development spending, up to level 4.
- Plan Courant of construction of Low Income Housing: three infrastructure builds and the 150 cash cost are replaced by 20 development in one metropolitan state and one services step.
- Finances Revision Decree: the 150 cash reward is replaced by a higher corporate tax.
- Austerity Measures: the 100 cash reward is gone. It still lowers welfare, within the existing floor.
- Pinay Rueff Economic Plan: now cuts inflation by one point. Before, it raised inflation and gave 100 cash.

### Colonies and Algeria
- Fund Overseas Development: an offsite factory in every subject and the cash cost are replaced by 15 development in one African subject capital.
- Modernize the African Territories: factories across every African subject and the 5 cash cost are replaced by 15 development in one African subject capital and one services step. Both programmes are skipped if no capital qualifies.
- Grant Independence to Tunisia: Tunisia is only freed if it is still a French subject, and the focus is skipped otherwise. Cost drops to 5 and the 100 cash reward is gone.
- Begin Plan Hirsch: the 200 cash cost is removed. Services spending and the African balance-of-power shift stay.
- Rationing of Gasoline: the stability loss, war support gain and 25 cash cost are removed. The 210-day Fuel Rationing spirit stays.
- Play on both sides: each Algerian side at peace with France now gets 500 infantry equipment instead of 5,000. The cash reward is gone, and the focus is skipped if neither side exists at peace.
- Call for UN Police Action: needs Algeria's rebel state (ALE) to exist before it queues the UN action, and is skipped otherwise. Cost drops from 11.6 to 4.
- Prepare for Decolonization: now follows either Cameroon focus (Okala government or upholding French rule). It gives Cameroon 100 autonomy only if Cameroon still exists as a French subject, and costs 4.
- The Sakiet Sidi Youssef bombing event fra_crisis.2 now fires only between 8 and 28 February 1958, only if Tunisia exists and only once. The prime-minister event that schedules it also checks Tunisia exists.

### Suez and Indochina
- Confront the Suez Crisis: needs an active crisis and a living Egypt, and is skipped once the crisis is over. The 100 political power reward is gone and the cost drops to 4.
- End Hostilities with Egypt: signs white peace only if France is at war with Egypt.
- Victoire: now only completes after the allied canal settlement option (suez.18.b), which sets a new marker. The other Suez outcomes keep their own branches.
- Support Kampuchea and Laos: before the Indochina settlement, each peaceful Cambodia or Laos holding its own capital gets 15 development, and France gains pro-French diplomatic points once. Before, both got cash and an arms factory regardless.
- Invest in Malayan Reconstruction: Malaya now gets event FRA_FP.201 and can accept or refuse. Accepting gives its capital 20 development and records consent in both countries, replacing the 5 cash cost and an instant office park.
- Malaya gets a one-time decision to acknowledge accepted French aid, which raises its opinion of France.
- The Geneva Peace Conference and its outcome focuses: ten generic "completed by event" tooltips now say which outcome completes each one.
- Deal with the Government in Saigon and Seek Diem's Removal: now mutually exclusive. The Saigon focus explains its event effect.
- Seek Diem's Removal: needs a living Vietnam that has not had a French-backed coup. It doubles the AI chance that the US event backs the French when Washington asks.
- Marcoule Nuclear Reactor: now follows The 1958 Crisis. It builds one reactor in Languedoc if French with a free slot, or gives a 25% reactor research bonus.

### Europe and NATO
- All four ballots (ECSC, EDC, EPC and EEC) now start when the focus completes, not when it is selected. A focus can't start while another ballot runs, and old ballot type flags are cleared before a new one and after a timeout.
- Ratify the Treaty of Paris: cost drops from 11 to 4.
- Sign the Treaty of Rome: needs a formed ECSC.
- Propose Saarbrucken for EPC Seat: needs a formed EPC and Saarland existing, with the Saar owned by Saarland or held by France. The Saar settlement is only set once Saarland owns it.
- Settle the European Defense Community Question: a tooltip now explains its hidden parliamentary follow-up.
- Ratify the Atlantic Pact: costs 4 instead of 12.8, is skipped if France is already in NATO, and only joins NATO if France is not a member.

### Foreign aid and military
- Ask For American Financial Help: a peaceful US now gets event FRA_FP.200 and decides on a $5 billion loan over ten years at 2%. France records acceptance or refusal, and the 100 cash reward is gone.
- Ask For American Financial Help: no longer fires the Tunisia bombing event when selected. It no longer needs the transport, M47 and destroyer focuses, and costs 4 instead of 6.6.
- Continue the Barjot Plan, A Less Ambitious Plan and Build New Destroyers: the 800, 400 and 700 cash costs are removed. Full Barjot and destroyers each raise navy spending one step.
- Reception of US Materials, Reception of M46 Patton, Reception of the M47 Patton, US Liaison Officers, Lend American Aircrafts and American Thunderjets: now need a peaceful US and deliver only while it is. Their cash costs and duplicate US opinion gains are removed.
- Reception of the M47 Patton: delivers 200 tanks instead of 856.
- Dassault Ouragan: the cash cost and US opinion gain are replaced by one step of air spending. It stays a French aircraft.
- Transports Planes for Indochina: the better batch now depends only on France's transport research, and the cash costs are gone. It stays French production.
- Increase Military Service Time: now follows Propose Rearmament Policy instead of rail electrification. The Pakistani national strikes spirit is removed, and conscription and war exhaustion stay.

### Costs, AI and text
- Focus costs lowered: The Quai d'Orsay and Review the Far Eastern Commitments from 7 to 4.
- AI forks now use normal weights, with historical choices five times more likely and ahistorical ones a quarter as likely.
- 121 empty focus descriptions now have English text, and 151 empty duplicate reward blocks are removed.
- Seven focus requirements now show readable tooltips: Suez, Recognize the People's Republic, Economic Cooperation with Nanking, Algerian Compromise, Form the Western European Union, Ratification of the EDC Treaty and Military Assistance Program.
- Accord Autonomy to Tunisia and Transports Planes for Indochina: their inline tooltip text is now localized.

*Checked, no change needed: West German Schuman and EDC focuses already read the French ECSC and EDC outcomes.*

### Later fix
- This commit made the move to the 1960s tree depend only on the Fifth Republic being proclaimed, so a France that refused de Gaulle got stuck in the 1950s tree. The later commit "restore paths dropped by priority-tree audit" fixed it: Education Reform without de Gaulle also triggers the move again.

## WGR_Adenauer_49 — West Germany, 1949 (`ad1f94a3d5`)

Audit pass on the 1949 Adenauer tree for West Germany. It makes the 1953 election always fire, gates foreign focuses on the partner country existing and being at peace, swaps flat cash rewards for economy-system rewards, and evens out focus costs.

### 1953 election
- Prepare for the 1953 Federal Election: now opens from 16 August 1953 instead of 6 September, and its reward starts the ballot (WGRElection.2) at once instead of 3 days later. It is unavailable once the ballot has started and is bypassed once the election is decided.
- A new West German daily check starts the ballot from 7 September 1953 if the preparation focus has not. It only runs on the Adenauer 1949 tree and never fires a second ballot.
- The ballot event now clears the old coalition and SPD talks markers itself, so either route resets them the same way. Both outcomes mark the election as decided.
- The SPD win option is now open to a non-CDU government on the Adenauer 1949 tree. Before, it needed a focus from the Schumacher tree.

### Coalition and SPD concessions
- Form a Coalition With the FDP and DP: the tooltip now explains that the FDP and DP must both agree, and that SPD talks must be finished or skipped.
- Convert Currency in West Berlin to Deutschemark, Form the Federal Civil Order Service, Merge Regional Radio Into the Federal ARD and Found the Federal Insurance Agency for Salaried Employees: all four now bypass when SPD talks were skipped or ended without concessions. Before, they only bypassed when talks were skipped, so a deal without concessions locked them.
- Those four focuses now explain the SPD concessions requirement in their tooltip. The old bypass note was removed from their rewards.
- Convert Currency in West Berlin to Deutschemark: now also needs West Berlin (state 742) and is bypassed if it is lost. It cuts annual inflation by 0.25 points instead of giving 5 money and a tax cut.
- Merge Regional Radio Into the Federal ARD: raises the media policy to level 4 (regulated free press) if it is lower. Before, it just took one step up.
- Found the Federal Insurance Agency for Salaried Employees: raises welfare one step if it is below level 20. The 5 money cost and 1% stability were removed.
- Issue the Adenauer Decree: the anti-communist campaign requirement now has a readable tooltip.

### Europe and the Schuman Plan
- Debate the Schuman Plan: now needs France to exist, be at peace with West Germany and have formed the European Coal and Steel Community. Before, it checked a French focus; it is now bypassed if France is gone.
- Event Adenauer49.8: accepting the Schuman Plan now records that choice, and postponing clears it. Both options still complete their focus.
- Establish the European Coal and Steel Community (the Council of Europe vote): can now follow straight from the Schuman debate if France no longer exists. Otherwise it still needs one of the two Schuman responses.
- Support the European Defense Community Treaty: now needs France at peace, the EDC ratified by France and the Schuman Plan accepted. Older saves with Join the Agreement with France done also count. It is bypassed if France is gone or the French parliament refused the EDC.
- Sign the Bonn-Paris Conventions: the reward now shows that the follow-up event arrives after 15 days. The timing and the NATO decision are unchanged.

### Allied relations, debt and aid
- Join the International Monetary Fund: gives 5 credit rating progress instead of a hidden 10 money. The Wirtschaftswunder boost stays.
- Receive Last Marshall Plan Payments: now needs a living United States at peace with West Germany and is bypassed if it is gone. It gives 20 development progress in the capital instead of an offsite factory and 300 money.
- Sign the London Debt Agreement: forgives half of West Germany's debt to each surviving creditor among the USA, UK, Netherlands and Switzerland, then gives 5 credit rating progress. The 50 money cost was removed.
- London debt event eng.9: the UK's acceptance is now the only thing that completes the focus, and it records the agreement. If the agreement or the old reorganized debt spirit is already in place, the focus is bypassed and relief is not given twice.
- Join the Council of Europe (UNESCO membership): now adds a 365-day UNESCO Educational Exchange spirit with +2% research sharing per country. The opinion boosts from 12 European countries and the 5 money cost were removed, and the focus is bypassed once membership is recorded.

### Israel and reparations
- Sign a Reparations Agreement with Israel: now needs Israel to exist and be at peace with West Germany, from 1952. It is bypassed if Israel is gone.
- Sign the Luxembourg Agreement: has the same Israel check and bypass, and still fires news event Adenauer49.142. It raises public services one step if below level 20 instead of costing 10 money.
- Focus on Apologies and Compensation: lowers corruption by 1 point and raises public services one step if below level 20. The 20 money cost, 50 political power cost and 4% stability were removed.

### Soviet Union and East Germany
- React to the Stalin Notes: now needs a living Soviet Union at peace with West Germany that has issued the note, with a tooltip saying so. It is bypassed if the Soviet Union is gone.
- Unanimously Reject the Soviets and Consider Soviet Proposals: can no longer be picked by hand. Only the event Adenauer49.14 completes one of them.
- Declare the East German Uprising as National Holiday: now needs East Germany to have had the Berlin uprising and is bypassed if East Germany is gone. Both medium opinion penalties stay; the CDU popularity gain inside East Germany was removed.
- Stop Supplying Coal to East Germany: the free synthetic refinery was removed. The event and the opinion penalties now only apply to a living East Germany at peace with West Germany.
- Event Adenauer49.33: East Germany now records that coal supply was suspended. The Transit Agreement focus in the later West German tree clears that record and gives a small opinion boost both ways.

### Economy and spirits
- Incorporate Mauser Workers into Heckler and Koch: the free civilian factory in Württemberg-Hohenzollern was removed. It now takes one step towards a market economy and keeps the one-use 25% industry research bonus.
- Form the Deutsche Bundesbahn: raises public services one step if below level 20, and the 8 money cost was removed. The railway from Württemberg-Hohenzollern to Nordrhein is built only if West Germany controls both, otherwise the capital gets 10 development progress.
- Disorganized Navy: now a 730-day spirit from the 1949 start instead of permanent.
- Dealing with Denazification: Anti Nazi Sentiment now lasts 365 days instead of being permanent. The denazification decisions and Ex-Nazi Influence work as before.

### Costs and descriptions
- Twelve focuses now cost 4: Debate the Schuman Plan, The Rearmament Debate, Sign the Bonn-Paris Conventions, Join the Council of Europe (UNESCO), React to the Stalin Notes, Form a Coalition With the FDP and DP, Decide on a Provisional Capital for the FRG, Debate the Petersberg Agreement, Start a New Decade with a New Germany, The Globke Scandal, Dealing with the Landsberg Prisoners and Prepare for the 1953 Federal Election. They were 3, 5, 6 or 7 before.
- Rewrote six descriptions as two plain sentences each: Form the Ministry of Foreign Affairs, the Council of Europe vote, Conduct Visits to Italy and the UK, Sign a Reparations Agreement with Israel, Issue the Adenauer Decree and Pass Regulations on Mining and Steel Companies. The Council of Europe and Adenauer Decree texts now describe those focuses instead of the Schuman Plan and a generic decree.
- Added readable requirement tooltips for the Schuman, EDC, Israel, Luxembourg, Marshall Plan, Stalin Notes, East German uprising and election focuses, plus a tooltip listing the London debt relief.

## KOR_60s — South Korea (`ddfaa96678`)

South Korea's 1960s tree now runs its revolutions, coup and elections from events instead of random rolls and hand-picked foci. Foreign aid and diplomacy foci now ask the other country, construction rewards became development and policy steps, and every focus got a written description.

### Elections
- The 1963, 1967 and 1971 presidential elections no longer fire from the random election pool. A monthly check now runs them in order, after 14 October 1963, 2 May 1967 and 26 April 1971, and never on a 1980 start.
- Elections no longer need the historical flag or a one-month date window. Each needs Third Republic of Korea done and the previous election settled.
- Each result now completes its election heading and the winner's focus, and records the election as settled.
- 1963 and 1967: added a Yun Posun win, which makes him leader under Liberal Conservatism and ends the historical route. 1971 keeps the Park and Kim Dae-jung outcomes.
- 1971: a Park win no longer recreates Park as leader if he already won in 1967.
- Historical AI picks Park in all three elections.
- New descriptions for the three election events and the Yun Posun option text.

### April Revolution and May 16 Coup
- The monthly check now starts the April Revolution events after 15 March 1960 and the May 16 Coup event after 16 May 1961, on the historical route. These events now only fire for a Korea on this tree.
- April Revolution: can no longer be picked by hand. The kor.419.7 outcome that appoints Ho Chong completes it and now sends the korea.47 news event. The focus lost its 150 political power, Yun Posun leader and government change, and shows a tooltip about Ho Chong instead.
- The May 16 Coup: can no longer be picked by hand. The historical Chang Do-yong outcome of kor.516.1 completes it. The countercoup outcomes do not, and historical AI never picks them.
- The May 16 Coup: no longer creates a junta Park leader or changes the government. It still removes Rights for the People.
- Third Republic of Korea: now requires The May 16 Coup as a prerequisite and costs 5 instead of 10. It lost its 150 political power.
- Third Republic of Korea: Park now takes power through his existing character, with the Democratic Republican Party government, only on the historical route.

### 1980 bookmark
- Starting in 1980 now marks the 1963, 1967 and 1971 elections as already held, with Park winning each. It does not replay their government changes.

### Vietnam
- The Vietnam War: can no longer be picked by hand. It is bypassed after 1963 once South Vietnam is at war with North Vietnam, or if either country is gone.
- Send Advisors to Vietnam: needs South Vietnam at war with North Vietnam, and now sends Saigon an offer. If accepted, South Vietnam gets Korean Advisors for 365 days. Before, it got the advisers forever and 50,000 manpower taken from Korea.
- Enter the Vietnam War: now needs Saigon to have accepted the advisers and the war to still be going.
- Further American Aid: now asks the USA for an aid shipment instead of building one civilian and two military factories. It is bypassed if the USA is gone or hostile, or the Vietnam War is over.
- Stay Out of Vietnam: now gives only a small US opinion penalty toward Korea. Before, it gave large opinion penalties both ways.

### DMZ and Blue House Raid
- Korean Border Clashes: can no longer be picked by hand. It completes when the DMZ incident happens, and is hidden on a 1980 start or when North Korea is gone and no incident took place.
- The Blue House Raid: now completes when the raid succeeds or fails. Before, it waited on a North Korean focus whose name was never confirmed.
- The raid branch is hidden on a 1980 start, or when North Korea is gone and the raid never happened.
- Park Assassinated and Failure of the Raid: now show readable conditions for a successful or failed raid.
- The Second Korean War, Diplomatic Protests, Escalate the Conflict, Invade North Korea and Execute a Counter Raid now need North Korea to exist.

### Economy
- The First Five Year Plan: no longer needs Establish the KCIA. It gives 20 development progress in the capital, or a Korean core if the capital is lost, instead of three civilian factories. It still unlocks the export-led strategy.
- Electrification Campaign: builds one fossil power plant in a Korean core with room, or gives 15 development progress in the capital. Before, it built a civilian factory and six levels of infrastructure.
- Establish Electronics Industry: gives 2 electronics capacity and 2% output instead of three buildings and office parks. The electronics drive now lasts 730 days instead of 1825.
- New Village Movement: gives 15 development progress to a Korean core outside the capital, or the capital if none. Before, it built a civilian factory and six levels of infrastructure.
- Support the Low Classes: raises the welfare rate if it is below 20, otherwise shows a tooltip that welfare is capped. Before, it built three civilian factories.
- Embrace the Free Markets: now takes one step towards the market instead of building three civilian factories. It keeps its alternate election prerequisite.
- Begin Economic Liberalization and Support Free Trade: now take a step towards the market instead of adding the capitalism and free trade spirits.
- Rights for Labour Unions: raises the workers policy to level 5 if it is lower, instead of adding a labor unions spirit.
- Rise of the Chaebols: now replaces National Corporations with Chaebols, or adds Chaebols if Korea has neither, and never duplicates them.
- German Economic Ties: needs West Germany to exist and be at peace with Korea, and now sends Bonn a proposal. If accepted, both sides gain a small opinion boost and Korea gets National Corporations if it has neither spirit. It is bypassed if West Germany is gone or at war.

### Politics and spirits
- Establish the KCIA, Announce Martial Law and Increasing Academic Competition: their spirits now last 365 days instead of forever.
- Liberalize Society and Liberal Reform: no longer add Rights for the People a second time.
- Reduce Political Tensions: gives 4% stability and 2 National Assembly seats instead of 15% stability and 150 political power.

### Japan
- Normalize Relations with Japan: needs Japan to exist and be at peace with Korea, and now sends Tokyo a proposal. If accepted, both countries record normal relations and gain a small opinion boost. Before, it gave large opinion boosts both ways.
- Normalize Relations with Japan is bypassed if Japan already normalized relations through its own event jap_rework.8.
- Japanese Economic Investments and Accept Japanese Foreign Aid now need normal relations with Japan and peace with it.

### AI
- The historical focus list moved into a 1960s historical strategy plan that runs only on this tree with historical focus on. April Revolution and The May 16 Coup left the list, since events complete them now.
- Historical AI now favors Send Advisors to Vietnam, Defensive Priorities and Diplomatic Protests. It avoids Stay Out of Vietnam while the war is on, Escalate the Conflict and Execute a Counter Raid.

### Descriptions and UI
- Wrote two-sentence English descriptions for 87 Korean foci and the 20 shared American Alignment foci.
- Moved Further Education Reforms, American Aid, American Economic Investments and Export Driven Industrialization so they no longer sit on top of shared American Alignment foci.
- Removed 20 empty reward blocks from the shared American Alignment branch. Their rewards are unchanged.
- Added readable tooltips for the DMZ, raid, Vietnam consent and Japan normalization conditions.
- Added event text for the new Saigon, Washington, Tokyo and Bonn requests.

*Checked, no change needed: election completion check, exclusive-pair weight check, DMZ and Blue House marker check.*

## PRC_National_Focus — People's Republic of China, 1949 (`a5fc41798a`)

Fixes the 1950s PRC tree across its civil-war ending, Soviet alignment, foreign aid, Great Leap Forward and government branches. Most free cash is gone and so are the empty rewards. Aid and access now need the other country to agree, and many requirements now show in-game tooltips.

### Tree transitions and AI
- 1960 tree swap: PRC now checks each month after 1960 and only moves to the 1960s tree once the Chinese Civil War has ended or an armistice is signed. The Soviet-victory branch still loads the Soviet 1960s tree, and completed focuses carry over on both paths.
- 1970 reset: the 1970 tree reset for PRC now also needs the civil war to be over or an armistice in place.
- AI plans: both historical PRC strategy plans now only run on this tree. The civil-war plan's focus list now uses two focuses that exist here, Lessons from Three Major Campaigns and Localization of Soviet Design, in place of 11 focus names from an older tree.

### Soviet alignment and the USSR
- Leighton Stuart event (prc.49): a new option keeps a channel open with Washington and completes Keep in Touch with the USA (the AI never picks it). A third option appears if the USSR or USA is gone or at war with China, and the Soviet option needs a living USSR at peace with China.
- Keep in Touch with the USA: before, it could never be taken. It now needs the Washington choice and a USA at peace with China.
- prc.51: now only completes Lean to Soviet Side if no alignment has been picked yet and the USSR exists at peace with China.
- Sino-Soviet Treaty of Friendship Alliance and Mutual Assistance: no longer gives 100 PP and 0.15 balance of power on its own. It sends the USSR a treaty request (prc.306), and acceptance adds 0.15 Sino-Soviet balance of power and puts China in the Soviet sphere. Refusal is recorded, and the focus needs a USSR at peace with China and is skipped if the USSR is gone.
- Chairman Khrushchev, Chairman Beria and Chairman Marinkov: these no longer need specific Soviet focuses. They only need that leader ruling the USSR, and they, along with The Continuation of Stalin's Policy, now need a living USSR.
- Chairman Beria and Chairman Marinkov: each now gives 25 PP if that leader still rules the USSR when the focus completes.
- The Continuation of Stalin's Policy: gives 25 PP and a short outcome tooltip if Kaganovich rules, or Stalin still rules after 1 October 1953.
- Chairman Khrushchev and Denounce the Beria Coup: the Sino-Soviet Alienation modifier now only applies if the USSR accepted the treaty.
- The Twentieth Congress of CPSU: before, it could never be taken. It now opens after 24 February 1956 with a living USSR, swaps the friendship modifier for the Congress modifier only if the treaty was accepted, and is skipped if the USSR is gone.
- Respond to Polish And Hungarian Events: before, it could never be taken. It now opens after 23 October 1956 if the USSR and Poland or Hungary exist, adds its modifier only after an accepted treaty, and is skipped otherwise.
- Promote members of the Soviet faction: now gives a small mutual opinion boost with the USSR. It needs a USSR at peace with China and is skipped if the USSR is gone.

### Tibet, Xinjiang and Taiwan
- Send Aid to Tibet: no longer costs 5 money or gives Tibet stability directly. Tibet now gets a consent event (prc.301), and acceptance gives Tibet's capital 15 development and Tibet 5% stability, then fires China's follow-up event prc.66. The focus needs Tibet at peace with China and is skipped if Tibet is gone.
- Merge the Communist Party of Tibet into CPC: now gives 10 development to Tibet's capital if Tibet is still China's subject and controls its capital. It needs Tibet as a subject and is skipped if that is no longer true.
- Retain Three Districts Revolution Government: now needs peace with Sinkiang, and its effects only run if Sinkiang still exists as a peaceful neighbour. It is skipped if Sinkiang is gone or no longer borders China.
- Incorporate Three Districts Revolution Government into China: same peace, neighbour and skip rules, and the 5 money cost is removed. Annexation now also gives 15 development to Urumqi (617), or Kashgar (619) if Urumqi is not available.
- Strengthen the Defence of the Southeast Coast, Step up Socialist Propaganda for Taiwan and Support for the Communist Party of Taiwan: the money costs are removed. The two Taiwan contact focuses now need the Republic of China to exist and are skipped if it is gone.
- Send Spies to Infiltrate Taiwan: renamed Taiwan Liaison and its money cost is removed. It now gives 10 development to East Hunan (602) if China controls it, needs the Republic of China to exist, and is skipped otherwise.
- Launch the Taiwan Campaign: now hidden after the failed Battle of Kinmen. Before, a second branch rule overrode that check, so the post-Kinmen alternative could not take its slot.

### Founding, party and policies
- Foundation of the People's Republic of China: keeps its announcement and flag, and now shows what it sets up.
- Follow-up proclamation focus (same name): cost drops from 14 to 4 and it needs the proclamation first. It now gives 10 development to the capital. Before, it only showed a tag change, an event and 100 PP that never happened.
- Manage the Foreign Media System: now moves the media law to level 1 with the shared media law swap, which shows its own tooltip. The foreign imperialist step is kept.
- Consolidate Party Organisations and Transform the Intellectuals: their spirits now last 540 days instead of forever.
- Elevate the Status of Workers: now raises the workers policy one level, up to level 4, with the shared policy swap. The class effects are kept, and it no longer stacks two workers spirits.
- Promote Cater Conservancy Construction: still unlocks the water conservancy decision. The decision now builds 1 level of water infrastructure in the chosen state, or gives 12 development if there is no room. It only targets states China owns and controls, and the focus no longer shows an economic recovery spirit swap it never applied.

### Economy and money
- Launch the First Five-years Plan: no longer gives a research slot. It raises the development policy by one step if it is below 4, and its missions, cooldowns and projects are unchanged.
- First Five-Year Plan projects: 13 money charges are removed. These were Develop the Frontier Areas (20), Expand Infrastructure Construction in Mainland (8), Construct Synthetic Rubber Plants (15), Invest in Heavy Industry (22), Constructe Thermal Power Plants (20), Construct Chemical Plants (9), and 12 each for Iron And Steel, Non-ferrous Metal Smelting, Oil Refineries, First Automobile Works and Aircraft Plants. Independent Military Material Enterprises (6) and Increase Food Production (5) also lose their charges.
- Increase the Proportion of Light Industrial Construction: now gives 10 development to one controlled core state. It is skipped if no state qualifies.
- Reform Uyghur Mosques and Organize the Mandatory Procurement of Agricultural Products: the money effects are removed, and the other effects are unchanged.
- Deploy Cadres to the South China: the 1.5 money cost is removed.
- Implement Graded-wage System: the 10 money cost is replaced with a 2% cut to corruption.
- Keep Ration System: the money gain is replaced with one welfare step, if welfare is below 20.
- Establish Unified Purchase and Sales System: the money gain is replaced with one step towards public ownership.
- Renminbi Currency Reform: the money gain is replaced with a 0.5 cut to the inflation rate.

### Foreign aid and Korea
- Aid to the People Republic of Mongolia, Support Nasser Regime and Economic Aid to CPV: the money costs are removed. Each now sends a one-time aid offer to Mongolia, Egypt or Vietnam, and acceptance gives the recipient's capital 10 development. Economic Aid to CPV also loses the 10 money it gave Vietnam and keeps its 100 PP.
- Promote Relations with Indochina: the 5 money cost, 40 PP and opinion with Cambodia and Laos are gone. While the Indochina War is on, China adds communist diplomatic points there. Once it is over, China and Vietnam get a small mutual opinion boost, and the focus needs Vietnam to exist.
- Prepare to Intervene in Korean War: no longer takes North Korean military access for free. North Korea gets a request (prc.307), and acceptance grants access and allows the existing volunteers to North Korea option. A refusal is recorded, and the focus is skipped if either Korea is gone, or if the Koreas are not at war after 1953.
- Send Economic Aid to the DPRK: the 10 money cost is removed. North Korea gets a one-time aid offer, and acceptance gives its capital 10 development.
- Enhance All-round Cooperation with DPRK, Ease Relations with RoK and Maintain Friendly Relations with DPRK: the money costs and money gains are removed. Each now gives China a small opinion boost toward North or South Korea if that country exists at peace with China.
- Reach border treaties with neighboring countries: before, it did nothing. It now offers a non-aggression pact to one random neighbour at peace with China (prc.308), and only acceptance creates the pact. It is skipped if no neighbour qualifies.

### Great Leap Forward
- Assault Procurement of Grain Movement: now needs either Prioritise Urban Food Supply or Campaign Against Concealment of Property And Private Division. Before, it needed both, and the two exclude each other, so it could never be reached. The Great Leap reward is kept.
- Take Back Wrong Support of Science: now lowers famine risk with the shared famine effect and tooltip.
- Keep Leaping Forward: now gives 15 development to one controlled core state and raises famine risk.
- Rectification Work of Commune: now lowers famine risk once.
- End Overheating Status: now cuts Great Leap overreach by 5, never below zero, with a visible tooltip. Famine relief is left to the commune review.
- Consolidate Communal Canteens: now raises famine risk, and both prerequisites are kept.
- Allow Localities to Explore Solutions: now gives 10 development to one of Leshan, Chongqing, North Henan, North Anhui or Shandong. It is skipped if none qualifies.

### Government branch
- Another face of New China: the New Democracy event (prc.200) now sets the route open before unlocking the focus. Before, it set it closed, so the focus could never be taken. The focus now gives 2% stability.
- Young factions take over government: event prc.147 now completes this focus after setting the route, where before it only unlocked it.
- Put aside the dispute with the White Area Clique Faction: now gives 2% stability. It still excludes the Soviet faction option.
- Invest more money in military modernization: now raises army spending one step if below 20 and is skipped at the cap.
- Carry out the work of reconstructing party history: cost rises from 0.7 to 3 and it now gives 25 PP.
- Accelerate the development of heavy industry: now gives 15 development to one controlled core state. It is skipped if none qualifies.
- Review the work status of cadres: now gives 1% stability, and its prerequisites are kept.
- Strengthen professional training for party members: now raises education spending one step if below 20 and is skipped at the cap.
- Take down China Shvernik: now gives 2% stability and costs 25 PP. The character roster is unchanged.
- Focus on People's Living Standards: now raises welfare one step if below 20 and is skipped at the cap.

### Descriptions and UI
- Launch the Yangtze River Crossing Campaign now has a proper English tooltip. Instigate Yan'an Faction Coup now says the route is not yet available, where before it showed a bare "WIP".
- 108 focus descriptions are rewritten to 2-4 sentences. The Asian recognition text now focuses on anti-colonial diplomacy, and the Ceylon five-year rubber-rice deal and the Japan trade limits and costs are kept.
- 151 focuses that had missing or empty descriptions now have two-sentence English ones.
- 13 focuses whose results were hidden now show them in tooltips. Examples are Establish the Double Hundred Policy, Liberate the Whole China, the two recognition focuses, the Anti-Capitalist Movement and Turn to Revolutionary Diplomacy.
- 39 focuses now explain in plain words why they are locked or skipped. Examples are civil war over, Bandung held, socialist transformation begun, the constitution event and the commune decisions. The existing Korea tooltips stay.
- Sign Border Treaty with Neighbouring Countries and Reach border treaties with neighboring countries no longer sit on the same tree spot.

*Checked, no change needed: Lean to Soviet Side treaty and sphere checks, the North Korean volunteer flag, the Indochina score and opinion split, the 1960 successor guards.*

## USA_Eisenhower_1952 (`e2eaf1fcd8`)

Rebalances the 1952 Eisenhower tree: a cheaper, smaller opener, guarded budget and civil-rights focuses, and Congress bills that now cost a public services step instead of treasury cash. It also re-chains several focuses off the opener, weights the shared 1950s choices for historical AI, and rewrites a batch of descriptions.

### Opening and order
- The Eisenhower Administration: now takes 15 days instead of 25 and gives 25 political power instead of 200. Its tooltip now says it opens the presidential agenda and that Congress decides the bills.
- Refugee Relief Act: now follows The Eisenhower Administration instead of Balance the Budget, and takes 15 days instead of 25. It still goes to a Congress vote.
- Interstate Highway Act of 1955: now follows the Federal National Mortgage Association Charter Act. Before, it needed both the Fish and Wildlife Act and the Air Pollution Control Act. It still goes to a Congress vote.
- The Space Race: now follows The Eisenhower Administration and opens on 1 January 1955. Before, it needed the Health Research Facilities Act and the Career Incentive Act. It keeps its 25-day cost and two space breakthrough points.

### Budget and civil rights
- Balance the Budget: no longer grants the 900-day balanced budget amendment spirit. It now cuts public services spending by one level, and only opens during a fiscal crisis with public services above level 1.
- Balance the Budget: is bypassed when there is no fiscal crisis or public services are already at level 1 or below.
- Enforce Brown vs Board of Education: now follows The Eisenhower Administration and opens after 16 May 1954. Before, it needed the Fannie Mae charter and the Agricultural Act of 1954.
- Enforce Brown vs Board of Education: now reduces the segregation penalty by 0.01, capped at zero, and still fires the brown_v_board.2 news event. It is bypassed once no segregation penalty remains.

### Congress bills
- Federal National Mortgage Association Charter Act: no longer takes 1.5bn from the treasury. On passage it raises public services by one level if below level 20, and the Fannie Mae spirit now lasts 540 days instead of being permanent.
- National Housing Act of 1955: no longer takes 2bn from the treasury. On passage it raises public services by one level if below level 20, and its spirit now lasts 540 days.
- Interstate Highway Act of 1955: no longer takes 3bn from the treasury. On passage it raises public services by one level if below level 20, and its spirit now lasts 540 days.
- Small Business Act, Air Pollution Control Act and Health Research Facilities Act: their programme spirits now last 540 days instead of being permanent. The Health Research spirit is no longer added twice.
- Fish and Wildlife Act: its spirit now lasts 540 days. The 150 political power and 5% stability on passage are removed.
- National Firearms Act: its spirit now lasts 540 days. Passage now replaces the old firearms law with the updated one, or enacts the updated law if the old one is absent. Before, passage re-added the old law.
- Social Security Act of 1953: on passage it replaces the 1950 act if that passed. Otherwise it retires the original Social Security law and enacts the 1953 version. Before, it only handled the case where the 1950 act had passed.
- Focus previews, House decision previews and the Congress effect texts now match all of the above: the services step, the 540-day duration, the firearms swap and the Social Security replacement.

### AI
- The Eisenhower historical strategy plan now only runs while the country has the first-term Eisenhower tree. It stops on a tree switch as well as after 20 January 1957.
- Historical AI now prefers one side of 12 shared choices: The Big Stick over IRBM Focus, Focus on Lightweight Tanks over Focus on Ultralight Weight Tank Destroyers, Focus on Sub Detection over Nuclear Depth Charges, Focus on the Stratofortress over Pursue Nuclear Aircraft, and The Ultimate Interceptor over A Partner for Valkyrie.
- The same applies to Follow British Intelligence over Listen to Zog, Work with MI6 over Ignore MI6, Abandon the Coup over A Worthy Risk, Funding the Commonwealth over Redirect Aid to South Asia, Continue French Fiscal Aid over Redirect Aid to Japan and Korea, and The Twilight of the Old Order over Crash the British Economy.
- Leave it to Fate is preferred by historical AI, and Reinstate the Chinese Aid Act of 1948 is skipped by historical AI while the Republic of China is at war with the PRC.
- Korea and Indochina: historical AI no longer picks Back Down (Implement MacArthurs Proposal stays at normal weight) or The Fall of the Viet Minh.
- 23 other shared CIA and foreign-policy choices now get an equal base weight, for example Invade Iran, Join CENTO, Push for Decolonization and The First Domino.

### Descriptions and UI
- New two-sentence descriptions for nine Eisenhower bills: Social Security Act of 1953, National Firearms Act, Agricultural Act of 1954, Federal National Mortgage Association Charter Act, National Housing Act of 1955, Career Incentive Act, Fish and Wildlife Act, Health Research Facilities Act and Air Pollution Control Act. They describe what the bill does in-game.
- Shortened the shared descriptions for Charles F. Adams Class DDG, Back the French Coup Against Diem and Block Unification Elections.
- Reinstate the Chinese Aid Act of 1948: added the missing description. It says a surviving Republic of China at peace with the US receives civilian aid and the listed equipment.
- An Unconventional Approach: the Viet Minh condition now shows a readable tooltip (capitulated, fiscal crisis, over 30% surrender progress, or below 20% stability or 30% war support). The logic is unchanged.
- Fund Vietnam's Reconstruction: the end-of-war condition now shows "The Indochina War must have ended." The logic is unchanged.
- New tooltips explain the Balance the Budget gate and cut, and the Brown v. Board segregation gate.

## INDIA_50s — India (`c945726425`)

Reworked the 1950s India tree so its elections, foreign aid and annexations check that the other side exists and agrees. Free factories, research slots and permanent spirits were replaced with development, education and current policy effects, and every focus got a real description.

### Elections
- The 1951 and 1957 ballots no longer fire as random monthly events. A monthly India-only check opens the first ballot after Declare the Republic of India from 24 October 1951, and the second after 23 February 1957 once the first is done.
- Each ballot records its winner and marks itself as pending while open, so the prompt cannot appear twice.
- The First General Election and The Elections of 1957: each now shows a tooltip saying the general election decides the governing party. They are bypassed once their ballot is recorded.
- The seven party victory milestones (Congress, Socialist, Communist and Bharatiya Jana Sangh in 1951; Nehru, Namboodiripad and Ghosh in 1957) unlock from the recorded winner. Older saves with a winner focus already completed recover their result automatically.
- Every election result now gives Representative Transition for 365 days: +2% stability and -2% political power gain.
- The switch to the 1960s tree now happens only after 1959 and once the 1957 ballot is done. Completed focuses carry over into the new tree.

### Foreign loans and sponsors
- Receive Soviet Loans: the Soviet Union now gets an event offering India 1bn at 3% over 15 years. It can decline, and an accepted loan goes into the standard debt system with the Soviet Union as lender (before, India got a free 1,200-day Soviet Loans spirit).
- American Foreign Capital: the United States now gets the same 1bn, 3%, 15-year loan offer and can decline. Before, India simply gained 50 million.
- Soviet Interests, Purchase Soviet Industrial Equipment and Soviet Industrial Aid now give +10, +15 and +10 development in New Delhi, or the capital if India lacks it. Before, they gave 3, 2 and 2 free civilian factories.
- American Investors: now gives +15 development in New Delhi or the capital instead of 3 free civilian factories.
- Apply for the Point Program: now raises education if it is below level 20. Before, it gave a civilian factory and an industry research bonus.
- All Soviet focuses, Join COMECON and the American focuses need the sponsor to exist and be at peace with India. Otherwise they are bypassed.
- AI sponsor choice follows the economic ties game rule. Soviet Interests is also favoured after 1955 in historical games, and a missing or hostile sponsor is never picked.

### Economy and development
- The Indian Economy and Nationwide Development Program: each now gives +10 development to New Delhi and Assam, or to the capital if India holds neither. Before, they built factories in random states.
- Develop Delhi, Develop Hyderabad, Develop Kashmir, Develop Assam and Develop Kerala: each now gives +20 development to its own state instead of infrastructure, factories and building slots. Each needs India to own and control the state, and is bypassed otherwise.
- Develop Hyderabad now targets Hyderabad itself rather than Telangana.
- Begin the Indian Five Year Plans and The First Five Year Plan: each now raises development spending by one level, up to level 4. Before, they gave borrowed East German five-year plan spirits for about 5 years.
- Nationalization of Heavy Industry and Nationalize Resources: each now moves the economy one step towards public ownership instead of granting a permanent spirit.
- Increase Access to Healthcare: now raises healthcare if it is below level 20, instead of a 1,200-day spirit.
- Secular Education Values: keeps its 1,625-day Secular Influence spirit, but the permanent research slot is replaced by an education increase below level 20.
- Establish State Universities: the permanent research slot is replaced by an education increase below level 20.

### Territory and diplomacy
- Tripura Merger Agreement: Tripura now gets an event and may decline; if it accepts while still holding Tripura state and at peace, India annexes it and cores the state. Before, India annexed both Tripura and Manipur outright.
- The Liaqaut Nehru Pact: Pakistan now gets the Delhi Pact event and may decline. Accepting gives a small mutual opinion boost; the flat +2% stability for both sides is gone.
- Indo Nepal Treaty of Friendship and Peace: Nepal now gets a treaty event and may decline. Accepting brings an Indian guarantee of Nepal; the large mutual opinion boost is gone.
- The Andaman and Nicobar Islands: Britain now gets an event asking it to hand over the islands, and may refuse. The focus needs Britain to still own them and be at peace with India.
- Recover from the Assam Tibet Earthquake and The Andaman and Nicobar Islands now follow Declare the Republic of India instead of the Nepal treaty.
- Annex Nagar Haveli and Pondichery: no longer hands India French Pondicherry or fires its puppet news event. It now records the merger with a tooltip saying Dadra and Nagar Haveli have joined the Union, and keeps the Gujarat building slot and 3% war support.
- Occupy Kashmir and Integrate Kashmir: both need Kashmir to exist as an Indian subject while India does not already own Srinagar. The annexation and its news event only happen when that holds.
- Korean Cooperation: now gives a small mutual opinion boost with a living, peaceful North Korea. Before, it gave a large boost and two free factories to North Korea.
- Subjugate Nepal, Subjugate Bhutan and Secure Tibetan Influence: the small opinion boost each had in a separate reward block now sits in the main reward, so both parts apply.

### Foreign aid and military
- Support the KMT in Burma and Aid the Burmese Kuomintang: now raise the KMT group's strength by 3 and lower its friendliness by 2 in Burma's insurgent system, and need Burma and the KMT group to be active. Before, they gave the KMT free factories.
- Aid the Vietminh: now adds communist diplomatic points to the Indochina struggle while the Viet Minh exist and the war is not over. Before, it gave the Viet Minh free factories and building slots.
- Purchase Dassault Mystere IV: the 150 French attack jets now need France to exist and be at peace with India.
- Import British Planes: the 150 British interceptors now need Britain to exist and be at peace with India.
- Retain British Officers: the 50 navy experience now needs Britain to exist and be at peace with India.

### Spirits and policies
- India now starts with Institutions of the Union: +2% productivity and +3% public services spending. The New Constitution grants it if missing.
- The State Reorganization Act now replaces Feudal Politics with Linguistic Federation (+1% productivity). Older saves that already reached the later Feudal Politics are upgraded the same way.
- Unify Society: now reduces the caste system modifier instead of swapping one Feudal Politics spirit for another.
- Embrace Freedom of Religion: now moves religion policy to Religious Freedom. The permanent Liberal Minority/Gender Rights spirit and research slot are gone.
- State Atheism: now moves religion policy to State Atheism. The permanent State Atheism spirit and research slot are gone.
- Women's Rights: now moves women's policy to legal equality instead of a 15-year Improved Women Rights spirit.
- Empower Unions, Nationalize Labor Unions and The New Delhi Labor Congress: now set workers policy to Minimal State Regulations, Unions Outlawed and Limited State Regulations. Each shows a tooltip naming the new policy.
- These spirits are now 365-day timed instead of permanent: Rural Development, Manufacturing Subsidies, Entrench the RSS in the Bureaucracy, Embrace Hindutava, Collectivize Agriculture, Demilitarized Revolutionaries, Establish Workers Unions, A Government For The Workers, Establish the State Bank of India, Arrest Communist Politicians, Ban the Indian Communist Party, Increase the Military Budget, Establish the LIC of India, State Hinduism, Promote Traditional Culture, Secular Education Reform, Agrarian Reform, Aid Our Farmers and The Global Revolution.

### Costs and AI
- Trunk focus costs changed: The Karachi Agreement 13 to 5, Tripura Merger Agreement 16 to 5, Execute Nathuram Godse 6.2 to 3, The New Constitution 2.2 to 4, Central Reserve Police Force Act 6.4 to 4, Declare the Republic of India 0.2 to 3, Establish the Election Commission 5.6 to 4.
- AI weights of about 4,000 on these trunk focuses and The Indian Economy are gone. A new historical "Indian Republic" AI plan steers the AI through them instead.

### Descriptions and UI
- All 170 focuses now have their own two-sentence English description.
- Removed 158 empty duplicate reward blocks so each focus has one reward block.
- The Tripura and Delhi Pact events were rewritten for their new recipients and gained decline options. New events cover the Nepal treaty, the Andaman handover and the two loan requests.

## YUG_50sR — Yugoslavia (`a782741266`)

Audit pass on the 1950s Yugoslav tree. Diplomacy with Greece, Turkey, the USSR and the loan lenders now runs through replies from the other side, the first Five-Year Plan mission works, many empty focuses got rewards, and every focus has a description and readable requirements.

### Balkan Pact
- The 1953 Ankara Agreement: now follows Suspend any Aid to the DSE (it used to need Request Food Shipments and the US mutual assistance focus) and is available after 27 February 1953. It sends Greece and Turkey separate invitations, and each country that signs gets a non-aggression pact with Yugoslavia.
- The 1953 Ankara Agreement: the flat +5 military readiness is gone. The focus is bypassed if Greece or Turkey is gone or at war with Yugoslavia.
- The 1954 Bled Agreement: now follows Ankara (it used to need Reschedule Prewar Debt and the US mutual assistance focus) and is available after 8 August 1954. It needs both Greece and Turkey to have signed at Ankara, or to already hold a non-aggression pact.
- The 1954 Bled Agreement: Greece and Turkey ratify separately. Only when both ratify do all three exchange guarantees, the Balkan Pact is formed and Yugoslavia gets +10 military readiness, once.
- The 1954 Bled Agreement: is bypassed if either partner is gone, at war, declined at Ankara, or the Balkan Pact already exists. Before, the focus formed the pact and gave readiness with no consent.
- Ankara and Bled events: each guarantee now runs in the right direction, and the Balkan Pact flag that Albania's tree checks is set when the pact forms. Replies are recorded per country and the options read "Sign", "Decline", "Ratify" and "Withhold ratification", with rewritten descriptions.

### Soviet Union and Albania
- The Death of Stalin: now follows Matters of External Security and can't be picked by hand. It completes by bypass when Stalin dies or the USSR no longer exists, and the 25 PP reward is removed.
- A Message from the Soviets?: now sends Moscow a request (event YUG_1950s.20) and needs a living USSR at peace with Yugoslavia. If Moscow accepts, embargoes with the USSR and its existing satellites (Bulgaria, Romania, Hungary, Albania, Czechoslovakia, Poland, East Germany) are lifted both ways, and Yugoslavia gets 25 PP and +2.5% stability. Before, the focus lifted them on its own.
- Sign the Belgrade Declaration: needs Soviet consent, or no request pending and no embargoes left from an older save. It gives +2% stability and mutual Soviet opinion, and is bypassed if Moscow refused, the USSR is gone, or the two are at war.
- A Bargain with the Bear and Plot Hoxha's Downfall: need a living USSR or Albania at peace with Yugoslavia. Otherwise they are bypassed, and the delayed Soviet and Albanian events are skipped if war breaks out in the meantime.
- Soviet Demands Submission (TUR_SOV.11): accepting it now records the Soviet settlement for Yugoslavia. Renew the 1947 Bled Agreement shows a line about it.
- Renew the 1947 Bled Agreement and Unite the Albanians under one Banner: each shows a tooltip for the news report announcing the new arrangement with Bulgaria or Albania.
- Trotskyist Yugoslavia only moves to the 1960s tree if it is still on this tree, and it keeps its completed focuses.

### Loans and economy
- Receive American Aid for the Five-Year-Plan: replaces the 2,250-day American Loans spirit and the +5 ROF progress with a loan request to the USA. If accepted, Yugoslavia borrows 1bn over 15 years at 3%; a refusal gives nothing.
- Receive Aid from COMECON: replaces the flat +5 money with a loan request to the USSR. If accepted, Yugoslavia borrows 1bn over 15 years at 2%; a refusal gives nothing.
- Both loan focuses need the lender to exist and be at peace with Yugoslavia, otherwise they are bypassed. Each loan can only be taken once, and the debt and payout now land on Yugoslavia with the right lender recorded.
- Reschedule Prewar Debt: no longer costs 2.5 money and gives +10 credit progress instead.
- Rebuild Belgrade: replaces 3 building slots and an instant industrial complex with 20 development progress in Belgrade, if Yugoslavia owns and controls it. It keeps +6 Serbian opinion, and the ethnic modifiers now update.
- Crush Illiteracy: keeps its +5 literacy (up to 70) and raises education spending one tier if below the cap. The +5% stability is removed.
- Sow Corruption into the KOS: replaces the Soviet government corruption spirit with +0.02 corruption. It keeps the -5 internal defence and the plot progress.

### Five-Year Plan
- The first Five-Year Plan mission (588 days) is now visible to players instead of debug-only, starts only while the plan is running, and the AI will attempt it. Success and timeout both close it; timeout still costs 5% stability.
- Plan focuses under Continue the First Five-Year-Plan are bypassed once the mission has closed, or if the plan never started. Their "plan still active" requirement is shown as a tooltip.
- Lessons from the First Five-Year-Plan: unlocks once the mission has closed by success or timeout, or if the plan isn't running.
- Continue the First Five-Year-Plan: replaces the 730-day First Five-Year Plan spirit with one tier of development spending, up to tier 4.
- Build an Industrial Basis for the Second Five-Year-Plan: replaces the 730-day urban planning spirit with one tier of development spending, up to tier 4.
- Begin Annual Planning Projects: replaces +2 building slots in every state with 15 development progress in Belgrade (107), Zagreb (109) and Stajerska (1495), where owned and controlled. If none qualify, the capital gets it instead.

### Non-alignment and politics
- Embrace Positive Neutrality: removes the duplicate neutrality spirit but keeps the drift to neutrality and +2.5% stability. If Yugoslavia is in a foreign power's sphere, it now leaves it.
- Strengthen Ties with Nasser and State Visits to India: need a living Egypt or India at peace with Yugoslavia, otherwise they are bypassed. The mutual opinion boost is cut from large to small.
- The Brijuni Islands Declaration: replaces the WIP tooltip with a signing once all three prerequisites are done and Egypt and India exist at peace with Yugoslavia. Each gives and gets a small opinion boost, once; otherwise the focus is bypassed.
- The Informbiro Period: cost cut from 7 to 4 points (20 days). It gives +5 internal defence once, also at game start because the focus is already completed in history.
- Empower the Women: raises women's policy to tier 4 if lower. Before, it forced tier 3 through a hidden law swap.
- Relax Censorship: raises media policy to tier 4 if lower and still closes Goli Otok. Before, it forced media tier 2.
- Reject Socialist Realism: removes the socialist realism spirit only if present and raises media policy to tier 4 if lower.
- Allow Free Speech: raises media policy to tier 3 if lower. Before, it forced tier 2.

### Tito's assassination branch
- Ubijen je drug Tito: cost cut from 7 to 3 points (15 days). Its branch requirement and the 3-day event delay are unchanged.
- Declare a State of Martial Law: the left-wing death squads spirit now lasts 180 days instead of forever. End the Persecution of Dissidents can remove it early.
- Establish an Emergency Government: +5 internal defence.
- Unite Behind the Federal Presidency (renamed from the placeholder "Unify the public behind tito"): +2% stability.
- The Sacred Campaign: +5 military readiness.
- Sack the Politburo: -0.01 corruption.
- Appoint Loyalists in the Army: 10 army experience.
- Keep Tito's Dream Alive at All Costs: +5 internal defence.
- The Federal President's Address: +2% stability, with a tooltip saying the new president addresses the public.
- Spare no Mercy to the 'Crusaders' and Liquidate Crusader Terrorist Cells: the crusader crackdown event (CRO_insurgency_options.10) now fires as a news event.

### Djilas reform branch
- The End of Overbureaucratic Stalinism: -0.01 corruption.
- Redirect Party Efforts to Socialist Goals: one step toward public ownership.
- Push for Intraparty Democracy: raises media policy to tier 3 if lower.
- Introduce Term Limits for Officials: +5 credit progress.
- Include Intellectuals and Experts in the Politburo: cost cut from 7 to 4 points (20 days), and it gives 15 PP.
- The Reforms towards Democratic Socialism: raises media policy to tier 4 if lower.
- Prepare Reconciliation Talks with Separatists: +5 internal defence.
- Embrace Slovene Socialists: +5 Slovene opinion (up to 100).
- Claim IMRO Fighters for Ourselves: +5 Macedonian opinion (up to 100).
- Political Amnesty for Chetnik Combatants: +5 Serbian opinion (up to 100).
- Offer Macek a Return to Politics: +5 Croatian opinion (up to 100).
- Brand Macek an NDH Traitor: 10 PP and -5 Croatian opinion. It stays mutually exclusive with Offer Macek a Return to Politics.
- In all five ethnic focuses above, the ethnic modifiers update right away and a tooltip shows the change.
- Empower the People: raises welfare spending one tier if below the cap.
- Allow Entrepreneurship within Socialism: one step toward a market economy.
- Guarantee Workers' Self-Management: raises workers' policy to tier 5 if lower.
- End the Persecution of Dissidents: removes the martial law death squads spirit if present and raises media policy to tier 5 if lower.
- Transform State Property to Social Property: one step toward public ownership.
- Begin Decentralising the State: 8 development progress in Ljubljana (102) and Zagreb (109), where owned, controlled and core. If neither qualifies, the capital gets it once.
- Envision Direct Democracy at Communal Level: raises public services spending one tier if below the cap.
- Tackle the Bureaucratic Elite: -0.02 corruption.
- Sack Incompetent Ministers: +5 credit progress.
- Reduce Bureaucratic Hierarchy: -0.01 corruption.
- Ensure a Transparent Decision-Making Process: raises media policy to tier 5 if lower.
- Prepare the First National Elections: enables elections every 48 months and records that elections are ready.
- Found the Democratic Socialist Party of Yugoslavia: renames the socialist party to DSSJ and adds 10% socialist popularity.

### Start spirits and AI
- Game start: Omladinske Radne Akcije (youth work actions) now expires after 730 days and Initial Collectivization Process after 600 days. The socialist realism spirit is removed and media policy starts at tier 3; the other four start spirits are unchanged.
- Establish Goli Otok and Sveti Grgur Prisons: the Goli Otok spirit now lasts 900 days instead of forever.
- Establish 'Energoprojekt': the spirit now lasts 730 days instead of forever.
- AI: a new historical plan pushes Reorganise the UDBA, Suspend any Aid to the DSE, Continue the First Five-Year-Plan, Finalize the 1953 Constitution, and the Ankara and Bled agreements. With history on, the AI never picks Scale back UDBA Operations and strongly prefers Reorganise the UDBA and Suspend any Aid to the DSE.

### Descriptions and UI
- Wrote two-sentence English descriptions for 210 focuses that had none, so every focus in the tree now has one.
- 33 focuses whose requirements were hidden checks now explain them in tooltips. Examples: Tito survived or was assassinated, the plan mission is still active or closed, Bulgaria agreed to integration, the Albanian coup succeeded, Djilas's critique was endorsed or rejected, and the USSR hasn't intervened in Greece.

## SOV_Kaganovich — Soviet Union (`4a4dc9579b`)

This commit removes direct money grants and charges from the Kaganovich tree and replaces them with spending steps, tax and inflation changes, and domestic debt relief. It also fixes the Five Year Plan success checks, the Congress chain and the AI plan, and writes English descriptions across the tree.

### Congresses and succession
- XXIst CPSU Congress: the death of Stalin news event now fires when the focus completes. Before, it fired 15 days after the focus was selected.
- XXIst CPSU Congress: the Fragile Kaganovich Rule route now costs 5% stability, shown in the tooltip. Before, every route took a hidden 25% stability loss.
- XXIInd CPSU Congress: now gives +4% stability only while Kaganovichism Successful or Kaganovichism Cemented is active. Before, it always gave +15%.
- XXIIIrd CPSU Congress: now only needs the date (after 1 March 1971) and its three political prerequisites. The food storage network and the financial support or EGSVT network requirements are gone.
- XXIIIrd CPSU Congress: SOV_KAG.11 now fires as a news event, and a new tooltip says Kaganovich retires and a vote picks Dmitriy Ustinov or Alexandr Shelepin.
- When the succession loads the Ustinov tree, completed focuses are now kept.
- The Soviet AI plan for this tree no longer stops in 1965. It now runs until the tree is replaced, so the AI reaches the XXIIIrd Congress.

### Kaganovich's Union and foreign policy
- Kaganovich's Union: the 350 loan is removed. It now costs 8% stability and 8% war support, where before it set both to 10%.
- Kaganovich's Union: each of the fourteen Soviet republics now loses 8 opinion instead of 50, and the tooltip shows this.
- Analyze COMECON Efficiency: now runs the COMECON audit and fires SOV_KAG.3 once. If the audit has already been run, the focus is bypassed.
- Rebirth of the Komintern: SOV_KAG.4 now fires as a news event instead of a country event, and the focus sets a Komintern flag. It no longer renames the faction "Komintern", and the +3% Leninism influence is kept.

### Spending and taxes
- Make Specialized Education Free: the 10 cash charge is replaced by one education spending step if spending is below level 20. The 10-year programme is kept.
- Improve Militsioners' Training and Equipment: the 5 cash charge is replaced by one policing spending step if spending is below level 20. The 5-year programme is kept.
- Eight focuses lose their cash charge and instead raise development spending one step if it is below level 4. Their other rewards are kept.
- Those eight are Introduce Sovnarkhoz Regional Goods Distribution Management (20), Expand Regional Consumer Level Planning (20), Reform the Kolkhozes (40), Decrease Prices for Replacement Agricultural Equipment (20), Increase Food Purchase Prices (20), Introduce Long Run Price Targets Plan (20), Extend Financial Support for Less Profitable Industries (15) and Allow Funding for Kitov "Red Book" Project (250).
- Increase Food Prices in Agriculture: the 30 cash grant is replaced by +0.5 points of annual inflation.
- Allow Internal Entreprises Funds: the 20 cash grant is replaced by one corporate tax cut, unless corporate tax is already at its lowest level.
- Lower Rural Taxes: the 20 cash grant is replaced by one lower-income tax cut, unless that tax is already at its lowest level.

### Domestic debt
- Begin Internal Bond Repayment, Refocus Planning Toward Consumer Goods Output, Create Roadmap for Internal Debt Repayment, Principle of Budgetary Responsibility and Analyze The Last Five Year Plan Results now each cut domestic bond principal and monthly payments by 10%.
- Before, these five wrote off flat sums (30, 10, 50, 50 and 100) from total debt. Foreign loans are no longer touched, and nothing happens with the economy disabled or no domestic debt.

### Five Year Plans
- Introduce the Seventh Five Year Plan: both food targets are now 2x and 2.2x current Soviet food output. Before, the second target was 1.2x American output.
- Analyse the Results of the Sixth Five Year Plan: hitting a factory target exactly now counts. Reaching 2.2x is above expectations, reaching the lower target is success, and less fires the failure event.
- Analyze the Results of the Seventh Five Year Plan: hitting a food target exactly now counts as success. Output below the lower target still fires SOV_KAG.15.
- Introduce the Sixth Five Year Plan: Analyze The Last Five Year Plan Results is now a drawn prerequisite line instead of a hidden requirement.
- Accept Regional Concrete Panel Standards and Start Large Scale Deployment Of Mobile Concrete Combinates: new tooltips say each unlocks when the 80-day concrete programme before it has ended.

### Projects, military and costs
- Allow Funding for Kitov "Red Book" Project and Decrease Centrally Planned Target Indicators: with historical focuses the AI now always picks Kitov (weight 10 vs 0). Otherwise both have weight 1.
- Both focuses now have tooltips saying that taking one closes the other route.
- Build The North Crimean Water Canal: now uses the Soviet irrigation effect in states 196 and 137 instead of building water infrastructure. Each state needs to be owned and controlled by the USSR and not already at the top water level, and the focus is bypassed if neither state is held.
- Extend Interceptors Production Chain: no longer replaces the army spirit with Experienced Army 3. It now raises air spending one step if below level 20 and gives a one-use 15% multirole fighter research bonus.
- Strengthen High Level Party Discipline: the corruption recalculation no longer runs twice.
- Analyze COMECON Efficiency, Rebirth of the Komintern, XXIst CPSU Congress, XXIIIrd CPSU Congress and Analyse the Results of the Sixth Five Year Plan now cost 5 instead of 8.
- XXIInd CPSU Congress also drops from 8 to 5.

### Descriptions and UI
- 54 focuses across the tree now have two-sentence English descriptions.
- Make Specialized Education Free, Focus on Komsomol Ideological Education and Create The "Okean" Fish Shop Network have shorter descriptions with the broken quote marks fixed.

*Checked, no change needed: the COMECON audit already sets the flag the monthly COMECON effects read; the XXIIIrd Congress already fires the succession event and keeps the rule weights in both options.*

### Known issue
- Rebirth of the Komintern no longer renames the faction, and nothing reads its new SOV_Komintern_Reestablished flag yet.

## KOR_Syngman_Rhee_1948 — South Korea (`c11fd49bec`)

Reworks Syngman Rhee's 1948 tree and the shared 1950s Korean trees. Free factories and political power are replaced with development, Assembly votes and US replies, the Jeju war path now follows real map control, and every focus gets a proper description.

### Elections and Assembly
- The 1952 election now loads the 1952 Rhee tree and keeps focuses already completed. Before, the new tree loaded without carrying them over.
- Syngman Rhee Administration: cost raised from 1 to 3. It now gives 2 Assembly votes instead of 120 political power.
- Push for Constitutional Amendment: still costs 50 political power, but now gives 5 Assembly votes. Before, it gave 5% stability and 5% war support.
- The Farmland Reform Act of 1949: now follows the Administration directly and unlocks the Farmland Reform bill. It no longer builds a free civilian factory and slot in Gyeonggi before the vote.
- Farmland Reform bill: passing now gives 15 development to Gyeonggi if Korea owns and controls it, otherwise to the capital if owned and controlled. It no longer gives 30 political power, keeps its law and news event, and the decision shows a preview of the reward.
- The Military Service Act: now follows the Administration directly instead of Crackdown on the Worker's Party of Korea and Removal of Japanese Influence. It was moved so it no longer sits in the occupation branch.

### Spirits
- Establish the Bodo League, Arrest the Investigators, Embrace Ilminism, Crackdown on the Worker's Party of Korea and Utilize Political Gangs now give their spirits for 365 days instead of permanently.
- Crackdown on the Worker's Party of Korea: replaces Gulag Politic with Expanded Gulags for 365 days. It no longer adds Communism Banned.
- Removal of Japanese Influence: now swaps Legacy of the Occupation for a new spirit, Post-Occupation Institutions (+2% political power gain). Before, it just removed the old spirit.
- The starting National Defense Student Corps spirit now lasts 365 days instead of permanently. Korea's other starting spirits are unchanged.

### Jeju and the Korean War
- Complete Eradication Campaign in Jeju: now needs Korea to own and control Jeju, and is skipped if it does not. It keeps the news event, the 10,000 manpower loss in Jeju and the 2% stability loss, but no longer gives 50 political power or 5% war support.
- The War of 6.25: can no longer be taken by hand. It completes automatically when Korea goes to war with North Korea, and the tooltip says so; the existing event completion still works.
- Retreat to Jeju Island: now needs war with North Korea, Korea owning and controlling Jeju, and the loss of both Seoul and Busan. It only moves the capital to Jeju. Before, it could never be taken, and its reward also made white peace with North Korea and handed Jeju to Korea.
- The Fate of Jeju: now completes automatically once the retreat is done.
- Fall of Jeju: is now skipped automatically after The Fate of Jeju if Korea has lost control of Jeju. The separate New Korea plan and the exclusive survival route are unchanged.
- Battle for the Ridge: is now skipped automatically after The Fate of Jeju if Korea still owns and controls Jeju and North Korea is gone or at peace, opening the survival route.
- Major Shift in the Counter-guerilla Operation: now gives 10 development to Jeju. It needs Korea to own and control Jeju and is skipped if Korea loses ownership.
- Stall the Activity of Northwest Youth Corps: now gives 2% stability and records that the corps was restrained. Before, it did nothing.
- Punishment of War Criminals: now gives 2 Assembly votes, once only. It also unlocks for saves where the Youth Corps focus was completed before this change.
- Development of the Island Industry: now gives 15 development to Jeju instead of 2 civilian factories and 4 building slots.
- Establishment of New National Identity: now gives 3% stability instead of a military factory and 2 building slots in Jeju.
- Both Jeju rebuilding focuses now need Korea to own and control Jeju, and are skipped if Korea loses ownership.

### Relations with the United States
- Korea-US Mutual Defence Treaty: now needs a living, peaceful USA and either the UN ceasefire or a date after 26 July 1953 with North Korea gone or at peace. It sends the USA a treaty offer instead of granting everything instantly, and is skipped if the USA is gone or at war with Korea.
- Treaty offer (KOR_50s_diplo.101, new event): if the USA signs, both countries guarantee each other, US Restrictions on Republic of Korea's Armed Forces is swapped for the treaty spirit, and Korea loses 10 Assembly votes. The USA can also decline.
- Economic Aid: no longer builds 2 civilian factories and 3 slots in Chungcheongnam-do. It now asks the USA, and acceptance gives 15 development to Chungcheongnam-do if Korea owns and controls it.
- Medical Aid: no longer builds a civilian factory and 2 slots or gives 5% stability. It now asks the USA, and acceptance gives one healthcare level if Korea is below the cap.
- Aid requests (KOR_50s_diplo.103, new event): only one aid request can be open at a time, and either US answer clears it. Both aid focuses need a living, peaceful USA and are skipped otherwise.
- Receive Economic Support From USA: now sends the USA a request for a reconstruction shipment, and acceptance gives Korea a standard aid shipment. It needs a living, peaceful USA and is skipped otherwise.
- Take Advices From American Advisors: the mutual opinion boost with the USA only applies if the USA exists and is at peace with Korea, and the focus is skipped otherwise.
- Proposal for Intervention in the First Indochina War: now needs the USA and France to exist and be at peace with Korea, and the Indochina war not to be over. It is skipped otherwise, and the 10 Assembly vote cost still applies when the proposal is sent.
- Indochina replies: the USA only passes the proposal on to France if it is still valid, otherwise it counts as refused. The replies only complete Proposal Accepted or Proposal Refused once, after the proposal focus.
- Proposal Refused: is now skipped automatically if the proposal was made but can no longer be answered.

### Economy
- Korea Development Bank: now unlocks a new Assembly bill, the Korea Development Bank Act. It costs 50 political power, takes 50 days, needs more than 100 Assembly seats, and passing gives 5 credit rating progress.
- Facilitate Cultural Exchange: now raises public services by one level if below the cap, otherwise gives 10 development to Seoul or the capital if owned and controlled. Before, it had no reward.

### Descriptions and UI
- Inchon Landing: its tooltip pointed at a missing text entry and now gives a plain English summary of the landing.
- Establish the Bodo League: description rewritten into two full sentences.
- Wrote two-sentence English descriptions for 121 focuses, including the Korea Development Bank, so all 123 focuses now have one.
- Push to Pyongyang was moved left of Tactical Retreat so the two no longer overlap.

## USA_Truman_1948 (`d588c2a695`)

Reworks the Truman 1948 domestic tree and the 1950s foreign policy and CIA trees. Cash grants are replaced by guarded aid shipments, loans, development and capped spending steps, event-driven focuses now complete from their events, and the descriptions are rewritten.

### Truman opening and order
- The Truman Administration: now takes 15 days and gives 25 political power instead of 100. The free +75 NATO espionage integration is gone, and a tooltip explains that it opens the agenda and Congress decides the bills.
- Propose Civil Rights Legislation: now follows The Truman Administration instead of the electrification and tax relief focuses. It no longer gives Social Democratic popularity, 100 political power and -5% stability. It now reduces the segregation penalty by one point while it is still negative, never going above zero.
- Tax Relief for the Poor: now follows The Truman Administration instead of Crackdown on Strikers. It no longer gives a 600-day economic growth spirit. It now lowers the lowest income tax bracket by one step if it is above level 1.
- Expand Funding for Electrification Programs: now follows the Agricultural Act of 1949 instead of Social Security and Crackdown on Strikers.
- Mutual Security Act: now follows the Defense Production Act of 1950 instead of the McGuire Act and civil rights. Its preview shows the Strategic Forces spending increase.
- Calm Political Tensions: now follows The Kefauver Hearings instead of the McGuire Act and civil rights.
- Crackdown on Strikers: no longer requires the Housing Act. It still requires the McCarran Internal Security Act.

### Congress bills
- Mutual Security, Housing, Agricultural, Social Security, Omnibus Medical Research and National Science Foundation acts: passing them no longer costs treasury money (3, 2, 2, 2.5, 1.5 and 1.5 billion). Each now raises its spending category by one step (Strategic Forces, Public Services, Public Services, Welfare, Healthcare, Education).
- Those six bills give their political power on passage only if the spending category is below its maximum. At the cap a tooltip says so instead.
- Agricultural Act of 1949: its price controls now last 1,200 days on passage instead of 2,200.
- Omnibus Medical Research, Housing, National Science Foundation and Anti-Merger acts: their spirits now last 540 days instead of being permanent.
- Fair Labor Standards Amendment: no longer adds a spirit. Passage now raises the workers' policy to level 4 if it is lower.
- Defense Production Act of 1950: no longer adds a spirit. Passage now raises Army spending by one step if below the maximum.
- All six spending-bill focus previews and the Congress effect text now match the new spending steps, durations and the removed treasury costs.
- Anti-Merger Act, Social Security Act of 1950 and The McGuire Act: the focuses no longer give 30, 30 and 25 political power just for proposing the bill. The Congress votes are unchanged.

### Truman domestic rewards
- Propose National Healthcare System: no longer gives Social Democratic popularity and 100 political power. It now raises Healthcare spending by one step if below the maximum.
- Propose National Healthcare System: the AI on historical focus no longer picks it.
- Tax Relief for the Poor: added to the historical AI plan.
- Expand Funding for Electrification Programs: no longer builds four power plants and building slots. It now gives 15 development progress to each of Nashville, Piedmont, Mobile and Wilmington that the US owns and controls and that is below development 5. If none qualify, a random US core state below development 5 gets it.
- Crackdown on Strikers: no longer gives +2% stability. It now cuts the workers' policy to level 3 if it is higher. The news event still fires.
- Calm Political Tensions: replaces 150 political power and +5% stability with Postwar Consensus for 180 days (+2% stability, -3% political power gain).

### Korea, Hungary, Egypt and East Turkestan markers
- The Korean War: can no longer be taken by hand. It completes automatically only while South and North Korea both exist and are at war, with a tooltip saying so.
- A UN Police Action: now queues UN Resolution 84 against North Korea, and is only available (otherwise bypassed) during that war with UN votes enabled. It no longer hands the Korean War volunteers spirit to 19 countries.
- UN Resolution 84: when it passes during the war, the 18 original invitees (Japan excluded) get the korea.48 notice.
- korea.48: now a plain notice that Resolution 84 has passed, with new English text. It no longer changes the volunteer rule.
- Diplomatic Objections: now completes from the Hungary UN events. That happens when the US objects, when the Soviets veto, or when the Soviet Union no longer exists. It can't be taken by hand, and its Soviet opinion penalties apply only if the Soviet Union exists.
- A Military Police Action: now completes when the Soviets decline to veto. It stays exclusive with Diplomatic Objections.
- A Failed Revolution: now completes automatically when Egypt arrests the Free Officers.
- The Egyptian Revolution: now completes automatically when Egypt's Free Officers take power, instead of being taken by hand.
- Success in East Turkestan: completes automatically after 1 March 1950 if East Turkestan holds Urumqi and is not a subject of Communist China.
- Failure in East Turkestan: completes automatically after 1 March 1950 if East Turkestan is gone, has lost Urumqi, or is a subject of Communist China.

### Indochina
- An Unconventional Approach: South Vietnam's money condition now uses the fiscal crisis check. The rule that Geneva closes the bilateral track is now shown, and the focus is bypassed if either Vietnam no longer exists.
- Fund Vietnam's Reconstruction: no longer moves 0.5 billion or builds two office parks. It now sends a 180-day civilian shipment to a peaceful South Vietnam, or to North Vietnam if South Vietnam can't receive it. The 50 pro-independence points stay, and the focus is bypassed if neither can receive aid.
- Stabilize the Dan-Quoc Regime: now needs South Vietnam to exist and be at peace with the US, otherwise it is bypassed. The 0.25 billion transfer, office park and building slots are gone, replaced by 10 development progress in Hue if eligible.
- Stabilize the Dan-Quoc Regime: the 2,000 rifles and 500 trucks still ship. The early Cuong De sponsorship bonus (+100 pro-independence score, +50 rapprochement) is now actually applied.
- Send Money and Guns: no longer gives France 100 in cash. The US-made equipment (25,000 rifles, 1,500 auto-cannons, 1,500 trucks) ships only while France exists and is at peace with the US, with a new tooltip. Both policy scores stay.
- Recognize Diem's Government: the 0.25 billion transfer, office park and naval base in Saigon are gone. A peaceful South Vietnam now gets a civilian shipment and 10 development progress in Saigon if eligible, and the opinion effects stay.

### Foreign aid
- Back Papa Doc, Back Indonesian Revolutionaries, Empower the Armas Regime, Support Anti Egyptian Nations (Jordan, Saudi Arabia, Israel) and Solidify the New Regime: cash grants replaced by a 180-day civilian aid shipment. It only goes if the recipient exists and is at peace with the US.
- Aid the Sumatran Government, Increase Arms Shipments to Turkey and Iraq, Support the Iraqi Advance, Increase Turkish Arms Shipments and Secure Hashemite Rule (Syria, Iraq): same change. That makes 14 cash grants replaced in all.
- Support the New Regime (Egypt): no longer needs the Soviet Union to exist. It now needs Egypt to exist and be at peace with the US, otherwise it is bypassed, and the 500 cash is replaced by a civilian shipment.
- Support the New Regime (Egypt): its 25,000 rifles, 1,500 auto-cannons and 1,500 trucks are now US-made instead of Soviet.
- Secure Iran in the Western Sphere: same guard on Iran instead of the Soviet Union, with a bypass. Cash is replaced by a civilian shipment, and its equipment is now US-made.
- Solidify Colonel Hussein's Regime: same guard on Indonesia instead of the Soviet Union, with a bypass. Cash is replaced by a civilian shipment, its equipment is now US-made, and the news event fires only when aid goes out.
- Reinstate the Chinese Aid Act of 1948: no longer gives cash. A living, peaceful Republic of China gets 10,000 US rifles plus a civilian shipment, otherwise the focus is bypassed.
- Expand the China Aid Act to East Turkestan: no longer gives cash. A living, peaceful East Turkestan gets the two infantry equipment transfers (10,000 and 5,000) plus a civilian shipment, otherwise the focus is bypassed.
- Provide Economic Loans: no longer gifts cash to South Africa, Zimbabwe, Liberia and Congo. Each one that exists and is at peace now gets an offer of a 1 billion loan at 2% over ten years, which it can accept or decline, gaining opinion of the US if it accepts.
- Improve Malayan Infrastructure: cash and infrastructure replaced by 10 development progress each in Pahang, Johor and Terengganu if Malaya holds them below development 5, or one Malayan core as fallback. Needs Malaya to exist and be at peace, otherwise bypassed.

### CIA
- The CIA: now unlocks when the Central Intelligence Agency Act's spirit is actually in effect, or from 1953. Before, just completing the proposal focus was enough, and the requirement is now shown in a tooltip.

### Descriptions and UI
- Rewrote 150 focus descriptions across the Truman, foreign policy and CIA trees to two to four sentences.
- Wrote English descriptions for 41 China and East Turkestan focuses that had empty text.
- Replaced seven tooltips that pointed to old effects (for example cash grants) with ones that match the new rewards. Added text for the three missing tooltips on Back Indonesian Revolutionaries, Invest in New African Experts and Install a Puppet Leader.
- Added readable availability tooltips for The Indonesia Desk, The Sumatran Revolt, Instigate a Civil War, Farouk Agrees to Reforms, Ferment Unrest in Northern Syria, Invite West Germany, Facing the Inevitable, The First Domino, The Kuomintang Prevails, UN Military Police Action and Push into Manchuria. The conditions themselves are unchanged.

## Japan_historical_focus_tree — Japan (`8fe9a3a92d`)

Reworked Japan's historical tree so the peace treaty, UN entry, Okinawa and foreign deals depend on the other side's consent, and gave real rewards to 55 empty focuses. Cash grants were replaced with development and budget steps, the occupation spirits were cleaned up, and the tree got historical AI plans, new descriptions and proper icons.

### Peace treaty, UN and occupation
- Overall Peace: the treaty news event now completes Overall Peace itself. Before, it completed Japan Joins United Nations and handed Japan UN membership at once.
- Japan Recovers the Sovereignty: now needs Early Peace or Overall Peace, plus one of the US defence, administrative or relations treaties. It no longer needs UN entry or Join NATO, so the demilitarisation route works, and it bypasses if the San Francisco treaty already ended the occupation.
- Japan Joins United Nations: no longer raises military spending, and the focus bypasses if Japan is already a member or UN voting is off. Event jap_yoshida.14 is now an application that queues a UN admission vote (action 17), and the "unrecognised state" spirit is removed only if that vote admits Japan.
- Join NATO: Japan now files one NATO membership motion, only while a living, non-hostile USA leads NATO. The GHQ balance of power shifts by 0.1 only after admission, and the focus bypasses if Japan is already in or there is no US-led NATO. Before, it put Japan straight into the US faction.
- Dulles' Request: both answers to jap_yoshida.10 now complete Dulles' Request before opening the chosen remilitarisation or demilitarisation branch. The second answer got its own name, and both replies now have text.
- US bases event (jap_yoshida.11): accepting and rejecting the bases now show different text. Historical AI acknowledges the bases (weight 10 vs 0); with historical focus off both are weighted equally.
- US Japan Relations Treaty: removed the North Atlantic Demilitarisation Plan prerequisite, which could not be taken together with Total Demilitarisation.
- Massive American Economic Aid: now sends a request to a living, non-hostile USA. If Washington accepts, Japan gets Extensive American Economic Aid for 540 days and GHQ influence rises; if it declines, nothing happens, and the old one-sided opinion payout is gone.
- Occupation spirits: the starting Shame of Defeat spirit is gone and its weight folded into GHQ Influence (now -0.05 daily political power and +18% stability, was -0.03 and +20%). Later Shame of Defeat stages now last 180 days each instead of being permanent.
- Post-occupation: when the peace treaty ends the occupation (jap_treaty.1), all GHQ Influence spirits are swapped for a new Post-occupation Readjustment spirit (+3% infrastructure construction speed). Before, GHQ influence was just stepped down six times.
- US Ally Japan is now a status-only spirit; its +0.1 daily political power was removed.

### Cabinets and domestic politics
- Cabinet costs: the Yoshida, Hatoyama, Ikeda and Sato Administration focuses now cost 3 (were 1 or 10), so story beats are shorter than long development projects.
- Hatoyama constitution event (jap_hatoyama.2): now fires once and offers two exclusive results, Constitution Revision Successful or Constitution Revision Shelved. Before, neither outcome focus could ever be completed.
- Revision now brings Low Keidanren Support (-5% factory efficiency growth) for 180 days instead of permanently. Historical AI shelves the revision (weight 10 vs 0).
- Low Keidanren Support: the spirit is now actually defined and has a name and description; Meet the Keidanren's Demands still removes it.
- Hatomander Proposal: no longer needs the Highway Public Corporation Law or a hard deadline. It needs the Constitutional Research Committee and Hatoyama in office, and costs 4.
- Formation of the Jiminto: now opens on 15 November 1955 at cost 3 (it was permanently locked). It still sets the LDP faction balance.
- Take Control of the M Fund: dropped the unrelated School Curriculum reform prerequisite. The Kishi cabinet requirement and event jap_kishi.4 stay.
- Increase Professional Standards for Public Servants: costs 4 and now gives one cabinet approval step.
- Three Principle Theory: costs 3 and gives one cabinet approval step; both summit prerequisites stay.
- Respect Humanity: costs 3 and gives one cabinet approval step.
- Diet acts (Public Offices Election Act, Public Assistance Act, Local Public Service Act, Housing Loan Cooperation Act, Reform Local Tax System, Implement Local Allocation Tax): removed the old "domestic influence" tooltip that no longer did anything. Their Diet, balance of power and budget effects are unchanged.
- 1980 start: the Ohira government setup now clears leftover prime minister flags. If Japan owns Okinawa it is recorded as already returned, so the Sato path does not replay.
- Alternate Japan tree: its country score is now 0 so it can no longer tie with the historical tree; the tree itself is kept.

### Economy and budget
- Tuberculosis Prevention Act: no longer pays cash on top of healthcare. It now gives one healthcare budget step (bypass at the cap of 20) and costs 5.
- Implement Local Allocation Tax: the random industrial building slot is replaced with +10 development progress in one eligible core. It bypasses if no core qualifies.
- 100 Billion Yen Investment Pledge: the 100bn cash grant is gone. It raises development policy one step below level 4, otherwise gives +15 development progress in an eligible core, keeping the 100-day Strained Budget only when the step is blocked.
- The Income Doubling Plan: no longer needs Shift the Season of Politics to the Age of Economics. It costs 5 and raises development policy one step below level 4, keeping its timed policy bonus.
- Efforts to Increase Employment and Production: costs 5 and gives +10 development progress to one core below development 5, capital first. It bypasses if all are capped.
- Push Through Universal Healthcare: raises the healthcare budget one step, with a bypass at the cap; both Ishibashi prerequisites stay.
- Coastal Fisheries Promotion Act: the empty reward now gives +10 development progress to one coastal core below development 5, with a bypass if none qualifies.
- Social Development: costs 4 and gives one public services step, with a bypass at the cap.
- Tackle the Landlord Compensation Issue: gives one welfare budget step below the cap and +1% stability. The stability is still granted at the cap.
- City Planning Act: costs 5 and gives +10 development progress to Tokyo (state 282) below development 5, or to another eligible core. It bypasses if none qualifies.
- Waste Management Facilities Plan: gives one public services step after City Planning, with a bypass at the cap.
- Follow ILO Convention: raises worker protection laws to tier 4. It bypasses at tier 4 or higher, so existing laws are never rolled back.
- Air Pollution Control Act: gives one public services step (capped) and +1% stability, which still applies at the cap.
- Noise Control: costs 4 and gives +10 development progress to Tokyo, or to another eligible core.
- Environmental HQ: costs 5 and gives one public services step, with a bypass at the cap.
- Review Self-Defense Force Powers: this unfinished end-of-branch focus is now hidden. Its ID and both parent focuses with their rewards are kept.
- Showa 40 Recession: opens under Sato after 31 December 1964, costs 3, and shows a one-step cabinet approval loss.
- Hikawa Dorm Conference: costs 3 and restores one cabinet approval step.
- Maintain Ultra Balanced lowers public services one step (bypass at 1); Abandon Ultra Balanced raises it one step (bypass at 20). They stay mutually exclusive.
- Raise Tax: raises the upper income tax bracket one step, with a bypass at 19.
- Close Stock: adds a 90-day Exchange Suspension spirit (+2% consumer goods) with a tooltip explaining it.
- Interest Rate Cut: adds 0.25 inflation to represent monetary easing.
- Bank Special Loan: raises development policy one step below level 4, with a bypass at 4.
- Publish Government Bonds: takes a 1bn domestic bond through the credit system on the lender's standard terms.
- Huge Tax Cut: lowers the upper income tax bracket one step, with a bypass at 1.
- Reform Social Economy: costs 4 and gives one cabinet approval step. Any of the six fiscal measures still unlocks it.
- Huge Corporation Marginalisation: raises the corporate tax bracket one step, with a bypass at 19.
- Market Liberalism: moves the economy one step toward the market, with a bypass at the axis limit.
- Enhance Urban Infrastructure: gives +12 development progress to Tokyo, or to one other eligible core.
- Enhance Welfare: raises the welfare budget one step, with a bypass at the cap.
- Help Rural Population: gives +10 development progress to the first eligible core among states 529, 530, 533 and 536.
- Narita Airport is now Tokyo-region Airport Capacity: adds one air base level in Tokyo when Japan owns and controls it and there is room. It bypasses at full capacity or if the state is lost.
- 1970 Osaka Universal Expansion: after 31 December 1969, gives +12 development progress to the first eligible Kansai state (531 or 1609) below development 5.

### Nixon Shock and currency
- Nixon Shock: was locked forever. It now opens under Sato after 1 August 1971, costs 3 and opens the policy review, and bypasses if the USA is gone.
- Ichiro Hatoyama Proposal and its rejection now need Nixon Shock first and stay exclusive. The proposal cuts inflation by 0.25; rejecting it gives +1% stability.
- Kashiwagi IMF: costs 3 and records one IMF consultation that either Nixon response leads to.
- Floating Exchange Rate, Redenomination and Maintain Fixed Rate Exchange: now three exclusive choices straight after the IMF consultation, each costing 4. Floating adds 0.25 inflation, redenomination removes 0.25, and fixed gives +1% stability; before, the fixed rate needed floating or redenomination first.
- Smithsonian Agreement: needs the fixed-rate or redenomination route and a living, non-hostile USA, and gives a mutual opinion boost with the USA. It bypasses if the USA is gone.

### Okinawa, Ogasawara and the US alliance
- Okinawa Visit: needs a living Ryukyu still holding Okinawa (state 526) under US rule. It gives a small mutual opinion boost and records the visit but transfers no territory, and bypasses if Okinawa was already returned.
- Three Principles Nukes: records Japan's non-nuclear position with a tooltip and gives +1% stability. This stance is required to reject US nuclear transit later.
- Deal Nixon: costs 3, needs a peaceful USA and both preparation focuses, and gives a mutual opinion boost. It bypasses if the USA is gone, and leaves the actual Okinawa request to the agreement focus.
- Acknowledge US Base Maintenance: needs the US Ally Japan treaty and a peaceful USA, and gives a mutual opinion boost. Abandon the Japan-US Security Arrangement removes US Ally Japan from Japan only and lowers US opinion; the two stay exclusive.
- Acknowledge or Abolish US Okinawa Rights: each now records Japan's stance, which the US reads in the Okinawa reversion event. Both need a living USA with Ryukyu as its subject holding Okinawa, and no territory moves here.
- Reject or Acknowledge US Launches Nukes: rejecting needs the Three Principles stance and lowers US opinion; acknowledging raises it. Both record the choice for the US talks and have no military effect.
- Acknowledge or Reject Compensation US: each records a distinct answer. Accepting unlocks the Special Expense Fund; refusing leaves the public 5.15 Memo route open without paying.
- Special Expense Fund: needs the compensation to have been accepted and gives one public services step as a budget allocation, with a bypass at the cap.
- Okinawa Secret Agreement and 5.15 Memo: cost 3 each and record private or public terms. Agreement Okinawa now needs either one instead of both, so refusing the private fund no longer locks the agreement.
- Agreement Okinawa and Return Okinawa: need Ryukyu holding Okinawa as a US subject and a living, non-hostile USA, and send one reversion request (jap_rework.5) to Washington. On acceptance Return Okinawa transfers state 526 once, only if Ryukyu still owns it; Break Down Deal records failure with no transfer, and the chain bypasses if Japan already owns Okinawa.
- Return Ogasawara: after 1 January 1968 it asks the USA to return the Volcano Islands (state 645) while the USA owns them, is not at war with Japan and the state is still a Japanese core. US ownership is rechecked on acceptance, it bypasses if Japan or a third country already holds them, and three unrelated diplomatic prerequisites were replaced by Deal Nixon.
- Nuclear Umbrella: needs the US Ally Japan treaty and a non-hostile USA, costs 3 and gives one cabinet approval step. It bypasses if the treaty is cancelled or the USA is gone.
- Kennedy Conference: now shows that it unlocks the US-Japan Technology Council decision. Both the focus and the decision need a living, non-hostile USA, and the focus bypasses if the USA is gone.
- Second Time Black Ships: needs a peaceful USA and gives a mutual opinion boost. It bypasses if the USA is missing or hostile, so the regional branch stays usable.

### Asia and China
- Visit Southeast Asia: gives a mutual opinion boost with each living, non-hostile Philippines, Indonesia and Thailand. It bypasses if none qualify.
- Compensations for Vietnam: now offers reparations to a living, non-hostile South Vietnam (jap_rework.3). If accepted, Vietnam's capital gets +12 development progress and Japan pays one public services step; declining does nothing, and the prerequisite is now the Kishi Administration instead of an unrelated Eastern Europe focus.
- War Reparations for Indonesia: now an independent accept/decline offer to a peaceful Indonesia (jap_rework.4) with the same terms. It no longer depends on the Vietnam answer and bypasses if Indonesia is unavailable.
- Japan PRC LT Trade Agreement: now needs a living, non-hostile PRC and sends it a trade request (jap_rework.2). On acceptance the agreement takes effect once and both sides record the deal; a refusal is only recorded, and the unrelated Kennedy Conference prerequisite was removed.
- Begin Establishing Diplomatic Relations with South Korea: no longer needs The Asian Big Dragon. It needs a living, non-hostile South Korea, sends Seoul a consent event, records a shared normalisation on acceptance, and bypasses otherwise.
- Albania Resolution: was locked forever. It now opens under Sato after 1 January 1971 when both the PRC and ROC exist, and bypasses if recognition is already settled.
- Approve and Disapprove Albania Resolution: now exclusive, and Japan's stance is recorded. The PRC's UN outcome events acknowledge it once, with a small opinion change and a notice to Japan (jap_rework.7); the voting rules are unchanged and the vote is bypassed if either China is gone.
- Support or Criticise Hoc Bac: need a living North Vietnam and stay exclusive. Support raises Hanoi's opinion and criticism lowers it; both bypass if North Vietnam is gone.
- Vietnam Visit: needs a peaceful North Vietnam and gives a mutual opinion boost. Postpone Vietnam Visit records the postponement, and the visit bypasses if North Vietnam is gone or at war with Japan.
- Maintain Relationship ROC: needs a peaceful ROC, gives a mutual opinion boost and records the contact. It bypasses if the ROC is gone.
- Send Letters Chou Enlai: sends the PRC trade request once, only if trade is not already open, and bypasses if the PRC is gone.
- Abandon Relationship with ROC: lowers ROC opinion and ends the recorded contact without touching the UN result. It bypasses if the ROC is gone.
- Miki-Chou Conference: needs the PRC trade deal and a peaceful PRC, and gives a mutual opinion boost. It bypasses if Beijing refused or is absent or hostile.

### Defence posture
- Acknowledge or Deny JMSDF Seizing Ship: acknowledging raises navy spending one step (cap 20) and denying lowers it one step (floor 0). Both cost 3 and stay exclusive.
- Acknowledge or Restrict JSDF Deploying Overseas: acknowledging raises army spending one step and restricting lowers it, both capped. Both cost 3 and stay exclusive.
- Acknowledge or Restrict JSDF Collective Security: the same army spending up or down, cost 3 each, still exclusive.
- Re-consider Our Constitutional Interpretation: costs 3 and shows a one-step cabinet approval loss before the six security choices.

### AI
- Added six historical AI plans, one per prime minister from Yoshida to Sato, each active only while that leader is in office. They prioritise the Yoshida peace mission, keeping the constitution under Hatoyama and Sato's Nixon agenda.
- Weighted 30 player-picked exclusive focuses toward the historical choice. Four event-decided pairs were checked and left to their events.

### Events, descriptions and UI
- Fixed event calls to match their event types. The Eastern Europe relations and Sino-Japanese fishing treaties now send one news event each instead of a separate copy to every country.
- Wrote 205 focus-specific descriptions to replace generic filler, and four missing ones (Reverse Course, Recruit New Officers, Recruit New Naval Officers, Re-consider Our Constitutional Interpretation). The constitutional review placeholder title was replaced.
- Added missing text for Five Pledges, The Income Doubling Plan and The Asian Big Dragon, and removed a duplicate unused text key from the PRC trade focus.
- Added visible effect tooltips to 14 focuses whose rewards were hidden, including Yoshida Administration, MSA Aid, the self-defence force foundations and The Kishi Administration.
- Added unlock tooltips explaining date and flag requirements on 18 focuses, including the cabinet roots, Dulles visits Japan and Dulles' Request.
- War Reparations for Indonesia and Pearl of Asia now have existing diplomatic icons instead of missing ones.
- Replaced question-mark icons on 19 focuses with proper administration, industry, military and diplomacy art, including the Hatoyama and Ishibashi cabinets and the constitutional branch.

*Checked, no change needed: PRC trade still reads Second Time Black Ships even when its no-USA bypass fires; 26 overlapping node positions belong to separate cabinet branches that never show together.*

## SOV_Khruschev — Soviet Union (`53485ed754`)

Reworked the Khrushchev tree's plan review and 1964 succession so they follow the game rules and the plan results, and turned the coup and Presidium tiles into event-driven markers. Also gave real effects to several empty or placeholder focuses, made the regional choice events safe when states are lost, shortened eight political focuses and rewrote weak descriptions.

### Plans and the 1964 review
- Sixth Five-Year Plan and Seventh Five-Year Plan: both now set the targets from current Soviet totals, at 120% of petrochemical refineries, 115% of industrial parks and 115% of office parks. Before, only the Sixth Plan set them, and it used the USA's industrial parks at 80% and office parks at 200%.
- Review Khrushchev Plans: a target now counts as met when the total equals it, not only when it exceeds it. The review clears any old success or failure result before writing the new one.
- Review Khrushchev Plans: it now only requires the Seventh Five-Year Plan and still cannot be taken before 26 July 1964. Kiev Metro, Expand Fertilizer Production, Increase Natural Gas Production in Ukraine and Establish Pensions for Collective Farmers no longer gate the succession.
- Review Khrushchev Plans: now says the Presidium will meet ten days after the review. The plan tooltips now list the three building targets in plain sentences.

### Succession and party politics
- 1964 Presidium (soviet_leader_change.2): the "Leonid Brezhnev" rule always offers Brezhnev and the "Khrushchev Stays" rule always offers Khrushchev, whatever the plan result. Under the Default rule, Brezhnev is offered on a failed or partly successful plan or with historical focuses, and Khrushchev on a successful plan.
- 1964 Presidium: under Default with historical focuses on, the AI picks Brezhnev. The rule-based AI weights were removed because each rule now shows only its own option.
- 1964 Presidium: the event only fires in the Khrushchev tree after the review is complete. It marks the Presidium as held and completes Special Presidium Meeting.
- 1964 Presidium: Brezhnev's choice only sends SOV_GDR.1 to East Germany if East Germany exists. The rest of the succession goes ahead either way.
- The two game rule descriptions now say the vote follows the 1964 plan review. "Khrushchev Stays" no longer claims the Seven-Year Plan must have succeeded.
- Special Presidium Meeting: now a marker that sits directly below Review Khrushchev Plans and completes when the vote happens. Its tooltip explains this, and it no longer needs the oblast committee and gifted-schools focuses.
- Anti-Party Group Coup: now a marker that completes once the 1957 Anti-Party Group event fires, with a tooltip saying so. It no longer needs Hold the First Spartakiad.
- Khrushchev's Union: now a marker that completes when Khrushchev keeps power in 1957, with a tooltip saying so. The 1957 event still completes both focuses itself.
- Dissolve the Cominform: no longer renames the player's faction to "Warsaw Treaty Organization". It still lowers Stalinism by 0.05 and now has a tooltip saying existing alliances follow their own treaties.
- Abolish Special Tribunals: now lowers Stalinism by 0.05, matching Remove Monuments to Stalin. Before, it raised Stalinism.

### Economy and welfare
- Search for Effective Deposits of Minerals: now grants the 180-day "Mineral Survey" spirit with +1 resource trade per factory. Before, it had only an unfinished placeholder.
- Increase the Minimum Wages of Workers and Employees: now grants the 730-day "Higher Minimum Wages" spirit with +2% wages and -1% productivity, shown in the focus tooltip. Before, it raised the service policy.
- Establish Pensions for Collective Farmers: now raises welfare spending if it is below level 20, otherwise shows that welfare is already at maximum. Before, it raised the service policy, and it no longer needs the Ukrainian Academy of Sciences focus.
- Emphasis on Expansion of Heavy Industry and Sponsor Radio Engineering and Electronic Industry: each now gives one 25% research bonus. Before, the bonus was 200%.
- The Ryazan Miracle: now sits under the Seventh Five-Year Plan instead of the space race focus, and still needs Limited Thaw on Arts. The good outcome adds "Ryazan Herd Losses" (-2% food income for 365 days); the bad outcome adds "Ryazan Food Shortfall" (-4% food income for 365 days) and keeps its liberalism shift.

### Regional events
- Commission More Hydroelectric Power Plants (Dams Construction): each region option now adds one water infrastructure level to the first of its two states that the USSR owns and controls and that is below level 12. Before, it built renewable power plants in both states; the opinion gain is kept and a defer option appears when no site qualifies.
- Focus on the Chemical Industry: each region option now adds +15 development to its first Soviet-owned and controlled state, and keeps the regional opinion gains. Before, it built synthetic refineries in every listed state; a defer option appears when no site qualifies.
- Focus on the Chemical Industry: now sits under Kachkanar Mining and Processing Plant in the Urals and no longer needs Reduce Working Time to 8 Hours a Day. Expand Fertilizer Production moved to a free tile.
- Authorize the 6th World Festival of Youth and Students: the festival now adds 5 tourism infrastructure in Moscow if the USSR owns and controls it, otherwise in the capital. The event option previews the reward.

### Air force and AI
- Increase Aircraft Production: now raises the air policy if it is below level 20, otherwise gives one 15% single-engine aircraft research bonus. Before, it did nothing.
- Restart the Flying Submarine Program: now grants the 365-day "Flying Submarine Trial" spirit with +2.5% navy spending and +2.5% special project speed. It still excludes Invest in Traditional Aircraft.
- Aviation choices: under historical focuses and the Default AI rule, the AI weights Invest in Traditional Aircraft, The Tu-114 Propaganda Campaign and Prioritize High-Speed Interceptors at 10, and their alternatives at 0. All six focuses have a neutral base weight.
- The Khrushchev historical AI plan now also avoids the Flying Submarine, MiG-15 and Jet Interceptors focuses. It only runs in the Khrushchev tree and stops when the tree changes, as well as after 1 January 1965.

### Focus costs and layout
- Khrushchev's Struggle for Power, Remove Monuments to Stalin, Dissolve the Cominform, Replace Molotov as Foreign Minister, Hold the First Spartakiad, XXITH CPSU Congress, XXII CPSU Congress and Review Khrushchev Plans now take 25 days instead of 40. This shortens the tree by 120 days.
- XXII CPSU Congress: moved to sit beside Imprison Religious Heads, with no change to its prerequisites.

### Descriptions and tooltips
- Rewrote the descriptions of Sixth Five-Year Plan, Construction of Verkhnetagilskaya Regional Thermal Power Plants, Commission More Hydroelectric Power Plants, Divide Oblast Level Party Committees, Establish Soviet Weekends, Commission Novovoronezh and Beloyarsk Nuclear Power Plants, Groznykynda Class Cruiser and Ka-25 Naval Helicopter. Each is now two plain sentences.
- XXII CPSU Congress: added a two-sentence description, which it was missing.
- Khrushchev's Struggle for Power: now shows that Tbilisi responds after 20 days. Divide Oblast Level Party Committees now shows its 5% stability loss.

*Checked, no change needed: the old 2,672-day succession timer (already removed), the Five-Year Plan deadline refresh, and two layout notes already resolved by the Flying Submarine and aviation weight fixes.*

## KPA_50s_Political — North Korea (`f46f8b2726`)

This commit reworks the North Korean 1950s tree so that most focuses have their own effects instead of firing the same arrival event, and patrons are asked before they help. It also adds real triggers to the Korean War milestones, splits the August 1956 crisis into two exclusive routes, and lets the 1960s tree carry those choices forward.

### Placeholder events replaced
- Arrival of Korean Troops from Abroad still fires its event. The 18 other focuses that fired the same event now have their own rewards.
- Final Preparations of Fatherland Liberation War: now gives 10 army experience. Integrate the Workers Party of South Korea, The 6th Plenary Session and the 3rd Congress of the Workers Party each give 10 political power, and Integrate no longer renames the party.
- The Famine of 1955: now adds the Subsistence Crisis spirit for 730 days (-2% consumer goods output, -2% stability).
- Receive Apology from Moscow and Beijing: small mutual opinion loss with the PRC and the USSR, if they exist. Political Support from Miyokan and Peng gives a small mutual opinion gain with both instead.
- Withdraw People's Republic of China Forces in Korea: asks the PRC (if it exists and is at peace with Korea) to withdraw. If it accepts, it recalls its volunteers and both sides gain a small opinion boost.
- Begin the Settlement of Japano-Koreans adds 10 development progress to a controlled capital. Introduce the Chongsanri Method moves the economy one step towards a planned economy. Fracture within the New Regime costs 2% stability.
- These 15 short political focuses now cost 3 points (15 days) instead of 10 (50 days).

### Foreign patrons
- Confirm Guarantee of War Support from Stalin and Mao: sends a request event (KPA_Purge.101) to the USSR and the PRC, if each exists, is not at war with North Korea and is not allied with South Korea. If either accepts, the war sponsor is confirmed. AI patrons accept only if they share a faction or a communist or Maoist government with North Korea.
- Final Preparations of Fatherland Liberation War: now also requires the guarantee focus. It unlocks once a sponsor has accepted, or after 20 June 1950 without one.
- Receive Soviet and Chinese Economic Aid: the flat 50 million cash grant is gone. The focus now asks the USSR, or the PRC if the USSR is unavailable, for one consumer goods aid shipment (KPA_Purge.102), with small mutual opinion gains on acceptance.
- Economic aid: the shipment can only be delivered once. With no eligible donor the focus shows a tooltip and gives nothing.

### Korean War
- Occupy Seoul: can no longer be clicked. It completes itself once North Korea controls Seoul (state 750).
- Launch the New Show Trials: needs war with South Korea and control of Seoul. It costs 3% stability and adds 5 resistance in Seoul if Seoul is still held.
- Enact Socialist Transformation of Occupied Territories: same war and Seoul requirement. It adds 5 compliance in Seoul if still held on completion.
- Regroup in the Chinese Borders: now follows Operation Storm instead of the two Seoul focuses. It is available during the war while Seoul is not held, and gives 10 army experience.
- Form the Korea-China Joint Command: needs the war and a PRC that exists and is not hostile, and is bypassed if the PRC is gone or at war with Korea. It sends a proposal (KPA_Purge.103) and, if accepted, both countries get 10 army experience.
- Tactical Retreat: available during the war while Seoul is not held, and gives 10 command power. It is bypassed after a UN ceasefire, if South Korea is gone, or at peace after 26 July 1953.
- Continue the Struggle Abroad: needs the war, a non-hostile PRC and the loss of Pyongyang. It prepares the exile fallback and improves PRC opinion of North Korea.
- Participate in the Armistice Talks: can no longer be clicked and can follow either Tactical Retreat or Operation Storm. It completes itself after a UN ceasefire, if South Korea is gone, or at peace after 26 July 1953.
- The Fatherland Liberation War: a new tooltip explains that the war opens, the UN ceasefire timetable starts and the opening offensive bonus lasts 35 days. Effects on the USA, USSR, PRC and ROC now only run if those countries exist.
- Reeducate South Chosen Puppet Prisoners of War and Discuss the Return of Prisoners of War are now mutually exclusive. Both need peace with South Korea and are bypassed if it is gone.
- Reeducate South Chosen Puppet Prisoners of War: costs 2% stability and South Korea's opinion of the North drops slightly. Historical AI never takes it.
- Discuss the Return of Prisoners of War: gives a small mutual opinion gain with South Korea. Historical AI prefers it.

### The August 1956 crisis and leadership
- Change in the Leadership of Soviet Union: can no longer be clicked. It completes when Stalin dies, the USSR no longer exists, or someone other than Stalin rules the USSR after 5 March 1953.
- The August Faction Incident now opens a choice. Unwelcome Visit of Mikoyan and Peng (Kim stays) and Blistering Criticism of Kim's Leadership (coalition) are mutually exclusive, historical AI picks Kim, and non-historical AI weighs both equally.
- Resigning of Kim Il Sung: records that Kim has resigned. Formation of Kim-Pak-Choe Triumverate needs this.
- Formation of Kim-Pak-Choe Triumverate: makes Kim Tu-bong the Maoist leader with Maoism ruling and no elections. It also removes the personality cult and adds Collective Leadership (+2% stability, -2% political power gain).
- Weaken the Personality Cult: now also adds Collective Leadership if the country does not already have it.
- Purge the Opposing Factions: the party apparatus bonuses are applied once instead of twice (+5% drift defence, +0.02 daily political power, -5 points to its stability modifier). Opinion penalties with the PRC and the USSR drop from large to medium and only apply if each exists.
- Launch Sweeping Purges: the two party-strength reductions of 2.5 points now apply. Before, they wrote to misspelled variables and did nothing.

### Spirits and economy
- Traitorous Bureaucracy, Intense Opposition and Diplomatic Protection from the Second World now expire after 730 days instead of lasting forever.
- Begin the Chollima Movement: raises development spending by one tier if it is below the cap. Otherwise it adds 15 development progress to the capital, or a home core, below development 5.
- Nationwide Reconstruction of Infrastructure: same as Chollima, but the progress goes to Pyongyang or a home core.
- Administrative District Reorganization: adds 15 development progress to the controlled capital, or an owned and controlled core, below development 5. It is bypassed if neither exists.
- Empower Han Sorya and Promote Russian Language Education: the old illiteracy spirit ladder is replaced with +2 literacy through the current education system. Han Sorya keeps its event, and the Russian education opinion gain with the USSR only applies if it exists.
- Enforce State Atheism: uses the current religion policy and shows its tooltip, instead of six outdated religion spirits.

### 1960s tree
- Moving to the 1960s tree now keeps completed focuses.
- Emphasize the Personality Cult is hidden if Kim resigned, and otherwise needs Kim ruling or his rule consolidated.
- Soviet-Korean Dispute can now follow The Path to Korean Socialism as well. It is available after Emphasize the Personality Cult or after Kim's resignation, which reopens Soviet diplomacy to the coalition.

### Descriptions and tooltips
- Invest in the Chongjin Textile Mill: the tooltip now lists exact effects (+2% consumer goods factor, +5% production efficiency cap, +2% research speed).
- The Guerilla Faction Triumphant now points at an existing personality cult tooltip. Receive Soviet and Chinese Economic Aid and Promote Russian Language Education show their real effects.
- 12 short focus descriptions were expanded to two sentences each.
- 50 missing English focus descriptions were written.

*Checked, no change needed: the succession milestone's state checks, and the Begin Post-War Reconstruction Process icon (sprite and DDS both exist).*

### Later fix
- This commit accidentally stopped Empower Han Sorya and Promote Russian Language Education from removing the starting Asian Illiteracy spirit (-25% research), and the later commit "restore paths dropped by priority-tree audit" fixed this with a new lighten_asian_illiteracy effect.

## Indonesia_50s (`cee592c46f`)

Reworks the Round Table path of the 1949 Indonesian tree so the Netherlands must agree to the union, and so the handover to the Hatta tree works when the Dutch, West Papua or the federal states are missing. Also cleans up generic rewards, debt, costs, the starting laws and seven descriptions.

### Dutch-Indonesian Union
- The Issue of Dutch-Indonesian Union: no longer puts Indonesia in the Dutch sphere, gives market access or sets the union for the Netherlands, West Papua and East Indonesia on its own. It now sends the Netherlands event indonesia.400 asking for a union.
- The Issue of Dutch-Indonesian Union: needs a living Netherlands at peace with Indonesia, and is bypassed if there isn't one. The opinion modifiers it used to add are gone.
- New event indonesia.400 (The Dutch-Indonesian Union): if the Dutch accept, both countries get the union, Indonesia joins the Dutch sphere and gets market access. Indonesia then pays the old costs: -10 PKI and -5 PNI local support in every state and -0.15 army capability.
- indonesia.400: if the Dutch decline, Indonesia is marked as having been refused and carries on alone. The AI accepts 80% of the time, and always accepts on historical focus.
- The request waits for an answer for 30 days at most. The accept option only works if Indonesia is still asking, is at peace with the Netherlands and has not yet reached sovereignty.

### Sovereignty and the Hatta handover
- Proclaim the United States of Indonesia: the Hatta tree now loads with completed focuses kept, so the earlier focuses and the Federalism status carry over. Before, loading the new tree wiped them.
- Proclaim the United States of Indonesia: Dutch state transfers now only happen if the union was accepted. Only states actually held by the Netherlands or a Dutch-held West Papua move to Indonesia, and Jakarta (state 842) only becomes the capital if Indonesia owns it.
- Proclaim the United States of Indonesia: white peace with the Netherlands only fires if the two are at war. Before it was called twice regardless.
- Proclaim the United States of Indonesia: East Indonesia, Butung and Larantuka only become federal states (negara bagian) if they exist and are Indonesian subjects, Dutch subjects under the union, or independent and at peace. Indonesia no longer takes states from unrelated overlords.
- Proclaim the United States of Indonesia: Butung and Larantuka join the Indonesian sphere only after they are Indonesian subjects. Before, the focus added them to the sphere even if they did not exist.
- Proclaim the United States of Indonesia: the federal state renames (Distrik Federal Djakarta, Negara Pasundan and others) only apply to states owned by Indonesia or its federal subjects.
- Proclaim the United States of Indonesia: the West Papua setup (Dutch New Guinea governor, Papua cores for Indonesia, colony status, leaving the faction) now needs the union, a living Dutch-subject West Papua, and Dutch or Papuan ownership of states 669 or 858.
- Proclaim the United States of Indonesia: the East Indonesia cabinet setup only runs if East Indonesia exists and is an Indonesian subject.
- Proclaim the United States of Indonesia: the army capability bonus is given once. Before, it gave +0.05 army twice along with the air and navy bonuses.
- The late Susanto cabinet event (Indonesian_National_Revolution.31) can no longer fire after sovereignty, so it cannot replace the Hatta cabinet.
- Mohammad Hatta Goes to Hague (indonesia.10) now only gives 25 political power. It no longer schedules the Round Table news event, the Dutch prisoners release event or the Susanto cabinet event.

### West Papua
- The Issue of Papua: needs the Netherlands or West Papua to own state 669 or 858 and be at peace with Indonesia. It is bypassed otherwise.
- The Issue of Papua: each state is only claimed and contested if a peaceful Dutch or West Papuan owner holds it. The existing "West New Guinea Remains Part of Netherlands" notice fires only when a claim applies.

### Debt
- The Debt Repayment Issue: needs the union talks to be finished first, unless there is no Dutch counterpart.
- The Leftover Debt Issue (indonesia.9): with the union, Indonesia books 1bn in Dutch debt at 3% over 15 years. Without it, the debt is domestic bonds.
- The Leftover Debt Issue: no cash is paid to Indonesia and nothing is taken from the lender's treasury. Before, the loan paid out from the reserve system. The tooltip now reads "Book 1 billion in inherited debt without a cash transfer" instead of 4B guilders.

### Focus rewards and costs
- The Return of Soekarno-Hatta: no longer turns the economy rentier and no longer gives +5% stability. Cost raised from 1.4 to 3.
- Remember the Revolution: removed +10% stability and the hidden +5% war support. The 10 army experience and the event "That Faithful Day of 17th August 1945" are now shown in the tooltip.
- Aftermath of Roem van-Roijen: the Roem Van Roijen Agreement spirit now lasts 365 days instead of forever. It is still removed at sovereignty.
- Prepare for Negotiations costs 5 instead of 8. Proclaim the United States of Indonesia costs 8 instead of 11.4.
- The Return of Soekarno-Hatta and Proclaim the United States of Indonesia now actually give their +25 and +75 credit rating progress. Both called the credit effect with the wrong capitalisation, so it did nothing.

### Starting laws
- Indonesia no longer starts with the old fixed worker, media and minority law spirits. A hidden startup event (indonesia.401) sets workers and media to level 4 and minorities to level 3, and leaves alone any law already set.

### Descriptions and UI
- Rewrote the descriptions of Aftermath of Roem van-Roijen, Remember the Revolution, The Return of Soekarno-Hatta, Prepare for Negotiations, The Issue of Dutch-Indonesian Union, The Issue of Papua and Proclaim the United States of Indonesia to two sentences each.
- Added tooltips for the new requirements on the Union, Papua and Debt focuses, a sovereignty tooltip, and text for event indonesia.400.

## Cuba_50s (`d8723cfec3`)

Reworked the Cuban 1950s tree so the 1958 election picks one route, the revolution result fires once, and every route hands over cleanly to the 1960s tree. It also gates American deals on a living, peaceful USA, swaps flat cash and permanent spirits for development, corruption, policy steps and timed spirits, and fills in all missing focus descriptions.

### 1958 election and route to the 1960s tree
- Delay the Elections: now costs 3 instead of 10 and follows straight from Batista's Coup. Before, it needed both Employ Torture and Purge the Officer Corps. It opens only after 3 November 1958 and only while the election is still unresolved, so it cannot be repeated.
- The election event CubaRepression.10 can now fire only once. Each option records which route won (revolution, Aguero or Sterling) before anything else happens.
- Historical default: with historical focuses on and the 1958 election game rule on default, the AI never picks Aguero or Sterling, so the revolution wins. Forced outcomes from the game rule still work.
- Revolution outcome: the event now does the whole takeover once. It completes The Fall of the Regime and The Cuban Revolution, installs Fidel Castro and the M-26-7 party with elections off, and clears the insurgency from Oriente, Sierra Maestra and Camaguey.
- Revolution outcome: it also removes One Party State, Repressive Government and Rights for People, and adds Revolutionary Fervor for 365 days. It then plays the revolution super event and news, loads the 1960s tree keeping completed focuses, and completes Victorious Blaze.
- The Elections of 1958, The Fall of the Regime and The Cuban Revolution are now marker focuses. They cannot be taken by hand and complete only when the election resolves, with tooltips saying so. Before, The Fall of the Regime and The Cuban Revolution carried the takeover effects themselves and could apply them twice.
- Aguero outcome: Andres Rivero Aguero's non-aligned party now takes power with elections off before he is made leader. Before, he became leader without his government taking office.
- Crush the 26th of July Movement: records the Aguero route and loads the 1960s tree keeping completed focuses. Before, it loaded the new tree and wiped earlier completions.
- Implement Land Reform: now records the Sterling route and loads the 1960s tree keeping completed focuses, with a tooltip saying Sterling's government carries on. Before, the Sterling route never moved to the 1960s tree.
- Scheduled tree swap: the automatic switch to the 1960s tree no longer fires while Cuba is already on it, while an Aguero or Sterling route is still unfinished, or while the election has been called but not resolved. When it does fire, it keeps completed focuses and records which president won.
- Consolidation of Power (1960s tree): no longer requires The Final Revolution and Bay of Pigs Victory as prerequisites. It opens after either of them or after Sterling's transition.
- Prosecution of Loyal Batista Followers (1960s tree): skipped automatically on the Sterling route.

### American relations
- Request American Mediation: the request now goes to the USA, which can accept or decline. If it accepts, Cuban insurgency drops by 15, kept between 0 and 100. Before, Cuba sent the event to itself and it cut insurgency by 85 with no choice.
- Request American Mediation: needs a living USA that is not at war with Cuba, and is skipped otherwise. Offer Amnesty is still required first.
- Request American Intervention: needs a living USA at peace with Cuba, and is skipped otherwise. The request event is only sent if this is still true on completion.
- American Weaponry, American Artillery, Import American Tanks and American Douglas A-20s: now also need peace with the USA, and are skipped if the USA is gone or at war. The equipment and its political power cost (10,000 rifles for 100, 300 guns for 100, 150 tanks for 125, 150 aircraft for 75) only apply if this still holds on completion.
- American Military Aid: needs a living, peaceful USA and is skipped otherwise. American Advisors now lasts 730 days instead of being permanent.
- Placate the American Corporations: now moves the economy one step toward a market economy and gives a small opinion boost both ways with the USA. Before, it added the permanent Laissez-Faire Economy spirit. It needs a living, peaceful USA and is skipped otherwise.

### Economy and development
- The Hotel Nacional Casino: no longer gives cash. It now raises corruption by 2 and still fires its event.
- The Habana Riviera: no longer gives cash or fires the casino event. It now adds 15 development progress to Havana, or to the capital if Havana is not held or already fully developed.
- Increased Gambling Kickbacks: no longer builds an office park and quietly makes corruption endemic. It now adds 10 development progress to the capital and raises corruption by 3, with a tooltip explaining it.
- Profit from the Drug Trade: no longer builds two office parks and quietly adds a corruption spirit. It now adds 10 development progress to the capital and raises corruption by 4, with a tooltip explaining it.
- A Hedonistic Playground: no longer builds an office park. It now adds 10 development progress to Havana, or to the capital as a fallback, and still fires the tourism event.
- Urban Investments: now adds 20 development progress to Havana, or the capital as a fallback, instead of the Urban Planning spirit.
- Expand the Sugar Plantations: now adds 15 development progress to Oriente and to Camaguey, each if Cuba owns, controls and cores it and it is not fully developed. If neither qualifies, the capital gets it once instead. Before, it built agricultural complexes in two random states.
- Establish the National Bank: now advances the credit rating instead of adding the National Bank spirit.
- Reform the Sugar Plantations: now replaces Sugar Crisis with a new Modernised Sugar Industry spirit (+5% agricultural complex construction speed). Before, it just removed the crisis.
- Cut Taxes: now lowers the corporate tax rate by one step instead of adding Tax Cuts for 750 days. It needs the rate to be above its minimum and is skipped with a tooltip when it is already at the floor.

### Policies and spirits
- Workers Wages: now raises worker protections to level 4 if they are lower. Before, it added the Increased Wages spirit and 100 political power.
- Ban Strikes: now sets worker policy to its lowest level through the normal policy system, with a tooltip. The 90-day union cooldown is kept. Before, it removed and added the union spirits by hand.
- Mass Censorship: now sets media policy to its lowest level through the normal policy system, with a tooltip. Before, it swapped the media spirits by hand.
- Restore Political Liberties: replaces Repressive Government with Rights for People. If there is no repression, it raises media policy to level 4 instead if lower.
- Subjugate The Other Parties: One Party State now replaces Repressive Government instead of stacking on it.
- The Cuban Police State and Mass Executions: Repressive Government (600 days) is only added if Cuba is not already a one-party state. Before, Mass Executions added it permanently.
- Empower Counter Paramilitaries: Paramilitarism now lasts 365 days instead of being permanent.
- The Praise of Civil Liberties: Rights for People now lasts 365 days and can still be revoked early.
- Encourage Foreign Investment: the investment spirit now lasts 730 days instead of 1,250.
- Public Works Campaign: Infrastructure Development now lasts 730 days instead of 1,825.
- Unleash a Reign of Terror, Expand the Secret Police, Mass Executions and Employ Torture: Gulag Politic, Death Squads, Widespread Executions and Expanded Gulags now each last 365 days instead of being permanent.

### Focus costs
- The Socarras Administration, Call a Constituent Assembly, The Cordial President, Suspend the Constitution of 1940, Offer Amnesty and Restore Political Liberties now cost 4 instead of 10. Industrial focuses keep their old costs.

### Descriptions and UI
- Wrote descriptions for all 79 focuses that had none or an empty one.
- Rewrote the short descriptions of Preservation of the Authentic Party, Establish Tribunal Accounts and The Cordial President in period voice.
- Added tooltips for the election markers, the corporate tax floor, Sterling's transition and the new consolidation requirement, plus a "Decline to mediate" option for the USA.

## SOV_Stalin — Soviet Union (`d74b248c99`)

This commit cleans up the Stalin tree and the Troika succession branch. It removes military gates from political focuses, fixes event firing, guards foreign effects, adds AI weights and backlash, and fills in missing descriptions and tooltips.

### Prerequisites and gates
- The 19th Congress of the Communist Party: no longer needs The Berkut System, Ramp Up Submarine Production and Invest in Supersonic Fighters. Its political prerequisites are unchanged.
- Purge the Leningrad Dissenters: no longer needs The Soviet Armed Forces. Hold The Pavlovian Session is now a drawn prerequisite line instead of a hidden requirement.
- Deportation of Jehovah's Witnesses: no longer needs The Soviet Army, Navy or Airforce. Purge the Leningrad Dissenters is now a drawn prerequisite alongside The Khabarovsk War Crimes Trials.
- Restore the Death Penalty: Stalin's Seventieth Birthday and The Khabarovsk War Crimes Trials are now drawn prerequisites instead of hidden requirements.
- Dismantle The Jewish Anti-Fascist Committee and Further Investigate The Mingrelian Affair: Arrest Abakumov is now a drawn prerequisite instead of a hidden requirement.
- Deport Georgian SSR Minority Populations: the requirement of any one of the three Nagorno-Karabakh focuses is now drawn as an either-or prerequisite line.
- Early Atomic Research & Strategic Science, Complete the Don Volga Canal and Complete Ukrainian Reconstruction now show readable requirements: the first Soviet nuclear test, the finished Don-Volga Canal, and the resolved Shukhevych insurgency. The logic is unchanged.
- Empower those Loyal to Stalin and Establishement of the Reformers Troika now explain their gates: which succession route was picked and that the Stalin succession event has resolved.
- Deport Traitorous Elements in Germany and Establish the German SSR now say they need Germany not to have reunified as a neutral state.

### Events and foreign relations
- The Khabarovsk War Crimes Trials: TUR_SOV.14 now fires as a country event, not a news event. The opinion hit with Japan is cut from large to medium both ways and only applies if Japan exists.
- Arrest Vasily Stalin, Execute Beria and His Adherents, Execute Ryumin, Execute Abakumov, Shatalin Commission and Pospelov Commission now fire SOV_STL.1 and SOV_STL.13 to .17 as country events instead of news events.
- The Campaign Against Rootless Cosmopolitans: Israel's opinion drop now only applies if Israel exists.
- Dismantle The Jewish Anti-Fascist Committee: the mutual opinion drop with Israel now only applies if Israel exists. The stability gain and event Stalin_Jew.1 are kept.

### AI
- Dismantle The Jewish Anti-Fascist Committee vs Further Investigate The Mingrelian Affair: the AI picks the Committee on historical play and the Mingrelian Affair under the Stalin-survival AI rule.
- Arrest the Treasonous Doctors vs Arrest The Beria Clique For Treason: the AI picks the Doctors on historical play and the Beria Clique under the Stalin-survival AI rule.
- Nagorno-Karabakh choice: under the Stalin-survival AI rule the AI now picks Transfer Nagorno-Karabakh to Armenia and avoids the other two options. Before, none of these had AI weights.

### Succession and the 20th Congress
- The 20th Congress of the Communist Party: a new tooltip says the Advisory Body leads to the Kaganovich tree, the Pospelov Commission to the Khrushchev tree, and other commissions to the Beria-Malenkov tree. Completed focuses are kept.
- The 20th Congress of the Communist Party: China's The Twentieth Congress of CPSU is now only completed if the PRC exists, has not lost the civil war, and has not already completed it. Before, it ran unconditionally.
- The 1957 Anti-Party Group event no longer schedules a second Removal Attempt Against Khrushchev 2,672 days later. The Khrushchev plan review still fires that event 10 days after its outcome.

### Economy and COMECON
- World Peace Council: no longer completed in the 1949 history setup and no longer locked. It is now a normal focus that gives a small opinion boost toward us from every other COMECON member and 1% stability.
- Set up the COMECON: stays completed at start. It is now explicitly bypassed, and its tooltip says it records the council already set up at campaign start.
- The Sixth Five Year Plan: no longer locked. It now raises development spending by one level if it is below level 4.
- Reorganize Operational Security Departments of MVD Into KGB: the one-time 5 money credit is removed. The KGB security spirit is kept.
- Continue to Condemn Bureaucratism and Corruption: the one-time 5 money charge is removed. The political spirit is kept.

### Spirits and costs
- Deport Georgian SSR Minority Populations: now costs 3% stability and adds Backlash to the Georgian Deportations for 365 days (-2% political power gain). Before, it had no downside.
- Purge the Leningrad Dissenters, The 19th Congress of the Communist Party, Arrest the Treasonous Doctors and Arrest The Beria Clique For Treason drop from 12 to 5 points. Arrest Abakumov, Dismantle The Jewish Anti-Fascist Committee and Further Investigate The Mingrelian Affair drop from 10 to 5. Together this saves 215 days.

### Descriptions and UI
- Eastern Europe Secured, Western Europe Divided, Establish Eastern Communism, Prevent Communist Deviations and Avoid Direct Conflict now state their win condition and that they complete automatically after 14 May 1955.
- 79 focuses that had no English description now have one, mostly in the Troika and post-Stalin branch.
- 24 short descriptions are expanded, including the Don-Volga Canal, MiG-15, Project 30bis, the German and Korean SSRs, the Central Asian transfers, the Khabarovsk trials and both Party Congresses.

*Checked, no change needed: overlapping focus positions on separate succession routes; the prefab building focus icon.*

## EGY_50s — Egypt (`48e1c16be4`)

This commit cleans up the Egyptian 1950s tree. Rewards that handed out free money, buildings or foreign spirits now use CWIC development, policy and corruption systems, foreign and war focuses check that the other country still exists, and the RCC and election paths now track which branch was taken.

### Revolution, RCC and elections
- Black Saturday: the Black Saturday news event can now fire any time after 26 January 1952 while Egypt has the 1950s tree, instead of expiring on 1 March 1952. It only completes the focus when Egypt has this tree, and the focus is bypassed once the event has fired.
- RCC crisis event (RCC_Crisis.1): the game rule now picks the Nasser, Naguib or Mohieddin outcome directly, and with no rule forcing a choice the AI keeps its default 80/10/10 split. Before, a historical-focus weight of 1000 overrode the split.
- RCC crisis event: each outcome now records which leader won. Naguib Consolidates Power, Nasser Consolidates Power and Kahlid Mohieddin Coup are bypassed for the leader who already won the event.
- Election event: each result (Naguib, Ikhwan under Hudaybi, Ikhwan under Qutb, Wafd) now records itself before completing its focus. Naguib Victory, Ikhwan Victory, Hassan Al Hudaybi, Sayyid Qutb and Wafd Victory are bypassed for the matching result.
- Election event: the Hudaybi result now completes Ikhwan Victory before Hassan Al Hudaybi, matching the Qutb result.

### AI plans
- The historical Egypt AI plan now only runs on the 1950s tree and before Nasser takes over. It follows a set opening: The Mad King, The Egyptian Revolution, Establish the RCC, Abolish the Monarchy, Conflicts in the RCC. Before, its focus list was empty.
- New historical Nasser AI plan: once Nasser wins the RCC contest, the AI takes Constitutional Reforms, Nationalize the Suez Canal, Establish the National Union and Formation of the UAR. Old saves where Nasser Consolidates Power is already done also pick this plan up.
- Socialism with Arab Characteristics: the historical AI on the Mohieddin path weights it 5 times higher when the Soviet Union is gone or at war with Egypt.

### Suez, UAR and Sudan
- Nationalize the Suez Canal: now opens after 25 July 1956 (was 6 June 1956) and only while Britain still owns state 743 or 1279. It is bypassed once the Suez Crisis is over, or after that date if Britain owns neither state.
- Suez nationalisation event (suez.2): only the canal states Britain actually owns are transferred. The 100 political power, 5% stability, the British, French and Israeli reaction events, the Bahrain and Qatar events and the news event now happen only after a successful transfer, and each only if that country exists.
- Constitutional Reforms: now follows Nasser Consolidates Power instead of Helwan Steel Works and Increase Healthcare Access.
- Increase Healthcare Access (Nasser branch) no longer needs Exile the Jewish Population. Expand Affordable Housing no longer needs it either.
- Secure Funding for the Aswan Dam no longer needs Golden Era of Egyptian Culture.
- Formation of the UAR: now follows Establish the National Union instead of the Aswan Dam. It needs a date after 1957, an existing, independent Syria at peace, and no Suez Crisis in progress, and is bypassed if Syria is gone or already Egypt's subject.
- UAR event (egypte.10): Syria only merges if it still exists, is independent, at peace and not at war with Egypt. Acceptance and refusal are now recorded separately for Egypt.
- Push for Annexation: needs Britain to exist and Sudan to still be a British subject, and only sends the request to Britain if that is still true.
- British reply to the Sudan request: the handover only happens if Sudan is still a British subject. A refusal is now recorded for Egypt.
- Partition of Sudan and Full Annexation: both need Sudan to exist as a British subject, and the annexation, South Sudan release, cores and news event only run if that is still true on completion. They are no longer mutually exclusive with The Republic of Sudan.
- The Republic of Sudan: now excludes Full Annexation and Partition of Sudan instead of Push for Annexation. It needs an independent Sudan at peace with Egypt, and Push for Annexation not taken or refused by Britain.
- The Republic of Sudan: now gives a small mutual opinion boost between Egypt and Sudan instead of a tooltip with no effect. It is bypassed if Sudan is gone or at war with Egypt.

### Alignment and military
- Align with Moscow: now needs the Soviet Union to exist and not be at war with Egypt. It sends a new Soviet event (egy_elect.20) where Moscow can accept Egypt into its sphere (85% AI) or decline (15% AI); both answers are recorded.
- Surplus Soviet Supplies: the 25,000 infantry equipment now needs a living Soviet Union not at war with Egypt. The focus is bypassed if it is gone or hostile, so the branch is not blocked.
- Socialism with Arab Characteristics: now moves Egypt one step toward a public economy and takes it out of any foreign sphere. Before, it did nothing.
- Purchase British Jets: the 50 jet CAS now needs Britain to exist and be at peace with Egypt. The focus is bypassed if Britain is gone or at war.
- Purchase British Vampires: the 30 jet interceptors now need Britain to exist and be at peace with Egypt, as does the focus itself. It is bypassed if Britain is gone or at war.
- Soviet Military Guidance: gives 10 army experience instead of the Syrian Soviet advisors spirit.
- Crush Israel: the war goal now needs Israel to exist and not already be at war with Egypt. The focus is bypassed if Israel is gone or already at war.
- Sponsor Palestinian Fedayeen: the Israeli event only fires if Israel exists, and the 100 political power is removed. The focus is bypassed if Israel is gone.
- Soviet Military Cooperation: the Soviet advisors spirit now lasts 730 days instead of forever.

### Economy and development
- Encourage Tourism: gives 10 development in Cairo if Egypt owns and controls it, otherwise in the capital. Before, it gave 2 off-map civilian factories.
- Reconstruction of Cairo: gives 20 development in Cairo or the capital. Before, it gave 4 building slots, 2 civilian factories and 2 infrastructure.
- Expand Affordable Housing: gives 15 development in Cairo or the capital. Before, it gave a building slot in every owned state.
- Jewel of the Nile: gives 20 development in the capital instead of the borrowed South African economic boom spirit for 1825 days.
- Fund Oil Barons: gives 15 development in state 552 instead of 25 free oil. It needs Egypt to own and control the state and is bypassed if the state is lost.
- The Gaza Strip: gives 10 development in state 801 instead of 200 political power. It needs Egypt to own and control Gaza and is bypassed if Egypt loses it.
- Helwan Steel Works: builds a steel factory in Cairo, or in another core state with room, instead of adding 25 steel. If no state has room, it gives 15 development in the capital.
- Secure Funding for the Aswan Dam: keeps its news event and now raises development spending by one level, up to level 4.
- Nationalization Programs and Nationalize Foreign Assets: each moves the economy one step toward public instead of adding the generic nationalised resources spirit.

### Corruption
- Endemic Corruption: raises CWIC corruption by 3% instead of adding the Soviet corruption spirit.
- Reduce the King's Spending: lowers corruption by 2% instead of removing the Soviet corruption spirit.
- Root Out Corruption: lowers corruption by 2% and removes the old Soviet corruption spirit if present. Cost drops from 10 to 4.
- Replace Corrupt Politicians: now lowers corruption by 2%. Cost drops from 10 to 4.
- Finalize Anti-corruption Reforms: now adds 10 credit rating progress. Cost drops from 10 to 4.
- Fate of The Former King: no longer needs Closer ties with the US. It still needs Rural Development and Finalize Anti-corruption Reforms.
- Guarantee High Living Standards For Friends: the corrupt bureaucracy spirit is now shown to the player instead of being added in secret.

### Policies and spirits
- Both Increase Healthcare Access focuses and Fund Better Healthcare: each raises healthcare spending one step, up to the cap, instead of adding the same healthcare spirit three times. Each is bypassed if healthcare is already at the cap.
- Reorganize the Palace Guard (was Create State Security Service): raises police spending one step instead of adding the spy network spirit. It is bypassed if police spending is already at the cap.
- Reduce Censorship: moves media policy to tier 3 if lower. Free Press moves it to tier 4 if lower. Before, both removed all media spirits and added a fixed one.
- Improve Worker Rights: moves worker policy to tier 4 if lower. Fulfill Labor Promises moves it to tier 3 if lower. Neither adds the permanent trade union spirit any more.
- Expand Women's Rights: moves women's rights policy to tier 4 if lower instead of adding a separate spirit. It is bypassed if already at tier 4 or above.
- Enforce State Atheism: sets religious policy to tier 2 (state atheism) instead of adding a separate spirit.
- Establish the National Union and Democracy, At Last: replace the Illegitimate Government spirit with their own spirit, only if Egypt has it. Before, they added their spirit on top.
- Political Crackdown, Ban Radical Movements and Establish Sharia Law: their spirits now last 365 days instead of forever.

### Descriptions and UI
- Rewrote 69 focus descriptions with focus-specific context of two to four sentences.
- Added English descriptions for Restructure the Royal Military, Student Radicalization, Nationalize the Suez Canal, Fulfill Labor Promises, Purchase British Vampires and Expand Cairo Airbases.
- Removed 136 empty duplicate reward blocks from focuses, keeping the ones with real rewards.
- Policy changes now use the policy system's own tooltips. The Republic of Sudan tooltip now says relations will improve.

*Checked, no change needed: Limit Israel's Influence icon*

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
