"""Loan, restructuring and intervention contracts, relative to ordinary oracle 64710ea523."""
import hashlib
import re

from special_project_census import TOKEN

TAB = 'common/scripted_guis/Finance_Tab.txt'
GUI = 'interface/Finance_Tab.gui'
PROMPT = 'localisation/english/custom_trade_stuff_l_english.yml'
TITLE = 'common/scripted_localisation/IC_localisation.txt'
CORE = 'localisation/english/CWIC_core_l_english.yml'
READERS = (GUI, PROMPT, CORE)

# Opening order is the bank status persisted on each debt row.
BANKS = (
    ('Reserve_Bank', 'THIS', 'CurrentReserveMaxBorrowable', (5, 7, 10), ('ReserveCurrentInterestRate', 'ReserveCurrentInterestRate', 'ReserveCurrentInterestRate')),
    ('Domestic_Bank', 'THIS', 'available_liquidity', (5, 10, 15, 20), ('Interest_Rate', 'Interest_Rate', 'Interest_Rate_Adjusted', 'Interest_Rate_Adjusted')),
    ('Banque_Paris', 'BNP', 'CurrentParisMaxBorrowable', (5,), ('ParisCurrentInterestRate',)),
    ('Barclays', 'BRC', 'CurrentBarclaysMaxBorrowable', (5,), ('BarclaysCurrentInterestRate',)),
    ('Chiyoda', 'CHY', 'CurrentMitsubishiMaxBorrowable', (5,), ('MitsubishiCurrentInterestRate',)),
    ('Suisse', 'SKA', 'CurrentSuisseMaxBorrowable', (5,), ('SuisseCurrentInterestRate',)),
    ('Deustche', 'DBA', 'CurrentDeutscheMaxBorrowable', (5,), ('DeutscheCurrentInterestRate',)),
    ('Morgan', 'JPM', 'CurrentMorganMaxBorrowable', (5,), ('MorganCurrentInterestRate',)),
    ('IMF', 'GER', 'CurrentIMFMaxBorrowable', (1, 2, 3, 4), ('7', '9', '12', '15')),
    ('World_Bank', 'WBK', 'CurrentWorldMaxBorrowable', (5, 10, 15, 20, 25, 30, 35), ('1.35', '1.35', '1.62', '1.95', '2.34', '2.81', '3.37')),
)


def openers():
    for code, (name, owner, ceiling, terms, rates) in enumerate(BANKS, 1):
        yield f'Open_{name}_click = {{ set_variable = {{ cwic_quote_bank = {code} }}'
        yield f'set_variable = {{ cwic_quote_owner = {owner}.id }} set_variable = {{ cwic_quote_limit = {ceiling} }}'
        yield 'clear_array = cwic_quote_terms clear_array = cwic_quote_rates'
        for years, rate in zip(terms, rates, strict=True):
            yield f'add_to_array = {{ cwic_quote_terms = {years} }}'
            if rate == 'Interest_Rate_Adjusted':
                base = 'Interest_Rate' if years == 15 else 'cwic_quote_adjusted'
                yield f'set_temp_variable = {{ cwic_quote_adjusted = {{ value = {base} multiply = 1.2 }} }}'
                rate = 'cwic_quote_adjusted'
            yield f'add_to_array = {{ cwic_quote_rates = {rate} }}'
        yield 'set_variable = { cwic_quote_index = 0 } set_variable = { cwic_quote_amount = 0 }'
        yield 'cwic_loan_refresh_draft = yes set_variable = { show_loan_screen = 1 } }'


def banks_allowed():
    for code, (_, owner, ceiling, _, rates) in enumerate(BANKS, 1):
        yield f'AND = {{ check_variable = {{ cwic_quote_bank = {code} }} check_variable = {{ cwic_quote_owner = {owner}.id }}'
        yield f'NOT = {{ check_variable = {{ {ceiling} < cwic_quote_amount }} }}'
        if code <= 8:
            yield f'check_variable = {{ cwic_quote_rates^0 = {rates[0]} }}'
        yield '}'


FX_RECORDER = '''
cwic_fx_obs_service = {
    set_temp_variable = { cwic_fxo_dp = 0 } set_temp_variable = { cwic_fxo_di = 0 } set_temp_variable = { cwic_fxo_dr = 0 }
    for_each_loop = { array = debtTotalsArray index = cwic_fxo_i if = {
        limit = { check_variable = { debtTotalsArray^cwic_fxo_i > 0 }
            NOT = { check_variable = { debtOwnerDomesticStatusArray^cwic_fxo_i > 1900 } } }
        set_temp_variable = { cwic_fxo_p = { value = debtPaymentArray^cwic_fxo_i min = debtTotalsArray^cwic_fxo_i } }
        set_temp_variable = { cwic_fxo_r = debtTotalsArray^cwic_fxo_i } subtract_from_temp_variable = { cwic_fxo_r = cwic_fxo_p }
        set_temp_variable = { cwic_fxo_n = cwic_fxo_r } multiply_temp_variable = { cwic_fxo_n = debtInterestArray^cwic_fxo_i }
        divide_temp_variable = { cwic_fxo_n = 12 }
        set_temp_variable = { cwic_fxo_s = debtOwnerDomesticStatusArray^cwic_fxo_i }
        if = { limit = { check_variable = { cwic_fxo_s < 3 } }
            add_to_temp_variable = { cwic_fxo_dp = cwic_fxo_p } add_to_temp_variable = { cwic_fxo_di = cwic_fxo_n }
            add_to_temp_variable = { cwic_fxo_dr = cwic_fxo_r } }
        else = { set_variable = { cwic_fxo_owner = debtOwnerArray^cwic_fxo_i }
            log = "CWIC_M1;SVC;[GetYear];[GetMonth];[THIS.GetTag];[?cwic_fxo_s|.0];[?var:cwic_fxo_owner.GetTag];[?cwic_fxo_p|.5];[?cwic_fxo_n|.5];[?cwic_fxo_r|.5]" }
    } }
    clear_variable = cwic_fxo_owner
    log = "CWIC_M1;SVC;[GetYear];[GetMonth];[THIS.GetTag];2;[THIS.GetTag];[?cwic_fxo_dp|.5];[?cwic_fxo_di|.5];[?cwic_fxo_dr|.5]"
}
cwic_fx_obs_economy = {
    log = "CWIC_M1;ECO;[GetYear];[GetMonth];[THIS.GetTag];[?grossdomesticproduct|.5];[?civilian_sector|.5];[?mill_sector|.5];[?mic_sector|.5];[?rgo_sector|.5];[?food_sector|.5];[?service_sector|.5];[?tourism_infrastructure_count|.5];[?TI_Display|.5];[?CWIC_reserve_currency|.0];[?CWIC_reserve_trust|.5];[?bank_name_prompt|.0]"
}
'''

