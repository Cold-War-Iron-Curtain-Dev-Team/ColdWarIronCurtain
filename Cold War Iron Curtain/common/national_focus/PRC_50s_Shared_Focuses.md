focus_tree = {
    id = PRC_National_Focus ### let me keep this out atm - from taiga
	country = {
		factor = 0
		modifier = {
			add = 10

			tag = PRC
		}
	}
	default = no

    #1949.5.23-1960.2.1
##解放全中国线
focus = {    #These fucking focuses are outdated - from Taiga
	id = PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign
	icon = GFX_PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign
	cost = 3.6
	x = 10
	y = 4
    #allow_branch = {
    #    NOT = {
    #        check_variable = {
	#			var = PRC_focus_tree_var
	#			value = 0
	#			compare = not_equals
	#		}
    #    }
    #}
	available = {

	}
	cancelable = no
	mutually_exclusive = {
		focus = PRC_50s_Accept_Using_The_Yangtze_as_A_Partition
	}
	completion_reward = {
		custom_effect_tooltip = PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign_tt
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Accept_Using_The_Yangtze_as_A_Partition
	icon = GFX_PRC_50s_Accept_Using_The_Yangtze_as_A_Partition
	cost = 3.6
	x = 2
	y = 0
	relative_position_id = PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
        }
    }
	available = {

	}
	mutually_exclusive = {
		focus = PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign
	}
	completion_reward = {
		custom_effect_tooltip = PRC_50s_Accept_Using_The_Yangtze_as_A_Partition_tt
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Liberate_The_Whole_of_China
	icon = GFX_PRC_50s_Liberate_The_Whole_of_China
	cost = 1
	x = 1
	y = 1
	relative_position_id = PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign
	prerequisite = {
		focus = PRC_50s_Launch_The_Crossing_Yangtze_River_Campaign
	}
	cancelable = no
	select_effect = {
	}
	#bypass = {
	#    has_global_flag = CCW_Over
	#}
	available = {
        OR = {
            #count_triggers = {
            #    amount = 8
            #    controls_state = 620
            #    controls_state = 1792
            #    controls_state = 1785
            #    controls_state = 596
            #    controls_state = 174
            #    controls_state = 613
            #    controls_state = 598
            #    controls_state = 1573
            #    controls_state = 606
            #    controls_state = 621
            #    controls_state = 622
            #    controls_state = 1786
            #}
            CHI = { num_of_controlled_states < 40 }
            custom_trigger_tooltip = { tooltip = PRC_50s_Liberate_The_Whole_of_China_availability_tt NOT = {
                has_global_flag = roc_stalled_ccp
            } }
        }
	}
	cancel_if_invalid = yes
	completion_reward = {
        add_political_power = 10
        add_war_support = 0.025
        hidden_effect = {
            if = {
                limit = {
                    has_idea = PRC_50s_People_s_War_of_Liberation
                }
                remove_ideas = PRC_50s_People_s_War_of_Liberation
                add_timed_idea = {
                    idea = PRC_50s_People_s_War_of_Liberation
                    days = 320
                }
            }
            else_if = {
                limit = {
                    has_idea = PRC_50s_People_s_War_of_Liberation_1
                }
                remove_ideas = PRC_50s_People_s_War_of_Liberation_1
                add_timed_idea = {
                    idea = PRC_50s_People_s_War_of_Liberation_1
                    days = 320
                }
            }
        }
		custom_effect_tooltip = PRC_50s_Liberate_The_Whole_of_China_effects_tt
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Launch_The_Chamdo_Battle
	icon = GFX_PRC_50s_Launch_The_Chamdo_Battle
	cost = 2
	x = -6
	y = 1
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Liberate_The_Whole_of_China
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Launch_The_Chamdo_Battle_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_Launch_The_Chamdo_Battle_availability_tt2 has_global_flag = ROC_taiwan }
	}
	bypass = {
		OR = {
			has_global_flag = TIB_Seventeen_Point_Signed
			NOT = { country_exists = TIB }
			TIB = { is_subject_of = PRC }
		}
	}
	completion_reward = {
        declare_war_on = {
            target = TIB
            type = annex_everything
        }
        set_country_flag = Tibet_Invasion_1
		#activate_mission = The_Invasion_of_Tibet
		RAJ = {
			country_event = PRC_TIBETAN.10
		}
        hidden_effect = {
            322 = { set_demilitarized_zone = yes }
            1361 = { set_demilitarized_zone = yes }
            1548 = { set_demilitarized_zone = yes }
        }
		#start_border_war = {
		#	change_state_after_war = no
		#	combat_width = 80 #
		#	#minimum_duration_in_days = 18
		#	attacker = {
		#		state = 1557
		#		num_provinces = 3
		#		modifier = 1
		#		on_win = PRC_50s_Rework_event.41
        #        on_lose = PRC_Tibet.5
		#	}
		#	defender = {
		#		state = 867
		#		num_provinces = 3
		#		modifier = 0.1
		#	}
		#}
	}
	ai_will_do = {
		factor = 1000
        modifier = {
            factor = 0
            date < 1950.9.27
        }
	}
}
focus = {
	id = PRC_50s_Trust_in_Gaxag
	icon = GFX_PRC_50s_Trust_in_Gaxag
	cost = 3
	x = -7
	y = 2
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Launch_The_Chamdo_Battle
	}
	mutually_exclusive = {
		focus = PRC_50s_Trust_in_The_Communist_Party_of_Tibet
	}
	available = {
		TIB = {
            OR = {
                has_cosmetic_tag = TIB_China
                is_puppet_of = PRC
            }
		}
	}
	completion_reward = {
		add_stability = 0.025
		TIB = {
			add_stability = 0.05
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Send_Aid_to_Tibet
	icon = GFX_PRC_50s_Send_Aid_to_Tibet
	cost = 3
	x = -8
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Trust_in_Gaxag
	}
	available = {
        TIB = {
			is_puppet_of = PRC
		}
		custom_trigger_tooltip = { tooltip = PRC_50s_tibet_aid_ready_tt country_exists = TIB NOT = { has_war_with = TIB } }
	}
	completion_reward = {
		if = {
			limit = { country_exists = TIB NOT = { has_war_with = TIB } NOT = { has_country_flag = PRC_50s_tib_aid_sent } }
			set_country_flag = PRC_50s_tib_aid_sent
			TIB = { country_event = { id = PRC_50s_Rework_event.301 } }
		}
	}
	ai_will_do = {
		factor = 1
	}
	bypass = {
		NOT = { country_exists = TIB }
	}
}
focus = {
	id = PRC_50s_Trust_in_The_Communist_Party_of_Tibet
	icon = GFX_PRC_50s_Trust_in_The_Communist_Party_of_Tibet
	cost = 3
	x = -5
	y = 2
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Launch_The_Chamdo_Battle
	}
	mutually_exclusive = {
		focus = PRC_50s_Trust_in_Gaxag
	}
	available = {
		TIB = {
			is_puppet_of = PRC
		}
        always = no
	}
	completion_reward = {
        custom_effect_tooltip = THIS_IS_WIP_TT
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Grant_Limited_Autonomy_to_Tibet
	icon = GFX_PRC_50s_Grant_Limited_Autonomy_to_Tibet
	cost = 3
	x = -4
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Trust_in_The_Communist_Party_of_Tibet
	}
	available = {
		always = no
	}
	completion_reward = {
        custom_effect_tooltip = THIS_IS_WIP_TT
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_The_Tibet_Working_Committee
	icon = GFX_PRC_50s_Establish_The_Tibet_Working_Committee
	cost = 3
	x = -7
	y = 4
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Send_Aid_to_Tibet
		focus = PRC_50s_Grant_Limited_Autonomy_to_Tibet
	}
	available = {
	}
	completion_reward = {
		TIB = {
			add_stability = 0.05
			add_political_power = 100
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Incorporate_CPT_into_CPC
	icon = GFX_PRC_50s_Incorporate_CPT_into_CPC
	cost = 3
	x = -5
	y = 4
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Send_Aid_to_Tibet
		focus = PRC_50s_Grant_Limited_Autonomy_to_Tibet
	}
	available = {
		country_exists = TIB
		TIB = { is_puppet_of = PRC }
	}
	completion_reward = {
		if = {
			limit = { country_exists = TIB TIB = { is_puppet_of = PRC } }
			TIB = {
				capital_scope = {
					if = {
						limit = { is_owned_by = TIB is_controlled_by = TIB NOT = { development_level_five_check = yes } }
						set_temp_variable = { development_progress_change = 10 }
						cwic_add_development_progress = yes
					}
				}
			}
		}
	}
	ai_will_do = {
		factor = 1
	}
	bypass = {
		OR = { NOT = { country_exists = TIB } NOT = { TIB = { is_puppet_of = PRC } } }
	}
}
focus = {
	id = PRC_50s_The_Last_Bastion_of_The_Kuomintang
	icon = GFX_PRC_50s_The_Last_Bastion_of_The_Kuomintang
	cost = 2
	x = 0
	y = 1
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Liberate_The_Whole_of_China
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_The_Last_Bastion_of_The_Kuomintang_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_The_Last_Bastion_of_The_Kuomintang_availability_tt2 has_global_flag = ROC_taiwan }
	}
	completion_reward = {
		add_timed_idea = {
			idea = PRC_50s_attack_kmt
			days = 150
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Request_for_Naval_Assistance_from_The_USSR
	icon = GFX_PRC_50s_Request_for_Naval_Assistance_from_The_USSR
	cost = 2
	x = -1
	y = 2
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_The_Last_Bastion_of_The_Kuomintang
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Request_for_Naval_Assistance_from_The_USSR_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_Request_for_Naval_Assistance_from_The_USSR_availability_tt2 has_global_flag = ROC_taiwan }
	}
	completion_reward = {
		SOV = {
			country_event = {
				id = PRC_50s_Rework_event.3
			}
		}
        set_country_flag = {
            flag = PRC_prepare_for_Taiwan_liberation
            days = 30
            value = 1
        }
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Prepare_Ships_for_Landing
	icon = GFX_PRC_50s_Prepare_Ships_for_Landing
	cost = 2
	x = 1
	y = 2
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_The_Last_Bastion_of_The_Kuomintang
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Prepare_Ships_for_Landing_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_Prepare_Ships_for_Landing_availability_tt2 has_global_flag = ROC_taiwan }
	}
	completion_reward = {
		add_equipment_to_stockpile = {
			type = convoy_1
			amount = 50
		}
        set_country_flag = {
            flag = PRC_prepare_for_Taiwan_liberation
            days = 30
            value = 1
        }
	}
    ai_will_do = {
        factor = 1
    }
}
focus = {
	id = PRC_50s_Launch_The_Taiwan_Campaign
	icon = GFX_PRC_50s_Launch_The_Taiwan_Campaign
	cost = 2
	x = 0
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Request_for_Naval_Assistance_from_The_USSR
	}
	prerequisite = {
		focus = PRC_50s_Prepare_Ships_for_Landing
	}
	available = {
        always = no
        custom_trigger_tooltip = { tooltip = PRC_50s_Launch_The_Taiwan_Campaign_availability_tt has_global_flag = CCW_Over }
        custom_trigger_tooltip = { tooltip = PRC_50s_Launch_The_Taiwan_Campaign_availability_tt2 has_global_flag = ROC_taiwan }
		#custom_trigger_tooltip = {
		#	tooltip = prc_50s_No_defeat_at_the_Battle_of_Kinmen
		#}
        custom_trigger_tooltip = { tooltip = PRC_50s_Launch_The_Taiwan_Campaign_availability_tt3 NOT = {
            has_country_flag = PRC_prepare_for_Taiwan_liberation
        } }
	}

	select_effect = {
		hidden_effect = {
			country_event = {
				id = PRC_50s_Rework_event.5
			}
		}
	}
    allow_branch = {
        NOT = { has_country_flag = prc_50s_Failure_of_the_Battle_of_Kinmen_flag }
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = equals
            }

        }
    }
	completion_reward = {
		hidden_effect = {
			if = {
				limit = {
					has_idea = PRC_50s_attack_kmt
				}
				swap_ideas = {
					remove_idea = PRC_50s_attack_kmt
					add_idea = PRC_50s_attack_kmt_2
				}
			}
			else_if = {
				limit = {
					NOT = { has_idea = PRC_50s_attack_kmt }
				}
				add_timed_idea = {
					idea = PRC_50s_attack_kmt_2
					days = 50
				}
			}
		}
		effect_tooltip = {
			swap_ideas = {
				remove_idea = PRC_50s_attack_kmt
				add_idea = PRC_50s_attack_kmt_2
			}
		}
		declare_war_on = { target = CHI type = annex_everything }
	}
	ai_will_do = {
		factor = 1000
	}
}
focus = {
	id = PRC_50s_Strengthen_The_Defence_of_The_Southeast_Coast
	icon = GFX_PRC_50s_Strengthen_The_Defence_of_The_Southeast_Coast
	cost = 3.6
	x = -2
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Request_for_Naval_Assistance_from_The_USSR
	}
	prerequisite = {
		focus = PRC_50s_Prepare_Ships_for_Landing
	}
	allow_branch = {
		has_country_flag = prc_50s_Failure_of_the_Battle_of_Kinmen_flag
	}
	available = {

	}
	completion_reward = {
		595 = {
			add_building_construction = {
				type = air_base
				level = 3
				instant_build = yes
			}
			add_building_construction = {
				type = anti_air_building
				level = 2
				instant_build = yes
			}
			add_building_construction = {
				type = coastal_bunker
				province = {
					all_provinces = yes
					limit_to_coastal = yes
				}
				level = 3
				instant_build = yes
			}
		}
		every_owned_state = {
			limit = {
				OR = {
					state = 592
					state = 596
					state = 1579
					state = 1576
					state = 1575
					state = 1574
				}
			}
			add_building_construction = {
				type = anti_air_building
				level = 1
				instant_build = yes
			}
			add_building_construction = {
				type = coastal_bunker
				province = {
					all_provinces = yes
					limit_to_coastal = yes
				}
				level = 1
				instant_build = yes
			}
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Step_up_Socialist_Propaganda_for_Taiwan
	icon = GFX_PRC_50s_Step_up_Socialist_Propaganda_for_Taiwan
	cost = 3.6
	x = 0
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Request_for_Naval_Assistance_from_The_USSR
	}
	prerequisite = {
		focus = PRC_50s_Prepare_Ships_for_Landing
	}
	available = {
		has_completed_focus = PRC_50s_Send_Spies_to_Infiltrate_Taiwan
		custom_trigger_tooltip = { tooltip = PRC_50s_taiwan_contact_tt country_exists = CHI }
	}
	allow_branch = {
		has_country_flag = prc_50s_Failure_of_the_Battle_of_Kinmen_flag
	}
	completion_reward = {
		if = {
			limit = { country_exists = CHI }
			CHI = {
				add_popularity = {
					ideology = maoism
					popularity = 0.015
				}
			}
			hidden_effect = {
				if = {
					limit = {
						has_idea = PRC_50s_attack_kmt_2_t
					}
					swap_ideas = {
						remove_idea = PRC_50s_attack_kmt_2_t
						add_idea = PRC_50s_attack_kmt_3
					}
				}
				else_if = {
					limit = {
						NOT = { has_idea = PRC_50s_attack_kmt_2_t }
					}
					add_timed_idea = {
						idea = PRC_50s_attack_kmt_3
						days = 50
					}
				}
			}
			effect_tooltip = {
				swap_ideas = {
					remove_idea = PRC_50s_attack_kmt_2_t
					add_idea = PRC_50s_attack_kmt_3
				}
			}
		}
	}
	ai_will_do = {
		base = 10
		modifier = {
			factor = 0
			is_historical_focus_on = yes
		}
	}
	bypass = {
		NOT = { country_exists = CHI }
	}
}
focus = {
	id = PRC_50s_Send_Spies_to_Infiltrate_Taiwan
	icon = GFX_PRC_50s_Send_Spies_to_Infiltrate_Taiwan
	cost = 3.6
	x = 2
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Request_for_Naval_Assistance_from_The_USSR
	}
	prerequisite = {
		focus = PRC_50s_Prepare_Ships_for_Landing
	}
	allow_branch = {
		has_country_flag = prc_50s_Failure_of_the_Battle_of_Kinmen_flag
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_taiwan_contact_tt country_exists = CHI }
	}
	completion_reward = {
		if = {
			limit = { country_exists = CHI }
			hidden_effect = {
				if = {
					limit = {
						has_idea = PRC_50s_attack_kmt
					}
					swap_ideas = {
						remove_idea = PRC_50s_attack_kmt
						add_idea = PRC_50s_attack_kmt_2_t
					}
				}
				else_if = {
					limit = {
						NOT = { has_idea = PRC_50s_attack_kmt }
					}
					add_timed_idea = {
						idea = PRC_50s_attack_kmt_2_t
						days = 50
					}
				}
			}
			effect_tooltip = {
				swap_ideas = {
					remove_idea = PRC_50s_attack_kmt
					add_idea = PRC_50s_attack_kmt_2_t
				}
			}
			if = {
				limit = { 602 = { is_owned_by = ROOT is_controlled_by = ROOT NOT = { development_level_five_check = yes } } }
				602 = {
					set_temp_variable = { development_progress_change = 10 }
					cwic_add_development_progress = yes
				}
			}
		}
	}
	ai_will_do = {
		base = 10
		modifier = {
			factor = 0
			is_historical_focus_on = yes
		}
	}
	bypass = {
		NOT = { country_exists = CHI }
	}
}
focus = {
	id = PRC_50s_Support_for_The_Communist_Party_of_Taiwan
	icon = GFX_PRC_50s_Support_for_The_Communist_Party_of_Taiwan
	cost = 3.6
	x = 0
	y = 4
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Strengthen_The_Defence_of_The_Southeast_Coast
	}
	prerequisite = {
		focus = PRC_50s_Step_up_Socialist_Propaganda_for_Taiwan
	}
	prerequisite = {
		focus = PRC_50s_Send_Spies_to_Infiltrate_Taiwan
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_taiwan_contact_tt country_exists = CHI }
	}
	completion_reward = {
		if = {
			limit = { country_exists = CHI }
			CHI = {
				add_popularity = {
					ideology = maoism
					popularity = 0.035
				}
			}
			country_event = {
				id = PRC_50s_Rework_event.4
			}
		}
	}
	ai_will_do = {
		base = 10
		modifier = {
			factor = 0
			is_historical_focus_on = yes
		}
	}
	bypass = {
		NOT = { country_exists = CHI }
	}
}
focus = {
	id = PRC_50s_Promote_The_Peaceful_Liberation_of_Sinkiang
	icon = GFX_PRC_50s_Promote_The_Peaceful_Liberation_of_Sinkiang
	cost = 3.4
	x = 6
	y = 1
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Liberate_The_Whole_of_China
	}
	available = {
	}
	bypass = {
		has_full_control_of_state = 617
        has_full_control_of_state = 287
        has_full_control_of_state = 619
        has_full_control_of_state = 1865
        has_full_control_of_state = 1866
        has_full_control_of_state = 1867
        has_full_control_of_state = 1868
        has_full_control_of_state = 1869
        has_full_control_of_state = 1870
        has_full_control_of_state = 1871
	}
	completion_reward = {
        add_political_power = 50
        unlock_decision_tooltip = PRC_Contact_the_three_district_government
	}
	ai_will_do = {
		factor = 1000
        modifier = {
            factor = 0
            date < 1949.7.01
        }
	}
}
focus = {
	id = PRC_50s_Retain_Three_Regions_Revolution_Government
	icon = GFX_PRC_50s_Retain_Three_Regions_Revolution_Government
	cost = 2
	x = 7
	y = 2
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Promote_The_Peaceful_Liberation_of_Sinkiang
	}
	mutually_exclusive = {
		focus = PRC_50s_Integrate_Three_Regions_Revolution_Government
	}
	available = {
        country_exists = SIK
        is_neighbor_of = SIK
		OR = {
			custom_trigger_tooltip = { tooltip = PRC_50s_Retain_Three_Regions_Revolution_Government_availability_tt2 has_country_flag = PRC_Contact_the_three_district_government }
			custom_trigger_tooltip = { tooltip = PRC_50s_Retain_Three_Regions_Revolution_Government_availability_tt has_global_flag = PRC_Victory }
		}
        has_completed_focus = PRC_50s_Found_The_People_s_Republic_of_China
		NOT = { has_war_with = SIK }
	}
	completion_reward = {
		if = {
			limit = { country_exists = SIK NOT = { has_war_with = SIK } is_neighbor_of = SIK }
			add_political_power = 50
			set_temp_variable = { temp_x = 11450 }
			#PRC_50s_gain_money_tt = yes
	        PRC = {
				set_autonomy = {
	                target = SIK
	                autonomous_state = autonomy_China_Local_Government
	            }
			}
	        #PRC_Seypidin_Eziz = { set_nationality = SIK }
	        SIK = {
	            set_capital = {
	                state = 617
	                remember_old_capital = no
	            }
	            add_country_leader_role = {
					character = PRC_Seypidin_Eziz
					promote_leader = yes
					country_leader = {
						ideology = mao_zedong_thought
						expire = "2003.11.14.1"
						traits = {

						}
					}
				}
	            transfer_state = 617
	            transfer_state = 1867
	            transfer_state = 1866
	            transfer_state = 1868
	            transfer_state = 1869
	            transfer_state = 1870
	            transfer_state = 619
	            transfer_state = 1871
	            transfer_state = 287
	            transfer_state = 1865
	            transfer_state = 873
	            set_cosmetic_tag = SIK_PRC_liberation
	        }
	        hidden_effect = {
	            SIK = {
	                set_popularities = {
	                    communism = 27
	                    islamism = 10
	                    radical_shiaism = 1
	                    Salafism = 3
	                    maoism = 59
	                }
	            }
	        }
	        clr_country_flag = PRC_Contact_the_three_district_government
		}
	}
	ai_will_do = {
		factor = 0
        #modifier = {
        #    factor = 0
        #    is_historical_focus_on = yes
        #}
	}
	bypass = {
		OR = { NOT = { country_exists = SIK } NOT = { is_neighbor_of = SIK } }
	}
}
focus = {
	id = PRC_50s_Integrate_Three_Regions_Revolution_Government
	icon = GFX_PRC_50s_Integrate_Three_Regions_Revolution_Government
	cost = 2
	x = 5
	y = 2
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Promote_The_Peaceful_Liberation_of_Sinkiang
	}
	mutually_exclusive = {
		focus = PRC_50s_Retain_Three_Regions_Revolution_Government
	}
	available = {
        country_exists = SIK
		is_neighbor_of = SIK
		OR = {
			custom_trigger_tooltip = { tooltip = PRC_50s_Integrate_Three_Regions_Revolution_Government_availability_tt2 has_country_flag = PRC_Contact_the_three_district_government }
			custom_trigger_tooltip = { tooltip = PRC_50s_Integrate_Three_Regions_Revolution_Government_availability_tt has_global_flag = PRC_Victory }
		}
        has_completed_focus = PRC_50s_Found_The_People_s_Republic_of_China
		NOT = { has_war_with = SIK }
	}
    bypass = {
		OR = { NOT = { country_exists = SIK } NOT = { is_neighbor_of = SIK } }
	}
	completion_reward = {
		if = {
			limit = { country_exists = SIK NOT = { has_war_with = SIK } is_neighbor_of = SIK }
			annex_country = {
				target = SIK
				transfer_troops = yes
			}
	        add_political_power = -50
			every_state = {
				limit = {
					OR = {
	                    state = 1864
	                    state = 1878
	                    state = 618
	                    state = 617
	                    state = 1867
	                    state = 1865
	                    state = 1866
	                    state = 1867
	                    state = 1868
	                    state = 287
	                    state = 1869
	                    state = 1870
	                    state = 619
	                    state = 1871
	                    state = 873
					}
				}
				add_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_1 }
			}
	        clr_country_flag = PRC_Contact_the_three_district_government
			if = {
				limit = { 617 = { is_owned_by = ROOT is_controlled_by = ROOT NOT = { development_level_five_check = yes } } }
				617 = {
					set_temp_variable = { development_progress_change = 15 }
					cwic_add_development_progress = yes
				}
			}
			else_if = {
				limit = { 619 = { is_owned_by = ROOT is_controlled_by = ROOT NOT = { development_level_five_check = yes } } }
				619 = {
					set_temp_variable = { development_progress_change = 15 }
					cwic_add_development_progress = yes
				}
			}
		}
	}
	ai_will_do = {
		factor = 1000
	}
}
focus = {
	id = PRC_50s_Establish_Production_And_Construction_Corps_of_Xinjiang
	icon = GFX_PRC_50s_Establish_Production_And_Construction_Corps_of_Xinjiang
	cost = 5
	x = 5
	y = 3
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Integrate_Three_Regions_Revolution_Government
	}
	available = {
        date > 1954.09.12
	}
	completion_reward = {
        every_state = {
			limit = {
				OR = {
					state = 1864
                    state = 1878
                    state = 618
                    state = 617
                    state = 1867
                    state = 1865
                    state = 1866
                    state = 1867
                    state = 1868
                    state = 287
                    state = 1869
                    state = 1870
                    state = 619
                    state = 1871
                    state = 873
				}
			}
            if = { limit = { has_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_1 } } remove_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_1 } }
			add_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_2 }
		}
		add_stability = 0.025
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Purge_Separatists_among_Ethnic_Minorities
	icon = GFX_PRC_50s_Purge_Separatists_among_Ethnic_Minorities
	cost = 5
	x = 4
	y = 4
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Establish_Production_And_Construction_Corps_of_Xinjiang
	}
	available = {
        date > 1957.06.08
	}
	completion_reward = {
        every_state = {
			limit = {
				OR = {
					state = 1864
                    state = 1878
                    state = 618
                    state = 617
                    state = 1867
                    state = 1865
                    state = 1866
                    state = 1867
                    state = 1868
                    state = 287
                    state = 1869
                    state = 1870
                    state = 619
                    state = 1871
                    state = 873
				}
			}
            if = { limit = { has_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_2 } } remove_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_2 } }
			add_dynamic_modifier = { modifier = PRC_Xinjiang_Separatists_3 }
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Transform_Uighur_Mosque
	icon = GFX_PRC_50s_Transform_Uighur_Mosque
	cost = 5
	x = 6
	y = 4
	relative_position_id = PRC_50s_Liberate_The_Whole_of_China
	prerequisite = {
		focus = PRC_50s_Establish_Production_And_Construction_Corps_of_Xinjiang
	}
	available = {
        date > 1957.06.08
	}
	completion_reward = {
		add_stability = 0.025
		random_owned_state = {
			limit = {
				OR = {
					state = 1864
                    state = 1878
                    state = 618
                    state = 617
                    state = 1867
                    state = 1865
                    state = 1866
                    state = 1867
                    state = 1868
                    state = 287
                    state = 1869
                    state = 1870
                    state = 619
                    state = 1871
                    #state = 873
				}
			}
			add_building_construction = {
				type = industrial_complex
				level = 1
				instant_build = yes
			}
		}
	}
    ai_will_do = {
		factor = 1
	}
}
##解放全中国线






