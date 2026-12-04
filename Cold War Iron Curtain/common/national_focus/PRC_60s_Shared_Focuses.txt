shared_focus = {	#These fucking focuses are outdated - from Taiga
	id = PRC_60s_Total_Failure_of_the_Great_Leap_Forward
	icon = GFX_Great_Leap_Forward_One
	search_filters = {
		IC_FILTER
	}
	cost = 10
	x = 11
	y = 0
	completion_reward = {
		if = {
			limit = { OR = { has_idea = prc_great_leap_forward CWIC_is_famine_spiral = yes } }
			set_country_flag = PRC_60s_Industrial_Recovery_Activated
			complete_national_focus = PRC_60s_Industrial_Collapse
			remove_ideas = prc_great_leap_forward
			country_event = GLP.100
		}
		else = {
			custom_effect_tooltip = PRC_60s_stable_leap_baseline_tt
		}
	}
}

shared_focus = {
	id = PRC_60s_Diplomatic_Spell_in_the_Wildnerness
	icon = GFX_goal_generic_neutrality_focus
	search_filters = {
		IC_FILTER
	}
	cost = 10
	x = 40
	y = 0
	completion_reward = {
		add_ideas = diplomatic_isolation
	}
}

shared_focus = {
	id = PRC_60s_Peoples_Liberation_Army
	icon = GFX_PRC_Military
	search_filters = {
		IC_FILTER
	}
	cost = 10
	x = 61
	y = 0
	completion_reward = {
		army_experience = 25
		air_experience = 25
		navy_experience = 25
	}
}

shared_focus = {
	id = PRC_60s_Try_To_Revert_All_Economic_Changes
	icon = GFX_Market_Liberalization
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Total_Failure_of_the_Great_Leap_Forward
	}
	x = 6
	y = 1
	completion_reward = {
		remove_ideas = peasants_shall_work
		remove_ideas = agrarian_reform
		remove_ideas = collectivisation
	}
}

shared_focus = {
	id = PRC_60s_Dealing_with_the_Famine
	icon = GFX_Starvation
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Try_To_Revert_All_Economic_Changes
	}
	x = 6
	y = 2
	completion_reward = {
		if = {
			limit = { CWIC_is_famine_spiral = yes check_variable = { welfare_level_value < 20 } }
			increase_welfare_rate = yes
		}
	}
}

shared_focus = {
	id = PRC_60s_Ration_the_People
	icon = GFX_Soviet_Agriculture
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Dealing_with_the_Famine
	}
	x = 2
	y = 3
	available = {
		has_political_power > 100
	}
	completion_reward = {
		add_political_power = -100
		if = {
			limit = { CWIC_is_famine_spiral = yes check_variable = { welfare_level_value < 20 } }
			increase_welfare_rate = yes
		}
	}
}

shared_focus = {
	id = PRC_60s_Import_Wheat
	icon = GFX_wheat
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Ration_the_People
	}
	mutually_exclusive = {
		focus = PRC_60s_Export_Wheat_to_Support_Industiral_Investments
	}
	x = 4
	y = 4
	available = {
		custom_trigger_tooltip = { tooltip = PRC_60s_famine_required_tt OR = { CWIC_is_famine_spiral = yes OR = { has_idea = famine has_idea = famine2 has_idea = famine3 has_idea = famine4 has_idea = famine5 } } }
	}
	completion_reward = {
		if = {
			limit = { OR = { has_idea = famine has_idea = famine2 has_idea = famine3 has_idea = famine4 has_idea = famine5 } }
			lighten_famine = yes
		}
		if = {
			limit = { CWIC_is_famine_spiral = yes }
			if = {
				limit = { check_variable = { public_services_level_value < 20 } }
				increase_service_policy = yes
			}
			set_temp_variable = { PRC_wheat_state_selected = 0 }
			every_owned_state = {
				limit = {
					is_controlled_by = ROOT
					is_core_of = ROOT
					check_variable = { building_level@agri_industrial_complex > 0 }
					NOT = { development_level_five_check = yes }
				}
				if = {
					limit = { check_variable = { PRC_wheat_state_selected = 0 } }
					set_temp_variable = { development_progress_change = 10 }
					cwic_add_development_progress = yes
					set_temp_variable = { PRC_wheat_state_selected = 1 }
				}
			}
		}
	}
	bypass = {
		NOT = { CWIC_is_famine_spiral = yes }
		NOT = { OR = { has_idea = famine has_idea = famine2 has_idea = famine3 has_idea = famine4 has_idea = famine5 } }
	}
	ai_will_do = {
		base = 1
		modifier = { factor = 10 is_historical_focus_on = yes OR = { CWIC_is_famine_spiral = yes OR = { has_idea = famine has_idea = famine2 has_idea = famine3 has_idea = famine4 has_idea = famine5 } } }
	}
}