# Inclusive ranges refer only to the immutable oracle, never to worktree line numbers.
# A reversed range inserts before its first line. Everything else must retain its tokens and order.
CONTRACTS = {
    TAB: (
        (9, 9, 'lender flag', 'image = "[?cwic_quote_owner.GetFlag]"'),
        (12, 12, 'borrower flag', 'image = "[THIS.GetFlag]"'),
        (16, 15, 'screen', 'cwic_economy_enabled = yes check_variable = { show_finance = 1 }'),
        (19, 43, 'preview gates',
            'increase_loan_term_click_enabled = { check_variable = { cwic_quote_index < cwic_quote_last } } '
            'decrease_loan_term_click_enabled = { check_variable = { cwic_quote_index > 0 } } '
            'increase_loan_principal_click_enabled = { check_variable = { cwic_quote_amount < '
            'cwic_quote_limit } } decrease_loan_principal_click_enabled = { check_variable = { '
            'cwic_quote_amount > 0 } } confirm_loan_purchase_click_enabled = { cwic_loan_can_draw = yes }'),
        (47, 75, 'draw and book',
            'if = { limit = { cwic_loan_can_draw = yes } set_variable = { show_loan_screen = 0 } '
            'cwic_loan_refresh_draft = yes set_temp_variable = { money_change_temp = cwic_quote_amount } '
            'cwic_change_money = yes add_to_array = { debtTotalsArray = cwic_quote_amount } add_to_array = '
            '{ debtOwnerArray = cwic_quote_owner } add_to_array = { debtOwnerDomesticStatusArray = '
            'cwic_quote_bank } add_to_array = { debtInterestArray = cwic_quote_interest } add_to_array = { '
            'debtPaymentArray = cwic_quote_payment } add_to_variable = { currentDebt = cwic_quote_amount } '
            'add_to_variable = { currentDebtPayments = cwic_quote_due } set_variable = { bank_name_prompt = '
            'cwic_quote_bank } set_variable = { loan_amount = cwic_quote_amount } '
            'loan_set_assigning_borrowable = yes set_variable = { cwic_quote_amount = 0 }'),
        (78, 144, 'term and amount clicks',
            'cancel_button_click = { set_variable = { show_loan_screen = 0 } } increase_loan_term_click = { '
            'add_to_variable = { cwic_quote_index = 1 } clamp_variable = { var = cwic_quote_index min = 0 '
            'max = cwic_quote_last } cwic_loan_refresh_draft = yes } decrease_loan_term_click = { '
            'add_to_variable = { cwic_quote_index = -1 } clamp_variable = { var = cwic_quote_index min = 0 '
            'max = cwic_quote_last } cwic_loan_refresh_draft = yes } increase_loan_principal_click = { '
            'add_to_variable = { cwic_quote_amount = 1 } clamp_variable = { var = cwic_quote_amount min = 0 '
            'max = cwic_quote_limit } cwic_loan_refresh_draft = yes } decrease_loan_principal_click = { '
            'add_to_variable = { cwic_quote_amount = -1 } clamp_variable = { var = cwic_quote_amount min = '
            '0 max = cwic_quote_limit } cwic_loan_refresh_draft = yes } increase_loan_principal_shift_click '
            '= { add_to_variable = { cwic_quote_amount = 10 } clamp_variable = { var = cwic_quote_amount '
            'min = 0 max = cwic_quote_limit } cwic_loan_refresh_draft = yes } '
            'decrease_loan_principal_shift_click = { add_to_variable = { cwic_quote_amount = -10 } '
            'clamp_variable = { var = cwic_quote_amount min = 0 max = cwic_quote_limit } '
            'cwic_loan_refresh_draft = yes }'),
        (2303, 2303, 'GUI peg preview', 'adopt_currency_peg_click_enabled = { has_political_power > 60 cwic_peg_can_adopt = yes }'),
        (2545, 2769, 'bank terms and capacities', ' '.join(openers())),
        (2856, 2856, 'GUI peg execution',
            'adopt_currency_peg_click = { if = { limit = { has_political_power > 60 cwic_peg_can_adopt = '
            'yes } cwic_action_adopt_currency_peg = yes } }'),
        (2892, 2898, 'payoff preview', 'pay_off_loan_click_enabled = { cwic_loan_can_payoff = yes }'),
        (2904, 2943, 'settle principal',
            'limit = { cwic_loan_can_payoff = yes } set_temp_variable = { money_change_temp = { value = '
            'debtTotalsArray^i multiply = -1 } } cwic_change_money = yes if = { limit = { check_variable = '
            '{ debtOwnerArray^i > 0 } NOT = { check_variable = { debtOwnerArray^i = THIS.id } } } '
            'set_temp_variable = { cwic_bilateral_payment_temp = debtTotalsArray^i } '
            'cwic_credit_bilateral_loan_lender = yes } cwic_restore_loan_liquidity_on_payoff = yes'),
        (2949, 2950, 'refresh and project',
            'Generate_Current_Creditor_List = yes cwic_debt_rebuild_projection = yes } else_if = { limit = '
            '{ cwic_economy_enabled = yes check_variable = { show_finance = 1 } check_variable = { '
            'show_current_loans = 1 } } Generate_Current_Creditor_List = yes }'),
    ),
    'common/scripted_triggers/IC_Economic_System_Triggers.txt': (
        (84, 83, 'credit and peg gates',
            'cwic_loan_can_draw = { cwic_economy_enabled = yes check_variable = { show_finance = 1 } '
            'check_variable = { show_loan_screen = 1 } check_variable = { cwic_quote_amount > 0 } NOT = { '
            'check_variable = { cwic_quote_amount > cwic_quote_limit } } check_variable = { '
            'cwic_quote_index > -1 } check_variable = { cwic_quote_index < cwic_quote_terms^num } '
            'check_variable = { cwic_quote_index < cwic_quote_rates^num } check_variable = { '
            'cwic_quote_years = cwic_quote_terms^cwic_quote_index } check_variable = { cwic_quote_apr = '
            'cwic_quote_rates^cwic_quote_index } check_variable = { cwic_quote_years > 0 } check_variable = '
            '{ cwic_quote_owner > 0 } OR = { BANKS } } cwic_loan_can_payoff = { cwic_economy_enabled = yes '
            'check_variable = { show_finance = 1 } check_variable = { show_current_loans = 1 } '
            'check_variable = { i > -1 } check_variable = { i < debtTotalsArray^num } check_variable = { i '
            '< currentDebtTotalsArray^num } check_variable = { i < debtPaymentArray^num } check_variable = '
            '{ i < debtOwnerArray^num } check_variable = { i < debtOwnerDomesticStatusArray^num } '
            'check_variable = { i < debtInterestArray^num } check_variable = { i < '
            'currentDebtOwnerArray^num } check_variable = { i < currentDebtInterestArray^num } '
            'check_variable = { i < cwic_listed_status^num } check_variable = { i < '
            'cwic_listed_instalment^num } check_variable = { debtTotalsArray^i > 0 } check_variable = { '
            'debtTotalsArray^i = currentDebtTotalsArray^i } check_variable = { debtOwnerArray^i = '
            'currentDebtOwnerArray^i } check_variable = { debtInterestArray^i = currentDebtInterestArray^i '
            '} check_variable = { debtPaymentArray^i = cwic_listed_instalment^i } check_variable = { '
            'debtOwnerDomesticStatusArray^i = cwic_listed_status^i } check_variable = { var = currentMoney '
            'value = debtTotalsArray^i compare = greater_than_or_equals } } cwic_peg_can_adopt = { '
            'cwic_economy_enabled = yes check_variable = { CWIC_fx_regime = 0 } check_variable = { '
            'CWIC_fx_reserves > 5 } NOT = { has_political_power < 60 } }'.replace('BANKS', ' '.join(banks_allowed()))),
        (88, 87, 'AI project reserve of 5% of GDP',
            'cwic_ai_keeps_project_reserve = { if = { limit = { is_ai = yes cwic_economy_enabled = yes } '
            'set_temp_variable = { cwic_project_floor = grossdomesticproduct } multiply_temp_variable = { '
            'cwic_project_floor = 0.05 } add_to_temp_variable = { cwic_project_floor = cwic_project_cost } '
            'NOT = { check_variable = { currentMoney < cwic_project_floor } } } }'),
    ),
    'common/scripted_effects/IC_Loans_and_Interest_Rate_Effects.txt': (
        (1510, 1509, 'draft pricing and remaining service',
            'cwic_debt_rebuild_projection = { if = { limit = { cwic_economy_enabled = yes } set_variable = '
            '{ currentDebt = 0 } set_variable = { domesticTotalDebt = 0 } set_variable = { '
            'currentDebtPayments = 0 } for_each_loop = { array = debtTotalsArray index = cwic_row if = { '
            'limit = { check_variable = { debtTotalsArray^cwic_row > 0 } } add_to_variable = { currentDebt '
            '= debtTotalsArray^cwic_row } if = { limit = { check_variable = { '
            'debtOwnerDomesticStatusArray^cwic_row = 2 } } add_to_variable = { domesticTotalDebt = '
            'debtTotalsArray^cwic_row } } set_temp_variable = { purchase_amount_temp = '
            'debtTotalsArray^cwic_row } set_temp_variable = { cwic_loan_payment_monthly = '
            'debtPaymentArray^cwic_row } set_temp_variable = { cwic_loan_interest_frac = '
            'debtInterestArray^cwic_row } if = { limit = { check_variable = { debtOwnerDomesticStatusArray^cwic_row '
            '> 1900 } } set_temp_variable = { purchase_amount_temp = 0 } } cwic_next_bilateral_payment = yes add_to_variable = { '
            'currentDebtPayments = cwic_bilateral_payment_temp } } } set_variable = { display_balance = { '
            'value = IncomeCheck subtract = currentDebtPayments } } set_variable = { cwic_monthly_balance = '
            'display_balance } } } cwic_loan_refresh_draft = { clamp_variable = { var = cwic_quote_limit '
            'min = 0 } set_variable = { cwic_quote_last = { value = cwic_quote_terms^num subtract = 1 } } '
            'set_variable = { cwic_quote_years = cwic_quote_terms^cwic_quote_index } set_variable = { '
            'cwic_quote_apr = cwic_quote_rates^cwic_quote_index } set_variable = { cwic_quote_interest = { '
            'value = cwic_quote_apr divide = 100 } } set_temp_variable = { cwic_quote_months = { value = '
            'cwic_quote_years multiply = 12 } } set_variable = { cwic_quote_payment = { value = '
            'cwic_quote_amount divide = cwic_quote_months } } set_variable = { cwic_quote_due = { value = '
            'cwic_quote_amount subtract = cwic_quote_payment multiply = cwic_quote_interest divide = 12 add '
            '= cwic_quote_payment } } }'),
        (1570, 1569, 'draw moves X', 'set_temp_variable = { cwic_fxl_amt = loan_amount } set_temp_variable = { cwic_fxl_bank = bank_name_prompt } cwic_fx_loan_flow = yes'),
        (1676, 1675, 'external flow recorder', FX_RECORDER),
        (1677, 1676, 'monthly war state', 'cwic_debt_record_war_state = yes'),
        (2099, 2098, 'reserve issuer overissue',
            'if = { limit = { check_variable = { cwic_fx_liability > CWIC_fx_reserves } } '
            'subtract_from_variable = { CWIC_reserve_trust = 0.02 } }'),
        (2158, 2157, 'recorded war state',
            'cwic_debt_record_war_state = { clr_country_flag = cwic_debt_repudiated clear_array = cwic_debt_enemies '
            'if = { limit = { has_war = yes } every_enemy_country = { PREV = { add_to_array = { cwic_debt_enemies '
            '= PREV.id } } } } if = { limit = { has_capitulated = yes } set_country_flag = cwic_debt_capitulated } '
            'else = { clr_country_flag = cwic_debt_capitulated } } '
            'cwic_debt_settle_vanished = { if = { limit = { OR = { has_country_flag = cwic_debt_capitulated '
            'is_in_array = { array = cwic_debt_enemies value = ROOT.id } } } set_country_flag = '
            'cwic_debt_repudiated } clear_array = cwic_debt_enemies clr_country_flag = cwic_debt_capitulated '
            'cwic_fx_write_off_clearing = yes }'),
        (2159, 2158, 'old output', 'set_temp_variable = { cwic_dt_state_last = cwic_gdp_state_last_month }'),
        (2175, 2178, 'vanished owner leaves nothing',
            'OR = { exists = no check_variable = { cwic_dt_base > 0.001 } } } set_temp_variable = { cwic_dt_share '
            '= 1 } if = { limit = { exists = yes } set_temp_variable = { cwic_dt_share = cwic_dt_state_gdp } '
            'divide_temp_variable = { cwic_dt_share = cwic_dt_base } } else = { set_temp_variable = { cwic_dt_left '
            '= 0 } every_state = { limit = { check_variable = { cwic_gdp_owner_month = PREV.id } } '
            'add_to_temp_variable = { cwic_dt_left = cwic_gdp_state_last_month } } if = { limit = { check_variable '
            '= { cwic_dt_left > cwic_dt_state_last } } set_temp_variable = { cwic_dt_share = cwic_dt_state_last } '
            'divide_temp_variable = { cwic_dt_share = cwic_dt_left } } }'),
        (2186, 2185, 'conquered country repudiates',
            'AND = { exists = no has_country_flag = cwic_debt_repudiated }'),
        (2199, 2200, 'remove principal-only forecast', ''),
        (2215, 2215, 'inherit from rows', ''),
        (2220, 2220, 'remove stale service', ''),
        (2224, 2228, 'both ledgers',
            'cwic_debt_rebuild_projection = yes if = { limit = { check_variable = { cwic_dt_repudiate = 0 } '
            '} event_target:cwic_dt_receiver = { cwic_debt_rebuild_projection = yes } }'),
        (2249, 2248, 'compaction resets total', 'set_variable = { currentDebt = 0 }'),
        (2269, 2268, 'arms credit of any size stays',
            'NOT = { check_variable = { debtOwnerDomesticStatusArray^cwic_debt_i = 13 } }'),
        (2306, 2309, 'compaction rebuilds both totals',
            'else = { add_to_variable = { currentDebt = debtTotalsArray^cwic_debt_i } if = { limit = { '
            'check_variable = { debtOwnerDomesticStatusArray^cwic_debt_i = 2 } } add_to_variable = { '
            'domesticTotalDebt = debtTotalsArray^cwic_debt_i } } }'),
        (2319, 2318, 'snapshot cleanup', 'clear_array = cwic_listed_instalment clear_array = cwic_listed_status'),
    ),
    'common/scripted_effects/IncomeGenerator.txt': (
        (366, 375, 'subsidy pair',
            'if = { limit = { country_exists = var:subsidy_payer NOT = { check_variable = { subsidy_payer = '
            'THIS.id } } } set_temp_variable = { cwic_subsidy_due = subsidiy_base } '
            'var:subsidy_payer = { subtract_from_variable = { currentMoney = cwic_subsidy_due } } '
            'add_to_variable = { IncomeTotal = subsidiy_base } if = { limit = { check_variable = { '
            'cwic_ft_obs_active = 1 } } set_temp_variable = { cwic_ft_obs_subsidy = subsidiy_base } } }'),
        (429, 468, 'credit servicing',
            'if = { limit = { check_variable = { debtOwnerArray^i > 0 } NOT = { check_variable = { '
            'debtOwnerArray^i = THIS.id } } } set_temp_variable = { cwic_bilateral_payment_temp = '
            'debtPaymentArray^i } if = { limit = { check_variable = { debtOwnerDomesticStatusArray^i = 12 } '
            '} add_to_temp_variable = { cwic_bilateral_payment_temp = cwic_loan_interest } } '
            'cwic_credit_bilateral_loan_lender = yes }'),
        (498, 497, 'realized service', 'set_variable = { cwic_service_paid = currentDebtPayments }'),
    ),
    'common/scripted_effects/IC_Economy_Effects.txt': (
        (4, 3, 'clear snapshot', 'clear_array = cwic_listed_instalment clear_array = cwic_listed_status'),
        (17, 16, 'raw instalment and status',
            'add_to_array = { cwic_listed_instalment = debtPaymentArray^i } add_to_array = { '
            'cwic_listed_status = debtOwnerDomesticStatusArray^i }'),
        (22, 21, 'deferred loan owes nothing yet',
            'if = { limit = { check_variable = { debtOwnerDomesticStatusArray^i > 1900 } } '
            'set_temp_variable = { purchase_amount_temp = 0 } }'),
        (806, 806, 'opening debt and reserves',
            'if = { limit = { date < 1949.7.1 } cwic_raise_1949_reserves = yes cwic_seed_starting_debt = yes '
            'cwic_correct_1949_foreign_debt = yes }'),
    ),
    'common/decisions/CWIC_Capital_Controls.txt': (
        (428, 437, 'decision adoption',
            'cost = 0 custom_cost_trigger = { NOT = { has_political_power < 60 } } custom_cost_text = '
            'cwic_peg_adoption_cost available = { cwic_peg_can_adopt = yes } complete_effect = { '
            'cwic_action_adopt_currency_peg = yes }'),
        (440, 442, 'AI pegs only against high inflation, keeping 5 X after the fee',
            'factor = 4 modifier = { factor = 0 NOT = { check_variable = { CWIC_inflation_mom > 0.008 } } } '
            'modifier = { factor = 0 check_variable = { CWIC_fx_reserves < 7 } }'),
        (459, 460, 'AI floats once reserves are low',
            'factor = 500 modifier = { factor = 0 NOT = { check_variable = { CWIC_fx_reserves < 4 } } }'),
    ),
    'common/scripted_effects/IC_Inflation_Effect.txt': (
        (762, 764, 'charge once',
            'if = { limit = { cwic_peg_can_adopt = yes } add_political_power = -60 set_variable = { '
            'CWIC_fx_regime = 1 } subtract_from_variable = { CWIC_fx_reserves = 2 } if = { limit = { '
            'has_global_flag = cwic_ft_obs_enabled } '
            'log = "CWIC_M1;FX;[GetYear];[GetMonth];[THIS.GetTag];peg_adoption;-2" } }'),
        (768, 767, 'float reset',
            'set_variable = { cwic_fx_intervention_requested = 0 } set_variable = { '
            'cwic_fx_intervention_paid = 0 } set_variable = { cwic_fx_intervention_unmet = 0 }'),
    ),
    'common/scripted_effects/IC_Economic_Scripted_Effects.txt': (
        (1011, 1024, 'capped intervention',
            'set_variable = { cwic_fx_intervention_requested = { value = peg_drain max = 0 } } set_variable '
            '= { cwic_fx_intervention_paid = { value = cwic_fx_intervention_requested min = '
            'CWIC_fx_reserves max = 0 } } set_variable = { cwic_fx_intervention_unmet = { value = '
            'cwic_fx_intervention_requested subtract = cwic_fx_intervention_paid } } subtract_from_variable '
            '= { CWIC_fx_reserves = cwic_fx_intervention_paid } if = { limit = { check_variable = { '
            'cwic_ft_obs_active = 1 } } set_temp_variable = { cwic_ft_obs_request = '
            'cwic_fx_intervention_requested } set_temp_variable = { cwic_ft_obs_peg = '
            'cwic_fx_intervention_paid } }'),
        (1044, 1043, 'float reset',
            'set_variable = { cwic_fx_intervention_requested = 0 } set_variable = { '
            'cwic_fx_intervention_paid = 0 } set_variable = { cwic_fx_intervention_unmet = 0 }'),
        (1978, 1977, 'draw moves X', 'set_temp_variable = { cwic_fxl_amt = loan_amount } set_temp_variable = { cwic_fxl_bank = bank_name_prompt } cwic_fx_loan_flow = yes'),
        (2214, 2213, 'startup reserves are not topped up', 'set_country_flag = cwic_fx_opened'),
        (2238, 2250, 'AI deficit draws on cash first, then up to three levels per tax before services',
            'set_temp_variable = { cwic_fr_rich = { value = cwic_fr_gdp multiply = 0.05 } } if = { limit = { '
            'check_variable = { display_balance < 0 } NOT = { check_variable = { currentMoney > cwic_fr_rich } } } '
            'set_temp_variable = { cwic_fr_gap = { value = display_balance multiply = -1 } } '
            'for_loop_effect = { start = 0 end = 3 ' + ' '.join(
                f'if = {{ limit = {{ check_variable = {{ {level}_tax_level_value < cwic_fr_tax_cap }} check_variable = {{ '
                f'cwic_fr_gap > 0 }} }} subtract_from_temp_variable = {{ cwic_fr_gap = {{ value = cwic_tax_base multiply = '
                f'cwic_tax_base_{share}_pct divide = 100 }} }} {effect} = yes }}'
                for level, share, effect in (('upper', 'upper', 'increase_tax_rate'),
                                             ('corporate', 'corporate', 'increase_corporate_tax_rate'),
                                             ('lower_middle', 'middle', 'increase_lower_middle_tax_rate'),
                                             ('lower', 'lower', 'increase_lower_tax_rate'))) +
            ' } if = { limit = { OR = { AND = { check_variable = { cwic_fr_gap > 0 } ' + ' '.join(
                f'NOT = {{ check_variable = {{ {level}_tax_level_value < cwic_fr_tax_cap }} }}'
                for level in ('upper', 'corporate', 'lower_middle', 'lower')) +
            ' } check_variable = { cwic_fr_debt_ratio > 0.6 } } }'),
        (2277, 2312, 'AI surplus funds services, then up to three affordable cuts per tax',
            'set_temp_variable = { cwic_fr_room = display_balance } '
            'if = { limit = { NOT = { check_variable = { currentMoney > cwic_fr_rich } } } '
            'subtract_from_temp_variable = { cwic_fr_room = { value = cwic_gdp_monthly multiply = 0.01 } } } '
            'if = { limit = { check_variable = { cwic_fr_debt_ratio < 0.3 } } ' + ' '.join(
                f'if = {{ limit = {{ check_variable = {{ {level}_level_value < 18 }} check_variable = {{ cwic_fr_room > 0 }} }} '
                f'increase_{level}_rate = yes '
                f'subtract_from_temp_variable = {{ cwic_fr_room = {{ value = cwic_gdp_monthly multiply = {cost} }} }} }}'
                for level, cost in (('education', '0.00165'), ('welfare', '0.002475'), ('healthcare', '0.00165'))) +
            ' } for_loop_effect = { start = 0 end = 3 ' + ' '.join(
                f'if = {{ limit = {{ check_variable = {{ {level}_tax_level_value > 4 }} }} set_temp_variable = {{ cwic_fr_loss = '
                f'{{ value = cwic_tax_base multiply = cwic_tax_base_{share}_pct divide = 100 }} }} if = {{ limit = {{ '
                f'check_variable = {{ cwic_fr_room > cwic_fr_loss }} }} subtract_from_temp_variable = {{ cwic_fr_room = '
                f'cwic_fr_loss }} {effect} = yes }} }}'
                for level, share, effect in (('upper', 'upper', 'lower_tax_rate'),
                                             ('corporate', 'corporate', 'decrease_corporate_tax_rate'),
                                             ('lower_middle', 'middle', 'decrease_lower_middle_tax_rate'),
                                             ('lower', 'lower', 'decrease_lower_tax_rate'))) + ' }'),
    ),
    'common/on_actions/wars_end_on_actions.txt': (
        (68, 67, 'vanished debtor war state',
            'on_startup = { effect = { if = { limit = { cwic_economy_enabled = yes } every_country = { limit = { '
            'has_war = yes } cwic_debt_record_war_state = yes } } } } '
            'on_capitulation_immediate = { effect = { if = { limit = { cwic_economy_enabled = yes } ROOT = { '
            'set_country_flag = cwic_debt_capitulated } } } } '
            'on_annex = { effect = { if = { limit = { cwic_economy_enabled = yes } FROM = { '
            'cwic_debt_settle_vanished = yes } } } }'),
        (70, 69, 'new enemies',
            'if = { limit = { cwic_economy_enabled = yes } if = { limit = { NOT = { is_in_array = { array = '
            'cwic_debt_enemies value = FROM.id } } } add_to_array = { cwic_debt_enemies = FROM.id } } FROM = { '
            'if = { limit = { NOT = { is_in_array = { array = cwic_debt_enemies value = ROOT.id } } } '
            'add_to_array = { cwic_debt_enemies = ROOT.id } } } }'),
    ),
    'common/scripted_effects/IMF_effects.txt': (
        (495, 495, 'programme payment and recorder',
            'set_variable = { CWIC_imf_tranche = { value = grossdomesticproduct multiply = 0.01 max = 0 min = 4 } } '
            'set_temp_variable = { cwic_imf_opening = { value = CWIC_imf_tranche multiply = 2 } } '
            'set_temp_variable = { money_change_temp = cwic_imf_opening } cwic_change_money = yes '
            'set_temp_variable = { cwic_fxl_amt = cwic_imf_opening } set_temp_variable = { cwic_fxl_bank = 9 } cwic_fx_loan_flow = yes '
            'if = { limit = { has_global_flag = cwic_ft_obs_enabled } '
            'log = "CWIC_M1;AID;[GetYear];[GetMonth];[THIS.GetTag];IMF;[?cwic_imf_opening|.5]" }'),
        (530, 530, 'tranche moves X', 'set_temp_variable = { money_change_temp = CWIC_imf_tranche } cwic_change_money = yes set_temp_variable = { cwic_fxl_amt = CWIC_imf_tranche } set_temp_variable = { cwic_fxl_bank = 9 } cwic_fx_loan_flow = yes'),
        (544, 543, 'programme size cleared', 'clear_variable = CWIC_imf_tranche'),
    ),
    'common/scripted_effects/IC_Financial_Scripted_Effects_for_Content.txt': (
        (165, 164, 'paid content loan moves X',
            'set_temp_variable = { cwic_fxl_amt = purchase_amount_temp } set_temp_variable = { cwic_fxl_bank = '
            'bank_name_prompt } if = { limit = { check_variable = { lender_temp = 11 } } set_temp_variable = { '
            'cwic_fxl_bank = 12 } set_variable = { cwic_fxl_owner = event_target:cwic_loan_lender } } '
            'cwic_fx_loan_flow = yes'),
    ),
    'common/scripted_effects/SOV_scripted_effects.txt': (
        (243, 245, 'row reduction', ''),
        (248, 250, 'remaining service', 'cwic_debt_rebuild_projection = yes'),
    ),
    'events/Economic_Penalties.txt': (
        (69, 71, 'default projection', 'cwic_debt_rebuild_projection = yes'),
    ),
    'common/scripted_diplomatic_actions/influence_scripted_diplomatic_actions.txt': (
        (137, 136, 'sponsor eligibility', 'cwic_economy_enabled = yes NOT = { tag = ROOT }'),
        (159, 185, 'sponsor execution',
            'set_temp_variable = { tempDebt = 0 } for_each_loop = { array = debtTotalsArray '
            'add_to_temp_variable = { tempDebt = v } } if = { limit = { cwic_economy_enabled = yes NOT = { '
            'tag = ROOT } NOT = { has_war_with = ROOT } ROOT = { NOT = { has_country_flag = '
            'diplomatic_action_cooldown } } check_variable = { tempDebt > 0 } check_variable = { '
            'ROOT.currentMoney > tempDebt } } RELIEF'),
    ),
    'common/national_focus/COG_70s_Communism.txt': (
        (3073, 3072, 'Soviet relief', 'cwic_debt_rebuild_projection = yes'),
    ),
    'common/national_focus/USA_1990s_Shared.txt': (
        (914, 914, 'Russian relief', 'hidden_effect = { cwic_forgive_debt = yes cwic_debt_rebuild_projection = yes }'),
    ),
    'common/national_focus/WGR_Adenauer_49.txt': (
        (811, 810, 'London relief', 'cwic_debt_rebuild_projection = yes'),
    ),
    CORE: (
        (62, 62, 'reserve movements by cause',
            'Econ_Details_3_TT:0 "§YForeign Exchange Reserves§!\\nForeign currency on hand to pay for imports and defend '
            'your currency.\\nLast month: ordered trade [?.cwic_fx_last_trade|+3]B, private trade '
            '[?.cwic_fx_last_private|+3]B, foreign loans [?.cwic_fx_last_loans|+3]B, Marshall aid [?.cwic_fx_last_aid|+3]B. Private exports grow with industry, resources, farming and tourism; private '
            'imports fall as reserves run low and stop when none are left.\\nOwed in your own reserve currency: [?.cwic_fx_liability|2]B. Soviet bloc '
            'clearing balance: [?.cwic_fx_clearing|+2]B, which cannot pay for Western goods.\\n--------------\\n§YTrade '
            'Shock Crisis§! below §Y3B§!, worse below §O2B§!, §R1B§! and §R0.5B§!.\\nPegging your currency needs more '
            'than §G5B§!."'),
        (221, 220, 'decision cost strings',
            'cwic_peg_adoption_cost:0 "£pol_power  §Y60§!" cwic_peg_adoption_cost_blocked:0 "£pol_power  §R60§!" '
            'cwic_peg_adoption_cost_tooltip:0 "Adopting a peg costs §Y60§! political power and '
            '§Y2B§! in foreign reserves."'),
    ),
}

