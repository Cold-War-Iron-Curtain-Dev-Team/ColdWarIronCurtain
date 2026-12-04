focus_tree = {
	id = PRC_70s
	country = {
		factor = 0
		modifier = {
			add = 0
		}
	}


	default = no
	focus = {
		id = greeting_the_great_70s
		icon = GFX_PRC_focus_icon_1
		cost = 3
		x = 14
		y = 0
		#allow_branch = {
		#	date < 1972.12.31
		#}
		completion_reward = {
			add_political_power = 25
		}
	}
	focus = {
		id = war_preparations
		icon = GFX_goal_generic_cavalry
		cost = 3
		x = 53
		y = 11
		completion_reward = {
			custom_effect_tooltip = war_preparations_tt
			hidden_effect = {
				increase_military_policy = yes
			}
			army_experience = 10
		}
	}
	focus = {
		id = continue_the_constraction_of_the_third_tier_city
		icon = GFX_goal_generic_construction2
		cost = 3
		x = 27
		y = 0
		completion_reward = {
			if = {
				limit = {
					NOT = { has_idea = PRC_third_line_construction_1 }
					NOT = { has_idea = PRC_third_line_construction_2 }
					NOT = { has_idea = PRC_third_line_construction_3 }
				}
				add_ideas = PRC_third_line_construction_1
			}
			set_country_flag = third_line_construction
		}
	}
	focus = {
		id = interior_affairs
		icon = GFX_goal_generic_cavalry
		cost = 3
		x = 36
		y = 0
		completion_reward = {
			custom_effect_tooltip = interior_affairs_tt
			hidden_effect = {
				increase_service_policy = yes
			}
		}
	}
	focus = {
		id = ninteen_sixteen_national_economic_plan
		icon = GFX_goal_generic_cavalry
		cost = 3
		x = 46
		y = 0
		completion_reward = {
			custom_effect_tooltip = ninteen_sixteen_national_economic_plan_tt
			hidden_effect = {
				step_towards_planned = yes
			}
		}
	}
	focus = {
		id = construction_of_national_microwave_communication_network
		icon = GFX_goal_generic_cavalry
		cost = 5
		x = 41
		y = 2
		completion_reward = {
			if = {
				limit = { 608 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				608 = { add_building_construction = { type = radar_station level = 1 instant_build = yes } }
			}
			if = {
				limit = { 620 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				620 = { add_building_construction = { type = radar_station level = 1 instant_build = yes } }
			}
			add_tech_bonus = { bonus = 0.15 uses = 1 category = coms_tech }
		}
	}
	focus = {
		id = expansion_of_water_conservancy_construction_in_rural_areas
		icon = GFX_goal_generic_cavalry
		cost = 5
		x = 49
		y = 3
		prerequisite = { focus = build_hydropower_plants_in_rual_areas }
		completion_reward = {
			if = {
				limit = { 607 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				607 = { add_building_construction = { type = water_infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 597 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				597 = { add_building_construction = { type = water_infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 606 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				606 = { add_building_construction = { type = water_infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = imported_chemical_fiber_and_fertilizer_equipment
		icon = GFX_goal_generic_cavalry
		cost = 3
		x = 57
		y = 0
		completion_reward = {
			if = {
				limit = { 609 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = rubber amount = 3 state = 609 }
			}
			if = {
				limit = { 606 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = rubber amount = 3 state = 606 }
			}
			custom_effect_tooltip = imported_chemical_fiber_and_fertilizer_equipment_tt
			hidden_effect = {
				set_temp_variable = { ci_light = 1 }
				cwic_add_consumer_industry = yes
			}
		}
	}
	
	focus = {
		id = symposium_of_the_Adminstrative_group_of_the_CMC
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = greeting_the_great_70s }
		x = 13
		y = 1
		completion_reward = {
			add_war_support = 0.03
			custom_effect_tooltip = symposium_of_the_Adminstrative_group_of_the_CMC_tt
			hidden_effect = {
				if = {
					limit = { has_power_balance = { id = PRC_Sino_Soviet_relations_bop } }
					add_power_balance_value = { id = PRC_Sino_Soviet_relations_bop value = -0.05 }
				}
			}
			country_event = { id = prc.205 }
		}
	}
	focus = {
		id = preparing_for_war_against_the_soviet_union
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = symposium_of_the_Adminstrative_group_of_the_CMC }
		x = 12
		y = 2
		completion_reward = {
			custom_effect_tooltip = preparing_for_war_against_the_soviet_union_tt
			hidden_effect = {
				increase_military_policy = yes
				if = {
					limit = { has_power_balance = { id = PRC_Sino_Soviet_relations_bop } }
					add_power_balance_value = { id = PRC_Sino_Soviet_relations_bop value = -0.05 }
				}
			}
			add_timed_idea = { idea = preparing_for_war_against_the_soviet_union_ideas days = 365 }
			set_variable = { THIS.idea_len_@token:preparing_for_war_against_the_soviet_union_ideas = 365 }
			set_variable = { THIS.idea_date_@token:preparing_for_war_against_the_soviet_union_ideas = global.num_days }
			if = {
				limit = { 714 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				714 = {
					add_building_construction = { type = bunker level = 2 instant_build = yes province = 7832 }
					add_building_construction = { type = bunker level = 2 instant_build = yes province = 12548 }
					add_building_construction = { type = bunker level = 2 instant_build = yes province = 10368 }
				}
			}
			if = {
				limit = { 1570 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				1570 = {
					add_building_construction = { type = bunker level = 2 instant_build = yes province = 10612 }
					add_building_construction = { type = bunker level = 2 instant_build = yes province = 12690 }
				}
			}
			if = {
				limit = { 612 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				612 = { add_building_construction = { type = bunker level = 2 instant_build = yes province = 7727 } }
			}
			if = {
				limit = { 611 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				611 = { add_building_construction = { type = bunker level = 2 instant_build = yes province = 1551 } }
			}
			if = {
				limit = { 621 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				621 = { add_building_construction = { type = bunker level = 2 instant_build = yes province = 10629 } }
			}
		}
	}
	focus = {
		id = Dig_more_shelters_chaign
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = greeting_the_great_70s }
		x = 15
		y = 1
		completion_reward = {
			if = {
				limit = { 608 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				608 = { add_building_construction = { type = nuclear_bunker level = 1 instant_build = yes } }
			}
			if = {
				limit = { 714 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				714 = { add_building_construction = { type = nuclear_bunker level = 1 instant_build = yes } }
			}
			if = {
				limit = { 715 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				715 = { add_building_construction = { type = nuclear_bunker level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = Vice_chairman_lins_order
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Dig_more_shelters_chaign }
		prerequisite = { focus = symposium_of_the_Adminstrative_group_of_the_CMC }
		x = 14
		y = 2
		completion_reward = {
			add_war_support = 0.02
			add_popularity = { ideology = neutrality popularity = 0.02 }
		}
	}
	focus = {
		id = Evacuation_of_party_and_state_leaders
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Dig_more_shelters_chaign }
		x = 16
		y = 2
		completion_reward = {
			add_timed_idea = { idea = Evacuation_of_party_and_state_leaders_ideas days = 90 }
			set_variable = { THIS.idea_len_@token:Evacuation_of_party_and_state_leaders_ideas = 90 }
			set_variable = { THIS.idea_date_@token:Evacuation_of_party_and_state_leaders_ideas = global.num_days }
		}
	}
	focus = {
		id = One_strike_three_anti
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Evacuation_of_party_and_state_leaders }
		prerequisite = { focus = Vice_chairman_lins_order }
		prerequisite = { focus = preparing_for_war_against_the_soviet_union }
		x = 14
		y = 3
		completion_reward = {
			custom_effect_tooltip = One_strike_three_anti_tt
			hidden_effect = {
				increase_cpi_policy = yes
			}
			add_stability = -0.02
			add_popularity = { ideology = maoism popularity = 0.01 }
		}
	}
	focus = {
		id = Decentralization_higher_education_institutions_to_the_grassroots
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = One_strike_three_anti }
		x = 12
		y = 4
		completion_reward = {
			add_timed_idea = { idea = Decentralization_higher_education_institutions_to_the_grassroots_ideas days = 540 }
			set_variable = { THIS.idea_len_@token:Decentralization_higher_education_institutions_to_the_grassroots_ideas = 540 }
			set_variable = { THIS.idea_date_@token:Decentralization_higher_education_institutions_to_the_grassroots_ideas = global.num_days }
		}
	}
	focus = {
		id = The_Central_Working_Conference
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = One_strike_three_anti }
		x = 14
		y = 4
		completion_reward = {
			country_event = { id = prc.206 }
		}
	}
	focus = {
		id = purge_the_may_sixteenth_anti_revolution_elements
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = The_Central_Working_Conference }
		x = 11
		y = 5
		completion_reward = {
			add_political_power = 50
			add_stability = -0.03
		}
	}
	focus = {
		id = The_formation_of_the_university_of_worker_peasant_soldier
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = The_Central_Working_Conference }
		x = 14
		y = 5
		completion_reward = {
			add_timed_idea = { idea = The_formation_of_the_university_of_worker_peasant_soldier_ideas days = 400 }
			set_variable = { THIS.idea_len_@token:The_formation_of_the_university_of_worker_peasant_soldier_ideas = 400 }
			set_variable = { THIS.idea_date_@token:The_formation_of_the_university_of_worker_peasant_soldier_ideas = global.num_days }
		}
	}
	focus = {
		id = discussion_on_the_reletion_or_abolition_of_the_chairmanship
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = The_Central_Working_Conference }
		x = 16
		y = 5
		completion_reward = {
			country_event = { id = prc.211 }
		}
	}
	focus = {
		id = second_plenary_session_of_ninth_central_committee
		icon = GFX_PRC_focus_icon_4
		cost = 5
		prerequisite = { focus = The_formation_of_the_university_of_worker_peasant_soldier }
		prerequisite = { focus = discussion_on_the_reletion_or_abolition_of_the_chairmanship }
		x = 14
		y = 6
		bypass = {
			has_country_flag = linbiao_dead
		}
		select_effect = {
			country_event = {
				id = prc.212
			}
		}
		completion_reward = {
			custom_effect_tooltip = second_plenary_session_of_ninth_central_committee_tt
			set_country_flag = PRC_70s_lushan_plenum_held
		}
		available = {
			date > 1970.8.1
		}
	}
	focus = {
		id = Decentralization_of_enterprises_to_the_grassroots
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = One_strike_three_anti }
		x = 16
		y = 4
		completion_reward = {
			add_timed_idea = { idea = Decentralization_of_enterprises_to_the_grassroots_ideas days = 540 }
			set_variable = { THIS.idea_len_@token:Decentralization_of_enterprises_to_the_grassroots_ideas = 540 }
			set_variable = { THIS.idea_date_@token:Decentralization_of_enterprises_to_the_grassroots_ideas = global.num_days }
		}
	}
	focus = {
		id = Retention_of_the_chairmanship
		icon = GFX_goal_generic_cavalry
		cost = 1
		prerequisite = { focus = second_plenary_session_of_ninth_central_committee }
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_event_completed_tt
				always = no
			}
		}
		mutually_exclusive = { focus = abolition_of_the_chairmanship }
		completion_reward = {
			custom_effect_tooltip = Retention_of_the_chairmanship_tt
			add_popularity = { ideology = neutrality popularity = 0.02 }
		}
		x = 17
		y = 7
		bypass = {
			has_country_flag = linbiao_dead
		}
		ai_will_do = {
			base = 0
		}
	}
	focus = {
		id = The_criticize_of_yao_and_focus_on_intraparty_discipline_campaign
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Retention_of_the_chairmanship }
		completion_reward = {
			custom_effect_tooltip = The_criticize_of_yao_and_focus_on_intraparty_discipline_campaign_tt
			add_popularity = { ideology = maoism popularity = -0.02 }
			add_popularity = { ideology = neutrality popularity = 0.01 }
		}
		x = 16
		y = 8
		bypass = {
			has_country_flag = linbiao_dead
		}
	}
	focus = {
		id = supressing_jiang_qings_bloc
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Retention_of_the_chairmanship }
		x = 18
		y = 8
		bypass = {
			has_country_flag = linbiao_dead
		}
		completion_reward = {
			add_popularity = { ideology = maoism popularity = -0.03 }
			add_popularity = { ideology = neutrality popularity = 0.02 }
			add_popularity = { ideology = socialist popularity = 0.01 }
		}
	}
	focus = {
		id = establishing_the_enius_theory
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = The_criticize_of_yao_and_focus_on_intraparty_discipline_campaign }
		prerequisite = { focus = supressing_jiang_qings_bloc }
		x = 17
		y = 9
		bypass = {
			has_country_flag = linbiao_dead
		}
		completion_reward = {
			add_stability = -0.02
			add_popularity = { ideology = neutrality popularity = 0.03 }
			add_popularity = { ideology = maoism popularity = -0.02 }
		}
	}
	focus = {
		id = resumpition_of_railroad_construction_in_the_third_line_area
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = continue_the_constraction_of_the_third_tier_city }
		x = 21
		y = 1
		completion_reward = {
			if = {
				limit = { has_idea = PRC_third_line_construction_1 }
				swap_ideas = { remove_idea = PRC_third_line_construction_1 add_idea = PRC_third_line_construction_2 }
			}
			else_if = {
				limit = {
					NOT = { has_idea = PRC_third_line_construction_2 }
					NOT = { has_idea = PRC_third_line_construction_3 }
				}
				add_ideas = PRC_third_line_construction_2
			}
		}
	}
	focus = {
		id = expansion_of_local_railroad_network
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = resumpition_of_railroad_construction_in_the_third_line_area }
		x = 20
		y = 2
		completion_reward = {
			if = {
				limit = { 603 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				603 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 605 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				605 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = power_of_our_people
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = expansion_of_local_railroad_network }
		x = 19
		y = 3
		completion_reward = {
			add_timed_idea = { idea = power_of_our_people days = 720 }
			set_variable = { THIS.idea_len_@token:power_of_our_people = 720 }
			set_variable = { THIS.idea_date_@token:power_of_our_people = global.num_days }
		}
	}
	focus = {
		id = nspring_labor_enthusiasm_with_literature_and_art
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = power_of_our_people }
		x = 18
		y = 4
		completion_reward = {
			remove_ideas = power_of_our_people
			add_timed_idea = { idea = power_of_our_people_2 days = 720 }
		}
	}
	focus = {
		id = the_electrification_of_Baocheng_Railway
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = resumpition_of_railroad_construction_in_the_third_line_area }
		x = 22
		y = 2
		completion_reward = {
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				622 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 605 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				605 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = standardized_railroad_construction_system
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_electrification_of_Baocheng_Railway }
		prerequisite = { focus = expansion_of_local_railroad_network }
		x = 21
		y = 3
		completion_reward = {
			if = {
				limit = { has_idea = PRC_third_line_construction_2 }
				swap_ideas = { remove_idea = PRC_third_line_construction_2 add_idea = PRC_third_line_construction_3 }
			}
			else_if = {
				limit = { NOT = { has_idea = PRC_third_line_construction_3 } }
				add_ideas = PRC_third_line_construction_3
			}
		}
	}
	focus = {
		id = second_north_south_main_line
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = standardized_railroad_construction_system focus = power_of_our_people }
		x = 20
		y = 4
		completion_reward = {
			if = {
				limit = { 607 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				607 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 620 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				620 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = Northern_China_agricultural_conference
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = second_plenary_session_of_ninth_central_committee }
		x = 23
		y = 7
		completion_reward = {
			custom_effect_tooltip = Northern_China_agricultural_conference_tt
			hidden_effect = {
				if = { limit = { 614 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					614 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = restore_agricultural_production
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Northern_China_agricultural_conference }
		x = 21
		y = 8
		completion_reward = {
			add_timed_idea = { idea = restore_agricultural_production_ideas days = 365 }
			set_variable = { THIS.idea_len_@token:restore_agricultural_production_ideas = 365 }
			set_variable = { THIS.idea_date_@token:restore_agricultural_production_ideas = global.num_days }
		}
	}
	focus = {
		id = standarized_railroad_management_sysytem
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = standardized_railroad_construction_system }
		x = 22
		y = 4
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = train_tech }
		}
	}
	focus = {
		id = neconnectivity_to_the_southwest
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_electrification_of_Baocheng_Railway }
		x = 23
		y = 3
		completion_reward = {
			if = {
				limit = { 325 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				325 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 1557 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				1557 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 605 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				605 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 603 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				603 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = empphasis_on_sixty_article_regulations_for_agriculture
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Northern_China_agricultural_conference }
		x = 25
		y = 8
		completion_reward = {
			custom_effect_tooltip = empphasis_on_sixty_article_regulations_for_agriculture_tt
			hidden_effect = {
				step_towards_market = yes
			}
		}
	}
	focus = {
		id = third_line_area_exploration_campaigns
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = continue_the_constraction_of_the_third_tier_city }
		x = 26
		y = 1
		completion_reward = {
			custom_effect_tooltip = third_line_area_exploration_campaigns_tt
			hidden_effect = {
				if = { limit = { 616 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					616 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
				if = { limit = { 283 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					283 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = exporation_oil_and_gas_plants_in_the_third_line_area
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = third_line_area_exploration_campaigns }
		x = 27
		y = 2
		completion_reward = {
			if = {
				limit = { 601 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 3 state = 601 }
			}
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 2 state = 622 }
			}
		}
	}
	focus = {
		id = connectivity_to_the_coal_and_O_G_mines
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = exporation_oil_and_gas_plants_in_the_third_line_area }
		x = 27
		y = 4
		completion_reward = {
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				622 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 283 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				283 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 616 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				616 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 605 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				605 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = relocation_of_university_clooeges_and_enterprises_to_the_india
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = continue_the_constraction_of_the_third_tier_city }
		x = 29
		y = 1
		completion_reward = {
			custom_effect_tooltip = relocation_of_university_clooeges_and_enterprises_to_the_india_tt
			hidden_effect = {
				if = { limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					622 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
				if = { limit = { 605 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					605 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
				if = { limit = { 601 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					601 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
				if = { limit = { 620 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					620 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
			}
			add_stability = -0.02
		}
	}
	focus = {
		id = developing_military_enterprise_in_the_southwest_china
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = relocation_of_university_clooeges_and_enterprises_to_the_india }
		prerequisite = { focus = third_line_area_exploration_campaigns }
		x = 30
		y = 2
		completion_reward = {
			custom_effect_tooltip = developing_military_enterprise_in_the_southwest_china_tt
			hidden_effect = {
				increase_military_policy = yes
				if = { limit = { 601 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					601 = { set_temp_variable = { development_progress_change = 15 } cwic_add_development_progress = yes }
				}
				if = { limit = { 605 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					605 = { set_temp_variable = { development_progress_change = 15 } cwic_add_development_progress = yes }
				}
				if = { limit = { 603 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					603 = { set_temp_variable = { development_progress_change = 15 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = expansion_of_steel_and_metallurgical
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = developing_military_enterprise_in_the_southwest_china }
		x = 30
		y = 3
		completion_reward = {
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = tungsten amount = 6 state = 622 }
			}
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = steel amount = 6 state = 622 }
			}
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = chromium amount = 6 state = 622 }
			}
			if = {
				limit = { 283 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = tungsten amount = 6 state = 283 }
			}
			if = {
				limit = { 283 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = steel amount = 5 state = 283 }
			}
			if = {
				limit = { 283 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = chromium amount = 5 state = 283 }
			}
		}
	}
	focus = {
		id = exploration_of_large_reserves_oil_plant
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = neconnectivity_to_the_southwest }
		x = 30
		y = 4
		completion_reward = {
			if = {
				limit = { 283 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 6 state = 283 }
			}
			if = {
				limit = { 622 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 8 state = 622 }
			}
			if = {
				limit = { 616 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 6 state = 616 }
			}
		}
	}
	focus = {
		id = foucusing_on_diplomacy
		icon = GFX_goal_molotov_ribbentrop_pact
		cost = 3
		x = 46
		y = 5
		completion_reward = {
			add_timed_idea = { idea = PRC_70s_ambassadors_return days = 365 }
		}
	}
	focus = {
		id = a_meet_with_edgar_snow
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = foucusing_on_diplomacy }
		x = 30
		y = 6
		completion_reward = {
			if = {
				limit = { country_exists = USA }
				USA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			set_country_flag = PRC_70s_signal_to_washington
		}
	}
	focus = {
		id = the_ball_of_ping_pong_representative_to_visit_china
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = a_meet_with_edgar_snow }
		x = 30
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = USA }
				USA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = USA }
				add_opinion_modifier = { target = USA modifier = small_increase }
			}
		}
		available = {
			date > 1971.4.1
		}
	}
	focus = {
		id = invite_US_representatives_to_visit_china
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_ball_of_ping_pong_representative_to_visit_china }
		x = 30
		y = 9
		completion_reward = {
			custom_effect_tooltip = invite_US_representatives_to_visit_china_tt
			USA = { country_event = { id = prc.230 } }
		}
		available = {
			USA = {
				exists = yes
				NOT = { has_war_with = ROOT }
			}
		}
		bypass = {
			NOT = { country_exists = USA }
		}
	}
	focus = {
		id = Nixons_ice_breaking_visit_to_china
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = invite_US_representatives_to_visit_china }
		x = 30
		y = 10
		completion_reward = {
			set_country_flag = PRC_70s_sino_us_rapprochement
			USA = { set_country_flag = PRC_70s_sino_us_rapprochement }
			if = {
				limit = { country_exists = USA }
				USA = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }
			}
			if = {
				limit = { country_exists = USA }
				add_opinion_modifier = { target = USA modifier = medium_increase }
			}
			custom_effect_tooltip = Nixons_ice_breaking_visit_to_china_tt
			hidden_effect = {
				if = {
					limit = { has_power_balance = { id = PRC_Sino_Soviet_relations_bop } }
					add_power_balance_value = { id = PRC_Sino_Soviet_relations_bop value = -0.05 }
				}
			}
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_us_visit_accepted_tt
				has_country_flag = PRC_70s_US_visit_accepted
			}
		}
		bypass = {
			OR = {
				has_country_flag = PRC_70s_US_visit_declined
				NOT = { country_exists = USA }
			}
		}
	}
	focus = {
		id = Nixons_shock
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Nixons_ice_breaking_visit_to_china }
		x = 29
		y = 11
		completion_reward = {
			if = {
				limit = { country_exists = JAP }
				JAP = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			set_country_flag = PRC_70s_nixon_shock
		}
	}
	focus = {
		id = korean_penisula
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Nixons_shock }
		x = 29
		y = 12
		completion_reward = {
			if = {
				limit = { country_exists = KPA }
				KPA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
	}
	focus = {
		id = Cut_off_aid_to_DPRK
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = korean_penisula }
		mutually_exclusive = { focus = continued_aid_to_DPRK }
		x = 30
		y = 13
		completion_reward = {
			if = {
				limit = { country_exists = KPA }
				KPA = { add_opinion_modifier = { target = ROOT modifier = large_decrease } }
			}
			set_country_flag = PRC_70s_kpa_aid_cut
			add_political_power = 50
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = continued_aid_to_DPRK
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = korean_penisula }
		mutually_exclusive = { focus = Cut_off_aid_to_DPRK }
		x = 28
		y = 13
		completion_reward = {
			custom_effect_tooltip = continued_aid_to_DPRK_tt
			if = {
				limit = { country_exists = KPA }
				KPA = { country_event = { id = prc.234 } }
			}
		}
		bypass = {
			NOT = { country_exists = KPA }
		}
		ai_will_do = {
			base = 5
			modifier = {
				factor = 2
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = Use_ROK_instead_of_South_Korea
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Cut_off_aid_to_DPRK }
		x = 30
		y = 14
		completion_reward = {
			if = {
				limit = { country_exists = KOR }
				KOR = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = KOR }
				add_opinion_modifier = { target = KOR modifier = small_increase }
			}
			if = {
				limit = { country_exists = KPA }
				KPA = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
		}
	}
	focus = {
		id = Sino_US_trade_talk
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Nixons_ice_breaking_visit_to_china }
		x = 31
		y = 11
		completion_reward = {
			add_timed_idea = { idea = PRC_70s_sino_american_trade days = 720 }
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_rapprochement_tt
				has_country_flag = PRC_70s_sino_us_rapprochement
			}
		}
		bypass = {
			NOT = { country_exists = USA }
		}
	}
	focus = {
		id = ninteen_seventy_two_japen_china_joint_communique
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Sino_US_trade_talk }
		x = 23
		y = 12
		completion_reward = {
			custom_effect_tooltip = ninteen_seventy_two_japen_china_joint_communique_tt
			JAP = { country_event = { id = prc.232 } }
		}
		available = {
			JAP = {
				exists = yes
				NOT = { has_war_with = ROOT }
			}
		}
		bypass = {
			OR = {
				NOT = { country_exists = JAP }
				has_country_flag = PRC_JAP_normalized
			}
		}
	}
	focus = {
		id = request_to_lift_the_embargo_decree_against_china
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Sino_US_trade_talk }
		x = 31
		y = 12
		completion_reward = {
			if = {
				limit = { has_idea = UN_Trade_Sanctions }
				custom_effect_tooltip = request_to_lift_the_embargo_decree_against_china_tt
				hidden_effect = {
					set_temp_variable = { un_q_target = ROOT.id }
					set_temp_variable = { un_q_action = 14 }
					set_temp_variable = { un_q_state = 0 }
					set_temp_variable = { un_q_id = 0 }
					UN_QUEUE_SCRIPTED_RESOLUTION = yes
				}
			}
			else = {
				if = {
					limit = { country_exists = USA }
					USA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
				}
			}
		}
	}
	focus = {
		id = continue_eight_sixteen_nuclear_military_project
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = continue_the_constraction_of_the_third_tier_city }
		x = 32
		y = 1
		completion_reward = {
			custom_effect_tooltip = continue_eight_sixteen_nuclear_military_project_tt
			hidden_effect = {
				increase_strategic_forces_policy = yes
			}
			add_tech_bonus = { bonus = 0.15 uses = 1 category = nuclear_reactor }
		}
	}
	focus = {
		id = price_reduction_for_drugs
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = interior_affairs }
		x = 35
		y = 1
		completion_reward = {
			custom_effect_tooltip = price_reduction_for_drugs_tt
			hidden_effect = {
				increase_healthcare_rate = yes
			}
		}
	}
	focus = {
		id = several_provinsions_on_the_protection_and_improvement_of_enviornment
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = price_reduction_for_drugs }
		x = 35
		y = 2
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = ecoenergy }
			add_stability = 0.01
		}
	}
	focus = {
		id = problem_of_Down_to_countrysides_movement
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = several_provinsions_on_the_protection_and_improvement_of_enviornment }
		x = 35
		y = 3
		completion_reward = {
			custom_effect_tooltip = problem_of_Down_to_countrysides_movement_tt
			hidden_effect = {
				increase_welfare_rate = yes
			}
		}
	}
	focus = {
		id = set_up_vocational_and_techincal_training_schools
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = problem_of_Down_to_countrysides_movement }
		x = 34
		y = 4
		completion_reward = {
			custom_effect_tooltip = set_up_vocational_and_techincal_training_schools_tt
			hidden_effect = {
				increase_education_rate = yes
			}
		}
	}
	focus = {
		id = Relation_with_sotheast_asian_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = foucusing_on_diplomacy }
		x = 35
		y = 6
		completion_reward = {
			if = {
				limit = { country_exists = MAL }
				MAL = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = PHI }
				PHI = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = SIA }
				SIA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
	}
	focus = {
		id = support_the_Top_Indochina_people
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Relation_with_sotheast_asian_countries }
		x = 35
		y = 7
		completion_reward = {
			indochina_struggle_add_communist_diplomatic_points = yes
		}
	}
	focus = {
		id = support_vietnams_struggle_against_US
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_the_Top_Indochina_people }
		x = 33
		y = 8
		completion_reward = {
			indochina_struggle_add_communist_military_points = yes
			if = {
				limit = { country_exists = VIN NOT = { has_war_with = VIN } }
				send_equipment = { equipment = infantry_equipment amount = 1000 target = VIN }
			}
			set_country_flag = CWIC_volunteers_to_VIN
		}
		available = {
			country_exists = VIN
		}
		bypass = {
			NOT = { country_exists = VIN }
		}
	}
	focus = {
		id = Abandoned_Sihanouk
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_the_Top_Indochina_people }
		mutually_exclusive = { focus = support_Sihanouk }
		x = 35
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = CAM }
				CAM = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			set_country_flag = PRC_70s_abandoned_sihanouk
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = China_Vietnam_border_conflict
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = Abandoned_Sihanouk focus = support_Sihanouk }
		x = 35
		y = 9
		completion_reward = {
			army_experience = 10
			if = {
				limit = { 1768 = { is_owned_by = VIN } }
				create_wargoal = { type = take_state_focus target = VIN generator = { 1768 } }
			}
		}
		available = {
			OR = {
				has_completed_focus = Abandoned_Sihanouk
				has_completed_focus = Support_Khmer_Rouge
			}
			date > 1979.1.1
			VIN = {
				exists = yes
				NOT = { is_subject_of = ROOT }
				NOT = { is_in_faction_with = ROOT }
			}
		}
		bypass = {
			NOT = { country_exists = VIN }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 2
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = continue_the_policy_of_down_the_contryside
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = problem_of_Down_to_countrysides_movement }
		x = 36
		y = 4
		completion_reward = {
			custom_effect_tooltip = continue_the_policy_of_down_the_contryside_tt
			hidden_effect = {
				if = { limit = { 616 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					616 = { set_temp_variable = { development_progress_change = 5 } cwic_add_development_progress = yes }
				}
				if = { limit = { 715 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					715 = { set_temp_variable = { development_progress_change = 5 } cwic_add_development_progress = yes }
				}
			}
			add_stability = -0.02
			add_popularity = { ideology = maoism popularity = 0.01 }
		}
	}
	focus = {
		id = food_conservation_campaign
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = interior_affairs }
		x = 37
		y = 1
		completion_reward = {
			custom_effect_tooltip = food_conservation_campaign_tt
			hidden_effect = {
				step_towards_planned = yes
			}
			add_stability = 0.01
		}
	}
	focus = {
		id = implementing_the_may_seventh_instruction
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = food_conservation_campaign }
		x = 37
		y = 2
		completion_reward = {
			custom_effect_tooltip = implementing_the_may_seventh_instruction_tt
			hidden_effect = {
				decrease_education_rate = yes
			}
			add_popularity = { ideology = maoism popularity = 0.02 }
		}
	}
	focus = {
		id = support_Sihanouk
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_the_Top_Indochina_people }
		mutually_exclusive = { focus = Abandoned_Sihanouk }
		x = 37
		y = 8
		completion_reward = {
			indochina_struggle_add_communist_diplomatic_points = yes
			if = {
				limit = { country_exists = CAM }
				CAM = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
			set_country_flag = PRC_70s_backs_sihanouk
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = Support_Khmer_Rouge
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_vietnams_struggle_against_US }
		prerequisite = { focus = Abandoned_Sihanouk focus = support_Sihanouk }
		x = 37
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = CAM CAM = { OR = { has_government = maoism has_government = communism } } }
				if = {
					limit = { country_exists = CAM NOT = { has_war_with = CAM } }
					send_equipment = { equipment = infantry_equipment amount = 500 target = CAM }
				}
			}
			else = {
				if = {
					limit = { country_exists = CAM }
					CAM = {
						add_popularity = { ideology = maoism popularity = 0.05 }
					}
				}
			}
		}
	}
	focus = {
		id = prevention_of_marine_water_pollution
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = implementing_the_may_seventh_instruction }
		x = 38
		y = 3
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = water }
		}
	}
	focus = {
		id = enhaced_marine_geological
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = prevention_of_marine_water_pollution }
		x = 38
		y = 4
		completion_reward = {
			if = {
				limit = { 609 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 2 state = 609 }
			}
		}
	}
	focus = {
		id = Improve_relations_with_Thailand_democortic_goverment
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = foucusing_on_diplomacy }
		x = 41
		y = 6
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = SIA }
				add_opinion_modifier = { target = SIA modifier = small_increase }
			}
		}
		available = {
			country_exists = SIA
		}
		bypass = {
			NOT = { country_exists = SIA }
		}
	}
	focus = {
		id = support_the_communist_party_of_thailand
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Improve_relations_with_Thailand_democortic_goverment }
		mutually_exclusive = { focus = indifferent_to_the_situation_in_thailand }
		x = 40
		y = 7
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = {
					add_popularity = { ideology = maoism popularity = 0.03 }
				}
			}
			if = {
				limit = { country_exists = SIA }
				SIA = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
		}
		available = {
			country_exists = SIA
		}
		bypass = {
			NOT = { country_exists = SIA }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = thailand_civilwar
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_the_communist_party_of_thailand }
		mutually_exclusive = { focus = the_faliure_of_the_policy_targeting_thailand }
		x = 40
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = {
					add_popularity = { ideology = maoism popularity = 0.03 }
				}
			}
			if = {
				limit = { country_exists = SIA }
				SIA = { add_stability = -0.03 }
			}
		}
		available = {
			country_exists = SIA
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = limited_reinforcements
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = thailand_civilwar }
		mutually_exclusive = { focus = a_base_for_southeast_asia_revolution }
		x = 39
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = { add_stability = -0.02 }
			}
			add_political_power = 25
		}
		available = {
			country_exists = SIA
		}
		ai_will_do = {
			base = 1
		}
	}
	focus = {
		id = lower_prices_for_consumer_electronics
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = construction_of_national_microwave_communication_network }
		x = 41
		y = 3
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = consumer_electronics }
			custom_effect_tooltip = lower_prices_for_consumer_electronics_tt
			hidden_effect = {
				set_temp_variable = { ci_elec = 1 }
				cwic_add_consumer_industry = yes
			}
		}
	}
	focus = {
		id = development_for_fax_technology
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = lower_prices_for_consumer_electronics }
		x = 41
		y = 4
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = coms_tech }
		}
	}
	focus = {
		id = a_base_for_southeast_asia_revolution
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = thailand_civilwar }
		mutually_exclusive = { focus = limited_reinforcements }
		x = 41
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = {
					add_popularity = { ideology = maoism popularity = 0.05 }
				}
			}
			if = {
				limit = { country_exists = SIA }
				SIA = { add_opinion_modifier = { target = ROOT modifier = large_decrease } }
			}
			set_country_flag = PRC_70s_thai_revolution_base
		}
		available = {
			country_exists = SIA
		}
		ai_will_do = {
			base = 1
		}
	}
	focus = {
		id = indifferent_to_the_situation_in_thailand
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Improve_relations_with_Thailand_democortic_goverment }
		mutually_exclusive = { focus = support_the_communist_party_of_thailand }
		x = 42
		y = 7
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }
			}
			if = {
				limit = { country_exists = SIA }
				add_opinion_modifier = { target = SIA modifier = small_increase }
			}
		}
		bypass = {
			NOT = { country_exists = SIA }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = the_faliure_of_the_policy_targeting_thailand
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_the_communist_party_of_thailand }
		mutually_exclusive = { focus = thailand_civilwar }
		x = 42
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = SIA }
				SIA = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = SIA }
				SIA = {
					add_popularity = { ideology = maoism popularity = -0.02 }
				}
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = PRC_70s_Army
		icon = GFX_goal_generic_axis_build_infantry
		cost = 3
		prerequisite = { focus = war_preparations }
		completion_reward = {
			army_experience = 15
		}
		x = 45
		y = 12
	}
	focus = {
		id = Off_road_vehicle_development
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Army }
		x = 42
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = infantry_vehicles_truck }
		}
	}
	focus = {
		id = Improve_the_Type_six_three_automatic_rifle
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Off_road_vehicle_development }
		mutually_exclusive = { focus = reuse_of_Type_five_six_semi_automantic_rifles }
		x = 41
		y = 14
		completion_reward = {
			add_tech_bonus = { bonus = 0.2 uses = 1 category = infantry_weapons }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = the_fourth_five_year_plan
		icon = GFX_PRC_focus_icon_6
		cost = 5
		prerequisite = { focus = ninteen_sixteen_national_economic_plan }
		x = 46
		y = 1
		completion_reward = {
			custom_effect_tooltip = the_fourth_five_year_plan_tt
			hidden_effect = {
				if = {
					limit = { check_variable = { development_level_value < 4 } }
					set_temp_variable = { policy_level_target_temp = development_level_value }
					add_to_temp_variable = { policy_level_target_temp = 1 }
					cwic_set_development_policy = yes
				}
				step_towards_planned = yes
			}
		}
	}
	focus = {
		id = expansion_of_shipyards_in_coastal_areas
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = the_fourth_five_year_plan }
		x = 43
		y = 2
		completion_reward = {
			if = {
				limit = { 613 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				613 = { add_building_construction = { type = dockyard level = 1 instant_build = yes } }
			}
			if = {
				limit = { 716 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				716 = { add_building_construction = { type = dockyard level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = construction_of_dalian_xingang_port
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = expansion_of_shipyards_in_coastal_areas }
		x = 43
		y = 3
		completion_reward = {
			if = {
				limit = { 610 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				610 = { add_building_construction = { type = dockyard level = 1 instant_build = yes } }
			}
			if = {
				limit = { 610 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				610 = { add_extra_state_shared_building_slots = 1 }
			}
		}
		available = {
			610 = { is_owned_by = ROOT }
		}
		bypass = {
			NOT = { 610 = { is_owned_by = ROOT } }
		}
	}
	focus = {
		id = investment_in_electronic_industury_construction
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_fourth_five_year_plan }
		x = 45
		y = 2
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = electronics }
		}
	}
	focus = {
		id = development_of_CNC_machine_tools
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = investment_in_electronic_industury_construction }
		prerequisite = { focus = construction_of_national_microwave_communication_network }
		x = 45
		y = 3
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = industry }
		}
	}
	focus = {
		id = development_of_large_scale_general_purpose_integrated_electronic_computer
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = development_of_CNC_machine_tools }
		x = 43
		y = 4
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = hardware_tech }
		}
	}
	focus = {
		id = development_of_high_energy_accelerator
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = development_of_CNC_machine_tools }
		x = 45
		y = 4
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = nuclear_fission }
		}
	}
	focus = {
		id = five_nine_one_Cannon
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Army }
		x = 45
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = artillery_medium }
		}
	}
	focus = {
		id = PLZ_seven_zero
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = five_nine_one_Cannon }
		x = 45
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = support_artillery }
		}
	}
	focus = {
		id = build_hydropower_plants_in_rual_areas
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = the_fourth_five_year_plan }
		x = 48
		y = 2
		completion_reward = {
			if = {
				limit = { 603 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				603 = { add_building_construction = { type = renewable_powerplant level = 1 instant_build = yes } }
			}
			if = {
				limit = { 325 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				325 = { add_building_construction = { type = renewable_powerplant level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = started_gezhoubadam_construction_project
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = build_hydropower_plants_in_rual_areas }
		x = 47
		y = 3
		completion_reward = {
			if = {
				limit = { 620 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				620 = { add_building_construction = { type = water_infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 620 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				620 = { add_building_construction = { type = renewable_powerplant level = 2 instant_build = yes } }
			}
		}
	}
	focus = {
		id = construction_of_sanmenxia_dam
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = started_gezhoubadam_construction_project }
		x = 47
		y = 4
		completion_reward = {
			if = {
				limit = { 607 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				607 = { add_building_construction = { type = water_infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 607 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				607 = { add_building_construction = { type = renewable_powerplant level = 2 instant_build = yes } }
			}
		}
	}
	focus = {
		id = construction_of_hydraulic_hubs
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = expansion_of_water_conservancy_construction_in_rural_areas }
		x = 49
		y = 4
		completion_reward = {
			if = {
				limit = { 597 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				597 = { add_building_construction = { type = water_infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 607 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				607 = { terraforming_or_something_idk = yes }
			}
		}
	}
	focus = {
		id = building_more_generating_units_across_the_country
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = construction_of_hydraulic_hubs }
		prerequisite = { focus = construction_of_sanmenxia_dam }
		x = 48
		y = 5
		completion_reward = {
			if = {
				limit = { 614 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				614 = { add_building_construction = { type = fossil_fuel_powerplant level = 1 instant_build = yes } }
			}
			if = {
				limit = { 716 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				716 = { add_building_construction = { type = fossil_fuel_powerplant level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = Relations_with_soth_asian_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = foucusing_on_diplomacy }
		x = 48
		y = 6
		completion_reward = {
			if = {
				limit = { country_exists = PAK }
				PAK = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			set_country_flag = PRC_70s_south_asia_policy
		}
	}
	focus = {
		id = the_third_indo_pakistani_war
		icon = GFX_goal_generic_major_war
		cost = 3
		prerequisite = { focus = Relations_with_soth_asian_countries }
		x = 48
		y = 7
		completion_reward = {
			add_war_support = 0.02
			set_country_flag = PRC_70s_indo_pak_war_reviewed
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_indo_pak_war_tt
				OR = {
					date > 1971.12.3
					AND = {
						country_exists = PAK
						country_exists = RAJ
						PAK = { has_war_with = RAJ }
					}
				}
			}
		}
	}
	focus = {
		id = Acting_in_tandem_with_pakistan
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_third_indo_pakistani_war }
		mutually_exclusive = { focus = Stay_out_of_war focus = Demand_LaDakh }
		x = 46
		y = 8
		completion_reward = {
			custom_effect_tooltip = Acting_in_tandem_with_pakistan_tt
			PAK = { country_event = { id = prc.236 } }
		}
		available = {
			country_exists = PAK
		}
		ai_will_do = {
			base = 3
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = Demand_LaDakh
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_third_indo_pakistani_war }
		mutually_exclusive = { focus = Stay_out_of_war focus = Acting_in_tandem_with_pakistan }
		x = 48
		y = 8
		completion_reward = {
			add_state_claim = 1335
			if = {
				limit = { country_exists = RAJ }
				RAJ = { add_opinion_modifier = { target = ROOT modifier = large_decrease } }
			}
			if = {
				limit = { country_exists = PAK }
				PAK = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
		available = {
			country_exists = RAJ
			1335 = { is_owned_by = RAJ }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = Closer_to_Bhuttos_regime
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Demand_LaDakh focus = Acting_in_tandem_with_pakistan focus = Stay_out_of_war }
		x = 48
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = PAK }
				PAK = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }
			}
			if = {
				limit = { country_exists = PAK }
				add_opinion_modifier = { target = PAK modifier = medium_increase }
			}
			set_country_flag = PRC_70s_close_to_bhutto
		}
		available = {
			country_exists = PAK
		}
	}
	focus = {
		id = PRC_70s_Navy
		icon = GFX_goal_generic_build_navy
		cost = 3
		prerequisite = { focus = war_preparations }
		completion_reward = {
			navy_experience = 15
		}
		x = 50
		y = 12
	}
	focus = {
		id = JL_one
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Navy }
		x = 48
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = slbm }
		}
	}
	focus = {
		id = Stay_out_of_war
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_third_indo_pakistani_war }
		mutually_exclusive = { focus = Acting_in_tandem_with_pakistan focus = Demand_LaDakh }
		x = 51
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = RAJ }
				RAJ = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			add_stability = 0.01
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = support_communist_party_of_India_Marxist_leninist
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Stay_out_of_war }
		mutually_exclusive = { focus = support_communist_party_of_india_marxist }
		x = 50
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = RAJ }
				RAJ = {
					add_popularity = { ideology = maoism popularity = 0.02 }
				}
			}
			if = {
				limit = { country_exists = RAJ }
				RAJ = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
		}
		available = {
			country_exists = RAJ
		}
		bypass = {
			NOT = { country_exists = RAJ }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = support_communist_party_of_india_marxist
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Stay_out_of_war }
		mutually_exclusive = { focus = support_communist_party_of_India_Marxist_leninist }
		x = 52
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = RAJ }
				RAJ = {
					add_popularity = { ideology = communism popularity = 0.02 }
				}
			}
		}
		available = {
			country_exists = RAJ
		}
		bypass = {
			NOT = { country_exists = RAJ }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = Send_advisors_to_guide_the_south_asian_communist_parties
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_communist_party_of_India_Marxist_leninist focus = support_communist_party_of_india_marxist }
		mutually_exclusive = { focus = maintaining_non_interference_policy_in_south_asian }
		x = 50
		y = 10
		completion_reward = {
			if = {
				limit = { country_exists = RAJ }
				RAJ = {
					add_popularity = { ideology = maoism popularity = 0.03 }
				}
			}
			if = {
				limit = { country_exists = NEP }
				NEP = {
					add_popularity = { ideology = maoism popularity = 0.02 }
				}
			}
			if = {
				limit = { country_exists = RAJ }
				RAJ = { add_opinion_modifier = { target = ROOT modifier = medium_decrease } }
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = the_experience_of_the_paracel_island_battle
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Navy }
		x = 50
		y = 13
		completion_reward = {
			navy_experience = 10
			if = {
				limit = {
					country_exists = VIE
					NOT = { has_war_with = VIE }
					997 = { is_owned_by = VIE }
				}
				create_wargoal = { type = take_state_focus target = VIE generator = { 997 } }
			}
		}
		available = {
			date > 1974.1.1
		}
	}
	focus = {
		id = yanshan_oil_renfinery
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_fourth_five_year_plan }
		x = 51
		y = 2
		completion_reward = {
			if = {
				limit = { 608 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				608 = { add_building_construction = { type = fossil_fuel_powerplant level = 1 instant_build = yes } }
			}
			if = {
				limit = { 608 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				add_resource = { type = oil amount = 2 state = 608 }
			}
		}
	}
	focus = {
		id = daqing_qinhuangdao_oil_pipeline
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = yanshan_oil_renfinery }
		x = 51
		y = 3
		completion_reward = {
			if = {
				limit = { 1556 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				1556 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 1570 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				1570 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 716 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				716 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 714 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				714 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 328 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				328 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = construction_of_geothermal_power_plants
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = started_gezhoubadam_construction_project }
		x = 51
		y = 4
		completion_reward = {
			random_owned_controlled_state = {
				limit = {
					is_core_of = ROOT
					free_building_slots = { building = renewable_powerplant size > 0 include_locked = no }
				}
				add_building_construction = { type = renewable_powerplant level = 1 instant_build = yes }
			}
		}
	}
	focus = {
		id = CZ_first
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Navy }
		x = 52
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = submarine_hull_attack }
		}
	}
	focus = {
		id = begin_to_research_zero_nine_two_xia_class
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = CZ_first }
		mutually_exclusive = { focus = type_zero_five_five_Large_Artillery_Missile_Destroyer }
		x = 51
		y = 14
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = sub_hull_large_single }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = recognition_of_Bangledesh_as_an_independent_state
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_communist_party_of_india_marxist focus = support_communist_party_of_India_Marxist_leninist }
		x = 52
		y = 10
		completion_reward = {
			if = {
				limit = { BAN = { NOT = { has_idea = un_member } } }
				custom_effect_tooltip = recognition_of_Bangledesh_as_an_independent_state_tt
				hidden_effect = {
					set_temp_variable = { un_q_target = BAN.id }
					set_temp_variable = { un_q_action = 17 }
					set_temp_variable = { un_q_state = 0 }
					set_temp_variable = { un_q_id = 0 }
					UN_QUEUE_SCRIPTED_RESOLUTION = yes
				}
			}
			if = {
				limit = { country_exists = BAN }
				BAN = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = PAK }
				PAK = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
		}
		available = {
			country_exists = BAN
			date > 1974.2.22
		}
		bypass = {
			NOT = { country_exists = BAN }
		}
	}
	focus = {
		id = import_act_of_ninteen_seventy_three
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = imported_chemical_fiber_and_fertilizer_equipment }
		x = 57
		y = 1
		completion_reward = {
			add_timed_idea = { idea = PRC_70s_four_three_plan days = 720 }
		}
	}
	focus = {
		id = new_fertilizer_plant
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_fourth_five_year_plan }
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 53
		y = 2
		completion_reward = {
			custom_effect_tooltip = new_fertilizer_plant_tt
			hidden_effect = {
				if = { limit = { 597 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					597 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
				if = { limit = { 606 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					606 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = relations_with_west_asian_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = foucusing_on_diplomacy }
		x = 55
		y = 6
		completion_reward = {
			if = {
				limit = { country_exists = PER }
				PER = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
	}
	focus = {
		id = improve_relations_with_the_republic_of_afghanistan
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = relations_with_west_asian_countries }
		x = 54
		y = 7
		completion_reward = {
			if = {
				limit = { country_exists = AFG }
				AFG = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
		available = {
			country_exists = AFG
		}
		bypass = {
			NOT = { country_exists = AFG }
		}
	}
	focus = {
		id = support_the_afghan_maoist
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = improve_relations_with_the_republic_of_afghanistan }
		mutually_exclusive = { focus = send_advisors_to_the_republic_of_afghanistan }
		available = {
			NOT = {
				AFG = {
					has_government = maoism
				}
			}
		}
		x = 53
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = AFG }
				AFG = {
					add_popularity = { ideology = maoism popularity = 0.05 }
				}
			}
			if = {
				limit = { country_exists = AFG }
				AFG = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
		}
		bypass = {
			NOT = { country_exists = AFG }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = purchase_of_military_helicopters
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 55
		y = 2
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = helicopter_utility }
		}
	}
	focus = {
		id = send_advisors_to_the_republic_of_afghanistan
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = improve_relations_with_the_republic_of_afghanistan }
		mutually_exclusive = { focus = support_the_afghan_maoist }
		available = {
			country_exists = AFG
			AFG = {
				NOT = {
					OR = { is_puppet_of = SOV has_war_with = SOV }
				}
			}
		}
		x = 55
		y = 8
		completion_reward = {
			custom_effect_tooltip = send_advisors_to_the_republic_of_afghanistan_tt
			AFG = { country_event = { id = prc.240 } }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 5
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = PRC_70s_Air_forced
		icon = GFX_goal_generic_build_airforce
		cost = 3
		prerequisite = { focus = war_preparations }
		x = 58
		y = 12
		completion_reward = {
			air_experience = 15
		}
	}
	focus = {
		id = stated_mass_productioon_of_H_six
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Air_forced }
		x = 56
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.2 uses = 1 category = bomber_strategic }
			custom_effect_tooltip = stated_mass_productioon_of_H_six_tt
			hidden_effect = {
				increase_air_policy = yes
			}
		}
	}
	focus = {
		id = advancing_the_development_of_J_eight
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = stated_mass_productioon_of_H_six }
		mutually_exclusive = { focus = simultaneous_develop_J_nine_and_J_eight }
		x = 55
		y = 14
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = fighter_interceptor }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = expansion_of_ocean_going_fleet
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 57
		y = 2
		completion_reward = {
			custom_effect_tooltip = expansion_of_ocean_going_fleet_tt
			hidden_effect = {
				increase_navy_policy = yes
			}
		}
	}
	focus = {
		id = improve_relations_with_west_asian_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = relations_with_west_asian_countries }
		x = 57
		y = 7
		completion_reward = {
			if = {
				limit = { country_exists = SYR }
				add_opinion_modifier = { target = SYR modifier = PRC_foreign_affairs_opinion }
				SYR = { add_opinion_modifier = { target = ROOT modifier = PRC_foreign_affairs_opinion } }
			}
			if = {
				limit = { country_exists = IRQ }
				add_opinion_modifier = { target = IRQ modifier = PRC_foreign_affairs_opinion }
				IRQ = { add_opinion_modifier = { target = ROOT modifier = PRC_foreign_affairs_opinion } }
			}
			if = {
				limit = { country_exists = PER }
				add_opinion_modifier = { target = PER modifier = PRC_foreign_affairs_opinion }
				PER = { add_opinion_modifier = { target = ROOT modifier = PRC_foreign_affairs_opinion } }
			}
			if = {
				limit = { country_exists = EGY }
				add_opinion_modifier = { target = EGY modifier = PRC_foreign_affairs_opinion }
				EGY = { add_opinion_modifier = { target = ROOT modifier = PRC_foreign_affairs_opinion } }
			}
			if = {
				limit = { country_exists = SAU }
				add_opinion_modifier = { target = SAU modifier = PRC_foreign_affairs_opinion }
				SAU = { add_opinion_modifier = { target = ROOT modifier = PRC_foreign_affairs_opinion } }
			}
		}
	}
	focus = {
		id = simultaneous_develop_J_nine_and_J_eight
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = stated_mass_productioon_of_H_six }
		mutually_exclusive = { focus = advancing_the_development_of_J_eight }
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = fighter_interceptor }
			add_tech_bonus = { bonus = 0.15 uses = 1 category = fighter_interceptor_highmach }
			custom_effect_tooltip = simultaneous_develop_J_nine_and_J_eight_tt
			hidden_effect = {
				increase_air_policy = yes
			}
		}
		x = 57
		y = 14
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = use_funds_elsewhere
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = advancing_the_development_of_J_eight focus = simultaneous_develop_J_nine_and_J_eight }
		mutually_exclusive = { focus = continued_Mission_two }
		x = 57
		y = 15
		completion_reward = {
			custom_effect_tooltip = use_funds_elsewhere_tt
			hidden_effect = {
				decrease_air_policy = yes
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = purchase_of_airners
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 59
		y = 2
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = air_logistics }
		}
	}
	focus = {
		id = relations_with_african_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = foucusing_on_diplomacy }
		x = 60
		y = 6
		completion_reward = {
			if = {
				limit = { country_exists = TZN }
				TZN = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = ZAM }
				ZAM = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
	}
	focus = {
		id = improve_relations_with_frican_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = relations_with_african_countries }
		x = 60
		y = 7
		completion_reward = {
			custom_effect_tooltip = improve_relations_with_frican_countries_tt
			TZN = { country_event = { id = prc.238 } }
		}
		available = {
			country_exists = TZN
			NOT = { has_war_with = TZN }
		}
		bypass = {
			NOT = { country_exists = TZN }
		}
	}
	focus = {
		id = the_culmination_of_diomatic_relations_with_african_countries
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = improve_relations_with_frican_countries }
		x = 58
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = COG }
				COG = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = MLI }
				MLI = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = EGY }
				EGY = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
	}
	focus = {
		id = boosting_trade_with_africa
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = the_culmination_of_diomatic_relations_with_african_countries }
		x = 59
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = TZN NOT = { has_war_with = TZN } }
				TZN = { cwic_cg_grant_aid_shipment = yes }
			}
			if = {
				limit = { country_exists = ZAM NOT = { has_war_with = ZAM } }
				ZAM = { cwic_cg_grant_aid_shipment = yes }
			}
		}
	}
	focus = {
		id = ipoet_chemical_equipment
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 61
		y = 2
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = chemistry }
		}
	}
	focus = {
		id = support_our_african_brothers
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = improve_relations_with_frican_countries }
		x = 62
		y = 8
		completion_reward = {
			if = {
				limit = { country_exists = TZN NOT = { has_war_with = TZN } }
				send_equipment = { equipment = infantry_equipment amount = 500 target = TZN }
			}
		}
	}
	focus = {
		id = support_african_countries_to_cut_diplomatic_relation_with_Taiwan
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_our_african_brothers }
		x = 61
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = CHI }
				CHI = { add_political_power = -25 }
			}
			set_country_flag = PRC_70s_africa_one_china
		}
	}
	focus = {
		id = The_Three_World_theory
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = support_african_countries_to_cut_diplomatic_relation_with_Taiwan }
		prerequisite = { focus = boosting_trade_with_africa }
		x = 60
		y = 10
		completion_reward = {
			add_timed_idea = { idea = PRC_70s_three_worlds days = 720 }
		}
	}
	focus = {
		id = Medium_sized_transport_aircraft_RD
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Air_forced }
		x = 60
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = air_logistics }
		}
	}
	focus = {
		id = give_up_the_inusion_of_developing_large_transport_aircraft
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Medium_sized_transport_aircraft_RD }
		mutually_exclusive = { focus = putting_funds_into_large_transport_aircraft }
		x = 61
		y = 14
		completion_reward = {
			custom_effect_tooltip = give_up_the_inusion_of_developing_large_transport_aircraft_tt
			hidden_effect = {
				decrease_air_policy = yes
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = import_advance_industrial
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 63
		y = 2
		completion_reward = {
			custom_effect_tooltip = import_advance_industrial_tt
			hidden_effect = {
				if = { limit = { 613 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					613 = { set_temp_variable = { development_progress_change = 15 } cwic_add_development_progress = yes }
				}
				if = { limit = { 716 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					716 = { set_temp_variable = { development_progress_change = 15 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = Beyond_the_ionosphere
		icon = GFX_focus_rocketry
		cost = 3
		prerequisite = { focus = war_preparations }
		x = 66
		y = 12
		completion_reward = {
			custom_effect_tooltip = Beyond_the_ionosphere_tt
			hidden_effect = {
				increase_space_policy = yes
			}
			add_breakthrough_points = { specialization = specialization_space value = 1 }
		}
	}
	focus = {
		id = continuation_of_project_six_four_zero
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = PRC_70s_Air_forced }
		prerequisite = { focus = Beyond_the_ionosphere }
		x = 63
		y = 13
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = rocketry_sam }
		}
	}
	focus = {
		id = DF_five
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = continuation_of_project_six_four_zero }
		x = 64
		y = 14
		completion_reward = {
			add_tech_bonus = { bonus = 0.2 uses = 1 category = missile_nuclear }
			custom_effect_tooltip = DF_five_tt
			hidden_effect = {
				increase_strategic_forces_policy = yes
			}
		}
	}
	focus = {
		id = putting_funds_into_large_transport_aircraft
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Medium_sized_transport_aircraft_RD }
		mutually_exclusive = { focus = give_up_the_inusion_of_developing_large_transport_aircraft }
		x = 59
		y = 14
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = air_logistics }
			custom_effect_tooltip = putting_funds_into_large_transport_aircraft_tt
			hidden_effect = {
				increase_air_policy = yes
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = Chinas_new_anti_missile_system
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = DF_five }
		prerequisite = { focus = continuation_of_project_six_four_zero }
		x = 63
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = heavy_sam }
		}
	}
	focus = {
		id = import_power_station_equipment
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = import_act_of_ninteen_seventy_three }
		x = 65
		y = 2
		completion_reward = {
			if = {
				limit = { 609 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				609 = { add_building_construction = { type = fossil_fuel_powerplant level = 1 instant_build = yes } }
			}
			if = {
				limit = { 716 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				716 = { add_building_construction = { type = fossil_fuel_powerplant level = 1 instant_build = yes } }
			}
		}
	}
	focus = {
		id = abolition_of_the_chairmanship
		icon = GFX_goal_generic_cavalry
		cost = 1
		prerequisite = { focus = second_plenary_session_of_ninth_central_committee }
		mutually_exclusive = { focus = Retention_of_the_chairmanship }
		bypass = {
			has_country_flag = linbiao_dead
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_event_completed_tt
				always = no
			}
		}
		x = 11
		y = 7
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			add_popularity = { ideology = neutrality popularity = -0.02 }
		}
		ai_will_do = {
			base = 1
		}
	}
	focus = {
		id = establishment_of_the_Central_Organizational_and_Propaganda_goup
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = abolition_of_the_chairmanship }
		x = 12
		y = 8
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			add_popularity = { ideology = neutrality popularity = -0.01 }
		}
		bypass = {
			has_country_flag = linbiao_dead
		}
	}
	focus = {
		id = The_criticize_of_Chen_and_focus_on_intra_party_discipline_campaign
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = abolition_of_the_chairmanship }
		bypass = {
			has_country_flag = linbiao_dead
		}
		x = 10
		y = 8
		completion_reward = {
			add_popularity = { ideology = neutrality popularity = -0.02 }
			add_popularity = { ideology = maoism popularity = 0.01 }
		}
	}
	focus = {
		id = Crackdown_on_members_of_linbiaos_bloc_within_the_PLA
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = The_criticize_of_Chen_and_focus_on_intra_party_discipline_campaign }
		prerequisite = { focus = establishment_of_the_Central_Organizational_and_Propaganda_goup }
		x = 11
		y = 9
		bypass = {
			has_country_flag = linbiao_dead
		}
		completion_reward = {
			add_popularity = { ideology = neutrality popularity = -0.03 }
			add_stability = -0.01
		}
	}
	focus = {
		id = northern_china_conference
		icon = GFX_goal_generic_cavalry
		cost = 5
		prerequisite = { focus = establishing_the_enius_theory focus = Crackdown_on_members_of_linbiaos_bloc_within_the_PLA }
		cancel_if_invalid = yes
		cancel = {
			has_country_flag = linbiao_dead
		}
		bypass = {
			has_country_flag = linbiao_dead
		}
		x = 14
		y = 10
		completion_reward = {
			add_popularity = { ideology = neutrality popularity = -0.02 }
			add_political_power = 25
		}
	}
	focus = {
		id = chairman_maos_trip_to_southern_china
		icon = GFX_PRC_focus_icon_5
		cost = 3
		prerequisite = { focus = northern_china_conference }
		x = 14
		y = 11
		bypass = {
			has_country_flag = linbiao_dead
		}
		completion_reward = {
			country_event = { id = prc.217 days = 3 }
		}
		available = {
			date > 1971.8.14
		}
	}
	focus = {
		id = strengthening_the_family_planning
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = northern_china_conference }
		x = 17
		y = 11
		completion_reward = {
			add_timed_idea = { idea = PRC_70s_later_longer_fewer days = 1095 }
		}
	}
	focus = {
		id = rectification_of_the_current_state_of_education
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = northern_china_conference }
		x = 11
		y = 11
		completion_reward = {
			custom_effect_tooltip = rectification_of_the_current_state_of_education_tt
			hidden_effect = {
				increase_education_rate = yes
			}
		}
	}
	focus = {
		id = linbiao_seizes_power
		icon = GFX_PRC_focus_icon_7
		cost = 1
		prerequisite = { focus = chairman_maos_trip_to_southern_china }
		mutually_exclusive = { focus = linbiao_incident }
		bypass = {
			has_country_flag = linbiao_dead
		}
		x = 16
		y = 12
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_event_completed_tt
				always = no
			}
		}
		completion_reward = {
			set_politics = { ruling_party = communism elections_allowed = no }
			add_country_leader_role = {
				character = PRC_Lin_Biao
				promote_leader = yes
				country_leader = {
					ideology = stalinism
					expire = "2022.1.23"
				}
			}
		}
		ai_will_do = {
			base = 0
		}
	}
	focus = {
		id = linbiao_incident
		icon = GFX_PRC_focus_icon_8
		cost = 1
		prerequisite = { focus = chairman_maos_trip_to_southern_china }
		mutually_exclusive = { focus = linbiao_seizes_power }
		bypass = {
			has_country_flag = linbiao_dead
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = PRC_70s_event_completed_tt
				always = no
			}
		}
		x = 12
		y = 12
		completion_reward = {
			add_stability = -0.03
			add_timed_idea = { idea = linbiaos_plot days = 180 }
		}
		ai_will_do = {
			base = 1
		}
	}
	focus = {
		id = the_criticize_of_lin_and_focus_on_intraparty_discipine_campaign
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = linbiao_incident }
		x = 14
		y = 13
		completion_reward = {
			remove_ideas = linbiaos_plot
			add_popularity = { ideology = neutrality popularity = -0.02 }
		}
	}
	focus = {
		id = zhou_en_lai_preside_over_the_daily_work
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = linbiao_incident }
		x = 12
		y = 13
		completion_reward = {
			add_stability = 0.03
		}
	}
	focus = {
		id = criticize_the_intrapartys_far_left_ideology
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = set_up_working_conference_of_the_CMC }
		x = 11
		y = 14
		completion_reward = {
			add_popularity = { ideology = maoism popularity = -0.02 }
			add_popularity = { ideology = socialist popularity = 0.01 }
		}
	}
	focus = {
		id = set_up_working_conference_of_the_CMC
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = linbiao_incident }
		x = 10
		y = 13
		completion_reward = {
			add_command_power = 20
			add_popularity = { ideology = neutrality popularity = -0.01 }
		}
	}
	focus = {
		id = developing_multiple_busness_model
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = zhou_en_lai_preside_over_the_daily_work }
		prerequisite = { focus = the_criticize_of_lin_and_focus_on_intraparty_discipine_campaign }
		x = 13
		y = 14
		completion_reward = {
			custom_effect_tooltip = developing_multiple_busness_model_tt
			hidden_effect = {
				step_towards_market = yes
			}
		}
	}
	focus = {
		id = withraw_decision_on_concentraiting_on_the_tasks_of_supporting_the_peasants_military_control_and_military_training
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = developing_multiple_busness_model }
		x = 13
		y = 15
		completion_reward = {
			add_stability = 0.02
			add_popularity = { ideology = neutrality popularity = -0.02 }
		}
	}
	focus = {
		id = Promote_Deng_xiaoping_as_a_senior_advisor
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = criticize_the_intrapartys_far_left_ideology }
		x = 11
		y = 15
		completion_reward = {
			add_timed_idea = { idea = advisor_deng_xiaoping days = 1095 }
			add_popularity = { ideology = socialist popularity = 0.03 }
			add_popularity = { ideology = maoism popularity = -0.02 }
		}
	}
	focus = {
		id = a_great_new_victory
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = withraw_decision_on_concentraiting_on_the_tasks_of_supporting_the_peasants_military_control_and_military_training }
		prerequisite = { focus = Promote_Deng_xiaoping_as_a_senior_advisor }
		x = 12
		y = 16
		completion_reward = {
			add_stability = 0.03
		}
	}
	focus = {
		id = taiwan_problems
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Nixons_shock }
		x = 33
		y = 12
		completion_reward = {
			if = {
				limit = { country_exists = CHI country_exists = USA }
				CHI = { add_opinion_modifier = { target = USA modifier = small_decrease } }
			}
			add_war_support = 0.02
		}
	}
	focus = {
		id = sale_arms_to_DPRK
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = continued_aid_to_DPRK }
		x = 28
		y = 14
		completion_reward = {
			if = {
				limit = { country_exists = KPA NOT = { has_war_with = KPA } }
				send_equipment = { equipment = infantry_equipment amount = 1000 target = KPA }
			}
			if = {
				limit = { country_exists = KPA NOT = { has_war_with = KPA } }
				send_equipment = { equipment = artillery_equipment amount = 100 target = KPA }
			}
		}
	}
	focus = {
		id = promote_trade_with_Korean_Peninsula
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Use_ROK_instead_of_South_Korea focus = sale_arms_to_DPRK }
		x = 29
		y = 15
		completion_reward = {
			custom_effect_tooltip = promote_trade_with_Korean_Peninsula_tt
			hidden_effect = {
				if = { limit = { 716 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					716 = { set_temp_variable = { development_progress_change = 10 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = assistance_for_Vietnam
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_vietnams_struggle_against_US }
		x = 33
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = VIN NOT = { has_war_with = VIN } }
				send_equipment = { equipment = infantry_equipment amount = 1000 target = VIN }
			}
			if = {
				limit = { country_exists = VIN NOT = { has_war_with = VIN } }
				VIN = { cwic_cg_grant_aid_shipment = yes }
			}
		}
		available = {
			country_exists = VIN
		}
		bypass = {
			NOT = { country_exists = VIN }
		}
	}
	focus = {
		id = support_the_communist_Party_of_Nepal
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Acting_in_tandem_with_pakistan }
		x = 46
		y = 9
		completion_reward = {
			if = {
				limit = { country_exists = NEP }
				NEP = {
					add_popularity = { ideology = maoism popularity = 0.03 }
				}
			}
			if = {
				limit = { country_exists = NEP }
				NEP = { add_opinion_modifier = { target = ROOT modifier = small_decrease } }
			}
		}
		available = {
			country_exists = NEP
		}
	}
	focus = {
		id = maintaining_non_interference_policy_in_south_asian
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = support_communist_party_of_India_Marxist_leninist focus = support_communist_party_of_india_marxist }
		mutually_exclusive = { focus = Send_advisors_to_guide_the_south_asian_communist_parties }
		x = 46
		y = 10
		completion_reward = {
			if = {
				limit = { country_exists = RAJ }
				RAJ = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			if = {
				limit = { country_exists = NEP }
				NEP = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = type_zero_five_five_Large_Artillery_Missile_Destroyer
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = CZ_first }
		mutually_exclusive = { focus = begin_to_research_zero_nine_two_xia_class }
		x = 53
		y = 14
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = screen_hull_heavy }
			add_tech_bonus = { bonus = 0.1 uses = 1 category = naval_ashm }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = jl_two
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = type_zero_five_five_Large_Artillery_Missile_Destroyer focus = begin_to_research_zero_nine_two_xia_class }
		prerequisite = { focus = JL_one }
		mutually_exclusive = { focus = anti_submarine_nuclear_tor_pedoes }
		x = 48
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.2 uses = 1 category = slbm }
			custom_effect_tooltip = jl_two_tt
			hidden_effect = {
				increase_strategic_forces_policy = yes
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = anti_submarine_nuclear_tor_pedoes
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = type_zero_five_five_Large_Artillery_Missile_Destroyer focus = begin_to_research_zero_nine_two_xia_class }
		mutually_exclusive = { focus = jl_two }
		x = 53
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.2 uses = 1 category = torpedo }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = reuse_of_Type_five_six_semi_automantic_rifles
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Off_road_vehicle_development }
		mutually_exclusive = { focus = Improve_the_Type_six_three_automatic_rifle }
		x = 43
		y = 14
		completion_reward = {
			custom_effect_tooltip = reuse_of_Type_five_six_semi_automantic_rifles_tt
			hidden_effect = {
				decrease_military_policy = yes
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = development_of_light_tank
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Improve_the_Type_six_three_automatic_rifle focus = reuse_of_Type_five_six_semi_automantic_rifles }
		x = 41
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = armor_light }
		}
	}
	focus = {
		id = type_six_nine_Main_Battle_Tank
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Improve_the_Type_six_three_automatic_rifle focus = reuse_of_Type_five_six_semi_automantic_rifles }
		x = 43
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = armor_medium }
		}
	}
	focus = {
		id = tank_research_Missions_in_the_seventies
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = type_six_nine_Main_Battle_Tank }
		prerequisite = { focus = development_of_light_tank }
		x = 42
		y = 16
		completion_reward = {
			add_tech_bonus = { bonus = 0.1 uses = 2 category = armor }
		}
	}
	focus = {
		id = continued_Mission_two
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = simultaneous_develop_J_nine_and_J_eight focus = advancing_the_development_of_J_eight }
		mutually_exclusive = { focus = use_funds_elsewhere }
		x = 55
		y = 15
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = air_equipment }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = new_AA_missile_experiment
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = continued_Mission_two focus = use_funds_elsewhere }
		x = 56
		y = 16
		completion_reward = {
			add_tech_bonus = { bonus = 0.15 uses = 1 category = sam_short_range }
		}
	}
	focus = {
		id = dFH_one
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = Beyond_the_ionosphere }
		x = 67
		y = 13
		completion_reward = {
			add_breakthrough_points = { specialization = specialization_space value = 1 }
		}
	}
	focus = {
		id = shijian_one
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = dFH_one }
		x = 67
		y = 14
		completion_reward = {
			add_breakthrough_points = { specialization = specialization_space value = 1 }
		}
	}
	focus = {
		id = fSW_one
		icon = GFX_goal_generic_cavalry
		cost = 3
		prerequisite = { focus = shijian_one }
		x = 67
		y = 15
		completion_reward = {
			add_breakthrough_points = { specialization = specialization_space value = 1 }
			custom_effect_tooltip = fSW_one_tt
			hidden_effect = {
				increase_space_policy = yes
			}
		}
	}
	focus = {
		id = prc_70s_10th_national_congress_of_cpc
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			set_country_flag = PRC_70s_tenth_congress_held
		}
		icon = GFX_PRC_focus_icon_2
		search_filters = {
			IC_FILTER
		}
		cost = 5
		available = {
			custom_trigger_tooltip = {
				tooltip = prc_70s_10th_national_congress_of_cpc_a_tt
				has_completed_focus = a_great_new_victory
			}
			date > 1973.8.1
		}
		x = 0
		y = 0
	}

	focus = {
		id = prc_70s_rehabilitate_HeLong
		icon = GFX_Rehabilitate_Bureaucrats
		#icon =
		x = -2
		y = 1
		prerequisite = { focus = prc_70s_10th_national_congress_of_cpc }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = maoism popularity = -0.02 }
			add_popularity = { ideology = communism popularity = 0.01 }
		}
	}

	focus = {
		id = prc_70s_promote_new_faces_to_central_committee
		icon = GFX_PRC_second_plenary_session_of_ninth_central_committee
		#icon =
		x = 0
		y = 1
		prerequisite = { focus = prc_70s_10th_national_congress_of_cpc }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            
		}
		completion_reward = {
			add_political_power = 50
			add_popularity = { ideology = maoism popularity = 0.01 }
		}
	}

	focus = {
		id = prc_70s_promote_veteran_cadres_to_central_committee
		icon = GFX_PRC_second_plenary_session_of_ninth_central_committee
		#icon =
		x = 2
		y = 1
		prerequisite = { focus = prc_70s_10th_national_congress_of_cpc }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            
		}
		completion_reward = {
			add_popularity = { ideology = socialist popularity = 0.02 }
		}
	}

	focus = {
		id = prc_70s_against_sectarianism_within_party
		icon = GFX_generic_focus_politics_parliament_handshake
		#icon =
		x = 0
		y = 2
		prerequisite = { focus = prc_70s_promote_veteran_cadres_to_central_committee }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            
		}
		completion_reward = {
			add_stability = 0.03
			add_popularity = { ideology = maoism popularity = 0.01 }
		}
	}

	focus = {
		id = prc_70s_block_the_conspiracy_of_GOF
		icon = GFX_PRC_block_gof
		#icon =
		x = 0
		y = 3
		prerequisite = { focus = prc_70s_against_sectarianism_within_party }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            
		}
		completion_reward = {
			add_popularity = { ideology = socialist popularity = 0.03 }
			add_popularity = { ideology = maoism popularity = -0.03 }
		}
	}

	focus = {
		id = prc_70s_keeping_PLA_members_out_of_politics
		icon = GFX_FocusPLASecondArtilleryCorps
		#icon =
		x = -2
		y = 4
		prerequisite = { focus = prc_70s_block_the_conspiracy_of_GOF }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            
		}
		completion_reward = {
			add_popularity = { ideology = neutrality popularity = -0.02 }
			add_stability = 0.02
		}
	}

	focus = {
		id = prc_70s_continue_four_modernizations
		icon = GFX_PRC_con_four_modernizations
		#icon =
		x = 0
		y = 4
		prerequisite = { focus = prc_70s_block_the_conspiracy_of_GOF }
		search_filters = {
			IC_FILTER
		}
		cost = 5
		available = {
            #
		}
		completion_reward = {
			custom_effect_tooltip = prc_70s_continue_four_modernizations_tt
			hidden_effect = {
				if = {
					limit = { check_variable = { development_level_value < 4 } }
					set_temp_variable = { policy_level_target_temp = development_level_value }
					add_to_temp_variable = { policy_level_target_temp = 1 }
					cwic_set_development_policy = yes
				}
				increase_education_rate = yes
			}
		}
	}

	focus = {
		id = prc_70s_focusing_on_intra-party_discipline
		icon = GFX_PRC_The_criticize_of_Chen_and_focus_on_intra_party_discipline_campaign
		#icon =
		x = 2
		y = 4
		prerequisite = { focus = prc_70s_block_the_conspiracy_of_GOF }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			custom_effect_tooltip = prc_70s_focusing_on_intra-party_discipline_tt
			hidden_effect = {
				set_temp_variable = { corruption_change_temp = -0.02 }
				cwic_change_corruption = yes
			}
		}
	}

	focus = {
		id = prc_70s_restructuring_the_national_railway_system
		icon = GFX_PRC_restructuring_the_railway
		#icon =
		x = 4
		y = 5
		prerequisite = { focus = prc_70s_continue_four_modernizations }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_timed_idea = { idea = PRC_third_line_construction_pol days = 365 }
			set_variable = { THIS.idea_len_@token:PRC_third_line_construction_pol = 365 }
			set_variable = { THIS.idea_date_@token:PRC_third_line_construction_pol = global.num_days }
		}
	}

	focus = {
		id = prc_70s_national_symposium_on_steel_industry
		icon = GFX_Rebuild_Steel_industry
		#icon =
		x = -4
		y = 5
		prerequisite = { focus = prc_70s_continue_four_modernizations }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			if = {
				limit = {
					716 = { is_owned_by = ROOT is_controlled_by = ROOT free_building_slots = { building = steel_factory size > 0 include_locked = no } }
				}
				716 = { add_building_construction = { type = steel_factory level = 1 instant_build = yes } }
			}
			if = {
				limit = {
					620 = { is_owned_by = ROOT is_controlled_by = ROOT free_building_slots = { building = steel_factory size > 0 include_locked = no } }
				}
				620 = { add_building_construction = { type = steel_factory level = 1 instant_build = yes } }
			}
		}
	}

	focus = {
		id = prc_70s_20-article_regulations_for_industry_rejected
		icon = GFX_generic_focus_production_factory_and_hardhat
		#icon =
		x = -2
		y = 5
		prerequisite = { focus = prc_70s_continue_four_modernizations }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		mutually_exclusive = { focus = prc_70s_20-article_regulations_for_industry_adopted }
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			add_popularity = { ideology = socialist popularity = -0.01 }
			add_political_power = 25
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}

	focus = {
		id = prc_70s_20-article_regulations_for_industry_adopted
		icon = GFX_generic_focus_production_factory_and_hardhat
		#icon =
		x = 2
		y = 5
		prerequisite = { focus = prc_70s_continue_four_modernizations }
		mutually_exclusive = { focus = prc_70s_20-article_regulations_for_industry_rejected }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = socialist popularity = 0.03 }
			add_popularity = { ideology = maoism popularity = -0.02 }
			add_timed_idea = { idea = sc_stimulate_economy days = 540 }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = prc_70s_rual_economic_mangement_reform_rejected
		icon = GFX_PRC_rual_economic_mangement_reform_rejected
		#icon =
		x = -2
		y = 6
		prerequisite = { focus = prc_70s_20-article_regulations_for_industry_adopted focus = prc_70s_20-article_regulations_for_industry_rejected }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		mutually_exclusive = { focus = prc_70s_rual_economic_mangement_reform_adopted }
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			add_popularity = { ideology = socialist popularity = -0.01 }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = prc_70s_rual_economic_mangement_reform_adopted
		icon = GFX_PRC_rual_economic_mangement_reform_adopted
		#icon =
		x = 2
		y = 6
		prerequisite = { focus = prc_70s_20-article_regulations_for_industry_adopted focus = prc_70s_20-article_regulations_for_industry_rejected }
		mutually_exclusive = { focus = prc_70s_rual_economic_mangement_reform_rejected }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = socialist popularity = 0.02 }
			add_popularity = { ideology = maoism popularity = -0.02 }
			custom_effect_tooltip = prc_70s_rual_economic_mangement_reform_adopted_tt
			hidden_effect = {
				step_towards_market = yes
			}
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = luzonggang_published
		icon = GFX_generic_focus_politics_newspaper
		#icon =
		x = -1
		y = 7
		prerequisite = { focus = prc_70s_rual_economic_mangement_reform_adopted focus = prc_70s_rual_economic_mangement_reform_rejected }
		mutually_exclusive = { focus = luzonggang_unpublished }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = socialist popularity = 0.03 }
			add_popularity = { ideology = maoism popularity = -0.03 }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = luzonggang_unpublished
		icon = GFX_generic_focus_politics_newspaper
		#icon =
		x = 1
		y = 7
		prerequisite = { focus = prc_70s_rual_economic_mangement_reform_adopted focus = prc_70s_rual_economic_mangement_reform_rejected }
		mutually_exclusive = { focus = luzonggang_published }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			add_popularity = { ideology = socialist popularity = -0.01 }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = criticize_deng_counterattack_the_right_deviationist_reversal_of_verdicts_trend
		icon = GFX_PRC_criticize_deng_counterattack_the_right_deviationist_reversal_of_verdicts_trend
		#icon =
		x = 0
		y = 8
		prerequisite = { focus = luzonggang_published focus = luzonggang_unpublished }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
			
			

		}
		completion_reward = {
			if = {
				limit = { has_idea = advisor_deng_xiaoping }
				remove_ideas = advisor_deng_xiaoping
			}
			add_popularity = { ideology = maoism popularity = 0.03 }
			add_popularity = { ideology = socialist popularity = -0.02 }
		}
	}
	focus = {
		id = withdrawal_of_manuscript_about_accusing_dengxiaoping
		icon = GFX_generic_focus_politics_banned_publication
		#icon =
		x = -2
		y = 9
		prerequisite = { focus = criticize_deng_counterattack_the_right_deviationist_reversal_of_verdicts_trend }
		search_filters = {
			IC_FILTER
		}
		mutually_exclusive = { focus = ignoring_wenhuibao_s_personal_attack }
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.02 }
			add_popularity = { ideology = socialist popularity = -0.01 }
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = ignoring_wenhuibao_s_personal_attack
		icon = GFX_PRC_ignoring_wenhuibao_s_personal_attack
		#icon =
		x = 2
		y = 9
		prerequisite = { focus = criticize_deng_counterattack_the_right_deviationist_reversal_of_verdicts_trend }
		mutually_exclusive = { focus = withdrawal_of_manuscript_about_accusing_dengxiaoping }
		search_filters = {
			IC_FILTER
		}
		cost = 4
		available = {
            #
		}
		completion_reward = {
			add_popularity = { ideology = maoism popularity = 0.01 }
			add_stability = -0.01
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = establishing_huaguofeng_s_leadership
		icon = GFX_PRC_establishing_huaguofeng_s_leadership
		#icon =
		x = 0
		y = 10
		prerequisite = { focus = criticize_deng_counterattack_the_right_deviationist_reversal_of_verdicts_trend }
		search_filters = {
			IC_FILTER
		}
		cost = 6
		available = {
			date > 1976.9.9
		}
		completion_reward = {
			add_popularity = { ideology = communism popularity = 0.05 }
			add_popularity = { ideology = maoism popularity = -0.03 }
			if = {
				limit = {
					NOT = { has_country_leader = { character = PRC_Mao_Zedong ruling_only = yes } }
					NOT = { has_country_leader = { character = PRC_Hua_Guofeng ruling_only = yes } }
				}
				add_country_leader_role = {
					character = PRC_Hua_Guofeng
					promote_leader = yes
					country_leader = {
						ideology = mao_zedong_thought
						expire = "2008.1.1.1"
						traits = { Wise_leader_Chairman_Hua }
					}
				}
			}
		}
	}
	focus = {
		id = tangshan_earthquake
		icon = GFX_PRC_reconstruction_of_tangshan
		cost = 1
		x = 0
		y = 14
		completion_reward = {
			add_stability = -0.02
			set_country_flag = PRC_70s_tangshan_response
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = tangshan_earthquake_a_tt
				has_country_flag = PRC_tangshan_earthquake
			}
		}
	}
	focus = {
		id = request_for_international_aid
		icon = GFX_Call_international_Volunteers
		cost = 1
		prerequisite = { focus = tangshan_earthquake }
		mutually_exclusive = { focus = send_relief_to_the_victims_ourselves }
		x = -2
		y = 15
		completion_reward = {
			cwic_cg_grant_aid_shipment = yes
			if = {
				limit = { country_exists = JAP }
				JAP = { add_opinion_modifier = { target = ROOT modifier = small_increase } }
			}
			add_stability = -0.02
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 0
				is_historical_focus_on = yes
			}
		}
	}
	focus = {
		id = send_relief_to_the_victims_ourselves
		icon = GFX_PRC_send_relief_to_the_victims_ourselves
		cost = 1
		prerequisite = { focus = tangshan_earthquake }
		mutually_exclusive = { focus = request_for_international_aid }
		x = 2
		y = 15
		completion_reward = {
			custom_effect_tooltip = send_relief_to_the_victims_ourselves_tt
			hidden_effect = {
				increase_welfare_rate = yes
			}
			add_stability = 0.02
		}
		ai_will_do = {
			base = 1
			modifier = {
				factor = 10
				is_historical_focus_on = yes
			}
		}
	}
    focus = {
		id = send_PLA_troops_for_earthquake_relief
		icon = GFX_PRC_send_PLA_troops_for_earthquake_relief
		cost = 1
		prerequisite = { focus = request_for_international_aid focus = send_relief_to_the_victims_ourselves }
		x = 0
		y = 16
		completion_reward = {
			army_experience = 5
			add_stability = 0.02
		}
	}
    focus = {
		id = reconstruction_of_tangshan
		icon = GFX_PRC_reconstruction_of_tangshan
		cost = 3
		prerequisite = { focus = send_PLA_troops_for_earthquake_relief }
		x = 0
		y = 17
		completion_reward = {
			custom_effect_tooltip = reconstruction_of_tangshan_tt
			hidden_effect = {
				if = { limit = { 1556 = { is_owned_by = ROOT is_controlled_by = ROOT } }
					1556 = { set_temp_variable = { development_progress_change = 20 } cwic_add_development_progress = yes }
				}
			}
		}
	}
	focus = {
		id = reconstruction_of_the_beijing_shanhaiguan_rairoad
		icon = GFX_PRC_reconstruction_of_the_beijing_shanhaiguan_rairoad
		cost = 3
		prerequisite = { focus = reconstruction_of_tangshan }
		x = 0
		y = 18
		completion_reward = {
			if = {
				limit = { 1556 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				1556 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
			if = {
				limit = { 608 = { is_owned_by = ROOT is_controlled_by = ROOT } }
				608 = { add_building_construction = { type = infrastructure level = 1 instant_build = yes } }
			}
		}
	}
}
