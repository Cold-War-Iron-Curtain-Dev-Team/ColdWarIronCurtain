# 中国の国家精神（1949年開始）

国家方針の `completion_reward`、ディシジョンの `complete_effect` や `remove_effect` から PRC の国スコープで呼び出します。

増加は未所持からレベル1、最大5です。減少はレベル1から解除します。マイナスの国家精神も数値が大きいほど影響が強くなります。

|国家精神|開始時|1段階上げる|1段階下げる|
|---|---:|---|---|
|人民解放戦争|固定|—|—|
|銃口による政権|3|`PRC_Increase_Gun_Barrel_Government = yes`|`PRC_Decrease_Gun_Barrel_Government = yes`|
|流血のない戦争|3|`PRC_Increase_War_Without_Bloodshed = yes`|`PRC_Decrease_War_Without_Bloodshed = yes`|
|農村からの革命|4|`PRC_Increase_Rural_Revolution = yes`|`PRC_Decrease_Rural_Revolution = yes`|
|相入れない同志|5|`PRC_Increase_Incompatible_Comrades = yes`|`PRC_Decrease_Incompatible_Comrades = yes`|
|人民への奉仕|3|`PRC_Increase_Serve_the_People = yes`|`PRC_Decrease_Serve_the_People = yes`|
|荒廃した経済|5|`PRC_Increase_Devastated_Economy = yes`|`PRC_Decrease_Devastated_Economy = yes`|
|崩壊した通貨秩序|5|`PRC_Increase_Monetary_Collapse = yes`|`PRC_Decrease_Monetary_Collapse = yes`|
|農村における封建主義|5|`PRC_Increase_Rural_Feudalism = yes`|`PRC_Decrease_Rural_Feudalism = yes`|
|教育不足|5|`PRC_Increase_Inadequate_Education = yes`|`PRC_Decrease_Inadequate_Education = yes`|
|不統一な軍事装備|3|`PRC_Increase_Mixed_Arsenal = yes`|`PRC_Decrease_Mixed_Arsenal = yes`|
|素人軍人|4|`PRC_Increase_Amateur_Soldiers = yes`|`PRC_Decrease_Amateur_Soldiers = yes`|
|脆弱な海空軍|5|`PRC_Increase_Weak_Navy_and_Air_Force = yes`|`PRC_Decrease_Weak_Navy_and_Air_Force = yes`|

## 支持率

毎週、PRCが支配する国共内戦マップ上の州に適用します。以下は1レベルあたりのポイント数です。

- 銃口による政権は全対象州に +0.01。
- 農村からの革命は農村に +0.01。
- 相入れない同志は都市に −0.01。

都市の判定には州フラグ `is_urban_state` を使います。それ以外の対象州は農村扱いです。開始時の合計は農村 +0.07、都市 −0.02 です。

## 記述例

```hoi4
completion_reward = {
    PRC_Increase_Serve_the_People = yes
    PRC_Decrease_Devastated_Economy = yes
}
```

## 1レベルあたりの補正

数値はスクリプト上の値です。各補正に現在のレベルを掛けると適用値になります。

|国家精神|補正|
|---|---|
|銃口による政権|`resistance_target = -0.02`、`required_garrison_factor = -0.015`、`PRC_weekly_support_all = 0.01`|
|流血のない戦争|`maoism_drift = 0.01`、`drift_defence_factor = 0.02`|
|農村からの革命|`army_spending_modifier = -0.01`、`PRC_weekly_support_rural = 0.01`|
|相入れない同志|`political_power_factor = -0.02`、`stability_factor = -0.01`、`war_support_factor = -0.01`、`PRC_weekly_support_urban = -0.01`|
|人民への奉仕|`industrial_capacity_factory = 0.015`、`production_factory_efficiency_gain_factor = 0.02`、`industry_repair_factor = 0.025`|
|荒廃した経済|`production_speed_buildings_factor = -0.05`、`production_speed_infrastructure_factor = -0.02`、`production_speed_rail_way_factor = -0.02`|
|崩壊した通貨秩序|`modifier_tax_efficiacy = -0.025`、`productivity_factor = -0.01`、`industrial_park_income_bonus = -0.015`、`office_park_income_bonus = -0.015`|
|農村における封建主義|`public_services_spending_modifier = 0.01`、`policing_spending_modifier = 0.01`|
|教育不足|`research_speed_factor = -0.04`、`local_resources_factor = -0.015`|
|不統一な軍事装備|`army_org_factor = -0.015`、`army_speed_factor = -0.01`、`army_infantry_attack_factor = -0.01`|
|素人軍人|`experience_gain_army_factor = -0.025`、`command_power_gain_mult = -0.03`、`max_command_power = -2`|
|脆弱な海空軍|`navy_org_factor = -0.03`、`navy_max_range_factor = -0.02`、`air_mission_efficiency = -0.035`、`air_accidents_factor = 0.02`|