shared_focus = {
	id = PRC_60s_Agricultural_Investments
	icon = GFX_Irrigation_Pipes
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Dealing_with_the_Famine
	}
	x = 7
	y = 3
	completion_reward = {
		random_owned_controlled_state = {
			add_extra_state_shared_building_slots = 2
			add_building_construction = {
				type = agri_industrial_complex
				level = 1
				instant_build = yes
			}
		}
		random_owned_controlled_state = {
			add_extra_state_shared_building_slots = 2
			add_building_construction = {
				type = agri_industrial_complex
				level = 1
				instant_build = yes
			}
		}
		random_owned_controlled_state = {
			add_extra_state_shared_building_slots = 2
			add_building_construction = {
				type = agri_industrial_complex
				level = 1
				instant_build = yes
			}
		}
		random_owned_controlled_state = {
			add_extra_state_shared_building_slots = 2
			add_building_construction = {
				type = agri_industrial_complex
				level = 1
				instant_build = yes
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Develop_Fertilizers
	icon = GFX_Agricultural_Mechanization
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Agricultural_Investments
	}
	x = 7
	y = 4
	completion_reward = {
		add_tech_bonus = {
			name = agri_tech_bonus
			bonus = 1.75
			uses = 1
			category = agriculture
		}
	}
}

shared_focus = {
	id = PRC_60s_Send_the_PLA_to_the_Fields
	icon = GFX_focus_drought_relief
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Develop_Fertilizers
	}
	x = 7
	y = 5
	completion_reward = {
		army_experience = -10
		random_owned_state = {
			limit = {
				is_controlled_by = ROOT
				is_core_of = ROOT
				check_variable = { building_level@agri_industrial_complex > 0 }
				NOT = { development_level_five_check = yes }
			}
			set_temp_variable = { development_progress_change = 15 }
			cwic_add_development_progress = yes
		}
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = PRC_60s_agriculture_project_required_tt
			any_owned_state = {
					is_controlled_by = ROOT
				is_core_of = ROOT
				check_variable = { building_level@agri_industrial_complex > 0 }
				NOT = { development_level_five_check = yes }
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Reorganize_Popular_Communes
	icon = GFX_CollectivizePastoralEconomies
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Dealing_with_the_Famine
	}
	x = 10
	y = 3
	completion_reward = {
		remove_ideas = peoples_communes
		add_ideas = peoples_communes1
	}
}

shared_focus = {
	id = PRC_60s_Give_Every_Farmer_a_Plot_of_Land
	icon = GFX_ContinueCollectivizingPastoralEconomies
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Reorganize_Popular_Communes
	}
	x = 10
	y = 4
	completion_reward = {
		random_owned_state = {
			limit = {
				is_controlled_by = ROOT
				is_core_of = ROOT
				check_variable = { building_level@agri_industrial_complex > 0 }
				NOT = { development_level_five_check = yes }
			}
			set_temp_variable = { development_progress_change = 15 }
			cwic_add_development_progress = yes
		}
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = PRC_60s_agriculture_project_required_tt
			any_owned_state = {
					is_controlled_by = ROOT
				is_core_of = ROOT
				check_variable = { building_level@agri_industrial_complex > 0 }
				NOT = { development_level_five_check = yes }
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Diminish_Working_Hours
	icon = GFX_ReopentheStockMarkets
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Give_Every_Farmer_a_Plot_of_Land
	}
	x = 10
	y = 5
	completion_reward = {
		remove_ideas = high_quotas
	}
}

shared_focus = {
	id = PRC_60s_Political_Hostility_Towards_Mao
	icon = GFX_Mongolian_Political_Investigations
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Total_Failure_of_the_Great_Leap_Forward
	}
	x = 20
	y = 1
	completion_reward = {
		country_event = Cultural_Rev.200
	}
}

shared_focus = {
	id = PRC_60s_Halt_Political_Violence
	icon = GFX_Allow_Free_Speach
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Political_Hostility_Towards_Mao
	}
	x = 17
	y = 2
	completion_reward = {
		remove_ideas = death_squads
		remove_ideas = leftwing_deathsquads
		remove_ideas = repress_minorities
		remove_ideas = repression
	}
}

shared_focus = {
	id = PRC_60s_Appoint_Jiang_Qing_Cultural_Minister
	icon = GFX_Pro_Jing_Qiang
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Halt_Political_Violence
	}
	x = 15
	y = 3
	completion_reward = {
		add_ideas = Jiang_Qing
	}
}

shared_focus = {
	id = PRC_60s_Impose_Socialist_Realism
	icon = GFX_focus_socialist_realism
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Appoint_Jiang_Qing_Cultural_Minister
	}
	x = 13
	y = 4
	completion_reward = {
		add_ideas = socialist_realism
	}
}

shared_focus = {
	id = PRC_60s_Take_Control_of_the_Beijing_Opera
	icon = GFX_Communist_Opera
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Appoint_Jiang_Qing_Cultural_Minister
	}
	x = 17
	y = 4
	completion_reward = {
		country_event = Cultural_Rev.1
	}
}

shared_focus = {
	id = PRC_60s_Overrule_President_Lius_Opposition
	icon = GFX_SP_focus_shadow_government
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Political_Hostility_Towards_Mao
	}
	x = 20
	y = 2
	available = {
		has_political_power > 50
	}
	completion_reward = {
		add_political_power = -50
		country_event = Cultural_Rev.3
	}
}

shared_focus = {
	id = PRC_60s_Strip_Mao_of_Administrative_Power
	icon = GFX_Puppet_President
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Political_Hostility_Towards_Mao
	}
	x = 23
	y = 2
	completion_reward = {
		create_country_leader = {
			name = "Liu Shaoqi"
			desc = ""
			picture = "Liu_Shaoqi_1960.png"
			ideology = maoist
			traits = {
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Denounce_Spotaneous_Capitalist_Tendencies
	icon = GFX_FocusLandlordClassicide
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Overrule_President_Lius_Opposition
	}
	prerequisite = {
		focus = PRC_60s_Strip_Mao_of_Administrative_Power
	}
	prerequisite = {
		focus = PRC_60s_Halt_Political_Violence
	}
	x = 20
	y = 3
	completion_reward = {
		#Industrial Chaos Tick
		add_to_variable = {
			IndChaos2 = -0.05
		}
		custom_effect_tooltip = industrial_chaos_increase_TT
	}
}

shared_focus = {
	id = PRC_60s_Mobilize_the_Youth_to_Support_Mao
	icon = GFX_PurgeKulaks
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Denounce_Spotaneous_Capitalist_Tendencies
	}
	x = 20
	y = 4
	completion_reward = {
		#Main Tick
		add_to_variable = {
			CulturalRev1 = -0.5
		}
		add_to_variable = {
			CulturalRev2 = 0.1
		}
		add_to_variable = {
			CulturalRev3 = 0.5
		}
		add_to_variable = {
			CulturalRev4 = 2000
		}
		custom_effect_tooltip = cultural_rev_increase_TT
		#Social Modernity Tick
		add_to_variable = {
			SocModernity1 = 0.05
		}
		add_to_variable = {
			SocModernity2 = -0.1
		}
		custom_effect_tooltip = social_modernity_increase_TT
		#Political Chaos
		add_to_variable = {
			var_PolChaos = -0.1
		}
		custom_effect_tooltip = political_chaos_increase_TT
	}
}

shared_focus = {
	id = PRC_60s_Socialist_Education_Movement
	icon = GFX_generic_atheist_science
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Mobilize_the_Youth_to_Support_Mao
	}
	x = 20
	y = 5
	completion_reward = {
		add_research_slot = 1
		#Social Modernity Tick
		add_to_variable = {
			SocModernity1 = 0.05
		}
		add_to_variable = {
			SocModernity2 = -0.1
		}
	}
}