# Files the oracle lacks or that only gained a reserves-page hook, pinned whole (SHA-256 of the normalized text). Review a change before updating its pin.
PINNED = {
    'common/scripted_effects/IC_FX_1949_Start.txt': 'b9a62bc1aee55be508edba3488899f4c7cb46896cf4b8ef496be60b0e34c1c4a',
    'common/scripted_effects/IC_FX_Effects.txt': '91ac93f927dc2f930d9be7c3e886d5c9166b10f0823bf746bbd812840b01012a',
    'common/scripted_triggers/IC_FX_Triggers.txt': 'b7f4fa2c9b3933121943c74e0aa4f10a651710b96f9b5e1b072cdc854c7fc378',
    'common/scripted_triggers/IC_Trade_Triggers.txt': '05d44145c42c1d2269f1a9ca991ea9edde918c6e94498ebebd16835321434642',
    'common/scripted_guis/Trade_Finance_Pages.txt': '8efc4e611c743755816c8656a64ece3fd357b02b3f03476b87a6c419647dea31',
    'common/scripted_localisation/Trade_Finance_Pages_scripted_loc.txt': 'a0cd5766cff67946d976dba25028e018c692d76a7e94ae364decce3dc21a33e1',
    'interface/Trade_Finance_Pages.gui': 'db8fd107dc961ea048703e40bedfde24fd5777381293cac950e16ec378f8770b',
    'localisation/english/trade_finance_pages_l_english.yml': '534e450510b7d88cddb12a25f42fbaf3aa02b7bc7b5b87160e58f168ddf04b6a',
    'common/scripted_guis/CWIC_crisis_alert_gui.txt': '8564389da1316c66210035ef5a99f676b4ed41b18489cc0b6127aa04d6a85489',
}
FILES = (set(CONTRACTS) | set(PINNED) | {TITLE}) - set(READERS)
# Trade tab text owned by the T4 trade contract (signed delivery, manual request rows, freight in the ledger).
T4_TRADE_KEYS = re.compile(r'\s*(RSS_TRADE_TT|CON_TRADE_TT|CWIC_TRADE_MONEY_BOX|cwic_trade_row_\w+|cwic_trade_refused\w*|cwic_trade_automation_label|cwic_trade_ledger):')