##建国线
focus = {
	id = PRC_50s_Unite_The_National_Bourgeoisie
	icon = GFX_PRC_50s_Unite_The_National_Bourgeoisie
	cost = 3
	x = 8
	y = 10
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = not_equals
            }
        }
    }
	completion_reward = {
		#hidden_effect = {
		#	country_event = {
		#		id = PRC_50s_Rework_event.18
		#		days = 20
		#	}
		#	country_event = {
		#		id = PRC_50s_Rework_event.62
		#		days = 70
		#		random = 10
		#	}
		#	country_event = {
		#		id = PRC_50s_Rework_event.63
		#		days = 70
		#		random = 40
		#	}
		#}

		set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = 15 }
        set_temp_variable = { temp_opinion = 5 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 7 }
        set_temp_variable = { temp_weight = -25 }
        set_temp_variable = { temp_opinion = -40 }
        PRC_class_status_change = yes

		#set_temp_variable = { temp_v = 2 }
		#PRC_50s_gain_money_tt = yes

		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Prepare_for_the_First_CPPCC
	icon = GFX_PRC_50s_Prepare_for_the_First_CPPCC
	cost = 3
	x = -1
	y = 1
    relative_position_id = PRC_50s_Unite_The_National_Bourgeoisie
    prerequisite = {
		focus = PRC_50s_Unite_The_National_Bourgeoisie
	}
	available = {
	}
	completion_reward = {
        add_political_power = 50

        set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = 5 }
        set_temp_variable = { temp_opinion = 5 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 10 }
        set_temp_variable = { temp_weight = 5 }
        set_temp_variable = { temp_opinion = 5 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 9 }
        set_temp_variable = { temp_weight = 5 }
        set_temp_variable = { temp_opinion = 5 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Production_Assurance_of_Newly_Receiving_Enterprises
	icon = GFX_PRC_50s_Production_Assurance_of_Newly_Receiving_Enterprises
	cost = 4
	x = 1
	y = 1
    relative_position_id = PRC_50s_Unite_The_National_Bourgeoisie
    prerequisite = {
		focus = PRC_50s_Unite_The_National_Bourgeoisie
	}
	available = {
	}
	completion_reward = {
        PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes

        set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = 3 }
        set_temp_variable = { temp_opinion = 4 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = 20 }
        set_temp_variable = { temp_opinion = 6 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Foundation_of_the_People_s_Republic_of_China
	icon = GFX_PRC_50s_Found_The_People_s_Republic_of_China
	cost = 12
	x = 0
	y = 2
    relative_position_id = PRC_50s_Unite_The_National_Bourgeoisie
    prerequisite = {
		focus = PRC_50s_Prepare_for_the_First_CPPCC
	}
    prerequisite = {
		focus = PRC_50s_Production_Assurance_of_Newly_Receiving_Enterprises
	}
    select_effect = {
        country_event = {
            id = PRC_50s_Rework_event.11
            days = 60
        }
    }
	available = {
		has_completed_focus = PRC_50s_Promote_The_Peaceful_Liberation_of_Sinkiang
	}
	completion_reward = {
        set_cosmetic_tag = PRC_1

        country_event = { id = PRC_50s_Rework_event.12 }

        add_political_power = 100

        set_country_flag = PRC_Founding_of_New_China_flag
		set_variable = { PRC_49_60_focus_var = 1 }
        mark_focus_tree_layout_dirty = yes

		set_country_flag = PRC_The_Road_to_Socialism_flag
        set_variable = { PRC_Consolidation_of_the_Regime_and_Social_Transformation_gui_var = 0 }
        unlock_decision_category_tooltip = PRC_50s_The_Road_to_Socialism_categories

        set_variable = { PRC_transitional_period_policy_preference = 0 }
        PRC_transitional_period_policy_preference_update = yes
		#PRC_Pop_Unlock_effect = yes
        hidden_effect = {
            drop_cosmetic_tag = yes
            news_event = { id = news.1005 }
            country_event = {
                id = PRC_50s_Rework_event.39
                days = 97
            }
            country_event = {
				id = PRC_50s_Rework_event.52
				days = 2
			}
            country_event = {
				id = PRC_50s_Rework_event.53
				days = 56
			}
            country_event = {
				id = PRC_50s_Rework_event.75
				days = 56
			}
            unlock_national_focus = PRC_50s_Found_The_People_s_Republic_of_China
        }
		custom_effect_tooltip = PRC_50s_Foundation_of_the_People_s_Republic_of_China_effects_tt
	}
	ai_will_do = {
		factor = 1
	}
}
##建国线




##国内恢复与社会主义改造
focus = {
	id = PRC_50s_Found_The_People_s_Republic_of_China
	icon = GFX_PRC_50s_Found_The_People_s_Republic_of_China
	cost = 4
	x = 47
	y = 3
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_foundation_ready_tt has_country_flag = PRC_Founding_of_New_China_flag }
	}
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 1
                compare = not_equals
            }
        }
    }
	completion_reward = {
		capital_scope = {
			if = {
				limit = { is_owned_by = ROOT is_controlled_by = ROOT NOT = { development_level_five_check = yes } }
				set_temp_variable = { development_progress_change = 10 }
				cwic_add_development_progress = yes
			}
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Heal_The_Wounds_of_War
	icon = GFX_PRC_50s_Heal_The_Wounds_of_War
	cost = 4
	x = -3
	y = 1
	relative_position_id = PRC_50s_Found_The_People_s_Republic_of_China
	prerequisite = {
		focus = PRC_50s_Found_The_People_s_Republic_of_China
	}
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 1
                compare = not_equals
            }
        }
    }
	completion_reward = {
        add_ideas = low_economic_mobilisation
        set_country_flag = {
            flag = PRC_NER_DM_flag
            days = 1200
            value = 1
        }
        effect_tooltip = {
            add_timed_idea = {
                idea = PRC_50s_National_Economic_Recovery_1
                days = 1200
            }
        }
        hidden_effect = {
            set_variable = {
                PRC_NER_consumer_goods_factor = 0.05
            }
            set_variable = {
                PRC_NER_industry_repair_factor = 0.75
            }
            set_variable = {
                PRC_NER_production_factory_start_efficiency_factor = 0
            }
            set_variable = {
                PRC_NER_production_factory_efficiency_gain_factor = 0
            }
            set_variable = {
                PRC_NER_production_speed_agri_industrial_complex_factor = 0
            }
            set_variable = {
                PRC_NER_production_speed_industrial_complex_factor = 0
            }
            set_variable = {
                PRC_NER_production_speed_infrastructure_factor = 0
            }
            set_variable = {
                PRC_NER_production_speed_rail_way_factor = 0
            }
            set_variable = {
                PRC_NER_production_speed_fossil_fuel_powerplant_factor = 0
            }
            if = { limit = { has_dynamic_modifier = { modifier = food_negative_in_capital } } remove_dynamic_modifier = { modifier = food_negative_in_capital } }
            add_dynamic_modifier = {
                modifier = PRC_50s_National_Economic_Recovery
                days = 1200
            }
            add_dynamic_modifier = {
                modifier = food_negative_in_capital
            }
        }
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1950.01.20
        }
	}
}
focus = {
	id = PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries
	icon = GFX_PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries
	cost = 3
	x = -11
	y = 1
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Heal_The_Wounds_of_War
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries_availability_tt2 has_global_flag = ROC_taiwan }
	}
	completion_reward = {
        custom_effect_tooltip = PRC_unlock_Suppress_Counterrevolutionaries_decision_category
        add_to_array = { PRC_Consolidation_of_the_Regime_and_Social_Transformation_gui_array = 1 }
        hidden_effect = {
            PRC_Suppress_Counterrevolutionaries_startup = yes
        }
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1950.02.28
        }
	}
}
focus = {
	id = PRC_50s_Retain_Old_KMT_Administrative_officials
	icon = GFX_PRC_50s_Retain_Old_KMT_Administrative_officials
	cost = 5
	x = -6
	y = 1
	relative_position_id = PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries
	prerequisite = {
		focus = PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries
	}
	available = {

	}
	completion_reward = {
        PRC_50s_administration_integration_in = yes
		add_political_power = 50
		add_stability = 0.02
		add_popularity = {
			ideology = neutrality
			popularity = 0.05
		}

        subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Abolish_Imperialist_Political_Privilege
	icon = GFX_PRC_50s_Abolish_Imperialist_Political_Privilege
	cost = 4
	x = -3
	y = 1
	relative_position_id = PRC_50s_Retain_Old_KMT_Administrative_officials
	prerequisite = {
		focus = PRC_50s_Retain_Old_KMT_Administrative_officials
	}
	available = {

	}
	completion_reward = {
		PRC_50s_Imperialist_forces_swap = yes
		add_political_power = 50
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Cadre_Crash_School
	icon = GFX_PRC_50s_Cadre_Crash_School
	cost = 5
	x = 0
	y = 1
	relative_position_id = PRC_50s_Retain_Old_KMT_Administrative_officials
	prerequisite = {
		focus = PRC_50s_Retain_Old_KMT_Administrative_officials
	}
	available = {

	}
	completion_reward = {
		PRC_50s_administration_integration_in = yes
		add_political_power = -50
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Arrange_for_Cadres_to_Go_South
	icon = GFX_PRC_50s_Arrange_for_Cadres_to_Go_South
	cost = 5
	x = 2
	y = 1
	relative_position_id = PRC_50s_Retain_Old_KMT_Administrative_officials
	prerequisite = {
		focus = PRC_50s_Retain_Old_KMT_Administrative_officials
	}
	available = {

	}
	completion_reward = {
		PRC_50s_administration_integration_in = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Confiscate_Imperialist_Property
	icon = GFX_PRC_50s_Confiscate_Imperialist_Property
	cost = 4
	x = -21
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Imperialist_Political_Privilege
	}
	available = {

	}
	completion_reward = {
		PRC_50s_Imperialist_forces_swap = yes
		random_owned_state = {
			limit = {
				free_building_slots = {
					building = industrial_complex
					size > 1
					include_locked = no
				}
			}
			add_building_construction = {
				type = industrial_complex
				level = 1
				instant_build = yes
			}
		}
		random_owned_state = {
			limit = {
				free_building_slots = {
					building = synthetic_refinery
					size > 1
					include_locked = no
				}
			}
			add_building_construction = {
				type = synthetic_refinery
				level = 2
				instant_build = yes
			}
		}
		random_owned_state = {
			limit = {
				free_building_slots = {
					building = dockyard
					size > 0
					include_locked = no
				}
				is_coastal = yes
			}
			add_building_construction = {
				type = dockyard
				level = 1
				instant_build = yes
			}
		}
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Manage_Foreign_Media_System
	icon = GFX_PRC_50s_Manage_Foreign_Media_System
	cost = 4
	x = -19
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Imperialist_Political_Privilege
	}
	prerequisite = {
		focus = PRC_50s_Cadre_Crash_School
	}
	available = {

	}
	completion_reward = {
		PRC_50s_Imperialist_forces_swap = yes

		set_temp_variable = { policy_target_temp = 1 }
		swap_media_ideas = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Reclaim_Foreign_Funding_Agencies
	icon = GFX_PRC_50s_Reclaim_Foreign_Funding_Agencies
	cost = 4
	x = -22
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Confiscate_Imperialist_Property
	}
	available = {

	}
	completion_reward = {
		PRC_50s_Imperialist_forces_swap = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Catholic_Patriotic_Rehabilitation_Movement
	icon = GFX_PRC_50s_Catholic_Patriotic_Rehabilitation_Movement
	cost = 5
	x = -20
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Confiscate_Imperialist_Property
	}
	prerequisite = {
		focus = PRC_50s_Manage_Foreign_Media_System
	}
	available = {

	}
	completion_reward = {
		add_political_power = 100
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Campaign_to_Eliminate_Counterrevolutionaries
	icon = GFX_PRC_50s_Campaign_to_Eliminate_Counterrevolutionaries
	cost = 5
	x = -21
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Reclaim_Foreign_Funding_Agencies
	}
	prerequisite = {
		focus = PRC_50s_Catholic_Patriotic_Rehabilitation_Movement
	}
	available = {
        date > 1955.07.01
	}
	completion_reward = {
		country_event = {
			id = PRC_50s_Rework_event.6
			days = 10
		}

        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Literacy_Movement
	icon = GFX_PRC_50s_Literacy_Movement
	cost = 4
	x = -19
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Catholic_Patriotic_Rehabilitation_Movement
	}
	available = {

	}
	completion_reward = {
		country_event = PRC_50s_Rework_event.163
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Purify_The_Party_Rank
	icon = GFX_PRC_50s_Purify_The_Party_Rank
	cost = 5
	x = 1
	y = 2
	relative_position_id = PRC_50s_Retain_Old_KMT_Administrative_officials
	prerequisite = {
		focus = PRC_50s_Cadre_Crash_School
	}
	prerequisite = {
		focus = PRC_50s_Arrange_for_Cadres_to_Go_South
	}
	available = {

	}
	completion_reward = {
		add_timed_idea = {
			idea = PRC_50s_Purify_The_Party_Rank
			days = 365
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Transforming_Old_Bureaucrats
	icon = GFX_PRC_50s_Transforming_Old_Bureaucrats
	cost = 5
	x = -17
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Purify_The_Party_Rank
	}
	mutually_exclusive = {
		focus = PRC_50s_Promote_Officials_of_Peasant_Origin
	}
	available = {

	}
	completion_reward = {
        subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 9
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

		PRC_50s_administration_integration_in = yes
		add_political_power = -25
		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Promote_Officials_of_Peasant_Origin
	icon = GFX_PRC_50s_Promote_Officials_of_Peasant_Origin
	cost = 5
	x = -15
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Purify_The_Party_Rank
	}
	mutually_exclusive = {
		focus = PRC_50s_Transforming_Old_Bureaucrats
	}
	available = {

	}
	completion_reward = {
        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = -0.5 }
        PRC_CCCPC_leaders_influence_update = yes
		add_political_power = 50
		add_popularity = {
			ideology = ROOT
			popularity = 0.04
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Introduce_System_Linking_Salary_to_Rank
	icon = GFX_PRC_50s_Introduce_System_Linking_Salary_to_Rank
	cost = 5
	x = -17
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Transforming_Old_Bureaucrats
		focus = PRC_50s_Promote_Officials_of_Peasant_Origin
	}
	mutually_exclusive = {
		focus = PRC_50s_Continue_Ration_System
	}
	available = {

	}
	completion_reward = {
		PRC_50s_administration_integration_in = yes
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { corruption_change_temp = -0.02 }
		cwic_change_corruption = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Continue_Ration_System
	icon = GFX_PRC_50s_Continue_Ration_System
	cost = 5
	x = -15
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Transforming_Old_Bureaucrats
		focus = PRC_50s_Promote_Officials_of_Peasant_Origin
	}
	mutually_exclusive = {
		focus = PRC_50s_Introduce_System_Linking_Salary_to_Rank
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = -5 }
		PRC_CCCPC_leaders_influence_update = yes
		if = {
			limit = { check_variable = { welfare_level_value < 20 } }
			increase_welfare_rate = yes
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Abolish_Backward_Customs
	icon = GFX_PRC_50s_Abolish_Backward_Customs
	cost = 5
	x = -10
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_The_Campaign_to_Suppress_Counterrevolutionaries
	}
	available = {

	}
	completion_reward = {
		add_political_power = 25
		add_stability = 0.01
        add_timed_idea = {
            idea = PRC_50s_Transform_Social_Customs
            days = 650
        }
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Consolidate_Urban_and_Rural_Party_Organisations
	icon = GFX_PRC_50s_Consolidate_Urban_and_Rural_Party_Organisations
	cost = 5
	x = -12
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Backward_Customs
	}
	available = {

	}
	completion_reward = {
        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
		add_timed_idea = { idea = PRC_50s_Urban_and_Rural_Party_Organisations days = 540 }
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Improve_The_Status_of_Workers
	icon = GFX_PRC_50s_Improve_The_Status_of_Workers
	cost = 5
	x = -10
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Backward_Customs
	}
	available = {

	}
	completion_reward = {
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = 5 }
        set_temp_variable = { temp_opinion = 5 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = 11 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
		if = {
			limit = { check_variable = { current_workers_policy < 4 } }
			set_temp_variable = { policy_target_temp = 4 }
			swap_workers_ideas = yes
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Transform_Intellectuals
	icon = GFX_PRC_50s_Transform_Intellectuals
	cost = 5
	x = -8
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Backward_Customs
	}
	available = {

	}
	completion_reward = {
		add_timed_idea = { idea = PRC_50s_New_Intellectuals days = 540 }
        set_temp_variable = { temp_class = 10 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes


        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 13
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Find_out_The_Class_Composition_of_Urban_Residents
	icon = GFX_PRC_50s_Find_out_The_Class_Composition_of_Urban_Residents
	cost = 5
	x = -11
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Consolidate_Urban_and_Rural_Party_Organisations
	}
	prerequisite = {
		focus = PRC_50s_Improve_The_Status_of_Workers
	}
	available = {

	}
	completion_reward = {
		add_manpower = -14567
		add_stability = 0.025
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Social_Education_Movement
	icon = GFX_PRC_50s_Social_Education_Movement
	cost = 5
	x = -13
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Find_out_The_Class_Composition_of_Urban_Residents
	}
	available = {

	}
	completion_reward = {
		add_timed_idea = {
			idea = PRC_50s_Social_Education_Movement
			days = 365

		}
        set_temp_variable = { temp_class = 10 }
        set_temp_variable = { temp_weight = -3 }
        set_temp_variable = { temp_opinion = -3 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_National_Census
	icon = GFX_PRC_50s_National_Census
	cost = 5
	x = -11
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Find_out_The_Class_Composition_of_Urban_Residents
	}
	available = {

	}
	completion_reward = {
		add_manpower = 7684
		add_stability = 0.01
		country_event = {
			id = PRC_50s_Rework_event.10
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Adopt_The_New_People_s_Constitution
	icon = GFX_PRC_50s_Adopt_The_New_People_s_Constitution
	cost = 5
	x = -13
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Social_Education_Movement
	}
	prerequisite = {
		focus = PRC_50s_National_Census
	}
	available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Adopt_The_New_People_s_Constitution_availability_tt has_country_flag = PRC_50s_Rework_event.67.t }
	}
	completion_reward = {
		add_political_power = 50
		add_ideas = PRC_50s_New_People_s_Constitution
	}
	ai_will_do = {
		factor = 1
	}
}

focus = {
	id = PRC_50s_Conduct_Elections_at_The_Basic_Level
	icon = GFX_PRC_50s_Conduct_Elections_at_The_Basic_Level
	cost = 5
	x = -11
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Social_Education_Movement
	}
	prerequisite = {
		focus = PRC_50s_National_Census
	}
	available = {

	}
	completion_reward = {
		add_stability = 0.01
        add_popularity = {
            ideology = maoism
            popularity = 0.03
        }
        add_popularity = {
            ideology = trotskyism
            popularity = 0.017
        }
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Extend_The_Scope_of_Scrutiny_of_The_Masses
	icon = GFX_PRC_50s_Extend_The_Scope_of_Scrutiny_of_The_Masses
	cost = 5
	x = -9
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Improve_The_Status_of_Workers
	}
	prerequisite = {
		focus = PRC_50s_Transform_Intellectuals
	}
	available = {

	}
	completion_reward = {
		add_manpower = -24563
		add_stability = 0.075
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Classify_Peasant_as_Semi-proletariat
	icon = GFX_PRC_50s_Classify_Peasant_as_Semi-proletariat
	cost = 5
	x = -6
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Backward_Customs
	}
	mutually_exclusive = {
		focus = PRC_50s_Be_Wary_of_Spontaneous_Tendencies_Towards_Capitalism_among_Peasants
	}
	available = {

	}
	completion_reward = {
		subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 10
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
    #hitory
	id = PRC_50s_Be_Wary_of_Spontaneous_Tendencies_Towards_Capitalism_among_Peasants
	icon = GFX_PRC_50s_Be_Wary_of_Spontaneous_Tendencies_Towards_Capitalism_among_Peasants
	cost = 5
	x = -4
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Abolish_Backward_Customs
	}
	mutually_exclusive = {
		focus = PRC_50s_Classify_Peasant_as_Semi-proletariat
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

        set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Negate_Agricultral_Socialism
	icon = GFX_PRC_50s_Negate_Agricultral_Socialism
	cost = 5
	x = -6
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Be_Wary_of_Spontaneous_Tendencies_Towards_Capitalism_among_Peasants
		focus = PRC_50s_Classify_Peasant_as_Semi-proletariat
	}
	mutually_exclusive = {
		focus = PRC_50s_Support_The_Agricultural_Cooperative_Economy
	}
	available = {

	}
	completion_reward = {
		subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 10
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
    #hitory
	id = PRC_50s_Support_The_Agricultural_Cooperative_Economy
	icon = GFX_PRC_50s_Support_The_Agricultural_Cooperative_Economy
	cost = 5
	x = -4
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Be_Wary_of_Spontaneous_Tendencies_Towards_Capitalism_among_Peasants
		focus = PRC_50s_Classify_Peasant_as_Semi-proletariat
	}
	mutually_exclusive = {
		focus = PRC_50s_Negate_Agricultral_Socialism
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Advocate_Independent_Labour_Union
	icon = GFX_PRC_50s_Advocate_Independent_Labour_Union
	cost = 5
	x = -9
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Extend_The_Scope_of_Scrutiny_of_The_Masses
	}
	prerequisite = {
		focus = PRC_50s_Negate_Agricultral_Socialism
		focus = PRC_50s_Support_The_Agricultural_Cooperative_Economy
	}
	mutually_exclusive = {
		focus = PRC_50s_Insist_on_State_Control_of_Labour_Union
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_i = 6 }
		set_temp_variable = { temp_y = 0.1 }
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Insist_on_State_Control_of_Labour_Union
	icon = GFX_PRC_50s_Insist_on_State_Control_of_Labour_Union
	cost = 5
	x = -6
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Extend_The_Scope_of_Scrutiny_of_The_Masses
	}
	prerequisite = {
		focus = PRC_50s_Negate_Agricultral_Socialism
		focus = PRC_50s_Support_The_Agricultural_Cooperative_Economy
	}
	mutually_exclusive = {
		focus = PRC_50s_Advocate_Independent_Labour_Union
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Advocate_Factory_Director_Responsibility_System
	icon = GFX_PRC_50s_Advocate_Factory_Director_Responsibility_System
	cost = 5
	x = -8
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Insist_on_State_Control_of_Labour_Union
	}
	mutually_exclusive = {
		focus = PRC_50s_Adhere_to_The_Party_Committee_Responsibility_System
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Adhere_to_The_Party_Committee_Responsibility_System
	icon = GFX_PRC_50s_Adhere_to_The_Party_Committee_Responsibility_System
	cost = 5
	x = -6
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Insist_on_State_Control_of_Labour_Union
	}
	mutually_exclusive = {
		focus = PRC_50s_Advocate_Factory_Director_Responsibility_System
	}
	available = {

	}
	completion_reward = {
        set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Move_Towards_Socialism
	icon = GFX_PRC_50s_Move_Towards_Socialism
	cost = 3
	x = -12
	y = 7
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Campaign_to_Eliminate_Counterrevolutionaries
	}
	prerequisite = {
		focus = PRC_50s_Literacy_Movement
	}
	prerequisite = {
		focus = PRC_50s_Introduce_System_Linking_Salary_to_Rank
		focus = PRC_50s_Continue_Ration_System
	}
	prerequisite = {
		focus = PRC_50s_Adopt_The_New_People_s_Constitution
	}
	prerequisite = {
		focus = PRC_50s_Conduct_Elections_at_The_Basic_Level
	}
	prerequisite = {
		focus = PRC_50s_Advocate_Factory_Director_Responsibility_System
		focus = PRC_50s_Adhere_to_The_Party_Committee_Responsibility_System
		focus = PRC_50s_Advocate_Independent_Labour_Union
	}
	available = {
		has_completed_focus = PRC_50s_Establish_Socialist_System
date > 1956.08.20
	}
	completion_reward = {
		remove_ideas = PRC_50s_Urban_and_Rural_Party_Organisations
        remove_ideas = PRC_50s_New_Intellectuals
        remove_ideas = PRC_50s_New_People_s_Constitution
        remove_ideas = PRC_Socialist_Economic_Foundation
        add_ideas = PRC_Socialist_System
        country_event = PRC_50s_Rework_event.25
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Boost_Economic_Confidence
	icon = GFX_PRC_50s_Boost_Economic_Confidence
	cost = 5
	x = -0
	y = 1
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Heal_The_Wounds_of_War
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = PRC_50s_Boost_Economic_Confidence_availability_tt
			NOT = { has_global_flag = CCW_Started }
			NOT = { has_war_with = CHI }
		}
	}
	completion_reward = {
        #tot_economic_mobilisation
	    add_ideas = civilian_economy
        add_ideas = limited_exports
        if = {
            limit = {
                OR = {
                    NOT = {
                        has_completed_focus = PRC_50s_Heal_The_Wounds_of_War
                    }
                    has_country_flag = PRC_NER_DM_flag
                }
            }
            effect_tooltip = {
                swap_ideas = {
                    remove_idea = PRC_50s_National_Economic_Recovery_2
                    add_idea = PRC_50s_National_Economic_Recovery_3
                }
            }
            add_to_variable = {
                PRC_NER_consumer_goods_factor = 0.05
            }
            add_to_variable = {
                PRC_NER_production_factory_start_efficiency_factor = 0.025
            }
            add_to_variable = {
                PRC_NER_production_factory_efficiency_gain_factor = 0.025
            }
            add_to_variable = {
                PRC_NER_production_speed_agri_industrial_complex_factor = 0.05
            }
            add_to_variable = {
                PRC_NER_production_speed_industrial_complex_factor = 0.035
            }
            force_update_dynamic_modifier = yes
        }
		PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1950.03.01
        }
	}
}
focus = {
	id = PRC_50s_Guarantee_Private_Factory_Orders
	icon = GFX_PRC_50s_Guarantee_Private_Factory_Orders
	cost = 4
	x = -1
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Boost_Economic_Confidence
	}
    prerequisite = {
		focus = PRC_50s_Boost_Economic_Confidence
	}
	available = {

	}
	completion_reward = {
        if = {
            limit = {
                OR = {
                    NOT = {
                        has_completed_focus = PRC_50s_Heal_The_Wounds_of_War
                    }
                    has_country_flag = PRC_NER_DM_flag
                }
            }
            effect_tooltip = {
                swap_ideas = {
                    remove_idea = PRC_50s_National_Economic_Recovery_1
                    add_idea = PRC_50s_National_Economic_Recovery_3
                }
            }
            add_to_variable = {
                PRC_NER_production_factory_start_efficiency_factor = 0.025
            }
            add_to_variable = {
                PRC_NER_production_factory_efficiency_gain_factor = 0.025
            }
            add_to_variable = {
                PRC_NER_production_speed_industrial_complex_factor = 0.04
            }
            force_update_dynamic_modifier = yes
        }
        PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes

        set_temp_variable = { temp_class = 9 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Expand_China_s_Railway_Network
	icon = GFX_PRC_50s_Expand_China_s_Railway_Network
	cost = 4
	x = 0
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Guarantee_Private_Factory_Orders
	}
    prerequisite = {
		focus = PRC_50s_Confiscate_Bureaucratic_Capital_Enterprises
	}
	available = {

	}
	completion_reward = {
        if = {
            limit = {
                OR = {
                    NOT = {
                        has_completed_focus = PRC_50s_Heal_The_Wounds_of_War
                    }
                    has_country_flag = PRC_NER_DM_flag
                }
            }
            effect_tooltip = {
                swap_ideas = {
                    remove_idea = PRC_50s_National_Economic_Recovery_2
                    add_idea = PRC_50s_National_Economic_Recovery_4
                }
            }
            add_to_variable = {
                PRC_NER_production_speed_infrastructure_factor = 0.05
            }
            add_to_variable = {
                PRC_NER_production_speed_rail_way_factor = 0.075
            }
            force_update_dynamic_modifier = yes
        }
		random_owned_state = {
			add_building_construction = {
				type = supply_node
				province = { all_provinces = yes limit_to_victory_point = yes }
				level = 1
				instant_build = yes
			}
			add_building_construction = {
				type = infrastructure
				level = 1
				instant_build = yes
			}
		}
		random_owned_state = {
			add_building_construction = {
				type = supply_node
				province = { all_provinces = yes limit_to_victory_point = yes }
				level = 1
				instant_build = yes
			}
			add_building_construction = {
				type = infrastructure
				level = 1
				instant_build = yes
			}
		}
        #PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Launch_Electrification_Campaign
	icon = GFX_PRC_50s_Launch_Electrification_Campaign
	cost = 4
	x = 2
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Guarantee_Private_Factory_Orders
	}
    prerequisite = {
		focus = PRC_50s_Confiscate_Bureaucratic_Capital_Enterprises
	}
	available = {

	}
	completion_reward = {
        if = {
            limit = {
                OR = {
                    NOT = {
                        has_completed_focus = PRC_50s_Heal_The_Wounds_of_War
                    }
                    has_country_flag = PRC_NER_DM_flag
                }
            }
            effect_tooltip = {
                swap_ideas = {
                    remove_idea = PRC_50s_National_Economic_Recovery_2
                    add_idea = PRC_50s_National_Economic_Recovery_5
                }
            }
            add_to_variable = {
                PRC_NER_production_speed_fossil_fuel_powerplant_factor = 0.075
            }
            force_update_dynamic_modifier = yes
        }
		add_tech_bonus = {
			bonus = 0.3
			uses = 2
			category = hardware_tech
		}
		# May be pointless to update but whatever
		random_owned_state = {
			limit = {
			    infrastructure < 10
			}
			add_building_construction = {
				type = infrastructure
				level = 2
				instant_build = yes
			}
		}
        PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Exploit_China_s_Resources
	icon = GFX_PRC_50s_Exploit_China_s_Resources
	cost = 4
	x = -2
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Guarantee_Private_Factory_Orders
	}
    prerequisite = {
		focus = PRC_50s_Confiscate_Bureaucratic_Capital_Enterprises
	}
	available = {

	}
	completion_reward = {
		PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes
		random_owned_state = {
			add_resource = {
				type = steel
				amount = 10
			}
		}
		random_owned_state = {
			add_resource = {
				type = oil
				amount = 4
			}
		}
		random_owned_state = {
			add_resource = {
				type = chromium
				amount = 6
			}
		}
		random_owned_state = {
			add_resource = {
				type = aluminium
				amount = 6
			}
		}
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Confiscate_Bureaucratic_Capital_Enterprises
	icon = GFX_PRC_50s_Confiscate_Bureaucratic_Capital_Enterprises
	cost = 4
	x = 1
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Boost_Economic_Confidence
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_class = 7 }
		PRC_class_removal = yes

		PRC_50s_Economic_ruin_caused_by_war_ideas_swap = yes

		598 = {
			add_building_construction = {
				type = industrial_complex
				level = 1
			}
		}
		add_offsite_building = {
			type = arms_factory
			level = 1
		}
        set_temp_variable = { temp_class = 9 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 7 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Solve_The_Food_Crisis
	icon = GFX_PRC_50s_Solve_The_Food_Crisis
	cost = 5
	x = 0
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Exploit_China_s_Resources
	}
	prerequisite = {
		focus = PRC_50s_Expand_China_s_Railway_Network
	}
    prerequisite = {
		focus = PRC_50s_Launch_Electrification_Campaign
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Solve_The_Food_Crisis_availability_tt has_country_flag = PRC_50s_Solve_The_Food_Crisis }
	}
	bypass = {
		hidden_trigger = {
			has_country_flag = PRC_50s_Solve_The_Food_Crisis
		}
	}
	completion_reward = {

	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Ration_System_of_Oil_Grain_And_Cotton
	icon = GFX_PRC_50s_Ration_System_of_Oil_Grain_And_Cotton
	cost = 5
	x = -1
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Solve_The_Food_Crisis
	}
	available = {

	}
	completion_reward = {
		if = {
			limit = {
				has_idea = PRC_50s_Food_supply_crisis_1
			}
			swap_ideas = {
				remove_idea = PRC_50s_Food_supply_crisis_1
				add_idea = PRC_50s_Food_supply_crisis_2
			}
		}
		else_if = {
			limit = {
				has_idea = PRC_50s_Food_supply_crisis_2
			}
			remove_ideas = PRC_50s_Food_supply_crisis_2
		}
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_The_System_of_State_Monopoly_for_Purchase_And_Marketing
	icon = GFX_PRC_50s_The_System_of_State_Monopoly_for_Purchase_And_Marketing
	cost = 5
	x = 1
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Solve_The_Food_Crisis
	}
	available = {

	}
	completion_reward = {
		if = {
			limit = {
				has_idea = PRC_50s_Food_supply_crisis_1
			}
			swap_ideas = {
				remove_idea = PRC_50s_Food_supply_crisis_1
				add_idea = PRC_50s_Food_supply_crisis_2
			}
		}
		else_if = {
			limit = {
				has_idea = PRC_50s_Food_supply_crisis_2
			}
			remove_ideas = PRC_50s_Food_supply_crisis_2
		}
		step_towards_public = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Renminbi_Currency_Reform
	icon = GFX_PRC_50s_Renminbi_Currency_Reform
	cost = 5
	x = 0
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Ration_System_of_Oil_Grain_And_Cotton
	}
	prerequisite = {
		focus = PRC_50s_The_System_of_State_Monopoly_for_Purchase_And_Marketing
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { inflation_rate_change_temp = -0.5 }
		cwic_modify_inflation_rate_effect = yes
	}
	ai_will_do = {
		factor = 10
	}
}
focus = {
	id = PRC_50s_Land_Reform
	icon = GFX_PRC_50s_Land_Reform
	cost = 3
	x = 7
	y = 1
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Heal_The_Wounds_of_War
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Land_Reform_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_Land_Reform_availability_tt2 has_global_flag = ROC_taiwan }
	}
	completion_reward = {
        custom_effect_tooltip = PRC_unlock_Land_Reform_decision_category
		hidden_effect = {
            PRC_Land_Reform_startup = yes
        }
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1950.06.08
        }
	}
}
focus = {
	id = PRC_50s_Organise_Procurement_of_Agricultural_Products
	icon = GFX_PRC_50s_Organise_Procurement_of_Agricultural_Products
	cost = 5
	x = 4
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Land_Reform
	}
	available = {

	}
	completion_reward = {
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1950.10.01
        }
	}
}
focus = {
    #hitory
	id = PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
	icon = GFX_PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
	cost = 4
	x = 6
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Land_Reform
	}
	mutually_exclusive = {
		focus = PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 9
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

        add_to_variable = { Land_Reform_cost = -0.5 tooltip = PRC_decrease_land_reform_cost_tt }
        add_to_variable = { Land_Reform_decison_effect_factor = 0.08 tooltip = PRC_strength_land_reform_effect_tt }

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1950.10.01
        }
	}
}
focus = {
	id = PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	icon = GFX_PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	cost = 4
	x = 8
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Land_Reform
	}
	mutually_exclusive = {
		focus = PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
	}
	available = {

	}
	completion_reward = {
		subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 10
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

        add_to_variable = { Land_Reform_cost = -1 tooltip = PRC_decrease_land_reform_cost_tt }
        add_to_variable = { Land_Reform_decison_days_remove = -8 tooltip = PRC_decrease_land_reform_days_tt }

		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1950.09.01
        }
	}
}
focus = {
	id = PRC_50s_Promote_Water_Conservancy_Construction
	icon = GFX_PRC_50s_Promote_Water_Conservancy_Construction
	cost = 5
	x = 10
	y = 2
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Land_Reform
	}
	available = {

	}
	completion_reward = {
        if = {
            limit = {
                has_country_flag = PRC_NER_DM_flag
            }
            add_to_variable = {
                PRC_NER_production_speed_water_infrastructure_factor = 0.05
            }
            force_update_dynamic_modifier = yes
        }

		unlock_decision_tooltip = PRC_50s_Land_Reform_Water_conservancy_construction
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1950.10.01
        }
	}
}
focus = {
    #hitory
	id = PRC_50s_One-size-fits-all_for_landlords
	icon = GFX_PRC_50s_One-size-fits-all_for_landlords
	cost = 4
	x = 4
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	#prerequisite = {
	#	focus = PRC_50s_Organise_Procurement_of_Agricultural_Products
	#}
	prerequisite = {
		focus = PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
		focus = PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	}
	mutually_exclusive = {
		focus = PRC_50s_Distinguish_between_Categories_of_landlord
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 12
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

        add_to_variable = { Land_Reform_cost = -1.6 tooltip = PRC_decrease_land_reform_cost_tt }
        add_to_variable = { Land_Reform_decison_effect_factor = -0.05 tooltip = PRC_strength_land_reform_effect_tt }

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = -2 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1951.01.01
        }
	}
}
focus = {
	id = PRC_50s_Distinguish_between_Categories_of_landlord
	icon = GFX_PRC_50s_Distinguish_between_Categories_of_landlord
	cost = 4
	x = 6
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Organise_Procurement_of_Agricultural_Products
	}
	prerequisite = {
		focus = PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
		focus = PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	}
	mutually_exclusive = {
		focus = PRC_50s_One-size-fits-all_for_landlords
	}
	available = {

	}
	completion_reward = {
		subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 8
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

        add_to_variable = { Land_Reform_cost = 1 tooltip = PRC_decrease_land_reform_cost_tt }
        add_to_variable = { Land_Reform_decison_effect_factor = 0.06 tooltip = PRC_strength_land_reform_effect_tt }


		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -3 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1951.01.01
        }
	}
}
focus = {
	id = PRC_50s_Expand_The_Struggle_against_landlord
	icon = GFX_PRC_50s_Expand_The_Struggle_against_landlord
	cost = 4
	x = 8
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Promote_Water_Conservancy_Construction
	}
	prerequisite = {
		focus = PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
		focus = PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	}
	mutually_exclusive = {
		focus = PRC_50s_Strictly_Restrain_The_Struggle_against_landlord
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

        add_to_variable = { Land_Reform_cost = 0.5 tooltip = PRC_decrease_land_reform_cost_tt }
        add_to_variable = { Land_Reform_decison_days_remove = -12 tooltip = PRC_decrease_land_reform_days_tt }

		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes


        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1951.01.01
        }
	}
}
focus = {
    #hitory
	id = PRC_50s_Strictly_Restrain_The_Struggle_against_landlord
	icon = GFX_PRC_50s_Strictly_Restrain_The_Struggle_against_landlord
	cost = 4
	x = 10
	y = 3
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Promote_Water_Conservancy_Construction
	}
	prerequisite = {
		focus = PRC_50s_Demarcate_Semi-landlord_Rich_Farmer
		focus = PRC_50s_Introduce_The_Concept_of_Neutral_Rich_Farmer
	}
	mutually_exclusive = {
		focus = PRC_50s_Expand_The_Struggle_against_landlord
	}
	available = {

	}
	completion_reward = {
		subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 3.5
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

        add_to_variable = { Land_Reform_cost = -1 tooltip = PRC_decrease_land_reform_cost_tt }
        add_to_variable = { Land_Reform_decison_days_remove = 8 tooltip = PRC_decrease_land_reform_days_tt }

		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes


        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            has_completed_focus = PRC_50s_Land_Reform
            date > 1951.01.01
        }
	}
}
focus = {
	id = PRC_50s_Co-operative_Transformation_of_Agriculture
	icon = GFX_PRC_50s_Co-operative_Transformation_of_Agriculture
	cost = 5
	x = 7
	y = 4
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_One-size-fits-all_for_landlords
		focus = PRC_50s_Distinguish_between_Categories_of_landlord
	}
	prerequisite = {
		focus = PRC_50s_Expand_The_Struggle_against_landlord
		focus = PRC_50s_Strictly_Restrain_The_Struggle_against_landlord
	}
	bypass = {
		hidden_trigger = {
			has_country_flag = PRC_Socialist_Transformation_begun
		}
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Co-operative_Transformation_of_Agriculture_availability_tt has_country_flag = PRC_50s_Rework_event.15.t }
	}
	completion_reward = {
		custom_effect_tooltip = unlock_focuses
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Rural_grain_sales_will_be_increased
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Rural_rectification_work
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Educate_farmers_on_the_advantages_of_cooperation
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
    #hitory
	id = PRC_50s_Accelerate_The_Process_of_Co-operation
	icon = GFX_PRC_50s_Accelerate_The_Process_of_Co-operation
	cost = 5
	x = 6
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	mutually_exclusive = {
		focus = PRC_50s_Control_The_Process_of_Co-operation
	}
	prerequisite = {
		focus = PRC_50s_Co-operative_Transformation_of_Agriculture
	}
	available = {

	}
	completion_reward = {
		country_event = {
			id = PRC_50s_Rework_event.16
		}
		set_variable = { PRC_50s_socialist_transformation_liu_cost = 3.60 }
		set_variable = { PRC_50s_socialist_transformation_mao_cost = 15 }

		unlock_decision_tooltip = PRC_50s_socialist_transformation_Double_the_index
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Find_out_the_local_Deng_Zihui
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Advance_the_scheduling
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Advanced_cooperatives
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Upgrade_the_indicators_of_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Amalgamation_of_small_and_medium_sized_cooperatives

		custom_effect_tooltip = PRC_50s_socialist_transformation_unlock_opti_decision

		unlock_decision_tooltip = PRC_50s_socialist_transformation_Lower_the_target_of_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Advocate_conservative_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Cooperative_flexible_schedule
		unlock_decision_tooltip = PRC_50s_socialist_transformation_A_good_society_is_better_than_a_large_one
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Slow_down_the_pace_of_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Reject_excessive_expansion_of_cooperatives

        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes

	}
	ai_will_do = {
		base = 10
	}
}
focus = {
	id = PRC_50s_Control_The_Process_of_Co-operation
	icon = GFX_PRC_50s_Control_The_Process_of_Co-operation
	cost = 5
	x = 8
	y = 5
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	mutually_exclusive = {
		focus = PRC_50s_Accelerate_The_Process_of_Co-operation
	}
	prerequisite = {
		focus = PRC_50s_Co-operative_Transformation_of_Agriculture
	}
	available = {

	}
	completion_reward = {

		set_variable = { PRC_50s_socialist_transformation_liu_cost = 15 }
		set_variable = { PRC_50s_socialist_transformation_mao_cost = 3.60 }

		unlock_decision_tooltip = PRC_50s_socialist_transformation_Lower_the_target_of_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Advocate_conservative_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Cooperative_flexible_schedule
		unlock_decision_tooltip = PRC_50s_socialist_transformation_A_good_society_is_better_than_a_large_one
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Slow_down_the_pace_of_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Reject_excessive_expansion_of_cooperatives

		custom_effect_tooltip = PRC_50s_socialist_transformation_unlock_opti_decision

		unlock_decision_tooltip = PRC_50s_socialist_transformation_Double_the_index
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Find_out_the_local_Deng_Zihui
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Advance_the_scheduling
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Advanced_cooperatives
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Upgrade_the_indicators_of_cooperation
		unlock_decision_tooltip = PRC_50s_socialist_transformation_Amalgamation_of_small_and_medium_sized_cooperatives
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 2 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Complete_Rural_Co-operation
	icon = GFX_PRC_50s_Complete_Rural_Co-operation
	cost = 5
	x = 7
	y = 6
	relative_position_id = PRC_50s_Heal_The_Wounds_of_War
	prerequisite = {
		focus = PRC_50s_Accelerate_The_Process_of_Co-operation
		focus = PRC_50s_Control_The_Process_of_Co-operation
	}
	available = {
		always = no
	}
	completion_reward = {
		remove_ideas = agrarian_bourgeoisie_5
		set_temp_variable = { PRC_Pop_n_temp = 1 }
		PRC_Pop_removal_effect = yes

				set_temp_variable = { temp_class = 4 }
		        PRC_class_removal = yes
		country_event = {
			id = PRC_50s_Rework_event.17
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
    #hitory
	id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	icon = GFX_PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	cost = 5
	x = 10
	y = 1
	relative_position_id = PRC_50s_Found_The_People_s_Republic_of_China
	prerequisite = {
		focus = PRC_50s_Found_The_People_s_Republic_of_China
	}
	mutually_exclusive = {
		focus = PRC_50s_Reconcile_Labour_Conflicts
	}
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 1
                compare = not_equals
            }
        }
    }
	available = {

	}
	completion_reward = {
        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { PRC_Pop_n_temp = 5 }
		set_temp_variable = { PRC_Pop_a_temp = -4 }
		set_temp_variable = { PRC_Pop_i_temp = -3 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 2 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 2 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 3 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 12 }
		set_temp_variable = { PRC_Pop_a_temp = 1 }
		set_temp_variable = { PRC_Pop_i_temp = 1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 13 }
		set_temp_variable = { PRC_Pop_a_temp = 1 }
		set_temp_variable = { PRC_Pop_i_temp = 1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1950.07.01
        }
	}
}
focus = {
	id = PRC_50s_Oppose_The_Industrial_And_Commercial_Big_Bourgeoisie
	icon = GFX_PRC_50s_Oppose_The_Industrial_And_Commercial_Big_Bourgeoisie
	cost = 5
	x = -1
	y = 1
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
        focus = PRC_50s_Reconcile_Labour_Conflicts
	}
	available = {
		if = {
            limit = {
                NOT = { has_global_flag = korean_war }
            }
            custom_trigger_tooltip = {
                tooltip = PRC_Korean_War_Begun_trigger_tt
                always = no
            }
        }
        if = {
            limit = {
                has_global_flag = korean_war
                KPA = { has_war_with = KOR }
            }
            custom_trigger_tooltip = {
                tooltip = PRC_Five_Anti_By_Event_trigger_tt
                always = no
            }
        }
        if = {
            limit = {
                has_global_flag = korean_war
                NOT = {
                    KPA = { has_war_with = KOR }
                }
            }
            has_completed_focus = PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
        }
	}
	completion_reward = {
        add_timed_idea = {
			idea = PRC_50s_five_anti_movement
			days = 180
		}

        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 13
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

        news_event = {
            id = PRC_Focus.6
            days = 1
        }
	}
	ai_will_do = {
		factor = 1000
	}
}
focus = {
	id = PRC_50s_Reconcile_Labour_Conflicts
	icon = GFX_PRC_50s_Reconcile_Labour_Conflicts
	cost = 5
	x = 2
	y = 0
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Found_The_People_s_Republic_of_China
	}
	mutually_exclusive = {
		focus = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	}
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 1
                compare = not_equals
            }
        }
    }
	available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Reconcile_Labour_Conflicts_availability_tt NOT = { has_country_flag = PRC_Socialist_Transformation_begun } }
	}
	completion_reward = {
        subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 8
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { PRC_Pop_n_temp = 5 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1950.07.01
        }
	}
}
focus = {
	id = PRC_50s_Anti-bureaucratic_Corruption
	icon = GFX_PRC_50s_Anti-bureaucratic_Corruption
	cost = 5
	x = 3
	y = 1
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
        focus = PRC_50s_Reconcile_Labour_Conflicts
	}
	available = {
		if = {
            limit = {
                NOT = { has_global_flag = korean_war }
            }
            custom_trigger_tooltip = {
                tooltip = PRC_Korean_War_Begun_trigger_tt
                always = no
            }
        }
        if = {
            limit = {
                has_global_flag = korean_war
                KPA = { has_war_with = KOR }
            }
            custom_trigger_tooltip = {
                tooltip = PRC_Three_Anti_By_Event_trigger_tt
                always = no
            }
        }
        if = {
            limit = {
                has_global_flag = korean_war
                NOT = {
                    KPA = { has_war_with = KOR }
                }
            }
            has_completed_focus = PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
        }
	}
	completion_reward = {
        add_timed_idea = {
			idea = PRC_50s_three_anti_movement
			days = 200
		}

        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 9
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

		add_to_variable = {
			PRC_50s_Unite_The_National_Bourgeoisie_st = 0.05
			tooltip = PRC_50s_dm_stability_in
		}
		add_to_variable = {
			PRC_50s_Unite_The_National_Bourgeoisie_opia = 0.05
			tooltip = PRC_50s_dm_office_park_income_bonus_in
		}
		add_to_variable = {
			PRC_50s_Unite_The_National_Bourgeoisie_sbf = 0.05
			tooltip = PRC_50s_dm_production_speed_buildings_factor_in
		}

        news_event = {
            id = PRC_Focus.5
            days = 1
        }
	}
	ai_will_do = {
		factor = 1000
	}
}
focus = {
	id = PRC_50s_Equal_Public_And_Private_Taxation
	icon = GFX_PRC_50s_Equal_Public_And_Private_Taxation
	cost = 5
	x = 0
	y = 2
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
        focus = PRC_50s_Reconcile_Labour_Conflicts
	}
	#prerequisite = {
	#	focus = PRC_50s_Oppose_The_Industrial_And_Commercial_Big_Bourgeoisie
	#}
	#prerequisite = {
	#	focus = PRC_50s_Anti-bureaucratic_Corruption
	#}
	mutually_exclusive = {
		focus = PRC_50s_Tilt_towards_Public_Ownership_in_Taxation
	}
	available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Equal_Public_And_Private_Taxation_availability_tt NOT = { has_country_flag = PRC_Socialist_Transformation_begun } }
	}
	completion_reward = {
        subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 6
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { PRC_Pop_n_temp = 5 }
		set_temp_variable = { PRC_Pop_a_temp = -4 }
		set_temp_variable = { PRC_Pop_i_temp = -3 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 2 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 2 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 3 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		add_to_variable = {
			PRC_50s_Unite_The_National_Bourgeoisie_cgf = 0.05
			tooltip = PRC_50s_dm_consumer_goods_factor_in
		}
		add_to_variable = {
			PRC_50s_Unite_The_National_Bourgeoisie_opia = 0.1
			tooltip = PRC_50s_dm_office_park_income_bonus_in
		}
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 1.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1951.01.01
        }
	}
}
focus = {
    #hitory
	id = PRC_50s_Tilt_towards_Public_Ownership_in_Taxation
	icon = GFX_PRC_50s_Tilt_towards_Public_Ownership_in_Taxation
	cost = 5
	x = 2
	y = 2
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
        focus = PRC_50s_Reconcile_Labour_Conflicts
	}
	#prerequisite = {
	#	focus = PRC_50s_Oppose_The_Industrial_And_Commercial_Big_Bourgeoisie
	#}
	#prerequisite = {
	#	focus = PRC_50s_Anti-bureaucratic_Corruption
	#}
	mutually_exclusive = {
		focus = PRC_50s_Equal_Public_And_Private_Taxation
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 12
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		hidden_effect = {
			country_event = {
				id = PRC_50s_Rework_event.23
				days = 20
			}
		}
		custom_effect_tooltip = PRC_50s_Tilt_towards_Public_Ownership_in_Taxation_effects_tt
	}
	ai_will_do = {
		factor = 1
        modifier = {
            factor = 1000
            date > 1951.01.01
        }
	}
}
focus = {
    #hitory
	id = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
	icon = GFX_PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
	cost = 5
	x = 0
	y = 4
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Establish_State_Planning_Commission
	}
	mutually_exclusive = {
		focus = PRC_50s_Anti-Capitalist_Movement
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce_availability_tt has_country_flag = PRC_Socialist_Transformation_begun }
	}
	completion_reward = {
        subtract_from_variable = {
            var = PRC_transitional_period_policy_preference
            value = 3
            tooltip = PRC_transitional_period_policy_preference_tt_1
        }
        PRC_transitional_period_policy_preference_update = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_class = 9 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes

	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Anti-Capitalist_Movement
	icon = GFX_PRC_50s_Anti-Capitalist_Movement
	cost = 5
	x = 2
	y = 4
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Establish_State_Planning_Commission
	}
	mutually_exclusive = {
		focus = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Anti-Capitalist_Movement_availability_tt has_country_flag = PRC_Socialist_Transformation_begun }
	}
	completion_reward = {
        add_to_variable = {
            var = PRC_transitional_period_policy_preference
            value = 15
            tooltip = PRC_transitional_period_policy_preference_tt_2
        }
        PRC_transitional_period_policy_preference_update = yes
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 1 }
		PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_class = 9 }
        set_temp_variable = { temp_weight = -2 }
        set_temp_variable = { temp_opinion = -3 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = -2 }
        set_temp_variable = { temp_opinion = -3 }
        PRC_class_status_change = yes
		hidden_effect = {
			remove_ideas = {
				PRC_50s_three_anti_movement
				PRC_50s_three_anti_movement2
				PRC_50s_five_anti_movement
				PRC_50s_five_anti_movement2
			}
		}
		custom_effect_tooltip = PRC_50s_Anti-Capitalist_Movement_effects_tt
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_State_Planning_Commission
	icon = GFX_PRC_50s_Establish_State_Planning_Commission
	cost = 5
	x = 1
	y = 3
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Equal_Public_And_Private_Taxation
        focus = PRC_50s_Tilt_towards_Public_Ownership_in_Taxation
	}
    prerequisite = {
        focus = PRC_50s_Oppose_The_Industrial_And_Commercial_Big_Bourgeoisie
	}
    prerequisite = {
        focus = PRC_50s_Anti-bureaucratic_Corruption
	}
	available = {
		date > 1952.11.01
	}
	completion_reward = {
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		country_event = {
			id = PRC_50s_Rework_event.162
			days = 1
		}
	}
	ai_will_do = {
		factor = 1000
	}
}
focus = {
	id = PRC_50s_Combat_Decentralism
	icon = GFX_PRC_50s_Combat_Decentralism
	cost = 5
	x = -2
	y = 5
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
		focus = PRC_50s_Anti-Capitalist_Movement
	}
	mutually_exclusive = {
		focus = PRC_50s_Flat_The_Economic_Sector
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Flat_The_Economic_Sector
	icon = GFX_PRC_50s_Flat_The_Economic_Sector
	cost = 5
	x = 0
	y = 5
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
		focus = PRC_50s_Anti-Capitalist_Movement
	}
	mutually_exclusive = {
		focus = PRC_50s_Combat_Decentralism
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 0 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Limit_The_Power_of_The_Planning_Commission
	icon = GFX_PRC_50s_Limit_The_Power_of_The_Planning_Commission
	cost = 5
	x = 2
	y = 5
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
		focus = PRC_50s_Anti-Capitalist_Movement
	}
	mutually_exclusive = {
		focus = PRC_50s_Reclaim_Economic_Power_to_The_Planning_Commission
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 0 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Reclaim_Economic_Power_to_The_Planning_Commission
	icon = GFX_PRC_50s_Reclaim_Economic_Power_to_The_Planning_Commission
	cost = 5
	x = 4
	y = 5
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
		focus = PRC_50s_Anti-Capitalist_Movement
	}
	mutually_exclusive = {
		focus = PRC_50s_Limit_The_Power_of_The_Planning_Commission
	}
	available = {

	}
	completion_reward = {
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Public-Private_Partnership_by_Whole_Trades
	icon = GFX_PRC_50s_Public-Private_Partnership_by_Whole_Trades
	cost = 5
	x = 1
	y = 6
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Combat_Decentralism
		focus = PRC_50s_Flat_The_Economic_Sector
	}
	prerequisite = {
		focus = PRC_50s_Limit_The_Power_of_The_Planning_Commission
		focus = PRC_50s_Reclaim_Economic_Power_to_The_Planning_Commission
	}
	available = {
		always = no
	}
	completion_reward = {
        add_ideas = PRC_50s_Public-private_Partnerships_Economy

		if = {
			limit = {
				has_completed_focus = PRC_50s_Anti-Capitalist_Movement
			}
			set_temp_variable = { temp_class = 8 }
		    PRC_class_removal = yes
		}
		if = {
			limit = {
				has_completed_focus = PRC_50s_Peace_Redemption_of_Capitalist_Industry_And_Commerce
			}

        set_temp_variable = { temp_class = 8 }
        set_temp_variable = { temp_weight = -15 }
        set_temp_variable = { temp_opinion = -10 }
        PRC_class_status_change = yes
		}

		set_temp_variable = { temp_v = 0 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 2 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 0.5 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_Socialist_System
	icon = GFX_PRC_50s_Establish_Socialist_System
	cost = 3
	x = -6
	y = 7
	relative_position_id = PRC_50s_Negate_Giving_Consideration_to_Both_Public_And_Private_Interests
	prerequisite = {
		focus = PRC_50s_Renminbi_Currency_Reform
	}
	prerequisite = {
		focus = PRC_50s_Complete_Rural_Co-operation
	}
	prerequisite = {
		focus = PRC_50s_Public-Private_Partnership_by_Whole_Trades
	}
	available = {

	}
	completion_reward = {
        remove_ideas = PRC_50s_Agricultural_Cooperative_Economy
        remove_ideas = PRC_50s_Public-private_Partnerships_Economy
		add_ideas = PRC_Socialist_Economic_Foundation
        remove_from_array = {
            array = PRC_Consolidation_of_the_Regime_and_Social_Transformation_gui_array
            value = 3
        }
        set_variable = { PRC_Consolidation_of_the_Regime_and_Social_Transformation_gui_var = 0 }
        clr_country_flag = PRC_Socialist_Transformation_begun
	}
}
##国内恢复社会主义改造线






##军事线
focus = {
	id = PRC_50s_Lessons_from_Three_Major_Campaigns
	icon = GFX_PRC_50s_Lessons_from_Three_Major_Campaigns
	cost = 5
	x = 13
	y = 12
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = equals
            }
        }
    }
	available = {
		has_completed_focus = PRC_50s_Liberate_The_Whole_of_China
	}
	completion_reward = {
		army_experience = 30
		add_doctrine_cost_reduction = {
			cost_reduction = 0.4
			uses = 1
			category = land_doctrine
		}
		hidden_effect = {
			country_event = {
				id = PRC_50s_Rework_event.42
				days = 120
				random = 30
			}
			country_event = {
				id = PRC_50s_Rework_event.46
				days = 30
			}
		}
        country_event = {
			id = PRC_50s_Rework_event.43
		}
		custom_effect_tooltip = PRC_PLAAF_Coming_tt
	}
	ai_will_do = {
		factor = 100
	}
}
focus = {
	id = PRC_50s_Establish_PLA_Air_Force
	icon = GFX_PRC_50s_Establish_PLA_Air_Force
	cost = 4
	x = -8
	y = 1
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Lessons_from_Three_Major_Campaigns
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = PRC_PLAAF_By_Event_trigger_tt
			always = no
		}
	}
	completion_reward = {
		custom_effect_tooltip = autocompleted_by_event
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Air_Force
                add_idea = PRC_50s_PLA_Air_Force_1
            }
        }
        add_to_variable = { PLAAF_experience_gain_air = 0.05 }
        add_to_variable = { PLAAF_air_doctrine_cost_factor = -0.1 }
        force_update_dynamic_modifier = yes
		country_event = {
			id = PRC_50s_Rework_event.48
			days = 10
		}
		unlock_decision_tooltip = PRC_50s_Chinese_People_s_Liberation_Army_Upgrade_aviation_industry
		unlock_decision_tooltip = PRC_50s_Chinese_People_s_Liberation_Army_Dongfeng_104
		unlock_decision_tooltip = PRC_50s_Chinese_People_s_Liberation_Army_Dongfeng_107
		unlock_decision_tooltip = PRC_50s_Chinese_People_s_Liberation_Army_Dongfeng_113
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Receive_War_Army_Surplus_Aircraft
	icon = GFX_PRC_50s_Receive_War_Army_Surplus_Aircraft
	cost = 4
	x = -10
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_PLA_Air_Force
	}
	available = {

	}
	completion_reward = {
		add_equipment_to_stockpile = {
			producer = USA
			type = fighter_equipment_2
			amount = 50
		}
		add_equipment_to_stockpile = {
			producer = USA
			type = strat_bomber_equipment_2
			amount = 10
		}
		add_equipment_to_stockpile = {
			producer = USA
			type = jet_tac_bomber_equipment_2
			amount = 20
		}
		add_equipment_to_stockpile = {
			producer = CAN
			type = heavy_fighter_equipment_2
			amount = 10
		}
		add_equipment_to_stockpile = {
			producer = USA
			type = transport_plane_equipment_2
			amount = 10
		}

	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Learn_from_Modern_Air_Force_Experience
	icon = GFX_PRC_50s_Learn_from_Modern_Air_Force_Experience
	cost = 4
	x = -8
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_PLA_Air_Force
	}
	available = {

	}
	completion_reward = {
		effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Air_Force
                add_idea = PRC_50s_PLA_Air_Force_2
            }
        }
        add_to_variable = { PLAAF_air_doctrine_cost_factor = -0.2 }
        force_update_dynamic_modifier = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_The_Ministry_of_Aviation_Industry
	icon = GFX_PRC_50s_Establish_The_Ministry_of_Aviation_Industry
	cost = 4
	x = -6
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_PLA_Air_Force
	}
	available = {

	}
	completion_reward = {
		716 = {
			add_building_construction = {
                type = arms_factory
                level = 1
            }
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Improve_Naval_Bombing_Technology
	icon = GFX_PRC_50s_Improve_Naval_Bombing_Technology
	cost = 4
	x = -8
	y = 3
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Receive_War_Army_Surplus_Aircraft
	}
	prerequisite = {
		focus = PRC_50s_Learn_from_Modern_Air_Force_Experience
	}
	prerequisite = {
		focus = PRC_50s_Establish_The_Ministry_of_Aviation_Industry
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Air_Force
                add_idea = PRC_50s_PLA_Air_Force_3
            }
        }
		add_to_variable = { PLAAF_naval_strike_targetting_factor = 0.075 }
		add_to_variable = { PLAAF_port_strike = 0.06 }
        force_update_dynamic_modifier = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Focus_on_Missile_Development
	icon = GFX_PRC_50s_Focus_on_Missile_Development
	cost = 4
	x = -9
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Improve_Naval_Bombing_Technology
	}
	mutually_exclusive = {
		focus = PRC_50s_Missiles_And_Aircraft_Go_Hand_in_Hand
	}
	available = {

	}
	completion_reward = {
		add_tech_bonus = {
			bonus = 1.5
			uses = 1
			category = rocketry_missile
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Missiles_And_Aircraft_Go_Hand_in_Hand
	icon = GFX_PRC_50s_Missiles_And_Aircraft_Go_Hand_in_Hand
	cost = 4
	x = -7
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Improve_Naval_Bombing_Technology
	}
	mutually_exclusive = {
		focus = PRC_50s_Focus_on_Missile_Development
	}
	available = {

	}
	completion_reward = {
		add_tech_bonus = {
			bonus = 0.6
			uses = 1
			category = air_equipment
		}
        add_tech_bonus = {
			bonus = 0.6
			uses = 1
			category = rocketry_missile
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_PLAGF
	icon = GFX_PRC_50s_PLAGF
	cost = 4
	x = 0
	y = 1
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Lessons_from_Three_Major_Campaigns
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_1
            }
        }
        add_to_variable = { PLAGF_experience_gain_army = 0.03 }
        add_to_variable = { PLAGF_land_doctrine_cost_factor = -0.1 }
        force_update_dynamic_modifier = yes
		country_event = {
			id = PRC_50s_Rework_event.44
			days = 10
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Formalize_Military_System
	icon = GFX_PRC_50s_Formalize_Military_System
	cost = 4
	x = -2
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_PLAGF
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_2
            }
        }
		add_to_variable = { PLAGF_land_reinforce_rate = 0.01 }
	    add_to_variable  = { PLAGF_training_time_army_factor = 0.05 }
	    add_to_variable  = { PLAGF_no_supply_grace = -24 }
	    add_to_variable  = { PLAGF_army_morale_factor = -0.05 }
	    add_to_variable  = { PLAGF_army_armor_attack_factor = 0.05 }
	    add_to_variable  = { PLAGF_army_armor_defence_factor = 0.05 }
	    add_to_variable = { PLAGF_mechanized_attack_factor = 0.05 }
	    add_to_variable = { PLAGF_mechanized_defence_factor = 0.05 }
	    add_to_variable = { PLAGF_army_artillery_attack_factor = 0.025 }
	    add_to_variable = { PLAGF_army_artillery_defence_factor = 0.025 }
	    add_to_variable = { PLAGF_coordination_bonus = 0.025 }
	    add_to_variable = { PLAGF_equipment_capture_factor = -0.1 }
	    add_to_variable = { PLAGF_planning_speed = 0.05 }
        force_update_dynamic_modifier = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Localization_of_Soviet_Design
	icon = GFX_PRC_50s_Localization_of_Soviet_Design
	cost = 4
	x = 0
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_PLAGF
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_31 = 0.05
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_0 = -0.2
		}
		add_tech_bonus = {
			bonus = 0.5
			uses = 1
			category = infantry_weapons
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_Force_Publique_And_Air_Defence_Forces
	icon = GFX_PRC_50s_Establish_Force_Publique_And_Air_Defence_Forces
	cost = 4
	x = 2
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_PLAGF
	}
	available = {

	}
	completion_reward = {
		country_event = {
			id = PRC_50s_Rework_event.47
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_The_Central_Military_Commission
	icon = GFX_PRC_50s_Establish_The_Central_Military_Commission
	cost = 4
	x = 0
	y = 3
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Formalize_Military_System
	}
	prerequisite = {
		focus = PRC_50s_Localization_of_Soviet_Design
	}
	prerequisite = {
		focus = PRC_50s_Establish_Force_Publique_And_Air_Defence_Forces
	}
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Establish_The_Central_Military_Commission_availability_tt has_country_flag = PRC_50s_Rework_event.67.t }
	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_3
            }
        }
        add_to_variable  = { PLAGF_max_command_power = 15 }
		add_to_variable = { PLAGF_command_power_gain_mult = 0.05 }
        add_to_variable  = { PLAGF_command_abilities_cost_factor = -0.1 }
        force_update_dynamic_modifier = yes
		set_temp_variable = { PRC_Pop_n_temp = 10 }
		set_temp_variable = { PRC_Pop_a_temp = 3 }
		set_temp_variable = { PRC_Pop_i_temp = 3 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
        clr_country_flag = PRC_50s_Rework_event.67.t
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Reinforce_Hierarchy
	icon = GFX_PRC_50s_Reinforce_Hierarchy
	cost = 4
	x = -3
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_The_Central_Military_Commission
	}
	mutually_exclusive = {
		focus = PRC_50s_Downplay_Hierarchy
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_8
            }
        }
        add_to_variable = { PLAGF_army_org_factor = 0.05 }
        add_to_variable = { PLAGF_military_leader_cost_factor = 0.15 }
        add_to_variable = { PLAGF_training_time_army_factor = 0.1 }
        add_to_variable = { PLAGF_land_doctrine_cost_factor = -0.1 }
        add_to_variable = { PLAGF_experience_gain_army = 0.02 }
        add_to_variable = { PLAGF_breakthrough_factor = 0.025 }
        force_update_dynamic_modifier = yes

		set_temp_variable = { PRC_Pop_n_temp = 2 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 2 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 10 }
		set_temp_variable = { PRC_Pop_a_temp = 3 }
		set_temp_variable = { PRC_Pop_i_temp = 2 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes

		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 2 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Downplay_Hierarchy
	icon = GFX_PRC_50s_Downplay_Hierarchy
	cost = 4
	x = -1
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_The_Central_Military_Commission
	}
	mutually_exclusive = {
		focus = PRC_50s_Reinforce_Hierarchy
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_5
            }
        }
        add_to_variable = { PLAGF_max_command_power = 15 }
		add_to_variable = { PLAGF_command_power_gain_mult = 0.05 }
        add_to_variable = { PLAGF_command_abilities_cost_factor = -0.1 }
        add_to_variable = { PLAGF_training_time_army_factor = -0.05 }
		add_to_variable = { PLAGF_supply_consumption_factor = 0.1 }
        add_to_variable = { PLAGF_land_doctrine_cost_factor = -0.05 }
		add_to_variable = { PLAGF_army_org_factor = -0.05 }
		add_to_variable = { PLAGF_army_attack_factor = 0.025 }
		add_to_variable = { PLAGF_army_defence_factor = 0.025 }
        force_update_dynamic_modifier = yes

		set_temp_variable = { PRC_Pop_n_temp = 2 }
		set_temp_variable = { PRC_Pop_a_temp = -2 }
		set_temp_variable = { PRC_Pop_i_temp = -1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 10 }
		set_temp_variable = { PRC_Pop_a_temp = -2 }
		set_temp_variable = { PRC_Pop_i_temp = -1 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes
		set_temp_variable = { PRC_Pop_n_temp = 11 }
		set_temp_variable = { PRC_Pop_a_temp = 2 }
		set_temp_variable = { PRC_Pop_i_temp = 2 }
		PRC_Pop_attitude_effect = yes
		PRC_Pop_influence_effect = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 2 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Men_Over_Material
	icon = GFX_PRC_50s_Men_Over_Material
	cost = 4
	x = 1
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_The_Central_Military_Commission
	}
	mutually_exclusive = {
		focus = PRC_50s_Modern_Soviet_Combat_System
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_7
            }
        }
        add_to_variable  = { PLAGF_army_org_factor = 0.03 }
		add_to_variable  = { PLAGF_army_armor_attack_factor = 0.025 }
		add_to_variable  = { PLAGF_army_armor_defence_factor = 0.025 }
		add_to_variable  = { PLAGF_mechanized_attack_factor = 0.025 }
		add_to_variable  = { PLAGF_mechanized_defence_factor = 0.025 }
		add_to_variable  = { PLAGF_army_artillery_attack_factor = 0.025 }
		add_to_variable  = { PLAGF_army_artillery_defence_factor = 0.025 }
		add_to_variable  = { PLAGF_army_infantry_attack_factor = 0.05 }
		add_to_variable  = { PLAGF_army_infantry_defence_factor = 0.05 }
		add_to_variable  = { PLAGF_max_planning_factor = 0.05 }
		add_to_variable  = { PLAGF_equipment_capture_factor = 0.1 }
        force_update_dynamic_modifier = yes

		set_temp_variable = { temp_v = 1 }
		set_temp_variable = { temp_influence = 2 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Modern_Soviet_Combat_System
	icon = GFX_PRC_50s_Modern_Soviet_Combat_System
	cost = 4
	x = 3
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_The_Central_Military_Commission
	}
	mutually_exclusive = {
		focus = PRC_50s_Men_Over_Material
	}
	available = {

	}
	completion_reward = {
        effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Ground_Force
                add_idea = PRC_50s_PLA_Ground_Force_6
            }
        }
        add_to_variable  = { PLAGF_army_armor_attack_factor = 0.06 }
		add_to_variable  = { PLAGF_army_armor_defence_factor = 0.06 }
		add_to_variable  = { PLAGF_mechanized_attack_factor = 0.06 }
		add_to_variable  = { PLAGF_mechanized_defence_factor = 0.06 }
		add_to_variable  = { PLAGF_army_artillery_attack_factor = 0.025 }
		add_to_variable  = { PLAGF_army_artillery_defence_factor = 0.025 }
		add_to_variable  = { PLAGF_coordination_bonus = 0.02 }
		add_to_variable  = { PLAGF_planning_speed = 0.025 }
		add_to_variable  = { PLAGF_combat_width_factor = -0.05 }
		add_to_variable  = { PLAGF_army_morale_factor = -0.075 }
        force_update_dynamic_modifier = yes



		set_temp_variable = { temp_v = 3 }
		set_temp_variable = { temp_influence = 2 }
		PRC_CCCPC_leaders_influence_update = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Establish_PLAN
	icon = GFX_PRC_50s_Establish_PLAN
	cost = 4
	x = 7
	y = 1
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Lessons_from_Three_Major_Campaigns
	}
	available = {
		custom_trigger_tooltip = {
			tooltip = autocompleted_by_event
			always = no
		}
	}
	completion_reward = {
		custom_effect_tooltip = autocompleted_by_event
		effect_tooltip = {
            swap_ideas = {
                remove_idea = PRC_50s_PLA_Navy
                add_idea = PRC_50s_PLA_Navy_1
            }
        }
        add_to_variable = { PLAN_experience_gain_navy = 0.05 }
        add_to_variable = { PLAN_naval_doctrine_cost_factor = -0.1 }
        force_update_dynamic_modifier = yes
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Receive_KMT_Ships
	icon = GFX_PRC_50s_Receive_KMT_Ships
	cost = 4
	x = 5
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_PLAN
	}
	available = {

	}
	completion_reward = {
		CHI = {
			transfer_units_fraction = {
				target = ROOT
				size = 0
				navy_ratio = 0.4
				keep_unit_leaders_trigger = {
					always = yes
				}
			}
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Dalian_Naval_School
	icon = GFX_PRC_50s_Dalian_Naval_School
	cost = 4
	x = 7
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_PLAN
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_14 = -0.3
			tooltip = PRC_50s_People_s_Liberation_Army_naval_change
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_26 = 0.1
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_27 = -0.1
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_The_Front_Line_of_Defence_Against_Imperialism
	icon = GFX_PRC_50s_The_Front_Line_of_Defence_Against_Imperialism
	cost = 4
	x = 9
	y = 2
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Establish_PLAN
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_32 = 0.2
			tooltip = PRC_50s_People_s_Liberation_Army_naval_change
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_29 = -0.1
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_30 = 0.2
		}
		random_owned_controlled_state = {
			limit = {
				is_coastal = yes
			}
			add_building_construction = {
				type = coastal_bunker
				province = {
					all_provinces = yes
					limit_to_coastal = yes
				}
				level = 2
				instant_build = yes
			}
		}
		random_owned_controlled_state = {
			limit = {
				is_coastal = yes
			}
			add_building_construction = {
				type = coastal_bunker
				province = {
					all_provinces = yes
					limit_to_coastal = yes
				}
				level = 2
				instant_build = yes
			}
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Upgrade_Conventional_Fleet
	icon = GFX_PRC_50s_Upgrade_Conventional_Fleet
	cost = 4
	x = 7
	y = 3
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Receive_KMT_Ships
	}
	prerequisite = {
		focus = PRC_50s_Dalian_Naval_School
	}
	prerequisite = {
		focus = PRC_50s_The_Front_Line_of_Defence_Against_Imperialism
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_24 = 0.1
			tooltip = PRC_50s_People_s_Liberation_Army_naval_change
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_25 = 0.1
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_26 = 0.1
		}
		add_tech_bonus = {
			bonus = 0.25
			uses = 3
			category = naval_modules_general
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Focus_on_Surface_Ships
	icon = GFX_PRC_50s_Focus_on_Surface_Ships
	cost = 4
	x = 6
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Upgrade_Conventional_Fleet
	}
	mutually_exclusive = {
		focus = PRC_50s_Expand_The_Submarine_Fleet
	}
	available = {

	}
	completion_reward = {
		add_to_variable = { PRC_50s_People_s_Liberation_Army_30 = 0.1 }
        force_update_dynamic_modifier = yes
		add_tech_bonus = {
			bonus = 0.5
			uses = 2
			category = screen_tech
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_Expand_The_Submarine_Fleet
	icon = GFX_PRC_50s_Expand_The_Submarine_Fleet
	cost = 4
	x = 8
	y = 4
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Upgrade_Conventional_Fleet
	}
	mutually_exclusive = {
		focus = PRC_50s_Focus_on_Surface_Ships
	}
	available = {

	}
	completion_reward = {
		add_to_variable = { PRC_50s_People_s_Liberation_Army_27 = -0.1 }
		force_update_dynamic_modifier = yes
		add_tech_bonus = {
			bonus = 0.5
			uses = 2
			category = submarine_tech
		}
	}
	ai_will_do = {
		factor = 1
	}
}
focus = {
	id = PRC_50s_A_Leap_Forward_for_The_Aviation_Industry
	icon = GFX_PRC_50s_A_Leap_Forward_for_The_Aviation_Industry
	cost = 3
	x = 0
	y = 5
	relative_position_id = PRC_50s_Lessons_from_Three_Major_Campaigns
	prerequisite = {
		focus = PRC_50s_Focus_on_Missile_Development
		focus = PRC_50s_Missiles_And_Aircraft_Go_Hand_in_Hand
	}
	prerequisite = {
		focus = PRC_50s_Reinforce_Hierarchy
		focus = PRC_50s_Downplay_Hierarchy
	}
	prerequisite = {
		focus = PRC_50s_Men_Over_Material
		focus = PRC_50s_Modern_Soviet_Combat_System
	}
	prerequisite = {
		focus = PRC_50s_Focus_on_Surface_Ships
		focus = PRC_50s_Expand_The_Submarine_Fleet
	}
	available = {

	}
	completion_reward = {
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_17 = -0.2
			tooltip = PRC_50s_People_s_Liberation_Army_air_change
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_19 = -0.2
		}
		add_to_variable = {
			PRC_50s_People_s_Liberation_Army_22 = -0.2
		}
		hidden_effect = {
			country_event = {
				id = PRC_50s_Rework_event.45
				days = 100
			}
		}
		custom_effect_tooltip = PRC_50s_A_Leap_Forward_for_The_Aviation_Industry_effects_tt
	}
}
##军事线