shared_focus = {
	id = PRC_60s_The_Little_Red_Book
	icon = GFX_Maos_Literary_Works
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Take_Control_of_the_Beijing_Opera
	}
	prerequisite = {
		focus = PRC_60s_Impose_Socialist_Realism
	}
	x = 15
	y = 5
	completion_reward = {
		country_event = Cultural_Rev.4		#Fires Cultural_Rev.2
		#Main Tick
		add_to_variable = {
			CulturalRev1 = -0.5
		}
		add_to_variable = {
			CulturalRev2 = 0.1
		}
		add_to_variable = {
			CulturalRev3 = 0.5
		}
		add_to_variable = {
			CulturalRev4 = 2000
		}
		custom_effect_tooltip = cultural_rev_increase_TT
	}
}

shared_focus = {
	id = PRC_60s_Attempt_to_Restore_Mao_as_the_One_True_Leader
	icon = GFX_Maoism_Ideology
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Strip_Mao_of_Administrative_Power
	}
	x = 25
	y = 3
	completion_reward = {
		country_event = Mao_Return.1
	}
}

shared_focus = {
	id = PRC_60s_Party_Officials_Opposition
	icon = GFX_prc_thing
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Attempt_to_Restore_Mao_as_the_One_True_Leader
	}
	x = 23
	y = 4
	available = {
		has_political_power > 100
	}
	completion_reward = {
		add_political_power = -100
		country_event = Mao_Return.2
	}
}

shared_focus = {
	id = PRC_60s_PLA_Support
	icon = GFX_FocusPLASecondArtilleryCorps
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Attempt_to_Restore_Mao_as_the_One_True_Leader
	}
	x = 27
	y = 4
	available = {
		has_army_experience > 25
	}
	completion_reward = {
		army_experience = -25
		country_event = Mao_Return.3
	}
}

shared_focus = {
	id = PRC_60s_Purge_Senior_Members_of_the_CPC
	icon = GFX_Purge_the_Revolution
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Party_Officials_Opposition
	}
	prerequisite = {
		focus = PRC_60s_PLA_Support
	}
	x = 25
	y = 5
	completion_reward = {
		news_event = CulRevPurge.1
		#Political Chaos
		add_to_variable = {
			var_PolChaos = -0.1
		}
		custom_effect_tooltip = political_chaos_increase_TT
	}
}

shared_focus = {
	id = PRC_60s_Increasing_Tensions_With_the_Bear
	icon = GFX_TheRussianBear
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Diplomatic_Spell_in_the_Wildnerness
	}
	x = 32
	y = 1
	completion_reward = {
		SOV = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_decrease
			}
			add_popularity = {
				ideology = maoism
				popularity = 0.02
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = SOV
				modifier = large_decrease
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_The_Albanian_Satellite
	icon = GFX_Sino_Albania_Deal
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Increasing_Tensions_With_the_Bear
	}
	x = 32
	y = 2
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		ALB = {
			add_offsite_building = {
				type = industrial_complex
				level = 3
			}
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Fund_International_Maoist_Parties
	icon = GFX_prc_influence
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_The_Albanian_Satellite
	}
	x = 29
	y = 3
	completion_reward = {
		FRA = {
			add_popularity = {
				ideology = maoism
				popularity = 0.03
			}
		}
		USA = {
			add_popularity = {
				ideology = maoism
				popularity = 0.01
			}
		}
		WGR = {
			add_popularity = {
				ideology = maoism
				popularity = 0.03
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Increase_Ties_with_North_Korea
	icon = GFX_goal_KPA_Proclamation
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_The_Albanian_Satellite
	}
	x = 32
	y = 3
	completion_reward = {
		if = {
			limit = { cwic_prc_60s_korean_partner = yes }
			custom_effect_tooltip = PRC_60s_korean_offer_tt
			KPA = { country_event = PRC_60s_rework.1 }
		}
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_60s_korean_partner_required_tt cwic_prc_60s_korean_partner = yes }
	}
	bypass = {
		NOT = { cwic_prc_60s_korean_partner = yes }
	}
}

shared_focus = {
	id = PRC_60s_Spread_Anti_Revisionist_Thought_to_Eastern_Europe
	icon = GFX_Spread_Anti_Revisionist_Propaganda
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_The_Albanian_Satellite
	}
	x = 35
	y = 3
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		BUL = {
			add_popularity = {
				ideology = maoism
				popularity = 0.05
			}
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		add_opinion_modifier = {
			target = BUL
			modifier = small_increase
		}
		HUN = {
			add_popularity = {
				ideology = maoism
				popularity = 0.05
			}
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		add_opinion_modifier = {
			target = HUN
			modifier = small_increase
		}
		POL = {
			add_popularity = {
				ideology = maoism
				popularity = 0.05
			}
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		add_opinion_modifier = {
			target = POL
			modifier = small_increase
		}
		DDR = {
			add_popularity = {
				ideology = maoism
				popularity = 0.05
			}
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		add_opinion_modifier = {
			target = DDR
			modifier = small_increase
		}
	}
}

shared_focus = {
	id = PRC_60s_End_Soviet_Support_of_Xinjiang_Separatists
	icon = GFX_Military_Mobilisation
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Increase_Ties_with_North_Korea
	}
	prerequisite = {
		focus = PRC_60s_Spread_Anti_Revisionist_Thought_to_Eastern_Europe
	}
	prerequisite = {
		focus = PRC_60s_Fund_International_Maoist_Parties
	}
	x = 32
	y = 4
	completion_reward = {
		remove_ideas = Xinjiang_Separatists
	}
}

shared_focus = {
	id = PRC_60s_Subsidize_the_Vietcong
	available = {
		country_exists = SOV
	}
	icon = GFX_Viet_Cong_Icon
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_End_Soviet_Support_of_Xinjiang_Separatists
	}
	x = 32
	y = 5
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		NLF = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = NLF
				modifier = large_increase
			}
		}
		PRC = {
			NLF = {
				add_equipment_to_stockpile = {
					type = infantry_equipment_1
					amount = 15000
					producer = SOV
				}
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Aid_the_Indonesian_Communists
	icon = GFX_FocusJungleWarfare
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Subsidize_the_Vietcong
	}
	x = 32
	y = 6
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		INO = {
			add_popularity = {
				ideology = maoism
				popularity = 0.03
			}
			add_stability = -0.04
		}
	}
}

