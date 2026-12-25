# CWIC 国家精神の補正一覧

このリポジトリの `common/ideas` で `ideas → country` に属する国家精神を調査。数値が直接指定されたキーを、記述するブロック別に掲載しています。

・**標準候補** はこのMODに独自定義がない使用例です。エンジンでの有効性は未検証です。  
・**独自・参照あり** は独自定義に加えて `common` または `events` のテキストに `modifier@キー` の参照があります。参照条件や適用範囲は各リンクで確認してください。  
・**独自・要確認** はその直接参照が見つからないものです。定義や表示だけでは効果は保証されません。  
・値は実例です。0.1 が10%に相当する割合、固定加算、時間、個数などが混在します。効果名は日本語の要約で、英字の大小や綴りはMODの記述を維持しています。

法律・顧問限定の記述、装備別の補正、研究ボーナス、変数を参照する動的補正は集計の対象外です。分類はゲーム内の用途による便宜的なものです。

## 経済（132キー）

### 経済 ／ `modifier`（128件）

| キー | 意味 | 記述例の値 | 区分 | 国家精神の例 | スクリプト参照例 |
|---|---|---:|---|---|---|
| `agricultural_complex_production_bonus` | 農業施設の生産補正 | `0.025` | 独自・参照あり | [New_Ideologies_Ideas.txt L13744](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13744) | [IC_Industrial_Pulse.txt L279](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Industrial_Pulse.txt#L279) |
| `agricultural_industrial_complex_income_adjustment` | 農業施設の収入調整 | `-0.25` | 独自・要確認 | [Dom_Ideas_Demo.txt L168](../Cold%20War%20Iron%20Curtain/common/ideas/Dom_Ideas_Demo.txt#L168) | — |
| `aircraft_manufacturer_cost_factor` | 航空機設計社コスト | `-0.10` | 標準候補 | [yugoslavia.txt L532](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L532) | — |
| `arab_league_trade_penalty_adjustment` | アラブ連盟の貿易ペナルティ調整 | `0.5` | 独自・要確認 | [New_Ideologies_Ideas.txt L6649](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L6649) | — |
| `arms_factory_throughput` | 軍需工場処理能力 | `0.05` | 独自・要確認 | [soviet.txt L2776](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2776) | — |
| `base_fuel_gain` | 基礎燃料獲得量 | `20` | 標準候補 | [paraguaya.txt L112](../Cold%20War%20Iron%20Curtain/common/ideas/paraguaya.txt#L112) | — |
| `base_fuel_gain_factor` | 基礎燃料獲得補正 | `-0.05` | 標準候補 | [soviet.txt L3143](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L3143) | — |
| `cg_basic_output_factor` | 基礎消費財生産 | `0.05` | 独自・参照あり | [british_focus.txt L31](../Cold%20War%20Iron%20Curtain/common/ideas/british_focus.txt#L31) | [IC_Consumer_Goods.txt L901](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L901) |
| `cg_demand_factor` | 消費財需要 | `0.03` | 独自・参照あり | [finland.txt L148](../Cold%20War%20Iron%20Curtain/common/ideas/finland.txt#L148) | [IC_Consumer_Goods.txt L562](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L562) |
| `cg_durable_output_factor` | 耐久消費財生産 | `0.03` | 独自・参照あり | [finland.txt L149](../Cold%20War%20Iron%20Curtain/common/ideas/finland.txt#L149) | [IC_Consumer_Goods.txt L905](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L905) |
| `cg_electronics_output_factor` | 電子機器生産 | `0.10` | 独自・参照あり | [JAP_Ideas.txt L870](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L870) | [IC_Consumer_Goods.txt L913](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L913) |
| `cg_input_floor` | 消費財投入量の下限 | `0.40` | 独自・参照あり | [SGP.txt L25](../Cold%20War%20Iron%20Curtain/common/ideas/SGP.txt#L25) | [IC_Consumer_Goods.txt L952](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L952) |
| `cg_rare_earth_relief` | 希土類制約の緩和 | `0.20` | 独自・参照あり | [JAP_Ideas.txt L871](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L871) | [IC_Consumer_Goods.txt L742](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L742) |
| `cg_vehicles_output_factor` | 車両消費財生産 | `0.10` | 独自・参照あり | [JAP_Ideas.txt L869](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L869) | [IC_Consumer_Goods.txt L909](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L909) |
| `cic_construction_boost` | 建設ライン速度ブースト基礎値 | `0.05` | 標準候補 | [VIN.txt L299](../Cold%20War%20Iron%20Curtain/common/ideas/VIN.txt#L299) | — |
| `cic_to_overlord_factor` | 宗主国への民需工場 | `-0.20` | 標準候補 | [WPA_49.txt L31](../Cold%20War%20Iron%20Curtain/common/ideas/WPA_49.txt#L31) | — |
| `civilian_factory_use` | 民需工場の使用 | `2` | 標準候補 | [belgium.txt L159](../Cold%20War%20Iron%20Curtain/common/ideas/belgium.txt#L159) | [IC_Trade_Scripted_Effects.txt L984](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Trade_Scripted_Effects.txt#L984) |
| `consumer_goods_expected_value` | 予想される消費財工場の数 | `0.025` | 標準候補 | [New_Ideologies_Ideas.txt L14830](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L14830) | [IC_Consumer_Goods.txt L327](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L327) |
| `consumer_goods_factor` | 消費財工場補正 | `-0.01` | 標準候補 | [PRC_gui_ideas.txt L221](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L221) | [Yugoslavia_Regional_Economic_Funding.txt L438](../Cold%20War%20Iron%20Curtain/common/scripted_effects/Yugoslavia_Regional_Economic_Funding.txt#L438) |
| `control_trade_mission_factor` | 貿易の統制任務の影響 | `0.02` | 標準候補 | [PDG_Ideas.txt L139](../Cold%20War%20Iron%20Curtain/common/ideas/PDG_Ideas.txt#L139) | — |
| `conversion_cost_civ_to_mil_factor` | 民需工場の軍需転換コスト | `0.2` | 標準候補 | [british_focus.txt L1242](../Cold%20War%20Iron%20Curtain/common/ideas/british_focus.txt#L1242) | — |
| `conversion_cost_mil_to_civ_factor` | 軍需工場の民需転換コスト | `-0.02` | 標準候補 | [KOR_bills.txt L545](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_bills.txt#L545) | — |
| `country_resource_oil` | 石油 | `6` | 標準候補 | [CWIC_1990s_expansion.txt L353](../Cold%20War%20Iron%20Curtain/common/ideas/CWIC_1990s_expansion.txt#L353) | — |
| `country_resource_rubber` | 食糧（CWICでの表示名） | `-15` | 標準候補 | [PRC_50s.txt L981](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L981) | [IC_Trade_Scripted_Effects.txt L114](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Trade_Scripted_Effects.txt#L114) |
| `dockyard_donations` | 造船所の供与 | `-1` | 標準候補 | [New_Ideologies_Ideas.txt L9720](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L9720) | — |
| `dockyard_income_bonus` | 造船所収入 | `0.02` | 独自・参照あり | [JAP_Ideas.txt L704](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L704) | [IC_Econ_2024.txt L1042](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1042) |
| `equipment_conversion_speed` | 装備転換速度 | `0.1` | 標準候補 | [italy_cw.txt L324](../Cold%20War%20Iron%20Curtain/common/ideas/italy_cw.txt#L324) | — |
| `faction_trade_opinion_factor` | 陣営との貿易取引による評価補正 | `0.1` | 標準候補 | [KOR_bills.txt L526](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_bills.txt#L526) | — |
| `factory_energy_consumption` | 工場のエネルギー消費 | `-0.05` | 標準候補 | [New_Ideologies_Ideas.txt L811](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L811) | — |
| `food_consumption_need` | 食糧消費需要 | `0.03` | 独自・参照あり | [USA_Congress_Acts.txt L344](../Cold%20War%20Iron%20Curtain/common/ideas/USA_Congress_Acts.txt#L344) | [IC_Industrial_Pulse.txt L124](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Industrial_Pulse.txt#L124) |
| `food_income_bonus` | 食糧収入 | `0.03` | 独自・要確認 | [USA_Congress_Acts.txt L135](../Cold%20War%20Iron%20Curtain/common/ideas/USA_Congress_Acts.txt#L135) | — |
| `foundry_district_income_bonus` | 鋳造地区収入 | `0.02` | 独自・参照あり | [JAP_Ideas.txt L701](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L701) | [IC_Econ_2024.txt L1039](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1039) |
| `fuel_gain_factor` | 石油あたり燃料獲得量 | `-0.15` | 標準候補 | [New_Ideologies_Ideas.txt L13596](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13596) | — |
| `fuel_gain_factor_from_states` | 精製所の燃料獲得 | `0.1` | 標準候補 | [iran.txt L109](../Cold%20War%20Iron%20Curtain/common/ideas/iran.txt#L109) | — |
| `global_building_slots` | 全州の最大工場立地数 | `2` | 標準候補 | [JAP_Ideas.txt L1548](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1548) | — |
| `global_building_slots_factor` | 全州の最大工場立地数 | `-0.20` | 標準候補 | [PRC_50s.txt L97](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L97) | — |
| `global_trade_bonus_adjustment` | 世界貿易ボーナス調整 | `0.05` | 独自・要確認 | [brazil.txt L378](../Cold%20War%20Iron%20Curtain/common/ideas/brazil.txt#L378) | — |
| `global_trade_penalty_adjustment` | 世界貿易ペナルティ調整 | `0.025` | 独自・要確認 | [New_Ideologies_Ideas.txt L675](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L675) | — |
| `industrial_capacity_dockyard` | 造船所出力 | `-0.025` | 標準候補 | [PRC_50s.txt L588](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L588) | — |
| `industrial_capacity_factory` | 軍需工場出力 | `0.02` | 標準候補 | [PRC_SOV_50s.txt L294](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L294) | — |
| `industrial_concern_cost_factor` | 工業会社コスト | `-0.10` | 標準候補 | [yugoslavia.txt L534](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L534) | — |
| `industrial_factory_donations` | 民需工場の供与 | `-2` | 標準候補 | [indonesia.txt L103](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L103) | — |
| `industrial_park_income_bonus` | 工業団地収入 | `0.05` | 独自・参照あり | [brazil.txt L66](../Cold%20War%20Iron%20Curtain/common/ideas/brazil.txt#L66) | [IC_Econ_2024.txt L1036](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1036) |
| `industry_air_damage_factor` | 工場空襲脆弱度 | `-0.1` | 標準候補 | [JAP_Ideas.txt L1299](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1299) | — |
| `industry_free_repair_factor` | 無料の復旧 | `-0.25` | 標準候補 | [PRC_gui_ideas.txt L36](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L36) | — |
| `industry_repair_factor` | 工場復旧速度 | `0.05` | 標準候補 | [PRC_gui_ideas.txt L27](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L27) | — |
| `license_air_purchase_cost` | 航空機ライセンス購入コスト | `-0.20` | 標準候補 | [saf_ideas.txt L485](../Cold%20War%20Iron%20Curtain/common/ideas/saf_ideas.txt#L485) | — |
| `license_armor_purchase_cost` | 戦車ライセンス購入コスト | `-0.15` | 標準候補 | [saf_ideas.txt L402](../Cold%20War%20Iron%20Curtain/common/ideas/saf_ideas.txt#L402) | — |
| `license_infantry_purchase_cost` | 歩兵装備ライセンス購入コスト | `-0.1` | 標準候補 | [greece.txt L467](../Cold%20War%20Iron%20Curtain/common/ideas/greece.txt#L467) | — |
| `license_naval_purchase_cost` | 艦艇ライセンス購入コスト | `-0.20` | 標準候補 | [saf_ideas.txt L486](../Cold%20War%20Iron%20Curtain/common/ideas/saf_ideas.txt#L486) | — |
| `license_production_speed` | ライセンス品生産速度 | `-0.1` | 標準候補 | [PRC_SOV_50s.txt L17](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L17) | — |
| `license_purchase_cost` | ライセンス購入コスト | `-0.5` | 標準候補 | [New_Ideologies_Ideas.txt L7488](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L7488) | — |
| `license_tech_difference_speed` | 技術格差によるライセンス品生産速度 | `-0.15` | 標準候補 | [New_Ideologies_Ideas.txt L7489](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L7489) | — |
| `line_change_production_efficiency_factor` | 生産効率維持率 | `0.05` | 標準候補 | [Hungarian_Ideas.txt L62](../Cold%20War%20Iron%20Curtain/common/ideas/Hungarian_Ideas.txt#L62) | — |
| `local_factories` | 現地の工場 | `0.2` | 標準候補 | [soviet.txt L3472](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L3472) | — |
| `local_resources_aluminium_factor` | アルミニウム産出効率 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L12581](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12581) | — |
| `local_resources_chromium_factor` | クロム産出効率 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L12582](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12582) | — |
| `local_resources_factor` | 資源の採掘効率 | `0.05` | 標準候補 | [PRC_50s.txt L1193](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1193) | — |
| `local_resources_oil_factor` | 石油産出効率 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L12584](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12584) | — |
| `local_resources_steel_factor` | 鉄鋼産出効率 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L12580](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12580) | — |
| `local_resources_tungsten_factor` | タングステン産出効率 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L12583](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12583) | [IC_Industrial_Pulse.txt L273](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Industrial_Pulse.txt#L273) |
| `materiel_manufacturer_cost_factor` | 軍需品設計社コスト | `-0.10` | 標準候補 | [yugoslavia.txt L533](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L533) | — |
| `max_fuel` | 燃料貯蔵上限 | `50000` | 標準候補 | [persia.txt L444](../Cold%20War%20Iron%20Curtain/common/ideas/persia.txt#L444) | — |
| `max_fuel_factor` | 燃料キャパシティ | `0.25` | 標準候補 | [New_Ideologies_Ideas.txt L11075](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L11075) | — |
| `metallurgy_plant_income_bonus` | 冶金工場収入 | `0.10` | 独自・参照あり | [RHO.txt L13](../Cold%20War%20Iron%20Curtain/common/ideas/RHO.txt#L13) | [IC_Econ_2024.txt L1040](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1040) |
| `mic_to_overlord_factor` | 宗主国への軍需工場 | `-0.10` | 標準候補 | [WPA_49.txt L30](../Cold%20War%20Iron%20Curtain/common/ideas/WPA_49.txt#L30) | — |
| `military_factory_income_bonus` | 軍需工場収入 | `-0.05` | 独自・参照あり | [brazil.txt L99](../Cold%20War%20Iron%20Curtain/common/ideas/brazil.txt#L99) | [IC_Econ_2024.txt L1037](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1037) |
| `military_industrial_organization_funds_gain` | 軍需産業組織の資金獲得 | `0.10` | 標準候補 | [indonesia.txt L8](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L8) | — |
| `military_industrial_organization_task_capacity` | 軍需産業組織の業務枠 | `5` | 標準候補 | [indonesia.txt L15](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L15) | — |
| `min_export` | 最低輸出割合 | `0.1` | 標準候補 | [nicaragua.txt L110](../Cold%20War%20Iron%20Curtain/common/ideas/nicaragua.txt#L110) | [IC_Consumer_Goods.txt L1491](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L1491) |
| `modifier_agriculture_output` | 農業生産 | `0.1` | 独自・要確認 | [soviet.txt L2745](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2745) | — |
| `modifier_arms_factory_income` | 軍需工場収入 | `0.04` | 独自・要確認 | [JAP_Ideas.txt L594](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L594) | — |
| `modifier_state_development_cost` | 州開発費 | `0.05` | 独自・要確認 | [JAP_Ideas.txt L1979](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1979) | — |
| `modifier_tax_efficiacy` | 徴税効率 | `0.05` | 独自・参照あり | [iran.txt L107](../Cold%20War%20Iron%20Curtain/common/ideas/iran.txt#L107) | [IncomeGenerator.txt L1408](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IncomeGenerator.txt#L1408) |
| `naval_manufacturer_cost_factor` | 艦艇設計社コスト | `-0.10` | 標準候補 | [yugoslavia.txt L531](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L531) | — |
| `office_park_income_adjustment` | オフィス地区収入調整 | `0.07` | 独自・要確認 | [JAP_Ideas.txt L2080](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L2080) | — |
| `office_park_income_bonus` | オフィス地区収入 | `0.02` | 独自・参照あり | [american_ideas.txt L461](../Cold%20War%20Iron%20Curtain/common/ideas/american_ideas.txt#L461) | [IC_Econ_2024.txt L1038](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1038) |
| `other_resources_income_bonus` | その他の資源収入 | `-0.05` | 独自・参照あり | [SAU_1950s_ideas.txt L206](../Cold%20War%20Iron%20Curtain/common/ideas/SAU_1950s_ideas.txt#L206) | [IC_Econ_2024.txt L1041](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1041) |
| `overlord_trade_cost_factor` | 宗主国との貿易コスト | `0.2` | 標準候補 | [BRU.txt L139](../Cold%20War%20Iron%20Curtain/common/ideas/BRU.txt#L139) | — |
| `production_cost_industrial_complex_factor` | 民需工場の建設費 | `0.5` | 標準候補 | [WGR_Ideas.txt L380](../Cold%20War%20Iron%20Curtain/common/ideas/WGR_Ideas.txt#L380) | — |
| `production_factory_efficiency_gain_factor` | 生産効率成長率 | `0.1` | 標準候補 | [PRC_SOV_50s.txt L296](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L296) | — |
| `production_factory_max_efficiency_factor` | 生産効率上限 | `0.15` | 標準候補 | [PRC_50s.txt L1195](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1195) | [Yugoslavia_Regional_Economic_Funding.txt L439](../Cold%20War%20Iron%20Curtain/common/scripted_effects/Yugoslavia_Regional_Economic_Funding.txt#L439) |
| `production_factory_start_efficiency_factor` | 生産効率基本値 | `0.06` | 標準候補 | [PRC_50s.txt L1196](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1196) | — |
| `production_lack_of_resource_penalty_factor` | 資源不足ペナルティ | `0.2` | 標準候補 | [ukraine.txt L45](../Cold%20War%20Iron%20Curtain/common/ideas/ukraine.txt#L45) | — |
| `production_oil_factor` | 合成石油 | `0.1` | 標準候補 | [New_Ideologies_Ideas.txt L13304](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13304) | — |
| `production_speed_agri_industrial_complex_factor` | 農工業団地建設速度 | `-0.025` | 標準候補 | [PRC_50s.txt L1483](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1483) | — |
| `production_speed_air_base_factor` | 航空基地建設速度 | `0.15` | 標準候補 | [generic_foci.txt L1413](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1413) | — |
| `production_speed_anti_air_building_factor` | 対空砲建設速度 | `0.1` | 標準候補 | [generic_foci.txt L1403](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1403) | — |
| `production_speed_arms_factory_factor` | 軍需工場建設速度 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L13247](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13247) | — |
| `production_speed_buildings_factor` | 建設速度 | `0.05` | 標準候補 | [PRC_SOV_50s.txt L295](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L295) | [COMECON_Effects.txt L50](../Cold%20War%20Iron%20Curtain/common/scripted_effects/COMECON_Effects.txt#L50) |
| `production_speed_bunker_factor` | 陸上要塞建設速度 | `0.2` | 標準候補 | [zzz_generic.txt L801](../Cold%20War%20Iron%20Curtain/common/ideas/zzz_generic.txt#L801) | — |
| `production_speed_coastal_bunker_factor` | 沿岸要塞建設速度 | `0.2` | 標準候補 | [zzz_generic.txt L802](../Cold%20War%20Iron%20Curtain/common/ideas/zzz_generic.txt#L802) | — |
| `production_speed_dockyard_factor` | 造船所建設速度 | `-1` | 標準候補 | [JAP_Ideas.txt L1181](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1181) | — |
| `production_speed_fossil_fuel_powerplant_factor` | 火力発電所建設速度 | `0.075` | 標準候補 | [PRC_50s.txt L678](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L678) | — |
| `production_speed_fuel_silo_factor` | 燃料貯蔵庫建設速度 | `0.1` | 標準候補 | [WGR_Ideas.txt L547](../Cold%20War%20Iron%20Curtain/common/ideas/WGR_Ideas.txt#L547) | — |
| `production_speed_industrial_complex_factor` | 民需工場建設速度 | `0.1` | 標準候補 | [PRC_gui_ideas.txt L259](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L259) | — |
| `production_speed_infrastructure_factor` | インフラ建設速度 | `0.03` | 標準候補 | [PRC_gui_ideas.txt L229](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L229) | — |
| `production_speed_naval_base_factor` | 海軍基地建設速度 | `0.1` | 標準候補 | [generic_foci.txt L1545](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1545) | — |
| `production_speed_nuclear_bunker_factor` | 核シェルター建設速度 | `0.15` | 標準候補 | [generic_foci.txt L912](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L912) | — |
| `production_speed_nuclear_powerplant_factor` | 原子力発電所建設速度 | `0.25` | 標準候補 | [New_Ideologies_Ideas.txt L13132](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13132) | — |
| `production_speed_nuclear_reactor_factor` | 原子炉建設速度 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L2952](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L2952) | — |
| `production_speed_office_park_factor` | オフィス地区建設速度 | `0.10` | 標準候補 | [IC_Laws_Country.txt L107](../Cold%20War%20Iron%20Curtain/common/ideas/IC_Laws_Country.txt#L107) | — |
| `production_speed_radar_station_factor` | レーダー基地建設速度 | `0.1` | 標準候補 | [generic_foci.txt L1404](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1404) | — |
| `production_speed_rail_way_factor` | 鉄道建設速度 | `0.03` | 標準候補 | [PRC_gui_ideas.txt L220](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L220) | — |
| `production_speed_renewable_powerplant_factor` | 再生可能エネルギー発電所建設速度 | `0.10` | 標準候補 | [brazil.txt L143](../Cold%20War%20Iron%20Curtain/common/ideas/brazil.txt#L143) | — |
| `production_speed_rocket_site_factor` | ロケット発射場建設速度 | `0.20` | 標準候補 | [American_Mil_Ideas.txt L349](../Cold%20War%20Iron%20Curtain/common/ideas/American_Mil_Ideas.txt#L349) | — |
| `production_speed_state_infrastructure_factor` | 州インフラ建設速度 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L2949](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L2949) | — |
| `production_speed_steel_factory_factor` | 鋳造地区建設速度 | `0.10` | 標準候補 | [brazil.txt L144](../Cold%20War%20Iron%20Curtain/common/ideas/brazil.txt#L144) | — |
| `production_speed_supply_node_factor` | 補給拠点建設速度 | `0.05` | 標準候補 | [PRC_gui_ideas.txt L179](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L179) | — |
| `production_speed_synthetic_refinery_factor` | 精製所建設速度 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L2950](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L2950) | — |
| `production_speed_water_infrastructure_factor` | 水利インフラ建設速度 | `0.05` | 標準候補 | [PRC_50s.txt L694](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L694) | — |
| `productivity_factor` | 生産性 | `0.01` | 独自・参照あり | [american_ideas.txt L462](../Cold%20War%20Iron%20Curtain/common/ideas/american_ideas.txt#L462) | [IC_Econ_2024.txt L1043](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1043) |
| `repair_speed_arms_factory_factor` | 軍需工場復旧速度 | `0.01` | 標準候補 | [PRC_SOV_50s.txt L215](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L215) | — |
| `repair_speed_factor` | 艦艇修理速度 | `0.2` | 標準候補 | [generic_foci.txt L585](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L585) | — |
| `repair_speed_infrastructure_factor` | インフラ修理速度 | `0.03` | 標準候補 | [PRC_gui_ideas.txt L231](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L231) | — |
| `research_sharing_per_country_bonus_factor` | 技術共有ボーナス | `0.02` | 標準候補 | [WGR_Ideas.txt L10](../Cold%20War%20Iron%20Curtain/common/ideas/WGR_Ideas.txt#L10) | — |
| `research_speed_factor` | 研究速度 | `0.1` | 標準候補 | [PRC_50s.txt L1200](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1200) | [COMECON_Effects.txt L49](../Cold%20War%20Iron%20Curtain/common/scripted_effects/COMECON_Effects.txt#L49) |
| `resource_trade_cost_bonus_per_factory` | 貿易用工場あたりの追加資源 | `-0.05` | 標準候補 | [saf_ideas.txt L359](../Cold%20War%20Iron%20Curtain/common/ideas/saf_ideas.txt#L359) | — |
| `resources_to_overlord_factor` | 宗主国への資源供出 | `0.75` | 標準候補 | [VIE_ideas.txt L936](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L936) | — |
| `tank_manufacturer_cost_factor` | 戦車設計社コスト | `-0.10` | 標準候補 | [yugoslavia.txt L530](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L530) | — |
| `tax_rate_corporate` | 法人税率 | `0.03` | 独自・要確認 | [USA_Congress_Acts.txt L152](../Cold%20War%20Iron%20Curtain/common/ideas/USA_Congress_Acts.txt#L152) | — |
| `tax_rate_lower_class` | 低所得層税率 | `-0.02` | 独自・要確認 | [greece.txt L446](../Cold%20War%20Iron%20Curtain/common/ideas/greece.txt#L446) | — |
| `tax_rate_middle_class` | 中所得層税率 | `-0.02` | 独自・要確認 | [JAP_Ideas.txt L320](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L320) | — |
| `tax_rate_upper_class` | 高所得層税率 | `0.02` | 独自・要確認 | [USA_Congress_Acts.txt L153](../Cold%20War%20Iron%20Curtain/common/ideas/USA_Congress_Acts.txt#L153) | — |
| `trade_cost_for_target_factor` | 対象国の貿易コスト | `-0.10` | 標準候補 | [Hungarian_Ideas.txt L83](../Cold%20War%20Iron%20Curtain/common/ideas/Hungarian_Ideas.txt#L83) | — |
| `trade_opinion_factor` | 貿易取引による評価補正 | `-0.025` | 標準候補 | [PRC_SOV_50s.txt L216](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L216) | — |
| `wage_factor` | 賃金補正 | `0.03` | 独自・要確認 | [USA_Congress_Acts.txt L17](../Cold%20War%20Iron%20Curtain/common/ideas/USA_Congress_Acts.txt#L17) | — |
| `workforce_ratio` | 労働力比率 | `-0.03` | 独自・参照あり | [saf_ideas.txt L380](../Cold%20War%20Iron%20Curtain/common/ideas/saf_ideas.txt#L380) | [IC_Econ_2024.txt L1044](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L1044) |

### 経済 ／ `targeted_modifier`（9件）

対象国を `tag = CHI` などで指定します。

| キー | 意味 | 記述例の値 | 区分 | 国家精神の例 | スクリプト参照例 |
|---|---|---:|---|---|---|
| `cic_to_target_factor` | 対象国への民需工場 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L7602](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L7602) | — |
| `dockyard_donations` | 造船所の供与 | `2` | 標準候補 | [JAP_Ideas.txt L1987](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1987) | — |
| `extra_trade_to_target_factor` | 対象国向けの追加貿易 | `0.5` | 標準候補 | [New_Ideologies_Ideas.txt L13443](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13443) | — |
| `global_trade_bonus_adjustment` | 世界貿易ボーナス調整 | `0.05` | 独自・要確認 | [INS.txt L13](../Cold%20War%20Iron%20Curtain/common/ideas/INS.txt#L13) | — |
| `industrial_factory_donations` | 民需工場の供与 | `5` | 標準候補 | [JAP_Ideas.txt L1985](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1985) | — |
| `mic_to_target_factor` | 対象国への軍需工場 | `0.25` | 標準候補 | [COMECON.txt L229](../Cold%20War%20Iron%20Curtain/common/ideas/COMECON.txt#L229) | — |
| `military_factory_donations` | 軍需工場の供与 | `3` | 標準候補 | [JAP_Ideas.txt L1986](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1986) | — |
| `trade_cost_for_target_factor` | 対象国の貿易コスト | `-0.25` | 標準候補 | [saudi_arabia.txt L434](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L434) | — |
| `trade_opinion_factor` | 貿易取引による評価補正 | `0.1` | 標準候補 | [france.txt L717](../Cold%20War%20Iron%20Curtain/common/ideas/france.txt#L717) | — |

## 軍事（233キー）

### 軍事 ／ `modifier`（230件）

| キー | 意味 | 記述例の値 | 区分 | 国家精神の例 | スクリプト参照例 |
|---|---|---:|---|---|---|
| `acclimatization_cold_climate_gain_factor` | 寒冷順応獲得補正 | `0.25` | 標準候補 | [zimbabwe.txt L13](../Cold%20War%20Iron%20Curtain/common/ideas/zimbabwe.txt#L13) | — |
| `acclimatization_hot_climate_gain_factor` | 酷暑順応獲得補正 | `0.10` | 標準候補 | [WPA_49.txt L33](../Cold%20War%20Iron%20Curtain/common/ideas/WPA_49.txt#L33) | — |
| `ace_effectiveness_factor` | エースの有効性 | `0.1` | 標準候補 | [britain.txt L489](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L489) | — |
| `ai_badass_factor` | AI補正: 脅威と受けとる度合い | `0.01` | 標準候補 | [zzz_generic.txt L780](../Cold%20War%20Iron%20Curtain/common/ideas/zzz_generic.txt#L780) | — |
| `ai_focus_aggressive_factor` | AI補正: 攻勢重視 | `4` | 標準候補 | [PRC_50s.txt L733](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L733) | — |
| `ai_focus_defense_factor` | AI補正: 防衛重視 | `10` | 標準候補 | [New_Ideologies_Ideas.txt L13472](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13472) | — |
| `ai_focus_naval_factor` | AI補正: 海軍重視 | `0.05` | 標準候補 | [SMK.txt L12](../Cold%20War%20Iron%20Curtain/common/ideas/SMK.txt#L12) | — |
| `air_accidents_factor` | 航空事故の確率 | `-0.025` | 標準候補 | [MIO_Ideas.txt L472](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L472) | — |
| `air_ace_bonuses_factor` | エースの効果 | `0.15` | 標準候補 | [tibet.txt L215](../Cold%20War%20Iron%20Curtain/common/ideas/tibet.txt#L215) | — |
| `air_ace_generation_chance_factor` | エース発生確率 | `0.05` | 標準候補 | [VIE_ideas.txt L1342](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L1342) | — |
| `air_agility_factor` | 機動性 | `0.05` | 標準候補 | [indonesia.txt L237](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L237) | — |
| `air_attack_factor` | 対空攻撃 | `0.15` | 標準候補 | [indonesia.txt L236](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L236) | — |
| `air_cas_present_factor` | 地上支援 | `0.02` | 標準候補 | [VIE_ideas.txt L893](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L893) | — |
| `air_defence_factor` | 対空防御 | `0.025` | 標準候補 | [siam.txt L117](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L117) | — |
| `air_doctrine_cost_factor` | 空軍ドクトリンコスト | `-0.1` | 標準候補 | [PRC_50s.txt L944](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L944) | — |
| `air_escort_efficiency` | 護衛効率 | `0.15` | 標準候補 | [usa.txt L815](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L815) | — |
| `air_fuel_consumption_factor` | 空軍燃料消費 | `9` | 標準候補 | [saudi_arabia.txt L387](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L387) | — |
| `air_intercept_efficiency` | 迎撃作戦効率 | `0.1` | 標準候補 | [soviet.txt L1412](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L1412) | — |
| `air_interception_detect_factor` | 迎撃機探知 | `0.05` | 標準候補 | [usa.txt L1184](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L1184) | — |
| `air_invasion_plan_cap` | 空挺作戦計画の上限 | `5` | 標準候補 | [indonesia.txt L240](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L240) | — |
| `air_invasion_prep_days` | 空挺作戦の準備日数 | `-0.10` | 標準候補 | [indonesia.txt L241](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L241) | — |
| `air_maximum_speed_factor` | 航空機の最高速度 | `-0.3` | 標準候補 | [VIE_ideas.txt L896](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L896) | — |
| `air_mission_efficiency` | 航空作戦効率 | `0.05` | 標準候補 | [CWIC_1990s_expansion.txt L266](../Cold%20War%20Iron%20Curtain/common/ideas/CWIC_1990s_expansion.txt#L266) | — |
| `air_night_penalty` | 夜間作戦ペナルティ | `-0.05` | 標準候補 | [siam.txt L121](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L121) | — |
| `air_range_factor` | 航続距離 | `-0.3` | 標準候補 | [VIE_ideas.txt L895](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L895) | — |
| `air_spending_modifier` | 空軍支出 | `-0.05` | 独自・参照あり | [SAU_1950s_ideas.txt L198](../Cold%20War%20Iron%20Curtain/common/ideas/SAU_1950s_ideas.txt#L198) | [IC_Econ_2024.txt L487](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L487) |
| `air_strategic_bomber_bombing_factor` | 戦略爆撃機の爆撃能力 | `0.05` | 標準候補 | [generic_foci.txt L1125](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1125) | — |
| `air_strategic_bomber_defence_factor` | 戦略爆撃機の防御 | `0.02` | 標準候補 | [generic_foci.txt L1124](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1124) | — |
| `air_volunteer_cap` | 航空義勇軍の制限 | `4` | 標準候補 | [saudi_arabia.txt L340](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L340) | — |
| `air_weather_penalty` | 悪天候ペナルティ | `-0.05` | 標準候補 | [siam.txt L123](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L123) | — |
| `airforce_intel_factor` | 空軍情報 | `0.15` | 標準候補 | [New_Ideologies_Ideas.txt L4986](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L4986) | — |
| `airforce_intel_to_others` | 他国への空軍情報 | `-0.15` | 標準候補 | [New_Ideologies_Ideas.txt L4982](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L4982) | — |
| `amphibious_invasion` | 上陸作戦の速度 | `0.02` | 標準候補 | [siam.txt L289](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L289) | — |
| `amphibious_invasion_defence` | 上陸作戦への防御 | `0.02` | 標準候補 | [siam.txt L290](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L290) | — |
| `army_armor_attack_factor` | 機甲師団による攻撃 | `0.05` | 標準候補 | [PRC_50s.txt L738](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L738) | — |
| `army_armor_defence_factor` | 機甲師団による防衛 | `0.05` | 標準候補 | [PRC_50s.txt L739](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L739) | — |
| `army_armor_speed_factor` | 機甲速度 | `0.05` | 標準候補 | [venezuela.txt L44](../Cold%20War%20Iron%20Curtain/common/ideas/venezuela.txt#L44) | — |
| `army_artillery_attack_factor` | 砲兵攻撃 | `0.025` | 標準候補 | [PRC_50s.txt L742](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L742) | — |
| `army_artillery_defence_factor` | 砲兵防御 | `0.025` | 標準候補 | [PRC_50s.txt L743](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L743) | — |
| `army_attack_factor` | 師団攻撃 | `0.025` | 標準候補 | [PRC_50s.txt L792](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L792) | — |
| `army_attack_speed_factor` | 攻撃中の師団の速度 | `0.1` | 標準候補 | [KOR_korean_war.txt L57](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_korean_war.txt#L57) | — |
| `army_bonus_air_superiority_factor` | 航空優勢 | `0.05` | 標準候補 | [siam.txt L124](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L124) | — |
| `army_core_attack_factor` | 中核州での師団攻撃 | `0.05` | 標準候補 | [PRC_50s.txt L1449](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1449) | — |
| `army_core_defence_factor` | 中核州での師団防御 | `0.05` | 標準候補 | [PRC_50s.txt L1450](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1450) | — |
| `army_defence_factor` | 師団防御 | `0.025` | 標準候補 | [PRC_50s.txt L793](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L793) | — |
| `army_experience_gain_factor` | 陸軍経験値獲得補正 | `0.05` | 独自・要確認 | [New_Ideologies_Ideas.txt L237](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L237) | — |
| `army_fuel_consumption_factor` | 陸軍燃料消費 | `9` | 標準候補 | [saudi_arabia.txt L389](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L389) | — |
| `army_infantry_attack_factor` | 歩兵師団による攻撃 | `0.05` | 標準候補 | [PRC_50s.txt L832](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L832) | — |
| `army_infantry_defence_factor` | 歩兵師団による防衛 | `0.05` | 標準候補 | [PRC_50s.txt L833](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L833) | — |
| `army_intel_decryption_bonus` | 暗号解読による陸軍情報 | `0.25` | 標準候補 | [India_and_Pakistan.txt L42](../Cold%20War%20Iron%20Curtain/common/ideas/India_and_Pakistan.txt#L42) | — |
| `army_intel_factor` | 陸軍情報 | `0.15` | 標準候補 | [New_Ideologies_Ideas.txt L4987](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L4987) | — |
| `army_intel_to_others` | 他国への陸軍情報 | `0.1` | 標準候補 | [thephilippines.txt L210](../Cold%20War%20Iron%20Curtain/common/ideas/thephilippines.txt#L210) | — |
| `army_leader_cost_factor` | 陸軍指揮官コスト | `-0.25` | 標準候補 | [VIN.txt L419](../Cold%20War%20Iron%20Curtain/common/ideas/VIN.txt#L419) | — |
| `army_leader_start_level` | 新しい陸軍指揮官の初期レベル | `1` | 標準候補 | [soviet.txt L1382](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L1382) | — |
| `army_morale` | 師団回復率 | `1` | 標準候補 | [KOR.txt L329](../Cold%20War%20Iron%20Curtain/common/ideas/KOR.txt#L329) | — |
| `army_morale_factor` | 師団回復率 | `-0.05` | 標準候補 | [PRC_50s.txt L737](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L737) | — |
| `army_org` | 師団指揮統制率 | `2` | 標準候補 | [New_Ideologies_Ideas.txt L12838](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12838) | — |
| `army_org_factor` | 師団指揮統制率 | `-0.05` | 標準候補 | [PRC_CCW.txt L4](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_CCW.txt#L4) | — |
| `army_org_Factor` | 師団指揮統制率 | `0.05` | 標準候補 | [germany.txt L37](../Cold%20War%20Iron%20Curtain/common/ideas/germany.txt#L37) | — |
| `army_org_regain` | 陸軍指揮統制率の回復 | `0.15` | 標準候補 | [PRC_50s.txt L521](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L521) | — |
| `army_speed_factor` | 師団速度 | `0.1` | 標準候補 | [PRC_50s.txt L520](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L520) | — |
| `army_spending_modifier` | 陸軍支出 | `0.03` | 独自・参照あり | [CWIC_1990s_expansion.txt L267](../Cold%20War%20Iron%20Curtain/common/ideas/CWIC_1990s_expansion.txt#L267) | [IC_Econ_2024.txt L347](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L347) |
| `attrition` | 師団消耗 | `0.1` | 標準候補 | [ukraine.txt L48](../Cold%20War%20Iron%20Curtain/common/ideas/ukraine.txt#L48) | — |
| `breakthrough_factor` | 突破 | `0.025` | 標準候補 | [PRC_50s.txt L852](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L852) | — |
| `carrier_capacity_penalty_reduction` | 空母過積載 | `0.5` | 標準候補 | [britain.txt L226](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L226) | — |
| `carrier_sortie_hours_delay` | 艦載機出撃の遅延時間 | `2` | 標準候補 | [britain.txt L215](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L215) | — |
| `carrier_traffic` | 発着艦 | `0.25` | 標準候補 | [britain.txt L225](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L225) | — |
| `cas_damage_reduction` | 近接航空支援機に対する損害削減 | `0.05` | 標準候補 | [MIO_Ideas.txt L189](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L189) | — |
| `cavalry_attack_factor` | 騎兵攻撃 | `0.15` | 標準候補 | [saudi_arabia.txt L206](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L206) | — |
| `cavalry_defence_factor` | 騎兵防御 | `0.1` | 標準候補 | [mongolia.txt L29](../Cold%20War%20Iron%20Curtain/common/ideas/mongolia.txt#L29) | — |
| `combat_width_factor` | 自軍戦闘正面幅 | `-0.05` | 標準候補 | [PRC_50s.txt L812](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L812) | — |
| `command_abilities_cost_factor` | 司令官アビリティコスト | `-0.1` | 標準候補 | [PRC_50s.txt L760](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L760) | — |
| `command_power_gain` | 日毎の指揮力獲得 | `0.05` | 標準候補 | [siam.txt L159](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L159) | — |
| `command_power_gain_mult` | 日毎の指揮力獲得倍率 | `0.05` | 標準候補 | [PRC_50s.txt L759](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L759) | — |
| `conscription` | 徴兵可能人口の割合 | `0.1` | 標準候補 | [PRC_50s.txt L35](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L35) | — |
| `conscription_factor` | 徴兵可能人口補正 | `0.3` | 標準候補 | [PRC_SOV_50s.txt L310](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L310) | — |
| `convoy_escort_efficiency` | 船団護衛効率 | `0.1` | 標準候補 | [generic_foci.txt L452](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L452) | — |
| `convoy_raiding_efficiency_factor` | 船団襲撃効率 | `0.1` | 標準候補 | [generic_foci.txt L444](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L444) | — |
| `coordination_bonus` | 連携値 | `0.025` | 標準候補 | [PRC_50s.txt L744](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L744) | — |
| `decryption` | 暗号復号 | `0.2` | 標準候補 | [New_Ideologies_Ideas.txt L12946](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12946) | — |
| `decryption_factor` | 暗号復号 | `0.1` | 標準候補 | [PRC_SOV_50s.txt L87](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L87) | — |
| `defence` | 防御 | `0.1` | 標準候補 | [yugoslavia.txt L857](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L857) | — |
| `dig_in_speed` | 塹壕構築速度 | `10` | 標準候補 | [SMK.txt L9](../Cold%20War%20Iron%20Curtain/common/ideas/SMK.txt#L9) | — |
| `dig_in_speed_factor` | 塹壕構築速度 | `0.20` | 標準候補 | [BRU.txt L165](../Cold%20War%20Iron%20Curtain/common/ideas/BRU.txt#L165) | — |
| `encryption` | 暗号作成 | `0.2` | 標準候補 | [New_Ideologies_Ideas.txt L12945](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12945) | — |
| `encryption_factor` | 暗号作成 | `0.05` | 標準候補 | [generic_foci.txt L260](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L260) | — |
| `enemy_army_bonus_air_superiority_factor` | 敵の航空支援 | `-0.25` | 標準候補 | [New_Ideologies_Ideas.txt L3935](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L3935) | — |
| `enemy_attrition` | 敵軍の師団消耗 | `0.05` | 標準候補 | [SMI.txt L68](../Cold%20War%20Iron%20Curtain/common/ideas/SMI.txt#L68) | — |
| `equipment_capture` | 装備鹵獲率 | `0.1` | 標準候補 | [soviet_ww3.txt L119](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L119) | — |
| `equipment_capture_factor` | 装備鹵獲率補正 | `-0.1` | 標準候補 | [PRC_50s.txt L745](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L745) | — |
| `experience_gain_air` | 日々の空軍経験値 | `0.05` | 標準候補 | [PRC_50s.txt L943](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L943) | — |
| `experience_gain_air_factor` | 空軍経験値獲得補正 | `0.1` | 標準候補 | [penutbrittle.txt L46](../Cold%20War%20Iron%20Curtain/common/ideas/penutbrittle.txt#L46) | — |
| `experience_gain_army` | 日々の陸軍経験値 | `0.03` | 標準候補 | [PRC_50s.txt L720](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L720) | — |
| `experience_gain_army_factor` | 陸軍経験値獲得補正 | `0.15` | 標準候補 | [ETR.txt L123](../Cold%20War%20Iron%20Curtain/common/ideas/ETR.txt#L123) | — |
| `experience_gain_army_unit` | 陸軍部隊経験値 | `5` | 標準候補 | [ALG.txt L14](../Cold%20War%20Iron%20Curtain/common/ideas/ALG.txt#L14) | — |
| `experience_gain_army_unit_factor` | 陸軍部隊経験値獲得補正 | `-0.05` | 標準候補 | [VIE_ideas.txt L1070](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L1070) | — |
| `experience_gain_factor` | 経験値獲得補正 | `-0.05` | 標準候補 | [PRC_gui_ideas.txt L39](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L39) | — |
| `experience_gain_navy` | 日々の海軍経験値 | `0.05` | 標準候補 | [PRC_50s.txt L874](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L874) | — |
| `experience_gain_navy_factor` | 海軍経験値獲得補正 | `0.05` | 標準候補 | [JAP_Ideas.txt L662](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L662) | — |
| `experience_gain_navy_unit_factor` | 海軍部隊経験値獲得補正 | `0.3` | 標準候補 | [usa.txt L794](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L794) | — |
| `experience_loss_factor` | 熟練兵損失率 | `-0.1` | 標準候補 | [IC_Laws_Country.txt L991](../Cold%20War%20Iron%20Curtain/common/ideas/IC_Laws_Country.txt#L991) | — |
| `extra_paratrooper_supply_grace` | 空挺部隊の追加補給猶予 | `24` | 標準候補 | [FRE_CEFEO.txt L308](../Cold%20War%20Iron%20Curtain/common/ideas/FRE_CEFEO.txt#L308) | — |
| `female_random_admiral_chance` | 女性提督の生成確率 | `0` | 標準候補 | [siam.txt L282](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L282) | — |
| `ground_attack` | 空対地攻撃 | `0.8` | 標準候補 | [soviet_ww3.txt L101](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L101) | — |
| `ground_attack_factor` | 空対地攻撃補正 | `0.01` | 標準候補 | [VIE_ideas.txt L894](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L894) | — |
| `heat_attrition` | 酷暑消耗 | `0.5` | 標準候補 | [PDG_Ideas.txt L1387](../Cold%20War%20Iron%20Curtain/common/ideas/PDG_Ideas.txt#L1387) | — |
| `heat_attrition_factor` | 酷暑消耗 | `0.1` | 標準候補 | [PDG_Ideas.txt L1025](../Cold%20War%20Iron%20Curtain/common/ideas/PDG_Ideas.txt#L1025) | — |
| `ht_equipment_design_cost_factor` | 装備の設計費（ht_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L65](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L65) | — |
| `invasion_preparation` | 上陸準備 | `-0.05` | 標準候補 | [siam.txt L291](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L291) | — |
| `land_doctrine_cost_factor` | 陸軍ドクトリンコスト | `-0.1` | 標準候補 | [PRC_50s.txt L721](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L721) | — |
| `land_night_attack` | 陸上夜戦 | `0.25` | 標準候補 | [VIN.txt L421](../Cold%20War%20Iron%20Curtain/common/ideas/VIN.txt#L421) | — |
| `land_reinforce_rate` | 増援確率 | `0.01` | 標準候補 | [PRC_50s.txt L734](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L734) | — |
| `light_tank_apc_chassis_design_cost_factor` | 装備の設計費（light_tank_apc_chassis） | `-0.25` | 標準候補 | [MIO_Ideas.txt L68](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L68) | — |
| `local_supplies` | 現地の供給 | `-0.05` | 標準候補 | [PRC_SOV_50s.txt L37](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L37) | — |
| `local_supplies_for_controller` | 現地の供給 | `0.1` | 標準候補 | [WPA_49.txt L28](../Cold%20War%20Iron%20Curtain/common/ideas/WPA_49.txt#L28) | — |
| `lt_equipment_design_cost_factor` | 装備の設計費（lt_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L64](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L64) | — |
| `max_army_group_size` | 軍集団の規模上限 | `-12` | 標準候補 | [JAP_Ideas.txt L1183](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1183) | — |
| `max_command_power` | 最大指揮力増加 | `15` | 標準候補 | [PRC_50s.txt L758](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L758) | — |
| `max_command_power_mult` | 最大指揮力増加倍率 | `0.05` | 標準候補 | [siam.txt L162](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L162) | — |
| `max_dig_in` | 最大塹壕陣地強度 | `0.8` | 標準候補 | [soviet_ww3.txt L103](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L103) | — |
| `max_organisation` | 最大指揮統制率 | `0.10` | 標準候補 | [indonesia.txt L238](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L238) | — |
| `max_planning` | 最大立案 | `0.15` | 標準候補 | [PRC_50s.txt L27](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L27) | — |
| `max_planning_factor` | 最大立案補正 | `0.05` | 標準候補 | [PRC_50s.txt L834](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L834) | — |
| `max_surrender_limit_offset` | 最低降伏限界 | `0.5` | 標準候補 | [indonesia.txt L144](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L144) | — |
| `max_training` | 訓練上限 | `0.05` | 標準候補 | [siam.txt L164](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L164) | — |
| `mbt_equipment_design_cost_factor` | 装備の設計費（mbt_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L66](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L66) | — |
| `mechanized_attack_factor` | 機械化部隊攻撃 | `0.05` | 標準候補 | [PRC_50s.txt L740](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L740) | — |
| `mechanized_defence_factor` | 機械化部隊防御 | `0.05` | 標準候補 | [PRC_50s.txt L741](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L741) | — |
| `mechanized_equipment_design_cost_factor` | 装備の設計費（mechanized_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L67](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L67) | — |
| `mechanized_heavy_equipment_design_cost_factor` | 装備の設計費（mechanized_heavy_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L69](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L69) | — |
| `military_leader_cost_factor` | 軍事指導者のコスト | `0.15` | 標準候補 | [PRC_50s.txt L848](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L848) | — |
| `mines_planting_by_fleets_factor` | 海軍の機雷敷設効率 | `0.05` | 標準候補 | [siam.txt L109](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L109) | — |
| `mines_sweeping_by_fleets_factor` | 海軍の掃海効率 | `0.05` | 標準候補 | [siam.txt L110](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L110) | — |
| `minimum_training_level` | 最低訓練レベル | `-0.1` | 標準候補 | [greece.txt L212](../Cold%20War%20Iron%20Curtain/common/ideas/greece.txt#L212) | — |
| `mobilization_speed` | 動員速度 | `0.1` | 標準候補 | [ukraine.txt L14](../Cold%20War%20Iron%20Curtain/common/ideas/ukraine.txt#L14) | — |
| `motorized_defence_factor` | 自動車化部隊防御 | `0.025` | 標準候補 | [soviet.txt L1383](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L1383) | — |
| `naval_accidents_chance` | 事故確率 | `-0.07` | 標準候補 | [generic_foci.txt L1155](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1155) | — |
| `naval_coordination` | 艦隊連携 | `0.1` | 標準候補 | [generic_foci.txt L564](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L564) | — |
| `naval_damage_factor` | 海戦ダメージ | `0.1` | 標準候補 | [britain.txt L397](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L397) | — |
| `naval_doctrine_cost_factor` | 海軍ドクトリンコスト | `-0.1` | 標準候補 | [PRC_50s.txt L875](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L875) | — |
| `naval_equipment_upgrade_xp_cost` | 海上装備経験値コスト | `-0.05` | 標準候補 | [siam.txt L276](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L276) | — |
| `naval_has_potf_in_combat_attack` | 海軍の誇りとの連携攻撃 | `0.03` | 標準候補 | [usa.txt L797](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L797) | — |
| `naval_has_potf_in_combat_defense` | 海軍の誇りとの連携防御 | `0.03` | 標準候補 | [usa.txt L798](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L798) | — |
| `naval_hit_chance` | 海軍の命中率 | `0.10` | 標準候補 | [generic_foci.txt L460](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L460) | — |
| `naval_invasion_capacity` | 強襲上陸の輸送上限 | `-100` | 標準候補 | [PRC_50s.txt L9](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L9) | — |
| `naval_invasion_penalty` | 強襲上陸ペナルティ | `-0.15` | 標準候補 | [siam.txt L288](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L288) | — |
| `naval_invasion_plan_cap` | 強襲上陸計画の上限 | `1` | 標準候補 | [MIO_Ideas.txt L311](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L311) | — |
| `naval_invasion_prep_speed` | 強襲上陸準備速度 | `-100` | 標準候補 | [PRC_50s.txt L8](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L8) | — |
| `naval_strike_targetting_factor` | 対艦照準 | `0.075` | 標準候補 | [PRC_50s.txt L966](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L966) | — |
| `navy_anti_air_attack_factor` | 海軍対空攻撃 | `0.1` | 標準候補 | [generic_foci.txt L1171](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1171) | — |
| `navy_capital_ship_attack_factor` | 主力艦攻撃 | `0.05` | 標準候補 | [generic_foci.txt L1191](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1191) | — |
| `navy_capital_ship_defence_factor` | 主力艦装甲 | `0.05` | 標準候補 | [generic_foci.txt L1192](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1192) | — |
| `navy_carrier_air_agility_factor` | 艦載機の機動性 | `0.15` | 標準候補 | [britain.txt L211](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L211) | — |
| `navy_carrier_air_attack_factor` | 艦載機の対空攻撃 | `0.15` | 標準候補 | [britain.txt L212](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L212) | — |
| `navy_carrier_air_targetting_factor` | 艦載機の対艦照準 | `0.1` | 標準候補 | [britain.txt L213](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L213) | — |
| `navy_casualty_on_hit` | 被弾時の海軍損害 | `-0.2` | 標準候補 | [generic_foci.txt L565](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L565) | — |
| `navy_casualty_on_sink` | 撃沈時の海軍損害 | `-0.2` | 標準候補 | [generic_foci.txt L566](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L566) | — |
| `navy_fuel_consumption_factor` | 海軍燃料消費 | `9` | 標準候補 | [saudi_arabia.txt L388](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L388) | — |
| `navy_intel_factor` | 海軍情報 | `0.15` | 標準候補 | [New_Ideologies_Ideas.txt L4985](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L4985) | — |
| `navy_intel_to_others` | 他国への海軍情報 | `-0.15` | 標準候補 | [New_Ideologies_Ideas.txt L4984](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L4984) | — |
| `navy_leader_cost_factor` | 海軍指揮官コスト | `-0.02` | 標準候補 | [siam.txt L283](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L283) | — |
| `navy_max_range_factor` | 海軍の最大航続距離 | `0.1` | 標準候補 | [generic_foci.txt L1163](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1163) | — |
| `navy_org_factor` | 海軍指揮統制率 | `0.05` | 標準候補 | [generic_foci.txt L249](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L249) | — |
| `navy_screen_attack_factor` | 直衛艦攻撃 | `0.05` | 標準候補 | [generic_foci.txt L1189](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1189) | — |
| `navy_screen_defence_factor` | 直衛艦防御 | `0.05` | 標準候補 | [generic_foci.txt L1190](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1190) | — |
| `navy_spending_modifier` | 海軍支出 | `-0.05` | 独自・参照あり | [JAP_Ideas.txt L667](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L667) | [IC_Econ_2024.txt L567](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L567) |
| `navy_submarine_attack_factor` | 潜水艦攻撃 | `0.05` | 標準候補 | [generic_foci.txt L1223](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1223) | — |
| `navy_submarine_defence_factor` | 潜水艦防御 | `0.05` | 標準候補 | [generic_foci.txt L1224](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1224) | — |
| `navy_submarine_detection_factor` | 潜水艦探知 | `0.25` | 標準候補 | [britain.txt L200](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L200) | — |
| `no_supply_grace` | 物資補給猶予 | `-24` | 標準候補 | [PRC_50s.txt L736](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L736) | — |
| `non_core_manpower` | 非中核州の人的資源 | `0.35` | 標準候補 | [soviet_ww3.txt L95](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L95) | — |
| `nuclear_production_factor` | 核兵器生産 | `-9999` | 標準候補 | [CWIC_nuclear_freeze.txt L8](../Cold%20War%20Iron%20Curtain/common/ideas/CWIC_nuclear_freeze.txt#L8) | — |
| `offence` | 攻撃 | `0.1` | 標準候補 | [kenya.txt L531](../Cold%20War%20Iron%20Curtain/common/ideas/kenya.txt#L531) | — |
| `org_loss_when_moving` | 移動による指揮統制率の減少 | `-0.15` | 標準候補 | [PRC_50s.txt L32](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L32) | — |
| `out_of_supply_factor` | 非戦闘補給切れペナルティ | `-0.5` | 標準候補 | [New_Ideologies_Ideas.txt L3938](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L3938) | — |
| `paradrop_organization_factor` | 空挺降下後の指揮統制率 | `0.15` | 標準候補 | [FRE_CEFEO.txt L307](../Cold%20War%20Iron%20Curtain/common/ideas/FRE_CEFEO.txt#L307) | — |
| `planning_speed` | 計画立案速度 | `0.05` | 標準候補 | [PRC_50s.txt L746](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L746) | — |
| `port_strike` | 港湾攻撃 | `0.06` | 標準候補 | [PRC_50s.txt L967](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L967) | — |
| `positioning` | ポジション値 | `0.03` | 標準候補 | [usa.txt L800](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L800) | — |
| `production_cost_max_battle_hull_heavy` | 艦艇の生産費上限（battle_hull_heavy） | `4000` | 標準候補 | [soviet.txt L2494](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2494) | — |
| `production_cost_max_battle_hull_light` | 艦艇の生産費上限（battle_hull_light） | `1500` | 標準候補 | [soviet.txt L2492](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2492) | — |
| `production_cost_max_battle_hull_medium` | 艦艇の生産費上限（battle_hull_medium） | `2000` | 標準候補 | [soviet.txt L2493](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2493) | — |
| `production_cost_max_carrier_hull` | 艦艇の生産費上限（carrier_hull） | `2200` | 標準候補 | [soviet.txt L2489](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2489) | — |
| `production_cost_max_carrier_hull_light` | 艦艇の生産費上限（carrier_hull_light） | `1000` | 標準候補 | [soviet.txt L2488](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2488) | — |
| `production_cost_max_carrier_hull_super` | 艦艇の生産費上限（carrier_hull_super） | `4000` | 標準候補 | [soviet.txt L2490](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2490) | — |
| `production_cost_max_screen_hull_heavy` | 艦艇の生産費上限（screen_hull_heavy） | `4000` | 標準候補 | [soviet.txt L2486](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2486) | — |
| `production_cost_max_screen_hull_medium` | 艦艇の生産費上限（screen_hull_medium） | `2000` | 標準候補 | [soviet.txt L2485](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2485) | — |
| `production_cost_max_sub_hull_large_double` | 艦艇の生産費上限（sub_hull_large_double） | `7000` | 標準候補 | [soviet.txt L2498](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2498) | — |
| `production_cost_max_sub_hull_large_single` | 艦艇の生産費上限（sub_hull_large_single） | `3500` | 標準候補 | [soviet.txt L2497](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2497) | — |
| `production_cost_max_sub_hull_small_single` | 艦艇の生産費上限（sub_hull_small_single） | `1800` | 標準候補 | [soviet.txt L2496](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2496) | — |
| `reassignment_duration_factor` | 軍の再配置期間 | `0.1` | 標準候補 | [indonesia.txt L50](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L50) | — |
| `recon_factor` | 偵察 | `0.01` | 標準候補 | [KOR_bills.txt L629](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_bills.txt#L629) | — |
| `recon_factor_while_entrenched` | 塹壕で防備されている間の偵察ボーナス | `0.01` | 標準候補 | [KOR_bills.txt L630](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_bills.txt#L630) | — |
| `recruitable_population` | 追加の徴兵可能人口 | `0.02` | 標準候補 | [SMI.txt L116](../Cold%20War%20Iron%20Curtain/common/ideas/SMI.txt#L116) | — |
| `recruitable_population_factor` | 徴兵可能人口補正 | `0.05` | 標準候補 | [ETR.txt L51](../Cold%20War%20Iron%20Curtain/common/ideas/ETR.txt#L51) | — |
| `refit_ic_cost` | 改装コスト | `-0.02` | 標準候補 | [siam.txt L277](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L277) | — |
| `refit_speed` | 改装速度 | `0.03` | 標準候補 | [siam.txt L278](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L278) | — |
| `required_garrison_factor` | 必要駐屯部隊 | `0.1` | 標準候補 | [New_Ideologies_Ideas.txt L2995](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L2995) | — |
| `screening_efficiency` | 直衛効率 | `0.05` | 標準候補 | [persia.txt L396](../Cold%20War%20Iron%20Curtain/common/ideas/persia.txt#L396) | — |
| `sht_equipment_design_cost_factor` | 装備の設計費（sht_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L63](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L63) | — |
| `sickness_chance` | 病気になる可能性 | `0.3` | 標準候補 | [soviet_ww3.txt L105](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L105) | — |
| `sortie_efficiency` | 出撃効率 | `0.1` | 標準候補 | [britain.txt L214](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L214) | — |
| `special_forces_attack_factor` | 特殊部隊攻撃 | `0.03` | 標準候補 | [siam.txt L179](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L179) | — |
| `special_forces_cap` | 特殊部隊キャパシティ倍率 | `0.10` | 標準候補 | [American_Mil_Ideas.txt L171](../Cold%20War%20Iron%20Curtain/common/ideas/American_Mil_Ideas.txt#L171) | — |
| `special_forces_cap_flat` | 特殊部隊上限の加算 | `30` | 標準候補 | [persia.txt L407](../Cold%20War%20Iron%20Curtain/common/ideas/persia.txt#L407) | — |
| `special_forces_defence_factor` | 特殊部隊防御 | `0.05` | 標準候補 | [siam.txt L180](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L180) | — |
| `special_forces_min` | 特殊部隊最低キャパシティ | `15` | 標準候補 | [britain.txt L296](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L296) | — |
| `special_forces_no_supply_grace` | 特殊部隊への補給猶予 | `72` | 標準候補 | [MIO_Ideas.txt L104](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L104) | — |
| `special_forces_out_of_supply_factor` | 補給切れの未戦闘特殊部隊 | `-0.05` | 標準候補 | [siam.txt L173](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L173) | — |
| `special_forces_training_time_factor` | 特殊部隊師団訓練時間 | `-0.05` | 独自・要確認 | [britain.txt L456](../Cold%20War%20Iron%20Curtain/common/ideas/britain.txt#L456) | — |
| `special_project_speed_factor` | 特別計画の速度 | `0.05` | 標準候補 | [american_ideas.txt L443](../Cold%20War%20Iron%20Curtain/common/ideas/american_ideas.txt#L443) | — |
| `spotting_chance` | 索敵速度 | `0.05` | 標準候補 | [persia.txt L395](../Cold%20War%20Iron%20Curtain/common/ideas/persia.txt#L395) | — |
| `static_anti_air_hit_chance_factor` | 固定対空砲の命中率補正 | `0.005` | 標準候補 | [soviet.txt L1546](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L1546) | — |
| `strategic_bomb_visibility` | 戦略爆撃時の視認性 | `-0.3` | 標準候補 | [siam.txt L125](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L125) | — |
| `supply_combat_penalties_on_core_factor` | 中核州での戦闘補給ペナルティ | `-0.15` | 標準候補 | [liberia_ideas.txt L391](../Cold%20War%20Iron%20Curtain/common/ideas/liberia_ideas.txt#L391) | — |
| `supply_consumption_factor` | 補給消費量 | `0.1` | 標準候補 | [PRC_50s.txt L789](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L789) | — |
| `supply_factor` | 供給効率 | `0.2` | 標準候補 | [PRC_50s.txt L66](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L66) | — |
| `supply_node_range` | 供給範囲 | `0.05` | 標準候補 | [PRC_gui_ideas.txt L177](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L177) | — |
| `support_equipment_design_cost_factor` | 装備の設計費（support_equipment） | `-0.25` | 標準候補 | [MIO_Ideas.txt L705](../Cold%20War%20Iron%20Curtain/common/ideas/MIO_Ideas.txt#L705) | — |
| `surrender_limit` | 降伏限界 | `-0.1` | 標準候補 | [PDG_Ideas.txt L1837](../Cold%20War%20Iron%20Curtain/common/ideas/PDG_Ideas.txt#L1837) | — |
| `terrain_penalty_reduction` | 地形ペナルティ削減 | `-0.2` | 標準候補 | [PRC_50s.txt L28](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L28) | — |
| `thermonuclear_production_factor` | 熱核兵器生産 | `-9999` | 標準候補 | [CWIC_nuclear_freeze.txt L9](../Cold%20War%20Iron%20Curtain/common/ideas/CWIC_nuclear_freeze.txt#L9) | — |
| `training_time_army_factor` | 師団訓練時間 | `0.05` | 標準候補 | [PRC_50s.txt L735](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L735) | — |
| `training_time_factor` | 訓練時間 | `-0.15` | 標準候補 | [PRC_SOV_50s.txt L107](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L107) | — |
| `transport_capacity` | 兵員輸送の必要輸送船数 | `-0.03` | 標準候補 | [siam.txt L279](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L279) | — |
| `unit_limit_bonus` | 師団数上限の加算 | `150` | 独自・参照あり | [PRC_50s.txt L708](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L708) | [CWIC_division_limit_effects.txt L39](../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_division_limit_effects.txt#L39) |
| `weekly_manpower` | 週毎の人的資源 | `-75` | 標準候補 | [PRC_50s.txt L1036](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1036) | — |
| `winter_attrition` | 冬季消耗 | `0.5` | 標準候補 | [PDG_Ideas.txt L1403](../Cold%20War%20Iron%20Curtain/common/ideas/PDG_Ideas.txt#L1403) | — |
| `winter_attrition_factor` | 冬季消耗 | `-0.50` | 標準候補 | [zimbabwe.txt L14](../Cold%20War%20Iron%20Curtain/common/ideas/zimbabwe.txt#L14) | — |
| `wounded_chance_factor` | 負傷確率 | `0.5` | 標準候補 | [soviet_ww3.txt L106](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L106) | — |

### 軍事 ／ `targeted_modifier`（11件）

対象国を `tag = CHI` などで指定します。

| キー | 意味 | 記述例の値 | 区分 | 国家精神の例 | スクリプト参照例 |
|---|---|---:|---|---|---|
| `ai_focus_defense_factor` | AI補正: 防衛重視 | `0.10` | 標準候補 | [indonesia.txt L38](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L38) | — |
| `airforce_intel_factor` | 空軍情報 | `0.05` | 標準候補 | [JAP_Ideas.txt L1990](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1990) | — |
| `army_core_attack_factor` | 中核州での師団攻撃 | `1` | 標準候補 | [Civil_war_ideas.txt L210](../Cold%20War%20Iron%20Curtain/common/ideas/Civil_war_ideas.txt#L210) | — |
| `army_core_defence_factor` | 中核州での師団防御 | `1` | 標準候補 | [Civil_war_ideas.txt L211](../Cold%20War%20Iron%20Curtain/common/ideas/Civil_war_ideas.txt#L211) | — |
| `army_intel_factor` | 陸軍情報 | `0.05` | 標準候補 | [JAP_Ideas.txt L1988](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1988) | — |
| `attack_bonus_against` | 対象国への攻撃 | `0.2` | 標準候補 | [PRC_50s.txt L525](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L525) | — |
| `attack_bonus_against_cores` | 対象国の中核州に対する攻撃 | `0.15` | 標準候補 | [VIN.txt L441](../Cold%20War%20Iron%20Curtain/common/ideas/VIN.txt#L441) | — |
| `defense_bonus_against` | 対象国への防御 | `0.15` | 標準候補 | [PRC_50s.txt L40](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L40) | — |
| `max_surrender_limit_offset` | 最低降伏限界 | `-0.4` | 標準候補 | [soviet_ww3.txt L126](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L126) | — |
| `navy_intel_factor` | 海軍情報 | `0.05` | 標準候補 | [JAP_Ideas.txt L1989](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1989) | — |
| `supply_node_range` | 供給範囲 | `1` | 標準候補 | [Civil_war_ideas.txt L212](../Cold%20War%20Iron%20Curtain/common/ideas/Civil_war_ideas.txt#L212) | — |

## 政治（119キー）

### 政治 ／ `modifier`（119件）

| キー | 意味 | 記述例の値 | 区分 | 国家精神の例 | スクリプト参照例 |
|---|---|---:|---|---|---|
| `ai_call_ally_desire_factor` | AI補正: 参戦要請欲求 | `0.5` | 標準候補 | [soviet_ww3.txt L107](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L107) | — |
| `ai_get_ally_desire_factor` | AI補正: 陣営拡張欲求 | `-1500` | 標準候補 | [New_Ideologies_Ideas.txt L10586](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L10586) | — |
| `ai_join_ally_desire_factor` | AI補正: 参戦要請受諾欲求 | `-1000` | 標準候補 | [IC_Laos_Raid.txt L17](../Cold%20War%20Iron%20Curtain/common/ideas/IC_Laos_Raid.txt#L17) | — |
| `annex_cost_factor` | 併合コスト | `10` | 標準候補 | [JAP_Ideas.txt L1348](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1348) | — |
| `assassination_success_rate` | 暗殺成功率 | `0.1` | 独自・要確認 | [soviet_ww3.txt L156](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L156) | — |
| `autonomy_gain` | 日毎の自治度獲得 | `-2.5` | 標準候補 | [zim_ideas.txt L348](../Cold%20War%20Iron%20Curtain/common/ideas/zim_ideas.txt#L348) | — |
| `autonomy_manpower_share` | 植民地編制の従属国人的資源の割合 | `0.5` | 標準候補 | [VIE_ideas.txt L938](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L938) | — |
| `black_operation_team_limit_modifier` | 秘密作戦班の上限 | `2` | 独自・要確認 | [New_Ideologies_Ideas.txt L13996](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13996) | — |
| `border_security_strength` | 国境警備 | `0.15` | 独自・要確認 | [soviet_ww3.txt L155](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L155) | — |
| `can_master_build_for_us` | 宗主国は従属国内に工場を建設可能 | `1` | 標準候補 | [WPA_49.txt L16](../Cold%20War%20Iron%20Curtain/common/ideas/WPA_49.txt#L16) | — |
| `centrist_acceptance` | 外交受容度（centrist） | `100` | 標準候補 | [american_ideas.txt L483](../Cold%20War%20Iron%20Curtain/common/ideas/american_ideas.txt#L483) | — |
| `centrist_drift` | 日々の支持率変化（centrist） | `0.2` | 標準候補 | [New_Ideologies_Ideas.txt L12147](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L12147) | — |
| `Christian_Democratic_drift` | 日々の支持率変化（Christian_Democratic） | `-0.05` | 標準候補 | [zzz_generic.txt L953](../Cold%20War%20Iron%20Curtain/common/ideas/zzz_generic.txt#L953) | — |
| `city_infiltration_speed` | 都市潜入速度 | `0.05` | 独自・要確認 | [soviet_ww3.txt L154](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L154) | — |
| `civilian_fear_modifier` | 民間人の恐怖 | `0.25` | 独自・要確認 | [soviet_ww3.txt L153](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L153) | — |
| `civilian_intel_decryption_bonus` | 暗号解読による民間情報 | `0.09` | 標準候補 | [PRC_SOV_50s.txt L71](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L71) | — |
| `civilian_intel_factor` | 民間情報 | `0.05` | 標準候補 | [New_Ideologies_Ideas.txt L985](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L985) | — |
| `civilian_intel_to_others` | 他国への民間情報 | `-0.05` | 標準候補 | [New_Ideologies_Ideas.txt L984](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L984) | — |
| `communism_acceptance` | 外交受容度（communism） | `10` | 標準候補 | [czechoslovakia.txt L326](../Cold%20War%20Iron%20Curtain/common/ideas/czechoslovakia.txt#L326) | — |
| `communism_drift` | 日々の支持率変化（communism） | `-0.004` | 標準候補 | [PRC_SOV_50s.txt L297](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L297) | — |
| `compliance_gain` | 迎合度の増加 | `0.01` | 標準候補 | [New_Ideologies_Ideas.txt L1773](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L1773) | — |
| `compliance_growth` | 迎合度増加速度 | `-0.5` | 標準候補 | [SMK.txt L10](../Cold%20War%20Iron%20Curtain/common/ideas/SMK.txt#L10) | — |
| `compliance_growth_on_our_occupied_states` | 敵占領州における迎合度増加速度 | `0.05` | 標準候補 | [liberia_ideas.txt L612](../Cold%20War%20Iron%20Curtain/common/ideas/liberia_ideas.txt#L612) | — |
| `conservative_acceptance` | 外交受容度（conservative） | `100` | 標準候補 | [american_ideas.txt L480](../Cold%20War%20Iron%20Curtain/common/ideas/american_ideas.txt#L480) | — |
| `conservative_drift` | 日々の支持率変化（conservative） | `0.001` | 標準候補 | [nicaragua.txt L11](../Cold%20War%20Iron%20Curtain/common/ideas/nicaragua.txt#L11) | — |
| `crowd_cover_efficiency` | 群衆への潜伏効率 | `0.15` | 独自・要確認 | [JAP_Ideas.txt L1980](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1980) | — |
| `defensive_war_stability_factor` | 防衛戦争時の安定度 | `0.05` | 標準候補 | [KOR_bills.txt L514](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_bills.txt#L514) | — |
| `democratic_acceptance` | 外交受容度（democratic） | `-5` | 標準候補 | [czechoslovakia.txt L296](../Cold%20War%20Iron%20Curtain/common/ideas/czechoslovakia.txt#L296) | — |
| `democratic_drift` | 日々の支持率変化（democratic） | `1.00` | 標準候補 | [czechoslovakia.txt L443](../Cold%20War%20Iron%20Curtain/common/ideas/czechoslovakia.txt#L443) | — |
| `disabled_ideas` | 使用禁止のアイデア | `1` | 標準候補 | [WGR_Ideas.txt L206](../Cold%20War%20Iron%20Curtain/common/ideas/WGR_Ideas.txt#L206) | — |
| `drift_defence_factor` | イデオロギー動揺対処力 | `0.15` | 標準候補 | [PRC_50s.txt L1201](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1201) | [separatism_effects.txt L53](../Cold%20War%20Iron%20Curtain/common/scripted_effects/separatism_effects.txt#L53) |
| `economy_cost_factor` | 経済法コスト | `+0.25` | 標準候補 | [ethiopia.txt L213](../Cold%20War%20Iron%20Curtain/common/ideas/ethiopia.txt#L213) | — |
| `education_gain_rate` | 教育水準の上昇率 | `0.03` | 独自・参照あり | [USA_Congress_Acts.txt L383](../Cold%20War%20Iron%20Curtain/common/ideas/USA_Congress_Acts.txt#L383) | [IC_literacy_calculations.txt L218](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_literacy_calculations.txt#L218) |
| `education_spending_modifier` | 教育支出 | `-0.05` | 独自・参照あり | [spain_ideas.txt L241](../Cold%20War%20Iron%20Curtain/common/ideas/spain_ideas.txt#L241) | [IC_Econ_2024.txt L252](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L252) |
| `enemy_declare_war_tension` | 我々に対する宣戦による国際緊張度 | `1` | 標準候補 | [JAP_Ideas.txt L1347](../Cold%20War%20Iron%20Curtain/common/ideas/JAP_Ideas.txt#L1347) | — |
| `enemy_justify_war_goal_time` | 我々に対する戦争目標正当化時間 | `100` | 標準候補 | [generic_foci.txt L210](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L210) | — |
| `enemy_operative_capture_chance_factor` | 敵国諜報員の逮捕率 | `0.15` | 標準候補 | [IC_Edicts.txt L301](../Cold%20War%20Iron%20Curtain/common/ideas/IC_Edicts.txt#L301) | — |
| `enemy_operative_detection_chance_factor` | 敵国諜報員の露見確率補正 | `0.1` | 標準候補 | [finland.txt L119](../Cold%20War%20Iron%20Curtain/common/ideas/finland.txt#L119) | — |
| `enemy_operative_recruitment_chance` | 敵国籍の諜報員募集率 | `0.25` | 標準候補 | [IC_Edicts.txt L300](../Cold%20War%20Iron%20Curtain/common/ideas/IC_Edicts.txt#L300) | — |
| `fascism_acceptance` | 外交受容度（fascism） | `-50` | 標準候補 | [_event.txt L197](../Cold%20War%20Iron%20Curtain/common/ideas/_event.txt#L197) | — |
| `fascism_drift` | 日々の支持率変化（fascism） | `0.01` | 標準候補 | [New_Ideologies_Ideas.txt L13260](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L13260) | — |
| `foreign_subversive_activites` | 外国による破壊工作 | `-0.1` | 標準候補 | [yugoslavia.txt L883](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L883) | — |
| `generate_wargoal_tension` | 戦争目標作成に必要な国際緊張度 | `-0.4` | 標準候補 | [cold_war_turkey.txt L181](../Cold%20War%20Iron%20Curtain/common/ideas/cold_war_turkey.txt#L181) | — |
| `guarantee_cost` | 独立保障コスト | `-0.15` | 標準候補 | [CAN_ideas.txt L78](../Cold%20War%20Iron%20Curtain/common/ideas/CAN_ideas.txt#L78) | — |
| `guarantee_tension` | 独立保障に必要な国際緊張度 | `1.0` | 標準候補 | [zzz_generic.txt L779](../Cold%20War%20Iron%20Curtain/common/ideas/zzz_generic.txt#L779) | — |
| `healthcare_spending_modifier` | 医療支出 | `0.05` | 独自・参照あり | [CAN_ideas.txt L23](../Cold%20War%20Iron%20Curtain/common/ideas/CAN_ideas.txt#L23) | [IC_Econ_2024.txt L236](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L236) |
| `improve_relations_maintain_cost_factor` | 関係改善の維持コスト | `-0.25` | 標準候補 | [PRC_gui_ideas.txt L269](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L269) | — |
| `intel_from_operatives_factor` | 諜報員と潜入資産から獲得した情報 | `0.2` | 標準候補 | [pdg.txt L15](../Cold%20War%20Iron%20Curtain/common/ideas/pdg.txt#L15) | — |
| `intel_gathering_speed` | 情報収集速度 | `0.1` | 独自・要確認 | [liberia_ideas.txt L560](../Cold%20War%20Iron%20Curtain/common/ideas/liberia_ideas.txt#L560) | — |
| `intel_network_gain` | 情報網強度獲得 | `-0.25` | 標準候補 | [syria_ideas.txt L256](../Cold%20War%20Iron%20Curtain/common/ideas/syria_ideas.txt#L256) | — |
| `intel_network_gain_factor` | 情報網強度獲得補正 | `0.25` | 標準候補 | [PRC_50s.txt L571](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L571) | — |
| `intelligence_agency_defense` | 防諜 | `2` | 標準候補 | [SWK_ideas.txt L17](../Cold%20War%20Iron%20Curtain/common/ideas/SWK_ideas.txt#L17) | — |
| `islamism_acceptance` | 外交受容度（islamism） | `100` | 標準候補 | [saudi_ideas.txt L174](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_ideas.txt#L174) | — |
| `islamism_drift` | 日々の支持率変化（islamism） | `-0.05` | 標準候補 | [New_Ideologies_Ideas.txt L8825](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L8825) | — |
| `join_faction_tension` | 陣営加入に必要な国際緊張度 | `-0.2` | 標準候補 | [PRC_SOV_50s.txt L182](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L182) | — |
| `justify_war_goal_time` | 戦争目標正当化時間 | `-0.1` | 標準候補 | [WGR_Ideas.txt L788](../Cold%20War%20Iron%20Curtain/common/ideas/WGR_Ideas.txt#L788) | — |
| `legitimacy_daily` | 日毎の正統性獲得 | `-0.05` | 標準候補 | [WPA_49.txt L50](../Cold%20War%20Iron%20Curtain/common/ideas/WPA_49.txt#L50) | — |
| `lend_lease_tension` | レンドリースに必要な国際緊張度 | `-0.15` | 標準候補 | [usa.txt L190](../Cold%20War%20Iron%20Curtain/common/ideas/usa.txt#L190) | — |
| `liberal_acceptance` | 外交受容度（liberal） | `100` | 標準候補 | [american_ideas.txt L484](../Cold%20War%20Iron%20Curtain/common/ideas/american_ideas.txt#L484) | — |
| `liberal_conservatism_drift` | 日々の支持率変化（liberal_conservatism） | `-0.001` | 標準候補 | [generic_foci.txt L1270](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L1270) | — |
| `Liberal_Conservatism_drift` | 日々の支持率変化（Liberal_Conservatism） | `0.02` | 標準候補 | [CAN_ideas.txt L54](../Cold%20War%20Iron%20Curtain/common/ideas/CAN_ideas.txt#L54) | — |
| `liberal_drift` | 日々の支持率変化（liberal） | `0.02` | 標準候補 | [_ideologies.txt L190](../Cold%20War%20Iron%20Curtain/common/ideas/_ideologies.txt#L190) | — |
| `maoism_acceptance` | 外交受容度（maoism） | `25` | 標準候補 | [penutbrittle.txt L421](../Cold%20War%20Iron%20Curtain/common/ideas/penutbrittle.txt#L421) | — |
| `maoism_drift` | 日々の支持率変化（maoism） | `0.005` | 標準候補 | [PRC_SOV_50s.txt L298](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L298) | — |
| `master_ideology_drift` | 日々の支持率変化（master_ideology） | `0.05` | 標準候補 | [PRC_50s.txt L1408](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1408) | — |
| `monarchism_acceptance` | 外交受容度（monarchism） | `100` | 標準候補 | [saudi_ideas.txt L172](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_ideas.txt#L172) | — |
| `monarchism_drift` | 日々の支持率変化（monarchism） | `0.02` | 標準候補 | [siam.txt L575](../Cold%20War%20Iron%20Curtain/common/ideas/siam.txt#L575) | — |
| `monthly_population` | 月間人口増加 | `-0.04` | 標準候補 | [PRC_SOV_50s.txt L293](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L293) | — |
| `MONTHLY_POPULATION` | 月間人口増加 | `-0.25` | 標準候補 | [New_Ideologies_Ideas.txt L9531](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L9531) | [Morrocco_Decisions.txt L140](../Cold%20War%20Iron%20Curtain/common/decisions/Morrocco_Decisions.txt#L140) |
| `nationalist_acceptance` | 外交受容度（nationalist） | `100` | 標準候補 | [saudi_ideas.txt L171](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_ideas.txt#L171) | — |
| `nationalist_drift` | 日々の支持率変化（nationalist） | `0.01` | 標準候補 | [syria_ideas.txt L397](../Cold%20War%20Iron%20Curtain/common/ideas/syria_ideas.txt#L397) | — |
| `neutrality_acceptance` | 外交受容度（neutrality） | `100` | 標準候補 | [saudi_ideas.txt L173](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_ideas.txt#L173) | — |
| `neutrality_drift` | 日々の支持率変化（neutrality） | `0.001` | 標準候補 | [New_Ideologies_Ideas.txt L3434](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L3434) | — |
| `offensive_war_stability_factor` | 攻撃戦争時の安定度 | `0.1` | 標準候補 | [KOR_bills.txt L809](../Cold%20War%20Iron%20Curtain/common/ideas/KOR_bills.txt#L809) | — |
| `operative_slot` | 諜報員スロット | `1` | 標準候補 | [generic_foci.txt L110](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L110) | — |
| `opinion_gain_monthly` | 月々の評価の改善 | `5` | 標準候補 | [PRC_SOV_50s.txt L183](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L183) | — |
| `opinion_gain_monthly_factor` | 月々の評価の改善 | `0.15` | 標準候補 | [PRC_gui_ideas.txt L240](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L240) | — |
| `opinion_gain_monthly_same_ideology` | 同一イデオロギーによる月々の評価 | `15` | 標準候補 | [PRC_SOV_50s.txt L323](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L323) | — |
| `opinion_gain_monthly_same_ideology_factor` | 同一イデオロギーによる月々の評価 | `0.002` | 標準候補 | [PRC_SOV_50s.txt L88](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L88) | — |
| `party_popularity_stability_factor` | 政党支持率による安定度 | `0.15` | 標準候補 | [PRC_50s.txt L1202](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1202) | — |
| `PM_Approval_Rating` | 首相支持率 | `-0.02` | 独自・参照あり | [indonesia.txt L106](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L106) | [00_on_actions.txt L19](../Cold%20War%20Iron%20Curtain/common/on_actions/00_on_actions.txt#L19) |
| `policing_spending_modifier` | 警察支出 | `0.1` | 独自・参照あり | [saf_ideas.txt L381](../Cold%20War%20Iron%20Curtain/common/ideas/saf_ideas.txt#L381) | [IC_Econ_2024.txt L243](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L243) |
| `political_power_cost` | 日々の政治力消費 | `0.08` | 標準候補 | [PRC_SOV_50s.txt L324](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L324) | — |
| `political_power_factor` | 政治力獲得 | `0.1` | 標準候補 | [PRC_50s.txt L1192](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1192) | — |
| `political_power_gain` | 日毎の政治力獲得 | `-0.15` | 標準候補 | [PRC_gui_ideas.txt L159](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L159) | — |
| `public_services_spending_modifier` | 公共サービス支出 | `-0.03` | 独自・参照あり | [CAN_ideas.txt L55](../Cold%20War%20Iron%20Curtain/common/ideas/CAN_ideas.txt#L55) | [IC_Econ_2024.txt L260](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L260) |
| `radical_shiaism_drift` | 日々の支持率変化（radical_shiaism） | `0.1` | 標準候補 | [New_Ideologies_Ideas.txt L8914](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L8914) | — |
| `resistance_activity` | レジスタンス活動 | `-0.15` | 標準候補 | [portugal.txt L274](../Cold%20War%20Iron%20Curtain/common/ideas/portugal.txt#L274) | — |
| `resistance_damage_to_garrison` | 守備隊への損害 | `-0.15` | 標準候補 | [VIN.txt L405](../Cold%20War%20Iron%20Curtain/common/ideas/VIN.txt#L405) | — |
| `resistance_damage_to_garrison_on_our_occupied_states` | 自国の被占領州での守備隊への損害 | `-0.1` | 標準候補 | [KOR.txt L269](../Cold%20War%20Iron%20Curtain/common/ideas/KOR.txt#L269) | — |
| `resistance_decay` | レジスタンス減衰速度 | `0.10` | 標準候補 | [soviet.txt L2791](../Cold%20War%20Iron%20Curtain/common/ideas/soviet.txt#L2791) | — |
| `resistance_growth` | レジスタンス増加速度 | `-0.1` | 標準候補 | [yugoslavia.txt L884](../Cold%20War%20Iron%20Curtain/common/ideas/yugoslavia.txt#L884) | — |
| `resistance_growth_on_our_occupied_states` | 敵占領州におけるレジスタンス増加速度 | `-0.1` | 標準候補 | [liberia_ideas.txt L611](../Cold%20War%20Iron%20Curtain/common/ideas/liberia_ideas.txt#L611) | — |
| `resistance_target` | レジスタンスの目標値 | `-0.05` | 標準候補 | [SAU_1950s_ideas.txt L161](../Cold%20War%20Iron%20Curtain/common/ideas/SAU_1950s_ideas.txt#L161) | — |
| `resistance_target_on_our_occupied_states` | 敵占領州におけるレジスタンスの目標値 | `-0.1` | 標準候補 | [KOR.txt L268](../Cold%20War%20Iron%20Curtain/common/ideas/KOR.txt#L268) | — |
| `Salafism_acceptance` | 外交受容度（Salafism） | `100` | 標準候補 | [saudi_ideas.txt L176](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_ideas.txt#L176) | — |
| `Salafism_drift` | 日々の支持率変化（Salafism） | `-0.05` | 標準候補 | [New_Ideologies_Ideas.txt L8826](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L8826) | — |
| `send_volunteer_divisions_required` | 義勇軍派遣のために要求される師団 | `-1` | 標準候補 | [saudi_arabia.txt L339](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_arabia.txt#L339) | — |
| `send_volunteer_factor` | 義勇軍の最大師団数 | `0.1` | 標準候補 | [PRC_gui_ideas.txt L270](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L270) | — |
| `send_volunteer_size` | 義勇軍の最大師団数 | `5` | 標準候補 | [PRC_SOV_50s.txt L106](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L106) | — |
| `send_volunteers_tension` | 義勇軍派遣に必要な国際緊張度 | `0.1` | 標準候補 | [liberia_ideas.txt L53](../Cold%20War%20Iron%20Curtain/common/ideas/liberia_ideas.txt#L53) | — |
| `Social_Democratic_drift` | 日々の支持率変化（Social_Democratic） | `0.0005` | 標準候補 | [New_Ideologies_Ideas.txt L3443](../Cold%20War%20Iron%20Curtain/common/ideas/New_Ideologies_Ideas.txt#L3443) | — |
| `Social_Liberalism_drift` | 日々の支持率変化（Social_Liberalism） | `0.025` | 標準候補 | [liberia_ideas.txt L466](../Cold%20War%20Iron%20Curtain/common/ideas/liberia_ideas.txt#L466) | — |
| `socialist_acceptance` | 外交受容度（socialist） | `100` | 標準候補 | [saudi_ideas.txt L170](../Cold%20War%20Iron%20Curtain/common/ideas/saudi_ideas.txt#L170) | — |
| `socialist_drift` | 日々の支持率変化（socialist） | `0.01` | 標準候補 | [PRC_50s.txt L1065](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1065) | — |
| `stability_factor` | 安定度 | `-0.1` | 標準候補 | [PRC_gui_ideas.txt L158](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L158) | — |
| `stability_weekly` | 週毎の安定度 | `-0.005` | 標準候補 | [PRC_50s.txt L1035](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1035) | [zzz_fallout_mapmodes_scripted_localisation.txt L106](../Cold%20War%20Iron%20Curtain/common/scripted_localisation/zzz_fallout_mapmodes_scripted_localisation.txt#L106) |
| `stability_weekly_factor` | 週毎の安定度獲得 | `0.05` | 標準候補 | [portugal.txt L390](../Cold%20War%20Iron%20Curtain/common/ideas/portugal.txt#L390) | [zzz_fallout_mapmodes_scripted_localisation.txt L107](../Cold%20War%20Iron%20Curtain/common/scripted_localisation/zzz_fallout_mapmodes_scripted_localisation.txt#L107) |
| `subjects_autonomy_gain` | 従属国の自治度獲得 | `-1` | 標準候補 | [generic_foci.txt L850](../Cold%20War%20Iron%20Curtain/common/ideas/generic_foci.txt#L850) | — |
| `subversive_activites_upkeep` | 破壊活動費 | `0.2` | 標準候補 | [PRC_SOV_50s.txt L70](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L70) | — |
| `trade_laws_cost_factor` | 貿易法コスト | `-0.25` | 標準候補 | [iraq_ideas.txt L155](../Cold%20War%20Iron%20Curtain/common/ideas/iraq_ideas.txt#L155) | — |
| `trotskyism_acceptance` | 外交受容度（trotskyism） | `10` | 標準候補 | [YUG_60s_ideas.txt L86](../Cold%20War%20Iron%20Curtain/common/ideas/YUG_60s_ideas.txt#L86) | — |
| `trotskyism_drift` | 日々の支持率変化（trotskyism） | `0.03` | 標準候補 | [PRC_50s.txt L1343](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_50s.txt#L1343) | — |
| `war_stability_factor` | 戦時安定度 | `0.15` | 標準候補 | [PRC_gui_ideas.txt L113](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_gui_ideas.txt#L113) | — |
| `war_support_factor` | 戦争協力度 | `-0.14` | 標準候補 | [PRC_SOV_50s.txt L13](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L13) | — |
| `war_support_weekly` | 週毎の戦争協力度 | `0.01` | 標準候補 | [PRC_SOV_50s.txt L320](../Cold%20War%20Iron%20Curtain/common/ideas/PRC_SOV_50s.txt#L320) | [zzz_fallout_mapmodes_scripted_localisation.txt L127](../Cold%20War%20Iron%20Curtain/common/scripted_localisation/zzz_fallout_mapmodes_scripted_localisation.txt#L127) |
| `war_support_weekly_factor` | 週毎の戦争協力度獲得 | `0.01` | 標準候補 | [WGR_Ideas.txt L57](../Cold%20War%20Iron%20Curtain/common/ideas/WGR_Ideas.txt#L57) | [zzz_fallout_mapmodes_scripted_localisation.txt L128](../Cold%20War%20Iron%20Curtain/common/scripted_localisation/zzz_fallout_mapmodes_scripted_localisation.txt#L128) |
| `weekly_casualties_war_support` | 週毎の戦争協力度（戦闘死傷者） | `0.05` | 標準候補 | [VIE_ideas.txt L1405](../Cold%20War%20Iron%20Curtain/common/ideas/VIE_ideas.txt#L1405) | — |
| `welfare_spending_modifier` | 福祉支出 | `0.05` | 独自・参照あり | [CAN_ideas.txt L12](../Cold%20War%20Iron%20Curtain/common/ideas/CAN_ideas.txt#L12) | [IC_Econ_2024.txt L228](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L228) |

### 政治 ／ `targeted_modifier`（4件）

対象国を `tag = CHI` などで指定します。

| キー | 意味 | 記述例の値 | 区分 | 国家精神の例 | スクリプト参照例 |
|---|---|---:|---|---|---|
| `civilian_intel_factor` | 民間情報 | `-0.1` | 標準候補 | [soviet_ww3.txt L160](../Cold%20War%20Iron%20Curtain/common/ideas/soviet_ww3.txt#L160) | — |
| `compliance_growth` | 迎合度増加速度 | `-0.5` | 標準候補 | [indonesia.txt L37](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L37) | — |
| `intel_network_gain_factor` | 情報網強度獲得補正 | `0.15` | 標準候補 | [IC_Edicts.txt L190](../Cold%20War%20Iron%20Curtain/common/ideas/IC_Edicts.txt#L190) | — |
| `opinion_gain_monthly_factor` | 月々の評価の改善 | `-0.05` | 標準候補 | [indonesia.txt L69](../Cold%20War%20Iron%20Curtain/common/ideas/indonesia.txt#L69) | — |

## 付録　独自定義だけを別途確認した項目

以下は上記の国家精神で数値の使用例が見つからなかった補正です。州用なども含むため、国家精神でそのまま使えるとは限りません。

### 付録 ／ 経済

| キー | 意味 | 定義上の分類 | 表示形式 | 定義 | スクリプト参照例 |
|---|---|---|---|---|---|
| `cap_automotive` | 自動車産業能力 | country | number | [influence_modifier_definitions.txt L186](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L186) | [cwic_cg_unlocks_scripted_triggers.txt L75](../Cold%20War%20Iron%20Curtain/common/scripted_triggers/cwic_cg_unlocks_scripted_triggers.txt#L75) |
| `cap_electronics` | 電子産業能力 | country | number | [influence_modifier_definitions.txt L192](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L192) | [cwic_cg_unlocks_scripted_triggers.txt L106](../Cold%20War%20Iron%20Curtain/common/scripted_triggers/cwic_cg_unlocks_scripted_triggers.txt#L106) |
| `cap_light_industry` | 軽工業能力 | country | number | [influence_modifier_definitions.txt L198](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L198) | [cwic_cg_unlocks_scripted_triggers.txt L27](../Cold%20War%20Iron%20Curtain/common/scripted_triggers/cwic_cg_unlocks_scripted_triggers.txt#L27) |
| `cap_management` | 経営管理能力 | country | number | [influence_modifier_definitions.txt L246](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L246) | [cwic_cg_unlocks_scripted_triggers.txt L31](../Cold%20War%20Iron%20Curtain/common/scripted_triggers/cwic_cg_unlocks_scripted_triggers.txt#L31) |
| `cap_precision_manufacturing` | 精密製造能力 | country | number | [influence_modifier_definitions.txt L252](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L252) | [cwic_cg_unlocks_scripted_triggers.txt L36](../Cold%20War%20Iron%20Curtain/common/scripted_triggers/cwic_cg_unlocks_scripted_triggers.txt#L36) |
| `consumer_goods_export_rate` | 消費財輸出率 | all | percentage | [lar_operation_modifiers_pre_definition.txt L23](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/lar_operation_modifiers_pre_definition.txt#L23) | [IC_Consumer_Goods.txt L1493](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Consumer_Goods.txt#L1493) |
| `industry_research_speed` | 産業研究速度 | war_production | percentage | [zzz_restored_modifier_definitions.txt L76](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L76) | — |
| `local_production_factory_max_efficiency_factor` | 州の最大生産効率 | state | percentage | [zzz_restored_modifier_definitions.txt L97](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L97) | — |
| `modifier_industrial_output` | 工業生産 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L91](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L91) | — |
| `modifier_infrastructure_cost` | インフラ費用 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L99](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L99) | — |
| `modifier_infrastructure_speed` | インフラ建設速度 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L107](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L107) | — |
| `modifier_joint_project_efficiency` | 共同事業効率 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L115](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L115) | — |
| `modifier_railway_maintenance` | 鉄道維持費 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L139](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L139) | — |
| `modifier_rural_development` | 農村開発 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L147](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L147) | — |
| `modifier_technology_cost` | 技術費用 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L163](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L163) | — |
| `modifier_trade_efficiency` | 貿易効率 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L171](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L171) | — |
| `monthly_building_loss` | 月間建物損失 | state | percentage | [zzz_restored_modifier_definitions.txt L104](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L104) | — |
| `PRC_modifier_Agricultral_PE` | 農業生産効率 | country | percentage | [PRC_Generic_GUI_modifiers.txt L13](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/PRC_Generic_GUI_modifiers.txt#L13) | — |
| `PRC_modifier_Heavy_Industrial_PE` | 重工業生産効率 | country | percentage | [PRC_Generic_GUI_modifiers.txt L7](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/PRC_Generic_GUI_modifiers.txt#L7) | — |
| `PRC_modifier_Light_Industrial_PE` | 軽工業生産効率 | country | percentage | [PRC_Generic_GUI_modifiers.txt L1](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/PRC_Generic_GUI_modifiers.txt#L1) | — |
| `production_efficiency_gain_factor` | 生産効率成長 | war_production | percentage | [zzz_restored_modifier_definitions.txt L132](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L132) | — |
| `space_booster_size` | ブースター規模 | country | number | [modifier_definitions.txt L41](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/modifier_definitions.txt#L41) | — |
| `space_spending_modifier` | 宇宙開発支出 | country | percentage | [influence_modifier_definitions.txt L171](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L171) | [IC_Econ_2024.txt L619](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L619) |
| `space_upper_stage_size` | ロケット上段規模 | country | number | [modifier_definitions.txt L68](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/modifier_definitions.txt#L68) | — |
| `tax_avoidance_elasticity` | 租税回避の弾力性 | country | number | [lar_operation_modifiers_pre_definition.txt L61](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/lar_operation_modifiers_pre_definition.txt#L61) | — |
| `trade_goods_cost` | 貿易財コスト | country | percentage | [zzz_restored_modifier_definitions.txt L153](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L153) | — |

### 付録 ／ 軍事

| キー | 意味 | 定義上の分類 | 表示形式 | 定義 | スクリプト参照例 |
|---|---|---|---|---|---|
| `air_defence` | 対空防御 | air | percentage | [zzz_restored_modifier_definitions.txt L6](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L6) | — |
| `air_intel_to_others` | 他国に渡る空軍情報 | intelligence_agency | percentage | [zzz_restored_modifier_definitions.txt L13](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L13) | — |
| `anti_balistic_coverage_modifier` | 州の弾道ミサイル迎撃範囲 | state | percentage_in_hundred | [modifier_definitions.txt L34](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/modifier_definitions.txt#L34) | [WMD_NukeEvents.txt L20](../Cold%20War%20Iron%20Curtain/events/WMD_NukeEvents.txt#L20) |
| `army_experience_gain_mult` | 陸軍経験値獲得倍率 | army | percentage | [zzz_restored_modifier_definitions.txt L34](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L34) | — |
| `division_training_time` | 師団訓練時間 | army | percentage | [zzz_restored_modifier_definitions.txt L69](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L69) | — |
| `guerrilla_detection_chance` | ゲリラ発見率 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L35](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L35) | — |
| `insurgent_training_bonus` | 反乱勢力の訓練 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L43](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L43) | — |
| `jungle_stealth` | ジャングルでの隠密性 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L51](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L51) | — |
| `strategic_forces_spending_modifier` | 戦略軍支出 | country | percentage | [influence_modifier_definitions.txt L165](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L165) | [IC_Econ_2024.txt L602](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IC_Econ_2024.txt#L602) |
| `unit_limit_factor` | 師団数上限の倍率補正 | army | percentage | [modifier_definitions.txt L103](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/modifier_definitions.txt#L103) | [CWIC_division_limit_effects.txt L44](../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_division_limit_effects.txt#L44) |
| `urban_warfare_bonus` | 市街戦補正 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L259](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L259) | — |

### 付録 ／ 政治

| キー | 意味 | 定義上の分類 | 表示形式 | 定義 | スクリプト参照例 |
|---|---|---|---|---|---|
| `agency_upgrade_time` | 情報機関のアップグレード時間 | country | number | [Intelligence_agency_modifiers.txt L3](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L3) | — |
| `deception_ops_success_bonus` | 欺瞞作戦成功率 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L19](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L19) | — |
| `foreign_aid_efficiency` | 対外援助効率 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L27](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L27) | — |
| `health_spending_modifier` | 保健支出 | country | percentage | [influence_modifier_definitions.txt L7](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L7) | — |
| `lend_lease_cost` | レンドリース費用 | country | percentage | [zzz_restored_modifier_definitions.txt L90](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L90) | — |
| `lend_lease_tension_limit` | レンドリースの国際緊張度による制限 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L59](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L59) | — |
| `modifier_domestic_surveillance` | 国内監視 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L75](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L75) | — |
| `modifier_foreign_policy_aggression` | 外交の攻撃性 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L83](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L83) | — |
| `modifier_mass_media_spending` | マスメディア支出 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L123](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L123) | — |
| `modifier_press_freedom` | 報道の自由 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L131](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L131) | — |
| `modifier_social_cohesion` | 社会の結束 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L155](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L155) | — |
| `network_stealth` | 諜報網の隠密性 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L179](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L179) | — |
| `occupation_cost` | 占領コスト | country | percentage | [zzz_restored_modifier_definitions.txt L111](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L111) | — |
| `operation_cost` | 任務コスト | intelligence_agency | percentage | [lar_operation_modifiers_pre_definition.txt L10](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/lar_operation_modifiers_pre_definition.txt#L10) | — |
| `operation_infiltrate_outcome` | 潜入の有効性 | intelligence_agency | percentage | [lar_operation_modifiers_pre_definition.txt L17](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/lar_operation_modifiers_pre_definition.txt#L17) | — |
| `operation_outcome` | 任務有効性 | intelligence_agency | percentage | [lar_operation_modifiers_pre_definition.txt L3](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/lar_operation_modifiers_pre_definition.txt#L3) | — |
| `political_advisor_cost_factor` | 政治顧問コスト | politics | percentage | [zzz_restored_modifier_definitions.txt L125](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L125) | — |
| `propaganda_efficiency` | 宣伝効率 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L187](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L187) | — |
| `propaganda_effort` | 宣伝活動 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L195](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L195) | — |
| `psyops_effectiveness` | 心理作戦の効果 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L203](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L203) | — |
| `radicalization_speed` | 急進化速度 | politics | percentage | [zzz_restored_modifier_definitions.txt L139](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L139) | — |
| `resistance_attack_bonus` | レジスタンス攻撃補正 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L211](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L211) | — |
| `rural_stealth_detection` | 農村での潜伏発見 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L219](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L219) | — |
| `sabotage_stealth_bonus` | 破壊工作の隠密性 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L227](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L227) | — |
| `subversive_activism` | 破壊活動 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L243](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L243) | — |
| `suppression_factor` | 制圧力 | country | percentage | [zzz_restored_modifier_definitions.txt L146](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/zzz_restored_modifier_definitions.txt#L146) | — |
| `trace_diversion_ability` | 追跡回避能力 | country | percentage_in_hundred | [Intelligence_agency_modifiers.txt L251](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/Intelligence_agency_modifiers.txt#L251) | — |
| `war_reperations` | 戦争賠償 | country | number | [influence_modifier_definitions.txt L178](../Cold%20War%20Iron%20Curtain/common/modifier_definitions/influence_modifier_definitions.txt#L178) | [IncomeGenerator.txt L291](../Cold%20War%20Iron%20Curtain/common/scripted_effects/IncomeGenerator.txt#L291) |