def tokens(text):
    return TOKEN.findall(re.sub(r'#[^\n]*', '', text))


def with_reserves_tab(text):
    """Approved 2026-12-22: six narrower tab buttons, the last one opening the reserves page."""
    for at, (tab, x) in enumerate((('Overview', 22), ('Fiscal', 138), ('Economy', 254), ('Borrowing', 370), ('Debts', 486))):
        head = f'\t\t\tname = "{tab}_Button"\n\t\t\tposition = {{ x = %d y = 325 }}\n\t\t\tquadTextureSprite ="GFX_button_%s"'
        text = text.replace(head % (x, '110x34'), head % (18 + 97 * at, '94x31'))
    policy = '\t\tcontainerWindowType = {\n\t\t\tname = "policy_tab"\n'
    return text.replace(policy, """\t\tbuttonType = {
\t\t\tname = "Exchange_Button"
\t\t\tposition = { x = 503 y = 325 }
\t\t\tquadTextureSprite ="GFX_button_94x31"
\t\t\tbuttonFont = "hoi_16mbs"
\t\t\tbuttonText = "cwic_fxp_tab"
\t\t\tpdx_tooltip = "cwic_fxp_tab_tt"
\t\t}
""" + policy)


def compare_file(path, original, actual):
    if path in (TITLE, GUI, PROMPT):
        expected = original
        for before, after in (
            ('bank_name_prompt =', 'cwic_quote_bank ='), ('currentInterestRateCalc^current_index', 'cwic_quote_apr'),
            ('purchase_length^current_index', 'cwic_quote_years'), ('potential_loan_monthly_cost', 'cwic_quote_due'),
            ('CurrentMaxBorrowable', 'cwic_quote_limit'), ('[?.purchase_amount|Y0]', '[?.cwic_quote_amount|Y2]'),
            ('[?.purchase_amount]', '[?.cwic_quote_amount|2]'),
        ):
            expected = expected.replace(before, after)
        if path == GUI:
            expected = with_reserves_tab(expected)
        if path == PROMPT:
            expected, actual = (''.join(l for l in t.splitlines(True) if not T4_TRADE_KEYS.match(l)) for t in (expected, actual))
        return [] if expected == actual else [f'{path}: quote reader or preserved content changed']
    lines = original.splitlines()
    remaining = tokens(actual)
    cursor = offset = 0
    for start, end, role, spec in CONTRACTS[path]:
        before = tokens('\n'.join(lines[cursor:start - 1]))
        if remaining[offset:offset + len(before)] != before:
            return [f'{path}: unexpected changes before {role}']
        offset += len(before)
        if role == 'sponsor execution':
            # Keep the original payer, cooldown, forgiveness terms and all opinion thresholds.
            outcome = [lines[158], *lines[161:167], 'cwic_debt_rebuild_projection = yes', *lines[167:185], '}']
            spec = spec.replace('RELIEF', '\n'.join(outcome))
        expected = tokens(spec)
        if remaining[offset:offset + len(expected)] != expected:
            return [f'{path}: {role} differs from the approved contract (oracle {start})']
        cursor, offset = end, offset + len(expected)
    return [] if remaining[offset:] == tokens('\n'.join(lines[cursor:])) else [f'{path}: unexpected trailing changes']