shared_focus = {
	id = PRC_60s_Fund_the_Communist_Party_of_Kampuchea
	icon = GFX_Indochinese_Guerillas
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Subsidize_the_Vietcong
	}
	x = 35
	y = 6
	available = {
		country_exists = SOV
		country_exists = KMP
	}
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		KMP = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = KMP
				modifier = large_increase
			}
		}
		PRC = {
			KMP = {
				add_equipment_to_stockpile = {
					type = infantry_equipment_1
					amount = 15000
					producer = SOV
				}
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Infilitrate_Indochina
	available = {
		country_exists = SOV
	}
	icon = GFX_Communist_Spy
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Subsidize_the_Vietcong
	}
	x = 29
	y = 6
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		PRC = {
			VIN = {
				add_equipment_to_stockpile = {
					type = infantry_equipment_1
					amount = 15000
					producer = SOV
				}
			}
		}
		PRC = {
			LOS = {
				add_equipment_to_stockpile = {
					type = infantry_equipment_1
					amount = 15000
					producer = SOV
				}
			}
		}
		PRC = {
			KMP = {
				add_equipment_to_stockpile = {
					type = infantry_equipment_1
					amount = 15000
					producer = SOV
				}
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Steal_Weapons_from_Soviet_Deliveries
	available = {
		country_exists = SOV
	}
	icon = GFX_Backstab
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Aid_the_Indonesian_Communists
	}
	prerequisite = {
		focus = PRC_60s_Fund_the_Communist_Party_of_Kampuchea
	}
	prerequisite = {
		focus = PRC_60s_Infilitrate_Indochina
	}
	x = 32
	y = 7
	completion_reward = {
		add_equipment_to_stockpile = {
			type = lt_equipment_3
			amount = 200
			producer = SOV
		}
		add_equipment_to_stockpile = {
			type = infantry_equipment_1
			amount = 5000
			producer = SOV
		}
	}
}

shared_focus = {
	id = PRC_60s_Seek_African_Friends
	icon = GFX_AfricainFlames
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Diplomatic_Spell_in_the_Wildnerness
	}
	x = 40
	y = 1
	completion_reward = {
		ALG = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = ALG
				modifier = large_increase
			}
		}
		EGY = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = EGY
				modifier = large_increase
			}
		}
		GHA = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = GHA
				modifier = large_increase
			}
		}
		MLI = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = MLI
				modifier = large_increase
			}
		}
		SUD = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = SUD
				modifier = large_increase
			}
		}
		SOM = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = SOM
				modifier = large_increase
			}
		}
		GNA = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = GNA
				modifier = large_increase
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Zhou_Enalis_Tour
	icon = GFX_Travel_Modernization
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Seek_African_Friends
	}
	x = 40
	y = 2
	completion_reward = {
		news_event = Enlais_Tour.1
		ALG = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = ALG
				modifier = small_increase
			}
		}
		MOR = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = MOR
				modifier = small_increase
			}
		}
		ETH = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = ETH
				modifier = small_increase
			}
		}
		EGY = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = EGY
				modifier = small_increase
			}
		}
		GHA = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = GHA
				modifier = small_increase
			}
		}
		MLI = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = MLI
				modifier = small_increase
			}
		}
		SUD = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = SUD
				modifier = small_increase
			}
		}
		SOM = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = SOM
				modifier = small_increase
			}
		}
		GNA = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = GNA
				modifier = small_increase
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Become_the_Champion_of_the_Oppressed
	icon = GFX_red_world
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Zhou_Enalis_Tour
	}
	x = 40
	y = 3
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		OMA = {
			add_stability = -0.03
			add_to_variable = {
				OMA.omani_insurgency = 2
			}
		}
		YEM = {
			add_stability = -0.03
			add_to_variable = {
				YEM.yemeni_insurgency = 2
			}
		}
		KMP = {
			add_war_support = 0.05
			add_equipment_to_stockpile = {
				type = infantry_equipment_0
				amount = 10000
				producer = PRC
			}
			add_equipment_to_stockpile = {
				type = motorized_equipment_2
				amount = 250
				producer = PRC
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Lobby_for_UN_Recognition_for_our_Friends
	icon = GFX_generic_focus_diplomacy_un_emblem
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Become_the_Champion_of_the_Oppressed
	}
	x = 38
	y = 4
	completion_reward = {
		if = {
			limit = { cwic_un_votes_enabled = yes }
			set_temp_variable = { un_q_target = 0 }
			if = {
				limit = { ALG = { cwic_prc_60s_un_applicant = yes } }
				set_temp_variable = { un_q_target = ALG.id }
			}
			else_if = {
				limit = { GHA = { cwic_prc_60s_un_applicant = yes } }
				set_temp_variable = { un_q_target = GHA.id }
			}
			else_if = {
				limit = { SOM = { cwic_prc_60s_un_applicant = yes } }
				set_temp_variable = { un_q_target = SOM.id }
			}
			if = {
				limit = { check_variable = { un_q_target > 0 } }
				custom_effect_tooltip = PRC_60s_un_application_tt
				set_temp_variable = { un_q_action = 17 }
				set_temp_variable = { un_q_state = 0 }
				set_temp_variable = { un_q_id = 0 }
				UN_QUEUE_SCRIPTED_RESOLUTION = yes
				news_event = PRCUN.1
			}
		}
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = PRC_60s_un_application_available_tt
			cwic_un_votes_enabled = yes
			OR = {
				ALG = { cwic_prc_60s_un_applicant = yes }
				GHA = { cwic_prc_60s_un_applicant = yes }
				SOM = { cwic_prc_60s_un_applicant = yes }
			}
		}
	}
	bypass = {
		OR = {
			NOT = { cwic_un_votes_enabled = yes }
			NOT = {
				ALG = { cwic_prc_60s_un_applicant = yes }
				GHA = { cwic_prc_60s_un_applicant = yes }
				SOM = { cwic_prc_60s_un_applicant = yes }
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Fund_Dhofar_and_Yemeni_Insurgencies
	icon = GFX_Cash_and_Carry
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Lobby_for_UN_Recognition_for_our_Friends
	}
	x = 37
	y = 5
	completion_reward = {
		OMA = {
			add_stability = -0.03
			add_to_variable = {
				OMA.omani_insurgency = 2
			}
		}
		YEM = {
			add_stability = -0.03
			add_to_variable = {
				YEM.yemeni_insurgency = 2
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Sign_Economic_Arrangements
	icon = GFX_Gold
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Become_the_Champion_of_the_Oppressed
	}
	x = 42
	y = 4
	completion_reward = {
		add_ideas = trade_treaty_ALG
		add_ideas = trade_treaty_EGY
		add_ideas = trade_treaty_GHA
		add_ideas = trade_treaty_MLI
		add_ideas = trade_treaty_SUD
		add_ideas = trade_treaty_SOM
		add_ideas = trade_treaty_GNA
		ALG = {
			add_ideas = trade_treaty_PRC
		}
		EGY = {
			add_ideas = trade_treaty_PRC
		}
		GHA = {
			add_ideas = trade_treaty_PRC
		}
		MLI = {
			add_ideas = trade_treaty_PRC
		}
		SUD = {
			add_ideas = trade_treaty_PRC
		}
		SOM = {
			add_ideas = trade_treaty_PRC
		}
		GNA = {
			add_ideas = trade_treaty_PRC
		}
	}
}

shared_focus = {
	id = PRC_60s_Aid_Eritrean_Militants
	icon = GFX_Eritrean_Autonomy
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Sign_Economic_Arrangements
	}
	prerequisite = {
		focus = PRC_60s_Lobby_for_UN_Recognition_for_our_Friends
	}
	x = 40
	y = 5
	completion_reward = {
		ETH = {
			add_stability = -0.03
			add_to_variable = {
				ETH.eritrean_insurgency = 5
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Increase_Ties_with_the_ANC
	icon = GFX_ANC
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Sign_Economic_Arrangements
	}
	x = 43
	y = 5
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		PRC = {
			SAF = {
				add_popularity = {
					ideology = maoism
					popularity = 0.03
				}
				add_stability = -0.03
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Develop_the_H_Bomb
	icon = GFX_nuclear_detonation
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Aid_Eritrean_Militants
	}
	prerequisite = {
		focus = PRC_60s_Fund_Dhofar_and_Yemeni_Insurgencies
	}
	prerequisite = {
		focus = PRC_60s_Increase_Ties_with_the_ANC
	}
	x = 40
	y = 6
	completion_reward = {
		add_tech_bonus = {
			name = nuclear_bonus
			bonus = 1.75
			uses = 2
			category = nuclear
		}
	}
}

shared_focus = {
	id = PRC_60s_Ossouri_Border_Incidents
	icon = GFX_TanksAcrosstheBorder
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Steal_Weapons_from_Soviet_Deliveries
	}
	prerequisite = {
		focus = PRC_60s_Develop_the_H_Bomb
	}
	x = 36
	y = 8
	completion_reward = {
		news_event = ZhenbaoConflict.1
	}
}

shared_focus = {
	id = PRC_60s_Invade_Zhenbao
	icon = GFX_generic_focus_military_massed_infantry
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Ossouri_Border_Incidents
	}
	x = 36
	y = 9
	completion_reward = {
		news_event = ZhenbaoConflict.10
		if = {
			limit = {
				714 = { is_controlled_by = ROOT }
				2089 = { is_controlled_by = SOV }
				divisions_in_state = { state = 714 size > 0 }
				SOV = {
					NOT = { is_ally_with = ROOT }
					divisions_in_state = { state = 2089 size > 0 }
				}
			}
			start_border_war = {
				change_state_after_war = no
				attacker = {
					state = 714
					num_provinces = 3
					on_win = ZhenbaoConflict.2
					on_lose = ZhenbaoConflict.2
					on_cancel = Indochina_War.4
				}
				defender = {
					state = 2089
					num_provinces = 3
					on_win = ZhenbaoConflict.3
					on_lose = ZhenbaoConflict.3
					on_cancel = Indochina_War.4
				}
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Settle_the_Issue
	icon = GFX_Issue_of_Unrest
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Invade_Zhenbao
	}
	x = 33
	y = 10
	bypass = {
		has_war_with = SOV
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_60s_Settle_the_Issue_availability_tt NOT = { has_global_flag = settled_prc_border } }
		NOT = {
			has_completed_focus = PRC_60s_Escalate_to_Global_Conflict
		}
		NOT = {
			has_completed_focus = PRC_60s_Issue_a_Ceasefire
		}
		NOT = {
			has_war_with = SOV
		}
	}
	completion_reward = {
		add_threat = -10
	}
}

shared_focus = {
	id = PRC_60s_Escalate_to_Global_Conflict
	icon = GFX_BurningGlobe
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Invade_Zhenbao
	}
	x = 39
	y = 10
	bypass = {
		has_war_with = SOV
	}
	available = {
		NOT = {
			has_completed_focus = PRC_60s_Settle_the_Issue
		}
		NOT = {
			has_completed_focus = PRC_60s_Issue_a_Ceasefire
		}
		NOT = {
			has_war_with = SOV
		}
	}
	completion_reward = {
		news_event = ZhenbaoConflict.30
		declare_war_on = {
			target = SOV
			type = annex_everything
		}
	}
}

shared_focus = {
	id = PRC_60s_Increasing_Tensions_with_the_Tiger
	icon = GFX_Sino_Soviet_Split
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Diplomatic_Spell_in_the_Wildnerness
	}
	x = 46
	y = 1
	completion_reward = {
		if = {
			limit = { cwic_prc_60s_can_open_indian_border_talks = yes }
			custom_effect_tooltip = PRC_60s_indian_boundary_offer_tt
			cwic_prc_60s_open_indian_border_talks = yes
			RAJ = { country_event = SINO_INDIAN_WAR.901 }
		}
	}
	bypass = {
		OR = { NOT = { country_exists = RAJ } cwic_prc_60s_indian_border_already_settled = yes }
	}
}

shared_focus = {
	id = PRC_60s_Strike_a_Deal_Over_the_Contested_Territories
	icon = GFX_paper
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Increasing_Tensions_with_the_Tiger
	}
	mutually_exclusive = {
		focus = PRC_60s_Trigger_A_Border_Conflict_Over_the_Mac_Mahon_Line
	}
	x = 44
	y = 2
	completion_reward = {
		add_threat = -2
		add_stability = 0.02
		RAJ = {
			add_opinion_modifier = {
				target = PRC
				modifier = small_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = RAJ
				modifier = small_increase
			}
		}
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_60s_indian_boundary_agreed_tt country_exists = RAJ has_country_flag = PRC_RAJ_boundary_agreed }
	}
	bypass = {
		OR = { NOT = { country_exists = RAJ } cwic_prc_60s_indian_border_already_settled = yes }
	}
	ai_will_do = {
		base = 1
		modifier = { factor = 5 is_historical_focus_on = yes has_country_flag = PRC_RAJ_boundary_agreed }
	}
}