##外交线
focus = {
    id = PRC_50s_Lean_to_Soviet_Side
    icon = GFX_PRC_50s_Lean_to_Soviet_Side
    cost = 3.6
    x = 16
    y = 21
    offset = {
        x = 6
        y = -2
        trigger = {
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = not_equals
            }
            check_variable = {
                var = PRC_focus_tree_var
                value = 0
                compare = equals
            }
        }
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = equals
            }

        }
    }
    offset = {
        x = -4
        y = -10
        trigger = {
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = equals
            }
        }
    }
    mutually_exclusive = {
        focus = PRC_50s_Keep_in_Touch_with_The_USA
    }
    available = {
        has_completed_focus = PRC_50s_Liberate_The_Whole_of_China
        always = no
    }
    completion_reward = {
        set_power_balance = {
            id = PRC_Sino_Soviet_relations_bop
            set_default = yes
        }
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_Sino_Soviet_friendship
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Keep_in_Touch_with_The_USA
    icon = GFX_PRC_50s_Keep_in_Touch_with_The_USA
    cost = 3.6
    x = 2
    y = 0

    relative_position_id = PRC_50s_Lean_to_Soviet_Side
    mutually_exclusive = {
        focus = PRC_50s_Lean_to_Soviet_Side
    }
    available = {
        has_completed_focus = PRC_50s_Liberate_The_Whole_of_China
        custom_trigger_tooltip = { tooltip = PRC_50s_western_alignment_tt has_country_flag = PRC_50s_western_alignment_chosen country_exists = USA NOT = { has_war_with = USA } }
    }
    completion_reward = {

    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = equals
            }

        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Establish_Contacts_With_the_Outside_World
    icon = GFX_PRC_50s_Establish_Contacts_With_the_Outside_World
    cost = 3
    x = 1
    y = 1
    relative_position_id = PRC_50s_Lean_to_Soviet_Side
    prerequisite = {
        focus = PRC_50s_Lean_to_Soviet_Side
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 0
                compare = equals
            }

        }
    }
    available = {
        has_completed_focus = PRC_50s_Found_The_People_s_Republic_of_China
    }
    completion_reward = {
        PRC_50s_dip_international_credibility_change = yes
        country_event = {
            id = PRC_50s_Rework_event.50
        }
    }
    ai_will_do = {
        factor = 1000
    }
}
focus = {
    id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    icon = GFX_PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    cost = 3
    x = -9
    y = 1
    relative_position_id = PRC_50s_Establish_Contacts_With_the_Outside_World
    prerequisite = {
        focus = PRC_50s_Establish_Contacts_With_the_Outside_World
    }
    available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe_availability_tt2 has_global_flag = ROC_taiwan }
	}
    completion_reward = {
        PRC_50s_dip_international_credibility_change = yes
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.51
                days = 20
            }
        }
        news_event = {
            id = PRC_Focus.21
            days = 1
        }
		custom_effect_tooltip = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe_effects_tt
	}
    ai_will_do = {
        factor = 1
        modifier = {
            factor = 1000
            date > 1949.12.29
        }
    }
}
focus = {
    id = PRC_50s_Close_Cooperation_with_East_Bloc
    icon = GFX_PRC_50s_Close_Cooperation_with_East_Bloc
    cost = 3.6
    x = -2
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    }
    completion_reward = {
        PRC_50s_dip_eastern_bloc_integration_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Sino-Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance
    icon = GFX_PRC_50s_Sino_Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance
    cost = 3.6
    x = 0
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    }
    completion_reward = {
		if = {
			limit = { country_exists = SOV NOT = { has_war_with = SOV } NOT = { has_country_flag = PRC_SOV_treaty_requested } }
			set_country_flag = PRC_SOV_treaty_requested
			SOV = { country_event = { id = PRC_50s_Rework_event.306 } }
		}
	}
    ai_will_do = {
        base = 1
    }
	available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_soviet_request_ready_tt country_exists = SOV NOT = { has_war_with = SOV } }
	}
	bypass = {
		NOT = { country_exists = SOV }
	}
}
focus = {
    id = PRC_50s_Contact_with_Capitalist_Countries
    icon = GFX_PRC_50s_Contact_with_Capitalist_Countries
    cost = 3.6
    x = 2
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    }
    completion_reward = {
        PRC_50s_dip_international_credibility_change = yes
        every_country = {
            limit = {
                OR = {
                    tag = SWE
                    tag = SWI
                    tag = NOR
                    tag = DEN
                    tag = FIN
                }
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Chairman_Khrushchev
    icon = GFX_PRC_50s_Chairman_Khrushchev
    cost = 1
    x = -5
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Close_Cooperation_with_East_Bloc
    }
    prerequisite = {
        focus = PRC_50s_Sino-Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance
    }
    prerequisite = {
        focus = PRC_50s_Contact_with_Capitalist_Countries
    }
    allow_branch = {

    }
    available = {
        SOV = {
            has_country_leader = {
                name = "Nikita Khrushchev"
                ruling_only = yes
            }
        }
		country_exists = SOV
	}
    completion_reward = {
        if = {
	limit = { custom_trigger_tooltip = { tooltip = PRC_50s_soviet_treaty_required_tt has_country_flag = PRC_SOV_treaty_accepted } }
	add_power_balance_modifier = {
	            id = PRC_Sino_Soviet_relations_bop
	            modifier = PRC_Sino_Soviet_split
	        }
}
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Be_Wary_of_His_Reckless_Policy
    icon = GFX_PRC_50s_Be_Wary_of_His_Reckless_Policy
    cost = 3.6
    x = -6
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Chairman_Khrushchev
    }
    mutually_exclusive = {
        focus = PRC_50s_Let_Go_of_Excessive_Ethnic_Sentiment
    }
    completion_reward = {
        add_power_balance_value = {
            id = PRC_Sino_Soviet_relations_bop
            value = -0.1
        }
        add_political_power = 100
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Let_Go_of_Excessive_Ethnic_Sentiment
    icon = GFX_PRC_50s_Let_Go_of_Excessive_Ethnic_Sentiment
    cost = 3.6
    x = -4
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Chairman_Khrushchev
    }
    mutually_exclusive = {
        focus = PRC_50s_Be_Wary_of_His_Reckless_Policy
    }
    completion_reward = {
        remove_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_Sino_Soviet_split
        }
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_Sino_Soviet_split_2
        }
        add_political_power = -50
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 0 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Chairman_Beria
    icon = GFX_PRC_50s_Chairman_Beria
    cost = 1
    x = -1
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Close_Cooperation_with_East_Bloc
    }
    prerequisite = {
        focus = PRC_50s_Sino-Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance
    }
    prerequisite = {
        focus = PRC_50s_Contact_with_Capitalist_Countries
    }
    allow_branch = {

    }
    available = {
        SOV = {
            has_country_leader = {
                name = "Lavrentiy Beria"
                ruling_only = yes
            }
        }
		country_exists = SOV
	}
    completion_reward = {
		if = {
			limit = { country_exists = SOV SOV = { has_country_leader = { name = "Lavrentiy Beria" ruling_only = yes } } }
			add_political_power = 25
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Chairman_Marinkov
    icon = GFX_PRC_50s_Chairman_Marinkov
    cost = 1
    x = 3
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Close_Cooperation_with_East_Bloc
    }
    prerequisite = {
        focus = PRC_50s_Sino-Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance
    }
    prerequisite = {
        focus = PRC_50s_Contact_with_Capitalist_Countries
    }
    allow_branch = {

    }
    available = {
        SOV = {
            has_country_leader = {
                name = "Georgy Malenkov"
                ruling_only = yes
            }
        }
		country_exists = SOV
	}
    completion_reward = {
		if = {
			limit = { country_exists = SOV SOV = { has_country_leader = { name = "Georgy Malenkov" ruling_only = yes } } }
			add_political_power = 25
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Focus_on_People_s_Living_Standards
    icon = GFX_PRC_50s_Focus_on_People_s_Living_Standards
    cost = 3.6
    x = 2
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Chairman_Marinkov
    }
    mutually_exclusive = {
        focus = PRC_50s_Strengthen_Defence_Cooperation_with_USSR
    }
    completion_reward = {
		if = {
			limit = { check_variable = { welfare_level_value < 20 } }
			increase_welfare_rate = yes
		}
	}
    ai_will_do = {
        base = 1
    }
	bypass = {
		check_variable = { welfare_level_value > 19 }
	}
}
focus = {
    id = PRC_50s_Denounce_the_Beria_Coup
    icon = GFX_PRC_50s_Denounce_the_Beria_Coup
    cost = 3.6
    x = -2
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Chairman_Beria
    }
    mutually_exclusive = {
        focus = PRC_50s_Ignore_Political_Changes_in_USSR
    }
    completion_reward = {
        if = {
	limit = { custom_trigger_tooltip = { tooltip = PRC_50s_soviet_treaty_required_tt has_country_flag = PRC_SOV_treaty_accepted } }
	add_power_balance_modifier = {
	            id = PRC_Sino_Soviet_relations_bop
	            modifier = PRC_Sino_Soviet_split
	        }
}
        add_political_power = 50
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Ignore_Political_Changes_in_USSR
    icon = GFX_PRC_50s_Ignore_Political_Changes_in_USSR
    cost = 3.6
    x = 0
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Chairman_Beria
    }
    mutually_exclusive = {
        focus = PRC_50s_Denounce_the_Beria_Coup
    }
    completion_reward = {
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_Sino_Soviet_split_3
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_The_Continuation_of_Stalin_s_Policy
    icon = GFX_PRC_50s_The_Continuation_of_Stalin_s_Policy
    cost = 1
    x = 5
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Close_Cooperation_with_East_Bloc
    }
    prerequisite = {
        focus = PRC_50s_Sino-Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance
    }
    prerequisite = {
        focus = PRC_50s_Contact_with_Capitalist_Countries
    }
    allow_branch = {

    }
    available = {
        OR = {
            SOV = {
                has_country_leader = {
                    name = "Lazar Kaganovich"
                    ruling_only = yes
                }
            }
            AND = {
                date > 1953.10.1
                SOV = {
                    has_country_leader = {
                        name = "Joseph Stalin"
                        ruling_only = yes
                    }
                }
            }

        }
		country_exists = SOV
	}
    completion_reward = {
		if = {
			limit = { country_exists = SOV OR = { SOV = { has_country_leader = { name = "Lazar Kaganovich" ruling_only = yes } } AND = { date > 1953.10.1 SOV = { has_country_leader = { name = "Joseph Stalin" ruling_only = yes } } } } }
			add_political_power = 25
			custom_effect_tooltip = PRC_50s_soviet_policy_continues_tt
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Strengthen_Defence_Cooperation_with_USSR
    icon = GFX_PRC_50s_Strengthen_Defence_Cooperation_with_USSR
    cost = 3.6
    x = 4
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Chairman_Marinkov
        focus = PRC_50s_The_Continuation_of_Stalin_s_Policy
    }
    mutually_exclusive = {
        focus = PRC_50s_Learn_from_The_Soviet_s_Industrial_Management_Experience
        focus = PRC_50s_Focus_on_People_s_Living_Standards
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
        add_offsite_building = {
            type = arms_factory
            level = 1
        }
        add_to_variable = {
            PRC_50s_People_s_Liberation_Army_14 = -0.2
            tooltip = PRC_50s_People_s_Liberation_Army_land_change
        }
        add_to_variable = {
            PRC_50s_People_s_Liberation_Army_11 = 0.05
        }
        add_to_variable = {
            PRC_50s_People_s_Liberation_Army_12 = 0.05
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Learn_from_The_Soviet_s_Industrial_Management_Experience
    icon = GFX_PRC_50s_Learn_from_The_Soviet_s_Industrial_Management_Experience
    cost = 3.6
    x = 6
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_The_Continuation_of_Stalin_s_Policy
    }
    mutually_exclusive = {
        focus = PRC_50s_Strengthen_Defence_Cooperation_with_USSR
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
        add_offsite_building = {
            type = industrial_complex
            level = 1
        }
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_Sino_Soviet_civ_coperation
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_The_Twentieth_Congress_of_CPSU
    icon = GFX_PRC_50s_The_Twentieth_Congress_of_CPSU
    cost = 3.6
    x = 0
    y = 4
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Be_Wary_of_His_Reckless_Policy
        focus = PRC_50s_Let_Go_of_Excessive_Ethnic_Sentiment
        focus = PRC_50s_Denounce_the_Beria_Coup
        focus = PRC_50s_Ignore_Political_Changes_in_USSR
        focus = PRC_50s_Focus_on_People_s_Living_Standards
        focus = PRC_50s_Strengthen_Defence_Cooperation_with_USSR
        focus = PRC_50s_Learn_from_The_Soviet_s_Industrial_Management_Experience
    }
    available = {
        date > 1956.2.24
        country_exists = SOV
    }
    completion_reward = {
        if = {
	limit = { custom_trigger_tooltip = { tooltip = PRC_50s_soviet_treaty_required_tt has_country_flag = PRC_SOV_treaty_accepted } }
	remove_power_balance_modifier = {
	            id = PRC_Sino_Soviet_relations_bop
	            modifier = PRC_Sino_Soviet_friendship
	        }
}
        if = {
	limit = { custom_trigger_tooltip = { tooltip = PRC_50s_soviet_treaty_required_tt has_country_flag = PRC_SOV_treaty_accepted } }
	add_power_balance_modifier = {
	            id = PRC_Sino_Soviet_relations_bop
	            modifier = PRC_Sino_Soviet_The_Twentieth_Congress_of_CPSU
	        }
}
    }
    ai_will_do = {
        base = 1
    }
	bypass = {
		NOT = { country_exists = SOV }
	}
}
focus = {
    id = PRC_50s_Gradual_Gap
    icon = GFX_PRC_50s_Gradual_Gap
    cost = 3.6
    x = -5
    y = 5
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_The_Twentieth_Congress_of_CPSU
    }
    mutually_exclusive = {
        focus = PRC_50s_Continue_Sino-Soviet_Honeymoon
    }
    available = {
        OR = {
            has_completed_focus = PRC_50s_Chairman_Khrushchev
            has_completed_focus = PRC_50s_Chairman_Beria
        }
    }
    completion_reward = {
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_Sino_Soviet_Gradual_Gap
        }
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Contact_with_Albania
    icon = GFX_PRC_50s_Contact_with_Albania
    cost = 3.6
    x = -6
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Gradual_Gap
    }
    completion_reward = {
        ALB = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Maintain_Friendship_with_DPRK
    icon = GFX_PRC_50s_Maintain_Friendship_with_DPRK
    cost = 3.6
    x = -4
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Gradual_Gap
    }
    completion_reward = {
        KPA = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Emerging_Forces_Pact
    icon = GFX_PRC_50s_Emerging_Forces_Pact
    cost = 3.6
    x = -5
    y = 8
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Contact_with_Albania
    }
    prerequisite = {
        focus = PRC_50s_Maintain_Friendship_with_DPRK
    }
    prerequisite = {
        focus = PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
        focus = PRC_50s_Strengthen_Theoretical_Study
    }
    mutually_exclusive = {
        focus = PRC_50s_Walk_Alone
    }
    completion_reward = {
        create_faction = Emerging_Forces_Pact
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Respond_to_Polish_And_Hungarian_Events
    icon = GFX_PRC_50s_Respond_to_Polish_And_Hungarian_Events
    cost = 3.6
    x = 0
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_The_Twentieth_Congress_of_CPSU
    }
    available = {
        date > 1956.10.23
        country_exists = SOV
        OR = { country_exists = POL country_exists = HUN }
    }
    completion_reward = {
        if = {
	limit = { custom_trigger_tooltip = { tooltip = PRC_50s_soviet_treaty_required_tt has_country_flag = PRC_SOV_treaty_accepted } }
	add_power_balance_modifier = {
	            id = PRC_Sino_Soviet_relations_bop
	            modifier = PRC_Sino_Soviet_Polish_And_Hungarian_Events
	        }
}
    }
    ai_will_do = {
        base = 1
    }
	bypass = {
		OR = { NOT = { country_exists = SOV } NOT = { country_exists = POL country_exists = HUN } }
	}
}
focus = {
    id = PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
    icon = GFX_PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
    cost = 3.6
    x = -1
    y = 7
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Respond_to_Polish_And_Hungarian_Events
    }
    mutually_exclusive = {
        focus = PRC_50s_Strengthen_Theoretical_Study
    }
    completion_reward = {
        set_temp_variable = { PRC_Pop_n_temp = 2 }
        set_temp_variable = { PRC_Pop_a_temp = -2 }
        set_temp_variable = { PRC_Pop_i_temp = -1 }
        PRC_Pop_attitude_effect = yes
        PRC_Pop_influence_effect = yes
        set_temp_variable = { PRC_Pop_n_temp = 3 }
        set_temp_variable = { PRC_Pop_a_temp = -2 }
        set_temp_variable = { PRC_Pop_i_temp = -2 }
        PRC_Pop_attitude_effect = yes
        PRC_Pop_influence_effect = yes
        set_temp_variable = { PRC_Pop_n_temp = 7 }
        set_temp_variable = { PRC_Pop_a_temp = 4 }
        set_temp_variable = { PRC_Pop_i_temp = 3 }
        PRC_Pop_attitude_effect = yes
        PRC_Pop_influence_effect = yes
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
        }
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Strengthen_Theoretical_Study
    icon = GFX_PRC_50s_Strengthen_Theoretical_Study
    cost = 3.6
    x = 1
    y = 7
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Respond_to_Polish_And_Hungarian_Events
    }
    mutually_exclusive = {
        focus = PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
    }
    completion_reward = {
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
        }
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Walk_Alone
    icon = GFX_PRC_50s_Walk_Alone
    cost = 3.6
    x = 0
    y = 8
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
        focus = PRC_50s_Strengthen_Theoretical_Study
    }
    prerequisite = {
        focus = PRC_50s_Contact_with_Albania
        focus = PRC_50s_Dispatch_of_Labour_to_USSR
    }
    prerequisite = {
        focus = PRC_50s_Maintain_Friendship_with_DPRK
        focus = PRC_50s_Industrial_Technology_Cooperation_with_East_Bloc
    }
    mutually_exclusive = {
        focus = PRC_50s_Emerging_Forces_Pact
    }
    mutually_exclusive = {
        focus = PRC_50s_Become_a_Warsaw_Pact_Observer
    }
    completion_reward = {
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_50s_Walk_Alone
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Continue_Sino-Soviet_Honeymoon
    icon = GFX_PRC_50s_Continue_Sino-Soviet_Honeymoon
    cost = 3.6
    x = 5
    y = 5
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_The_Twentieth_Congress_of_CPSU
    }
    mutually_exclusive = {
        focus = PRC_50s_Gradual_Gap
    }
    available = {
        OR = {
            has_completed_focus = PRC_50s_The_Continuation_of_Stalin_s_Policy
            has_completed_focus = PRC_50s_Chairman_Marinkov
        }
    }
    completion_reward = {
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_50s_Continue_Sino-Soviet_Honeymoon
        }
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 0 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 4 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Dispatch_of_Labour_to_USSR
    icon = GFX_PRC_50s_Dispatch_of_Labour_to_USSR
    cost = 3.6
    x = 4
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Continue_Sino-Soviet_Honeymoon
    }
    completion_reward = {
        if = {
            limit = { country_exists = SOV }
            SOV = { add_ideas = PRC_Sino_Soviet_relations_bop_Dispatch_of_Chinese_labor }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Industrial_Technology_Cooperation_with_East_Bloc
    icon = GFX_PRC_50s_Industrial_Technology_Cooperation_with_East_Bloc
    cost = 3.6
    x = 6
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Continue_Sino-Soviet_Honeymoon
    }
    completion_reward = {
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_50s_Industrial_Technology_Cooperation_with_East_Bloc
        }
        PRC_50s_dip_eastern_bloc_integration_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Become_a_Warsaw_Pact_Observer
    icon = GFX_PRC_50s_Become_a_Warsaw_Pact_Observer
    cost = 3.6
    x = 5
    y = 8
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Europe
    prerequisite = {
        focus = PRC_50s_Dispatch_of_Labour_to_USSR
    }
    prerequisite = {
        focus = PRC_50s_Industrial_Technology_Cooperation_with_East_Bloc
    }
    prerequisite = {
        focus = PRC_50s_Reflect_on_The_Implementation_of_Democratic_Centralism
        focus = PRC_50s_Strengthen_Theoretical_Study
    }
    mutually_exclusive = {
        focus = PRC_50s_Walk_Alone
    }
    completion_reward = {
        add_power_balance_modifier = {
            id = PRC_Sino_Soviet_relations_bop
            modifier = PRC_50s_Become_a_Warsaw_Pact_Observer
        }
        give_guarantee = SOV
        SOV = { give_guarantee = PRC }
        give_military_access = SOV
        SOV = { give_military_access = PRC }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    icon = GFX_PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    cost = 3
    x = 5
    y = 1
    relative_position_id = PRC_50s_Establish_Contacts_With_the_Outside_World
    prerequisite = {
        focus = PRC_50s_Establish_Contacts_With_the_Outside_World
    }
    available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia_availability_tt has_global_flag = CCW_Over }
		custom_trigger_tooltip = { tooltip = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia_availability_tt2 has_global_flag = ROC_taiwan }
	}
    completion_reward = {
        PRC_50s_dip_international_credibility_change = yes
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.55
                days = 30
            }
        }
        news_event = {
            id = PRC_Focus.22
            days = 1
        }
		custom_effect_tooltip = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia_effects_tt
	}
    ai_will_do = {
        factor = 1
        modifier = {
            factor = 1000
            date > 1950.1.20
        }
    }
}
focus = {
    id = PRC_50s_Sino-India_Treaty_of_Friendship_and_Mutual_Assistance
    icon = GFX_PRC_50s_Sino-India_Treaty_of_Friendship_and_Mutual_Assistance
    cost = 3.6
    x = -4
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        RAJ = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Establish_Friendly_Relations_with_The_New_Burmese_Regime
    icon = GFX_PRC_50s_Establish_Friendly_Relations_with_The_New_Burmese_Regime
    cost = 3.6
    x = -2
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    }
    available = {
        date > 1950.01.01
    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        BRM = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
        modifier = {
            factor = 1000
            date > 1950.05.20
        }
    }
}
focus = {
    id = PRC_50s_Make_Friends_with_Sukarno_Regime
    icon = GFX_PRC_50s_Make_Friends_with_Sukarno_Regime
    cost = 3.6
    x = 0
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    }
    available = {
    }
    bypass = {

    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        INO = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Economic_And_Trade_Agreement_with_Ceylon
    icon = GFX_PRC_50s_Economic_And_Trade_Agreement_with_Ceylon
    cost = 3.6
    x = 2
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    }
    available = {
        date > 1952.09.01
    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        SRL = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
        modifier = {
            factor = 1000
            date > 1952.09.15
        }
    }
}
focus = {
    id = PRC_50s_Conced_on_The_Border_Issue
    icon = GFX_PRC_50s_Conced_on_The_Border_Issue
    cost = 3.6
    x = -5
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Sino-India_Treaty_of_Friendship_and_Mutual_Assistance
    }
    mutually_exclusive = {
        focus = PRC_50s_Refuse_to_Recognize_McMahon_Line
    }
    available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Conced_on_The_Border_Issue_availability_tt has_global_flag = Bandung_Conference_flag }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        add_political_power = -50
        RAJ = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.54
                days = 30
            }
        }
		custom_effect_tooltip = PRC_50s_Conced_on_The_Border_Issue_effects_tt
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Refuse_to_Recognize_McMahon_Line
    icon = GFX_PRC_50s_Refuse_to_Recognize_McMahon_Line
    cost = 3.6
    x = -3
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Sino-India_Treaty_of_Friendship_and_Mutual_Assistance
    }
    mutually_exclusive = {
        focus = PRC_50s_Conced_on_The_Border_Issue
    }
    available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Refuse_to_Recognize_McMahon_Line_availability_tt has_global_flag = Bandung_Conference_flag }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 0 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_political_power = 50
        RAJ = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_worsen
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_worsen
            }
        }
        PRC_50s_Economic_cooperation_among_Asian_countries_de = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Ask_for_Aksai_Chin
    icon = GFX_PRC_50s_Ask_for_Aksai_Chin
    cost = 3.6
    x = -2
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    available = {
    }
    bypass = {
        NOT = {
           873  = {
            is_owned_by = PRC
        }
        }
	}
    prerequisite = {
        focus = PRC_50s_Refuse_to_Recognize_McMahon_Line
    }
    mutually_exclusive = {
        focus = PRC_50s_Carry_forward_The_Spirit_of_Bandung_Conference
    }
    completion_reward = {
        873 = {
        add_building_construction = {
            type = bunker
            province = {
                all_provinces = yes
                limit_to_border = yes
            }
            level = 4
            instant_build = yes
        }
        add_building_construction = {
            type = infrastructure
            level = 3
            instant_build = yes
        }
    }

}

    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Adhere_to_The_Five_Principles_of_Peaceful_Coexistence
    icon = GFX_PRC_50s_Adhere_to_The_Five_Principles_of_Peaceful_Coexistence
    cost = 3.6
    x = -1
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Sino-India_Treaty_of_Friendship_and_Mutual_Assistance
    }
    prerequisite = {
        focus = PRC_50s_Establish_Friendly_Relations_with_The_New_Burmese_Regime
    }
    prerequisite = {
        focus = PRC_50s_Make_Friends_with_Sukarno_Regime
    }
    prerequisite = {
        focus = PRC_50s_Economic_And_Trade_Agreement_with_Ceylon
    }
    available = {
        date > 1953.07.01
    }
    completion_reward = {
        every_country = {
            limit = {
                OR = {
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_2
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_3
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_4
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_5
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_6
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_7
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_8
                }
                NOT = {
                    tag = PRC
                }
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
        modifier = {
            factor = 1000
            date > 1953.07.01
        }
    }
}
focus = {
    id = PRC_50s_Import_Pakistani_Cotton
    icon = GFX_PRC_50s_Import_Pakistani_Cotton
    cost = 3.6
    x = 1
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Make_Friends_with_Sukarno_Regime
    }
    prerequisite = {
        focus = PRC_50s_Economic_And_Trade_Agreement_with_Ceylon
    }
    available = {
        date > 1953.02.26
    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        PAK = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
        modifier = {
            factor = 1000
            date > 1953.02.26
        }
    }
}
focus = {
    id = PRC_50s_Propose_Sino-India_Trade_Agreement
    icon = GFX_PRC_50s_Propose_Sino-India_Trade_Agreement
    cost = 3.6
    x = -6
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Conced_on_The_Border_Issue
    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        RAJ = {
            random_owned_state = {
                limit = {
                    free_building_slots = {
                        building = industrial_complex
                        size > 1
                        include_locked = no
                    }
                }
                add_building_construction = {
                    type = industrial_complex
                    level = 1
                    instant_build = yes
                }
            }
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        }
        add_ideas = PRC_50s_Propose_Sino-India_Trade_Agreement
        random_owned_state = {
            limit = {
                free_building_slots = {
                    building = industrial_complex
                    size > 0
                    include_locked = no
                }
            }
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Reinforcement_for_The_Sino-India_Border
    icon = GFX_PRC_50s_Reinforcement_for_The_Sino-India_Border
    cost = 3.6
    x = -4
    y = 4
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Conced_on_The_Border_Issue
        focus = PRC_50s_Refuse_to_Recognize_McMahon_Line
    }
    completion_reward = {
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 0 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        every_state = {
            limit = {
                OR = {
                    is_owned_by = TIB
                    is_core_of = TIB
                }
                any_neighbor_state = {
                    is_owned_by = RAJ
                }
            }
            add_building_construction = {
                type = bunker
                province = {
                    all_provinces = yes
                    limit_to_border = yes
                }
                level = 3
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Carry_forward_The_Spirit_of_Bandung_Conference
    icon = GFX_PRC_50s_Carry_forward_The_Spirit_of_Bandung_Conference
    cost = 3.6
    x = 0
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Make_Friends_with_Sukarno_Regime
    }
    prerequisite = {
        focus = PRC_50s_Import_Pakistani_Cotton
    }
    available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Carry_forward_The_Spirit_of_Bandung_Conference_availability_tt has_global_flag = Bandung_Conference_flag }
    }
    mutually_exclusive = {
        focus = PRC_50s_Ask_for_Aksai_Chin
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Promote_Relations_with_Indochina
    icon = GFX_PRC_50s_Promote_Relations_with_Indochina
    cost = 3.6
    x = 4
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    }
    completion_reward = {
		if = {
			limit = { country_exists = VIN NOT = { has_global_flag = Indochina_War_Over } }
			indochina_struggle_add_communist_diplomatic_points = yes
		}
		else_if = {
			limit = { country_exists = VIN has_global_flag = Indochina_War_Over }
			VIN = {
				add_opinion_modifier = { target = PRC modifier = small_increase }
				reverse_add_opinion_modifier = { target = PRC modifier = small_increase }
			}
		}
	}
    ai_will_do = {
        base = 1
    }
	available = {
		country_exists = VIN
	}
	bypass = {
		has_global_flag = Indochina_War_Over
		NOT = { country_exists = VIN }
	}
}
focus = {
    id = PRC_50s_Aid_to_the_Mongolian_People_s_Republic
    icon = GFX_PRC_50s_Aid_to_the_Mongolian_People_s_Republic
    cost = 3.6
    x = 6
    y = 1
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    }
    available = {
        date > 1955.01.01
    }
    completion_reward = {
        add_political_power = 40
        every_country = {
            limit = {
                OR = {
                    tag = MON
                    tag = MEN
                }
                exists = yes
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
		if = {
			limit = { country_exists = MON NOT = { has_war_with = MON } NOT = { has_country_flag = PRC_50s_mon_aid_sent } }
			set_country_flag = PRC_50s_mon_aid_sent
			MON = { country_event = { id = PRC_50s_Rework_event.302 } }
		}
		else_if = {
			limit = { NOT = { country_exists = MON } country_exists = MEN NOT = { has_war_with = MEN } NOT = { has_country_flag = PRC_50s_mon_aid_sent } }
			set_country_flag = PRC_50s_mon_aid_sent
			MEN = { country_event = { id = PRC_50s_Rework_event.302 } }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Send_Military_Advisory_Mission_to_PAVN
    icon = GFX_PRC_50s_Send_Military_Advisory_Mission_to_PAVN
    cost = 3.6
    x = 5
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Promote_Relations_with_Indochina
    }
    mutually_exclusive = {
        focus = PRC_50s_Send_Volunteer_to_Vietnam
    }
    completion_reward = {
        add_command_power = -50
        add_manpower = -1000
        VIN = {
            add_ideas = PRC_50s_Send_Military_Advisory_Mission_to_PAVN
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Send_Volunteer_to_Vietnam
    icon = GFX_PRC_50s_Send_Volunteer_to_Vietnam
    cost = 3.6
    x = 3
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Promote_Relations_with_Indochina
    }
    mutually_exclusive = {
        focus = PRC_50s_Send_Military_Advisory_Mission_to_PAVN
    }
    completion_reward = {
        add_manpower = -12000
        VIN = {
            add_equipment_to_stockpile = {
                producer = PRC
                type = infantry_equipment
                amount = 3000
            }
            division_template = {
                name = "China volunteers"
                regiments = {
                    infantry = { x = 0 y = 0 }
                    infantry = { x = 0 y = 1 }
                    artillery = { x = 0 y = 2 }
                    artillery = { x = 0 y = 3 }
                    artillery = { x = 0 y = 4 }
                    infantry = { x = 1 y = 0 }
                    infantry = { x = 1 y = 1 }
                    artillery = { x = 1 y = 2 }
                    artillery = { x = 1 y = 3 }
                    artillery = { x = 1 y = 4 }
                    infantry = { x = 2 y = 0 }
                    infantry = { x = 2 y = 1 }
                    artillery = { x = 2 y = 2 }
                    heavy_artillery = { x = 2 y = 3 }
                    heavy_artillery = { x = 2 y = 4 }
                    auto_cannon	= { x = 3 y = 0 }
                }
                support = {
                    recon = { x = 0 y = 0 }
                    engineer = { x = 0 y = 1 }
                    signal_company = { x = 0 y = 2 }
                    logistics_company = { x = 0 y = 3 }
                    field_hospital = { x = 0 y = 4 }
                    direct_fire_gun_support = { x = 1 y = 0 }
                    light_artillery_support = { x = 1 y = 1 }
                    artillery_support = { x = 1 y = 2 }
                    heavy_artillery_support = { x = 1 y = 3 }
                    maintenance_company = { x = 1 y = 4 }
                }
            }
            random_owned_controlled_state = {
                create_unit = {
                    division = "name = \"China volunteers\" division_template = \"China volunteers\"  start_experience_factor = 0.8 start_equipment_factor = 0.9"
                    allow_spawning_on_enemy_provs = yes
                    owner = VIN
                }
                create_unit = {
                    division = "name = \"China volunteers\" division_template = \"China volunteers\"  start_experience_factor = 0.8 start_equipment_factor = 0.9"
                    allow_spawning_on_enemy_provs = yes
                    owner = VIN
                }
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Support_Nasser_Regime
    icon = GFX_PRC_50s_Support_Nasser_Regime
    cost = 3.6
    x = 7
    y = 2
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Aid_to_the_Mongolian_People_s_Republic
    }
    available = {
        EGY = {
            has_government = nationalist
        }
    }
    bypass = {
        date > 1953.01.01
        EGY = {
            NOT = { has_government = nationalist }
        }
    }
    completion_reward = {
        add_political_power = 40
        EGY = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
		if = {
			limit = { country_exists = EGY NOT = { has_war_with = EGY } NOT = { has_country_flag = PRC_50s_egy_aid_sent } }
			set_country_flag = PRC_50s_egy_aid_sent
			EGY = { country_event = { id = PRC_50s_Rework_event.303 } }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Economic_Cooperation_with_Cambodia
    icon = GFX_PRC_50s_Economic_Cooperation_with_Cambodia
    cost = 3.6
    x = 2
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Send_Military_Advisory_Mission_to_PAVN
        focus = PRC_50s_Send_Volunteer_to_Vietnam
    }
    prerequisite = {
        focus = PRC_50s_Support_Nasser_Regime
    }
    completion_reward = {
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        CAM = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Economic_Aid_to_CPV
    icon = GFX_PRC_50s_Economic_Aid_to_CPV
    cost = 3.6
    x = 4
    y = 3
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Send_Military_Advisory_Mission_to_PAVN
        focus = PRC_50s_Send_Volunteer_to_Vietnam
    }
    prerequisite = {
        focus = PRC_50s_Support_Nasser_Regime
    }
    completion_reward = {
        add_political_power = 100
		if = {
			limit = { country_exists = VIN NOT = { has_war_with = VIN } NOT = { has_country_flag = PRC_50s_vin_aid_sent } }
			set_country_flag = PRC_50s_vin_aid_sent
			VIN = { country_event = { id = PRC_50s_Rework_event.304 } }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Pan-Asian_Diplomacy
    icon = GFX_PRC_50s_Pan-Asian_Diplomacy
    cost = 3.6
    x = 0
    y = 4
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Carry_forward_The_Spirit_of_Bandung_Conference
        focus = PRC_50s_Ask_for_Aksai_Chin
    }
    prerequisite = {
        focus = PRC_50s_Economic_Cooperation_with_Cambodia
    }
    prerequisite = {
        focus = PRC_50s_Economic_Aid_to_CPV
    }
    available = {
        has_completed_focus = PRC_50s_Economic_Aid_to_CPV
    }
    completion_reward = {
        every_country = {
            limit = {
                OR = {
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_2
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_3
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_4
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_5
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_6
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_7
                    has_idea = PRC_50s_Economic_cooperation_among_Asian_countries_8
                }
                NOT = {
                    tag = PRC
                }
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
        }
        PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
    }
    ai_will_do = {
        base = 1
    }
}

focus = {
    id = PRC_50s_reach_border_treaties_with_neighboring_countries
    icon = GFX_PRC_50s_reach_border_treaties_with_neighboring_countries
    cost = 3.6
    x = 1
    y = 7
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Pan-Asian_Diplomacy
    }
    completion_reward = {
		if = {
			limit = { NOT = { has_country_flag = PRC_50s_border_pact_requested } any_neighbor_country = { exists = yes NOT = { has_war_with = ROOT } NOT = { has_non_aggression_pact_with = ROOT } } }
			set_country_flag = PRC_50s_border_pact_requested
			set_country_flag = PRC_50s_border_pact_pending
			random_neighbor_country = {
				limit = { exists = yes NOT = { has_war_with = ROOT } NOT = { has_non_aggression_pact_with = ROOT } }
				country_event = { id = PRC_50s_Rework_event.308 }
			}
		}
	}
    ai_will_do = {
        base = 1
    }
	available = {
		any_neighbor_country = { exists = yes NOT = { has_war_with = ROOT } NOT = { has_non_aggression_pact_with = ROOT } }
	}
	bypass = {
		NOT = { any_neighbor_country = { exists = yes NOT = { has_war_with = ROOT } NOT = { has_non_aggression_pact_with = ROOT } } }
	}
}
focus = {
    id = PRC_50s_Turn_to_Revolutionary_Diplomacy
    icon = GFX_PRC_50s_Turn_to_Revolutionary_Diplomacy
    cost = 3.6
    x = -1
    y = 5
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Pan-Asian_Diplomacy
    }
    mutually_exclusive = {
        focus = PRC_50s_Maintaining_Pragmatism
    }
    allow_branch = {
#            has_completed_focus = PRC_50s_Pan-Asian_Diplomacy
    }
    available = {
        date > 1958.01.20
    }
    completion_reward = {
        add_trait = {
            character = PRC_Mao_Zedong
            ideology = mao_zedong_thought
            trait = Third_World_Champion
        }
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.57
                days = 20
            }
        }
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 0 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
        PRC_50s_Economic_cooperation_among_Asian_countries_de = yes
		custom_effect_tooltip = PRC_50s_Turn_to_Revolutionary_Diplomacy_effects_tt
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Severance_of_Economic_And_Trade_Cooperation_with_Japan
    icon = GFX_PRC_50s_Severance_of_Economic_And_Trade_Cooperation_with_Japan
    cost = 3.6
    x = -3
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Turn_to_Revolutionary_Diplomacy
    }
    completion_reward = {
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_political_power = 50
        JAP = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_new_relation_trade_worsen
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_new_relation_trade_worsen
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Denounce_Yugoslav_Revisionism
    icon = GFX_PRC_50s_Denounce_Yugoslav_Revisionism
    cost = 3.6
    x = -1
    y = 6
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Turn_to_Revolutionary_Diplomacy
    }
    completion_reward = {
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_political_power = 50
        YUG = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_worsen
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_worsen
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Help_Stabilize_Laos_Government
    icon = GFX_PRC_50s_Help_Stabilize_Laos_Government
    cost = 3.6
    x = -3
    y = 7
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Severance_of_Economic_And_Trade_Cooperation_with_Japan
    }
    prerequisite = {
        focus = PRC_50s_Denounce_Yugoslav_Revisionism
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Sign_Border_Treaty_with_Neighbouring_Countries
    icon = GFX_goal_generic_alliance
    cost = 3.6
    x = 0
    y = 7
    relative_position_id = PRC_50s_Recognized_by_The_People_s_Democracies_of_Asia
    prerequisite = {
        focus = PRC_50s_Pan-Asian_Diplomacy
    }
    allow_branch = {
        has_completed_focus = PRC_50s_Pan-Asian_Diplomacy
    }
    completion_reward = {
        set_temp_variable = { temp_v = 0 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        every_neighbor_country = {
            limit = {
                NOT = {
                    tag = RAJ
                }
                NOT = {
                    #tag = 云南反共救国军
                }
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Maintaining_Pragmatism
    icon = GFX_PRC_50s_Maintaining_Pragmatism
    cost = 3
    x = 1
    y = 1
    relative_position_id = PRC_50s_Pan-Asian_Diplomacy
    prerequisite = {
        focus = PRC_50s_Pan-Asian_Diplomacy
    }
    mutually_exclusive = {
        focus = PRC_50s_Turn_to_Revolutionary_Diplomacy
    }
    allow_branch = {
#            has_completed_focus = PRC_50s_Pan-Asian_Diplomacy
    }
    available = {
        date > 1958.01.20
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Access_to_the_Government_of_Pakistan
    icon = GFX_PRC_50s_Access_to_the_Government_of_Pakistan
    cost = 3
    x = 1
    y = 2
    relative_position_id = PRC_50s_Pan-Asian_Diplomacy
    prerequisite = {
        focus = PRC_50s_Maintaining_Pragmatism
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_political_power = 50
        every_country = {
            limit = {
                OR = {
                    tag = PAK
                }
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Guaranteeing_the_leadership_of_the_USSR_in_the_socialist_camp
    icon = GFX_PRC_50s_Guaranteeing_the_leadership_of_the_USSR_in_the_socialist_camp
    cost = 3
    x = 3
    y = 2
    relative_position_id = PRC_50s_Pan-Asian_Diplomacy
    prerequisite = {
        focus = PRC_50s_Maintaining_Pragmatism
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_political_power = -50
        every_country = {
            limit = {
                OR = {
                    tag = SOV
                }
            }
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Agreement_with_the_SouthEast_Asia_Treaty_Organization
    icon = GFX_PRC_50s_Agreement_with_the_SouthEast_Asia_Treaty_Organization
    cost = 3
    x = 3
    y = 3
    relative_position_id = PRC_50s_Pan-Asian_Diplomacy
    prerequisite = {
        focus = PRC_50s_Access_to_the_Government_of_Pakistan
    }
    prerequisite = {
        focus = PRC_50s_Guaranteeing_the_leadership_of_the_USSR_in_the_socialist_camp
    }
    completion_reward = {
        PHI = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
        SIA = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
        BRM = {
            PRC_50s_Economic_cooperation_among_Asian_countries_change = yes
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    icon = GFX_PRC_50s_Prepare_to_Intervene_in_Korean_War
    cost = 3.6
    x = 17
    y = 1
    relative_position_id = PRC_50s_Establish_Contacts_With_the_Outside_World
    prerequisite = {
        focus = PRC_50s_Establish_Contacts_With_the_Outside_World
    }

    completion_reward = {
		if = {
			limit = { country_exists = KPA country_exists = KOR KPA = { has_war_with = KOR } NOT = { has_country_flag = PRC_KPA_access_requested } }
			set_country_flag = PRC_KPA_access_requested
			KPA = { country_event = { id = PRC_50s_Rework_event.307 } }
		}
	}
    available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_korea_access_ready_tt country_exists = KPA country_exists = KOR KPA = { has_war_with = KOR } }
	}
    ai_will_do = {
        base = 1000
    }
	bypass = {
		OR = { NOT = { country_exists = KPA } NOT = { country_exists = KOR } AND = { date > 1953.12.31 NOT = { KPA = { has_war_with = KOR } } } }
	}
}
focus = {
    id = PRC_50s_Adapt_to_The_Korean_Battlefield
    icon = GFX_PRC_50s_Adapt_to_The_Korean_Battlefield
    cost = 3.6
    x = -1
    y = 1
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Prepare_to_Intervene_in_Korean_War
    }
    available = {
        has_war_with = KOR
    }
    bypass = {
        KPA = {
            NOT = {
                has_war_with = KOR
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PLAGF_equipment_capture_factor = 0.1
            tooltip = PRC_50s_People_s_Liberation_Army_land_change
        }
        add_to_variable = {
            PLAGF_supply_consumption_factor = -0.05
        }
        force_update_dynamic_modifier = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
    icon = GFX_PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
    cost = 3.6
    x = 1
    y = 1
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Prepare_to_Intervene_in_Korean_War
    }
    available = {
        has_war_with = KOR
    }
    bypass = {
        KPA = {
            NOT = {
                has_war_with = KOR
            }
        }
    }
    completion_reward = {
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.21
                days = 52
                random_days = 6
            }
            country_event = {
                id = PRC_50s_Rework_event.19
                days = 94
            }
        }
        add_timed_idea = {
            idea = PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
            days = 270
        }
        custom_effect_tooltip = PRC_Three_And_Five_Anti_Coming_tt
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Sign_A_Ceasefire_Agreement
    icon = GFX_PRC_50s_Sign_A_Ceasefire_Agreement
    cost = 3.6
    x = -1
    y = 2
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Adapt_to_The_Korean_Battlefield
    }
    prerequisite = {
        focus = PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
    }
    mutually_exclusive = {
        focus = PRC_50s_Reunification_of_The_Korean_Peninsula
    }
    available = {
    	custom_trigger_tooltip = {
    		tooltip = autocompleted_by_event
    		always = no
    	}
    }
    completion_reward = {
        if = {
            limit = {
                KPA = {
                    exists = no
                }
            }
            add_stability = -0.1
            add_war_support = -0.1
            add_political_power = -100
        }
        else_if = {
            limit = {
                KPA = {
                    exists = yes
                }
            }
            add_stability = 0.05
            add_political_power = 20
        }
        mark_focus_tree_layout_dirty = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Reunification_of_The_Korean_Peninsula
    icon = GFX_PRC_50s_Reunification_of_The_Korean_Peninsula
    cost = 3.6
    x = 1
    y = 2
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Adapt_to_The_Korean_Battlefield
    }
    prerequisite = {
        focus = PRC_50s_The_Campaign_to_Increase_Production_And_Practice_Economy
    }
    mutually_exclusive = {
        focus = PRC_50s_Sign_A_Ceasefire_Agreement
    }
    available = {
    	custom_trigger_tooltip = {
    		tooltip = autocompleted_by_event
    		always = no
    	}
    }
    completion_reward = {
        add_stability = 0.1
        add_war_support = 0.05
        add_political_power = 150
        mark_focus_tree_layout_dirty = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Rebuild_The_Leadership_of_CPK_in_Manchuria
    icon = GFX_PRC_50s_Rebuild_The_Leadership_of_CPK_in_Manchuria
    cost = 3.6
    x = -2
    y = 3
    offset = {
        x = 4
        y = 0

    }
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Sign_A_Ceasefire_Agreement
    }
    available = {
        NOT = { country_exists = KOR }
    }
    completion_reward = {
        KPA = {
            become_exiled_in = {
                target = PRC
                legitimacy = 70
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Economic_Aid_to_DPRK
    icon = GFX_PRC_50s_Economic_Aid_to_DPRK
    cost = 3.6
    x = 0
    y = 4
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Sign_A_Ceasefire_Agreement
        focus = PRC_50s_Reunification_of_The_Korean_Peninsula
    }
    completion_reward = {
        add_political_power = 40
        KPA = {
            random_owned_state = {
                limit = {
                    free_building_slots = {
                        building = industrial_complex
                        size > 1
                        include_locked = no
                    }
                }
                add_building_construction = {
                    type = industrial_complex
                    level = 1
                    instant_build = yes
                }
            }
        }
		if = {
			limit = { country_exists = KPA NOT = { has_war_with = KPA } NOT = { has_country_flag = PRC_50s_kpa_aid_sent } }
			set_country_flag = PRC_50s_kpa_aid_sent
			KPA = { country_event = { id = PRC_50s_Rework_event.305 } }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Enhance_All-round_Cooperation_with_DPRK
    icon = GFX_PRC_50s_Enhance_All-round_Cooperation_with_DPRK
    cost = 3.6
    x = 2
    y = 3
    offset = {
        x = -4
        y = 0
    }
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Reunification_of_The_Korean_Peninsula
    }
    available = {
       KPA = {
            has_military_access_to = PRC  # Fixed: changed from give_military_access (invalid trigger, it's an effect) to has_military_access
        }
    }
    completion_reward = {
        give_guarantee = KPA
        KPA = { give_guarantee = PRC }
        give_military_access = KPA
        KPA = { give_military_access = PRC }
        KPA = {
            random_owned_state = {
                limit = {
                    free_building_slots = {
                        building = industrial_complex
                        size > 1
                        include_locked = no
                    }
                }
                add_building_construction = {
                    type = industrial_complex
                    level = 1
                    instant_build = yes
                }
            }
        }
		if = {
			limit = { country_exists = KPA NOT = { has_war_with = KPA } }
			add_opinion_modifier = { target = KPA modifier = small_increase }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Ease_Relations_with_ROK
    icon = GFX_PRC_50s_Ease_Relations_with_ROK
    cost = 3.6
    x = 1
    y = 5
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {

        focus = PRC_50s_Economic_Aid_to_DPRK
    }
    mutually_exclusive = {
        focus = PRC_50s_Spark_The_Second_Korean_War
    }
    mutually_exclusive = {
        focus = PRC_50s_Maintain_Friendly_Relation_with_DPRK
    }
    mutually_exclusive = {
        focus = PRC_50s_Instigate_Yan_an_Faction_Coup
    }
    available = {
    }
    completion_reward = {
        KOR = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            random_owned_state = {
                limit = {
                    free_building_slots = {
                        building = industrial_complex
                        size > 1
                        include_locked = no
                    }
                }
                add_building_construction = {
                    type = industrial_complex
                    level = 1
                    instant_build = yes
                }
            }
        }
		if = {
			limit = { country_exists = KOR NOT = { has_war_with = KOR } }
			add_opinion_modifier = { target = KOR modifier = small_increase }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Spark_The_Second_Korean_War
    icon = GFX_PRC_50s_Spark_The_Second_Korean_War
    cost = 3.6
    x = 3
    y = 5
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Economic_Aid_to_DPRK
    }
    mutually_exclusive = {
        focus = PRC_50s_Ease_Relations_with_ROK
    }
    mutually_exclusive = {
        focus = PRC_50s_Maintain_Friendly_Relation_with_DPRK
    }
    mutually_exclusive = {
        focus = PRC_50s_Instigate_Yan_an_Faction_Coup
    }
    available = {
    	always = no
    }
    completion_reward = {
        custom_effect_tooltip = THIS_IS_WIP_TT
        declare_war_on = { target = KOR type = annex_everything }
        KPA = {
            declare_war_on = { target = KOR type = annex_everything }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Maintain_Friendly_Relation_with_DPRK
    icon = GFX_PRC_50s_Maintain_Friendly_Relation_with_DPRK
    cost = 3.6
    x = -3
    y = 5
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Economic_Aid_to_DPRK
    }
    mutually_exclusive = {
        focus = PRC_50s_Ease_Relations_with_ROK
    }
    mutually_exclusive = {
        focus = PRC_50s_Spark_The_Second_Korean_War
    }
    mutually_exclusive = {
        focus = PRC_50s_Instigate_Yan_an_Faction_Coup
    }
    completion_reward = {
        KPA = {
            add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            reverse_add_opinion_modifier = {
                target = PRC
                modifier = prc_50s_relation_improvement
            }
            random_owned_state = {
                limit = {
                    free_building_slots = {
                        building = industrial_complex
                        size > 1
                        include_locked = no
                    }
                }
                add_building_construction = {
                    type = industrial_complex
                    level = 1
                    instant_build = yes
                }
            }
        }
		if = {
			limit = { country_exists = KPA NOT = { has_war_with = KPA } }
			add_opinion_modifier = { target = KPA modifier = small_increase }
		}
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Instigate_Yan_an_Faction_Coup
    icon = GFX_PRC_50s_Instigate_Yan_an_Faction_Coup
    cost = 3.6
    x = -1
    y = 5
    relative_position_id = PRC_50s_Prepare_to_Intervene_in_Korean_War
    prerequisite = {
        focus = PRC_50s_Economic_Aid_to_DPRK
    }
    mutually_exclusive = {
        focus = PRC_50s_Ease_Relations_with_ROK
    }
    mutually_exclusive = {
        focus = PRC_50s_Spark_The_Second_Korean_War
    }
    mutually_exclusive = {
        focus = PRC_50s_Maintain_Friendly_Relation_with_DPRK
    }
    available = {
    	always = no
    }
    completion_reward = {
        #custom_effect_tooltip = PRC_50s_Instigate_Yan_an_Faction_Coup_tt
        custom_effect_tooltip = PRC_50s_Instigate_Yan_an_Faction_Coup_wip_tt
    }
}
##外交线






##一五计划线
focus = {
    id = PRC_50s_The_First_Five-year_Plan
    icon = GFX_PRC_50s_The_First_Five-year_Plan
    cost = 3.6
    x = 56
    y = 13
    offset = {
        x = -20
        y = 0
        trigger = {
            check_variable = {
                var = PRC_49_60_focus_var
                value = 1
                compare = equals
            }
        }
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 2
                compare = greater_than
            }
            check_variable = {
                var = PRC_49_60_focus_var
                value = 1
                compare = less_than
            }
        }
    }
    available = {
        has_completed_focus = PRC_50s_Establish_State_Planning_Commission
        date > 1953.01.01
    }
    completion_reward = {
        if = {
	limit = { check_variable = { development_level_value < 4 } }
	set_temp_variable = { policy_level_target_temp = development_level_value }
	add_to_temp_variable = { policy_level_target_temp = 1 }
	cwic_set_development_policy = yes
}
        set_country_flag = PRC_The_First_Five-year_Plan_flag
        unlock_decision_category_tooltip = PRC_50s_The_First_Five-year_Plan_categories
        activate_mission = PRC_50s_The_First_Five-year_Plan_mission
    }

    ai_will_do = {
        base = 1000
    }
}
focus = {
    id = PRC_50s_Develop_Frontier_Areas
    icon = GFX_PRC_50s_Develop_Frontier_Areas
    cost = 3.6
    x = -3
    y = 1
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_The_First_Five-year_Plan
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        unlock_decision_tooltip = PRC_1_FYP_develop_wasteland
        617 = {
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
        618 = {
            add_building_construction = {
                type = agri_industrial_complex
                level = 1
                instant_build = yes
            }
            add_resource = {
                type = aluminium
                amount = 10
            }
            add_resource = {
                type = tungsten
                amount = 6
            }
        }
        287 = {
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Expand_Mainland_Infrastructure
    icon = GFX_PRC_50s_Expand_Mainland_Infrastructure
    cost = 3.6
    x = 0
    y = 1
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_The_First_Five-year_Plan
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        614 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
        622 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
        605 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
        620 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
        1556 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
        716 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
        615 = {
            add_building_construction = {
                type = infrastructure
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Construct_Synthetic_Rubber_Plants
    icon = GFX_PRC_50s_Construct_Synthetic_Rubber_Plants
    cost = 3.6
    x = 3
    y = 1
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_The_First_Five-year_Plan
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        716 = {
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
        614 = {
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Invest_in_Heavy_Industry
    icon = GFX_PRC_50s_Invest_in_Heavy_Industry
    cost = 3.6
    x = -7
    y = 2
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Develop_Frontier_Areas
    }
    prerequisite = {
        focus = PRC_50s_Expand_Mainland_Infrastructure
    }
    prerequisite = {
        focus = PRC_50s_Construct_Synthetic_Rubber_Plants
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        714 = {
            add_building_construction = {
                type = arms_factory
                level = 1
                instant_build = yes
            }
        }
        716 = {
            716 = {
                add_building_construction = {
                    type = industrial_complex
                    level = 1
                    instant_build = yes
                }
            }
        }
        328 = {
            add_building_construction = {
                type = arms_factory
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Construct_Thermal_Power_Plants
    icon = GFX_PRC_50s_Construct_Thermal_Power_Plants
    cost = 3.6
    x = -9
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Invest_in_Heavy_Industry
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        614 = {
            add_building_construction = {
                type = fossil_fuel_powerplant
                level = 1
                instant_build = yes
            }
        }
        615 = {
            add_building_construction = {
                type = fossil_fuel_powerplant
                level = 1
                instant_build = yes
            }
        }
        620 = {
            add_building_construction = {
                type = fossil_fuel_powerplant
                level = 1
                instant_build = yes
            }
        }
        716 = {
            add_building_construction = {
                type = fossil_fuel_powerplant
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Use_Fast_Flowing_River
    icon = GFX_PRC_50s_Use_Fast_Flowing_River
    cost = 3.6
    x = -7
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Invest_in_Heavy_Industry
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Construct_Chemical_Plants
    icon = GFX_PRC_50s_Construct_Chemical_Plants
    cost = 3.6
    x = -5
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Invest_in_Heavy_Industry
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        597 = {
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
        1556 = {
            add_building_construction = {
                type = industrial_complex
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Increase_The_Proportion_of_Light_Industrial_Construction
    icon = GFX_PRC_50s_Increase_The_Proportion_of_Light_Industrial_Construction
    cost = 3.6
    x = -7
    y = 4
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Construct_Thermal_Power_Plants
    }
    prerequisite = {
        focus = PRC_50s_Use_Fast_Flowing_River
    }
    prerequisite = {
        focus = PRC_50s_Construct_Chemical_Plants
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
		random_owned_state = {
			limit = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } }
			set_temp_variable = { development_progress_change = 10 }
			cwic_add_development_progress = yes
		}
	}
    ai_will_do = {
        base = 1
    }
	bypass = {
		NOT = { any_owned_state = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } } }
	}
}
focus = {
    id = PRC_50s_Mineral_Extraction
    icon = GFX_PRC_50s_Mineral_Extraction
    cost = 3.6
    x = 0
    y = 2
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Develop_Frontier_Areas
    }
    prerequisite = {
        focus = PRC_50s_Expand_Mainland_Infrastructure
    }
    prerequisite = {
        focus = PRC_50s_Construct_Synthetic_Rubber_Plants
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        random_owned_state = {
            limit = {
                state_population > 10000
            }
            add_resource = {
                type = aluminium
                amount = 5
            }
            set_temp_variable = { prc_var_temp = 1 }
        }
        random_owned_state = {

            limit = {
                NOT = {
                    has_variable = prc_var_temp
                }
                state_population > 10000
            }
            add_resource = {
                type = aluminium
                amount = 6
            }
            set_temp_variable = { prc_var_temp = 1 }
        }
        random_owned_state = {
            limit = {
                NOT = {
                    has_variable = prc_var_temp
                }
                state_population > 10000
            }
            add_resource = {
                type = aluminium
                amount = 10
            }
            set_temp_variable = { prc_var_temp = 1 }
        }
        random_owned_state = {
            limit = {
                NOT = {
                    has_variable = prc_var_temp
                }
                state_population > 10000
            }
            add_resource = {
                type = aluminium
                amount = 6
            }
        }
        random_owned_state = {
			limit = {
				state_population > 10000
			}
            add_resource = {
                type = steel
                amount = 9
            }
            set_temp_variable = { prc_var_temp2 = 1 }
        }
        random_owned_state = {
            limit = {
                NOT = {
                    has_variable = prc_var_temp2
                }
                state_population > 10000
            }
            add_resource = {
                type = steel
                amount = 10
            }
            set_temp_variable = { prc_var_temp2 = 1 }
        }
        random_owned_state = {

            limit = {
                NOT = {
                    has_variable = prc_var_temp2
                }
                state_population > 10000
            }
            add_resource = {
                type = steel
                amount = 9
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Construct_Iron_And_Steel_Joint_Enterprises
    icon = GFX_PRC_50s_Construct_Iron_And_Steel_Joint_Enterprises
    cost = 3.6
    x = -2
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Mineral_Extraction
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        621 = {
            add_building_construction = {
                type = steel_factory
                level = 1
                instant_build = yes
            }
        }
        620 = {
            add_building_construction = {
                type = steel_factory
                level = 1
                instant_build = yes
            }
        }
        613 = {
            add_building_construction = {
                type = steel_factory
                level = 1
                instant_build = yes
            }
        }
        716 = {
            add_building_construction = {
                type = steel_factory
                level = 1
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Non-ferrous_Metal_Smelting
    icon = GFX_PRC_50s_Non-ferrous_Metal_Smelting
    cost = 3.6
    x = 0
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Mineral_Extraction
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        606 = {
            add_building_construction = {
                type = tungsten_factory
                level = 2
                instant_build = yes
            }
        }
        598 = {
            add_building_construction = {
                type = tungsten_factory
                level = 2
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Construct_Oil_Refineries
    icon = GFX_PRC_50s_Construct_Oil_Refineries
    cost = 3.6
    x = 2
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Mineral_Extraction
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        283 = {
            add_building_construction = {
                type = synthetic_refinery
                level = 3
                instant_build = yes
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Improve_The_Industrial_Sector
    icon = GFX_PRC_50s_Improve_The_Industrial_Sector
    cost = 3.6
    x = 0
    y = 4
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Construct_Iron_And_Steel_Joint_Enterprises
    }
    prerequisite = {
        focus = PRC_50s_Non-ferrous_Metal_Smelting
    }
    prerequisite = {
        focus = PRC_50s_Construct_Oil_Refineries
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Address_Agricultural_Mechanisation_Threshold
    icon = GFX_PRC_50s_Address_Agricultural_Mechanisation_Threshold
    cost = 3.6
    x = 7
    y = 2
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Develop_Frontier_Areas
    }
    prerequisite = {
        focus = PRC_50s_Expand_Mainland_Infrastructure
    }
    prerequisite = {
        focus = PRC_50s_Construct_Synthetic_Rubber_Plants
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        unlock_decision_tooltip = PRC_1_FYP_develop_wasteland
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_First_Automobile_Works
    icon = GFX_PRC_50s_First_Automobile_Works
    cost = 3.6
    x = 5
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Address_Agricultural_Mechanisation_Threshold
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        328 = {
            add_building_construction = {
                type = arms_factory
                level = 1
            }
            add_building_construction = {
                type = industrial_complex
                level = 1
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Found_State-run_Aircraft_Manufacturing_Plants
    icon = GFX_PRC_50s_Found_State-run_Aircraft_Manufacturing_Plants
    cost = 3.6
    x = 7
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Address_Agricultural_Mechanisation_Threshold
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        716 = {
            add_building_construction = {
                type = arms_factory
                level = 2
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Independent_Military_Material_Enterprises
    icon = GFX_PRC_50s_Independent_Military_Material_Enterprises
    cost = 3.6
    x = 9
    y = 3
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Address_Agricultural_Mechanisation_Threshold
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        621 = {
            add_building_construction = {
                type = arms_factory
                level = 1
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Increase_Food_Production
    icon = GFX_PRC_50s_Increase_Food_Production
    cost = 3.6
    x = 6
    y = 4
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_First_Automobile_Works
    }
    prerequisite = {
        focus = PRC_50s_Found_State-run_Aircraft_Manufacturing_Plants
    }
    prerequisite = {
        focus = PRC_50s_Independent_Military_Material_Enterprises
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
		unlock_decision_tooltip = PRC_1_FYP_develop_wasteland
        random_owned_state = {
            limit = {
                state_population > 5000000
            }
            add_resource = {
                type = rubber
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population > 5000000
            }
            add_resource = {
                type = rubber
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population > 5000000
            }
            add_resource = {
                type = rubber
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population > 5000000
            }
            add_resource = {
                type = rubber
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population > 5000000
            }
            add_resource = {
                type = rubber
                amount = 1
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Improve_The_Treatment_of_Workers
    icon = GFX_PRC_50s_Improve_The_Treatment_of_Workers
    cost = 3.6
    x = 8
    y = 4
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_First_Automobile_Works
    }
    prerequisite = {
        focus = PRC_50s_Found_State-run_Aircraft_Manufacturing_Plants
    }
    prerequisite = {
        focus = PRC_50s_Independent_Military_Material_Enterprises
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_first_fyp_flag
            NOT = { has_country_flag = PRC_50s_first_fyp_flag }
        }
    }
    completion_reward = {
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = 10 }
        set_temp_variable = { temp_opinion = 10 }
        PRC_class_status_change = yes

        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = 10 }
        set_temp_variable = { temp_opinion = 10 }
        PRC_class_status_change = yes
        set_country_flag = {
            flag = PRC_50s_first_fyp_flag
            days = 50
            value = 1
        }
        add_stability = 0.01
        add_political_power = 50
        if = {
            limit = {
                has_idea = PRC_50s_Improvement_of_the_Status_of_Workers
            }
            swap_ideas = {
                remove_idea = PRC_50s_Improvement_of_the_Status_of_Workers
                add_idea = PRC_50s_Improvement_of_the_Status_of_Workers2
            }
        }
        if = {
            limit = {
                NOT = { has_idea = PRC_50s_Improvement_of_the_Status_of_Workers }
            }
            add_ideas = PRC_50s_Improvement_of_the_Status_of_Workers
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Exceed_Target
    icon = GFX_PRC_50s_Exceed_Target
    cost = 3.6
    x = -2
    y = 5
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Increase_The_Proportion_of_Light_Industrial_Construction
    }
    prerequisite = {
        focus = PRC_50s_Improve_The_Industrial_Sector
    }
    prerequisite = {
        focus = PRC_50s_Increase_Food_Production
    }
    prerequisite = {
        focus = PRC_50s_Improve_The_Treatment_of_Workers
    }
    mutually_exclusive = {
        focus = PRC_50s_Achieve_Expected_Target
    }
    mutually_exclusive = {
        focus = PRC_50s_We_Should_Have_Done_Better
    }
    available = {

    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Achieve_Expected_Target
    icon = GFX_PRC_50s_Achieve_Expected_Target
    cost = 3.6
    x = 0
    y = 5
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Increase_The_Proportion_of_Light_Industrial_Construction
    }
    prerequisite = {
        focus = PRC_50s_Improve_The_Industrial_Sector
    }
    prerequisite = {
        focus = PRC_50s_Increase_Food_Production
    }
    prerequisite = {
        focus = PRC_50s_Improve_The_Treatment_of_Workers
    }
    mutually_exclusive = {
        focus = PRC_50s_Exceed_Target
    }
    mutually_exclusive = {
        focus = PRC_50s_We_Should_Have_Done_Better
    }
    available = {

    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_We_Should_Have_Done_Better
    icon = GFX_PRC_50s_We_Should_Have_Done_Better
    cost = 3.6
    x = 2
    y = 5
    relative_position_id = PRC_50s_The_First_Five-year_Plan
    prerequisite = {
        focus = PRC_50s_Increase_The_Proportion_of_Light_Industrial_Construction
    }
    prerequisite = {
        focus = PRC_50s_Improve_The_Industrial_Sector
    }
    prerequisite = {
        focus = PRC_50s_Increase_Food_Production
    }
    prerequisite = {
        focus = PRC_50s_Improve_The_Treatment_of_Workers
    }
    mutually_exclusive = {
        focus = PRC_50s_Exceed_Target
    }
    mutually_exclusive = {
        focus = PRC_50s_Achieve_Expected_Target
    }
    available = {

    }
    completion_reward = {

    }
}
##一五计划线






##双百线
focus = {
    id = PRC_50s_Establish_The_Two_Hundred_Policy
    icon = GFX_PRC_50s_Establish_The_Two_Hundred_Policy
    cost = 5
    x = 33
    y = 13
    offset = {
        x = -1
        y = -9
        trigger = {
            check_variable = {
                var = PRC_49_60_focus_var
                value = 2
                compare = equals
            }
        }
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 2
                compare = not_equals
            }
        }
    }
    available = {
    	custom_trigger_tooltip = {
    		tooltip = autocompleted_by_event
    		always = no
    	}
    }
    completion_reward = {
        add_dynamic_modifier = { modifier = PRC_50s_The_Two_Hundred_Policy }
        set_variable = { PRC_50s_The_Two_Hundred_Policy_st = -0.05 }
        set_variable = { PRC_50s_The_Two_Hundred_Policy_ddf = -0.3 }
        set_variable = { PRC_50s_The_Two_Hundred_Policy_od = 0.001 }
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.26
                days = 30
            }
        }
        set_variable = { PRC_50s_The_Two_Hundred_Policy_open_var = 0 }
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Praise_for_the_Communist_Party
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Silence_on_key_issues
		custom_effect_tooltip = PRC_50s_Establish_The_Two_Hundred_Policy_effects_tt
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Unfreeze_Newspaper_Media
    icon = GFX_PRC_50s_Unfreeze_Newspaper_Media
    cost = 5
    x = -2
    y = 2
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Break_The_Shackles_of_Bureaucracy
    }
    prerequisite = {
        focus = PRC_50s_Adhere_to_Mass_Line
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes

        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = -0.1
            tooltip = PRC_50s_dm_drift_defence_factor_de
        }
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ppf = 0.05
            tooltip = PRC_50s_dm_political_power_factor_in
        }

        set_temp_variable = { temp_x = 5 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Encourage_Crowds_to_Sound_The_Release
    icon = GFX_PRC_50s_Encourage_Crowds_to_Sound_The_Release
    cost = 5
    x = 0
    y = 2
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Break_The_Shackles_of_Bureaucracy
    }
    prerequisite = {
        focus = PRC_50s_Adhere_to_Mass_Line
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ppf = 0.05
            tooltip = PRC_50s_dm_political_power_factor_in
        }
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = 0.5 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = 0.5 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_x = 5 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Break_The_Shackles_of_Bureaucracy
    icon = GFX_PRC_50s_Break_The_Shackles_of_Bureaucracy
    cost = 5
    x = -1
    y = 1
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Establish_The_Two_Hundred_Policy
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ic = 0.05
            tooltip = PRC_50s_dm_industrial_capacity_in
        }
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_psbf = 0.05
            tooltip = PRC_50s_dm_production_speed_buildings_factor_in
        }
        set_temp_variable = { temp_x = 5 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_weight = -3 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Open_Literary_And_Artistic_Creation
    icon = GFX_PRC_50s_Open_Literary_And_Artistic_Creation
    cost = 5
    x = 2
    y = 2
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Break_The_Shackles_of_Bureaucracy
    }
    prerequisite = {
        focus = PRC_50s_Adhere_to_Mass_Line
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = -0.1
            tooltip = PRC_50s_dm_drift_defence_factor_de
        }
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ppf = -0.1
            tooltip = PRC_50s_dm_political_power_factor_de
        }
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_x = 5 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Adhere_to_Mass_Line
    icon = GFX_PRC_50s_Adhere_to_Mass_Line
    cost = 5
    x = 1
    y = 1
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Establish_The_Two_Hundred_Policy
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = -0.1
            tooltip = PRC_50s_dm_drift_defence_factor_de
        }
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ppf = 0.05
            tooltip = PRC_50s_dm_political_power_factor_in
        }
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.25
                days = 10
            }
            country_event = {
                id = PRC_50s_Rework_event.36
                days = 50
            }
        }
        set_temp_variable = { temp_x = 5 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes


        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
		custom_effect_tooltip = PRC_50s_Adhere_to_Mass_Line_effects_tt
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Carry_out_A_Rectification_Movement
    icon = GFX_PRC_50s_Carry_out_A_Rectification_Movement
    cost = 5
    x = -1
    y = 3
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Unfreeze_Newspaper_Media
    }
    prerequisite = {
        focus = PRC_50s_Encourage_Crowds_to_Sound_The_Release
    }
    prerequisite = {
        focus = PRC_50s_Open_Literary_And_Artistic_Creation
    }
    mutually_exclusive = {
        focus = PRC_50s_Insist_on_Self-criticism
    }
    select_effect = {
        country_event = {
            id = PRC_50s_Rework_event.27
            days = 10
        }
        country_event = {
            id = PRC_50s_Rework_event.28
            days = 11
        }
    }
    cancelable = no
    available = {
        date > 1957.04.10
    }
    completion_reward = {
        effect_tooltip = {
            country_event = {
                id = PRC_50s_Rework_event.27
                days = 10
            }
            country_event = {
                id = PRC_50s_Rework_event.28
                days = 11
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Let_The_National_People_s_Congress_Go
    icon = GFX_PRC_50s_Let_The_National_People_s_Congress_Go
    cost = 3.6
    x = -5
    y = 4
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Carry_out_A_Rectification_Movement
    }
    mutually_exclusive = {
        focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
    }
    available = {

    }
    completion_reward = {
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.70
                days = 20
            }
            country_event = {
                id = PRC_50s_Rework_event.71
                days = 60
                random = 20
            }
            country_event = {
                id = PRC_50s_Rework_event.72
                days = 60
                random = 20
            }
            country_event = {
                id = PRC_50s_Rework_event.73
                days = 60
                random = 20
            }
        }
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_x = 10 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Rewarding_innovative_inventions
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Strengthen_the_knowledge_of_party_members
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Formalize_civil_servants
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Stopping_Bureaucracy
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Achievement_is_not_always_the_main_thing
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Tear_down_the_wall_of_party_cadres
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Abolish_the_secrecy_system
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Loosen_publication_control
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Release_news_reports
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Practicing_the_Nine_Days_and_Nine_Lands_Theory
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Studying_the_Soviet_Union_is_not_necessarily_good_studying_the_United_States_is_not_necessarily_bad
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Professors_Rule_Schools
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Outsiders_cannot_lead_insiders
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Withdrawal_of_public_representatives
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Guaranteed_20_year_fixed_interest_rate
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Political_Design_Institute
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Change_the_election_system
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Unite_intellectual_parties
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Establishment_of_a_vindication_committee
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_China_s_Secret_Report
        unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Opposing_the_Party_World
		custom_effect_tooltip = PRC_50s_Let_The_National_People_s_Congress_Go_effects_tt
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Liberate_The_Democratic_Parties
    icon = GFX_PRC_50s_Liberate_The_Democratic_Parties
    cost = 3.6
    x = -6
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Let_The_National_People_s_Congress_Go
    }
    available = {
        hidden_trigger = {
            NOT = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
        }
    }
    cancel = {
        hidden_trigger = {
            has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
        }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_x = 10 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Abolish_literary_And_Art_Censorship
    icon = GFX_PRC_50s_Abolish_literary_And_Art_Censorship
    cost = 3.6
    x = -4
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Let_The_National_People_s_Congress_Go
    }
    available = {
        hidden_trigger = {
            NOT = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
        }
    }
    cancel = {
        hidden_trigger = {
            has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
        }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes

        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = -0.1
            tooltip = PRC_50s_dm_drift_defence_factor_de
        }
        set_temp_variable = { temp_x = 10 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Organise_Local_Elections
    icon = GFX_PRC_50s_Organise_Local_Elections
    cost = 3.6
    x = -7
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Liberate_The_Democratic_Parties
    }
    available = {
        hidden_trigger = {
            NOT = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
        }
    }
    cancel = {
        hidden_trigger = {
            has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
        }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_x = 10 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Adopt_Hu_Feng_s_Report
    icon = GFX_PRC_50s_Adopt_Hu_Feng_s_Report
    cost = 3.6
    x = -5
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Liberate_The_Democratic_Parties
    }
    prerequisite = {
        focus = PRC_50s_Abolish_literary_And_Art_Censorship
    }
    cancel = {
        hidden_trigger = {
            has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
        }
    }
    available = {
        hidden_trigger = {
            NOT = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
        }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes

        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = -0.1
            tooltip = PRC_50s_dm_drift_defence_factor_de
        }
        set_temp_variable = { temp_x = 10 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Refuse_The_Party_Committee_to_Lead_Everything
    icon = GFX_PRC_50s_Refuse_The_Party_Committee_to_Lead_Everything
    cost = 3.6
    x = -3
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Abolish_literary_And_Art_Censorship
    }
    cancel = {
        hidden_trigger = {
            has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
        }
    }
    available = {
        hidden_trigger = {
            NOT = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
        }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes

        set_temp_variable = { temp_x = 10 }
        PRC_50s_The_Two_Hundred_Policy_open_var_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Establish_A_Truly_Democratic_Regime
    icon = GFX_PRC_50s_Establish_A_Truly_Democratic_Regime
    cost = 3.6
    x = -8
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Organise_Local_Elections
    }
    prerequisite = {
        focus = PRC_50s_Adopt_Hu_Feng_s_Report
    }
    prerequisite = {
        focus = PRC_50s_Refuse_The_Party_Committee_to_Lead_Everything
    }
    mutually_exclusive = {
        focus = PRC_50s_Suppress_Internal_Hungary_Elements
    }
    mutually_exclusive = {
        focus = PRC_50s_Suppress_Internal_Anti-party_Elements
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_The_Two_Hundred_Policy_open_var_tt
            check_variable = { PRC_50s_The_Two_Hundred_Policy_open_var > 100 }
        }
        hidden_trigger = {
            always = no
        }
    }
    completion_reward = {

        effect_tooltip = {
            add_political_power = 200
            add_stability = 0.5
            add_ideas = PRC_50s_Establish_A_Truly_Democratic_Regime
        }
		country_event = {
			id = PRC_50s_Rework_event.200
		}
    }
    ai_will_do = {
        base = 1
    }

}
focus = {
    id = PRC_50s_Suppress_Internal_Hungary_Elements
    icon = GFX_PRC_50s_Suppress_Internal_Hungary_Elements
    cost = 3.6
    x = -5
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Organise_Local_Elections
    }
    prerequisite = {
        focus = PRC_50s_Adopt_Hu_Feng_s_Report
    }
    prerequisite = {
        focus = PRC_50s_Refuse_The_Party_Committee_to_Lead_Everything
    }
    mutually_exclusive = {
        focus = PRC_50s_Establish_A_Truly_Democratic_Regime
    }
    mutually_exclusive = {
        focus = PRC_50s_Suppress_Internal_Anti-party_Elements
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_The_Two_Hundred_Policy_open_var_tt
            check_variable = { PRC_50s_The_Two_Hundred_Policy_open_var > 100 }
        }
        hidden_trigger = {
            always = no
        }
    }
    completion_reward = {
        effect_tooltip = {
            add_political_power = 200
            add_stability = 0.5
            add_popularity = {
                ideology = ROOT
                popularity = 1
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Suppress_Internal_Anti-party_Elements
    icon = GFX_PRC_50s_Suppress_Internal_Anti-party_Elements
    cost = 3.6
    x = -2
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Organise_Local_Elections
    }
    prerequisite = {
        focus = PRC_50s_Adopt_Hu_Feng_s_Report
    }
    prerequisite = {
        focus = PRC_50s_Refuse_The_Party_Committee_to_Lead_Everything
    }
    mutually_exclusive = {
        focus = PRC_50s_Establish_A_Truly_Democratic_Regime
    }
    mutually_exclusive = {
        focus = PRC_50s_Suppress_Internal_Hungary_Elements
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_The_Two_Hundred_Policy_open_var_tt
            check_variable = { PRC_50s_The_Two_Hundred_Policy_open_var > 100 }
        }
        hidden_trigger = {
            always = no
        }
    }
    completion_reward = {
        effect_tooltip = {
            add_political_power = 200
            add_war_support = 0.5
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
    icon = GFX_PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
    cost = 3.6
    x = 2
    y = 4
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Carry_out_A_Rectification_Movement
    }
    mutually_exclusive = {
        focus = PRC_50s_Let_The_National_People_s_Congress_Go
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_50s_The_Two_Hundred_Policy_open_var_tt
            check_variable = { PRC_50s_The_Two_Hundred_Policy_open_var > 20 }
        }
    }
    select_effect = {
        add_timed_idea = {
            idea = PRC_50s_sub_pp_1
			days = 25
        }
    }
    completion_reward = {
        set_temp_variable = { temp_v = 1 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
        hidden_effect = {
            country_event = {
                id = PRC_50s_Rework_event.30
            }
            country_event = {
                id = PRC_50s_Rework_event.35
                days = 20
            }
        }
        set_variable = { PRC_50s_The_Two_Hundred_Policy_Preparation = 0 }
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Launching_a_struggle_against_intellectuals
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Encourage_mutual_reporting
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Establishment_of_Fortnightly_Symposium
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Make_them_spit_out_their_toxins_in_the_press
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Collect_revisionist_remarks
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Catch_the_big_rightist_fish
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Prepare_expert_symposiums
            unlock_decision_tooltip = PRC_50s_The_Two_Hundred_Policy_Down_with_the_Zhang_Luo_League
        }
		custom_effect_tooltip = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries_effects_tt
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Classify_Right_Elements
    icon = GFX_PRC_50s_Classify_Right_Elements
    cost = 3.6
    x = 1
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        set_temp_variable = {
            temp_party_discipline = -3
        }
        PRC_CCCPC_party_discipline_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Combat_Military_Dogmatism
    icon = GFX_PRC_50s_Combat_Military_Dogmatism
    cost = 3.6
    x = 0
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Classify_Right_Elements
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        set_temp_variable = {
            temp_party_unity = -5
        }
        PRC_CCCPC_party_status_update = yes
        PRC_CCCPC_party_unity_update = yes
        PRC_CCCPC_Political_Bureau_array_Set_Remove_Liubocheng = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Purge_Anti-party_Elements_from_The_Government
    icon = GFX_PRC_50s_Purge_Anti-party_Elements_from_The_Government
    cost = 3.6
    x = 3
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        set_temp_variable = {
            temp_party_unity = -3
        }
        PRC_CCCPC_party_unity_update = yes
        PRC_CCCPC_party_status_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Combat_Localism
    icon = GFX_PRC_50s_Combat_Localism
    cost = 3.6
    x = 2
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Classify_Right_Elements
    }
    prerequisite = {
        focus = PRC_50s_Purge_Anti-party_Elements_from_The_Government
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = -2 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Purify_the_Party_Organization
    icon = GFX_PRC_50s_Purify_the_Party_Organization
    cost = 3.6
    x = 1
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Combat_Military_Dogmatism
    }
    prerequisite = {
        focus = PRC_50s_Combat_Localism
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Send_Cadre_to_labour_at_The_Grass_Roots_Units
    icon = GFX_PRC_50s_Send_Cadre_to_labour_at_The_Grass_Roots_Units
    cost = 3.6
    x = 4
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Purge_Anti-party_Elements_from_The_Government
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        set_temp_variable = {
            temp_party_discipline = -3
        }
        PRC_CCCPC_party_discipline_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Purify_Social_Thought
    icon = GFX_PRC_50s_Purify_Social_Thought
    cost = 3.6
    x = 3
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Combat_Localism
    }
    prerequisite = {
        focus = PRC_50s_Send_Cadre_to_labour_at_The_Grass_Roots_Units
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Expand_The_Labour_Farm
    icon = GFX_PRC_50s_Expand_The_Labour_Farm
    cost = 3.6
    x = 5
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Send_Cadre_to_labour_at_The_Grass_Roots_Units
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        set_temp_variable = {
            temp_party_discipline = -3
        }
        PRC_CCCPC_party_discipline_update = yes

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Abolish_The_Line_of_the_8th_NCCPC
    icon = GFX_PRC_50s_Abolish_The_Line_of_the_8th_NCCPC
    cost = 3.6
    x = 2
    y = 8
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Purify_the_Party_Organization
    }
    prerequisite = {
        focus = PRC_50s_Purify_Social_Thought
    }
    prerequisite = {
        focus = PRC_50s_Expand_The_Labour_Farm
    }
    available = {

    }
    completion_reward = {
        if = {
            limit = {
                has_completed_focus = PRC_50s_Prepare_to_Counter-offense_Against_The_Counter-revolutionaries
            }
            add_to_variable = {
                PRC_50s_The_Two_Hundred_Policy_Preparation = 5
                tooltip = PRC_50s_The_Two_Hundred_Policy_Preparation_change
            }
        }
        add_popularity = {
            ideology = ROOT
            popularity = 0.05
        }
        set_temp_variable = {
            temp_party_unity = -3
        }
        PRC_CCCPC_party_unity_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Insist_on_Self-criticism
    icon = GFX_PRC_50s_Insist_on_Self-criticism
    cost = 5
    x = 1
    y = 3
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Unfreeze_Newspaper_Media
    }
    prerequisite = {
        focus = PRC_50s_Encourage_Crowds_to_Sound_The_Release
    }
    prerequisite = {
        focus = PRC_50s_Open_Literary_And_Artistic_Creation
    }
    mutually_exclusive = {
        focus = PRC_50s_Carry_out_A_Rectification_Movement
    }
    available = {
        date > 1957.04.10
    }
    completion_reward = {
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Be_Wary_of_liberalization_Tendency_within_The_Party
    icon = GFX_PRC_50s_Be_Wary_of_liberalization_Tendency_within_The_Party
    cost = 3.6
    x = 8
    y = 4
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Insist_on_Self-criticism
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = 1 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = 0.1
            tooltip = PRC_50s_dm_drift_defence_factor_in
        }
        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Reinforce_Leadership_Authority
    icon = GFX_PRC_50s_Reinforce_Leadership_Authority
    cost = 3.6
    x = 6
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Be_Wary_of_liberalization_Tendency_within_The_Party
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = {
            temp_party_unity = 3
        }
        PRC_CCCPC_party_unity_update = yes

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Unite_The_People
    icon = GFX_PRC_50s_Unite_The_People
    cost = 3.6
    x = 8
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Be_Wary_of_liberalization_Tendency_within_The_Party
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = {
            temp_party_unity = 2
        }
        PRC_CCCPC_party_unity_update = yes

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Tighten_up_The_Management_of_Intellectuals
    icon = GFX_PRC_50s_Tighten_up_The_Management_of_Intellectuals
    cost = 3.6
    x = 7
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Reinforce_Leadership_Authority
    }
    prerequisite = {
        focus = PRC_50s_Unite_The_People
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_class = 10 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
        set_temp_variable = {
            temp_party_discipline = 3
        }
        PRC_CCCPC_party_discipline_update = yes

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Allow_Secret_Criticism_within_The_Party
    icon = GFX_PRC_50s_Allow_Secret_Criticism_within_The_Party
    cost = 3.6
    x = 10
    y = 5
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Be_Wary_of_liberalization_Tendency_within_The_Party
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = {
            temp_party_discipline = 3
        }
        PRC_CCCPC_party_discipline_update = yes

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Suppress_Liberals
    icon = GFX_PRC_50s_Suppress_Liberals
    cost = 3.6
    x = 9
    y = 6
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Unite_The_People
    }
    prerequisite = {
        focus = PRC_50s_Allow_Secret_Criticism_within_The_Party
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = { temp_v = 2 }
        set_temp_variable = { temp_influence = -4 }
        PRC_CCCPC_leaders_influence_update = yes
        set_temp_variable = { temp_v = 3 }
        set_temp_variable = { temp_influence = -1 }
        PRC_CCCPC_leaders_influence_update = yes
        add_to_variable = {
            PRC_50s_The_Two_Hundred_Policy_ddf = 0.1
            tooltip = PRC_50s_dm_drift_defence_factor_in
        }
        set_temp_variable = {
            temp_party_discipline = -5
        }
        PRC_CCCPC_party_discipline_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Downplay_Party_s_Mistakes
    icon = GFX_PRC_50s_Downplay_Party_s_Mistakes
    cost = 3.6
    x = 8
    y = 7
    relative_position_id = PRC_50s_Establish_The_Two_Hundred_Policy
    prerequisite = {
        focus = PRC_50s_Tighten_up_The_Management_of_Intellectuals
    }
    prerequisite = {
        focus = PRC_50s_Suppress_Liberals
    }
    available = {

    }
    completion_reward = {
        set_temp_variable = {
            temp_party_unity = 3
        }
        PRC_CCCPC_party_unity_update = yes

    }
}
##双百线






##大跃进线
focus = {
    id = PRC_50s_Empower_Local_Governments
    icon = GFX_PRC_50s_Empower_Local_Governments
    cost = 3.2
    x = 53
    y = 21
    offset = {
        x = -17
        y = -16
        trigger = {
            check_variable = {
                var = PRC_49_60_focus_var
                value = 3
                compare = greater_than_or_equals
            }
        }
    }
    available = {
    	custom_trigger_tooltip = {
    		tooltip = autocompleted_by_event
    		always = no
    	}
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 3
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_political_power = 150
        set_temp_variable = { PRC_Pop_n_temp = 3 }
        set_temp_variable = { PRC_Pop_a_temp = 4 }
        set_temp_variable = { PRC_Pop_i_temp = 5 }
        PRC_Pop_attitude_effect = yes
        PRC_Pop_influence_effect = yes
        set_country_flag = PRC_50s_Empower_Local_Governments_flag
        unlock_decision_tooltip = PRC_GLF_Widely_Build_Water_Conservancy_decision
        unlock_decision_tooltip = PRC_GLF_Chusihai_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Promote_The_Pilot_Field_System
    icon = GFX_PRC_50s_Promote_The_Pilot_Field_System
    cost = 3.2
    x = -3
    y = 1
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Empower_Local_Governments
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes

        effect_tooltip = {
            #swap_ideas = {
            #    remove_idea = a
            #    add_idea = b
            #}
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Strengthen_The_Household_System
    icon = GFX_PRC_50s_Strengthen_The_Household_System
    cost = 3.2
    x = 0
    y = 1
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Empower_Local_Governments
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_stability = 0.02
        custom_effect_tooltip = PRC_50s_Strengthen_The_Household_System_tt
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Launch_Local_Industry
    icon = GFX_PRC_50s_Launch_Local_Industry
    cost = 3.2
    x = 3
    y = 1
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Empower_Local_Governments
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_variable = { PRC_50s_Launch_Local_Industry_var = 0 }
        activate_mission = PRC_50s_Launch_Local_Industry_mission
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Anti-waste_And_Anti-conservative_Campaign
    icon = GFX_PRC_50s_Anti-waste_And_Anti-conservative_Campaign
    cost = 3.2
    x = -3
    y = 2
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Promote_The_Pilot_Field_System
    }
    prerequisite = {
        focus = PRC_50s_Strengthen_The_Household_System
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = 4
            tooltip = PRC_GLF_rash_advance_tt
        }
        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 2 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 3 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Dominate_Nature
    icon = GFX_PRC_50s_Dominate_Nature
    cost = 3.2
    x = -4
    y = 3
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Anti-waste_And_Anti-conservative_Campaign
    }
    mutually_exclusive = {
        focus = PRC_50s_Harness_Nature
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = 3
            tooltip = PRC_GLF_rash_advance_tt
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Harness_Nature
    icon = GFX_PRC_50s_Harness_Nature
    cost = 3.2
    x = -2
    y = 3
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Anti-waste_And_Anti-conservative_Campaign
    }
    mutually_exclusive = {
        focus = PRC_50s_Dominate_Nature
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = 1
            tooltip = PRC_GLF_rash_advance_tt
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Increase_Food_Procurement
    icon = GFX_PRC_50s_Increase_Food_Procurement
    cost = 3.2
    x = -5
    y = 4
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Dominate_Nature
        focus = PRC_50s_Harness_Nature
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Increase_Food_Procurement_flag
        unlock_decision_tooltip = PRC_GLF_Increase_the_Rate_of_Agricultural_Accumulation_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Agro-industrial_Double_Super_Campaign
    icon = GFX_PRC_50s_Agro-industrial_Double_Super_Campaign
    cost = 3.2
    x = -3
    y = 4
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Dominate_Nature
    }
    prerequisite = {
        focus = PRC_50s_Launch_A_Catch-up_Campaign
    }
    mutually_exclusive = {
        focus = PRC_50s_Set_Targets_for_Hyper-industrialisation
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_political_power = 100
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt1
        PRC_glf_exacerbate_famine_effect_1 = yes
        activate_mission = PRC_GLF_Lift_the_Merger_Ban_decision
        activate_mission = PRC_GLF_Multi-level_Plant_decision
        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Set_Targets_for_Hyper-industrialisation
    icon = GFX_PRC_50s_Set_Targets_for_Hyper-industrialisation
    cost = 3.2
    x = -1
    y = 4
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Dominate_Nature
        focus = PRC_50s_Harness_Nature
    }
    prerequisite = {
        focus = PRC_50s_Launch_A_Catch-up_Campaign
    }
    mutually_exclusive = {
        focus = PRC_50s_Agro-industrial_Double_Super_Campaign
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_political_power = 50
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt3
        PRC_glf_exacerbate_famine_effect_3 = yes
        set_country_flag = PRC_50s_Agro-industrial_Double_Super_Campaign_flag1
        set_country_flag = PRC_50s_Agro-industrial_Double_Super_Campaign_flag2
        unlock_decision_tooltip = PRC_GLF_Lift_the_Merger_Ban_decision
        activate_mission = PRC_GLF_Production_Teaching_Movement_mission
        unlock_decision_tooltip = PRC_GLF_Multi-level_Plant_decision
        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Bust_Technical_Myths
    icon = GFX_PRC_50s_Bust_Technical_Myths
    cost = 3.2
    x = 3
    y = 2
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Strengthen_The_Household_System
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    prerequisite = {
        focus = PRC_50s_Launch_Local_Industry
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Launch_A_Catch-up_Campaign
    icon = GFX_PRC_50s_Launch_A_Catch-up_Campaign
    cost = 3.2
    x = 1
    y = 3
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Bust_Technical_Myths
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        country_event = {
            id = PRC_GLF_event.9
            days = 2
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Emphasis_on_Class_Struggle
    icon = GFX_PRC_50s_Emphasis_on_Class_Struggle
    cost = 3.2
    x = 3
    y = 3
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Bust_Technical_Myths
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_political_power = 50
        add_popularity = {
            ideology = maoism
            popularity = 0.02
        }
        add_popularity = {
            ideology = trotskyism
            popularity = 0.01
        }
        add_stability = -0.025
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Launch_The_Heart_to_Heart_Campaign
    icon = GFX_PRC_50s_Launch_The_Heart_to_Heart_Campaign
    cost = 3.2
    x = 5
    y = 3
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Bust_Technical_Myths
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Launch_The_Heart_to_Heart_Campaign_flag
        unlock_decision_tooltip = PRC_GLF_Foster_the_Cult_of_Leadership_decision
        unlock_decision_tooltip = PRC_GLF_Liquidate_the_Local_Rightists_decision
        #unlock_decision_tooltip = PRC_GLF_Clean_up_New_Industrial_Units_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Sruggle_with_Guanchao_Faction
    icon = GFX_PRC_50s_Sruggle_with_Guanchao_Faction
    cost = 3.2
    x = 4
    y = 4
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Launch_The_Heart_to_Heart_Campaign
    }
    mutually_exclusive = {
        focus = PRC_50s_Temporarily_Compress_Air
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Sruggle_with_Guanchao_Faction_flag1
        set_country_flag = PRC_50s_Sruggle_with_Guanchao_Faction_flag2
        unlock_decision_tooltip = PRC_GLF_Publicize_the_Harvest_Logo_decision
        unlock_decision_tooltip = PRC_GLF_Launch_A_Science_Competition_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Temporarily_Compress_Air
    icon = GFX_PRC_50s_Temporarily_Compress_Air
    cost = 3.2
    x = 6
    y = 4
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Launch_The_Heart_to_Heart_Campaign
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    mutually_exclusive = {
        focus = PRC_50s_Sruggle_with_Guanchao_Faction
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = -6
            tooltip = PRC_GLF_rash_advance_tt
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Debate_with_The_Opposition
    icon = GFX_PRC_50s_Debate_with_The_Opposition
    cost = 3.2
    x = 5
    y = 5
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Sruggle_with_Guanchao_Faction
        focus = PRC_50s_Temporarily_Compress_Air
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Integrated_Use_of_Food
    icon = GFX_PRC_50s_Integrated_Use_of_Food
    cost = 4
    x = 4
    y = 6
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Sruggle_with_Guanchao_Faction
        focus = PRC_50s_Temporarily_Compress_Air
    }
    prerequisite = {
        focus = PRC_50s_Debate_with_The_Opposition
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Take_Back_Wrong_Support_of_Science
    icon = GFX_PRC_50s_Take_Back_Wrong_Support_of_Science
    cost = 3
    x = 6
    y = 6
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Sruggle_with_Guanchao_Faction
        focus = PRC_50s_Temporarily_Compress_Air
    }
    prerequisite = {
        focus = PRC_50s_Debate_with_The_Opposition
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
		custom_effect_tooltip = PRC_mitigate_famine_risk_tt
		PRC_glf_mitigate_famine_effect = yes
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_National_Electrification_Campaign
    icon = GFX_PRC_50s_National_Electrification_Campaign
    cost = 3.2
    x = 1
    y = 4
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Launch_A_Catch-up_Campaign
    }
    prerequisite = {
        focus = PRC_50s_Emphasis_on_Class_Struggle
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Control_Social_Corners
    icon = GFX_PRC_50s_Control_Social_Corners
    cost = 3.2
    x = 0
    y = 5
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Set_Targets_for_Hyper-industrialisation
        focus = PRC_50s_Agro-industrial_Double_Super_Campaign
    }
    prerequisite = {
        focus = PRC_50s_National_Electrification_Campaign
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Control_Social_Corners_flag
        unlock_decision_tooltip = PRC_GLF_Oppose_the_Children_of_the_Exploiting_Classes_decision
        activate_mission = PRC_GLF_Street_Party_Committee_Public_Securityization_mission
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_weight = -1 }
        set_temp_variable = { temp_opinion = -1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_The_Great_Leap_Forward
    icon = GFX_PRC_50s_The_Great_Leap_Forward
    cost = 3
    x = -2
    y = 5
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_National_Electrification_Campaign
    }
    prerequisite = {
        focus = PRC_50s_Agro-industrial_Double_Super_Campaign
        focus = PRC_50s_Set_Targets_for_Hyper-industrialisation
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        news_event = PRC_Focus.24
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Reinforce_Party_Control_over_Government
    icon = GFX_PRC_50s_Reinforce_Party_Control_over_Government
    cost = 4
    x = -4
    y = 6
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_The_Great_Leap_Forward
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_political_power = 100
        add_stability = 0.05
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Respond_to_Local_Dilemmas
    icon = GFX_PRC_50s_Respond_to_Local_Dilemmas
    cost = 3
    x = -8
    y = 7
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Reinforce_Party_Control_over_Government
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        activate_mission = PRC_GLF_Removal_Conservative_Bureaucrats_mission
        set_country_flag = PRC_GLF_famine_flag
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Lower_Targets
    icon = GFX_PRC_50s_Lower_Targets
    cost = 3
    x = -9
    y = 8
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Respond_to_Local_Dilemmas
    }
    mutually_exclusive = {
        focus = PRC_50s_Protect_The_Spirit_of_Leap_Forward
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = -3
            tooltip = PRC_GLF_rash_advance_tt
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Ensure_Rural_Food_Security
    icon = GFX_PRC_50s_Ensure_Rural_Food_Security
    cost = 3
    x = -11
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Lower_Targets
    }
    mutually_exclusive = {
        focus = PRC_50s_Prioritise_Urban_Food_Supply
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Ensure_Rural_Food_Security_flag
        unlock_decision_tooltip = PRC_GLF_Dispatch_Investigation_Teams_to_Locality_decision
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Prioritise_Urban_Food_Supply
    icon = GFX_PRC_50s_Prioritise_Urban_Food_Supply
    cost = 7
    x = -9
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Lower_Targets
    }
    mutually_exclusive = {
        focus = PRC_50s_Ensure_Rural_Food_Security
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        activate_mission = PRC_GLF_Criticize_Right_Conservative_Ideas_mission
        set_temp_variable = { temp_class = 10 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 0 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Protect_The_Spirit_of_Leap_Forward
    icon = GFX_PRC_50s_Protect_The_Spirit_of_Leap_Forward
    cost = 5
    x = -7
    y = 8
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Respond_to_Local_Dilemmas
    }
    mutually_exclusive = {
        focus = PRC_50s_Lower_Targets
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = 2
            tooltip = PRC_GLF_rash_advance_tt
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Ensure_Food_Rations_for_Workers
    icon = GFX_PRC_50s_Ensure_Food_Rations_for_Workers
    cost = 5
    x = -8
    y = 9
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Lower_Targets
        focus = PRC_50s_Protect_The_Spirit_of_Leap_Forward
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        activate_mission = PRC_GLF_Conduct_Unannounced_Labour_mission
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_opinion = 4 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Encourage_An_Increase_in_Production
    icon = GFX_PRC_50s_Encourage_An_Increase_in_Production
    cost = 4
    x = -5
    y = 7
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Reinforce_Party_Control_over_Government
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    mutually_exclusive = {
        focus = PRC_50s_Standardize_Local_Bureaucrats
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = 1
            tooltip = PRC_GLF_rash_advance_tt
        }
        set_temp_variable = { temp_class = 11 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 12 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 2 }

        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Standardize_Local_Bureaucrats
    icon = GFX_PRC_50s_Standardize_Local_Bureaucrats
    cost = 4
    x = -3
    y = 7
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Reinforce_Party_Control_over_Government
    }
    prerequisite = {
        focus = PRC_50s_Streamline_The_Central_Ministries_and_Commissions
    }
    mutually_exclusive = {
        focus = PRC_50s_Encourage_An_Increase_in_Production
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        add_to_variable = {
            PRC_GLF_rash_advance_var = -1
            tooltip = PRC_GLF_rash_advance_tt
        }
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = -2 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Promote_The_Eight-character_Constitution
    icon = GFX_PRC_50s_Promote_The_Eight-character_Constitution
    cost = 5
    x = -4
    y = 8
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Encourage_An_Increase_in_Production
        focus = PRC_50s_Standardize_Local_Bureaucrats
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_variable = { PRC_50s_Promote_The_Eight-character_Constitution_var = 0 }
        unlock_decision_tooltip = PRC_GLF_Improve_Farm_Implements_decision
        unlock_decision_tooltip = PRC_GLF_Encourage_Deep_Ploughing_decision
        unlock_decision_tooltip = PRC_GLF_Enhance_the_Water_Conservancy_Construction_decision
        unlock_decision_tooltip = PRC_GLF_Focus_on_High-yielding_Crop_decision
        unlock_decision_tooltip = PRC_GLF_Plant_Less_and_Harvest_More_decision
        unlock_decision_tooltip = PRC_GLF_Agricultural_Research_Institute_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Streamline_The_Central_Ministries_and_Commissions
    icon = GFX_PRC_50s_Streamline_The_Central_Ministries_and_Commissions
    cost = 4
    x = 0
    y = 6
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_The_Great_Leap_Forward
    }
    prerequisite = {
        focus = PRC_50s_Control_Social_Corners

    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Great_Steelmaking_Movement
    icon = GFX_PRC_50s_Great_Steelmaking_Movement
    cost = 3
    x = 0
    y = 7
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Reinforce_Party_Control_over_Government
    }
    prerequisite = {
        focus = PRC_50s_Streamline_The_Central_Ministries_and_Commissions
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Great_Steelmaking_Movement_flag
        unlock_decision_tooltip = PRC_GLF_Calm_down_for_the_Officials_of_Rash_Advance_decision
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
        random_owned_state = {
            limit = {
                industrial_complex > 0
            }
            add_resource = {
                type = steel
                amount = 3
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Raise_Expected_Targets
    icon = GFX_PRC_50s_Raise_Expected_Targets
    cost = 4
    x = -1
    y = 8
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Great_Steelmaking_Movement
    }
    mutually_exclusive = {
        focus = PRC_50s_Maintain_Original_Targets
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Strengthen_The_Unified_Purchasing_And_Marketing
    icon = GFX_PRC_50s_Strengthen_The_Unified_Purchasing_And_Marketing
    cost = 6
    x = -6
    y = 9
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Raise_Expected_Targets
        focus = PRC_50s_Maintain_Original_Targets
    }
    mutually_exclusive = {
        focus = PRC_50s_Reduce_Agricultural_Scissor_Difference
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt1
        PRC_glf_mitigate_famine_effect = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Campaign_to_Oppose_Share_out_in_Private_the_Harvests_They_Concealed
    icon = GFX_PRC_50s_Campaign_to_Oppose_Share_out_in_Private_the_Harvests_They_Concealed
    cost = 5
    x = -7
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Ensure_Food_Rations_for_Workers
    }
    prerequisite = {
        focus = PRC_50s_Protect_The_Spirit_of_Leap_Forward
    }
    prerequisite = {
        focus = PRC_50s_Strengthen_The_Unified_Purchasing_And_Marketing
    }
    mutually_exclusive = {
        focus = PRC_50s_Distribute_Stored_Grain_to_Rural_Areas
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Campaign_to_Oppose_Share_out_in_Private_the_Harvests_They_Concealed_flag
        unlock_decision_tooltip = PRC_GLF_Removal_of_Local_Disobedient_Officials_decision
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt2
        PRC_glf_exacerbate_famine_effect_2 = yes
        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = -3 }
        set_temp_variable = { temp_opinion = -5 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Sudden_Acquisitions_of_Grain
    icon = GFX_PRC_50s_Sudden_Acquisitions_of_Grain
    cost = 5
    x = -8
    y = 11
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
		focus = PRC_50s_Prioritise_Urban_Food_Supply
		focus = PRC_50s_Campaign_to_Oppose_Share_out_in_Private_the_Harvests_They_Concealed
	}
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt3
        PRC_glf_exacerbate_famine_effect_3 = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Reduce_Agricultural_Scissor_Difference
    icon = GFX_PRC_50s_Reduce_Agricultural_Scissor_Difference
    cost = 3
    x = -3
    y = 9
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Maintain_Original_Targets
    }
    mutually_exclusive = {
        focus = PRC_50s_Strengthen_The_Unified_Purchasing_And_Marketing
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        custom_effect_tooltip = PRC_mitigate_famine_risk_tt
        PRC_glf_mitigate_famine_effect = yes
        set_country_flag = PRC_50s_Reduce_Agricultural_Scissor_Difference_flag
        unlock_decision_tooltip = PRC_GLF_Increase_Labour_Quotas_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Distribute_Stored_Grain_to_Rural_Areas
    icon = GFX_PRC_50s_Distribute_Stored_Grain_to_Rural_Areas
    cost = 3
    x = -5
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Strengthen_The_Unified_Purchasing_And_Marketing
        focus = PRC_50s_Reduce_Agricultural_Scissor_Difference
    }
    mutually_exclusive = {
        focus = PRC_50s_Campaign_to_Oppose_Share_out_in_Private_the_Harvests_They_Concealed
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        custom_effect_tooltip = PRC_mitigate_famine_risk_tt
        PRC_glf_mitigate_famine_effect = yes
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_opinion = 2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 4 }
        set_temp_variable = { temp_weight = -2 }
        set_temp_variable = { temp_opinion = -2 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_party_unity = -1 }
        PRC_CCCPC_party_unity_update = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Maintain_Original_Targets
    icon = GFX_PRC_50s_Maintain_Original_Targets
    cost = 4
    x = 1
    y = 8
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Great_Steelmaking_Movement
    }
    mutually_exclusive = {
        focus = PRC_50s_Raise_Expected_Targets
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Indigenous_Steelmaking
    icon = GFX_PRC_50s_Indigenous_Steelmaking
    cost = 4
    x = 0
    y = 9
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Raise_Expected_Targets
        focus = PRC_50s_Maintain_Original_Targets
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        activate_mission = PRC_GLF_Disregard_for_Safety_Regulations_mission
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
        random_owned_state = {
            limit = {
                state_population_k > 36
            }
            add_resource = {
                type = steel
                amount = 1
            }
        }
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Set_up_Part-time_Schools
    icon = GFX_PRC_50s_Set_up_Part-time_Schools
    cost = 7
    x = -1
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Indigenous_Steelmaking
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Reduce_Production_Waste
    icon = GFX_PRC_50s_Reduce_Production_Waste
    cost = 6
    x = 1
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Indigenous_Steelmaking
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_country_flag = PRC_50s_Reduce_Production_Waste_flag
        unlock_decision_tooltip = PRC_GLF_Open_Worker_Schools_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_People_s_Commune_Movement
    icon = GFX_PRC_50s_People_s_Commune_Movement
    cost = 3
    x = 5
    y = 7
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Integrated_Use_of_Food
    }
    prerequisite = {
        focus = PRC_50s_Take_Back_Wrong_Support_of_Science
    }
    prerequisite = {
        focus = PRC_50s_Streamline_The_Central_Ministries_and_Commissions
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        country_event = {
            id = PRC_GLF_event.16
        }
        unlock_decision_tooltip = PRC_GLF_Train_the_Militia_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Break_Down_Individualism
    icon = GFX_PRC_50s_Break_Down_Individualism
    cost = 4
    x = 5
    y = 8
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_People_s_Commune_Movement
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Half_Wage_And_Half_Supply_System
    icon = GFX_PRC_50s_Half_Wage_And_Half_Supply_System
    cost = 4
    x = 4
    y = 9
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Break_Down_Individualism
    }
    mutually_exclusive = {
        focus = PRC_50s_Free_Supply_System
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt1
        PRC_glf_exacerbate_famine_effect_1 = yes
        set_temp_variable = { temp_class = 1 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Free_Supply_System
    icon = GFX_PRC_50s_Free_Supply_System
    cost = 4
    x = 6
    y = 9
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Break_Down_Individualism
    }
    mutually_exclusive = {
        focus = PRC_50s_Half_Wage_And_Half_Supply_System
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_temp_variable = { PRC_Pop_n_temp = 9 }
        set_temp_variable = { PRC_Pop_a_temp = -7 }
        set_temp_variable = { PRC_Pop_i_temp = -1 }
        PRC_Pop_attitude_effect = yes
        PRC_Pop_influence_effect = yes
        custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt2
        PRC_glf_exacerbate_famine_effect_2 = yes
        activate_mission = PRC_GLF_Eradicate_the_Remnants_of_Capitalism_mission
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
        set_temp_variable = { temp_class = 5 }
        set_temp_variable = { temp_weight = 1 }
        set_temp_variable = { temp_opinion = 1 }
        PRC_class_status_change = yes
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Liberate_The_Rural_Workforce
    icon = GFX_PRC_50s_Liberate_The_Rural_Workforce
    cost = 5
    x = 5
    y = 10
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Half_Wage_And_Half_Supply_System
        focus = PRC_50s_Free_Supply_System
    }
    available = {
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }
    completion_reward = {
        set_temp_variable = { temp_class = 6 }
        set_temp_variable = { temp_weight = 3 }
        set_temp_variable = { temp_opinion = 3 }
        PRC_class_status_change = yes

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Weaken_Communal_Centralisation
    icon = GFX_PRC_50s_Weaken_Communal_Centralisation
    cost = 3.6
    x = 4
    y = 11
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Half_Wage_And_Half_Supply_System
        focus = PRC_50s_Free_Supply_System
    }
    prerequisite = {
        focus = PRC_50s_Liberate_The_Rural_Workforce
    }
    mutually_exclusive = {
        focus = PRC_50s_Adhere_to_The_Commune_System
    }
    available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Weaken_Communal_Centralisation_availability_tt has_country_flag = PRC_GLF_Return_to_the_Production_Team_System_decision }
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }

    completion_reward = {

    }
    ai_will_do = {
        base = 10
        modifier = {
            factor = 0
            is_historical_focus_on = yes
        }
    }
}
focus = {
    id = PRC_50s_Adhere_to_The_Commune_System
    icon = GFX_PRC_50s_Adhere_to_The_Commune_System
    cost = 3.6
    x = 6
    y = 11
    relative_position_id = PRC_50s_Empower_Local_Governments
    prerequisite = {
        focus = PRC_50s_Half_Wage_And_Half_Supply_System
        focus = PRC_50s_Free_Supply_System
    }
    prerequisite = {
        focus = PRC_50s_Liberate_The_Rural_Workforce
    }
    mutually_exclusive = {
        focus = PRC_50s_Weaken_Communal_Centralisation
    }
    available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Adhere_to_The_Commune_System_availability_tt has_country_flag = PRC_GLF_Promote_Xushui-style_Communism_decision }
        custom_trigger_tooltip = {
            tooltip = PRC_GLF_focus_mission_tt1
            check_variable = {
                var = PRC_GLF_rash_advance_var
                value = 60
                compare = less_than
            }
        }
    }

    completion_reward = {

    }
    ai_will_do = {
        base = 0
    }
}
##大跃进线






##庐山会议线
focus = {
    id = PRC_50s_Lushan_Meeting
    icon = GFX_PRC_50s_Lushan_Meeting
    cost = 9
    x = 43
    y = 22
    offset = {
        x = -17
        y = -16
        trigger = {
            check_variable = {
                var = PRC_49_60_focus_var
                value = 4
                compare = equals
            }
        }
    }
    available = {
        custom_trigger_tooltip = { tooltip = PRC_50s_Lushan_Meeting_availability_tt has_country_flag = PRC_lushan_meeting_unlock_flag }
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 0
				compare = not_equals
			}
            check_variable = {
                var = PRC_49_60_focus_var
                value = 4
                compare = not_equals
            }
        }
    }
    cancelable = no
    completion_reward = {
        set_country_flag = PRC_50s_Lushan_Meeting_flag
        unlock_decision_tooltip = PRC_GLF_Balance_the_Economic_Plan_decision
        unlock_decision_tooltip = PRC_GLF_Attaches_Importance_to_Product_Quality_decision
        unlock_decision_tooltip = PRC_GLF_Allow_Private_Plots_of_Cropland_decision
        unlock_decision_tooltip = PRC_GLF_Oppose_Equalitarianism_decision
        unlock_decision_tooltip = PRC_GLF_Regain_Local_Power_decision
        unlock_decision_tooltip = PRC_GLF_Increase_Development_Proportion_of_Agriculture_decision
    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Purge_Right-leaning_Elements
    icon = GFX_PRC_50s_Purge_Right-leaning_Elements
    cost = 3.6
    x = -1
    y = 1
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_Lushan_Meeting
    }
    mutually_exclusive = {
        focus = PRC_50s_Cross_The_Pride_Trap
    }
    available = {
    	always = no
    }
    completion_reward = {
        custom_effect_tooltip = PRC_50s_Purge_Right-leaning_Elements_tt


    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Cross_The_Pride_Trap
    icon = GFX_PRC_50s_Cross_The_Pride_Trap
    cost = 3.6
    x = 1
    y = 1
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_Lushan_Meeting
    }
    mutually_exclusive = {
        focus = PRC_50s_Purge_Right-leaning_Elements
    }
    available = {
    	custom_trigger_tooltip = {
    		tooltip = autocompleted_by_event
    		always = no
    	}
    }
    completion_reward = {
        custom_effect_tooltip = PRC_50s_Cross_The_Pride_Trap_tt

    }
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Keep_Leaping_Forward
    icon = GFX_PRC_50s_Keep_Leaping_Forward
    cost = 3.6
    x = -2
    y = 2
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_Purge_Right-leaning_Elements
    }
    available = {

    }
    completion_reward = {
		random_owned_state = {
			limit = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } }
			set_temp_variable = { development_progress_change = 15 }
			cwic_add_development_progress = yes
		}
		custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt3
		PRC_glf_exacerbate_famine_effect_3 = yes
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Rectification_Work_of_Commune
    icon = GFX_PRC_50s_Rectification_Work_of_Commune
    cost = 3.6
    x = 0
    y = 2
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_Purge_Right-leaning_Elements
        focus = PRC_50s_Cross_The_Pride_Trap
    }
    available = {

    }
    completion_reward = {
		custom_effect_tooltip = PRC_mitigate_famine_risk_tt
		PRC_glf_mitigate_famine_effect = yes
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_End_Overheating_Status
    icon = GFX_PRC_50s_End_Overheating_Status
    cost = 3.6
    x = 2
    y = 2
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_Cross_The_Pride_Trap
    }
    available = {

    }
    completion_reward = {
		custom_effect_tooltip = PRC_50s_end_overheating_tt
		add_to_variable = { PRC_GLF_rash_advance_var = -5 }
		clamp_variable = { var = PRC_GLF_rash_advance_var min = 0 }
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Consolidate_Communal_Canteens
    icon = GFX_PRC_50s_Consolidate_Communal_Canteens
    cost = 3.6
    x = -1
    y = 3
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_Keep_Leaping_Forward
    }
    prerequisite = {
        focus = PRC_50s_Rectification_Work_of_Commune
    }
    available = {

    }
    completion_reward = {
		custom_effect_tooltip = PRC_exacerbate_risk_of_famine_tt3
		PRC_glf_exacerbate_famine_effect_3 = yes
	}
    ai_will_do = {
        base = 1
    }
}
focus = {
    id = PRC_50s_Allow_Localities_to_Explore_Solutions
    icon = GFX_PRC_50s_Allow_Localities_to_Explore_Solutions
    cost = 3.6
    x = 1
    y = 3
    relative_position_id = PRC_50s_Lushan_Meeting
    prerequisite = {
        focus = PRC_50s_End_Overheating_Status
    }
    prerequisite = {
        focus = PRC_50s_Rectification_Work_of_Commune
    }
    available = {

    }
    completion_reward = {
		random_owned_state = {
			limit = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } OR = { state = 605 state = 601 state = 607 state = 606 state = 597 } }
			set_temp_variable = { development_progress_change = 10 }
			cwic_add_development_progress = yes
		}
	}
	bypass = {
		NOT = { any_owned_state = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } OR = { state = 605 state = 601 state = 607 state = 606 state = 597 } } }
	}
}
focus = {
    id = PRC_Another_face_of_New_China
    icon = GFX_PRC_50s_Integrate_Three_Regions_Revolution_Government
    cost = 0.7
    x = 74
    y = 3
    available = {  # Fixed: changed from trigger (invalid) to available
        custom_trigger_tooltip = { tooltip = PRC_Another_face_of_New_China_availability_tt check_variable = {
            var = PRC_new_democracy_focus_var
            value = 1
            compare = equals
        } }
    }

     allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 1
				compare = not_equals
			}
        }
    }

    mutually_exclusive = {

    }
    completion_reward = {
		add_stability = 0.02
	}
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_transfer_of_power_to_the_Supreme_Council_of_State
    icon = GFX_generic_focus_politics_parliament_handshake
    cost = 1.5
    x = 72
    y = 4
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
        focus = PRC_regular_supreme_meeting
    }
    prerequisite = {
        focus = PRC_Another_face_of_New_China
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_regular_supreme_meeting
    icon = GFX_TheBurgosMeeting
    cost = 1.5
    x = 76
    y = 4
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
        focus = PRC_transfer_of_power_to_the_Supreme_Council_of_State
    }
    prerequisite = {
        focus = PRC_Another_face_of_New_China
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_Socialist_Alliance_formed
    icon = GFX_generic_espionage
    cost = 2.9
    x = 70
    y = 5
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
    }
    prerequisite = {
        focus = PRC_transfer_of_power_to_the_Supreme_Council_of_State
        focus = PRC_regular_supreme_meeting
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_Expand_the_membership_of_democratic_parties
    icon = GFX_goal_generic_build_navy
    cost = 2.9
    x = 78
    y = 5
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
    }
    prerequisite = {
        focus = PRC_transfer_of_power_to_the_Supreme_Council_of_State
        focus = PRC_regular_supreme_meeting
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_policy_research_committee
    icon = GFX_goal_generic_scientific_exchange
    cost = 2.9
    x = 74
    y = 5
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
    }
    prerequisite = {
        focus = PRC_regular_supreme_meeting
        focus = PRC_transfer_of_power_to_the_Supreme_Council_of_State
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_Replanning_the_construction_of_Sanmenxia_Reservoir
    icon = GFX_Generic_Construction
    cost = 2.9
    x = 72
    y = 6
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
    }
    prerequisite = {
        focus = PRC_Socialist_Alliance_formed
    }
    prerequisite = {
        focus = PRC_policy_research_committee
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_Strengthen_inter-unit_cadre_activities
    icon = GFX_PRC_50s_Arrange_for_Cadres_to_Go_South
    cost = 2.9
    x = 76
    y = 6
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
    }
    prerequisite = {
        focus = PRC_Expand_the_membership_of_democratic_parties
    }
    prerequisite = {
        focus = PRC_policy_research_committee
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_Loyal_assistant_of_the_Communist_Party
    icon = GFX_goal_support_communism
    cost = 2.9
    x = 74
    y = 7
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
    }
    prerequisite = {
        focus = PRC_Replanning_the_construction_of_Sanmenxia_Reservoir
    }
    prerequisite = {
        focus = PRC_Strengthen_inter-unit_cadre_activities
    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_G_Young_factions_take_over_government
    icon = GFX_goal_generic_political_pressure
    cost = 2.9
    x = 74
    y = 9
    available = {  # Fixed: changed from trigger (invalid) to available
        check_variable = {
            var = PRC_G_G_focus_var
            value = 0
            compare = equals
        }
        always = no
    }
    allow_branch = {
        NOT = {
            check_variable = {
				var = PRC_focus_tree_var
				value = 1
				compare = not_equals
			}
            check_variable = {
                var = PRC_new_democracy_focus_var
                value = 1
                compare = equals
            }
            check_variable = {
                var = PRC_new_democracy_focus_var
                value = 2
                compare = equals
            }
        }
    }

    mutually_exclusive = {
    }
    prerequisite = {

    }
    prerequisite = {

    }
    completion_reward = {
    }
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_G_Promote_members_of_the_Soviet_faction
    icon = GFX_PRC_50s_Lean_to_Soviet_Side
    cost = 1.5
    x = 72
    y = 10
    allow_branch = {
    }
    available = {
		custom_trigger_tooltip = { tooltip = PRC_50s_soviet_request_ready_tt country_exists = SOV NOT = { has_war_with = SOV } }
	}
    mutually_exclusive = {
        focus = PRC_G_Put_aside_the_disputea_with_the_White_Area_Clique_Faction
    }
    prerequisite = {
       focus = PRC_G_Young_factions_take_over_government
    }
    prerequisite = {

    }
    completion_reward = {
		if = {
			limit = { country_exists = SOV NOT = { has_war_with = SOV } }
			add_opinion_modifier = { target = SOV modifier = small_increase }
			reverse_add_opinion_modifier = { target = SOV modifier = small_increase }
		}
	}
    ai_will_do = {
        factor = 1
    }
	bypass = {
		NOT = { country_exists = SOV }
	}
}
focus = {
    id = PRC_G_Put_aside_the_disputea_with_the_White_Area_Clique_Faction
    icon = GFX_PRC_50s_Liberate_The_Democratic_Parties
    cost = 0.7
    x = 76
    y = 10
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {
        focus = PRC_G_Promote_members_of_the_Soviet_faction
    }
    prerequisite = {
        focus = PRC_G_Young_factions_take_over_government
    }
    prerequisite = {

    }
    completion_reward = {
		add_stability = 0.02
	}
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_G_Invest_more_money_in_military_modernization
    icon = GFX_bag_of_money
    cost = 0.7
    x = 70
    y = 11
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {

    }
    prerequisite = {
        focus = PRC_G_Promote_members_of_the_Soviet_faction
        focus = PRC_G_Put_aside_the_disputea_with_the_White_Area_Clique_Faction
    }
    prerequisite = {

    }
    completion_reward = {
		if = {
			limit = { check_variable = { army_level_value < 20 } }
			increase_military_policy = yes
		}
	}
    ai_will_do = {
        factor = 1
    }
	bypass = {
		check_variable = { army_level_value > 19 }
	}
}
focus = {
    id = PRC_G_Carry_out_the_work_of_reconstructing_party_history
    icon = GFX_Generic_Construction
    cost = 3
    x = 74
    y = 11
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {

    }
    prerequisite = {
        focus = PRC_G_Promote_members_of_the_Soviet_faction
        focus = PRC_G_Put_aside_the_disputea_with_the_White_Area_Clique_Faction
    }
    prerequisite = {

    }
    completion_reward = {
		add_political_power = 25
	}
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_G_Accelerate_the_development_of_heavy_industry
    icon = GFX_goal_generic_construct_civ_factory
    cost = 0.7
    x = 78
    y = 11
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {

    }
    prerequisite = {
        focus = PRC_G_Promote_members_of_the_Soviet_faction
        focus = PRC_G_Put_aside_the_disputea_with_the_White_Area_Clique_Faction
    }
    prerequisite = {

    }
    completion_reward = {
		random_owned_state = {
			limit = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } }
			set_temp_variable = { development_progress_change = 15 }
			cwic_add_development_progress = yes
		}
	}
    ai_will_do = {
        factor = 1
    }
	bypass = {
		NOT = { any_owned_state = { is_owned_by = ROOT is_controlled_by = ROOT is_core_of = ROOT NOT = { development_level_five_check = yes } } }
	}
}
focus = {
    id = PRC_G_Review_the_work_status_of_cadres
    icon = GFX_PRC_50s_Send_Cadre_to_labour_at_The_Grass_Roots_Units
    cost = 0.7
    x = 72
    y = 12
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {

    }
    prerequisite = {
        focus = PRC_G_Invest_more_money_in_military_modernization

    }
    prerequisite = {
        focus = PRC_G_Carry_out_the_work_of_reconstructing_party_history
    }
    completion_reward = {
		add_stability = 0.01
	}
    ai_will_do = {
        factor = 1
    }
}
focus = {
    id = PRC_G_Strengthen_professional_training_for_party_members
    icon = GFX_goal_generic_political_pressure
    cost = 0.7
    x = 76
    y = 12
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {

    }
    prerequisite = {
        focus = PRC_G_Accelerate_the_development_of_heavy_industry

    }
    prerequisite = {
        focus = PRC_G_Carry_out_the_work_of_reconstructing_party_history
    }
    completion_reward = {
		if = {
			limit = { check_variable = { education_level_value < 20 } }
			increase_education_rate = yes
		}
	}
    ai_will_do = {
        factor = 1
    }
	bypass = {
		check_variable = { education_level_value > 19 }
	}
}
focus = {
    id = PRC_G_Take_down_China_Shvernik
    icon = GFX_PRC_50s_Purge_Anti-party_Elements_from_The_Government
    cost = 0.7
    x = 74
    y = 13
    allow_branch = {
    }
    available = {

    }
    mutually_exclusive = {

    }
    prerequisite = {
        focus = PRC_G_Review_the_work_status_of_cadres

    }
    prerequisite = {
        focus = PRC_G_Strengthen_professional_training_for_party_members
    }
    completion_reward = {
		add_stability = 0.02
		add_political_power = -25
	}
    ai_will_do = {
        factor = 1
    }
}

    #1960.2.1-1966.8.8
}
