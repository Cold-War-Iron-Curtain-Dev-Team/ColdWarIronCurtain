# Opening China’s coast and interior, 1978–1992

**Design for future CWIC content.** Claude can use `/cwic-prc-sez`. Grok and other contributors can work directly from this guide on `post-mao-content`. Use the [national roadmap](../skills/cwic-prc-reform-era/references/roadmap.md) for the rest of the Deng path. The interactive map, approvals and investment decisions described here are planned features. The four empty hooks and the civil war map example are on `cwic-game-test`.

**One approval left.** Qingdao can use its dockyard to compete for export orders. Wuhan can supply machinery to Shenzhen, improve transport and then bid for its own Special Economic Zone (SEZ). Choosing Qingdao favors fast coastal growth. Choosing Wuhan spreads the gains inland. Funding the supplier alone also helps Wuhan and leaves the approval available.

[Historical path](#historical-path) · [Map and approvals](#map-and-approvals) · [City roster](#city-roster) · [Investment](#investment) · [Regional balance](#regional-balance) · [Script references](#script-references) · [Playtest cases](#playtest-cases)

## Historical path

**How to read the guide.** The chronology and script references describe the starting point. The design rules preserve the agreed player choices. Examples, city pitches, numerical thresholds, costs and bonus sizes are open to revision. When writing events, establish what happened in this campaign before describing the consequences.

| Milestone | Current CWIC behavior | Design for the player |
| --- | --- | --- |
| 1978–79 · Third Plenum | Deng’s option in `PRC_post_mao.4` establishes the path. `Emancipate_the_Mind` grants his paramount leader spirit. `Cut_a_Bloody_Path_Out` authorizes the experiment. | Preview the four pilots. Hua can remain in office. Keep the formal party leader and Deng’s influence separate. |
| 1980 · [First zones](https://newyork.china-consulate.gov.cn/eng/xbwz/zt/ljzg/200310/t20031021_5430836.htm) | The January bookmark has the authorization. `Shenzhen` becomes available after 25 August. | On focus completion open Shenzhen, Zhuhai, Shantou and Xiamen together. Each gets its own projects. All four are outside the approval limit. |
| 1984 · [Fourteen open coastal cities](https://www.forestry.gov.cn/c/www/dszl/366341.jhtml) | `Fourteen_Coastal_Cities` follows Shenzhen and becomes available after 3 May. | Give all fourteen access to investment. Full zone status still requires a bid. Open the first inland supplier links as successful pilots need inputs. |
| 1988 · [Hainan](https://www.forestry.gov.cn/c/www/yaowen/5313.jhtml) | `Hainan` requires the fourteen cities and either economic doctrine. Its national zone upgrade depends on the current spirit. | Reserve the island’s opening. Use focus completion to recognize it even if restrictions prevent an upgrade. Keep the existing local reward and follow-up event. |
| 1989 · Political crisis | `PRC_post_mao.20` recalculates pressure when the funeral event fires. Different political choices can change the course of the protests. | Show the cost of neglecting inland development before the assessment. Preserve the existing historical and alternative outcomes. |
| 1990 · [Pudong](https://english.shanghai.gov.cn/en-CityTour/20250530/b8fbbd2155c4468bab9b363a5e6c566a.html) | `Pudong` follows either sanctions response. Both later economic endings require it. | Keep this district’s opening independent of any earlier Shanghai bid. Never let a spent approval or policy freeze block it. |
| 1992 · Southern Tour and Congress | `The_Southern_Tour` and `The_Soviet_Lesson` are mutually exclusive. Both lead to `The_Fourteenth_Congress`. | The Tour releases saved approvals. Check regional development at the subsequent Congress under either settlement. |

The 1984 decision opened port cities to investment. A full SEZ for an additional port or inland supplier is a player-created alternative. Keep the island of Hainan and Shanghai’s Pudong district recognizable as distinct openings. The dates in the focus tree tell players when they can begin a focus.

## Map and approvals

**Select a state, then a city.** Give the reform decisions their own interactive regional map. The civil war panel provides a working example of state selection. Its visibility flag, support values and campaign objectives belong to the civil war. Selecting a region should cost nothing and leave active projects in other regions running.

| What the player sees | What the selection should explain |
| --- | --- |
| National summary | Spendable and frozen approvals, the next reform requirement, distinct states with successful projects, and whether the regional gap is growing or shrinking. |
| Selected state | Shared infrastructure, development, recent investment and why the state contributes to one side of the gap. Name a practical inland action when the gap is widening. |
| City decisions | Current role, projects, missing requirements, available firms, cost, duration and effect on the gap. Explain why a bid must wait. Keep interrupted projects easy to find. |
| Confirmation | Name the city, what the choice spends, what survives a cancellation and which benefits are conditional. Selecting a qualifying city alone never promotes it. |

**Three separate records.** Keep the city’s role, selected partner and project history with the city. Keep building and development gains with the host state. Keep approvals, reform milestones and the balance between regions with the country. A factory in Shenzhen can help Zhuhai meet a state requirement. It cannot complete Zhuhai’s project.

### From supplier to zone

1. Let coastal candidates invest once opened. Let an inland city supply an operating zone before it can bid. A supplier contract needs no SEZ approval. For example, make the first contracts available after Fourteen Coastal Cities and one successful pilot.
2. Check the host state’s ownership, control, infrastructure and development. A starting balance proposal is level 2 each for `state_infrastructure` and `state_development`. Check current campaign values. Keep preparatory work available below the thresholds.
3. Check the city’s specialization. A port might need a dockyard, a machinery center a civilian or steel factory. Inland cities also need a completed supplier project. If all building slots are full, recognize existing capacity and offer a funded upgrade of an existing enterprise where an equivalent is needed. A full progress bar alone does not prove that a factory exists.
4. Mark a qualifying bid ready. Show eligibility even if all approvals are spent or frozen. Recheck eligibility, policy and available approvals when the player confirms. Consume one approval only on a successful new designation. Keep other qualified cities available.

### How approvals accrue

**Design rule.** Later rounds need reforms and successful investment in more than one state. Count completed supplier and zone projects. Record each state once for this review even if several cities succeed there. Remember earlier work regardless of focus order. Neither Hainan nor Pudong consumes or donates an approval.

**Example balance.** Award two approvals on Fourteen Coastal Cities. From 1987–88 onward, award two more once the player has that focus, either economic doctrine and successful projects in two states. Recheck as milestones arrive so a late reform can still qualify. Award each round once across reloads and policy changes.

| Campaign example | Completed cities | Distinct states | Development condition for the second round |
| --- | --- | --- | --- |
| Two neighboring projects | Shenzhen and Zhuhai | 1569 | One more state needed |
| Coastal concentration | Shenzhen and Shantou | 1569, 592 | Met, with a wider coastal lead |
| Inland supply | Shenzhen and Wuhan | 1569, 1792 | Met, with benefits reaching inland |

### Chen Yun’s restrictions

**Design rule.** `Chen_Yuns_Birdcage` unlocks the policy choice. Its follow-up `Big_Plan_Small_Freedom` freezes new discretionary designations. Keep earning approvals in reserve. Existing zones can invest, projects can finish and inland suppliers can qualify. The four pilots and both reserved openings remain available. A qualified Wuhan can wait for the Tour without losing completed work.

**Focus order to handle.** The current Big Plan reward removes zone tiers 2 and 3. The Tour removes Birdcage but leaves `PRC_80s_zones_fenced`. A later author should reconcile the national benefits from completed milestones, including a freeze before the fourteen cities or after Hainan. Apply one appropriate set of benefits and never replay local rewards.

**Suggested precedence.** Give the completed Tour priority over a late Big Plan. Release the saved balance once, with the player still choosing its recipients. Under the Soviet Lesson retain the restrictions and continue domestic and supplier projects. Deng’s elder spirit can already have replaced his paramount leader spirit at this point.

## City roster

The **four pilots and two reserved openings** have their own routes. The **44 candidates** below combine the fourteen open cities with thirty proposed inland suppliers. State numbers refer to CWIC’s map. The pitches and criteria are prompts for writers, not claims about historical factories or contracts. Use the common requirements above for every discretionary bid.

### Founding and reserved locations

| Location | State | Opening | First decision to explore |
| --- | --- | --- | --- |
| Shenzhen | 1569 | Founding SEZ | Assemble electronics for export or train domestic component makers. |
| Zhuhai | 1569 | Founding SEZ | Expand ferry freight or invest in precision assembly. |
| Shantou | 592 | Founding SEZ | Refit a processing plant or recruit investors for export workshops. |
| Xiamen | 595 | Founding SEZ | Fund container handling or improve machinery suppliers. |
| Hainan | 591 | Reserved focus | Compare island logistics with agricultural processing. |
| Pudong | 613 | Reserved focus | Connect new offices to freight terminals across the Huangpu. |

### Fourteen coastal candidates

| City | State | Project pitch | Example evidence for a bid |
| --- | --- | --- | --- |
| Dalian | 610 | Refit export vessels | A working repair yard |
| Qinhuangdao | 1556 | Upgrade bulk cargo handling | A completed rail transfer terminal |
| Tianjin | 609 | Expand machinery exports | A civilian factory with an export order |
| Yantai | 1580 | Refrigerate food shipments | A completed cold store |
| Qingdao | 1571 | Service merchant ships | A dockyard |
| Lianyungang | 1572 | Link inland suppliers to the port | A completed freight interchange |
| Nantong | 1573 | Modernize textile finishing | An upgraded mill |
| Shanghai | 613 | Supply industrial machinery | An export workshop outside the Pudong project |
| Ningbo | 596 | Consolidate container traffic | A completed cargo terminal |
| Wenzhou | 1574 | Equip small workshops | A cooperative order delivered |
| Fuzhou | 595 | Assemble electrical goods | A technician training program completed locally |
| Guangzhou | 1569 | Connect exporters with inland firms | A trade fair order fulfilled |
| Zhanjiang | 1577 | Process agricultural exports | A processing plant with port access |
| Beihai | 1578 | Build a coastal fishing fleet | A dockyard or a completed marine workshop |

### Thirty inland candidates

Each city first completes supplier work. The examples below give that work a local purpose and suggest what the city could still need to qualify. Offer domestic routes even for technical projects.

| City | State | Supplier project | Example specialization requirement |
| --- | --- | --- | --- |
| Wuhan | 1792 | Machine parts for Shenzhen | A civilian or steel factory |
| Yichang | 620 | River cargo for coastal exporters | A freight wharf |
| Xiangyang | 620 | Vehicle components | A machine shop upgrade |
| Changsha | 602 | Equipment for southern factories | Industrial tooling capacity |
| Hengyang | 602 | Freight consolidation for Guangzhou | A rail transfer yard |
| Nanchang | 600 | Parts for electrical appliances | A trained assembly workforce |
| Hefei | 606 | Motors for coastal workshops | An electrical engineering program |
| Wuhu | 1785 | Processed grain for urban markets | A river warehouse |
| Zhengzhou | 607 | Consolidated freight shipments | A freight depot |
| Luoyang | 607 | Farm machinery for export | A heavy machinery workshop |
| Kaifeng | 607 | Packaged food for port cities | An agricultural complex |
| Taiyuan | 615 | Rolled steel for machine shops | A steel factory |
| Harbin | 714 | Industrial turbines | A technical training center |
| Qiqihar | 2110 | Machine tools for vehicle plants | A precision tooling upgrade |
| Daqing | 714 | Fuel for export transport | A processing facility |
| Changchun | 328 | Commercial vehicle assemblies | A civilian assembly plant |
| Jilin | 328 | Industrial chemicals | A processing safety upgrade |
| Datong | 615 | Coal deliveries to northern ports | A freight loading facility |
| Chongqing | 601 | Engines for river transport | A civilian or steel factory |
| Chengdu | 1978 | Electronic components | Technician training with domestic or foreign support |
| Guiyang | 603 | Instrument parts | A quality inspection workshop |
| Kunming | 325 | Processed crops | An agricultural complex |
| Guilin | 2031 | Electrical instruments | A precision assembly shop |
| Nanning | 594 | Produce shipments for Beihai | A refrigerated depot |
| Xi’an | 1786 | Industrial controls | A research and production partnership |
| Baoji | 622 | Rail equipment | A machine tool workshop |
| Lanzhou | 283 | Industrial feedstocks | A processing plant |
| Yinchuan | 616 | Packaged agricultural goods | A food processing upgrade |
| Xining | 1994 | Processed wool | A textile finishing shop |
| Ürümqi | 617 | Long-distance freight | A distribution depot |

### Map details that affect design

- **Use an explicit city list.** The victory point labels omit Shenzhen and Zhuhai and repeat Nantong. Use one Nantong decision in 1573. For Lianyungang use the point marked Xinhailian in 1572. See the [1961 State Council decision, printed page 255](https://www.gov.cn/gongbao/shuju/1961/gwyb196113.pdf#page=1).
- **Check the host, even when its label differs.** Wuhan uses Wuchang (province 4619), Xi’an uses province 1976 in state 1786, and Ürümqi uses the point labeled Dihua (4709). Check city names against both the province list and the state map.
- **Keep city rights separate.** Guangzhou shares 1569 with Shenzhen and Zhuhai. Fuzhou shares 595 with Xiamen. Shanghai and Pudong both use 613. An existing zone in the state neither grants a neighbor an approval nor blocks its bid.
- **Preserve the original reward locations.** The current Shenzhen focus grants improvements in the Pearl River Delta (1569) and West Fujian (1576). The Xiamen project belongs in Fujian (595) and Shantou in Guangdong (592). Do not move the focus rewards or give them a second time when city projects appear.
- **Example using the January 1980 histories.** Qingdao and Wuhan both have state development 3 and state infrastructure 1. Qingdao already has a dockyard. Wuhan has a civilian factory. Under the example level 2 thresholds both need transport improvements and Wuhan still needs a supplier project. Recheck the live state, especially in a campaign that began in 1949.

## Investment

**Design rule.** Keep domestic funding viable for every required step. A multinational corporation already operating in China can offer a specialized project in its sector. The city chooses how to invest. National rules still govern company entry and concessions.

**Example offer.** Shenzhen can use domestic resources to build an electronics plant. If IBM is active in China, the player could choose a joint venture that offers technician training on completion. Show both offers, committed construction capacity, expected finish, local gains and the bonus at risk. The existing PRC water project illustrates a timed decision using one civilian factory for 180 days. Treat its cost and duration as a reference.

### Check the firm

- With the economy enabled, look for the named firm’s **positive presence in China**. For example, `corp_ibm_presence_electronics` must exist and exceed zero. A sector total can include other firms. An invitation may never turn into an investment.
- A city project should neither invite a company automatically nor change national concessions. `cwic_action_authorize_concessions` already costs five stability points. Keep this national decision visible to the player in its own context.
- Nationalization can reduce a firm’s presence by one level. A drop from two to one leaves an active partner. One to zero removes it. The temporary restriction on repeating nationalization is separate from presence.
- With the economy disabled, offer domestic funding and locally driven development. Company values can be frozen. Avoid requiring an investor, a live treasury or monthly funded development to qualify a city.

### If the partner withdraws

**Design rule.** Give the player three responses. The recovery terms below are proposals. Pause the affected project once, identify the missing firm and show what each option preserves. An active firm elsewhere in the sector should never silently take over.

| Player decision | Proposed result | If circumstances change |
| --- | --- | --- |
| Take over domestically | Keep work already done. Resume on domestic terms without the partner bonus. | Keep this available if the player cannot find a replacement. |
| Seek a replacement | Let the player choose another eligible firm in that sector. Negotiation costs time but can preserve the bonus. | Recheck the new firm before resuming. If the search fails, allow takeover or abandonment. |
| Abandon the project | Release committed capacity. Grant no completion reward and no credit toward further approvals. | The city keeps its status. The designation stays spent. |

At completion, confirm control of the host state and the project’s identity. Credit each completed project once. If the state changes hands, protect against paying the new owner or repeating a reward on recapture. A change of partner, a reload or promotion of a supplier cannot count as another completion.

## Regional balance

**Design rule.** Concentrating investment on the coast should offer attractive early growth. Inland suppliers should offer a credible way to spread that growth before they win full zone status. Track both finished projects and changes in ordinary industry, infrastructure and state development.

### An example accounting method

1. **Start from the campaign.** When Shenzhen opens the pilots, take the initial readings once. Keep existing buildings valid for eligibility. Give no improvement credit for the capacity a state already had. Use the same starting milestone for a 1949 campaign and the January 1980 bookmark.
2. **Compare regions.** A practical first pass uses the 23 states from the Coast objective as the coastal group and the remaining owned and controlled PRC core states in the regional plan as the inland group. Keep the groups distinct. Include construction outside the named city decisions. Count each host once, regardless of the number of cities there.
3. **Measure new capacity.** Track completed city and supplier projects, civilian and steel factories, state infrastructure, and lasting development gains. Combine level and progress when a state advances, since progress resets at each level. Record the value before and after an explicit project so a building or progress increase it grants cannot earn the same credit again.
4. **Keep the comparison stable.** A weekly review can compare each state with its earlier high. After a break in control, resume from the current reading without counting a recapture or a rebuild as fresh growth. Preserve earlier highs on reload. A weekly check can miss short changes of control and cannot always identify which focus supplied a building.
5. **Show the effect.** For a first balance pass, compare gains per participating state so the larger group does not win by size alone. Show the leading region, what caused the latest change, and an affordable inland action. Tune the weights, warning threshold and minimum duration after testing both starts. Let suppliers open before a persistent gap carries political costs.

**Worked example.** A Wuhan supplier project delivers a factory. That is one inland investment and one successful state for the approval review. The next weekly count sees the factory but adds no second investment. A later ordinary transport upgrade also narrows the gap. It adds no new successful project. If Wuhan has no approval available, both improvements still matter.

### 1989 pressure

`PRC_post_mao_calendar` can call `PRC_post_mao.20` from 15 April 1989 when its conditions are met. `PRC_80s_count_pressure` starts from zero. A persistent disparity should be considered during that calculation. Writing to the score earlier in the campaign would lose the change.

**Balance proposal.** Add at most one point for a severe, sustained gap before the historical AI limit of 3–5. Allow completed inland work to remove the contribution before the assessment. Check both funeral choices. One uses `PRC_80s_open_spring` with a threshold of 3, while the other can trigger large protests at 2. The existing inflation, corruption and zone stability effects already matter. Avoid charging the same imbalance again through those systems.

Keep this one factor among many. Follow the [national roadmap’s 1989 guidance](../skills/cwic-prc-reform-era/references/roadmap.md) on the protests, the crackdown and the alternative outcomes. Later investment cannot change how the crisis was resolved.

### 1992 recognition

**Design rule.** Count substantial inland development that closes the gap or keeps it small as a fifth way to earn a modernization achievement. Require actual inland work. An empty investment record earns nothing. Recognize progress during a freeze and under either economic settlement.

`The_Fourteenth_Congress` checks Hybrid Rice, the Daqin Coal Railway, Televisions for the Villages and Programme 863. Keep its threshold at two. Add regional success once to that test. The existing reward grants two extra stability points and reduces remaining street protests by one level. Preserve the separate reward for `Quadruple_by_the_Year_2000`.

| Existing goals met | Regional achievement | Result of the modernization check |
| --- | --- | --- |
| None | Yes | One achievement, below threshold |
| One | No | One achievement, below threshold |
| One | Yes | Full reward once |
| Two or more | Either | Full reward once, no additional payout |

## Script references

The [PRC reform guide](../skills/cwic-prc-reform-era/SKILL.md) explains the four country hooks. The [validation guide](../skills/cwic-prc-reform-validation/SKILL.md) explains the checker and campaign setup. These shared guides came from `development-branch`. The post-Mao focus tree is present on `post-mao-content`. The reference scripts on `cwic-game-test` at `9561ef314d` also include the four empty hooks and the selectable civil war map. Use that revision for the hook checker and the map example. Look up the current revision before editing.

The game paths below start in `Cold War Iron Curtain/`. From the repository root, inspect the game branch without switching another contributor’s checkout.

```sh
git log -1 --oneline HEAD
git show "HEAD:Cold War Iron Curtain/common/national_focus/PRC_80s.txt"
git log -1 --oneline cwic-game-test
git show "cwic-game-test:Cold War Iron Curtain/common/national_focus/PRC_80s.txt"
```

Focus names in this guide omit the `PRC_80s_` prefix. The following files have distinct responsibilities.

| Question | Files and starting points |
| --- | --- |
| Which milestone has occurred? | `events/PRC_post_mao.txt`, `common/national_focus/PRC_80s.txt` and `common/scripted_effects/PRC_80s_scripted_effects.txt`. Compare `PRC_post_mao.4.a`, `PRC_80s_complete_seventies` and `PRC_post_mao_calendar`. |
| What already pays a reward? | `common/ideas/PRC_80s.txt` and the focus rewards. The Coast counts office parks, Shekou counts dockyards and the higher zone tiers already affect office construction, income and stability. |
| How can the player select a state? | `interface/PRC/PRC_CCW.gui`, `common/scripted_guis/PRC_CCW.txt` and `localisation/english/PRC_CCW_l_english.yml` show the regional map. `common/decisions/PRC_50s.txt` has timed state projects. |
| Where does a city belong? | Compare `history/states/`, `localisation/english/victory_points_l_english.yml` and `map/railways.txt`. A drawn railway alone cannot guarantee freight can move in a particular campaign. |
| Which counts survive a level change? | `common/on_actions/PRC_80s_on_actions.txt` runs `PRC_80s_count_objectives` weekly. See `common/scripted_effects/CWIC_state_development.txt` for `cwic_add_development_progress` and `common/scripted_effects/CWIC_GDP_Growth_Effects.txt` for consecutive ownership checks. |
| Can a firm participate? | `common/scripted_triggers/cwic_mnc_triggers.txt`, `common/scripted_effects/CWIC_MNC_Effects.txt` and `common/scripted_guis/Finance_Tab.txt` govern access and concessions. Check `common/scripted_triggers/CWIC_game_rule_triggers.txt` first. |
| Did the specific partner leave? | Trace `common/decisions/CWIC_MNC_Targeted_Nationalization.txt` to `cwic_mnc_nationalize_ibm_electronics` in `common/scripted_effects/CWIC_MNC_Generated_Effects.txt`. Check the named firm on the host country. |

**Hook boundaries.** `PRC_80s_on_deng_plenum` belongs to the live Deng choice. `PRC_80s_on_1980_ready` follows setup and can also run during save repair. `PRC_80s_on_party_leader_change` can run three times. `PRC_80s_on_southern_tour` belongs to the Tour alone. The Congress is a separate downstream check. No hook needs a gameplay body for this documentation handoff.

## Playtest cases

These cases describe what to verify when the feature is built. The existing hook checker validates placement and empty bodies. It cannot establish that city decisions, map selection or political outcomes work in play.

| Try this | Expected observation |
| --- | --- |
| Reach the Plenum from 1949, then compare January 1980 and an older save that runs setup again. | The live Deng choice runs once. The bookmark has authorization without replaying the Plenum or its earlier events. The pilots wait for Shenzhen. No duplicated opening rewards. |
| Inspect Shenzhen and Zhuhai, start separate projects, select Wuhan and reload. | Both cities remain distinct under 1569. Their projects persist and credit only one successful state. Map selection spends nothing. |
| Complete the doctrine and coastal opening in opposite orders. Spend every approval before Hainan and Pudong. | Each earned round pays once. Both reserved focuses still open their locations and cannot supply transferable approvals. |
| Qualify Wuhan without a spare approval. Repeat with full slots and the economy disabled. | Preparation and domestic investment still work. The city can wait for an approval. Its gains reduce the gap. |
| Reduce IBM from two levels to one, then to zero while another firm is present. Try each response, including a failed replacement search. | Only the loss of the last level interrupts the venture. No automatic replacement. No bonus after abandonment or duplicate credit after takeover. |
| Take Big Plan before Fourteen, after Hainan and after the Tour. Compare the Soviet Lesson. | Check the proposed order rules. Existing work continues, balances are conserved and only the Tour releases frozen approvals. No overlapping zone spirits. |
| Compare an ordinary factory with one built by a supplier. Lose and regain control, then save and reload. | Each gain counts once. Only a successful project counts for approvals. Recapture and reload create no extra progress. |
| Compare coastal investment with a matched inland campaign before both 1989 funeral choices. Repeat with historical AI. | The warning is actionable. A resolved gap contributes no pressure. Respect the existing political thresholds and AI bounds. |
| Reach the Congress through both settlements with zero, one and two existing goals. | The table above holds, including when protests have already ended. Keep the Quadruple reward independent. |