shared_focus = {
	id = PRC_60s_Reissue_a_Treaty_of_Friendship
	icon = GFX_Sino_Indian_Deal
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Strike_a_Deal_Over_the_Contested_Territories
	}
	x = 44
	y = 3
	completion_reward = {
		add_threat = -3
		add_stability = 0.02
		RAJ = {
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
		PRC = {
			add_opinion_modifier = {
				target = RAJ
				modifier = large_increase
			}
		}
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_60s_indian_boundary_agreed_tt country_exists = RAJ has_country_flag = PRC_RAJ_boundary_agreed }
	}
	bypass = {
		OR = { NOT = { country_exists = RAJ } cwic_prc_60s_indian_border_already_settled = yes }
	}
}

shared_focus = {
	id = PRC_60s_Trigger_A_Border_Conflict_Over_the_Mac_Mahon_Line
	icon = GFX_Sino_Indian_War
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Increasing_Tensions_with_the_Tiger
	}
	mutually_exclusive = {
		focus = PRC_60s_Strike_a_Deal_Over_the_Contested_Territories
	}
	x = 48
	y = 2
	completion_reward = {
		if = {
			limit = { cwic_prc_60s_can_start_indian_border_conflict = yes }
			news_event = SINO_INDIA.1
			set_country_flag = { flag = PRC_RAJ_border_conflict_active days = 90 }
			RAJ = { set_country_flag = { flag = PRC_RAJ_border_conflict_active days = 90 } }
			start_border_war = {
				change_state_after_war = no
				attacker = {
					state = 1871
					num_provinces = 3
					on_win = SINO_INDIA.10
					on_lose = SINO_INDIA.11
					on_cancel = SINO_INDIA.14
				}
				defender = {
					state = 873
					num_provinces = 3
					on_win = SINO_INDIA.12
					on_lose = SINO_INDIA.13
					on_cancel = SINO_INDIA.14
				}
			}
		}
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = PRC_60s_indian_boundary_clash_required_tt
			cwic_prc_60s_can_start_indian_border_conflict = yes
		}
	}
	bypass = {
		OR = { NOT = { country_exists = RAJ } cwic_prc_60s_indian_border_already_settled = yes }
	}
	ai_will_do = {
		base = 1
		modifier = { factor = 5 is_historical_focus_on = yes has_country_flag = PRC_RAJ_boundary_refused }
	}
}

