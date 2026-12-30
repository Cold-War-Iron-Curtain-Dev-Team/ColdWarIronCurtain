"""Exercise the commercial banking scripts with the same fixed-point interpreter as lending."""
import json
import unittest

from test_banking import EFFECTS, ENGINE_PATH, ONE, PACK, get, load_blocks
from test_lending import country, close, SCREEN, CHOICES


def opened(tag="USA", year=1949, **args):
    c = country(tag, year, **args)
    c.run("cb_open")
    return c


def reload_country(c):
    new = country(c.tag)
    new.saved = json.loads(json.dumps(c.saved))
    new.flags = set(c.flags)
    new.modifiers = set(c.modifiers)
    new.run("cb_init")
    return new


def click(c, key):
    c.execute(get(get(SCREEN, "effects"), "cb_btn_"+key+"_click"))


def sign(c):
    click(c, "hold")
    click(c, "sign")


class Commercial(unittest.TestCase):
    def test_rosters_and_balance_ownership(self):
        for tag in "USA ENG FRA WGR JAP SWI RAJ BRA SAF".split():
            for year in (1949,1980):
                c = opened(tag,year)
                self.assertIn(c.saved["cb_kind"].count(0), range(2,6))
                self.assertEqual(sum(c.saved["cb_equity"]), c.value("cwic_bank_capital")*1000)
                self.assertEqual(len(set(c.saved["cb_name"])), c.value("cb_name^num")//ONE)
        for x,size in [(3,1),(9,5),(16,5),(21,3)]:
            c = opened("PER",x_axis=x)
            self.assertEqual(c.value("cb_name^num"),size*ONE)
            self.assertEqual(c.value("cb_weight_sum"),size*ONE)
            if x == 3:
                self.assertEqual(c.value("cb_share^0"),100*ONE)
        self.assertEqual(opened("PER",gdp=3).value("cb_name^num"),3*ONE)

    def test_freight_reload_and_maturity(self):
        c = opened()
        self.assertEqual(c.value("cb_case"), ONE)
        self.assertEqual(c.value("cb_held^0"),0)
        room = c.value("cb_room^1")
        click(c,"hold")
        self.assertEqual(c.value("cb_held^0"),96*ONE)
        c = reload_country(c)
        click(c,"sign")
        cash = c.value("currentMoney")
        self.assertEqual(cash,100*ONE-2400)
        self.assertEqual(c.value("cb_committed"),96*ONE)
        self.assertEqual(c.value("cb_room^1"),room)
        click(c,"sign")
        self.assertEqual(c.value("currentMoney"),cash)
        self.assertEqual(c.value("cb_l_id^num"),ONE)
        close(c)
        c = reload_country(c)
        self.assertEqual(c.value("cb_l_principal^0"),92*ONE)
        self.assertEqual(c.value("cb_l_public^0"),23*ONE)
        self.assertEqual(c.value("cb_income^0"),36000)
        before = json.dumps(c.saved)
        c.run("cwic_bl_close_month")
        self.assertEqual(json.dumps(c.saved),before)
        for _ in range(23):
            close(c)
        self.assertEqual(c.value("cb_l_id^num"),0)
        self.assertEqual(c.value("cb_committed"),0)
        self.assertEqual(c.value("cb_output"),0)
        self.assertEqual((c.value("currentMoney")-100*ONE)*1000+c.value("cwic_bl_cash_carry"),112500)

    def test_old_save_and_decision_route(self):
        c = country()
        c.run("cwic_bl_fund_a")
        close(c)
        cash = c.value("currentMoney")
        c.execute(get(get(CHOICES,"cb_browse"),"complete_effect"))
        self.assertEqual(c.value("cwic_bank_page"),5*ONE)
        self.assertEqual(c.value("cb_l_principal^0"),92*ONE)
        self.assertEqual(c.value("cb_l_public^0"),23*ONE)
        self.assertEqual(c.value("cwic_bl_left"),0)
        self.assertEqual(c.value("currentMoney"),cash)
        c = reload_country(c)
        self.assertEqual(c.value("cb_l_id^num"),ONE)
        close(c)
        self.assertEqual(c.value("cb_l_principal^0"),88*ONE)

    def test_stale_quote_switch_and_concurrent_orders(self):
        c = opened()
        click(c,"hold")
        click(c,"next")
        self.assertEqual(c.value("cb_held^0"),0)
        click(c,"hold")
        c.saved["global.num_days"] += 31*ONE
        click(c,"sign")
        self.assertEqual(c.value("cb_serial"),0)
        click(c,"cancel")
        c.saved["cb_q_duration"]=ONE
        sign(c)
        click(c,"next")
        click(c,"a")
        sign(c)
        self.assertEqual(c.value("cb_output"),4000)
        self.assertEqual(c.value("cb_committed"),192*ONE)
        close(c)
        self.assertEqual(c.value("cb_output"),2000)
        self.assertEqual(c.value("cb_l_id^num"),2*ONE)
        self.assertEqual(c.value("cb_committed"),184*ONE)
        close(c)
        self.assertEqual(c.value("cb_output"),2000)

    def test_custom_split_buy_sell(self):
        for split,pct in [(0,6000000),(50,5454545),(100,5000000)]:
            c = opened()
            c.saved["cb_equity"][0]=100*ONE
            c.saved["cb_share"][0]=40*ONE
            c.saved.update(cb_bid=20*ONE,cb_split=split*ONE)
            click(c,"buy")
            self.assertEqual(c.value("cb_share^0"),pct)
            self.assertEqual(c.value("cb_equity^0"),100*ONE+split*ONE//5)
            self.assertEqual(c.value("currentMoney"),100*ONE-2000)
            click(c,"sell")
            self.assertEqual(c.value("cb_share^0"),pct-20*ONE)

    def test_binding_orders_require_current_majority(self):
        for stake, stress, civil, default, allowed in [
            (50,18,False,False,False),(51,18,False,False,True),
            (100,30,False,False,False),(100,18,True,False,False),(100,18,False,True,False)]:
            c = opened()
            c.saved["cwic_bank_npl_pct"]=stress*ONE
            c.saved["cb_share"][0]=100*ONE
            click(c,"hold")
            c.saved["cb_share"][0]=stake*ONE
            c.civil_war=civil
            if default:
                c.flags.add("CWIC_DEFAULTED")
            click(c,"sign")
            self.assertEqual(c.value("cb_serial"),0)
            click(c,"order")
            self.assertEqual(c.value("cb_serial"),int(allowed)*ONE)
            if allowed:
                self.assertEqual(c.value("cb_output"),1000)
                close(c)
                self.assertEqual(c.value("cb_bad^0"),80000)
                self.assertEqual(c.value("cb_committed"),9280000)
                c.saved["cwic_bank_npl_pct"]=0
                c.run("cb_rollup")
                self.assertEqual(c.value("cb_output"),2000)
                for _ in range(23):
                    close(c)
                self.assertEqual(c.value("cb_l_term^0"),0)
                self.assertGreater(c.value("cb_bad^0"),0)
                c = reload_country(c)
                close(c)
                self.assertEqual(c.value("cb_a_due^num"),0)
                self.assertEqual(c.value("cb_recovered")+c.value("cb_written"),80000)
                self.assertAlmostEqual(c.value("cb_recovered")/80000,0.64,delta=.002)

    def test_guarantee_grace_and_no_treasury(self):
        c = opened()
        c.saved.update(cb_amount=84*ONE,cb_public=0,cb_term=36*ONE,cb_q_grace=3*ONE,
                       cb_q_mode=ONE,cb_apr=480000)
        sign(c)
        self.assertEqual(c.value("currentMoney"),100*ONE)
        self.assertEqual(c.value("cb_committed"),8500800)
        for _ in range(3):
            close(c)
        self.assertEqual(c.value("cb_l_principal^0"),8500800)
        self.assertEqual(c.value("cb_l_reserve^0"),0)
        self.assertEqual(c.value("cb_income^0"),0)
        self.assertEqual(c.value("cb_l_term^0"),33*ONE)

    def test_late_default_and_guarantee(self):
        c = opened()
        c.saved.update(cb_q_cover=25*ONE,cb_q_early=ONE)
        sign(c)
        c.civil_war=True
        for _ in range(2):
            close(c)
        self.assertEqual(c.value("cb_l_status^0"),0)
        close(c)
        self.assertEqual(c.value("cb_l_status^0"),ONE)
        self.assertGreater(sum(c.saved["cb_a_advance"]),0)
        self.assertEqual(c.value("cb_l_unpaid^0"),c.value("cb_bad^0"))
        c.civil_war=False
        for _ in range(24):
            close(c)
        self.assertEqual(c.value("cb_l_id^num"),0)
        self.assertEqual(c.value("cb_recovered")+c.value("cb_written"),6*ONE)

    def test_preview_uses_persistent_values_and_cash_recheck(self):
        c = opened()
        click(c,"hold")
        c.temp.clear()
        c.saved["currentMoney"]=2400
        click(c,"sign")
        self.assertEqual(c.value("cb_serial"),0)
        self.assertEqual(c.value("currentMoney"),2400)
        c.saved["currentMoney"]=ONE
        c.saved["available_liquidity"]=9500
        click(c,"sign")
        self.assertEqual(c.value("cb_serial"),0)
        self.assertEqual(c.value("currentMoney"),ONE)


    def test_protected_capacity_and_freeze(self):
        c = opened()
        c.temp["cb_b"] = 0
        c.saved.update(cb_target=60*ONE,cb_business=75*ONE)
        for exposure,room in [(64,24),(80,8)]:
            c.saved["cb_limit"][0] = 160*ONE
            c.saved["cb_foreign"][0] = exposure*ONE
            c.saved["cb_room"][0] = (160-exposure)*ONE
            c.run("cb_limits")
            self.assertEqual(c.value("cb_exportroom^0"),0)
            self.assertEqual(c.value("cb_publicroom^0"),room*ONE)
            self.assertEqual(c.value("cb_excess^0"),(exposure-64)*ONE)
        c.saved["cb_equity"][0]=0
        c.run("cb_limits")
        self.assertEqual(c.value("cb_publicroom^0"),0)

    def portfolio(self):
        c=opened()
        c.saved.update(cwic_bank_base_pool=ONE, cb_normal=68*ONE, cb_budget=10*ONE)
        c.temp.update(cb_route=0,cb_face=80*ONE,cb_grade=5*ONE,cb_borrower=17*ONE,
                      cb_home=0,cb_central=0,cb_cash=0,cb_issue=0)
        c.run("cb_register")
        c.run("cb_preview")
        return c

    def test_purchase_repayment_and_chargeoff(self):
        c=self.portfolio()
        self.assertEqual(c.value("cb_sale"),16*ONE)
        self.assertEqual(c.value("cb_price"),1440000)
        self.assertEqual(c.value("cb_print"),440000)
        click(c,"purchase")
        self.assertEqual(c.value("cb_s_central^0"),0)
        click(c,"consent10")
        click(c,"purchase")
        self.assertEqual(c.value("currentMoney"),100*ONE-1000)
        self.assertEqual(c.value("cb_s_central^0"),16*ONE)
        self.assertEqual(c.value("cb_foreign^0"),64*ONE)
        self.assertEqual(c.value("cb_money_out"),440000)
        click(c,"purchase")
        self.assertEqual(c.value("cb_cash_due"),10*ONE)
        c=reload_country(c)
        c.saved.update(cb_strategy=ONE,cb_retained=4*ONE)
        for pay,loss in [(5,0),(35,0),(40,1)]:
            c.temp.update(cb_ref=ONE,cb_pay=pay*ONE,cb_grade=5*ONE,cb_coupon=0,cb_loss_event=loss*ONE)
            c.run("cb_match_payment")
            if pay==5:
                self.assertEqual(c.value("cb_s_central^0"),15*ONE)
                self.assertEqual(c.value("cb_s_face^0"),75*ONE)
                self.assertEqual(c.value("cb_cash_due"),9*ONE)
        self.assertEqual(c.value("cb_s_ref^num"),0)
        self.assertEqual(c.value("cb_retained"),-240000)
        self.assertEqual(c.value("cwic_bl_cash_carry"),8*ONE)

    def test_partial_transfer_and_legacy_rows(self):
        c=self.portfolio()
        click(c,"consent10")
        click(c,"purchase")
        c.temp.update(cb_parent=ONE,cb_face=20*ONE,cb_borrower=42*ONE)
        c.run("cb_split_claim")
        self.assertEqual(c.saved["cb_s_central"],[12*ONE,4*ONE])
        self.assertEqual(c.saved["cb_s_cash"],[750000,250000])
        self.assertEqual(c.saved["cb_s_issue"],[330000,110000])
        self.assertEqual(c.value("cb_foreign^0"),64*ONE)
        c.saved["debtTotalsArray"]=[5*ONE,8*ONE,9*ONE]
        c.temp.update(cb_ref=2*ONE,cb_host=7*ONE)
        c.run("cb_link_debt")
        self.assertEqual(c.saved["cb_d_ref"],[0,0,2*ONE])
        c.temp["cb_d"]=ONE
        c.run("cb_drop_debt")
        self.assertEqual(c.saved["cb_d_ref"],[0,2*ONE])

    def test_closure_insurance_and_payment(self):
        c=opened()
        c.saved["cwic_bank_deposits"]=50000
        c.saved["cb_equity"][0]=-20*ONE
        c.run("cb_rollup")
        c.run("cb_preview")
        self.assertEqual(c.value("cb_assets"),80*ONE)
        self.assertEqual(c.value("cb_protection"),10*ONE)
        click(c,"liquidate")
        click(c,"liquidate")
        self.assertEqual(c.value("cb_claims"),10*ONE)
        self.assertEqual(c.value("cb_uninsured"),10*ONE)
        self.assertEqual(c.value("cb_room^0"),0)
        c.saved["cb_rescue_amount"]=6*ONE
        click(c,"aid")
        self.assertEqual(c.value("cb_claims"),4*ONE)
        c=reload_country(c)
        c.saved.update(cb_funding=ONE,cb_rescue_amount=3*ONE)
        click(c,"aid")
        self.assertEqual(c.value("cb_money_out"),3*ONE)
        self.assertEqual(c.value("cb_claims"),ONE)
        self.assertEqual(c.value("cb_compensated"),9*ONE)
        click(c,"protect")
        self.assertEqual(c.value("cb_claims"),4*ONE)

    def test_reform_moves_claims_once(self):
        c=opened()
        sign(c)
        c.civil_war=True
        close(c)
        c.saved["cb_share"][0]=75*ONE
        c.saved["cb_share"][1]=75*ONE
        total=sum(c.saved["cb_equity"])
        click(c,"divide")
        self.assertEqual(sum(c.saved["cb_equity"]),total)
        self.assertEqual(c.value("cb_name^num"),6*ONE)
        click(c,"partner")
        click(c,"merge")
        self.assertEqual(c.value("cb_l_bank^0"),ONE)
        self.assertEqual(c.value("cb_a_lender^0"),ONE)
        self.assertEqual(sum(c.saved["cb_equity"]),total)
        self.assertEqual(c.value("cb_closed^0"),2*ONE)
        self.assertEqual(c.value("cb_committed"),94*ONE)


    def test_cross_border_service_and_payoff(self):
        host = opened()
        c = opened("ENG")
        c.saved.update({"USA.id": ONE, "THIS.id": 2*ONE, "bank_name_prompt": 8*ONE,
                        "cwic_loan_room": 7*ONE, "Credit_Rating": 5*ONE})
        c.scopes = {ONE:host}
        c.run("cb_route_offer")
        self.assertEqual(c.value("cwic_loan_room"),ONE)
        c.saved.update(loan_amount=8000, debtTotalsArray=[8*ONE,8000],debtPaymentArray=[ONE,500],
                       debtOwnerDomesticStatusArray=[8*ONE,8*ONE])
        c.run("cb_book_debt")
        self.assertEqual(c.saved["cb_d_ref"],[0,ONE])
        self.assertEqual(host.value("cb_foreign^0"),80*ONE)
        c.temp.update(i=0,cwic_loan_interest=10)
        c.run("loan_payoff_change_to_liquidity")
        self.assertEqual(host.value("cb_s_face^0"),80*ONE)
        c.saved["debtOwnerArray"]=[ONE,ONE]
        c.temp.update(i=ONE,cwic_loan_interest=10,cwic_bilateral_payment_temp=500)
        cash_before = host.value("currentMoney")
        c.run("cwic_credit_bilateral_loan_lender")
        self.assertEqual(host.value("currentMoney"),cash_before)
        c.run("loan_payoff_change_to_liquidity")
        self.assertEqual(host.value("cb_s_face^0"),75*ONE)
        self.assertEqual(host.value("cb_income^0"),10000)
        c.saved["debtTotalsArray"][1]=7500
        c.run("cwic_restore_loan_liquidity_on_payoff")
        self.assertEqual(host.value("cb_s_face^num"),0)

    def test_history_approve_or_decline(self):
        c=opened("SWI",1980)
        c.saved["global.year"]=1999*ONE
        c.run("cb_check_history")
        self.assertGreater(c.value("cb_change"),0)
        click(c,"nochange")
        c=reload_country(c)
        c.run("cb_check_history")
        self.assertEqual(c.value("cb_change"),0)
        self.assertEqual(c.value("cb_name^2"),24*ONE)
        c=opened("SWI",1999)
        before=sum(c.saved["cb_equity"])
        click(c,"yeschange")
        self.assertEqual(c.value("cb_name^2"),42*ONE)
        self.assertEqual(c.value("cb_closed^1"),2*ONE)
        self.assertEqual(sum(c.saved["cb_equity"]),before)
        c=opened("JAP",1952)
        click(c,"yeschange")
        self.assertEqual(c.value("cb_name^3"),21*ONE)
        self.assertEqual(c.value("currentMoney"),100*ONE-1000)
        click(c,"yeschange")
        self.assertEqual(c.value("cb_name^num"),4*ONE)

    def test_collateral_workout_and_industry_scaling(self):
        c=opened()
        c.saved.update(cb_q_security=100*ONE, industrial_complex_quantity=200*ONE)
        sign(c)
        self.assertEqual(c.value("cb_output"),1000)
        c.civil_war=True
        for _ in range(3):
            close(c)
        self.assertEqual(c.value("cb_l_status^0"),ONE)
        click(c,"dispose")
        self.assertEqual(c.value("cb_l_security^0"),0)
        self.assertEqual(c.value("cb_l_unpaid^0"),0)
        self.assertEqual(c.value("cb_recovered"),6*ONE)
        click(c,"dispose")
        self.assertEqual(c.value("cb_recovered"),6*ONE)

    def plant(self):
        c=opened()
        site=country("STATE")
        c.saved.update({"THIS.id":ONE,"num_of_civilian_factories_available_for_projects":3*ONE})
        site.owner=site.controller=c
        site.built=[]
        site.space=1
        c.scopes={10*ONE:site}
        c.saved.update(cb_site=10*ONE,cb_facility=ONE,cb_apr=8*ONE)
        sign(c)
        self.assertEqual(c.value("cb_l_facility^0"),ONE)
        return c,site

    def test_assign_occupation_and_delivery(self):
        c,site=self.plant()
        click(c,"assign")
        click(c,"assign")
        close(c)
        self.assertEqual(c.value("cb_l_work^0"),3*ONE)
        self.assertEqual(c.value("cb_factory_use"),2*ONE)
        site.controller=opened("ENG")
        close(c)
        self.assertEqual(c.value("cb_l_work^0"),3*ONE)
        self.assertEqual(c.value("cb_factory_use"),0)
        c=reload_country(c)
        c.scopes={10*ONE:site}
        site.owner=site.controller=c
        for _ in range(10):
            close(c)
        self.assertEqual(site.built,["industrial_complex"])
        self.assertEqual(c.value("cb_l_done^0"),ONE)
        self.assertEqual(c.value("cb_factory_use"),0)

    def test_territorial_transfer(self):
        c,site=self.plant()
        host=opened("ENG")
        host.saved["THIS.id"]=2*ONE
        c.scopes[2*ONE]=host
        host.scopes={10*ONE:site,ONE:c}
        for _ in range(6):
            close(c)
        site.owner=site.controller=host
        click(c,"transfer")
        click(host,"refuse")
        self.assertEqual(c.value("cb_l_host^0"),0)
        click(c,"transfer")
        click(host,"agree")
        self.assertEqual(c.value("cb_l_host^0"),2*ONE)
        self.assertEqual(c.value("cb_foreign^0"),72*ONE)
        self.assertEqual(c.value("cb_l_work^0"),6*ONE)
        for _ in range(6):
            close(c)
        self.assertEqual(site.built,["industrial_complex"])


    def test_capacity_reference_and_cap_cut(self):
        from banking_reference import CommercialCapacity
        c = opened()
        click(c,"hold")
        c.saved["cwic_bank_base_pool"] = ONE
        c.saved["cb_foreign"][0] = 0
        c.saved["cb_weight"][0] = ONE//4
        c.saved["cb_weight_sum"] -= 3*ONE//4
        click(c,"sign")
        self.assertEqual(c.value("cb_serial"),0)
        for protected in [0,25,75,100]:
            for foreign in [0,25,64,80,160]:
                book=CommercialCapacity(160*ONE,12*ONE,5*ONE,3*ONE,4*ONE,foreign*ONE)
                for field,value in zip(("limit","outstanding","held","bad","govt","foreign"),vars(book).values()):
                    c.saved["cb_"+field][0]=value
                c.saved["cb_room"][0]=max(0,(160-24-foreign)*ONE)
                c.temp["cb_b"]=0
                c.saved.update(cb_target=60*ONE,cb_business=protected*ONE)
                c.run("cb_limits")
                self.assertEqual(tuple(c.value("cb_"+k+"^0") for k in ("room","publicroom","exportroom","excess")),
                                 book.available(60*ONE,protected*ONE))

    def test_growth_reference_and_log(self):
        from banking_reference import commercial_collection
        for rate in [-100,0,500]:
            c=opened()
            c.global_flags.add("cwic_bank_log_every_month")
            c.saved["CWIC_gdp_growth_mom_annualized"]=rate*ONE
            sign(c)
            c.civil_war=True
            close(c)
            c.civil_war=False
            for _ in range(24):
                close(c)
            self.assertEqual((c.value("cb_recovered"),c.value("cb_written")),
                             commercial_collection(2*ONE,[rate*ONE]*24))
            self.assertEqual(sum("CWIC_CB1;" in msg for msg in c.logs),250)

    def test_full_ai_month_and_disabled_economy(self):
        c=opened()
        c.ai=True
        c.run("cwic_bank_monthly_pulse")
        close(c)
        self.assertEqual(c.value("cb_l_id^num"),ONE)
        self.assertEqual(sum(c.saved["cb_equity"]),c.value("cwic_bank_capital")*1000+c.value("cb_net"))
        self.assertEqual(sum(c.saved["cb_deposits"]),c.value("cwic_bank_deposits")*1000)
        last=c.value("cb_last")
        c.economy=False
        close(c)
        self.assertEqual(c.value("cb_last"),last)
        self.assertNotIn("cwic_cb_active",opened(economy=False).flags)

    def test_variable_investment_and_waiver(self):
        for mode in [0,2]:
            c=opened()
            c.saved.update(cb_amount=84*ONE,cb_public=0,cb_q_grace=3*ONE,cb_q_mode=mode*ONE,cb_apr=480000)
            sign(c)
            self.assertEqual(c.value("cb_output"),1400)
            close(c)
            self.assertEqual(c.value("cb_income^0"),33600 if mode==0 else 0)
            for _ in range(2):
                close(c)
            self.assertEqual(c.value("cb_l_principal^0"),84*ONE)

    def test_nationalization_requires_capital_and_current_quote(self):
        c=opened()
        c.saved["cb_equity"][0]=-5*ONE
        click(c,"national")
        self.assertEqual(c.value("cb_share^0"),100*ONE)
        click(c,"hold")
        self.assertNotIn("cb_talks",c.flags)
        c.saved.update(cb_rescue_amount=6*ONE,cb_recipient=ONE)
        click(c,"aid")
        self.assertEqual(c.value("cb_equity^0"),ONE)
        self.assertEqual(c.value("currentMoney"),100*ONE-600)
        click(c,"aid")
        self.assertEqual(c.value("currentMoney"),100*ONE-600)
        c=self.portfolio()
        click(c,"consent10")
        c.saved["cb_s_rating"][0]=9*ONE
        click(c,"purchase")
        self.assertEqual(c.value("cb_s_central^0"),0)
        self.assertEqual(c.value("cb_discount"),ONE)

    def test_mixed_insurance_and_real_borrowing(self):
        c=opened()
        c.saved.update({"THIS.id":ONE,"cb_claims":10*ONE,"CurrentReserveMaxBorrowable":ONE,
                        "ReserveCurrentInterestRate":3*ONE})
        for source,amount in [(0,6),(2,2),(1,1)]:
            c.saved.update(cb_funding=source*ONE, cb_rescue_amount=amount*ONE)
            click(c,"aid")
        self.assertEqual(c.value("cb_claims"),ONE)
        self.assertEqual(c.value("currentMoney"),100*ONE-600)
        self.assertEqual(c.value("currentDebt"),200)
        self.assertEqual(c.value("debtTotalsArray^0"),200)
        self.assertEqual(c.value("cb_money_out"),ONE)
        self.assertEqual(c.value("cb_compensated"),9*ONE)

    def test_opening_debt_is_not_a_new_commercial_draw(self):
        for year in (1949, 1980):
            with self.subTest(year=year):
                c = opened(year=year)
                c.scopes = {ONE: c}
                c.saved.update({"THIS.id": ONE, "bank_name_prompt": 2*ONE})
                # Even a prior live quote must not supply a stale lender.
                c.run("cwic_load_loan_offer")
                self.assertEqual(c.value("cb_loan_host"), ONE)
                cash, room = c.value("currentMoney"), c.value("available_liquidity")
                c.flags.add("cwic_cb_seeding_debt")
                c.run("cwic_load_loan_offer")
                c.saved["potential_loan_total"] = 240*ONE
                c.temp["cwic_loan_term_years"] = 20*ONE
                c.run("cwic_price_standard_loan")
                c.run("cwic_book_standard_loan")
                c.flags.remove("cwic_cb_seeding_debt")
                self.assertEqual(c.value("debtTotalsArray^0"), 240*ONE)
                self.assertEqual(c.value("debtPaymentArray^0"), ONE)
                self.assertEqual(c.value("domesticTotalDebt"), 240*ONE)
                self.assertEqual(c.value("currentMoney"), cash)
                self.assertEqual(c.value("available_liquidity"), room)
                self.assertEqual(c.value("cb_s_ref^num"), 0)
                self.assertEqual(c.value("cb_govt^0"), 0)
                c.saved.update(show_loan_screen=ONE, cwic_quote_bank=2*ONE, cwic_quote_amount=20000)
                c.run("cwic_quote_loan_draft")
                c.run("cwic_confirm_loan_draft")
                self.assertEqual(c.value("cb_govt^0"), 200*ONE)
                self.assertEqual(c.saved["cb_d_ref"], [0, ONE])
                self.assertEqual(c.value("available_liquidity"), room-20000)

    def test_domestic_draft_and_automatic_fallback(self):
        c=opened()
        c.scopes={ONE:c}
        c.saved.update({"THIS.id":ONE,"show_loan_screen":ONE,"cwic_quote_bank":2*ONE,
                        "cwic_quote_amount":20000,"CurrentWorldMaxBorrowable":4*ONE})
        c.run("cwic_quote_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("cb_govt^0"),200*ONE)
        self.assertEqual(c.value("domesticTotalDebt"),20000)
        self.assertEqual(c.value("cb_d_ref^0"),ONE)
        c.saved.update(cb_normal=100*ONE, cb_business=100*ONE)
        c.temp["cwic_loan_need"]=4000
        c.run("cwic_choose_loan_source")
        self.assertEqual(c.value("bank_name_prompt"),10*ONE)
        self.assertEqual(c.value("cb_loan_host"),0)

    def test_last_resort_keeps_the_emergency_line(self):
        # Every ordinary line is short, so the first pass picks the last resort. Retrying
        # the same short lines must not leave the loan on a bank that has no room.
        c=opened()
        c.scopes={ONE:c}
        c.saved.update({k+".id":ONE for k in ("THIS","FRA","ENG","JAP","SWI","WGR","USA")})
        c.temp["cwic_loan_need"]=1000*ONE
        c.run("cwic_choose_loan_source")
        self.assertEqual(c.value("bank_name_prompt"),9*ONE)
        self.assertEqual(c.value("current_index"),ONE)

    def test_ai_repayment_reaches_the_lending_bank(self):
        key="cwic_ai_repay_domestic_debt"
        EFFECTS.setdefault(key,load_blocks(ENGINE_PATH.with_name("IC_Economic_Scripted_Effects.txt"))[key])
        c=opened()
        c.scopes={ONE:c}
        c.saved.update({"THIS.id":ONE,"show_loan_screen":ONE,"cwic_quote_bank":2*ONE,"cwic_quote_amount":20000})
        c.run("cwic_quote_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("cb_s_face^0"),200*ONE)
        c.temp["cwic_fr_idle"]=2*c.value("debtTotalsArray^0")
        c.run("cwic_ai_repay_domestic_debt")
        self.assertEqual(c.value("debtTotalsArray^0"),0)
        self.assertEqual(c.value("cb_s_ref^num"),0)

    def test_inherited_claim_is_foreign(self):
        c=opened()
        c.saved.update({"THIS.id":17*ONE})
        c.temp.update(cb_route=0,cb_face=80*ONE,cb_grade=5*ONE,cb_borrower=17*ONE,
                      cb_home=ONE,cb_central=0,cb_cash=0,cb_issue=0)
        c.run("cb_register")
        c.temp.update(cb_parent=ONE,cb_face=20*ONE,cb_borrower=42*ONE)
        c.run("cb_split_claim")
        self.assertEqual(c.saved["cb_s_home"],[ONE,0])
        c.temp.update(cb_parent=ONE,cb_face=20*ONE,cb_borrower=17*ONE)
        c.run("cb_split_claim")
        self.assertEqual(c.saved["cb_s_home"],[ONE,0,ONE])

    def test_purchase_order_and_profit_distribution(self):
        for strategy, cash, issue in [(0,900000,396000),(1,856000,440000),(2,1000000,296000)]:
            c = self.portfolio()
            click(c,"consent10")
            click(c,"purchase")
            c.saved.update(cb_strategy=strategy*ONE,cb_remit=25*ONE)
            c.temp.update(cb_ref=ONE,cb_pay=720000,cb_grade=5*ONE,cb_coupon=0,cb_loss_event=0)
            c.run("cb_match_payment")
            self.assertEqual((c.value("cb_cash_due"),c.value("cb_money_out")),(cash,issue))
            c.temp.update(cb_pay=7280000,cb_coupon=ONE)
            c.run("cb_match_payment")
            self.assertEqual((c.value("cb_cash_due"),c.value("cb_money_out")),(0,0))
            self.assertEqual(c.value("cb_retained"),135000)
            self.assertEqual(c.value("cwic_bl_cash_carry"),1045000)

    def test_localisation_and_generated_effect_links(self):
        import re
        from test_banking import MOD
        selectors=(MOD/"common/scripted_localisation/CWIC_Commercial.txt").read_text(encoding="utf8")
        language=(MOD/"localisation/english/CWIC_Commercial_l_english.yml").read_text(encoding="utf-8-sig")
        interface=(MOD/"interface/CWIC_Banking_Screen.gui").read_text(encoding="utf8")
        keys=re.findall(r"^\s+(\w+):0 ",language,re.M)
        self.assertEqual(len(keys),len(set(keys)))
        for key in re.findall(r'(?:text|buttonText|pdx_tooltip) = "(cb_\w+)"',interface):
            self.assertIn(key,keys)
        for key in re.findall(r"localization_key = (cb_\w+)",selectors):
            self.assertIn(key,keys)
        for name in re.findall(r"\[(GetCwicCb\w+)\]",language):
            self.assertIn("name = "+name+"\n",selectors)
        files=list((MOD/"common/scripted_effects").glob("CWIC_Commercial*.txt"))
        files.append(MOD/"common/scripted_triggers/CWIC_Commercial_Banks.txt")
        scripts="\n".join(p.read_text(encoding="utf8") for p in files)
        definitions=re.findall(r"^(cb_\w+)\s*=\s*\{",scripts,re.M)
        self.assertEqual(len(definitions),len(set(definitions)))
        self.assertFalse(set(re.findall(r"\b(cb_\w+)\s*=\s*(?:yes|no)\b",scripts))-set(definitions))

    def test_shortfall_buttons_change_only_the_selected_contribution(self):
        for key, total, public in [("gap0",120,40), ("gap1",104,24)]:
            c = opened()
            c.saved["available_liquidity"] = 8000
            c.run("cb_preview")
            self.assertEqual(c.value("cb_gap"),16*ONE)
            click(c,key)
            self.assertEqual(c.value("cb_public"),public*ONE)
            self.assertEqual(c.value("cb_amount"),total*ONE)
            self.assertEqual(c.value("cb_draw"),80*ONE)
            self.assertEqual(c.value("cb_gap"),0)
            self.assertEqual(c.value("currentMoney"),100*ONE)
            sign(c)
            self.assertEqual(c.value("cb_committed"),80*ONE)
            self.assertEqual(c.value("currentMoney"),100*ONE-public*100)