def compare(old, new, read_many):
    failures = []
    for path in sorted(FILES - set(PINNED)):
        failures.extend(compare_file(path, old.texts[path], new.texts.get(path, '')))
    pinned = read_many(new.rev, PINNED)
    for path, digest in PINNED.items():
        if hashlib.sha256(pinned.get(path, '').encode('utf-8')).hexdigest() != digest:
            failures.append(f'{path}: differs from the approved live FX rules')
    before, after = read_many(old.rev, READERS), read_many(new.rev, READERS)
    for path in READERS:
        failures.extend(compare_file(path, before[path], after[path]))
    return failures


CALLS = {
    'add_loans_effect': 'opening book', 'automatic_loan_setting': 'deficit draw',
    'automatic_loan_setting_spending': 'compulsory shortfall', 'cwic_transfer_state_debt': 'inherit or repudiate',
    'cwic_compact_debt_arrays': 'compact', 'SOV_KAG_reduce_domestic_bonds': 'domestic relief 10%',
    'cwic_action_adopt_currency_peg': 'adoption', 'cwic_action_float_currency': 'float',
    'cwic_fx_regime_monthly': 'monthly intervention', 'cwic_take_loan': 'content', 'cwic_forgive_debt': 'relief',
}
CALL = re.compile(r'\b(' + '|'.join(CALLS) + r')\s*=\s*yes\b')