shared_focus = {
	id = PRC_60s_Annex_Aksai_Chin_and_Declare_a_Ceasefire
	completion_reward = {
		custom_effect_tooltip = autocompleted_by_event
	}
	icon = GFX_Ceasefire_in_Karabach
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Trigger_A_Border_Conflict_Over_the_Mac_Mahon_Line
	}
	mutually_exclusive = {
		focus = PRC_60s_Liberate_the_Indian_Peasentry
	}
	x = 47
	y = 3
	available = {
		custom_trigger_tooltip = {
			tooltip = autocompleted_by_event
			always = no
		}
	}
	ai_will_do = {
		base = 0
	}
}

shared_focus = {
	id = PRC_60s_Liberate_the_Indian_Peasentry
	completion_reward = {
		custom_effect_tooltip = autocompleted_by_event
	}
	icon = GFX_focus_yug_pan_slavic_congress
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Trigger_A_Border_Conflict_Over_the_Mac_Mahon_Line
	}
	mutually_exclusive = {
		focus = PRC_60s_Annex_Aksai_Chin_and_Declare_a_Ceasefire
	}
	x = 49
	y = 3
	available = {
		custom_trigger_tooltip = {
			tooltip = autocompleted_by_event
			always = no
		}
	}
	ai_will_do = {
		base = 0
	}
}

shared_focus = {
	id = PRC_60s_Offer_Pakistan_Weapons_And_Loans
	icon = GFX_PRC_Arm_Pakistan
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Liberate_the_Indian_Peasentry
		focus = PRC_60s_Annex_Aksai_Chin_and_Declare_a_Ceasefire
	}
	x = 48
	y = 4
	completion_reward = {
		add_opinion_modifier = { target = PRC modifier = small_increase }
		PAK = {
			add_equipment_to_stockpile = {
				type = infantry_equipment_0
				amount = 10000
				producer = PRC
			}
			add_equipment_to_stockpile = {
				type = motorized_equipment_2
				amount = 250
				producer = PRC
			}
			add_offsite_building = {
				type = industrial_complex
				level = 3
			}
			add_opinion_modifier = {
				target = PRC
				modifier = large_increase
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_PLA_Air_Force
	icon = GFX_FocusPLAAirForce
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Peoples_Liberation_Army
	}
	x = 54
	y = 1
	completion_reward = {
		air_experience = 50
	}
}

shared_focus = {
	id = PRC_60s_Invest_in_Missle_Technology
	icon = GFX_SovietRocketry
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_PLA_Air_Force
	}
	x = 52
	y = 2
	completion_reward = {
		add_tech_bonus = {
			name = Missile_Defenses
			bonus = 1.25
			uses = 2
			category = missle
		}
	}
}

shared_focus = {
	id = PRC_60s_Produce_the_Chengdu_J_7
	icon = GFX_Soviet_MiG_21
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_PLA_Air_Force
	}
	x = 56
	y = 2
	completion_reward = {
		add_tech_bonus = {
			name = Missile_Defenses
			bonus = 1.5
			uses = 1
			category = fighter_multirole
		}
	}
}

shared_focus = {
	id = PRC_60s_Begin_Developing_our_First_Domestic_Jet_Fighter
	icon = GFX_Invest_in_Supersonic
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Invest_in_Missle_Technology
	}
	prerequisite = {
		focus = PRC_60s_Produce_the_Chengdu_J_7
	}
	x = 54
	y = 3
	completion_reward = {
		add_tech_bonus = {
			name = fighter_bonus
			bonus = 1.25
			uses = 2
			category = fighter_multirole
		}
	}
}

shared_focus = {
	id = PRC_60s_Establish_the_Peoples_Liberation_Army_Rocket_Force
	icon = GFX_FocusPLASecondArtilleryCorps
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Begin_Developing_our_First_Domestic_Jet_Fighter
	}
	x = 54
	y = 4
	completion_reward = {
		add_tech_bonus = {
			name = rocket_bonus
			bonus = 1.25
			uses = 2
			category = rocketry
		}
	}
}

shared_focus = {
	id = PRC_60s_PLA_Ground_Forces
	icon = GFX_FocusPeoplesLiberationArmy
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Peoples_Liberation_Army
	}
	x = 61
	y = 1
	completion_reward = {
		army_experience = 50
	}
}

shared_focus = {
	id = PRC_60s_Learn_from_the_PLA_Campaign
	icon = GFX_PRC_Legacy_of_the_Liberation_War
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_PLA_Ground_Forces
	}
	x = 59
	y = 2
	completion_reward = {
		add_ideas = professional_army_reforms
	}
}

shared_focus = {
	id = PRC_60s_Continue_Soviet_Weapon_Imports
	available = {
		custom_trigger_tooltip = { tooltip = PRC_60s_soviet_partner_required_tt cwic_prc_60s_soviet_partner = yes }
	}
	icon = GFX_FocusAK47s
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_PLA_Ground_Forces
	}
	x = 63
	y = 2
	completion_reward = {
		if = {
			limit = { cwic_prc_60s_soviet_partner = yes }
			custom_effect_tooltip = PRC_60s_soviet_offer_tt
			SOV = { country_event = PRC_60s_rework.2 }
		}
	}
	bypass = {
		NOT = { cwic_prc_60s_soviet_partner = yes }
	}
}

shared_focus = {
	id = PRC_60s_The_Type_63_Tank
	icon = GFX_PT_76
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Learn_from_the_PLA_Campaign
	}
	prerequisite = {
		focus = PRC_60s_Continue_Soviet_Weapon_Imports
	}
	x = 61
	y = 3
	completion_reward = {
		add_tech_bonus = {
			name = Type_63_Tank_bonus
			bonus = 1.75
			uses = 1
			technology = light_tanks_5
		}
	}
}

shared_focus = {
	id = PRC_60s_Develop_the_Type_63_Assault_Rifle
	icon = GFX_Type_63
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_The_Type_63_Tank
	}
	x = 61
	y = 4
	completion_reward = {
		add_tech_bonus = {
			name = Type_63_Assault_Rifle_bonus
			bonus = 1.75
			uses = 1
			technology = infantry_equip_2
		}
	}
}

shared_focus = {
	id = PRC_60s_PLA_Navy
	icon = GFX_FocusPLANavy
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Peoples_Liberation_Army
	}
	x = 68
	y = 1
	completion_reward = {
		navy_experience = 50
	}
}

shared_focus = {
	id = PRC_60s_Naval_Buildup
	icon = GFX_BAN_navy
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_PLA_Navy
	}
	x = 66
	y = 2
	completion_reward = {
		add_timed_idea = {
			idea = navy_boost_general
			days = 180
		}
		set_variable = { THIS.idea_len_@token:navy_boost_general = 180 }
		set_variable = { THIS.idea_date_@token:navy_boost_general = global.num_days }
		navy_experience = 25
		if = {
			limit = {
				NOT = {
					any_owned_state = {
						dockyard > 0
						free_building_slots = {
							building = dockyard
							size > 2
							include_locked = yes
						}
					}
				}
				any_owned_state = {
					is_coastal = yes
				}
			}
			random_owned_controlled_state = {
				limit = {
					is_coastal = yes
					free_building_slots = {
						building = dockyard
						size > 2
						include_locked = yes
					}
				}
				add_extra_state_shared_building_slots = 2
				add_building_construction = {
					type = dockyard
					level = 2
					instant_build = yes
				}
			}
			set_country_flag = naval_effort_built
		}
		if = {
			limit = {
				NOT = {
					has_country_flag = naval_effort_built
				}
				any_owned_state = {
					dockyard > 0
					free_building_slots = {
						building = dockyard
						size > 2
						include_locked = yes
					}
				}
			}
			random_owned_controlled_state = {
				limit = {
					dockyard > 0
					free_building_slots = {
						building = dockyard
						size > 2
						include_locked = yes
					}
				}
				add_extra_state_shared_building_slots = 2
				add_building_construction = {
					type = dockyard
					level = 2
					instant_build = yes
				}
			}
			set_country_flag = naval_effort_built
		}
		if = {
			limit = {
				NOT = {
					has_country_flag = naval_effort_built
				}
				NOT = {
					any_owned_state = {
						free_building_slots = {
							building = dockyard
							size > 2
							include_locked = yes
						}
					}
				}
			}
			random_state = {
				limit = {
					controller = {
						tag = ROOT
					}
					free_building_slots = {
						building = dockyard
						size > 2
						include_locked = yes
					}
				}
				add_extra_state_shared_building_slots = 2
				add_building_construction = {
					type = dockyard
					level = 2
					instant_build = yes
				}
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Invest_in_Naval_Aviation
	icon = GFX_Shenyang_Aircraft_Cooperation
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_PLA_Navy
	}
	x = 70
	y = 2
	completion_reward = {
		add_tech_bonus = {
			name = nav_bomber_bonus
			bonus = 1.25
			uses = 1
			category = bomber_naval
		}
	}
}

shared_focus = {
	id = PRC_60s_Political_Commissars
	icon = GFX_goal_generic_war_with_comintern
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Invest_in_Naval_Aviation
	}
	prerequisite = {
		focus = PRC_60s_Naval_Buildup
	}
	x = 68
	y = 3
	completion_reward = {
		add_ideas = political_commissars_focus
	}
}

shared_focus = {
	id = PRC_60s_Expand_Coastal_Fortifications
	icon = GFX_focus_generic_coastal_fort
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Political_Commissars
	}
	x = 68
	y = 4
	completion_reward = {
		add_timed_idea = {
			idea = fortification_build_up
			days = 1825
		}
		set_variable = { THIS.idea_len_@token:fortification_build_up = 1825 }
		set_variable = { THIS.idea_date_@token:fortification_build_up = global.num_days }
	}
}

shared_focus = {
	id = PRC_60s_Export_Wheat_to_Support_Industiral_Investments
	icon = GFX_PRC_Wheat
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Ration_the_People
	}
	mutually_exclusive = {
		focus = PRC_60s_Import_Wheat
	}
	x = 0
	y = 4
	completion_reward = {
		if = {
			limit = { check_variable = { development_level_value < 4 } }
			set_temp_variable = { policy_level_target_temp = development_level_value }
			add_to_temp_variable = { policy_level_target_temp = 1 }
			cwic_set_development_policy = yes
		}
		if = {
			limit = { CWIC_is_famine_spiral = yes }
			add_stability = -0.02
		}
	}
	ai_will_do = {
		base = 1
		modifier = { factor = 0 is_historical_focus_on = yes CWIC_is_famine_spiral = yes }
	}
}