def callers(mod, walk, render):
    """Report each call with the terms supplied in its own enclosing block, including conditional terms."""
    for path in mod.paths:
        if not CALL.search(mod.texts[path]):
            continue
        for item, parents in walk(mod.parse(path)):
            name, _, value, pos = item
            if name not in CALLS or value != 'yes':
                continue
            role, terms = CALLS[name], ''
            if name in ('cwic_take_loan', 'cwic_forgive_debt'):
                block = parents[-1][2]
                start = 0
                for index, sibling in enumerate(block):
                    if sibling is item:
                        break
                    if sibling[0] == name:
                        start = index + 1
                terms = render([x for x in block[start:index] if x[0] in ('set_temp_variable', 'if', 'else')])
                if name == 'cwic_forgive_debt':
                    role = 'sponsored' if 'debt_forgive_payer_temp = 1' in terms else 'cashless relief'
                elif 'loan_no_payout_temp = 1' in terms:
                    role = 'conditional book only' if 'lender_temp = 11' in terms else 'standard book only'
                elif 'lender_temp = 11' in terms:
                    role = 'bilateral payout'
                else:
                    role = 'standard payout'
            elif name == 'add_loans_effect' and not path.endswith('/StartupMoney.txt'):
                role = 'standard content dispatch'
            yield path, mod.line(path, pos), name, role, terms