shared_focus = {
	id = PRC_60s_Declare_Lyssenkos_Theories_Quackery
	icon = GFX_purge_lysenko
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Import_Wheat
		focus = PRC_60s_Export_Wheat_to_Support_Industiral_Investments
	}
	x = 2
	y = 5
	completion_reward = {
		add_tech_bonus = {
			name = agri_tech_bonus
			bonus = 1.25
			uses = 1
			category = agriculture
		}
	}
}

shared_focus = {
	id = PRC_60s_Industrial_Collapse
	icon = GFX_focus_economic_crash
	search_filters = {
		IC_FILTER
	}
	cost = 10
	x = 6
	y = 6
	available = {
		custom_trigger_tooltip = {
			tooltip = autocompleted_by_event
			always = no
		}
	}
	completion_reward = {
		if = {
			limit = { has_country_flag = PRC_60s_Industrial_Recovery_Activated }
			add_timed_idea = { idea = Industrial_Reconstruction_3 days = 720 }
		}
	}
	bypass = {
		has_completed_focus = PRC_60s_Total_Failure_of_the_Great_Leap_Forward
		NOT = { has_country_flag = PRC_60s_Industrial_Recovery_Activated }
		NOT = { has_idea = prc_great_leap_forward CWIC_is_famine_spiral = yes }
	}
}

shared_focus = {
	id = PRC_60s_Industrial_Recovery
	icon = GFX_PRC_Reconstruction
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Industrial_Collapse
	}
	x = 3
	y = 7
	completion_reward = {
		increase_reconstruction = yes
	}
}

shared_focus = {
	id = PRC_60s_End_the_Backyard_Furnances
	icon = GFX_Backyard_Furnaces
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Industrial_Recovery
	}
	x = 3
	y = 8
	completion_reward = {
		remove_ideas = Backyard_Furnaces
	}
}

shared_focus = {
	id = PRC_60s_Invest_in_Light_Industry
	icon = GFX_Generic_Arab_Industry
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_End_the_Backyard_Furnances
	}
	x = 3
	y = 9
	completion_reward = {
		add_tech_bonus = {
			name = industrial_bonus
			bonus = 1
			uses = 2
			category = industry
		}
	}
}

shared_focus = {
	id = PRC_60s_Re_Equip_The_Households
	icon = GFX_PRC_Fiscal
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Invest_in_Light_Industry
	}
	x = 3
	y = 10
	completion_reward = {
		increase_reconstruction = yes
	}
}

shared_focus = {
	id = PRC_60s_A_Return_to_the_Status_Quo
	icon = GFX_Pro_Working_Class
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Re_Equip_The_Households
	}
	prerequisite = {
		focus = PRC_60s_Open_the_Daqing_Oil_Fields
	}
	x = 6
	y = 11
	completion_reward = {
		increase_reconstruction = yes
	}
}

shared_focus = {
	id = PRC_60s_Reorganize_Heavy_Industry
	icon = GFX_Communist_Heavy_Industry
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Try_To_Recover_From_Departure_of_PRC_Advisors
	}
	x = 7
	y = 8
	completion_reward = {
		random_owned_controlled_state = {
			add_extra_state_shared_building_slots = 1
			add_building_construction = {
				type = arms_factory
				level = 1
				instant_build = yes
			}
		}
		random_owned_controlled_state = {
			add_extra_state_shared_building_slots = 1
			add_building_construction = {
				type = arms_factory
				level = 1
				instant_build = yes
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Rebuild_Unmaintained_Infrasturcutre
	icon = GFX_PRC_Railroad
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Try_To_Recover_From_Departure_of_PRC_Advisors
	}
	x = 11
	y = 8
	completion_reward = {
		add_timed_idea = {
			idea = infrastructure_development
			days = 1825
		}
		set_variable = { THIS.idea_len_@token:infrastructure_development = 1825 }
		set_variable = { THIS.idea_date_@token:infrastructure_development = global.num_days }
	}
}

shared_focus = {
	id = PRC_60s_Try_To_Recover_From_Departure_of_PRC_Advisors
	icon = GFX_PRC_Forced_Industrialization
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Industrial_Collapse
	}
	x = 9
	y = 7
	completion_reward = {
		add_research_slot = 1
		custom_effect_tooltip = PRC_60s_Try_To_Recover_From_Departure_of_PRC_Advisors_effects_tt
		hidden_effect = {
			remove_ideas = soviet_technical_advisors_PRC
		}
	}
}

shared_focus = {
	id = PRC_60s_Educate_the_Young
	icon = GFX_prioritize_western_education
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Reorganize_Heavy_Industry
	}
	x = 7
	y = 9
	completion_reward = {
		add_research_slot = 1
	}
}

shared_focus = {
	id = PRC_60s_Chinese_Engineers
	icon = GFX_PRC_Railroad
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Rebuild_Unmaintained_Infrasturcutre
	}
	x = 11
	y = 9
	completion_reward = {
		add_tech_bonus = {
			name = rgo_bonus
			bonus = 1.75
			uses = 2
			category = rgo
			category = construction_tech
		}
	}
}

shared_focus = {
	id = PRC_60s_The_First_Chinese_Atomic_Bomb
	icon = GFX_uranium_fever
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Educate_the_Young
	}
	x = 7
	y = 10
	completion_reward = {
		add_tech_bonus = {
			name = nuclear_bonus
			bonus = 1.75
			uses = 2
			category = nuclear
		}
	}
}

shared_focus = {
	id = PRC_60s_Open_the_Daqing_Oil_Fields
	icon = GFX_oil
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Chinese_Engineers
	}
	x = 11
	y = 10
	completion_reward = {
		714 = {
			add_resource = {
				type = oil
				amount = 50
			}
		}
	}
}

shared_focus = {
	id = PRC_60s_Issue_a_Ceasefire
	icon = GFX_Ceasefire_in_Karabach
	search_filters = {
		IC_FILTER
	}
	cost = 10
	prerequisite = {
		focus = PRC_60s_Invade_Zhenbao
	}
	x = 36
	y = 10
	bypass = {
		has_war_with = SOV
	}
	available = {
		NOT = {
			has_completed_focus = PRC_60s_Settle_the_Issue
		}
		NOT = {
			has_completed_focus = PRC_60s_Escalate_to_Global_Conflict
		}
		NOT = {
			has_war_with = SOV
		}
	}
	completion_reward = {
		add_threat = -5
		add_political_power = 50
	}
}
