"""Phase 2 Trade engine fixture (T4 signed delivery): build DIR [--disabled|--succession|--commitments|--sea|--inputs], build DIR
--reserves [--start 1980] [--disabled], build DIR --natural [--start 1980], build DIR --war, or check --mode MODE FRESH.log
RELOAD.log with MODE enabled, disabled, succession, commitments, sea, reserves or reserves-disabled. Read the accounts of
--natural and --war with `trade_settlement.py`, and their consumer goods output with check --mode goods LOG LOG. Check --inputs
with check --mode inputs GAME.log SAVE_DIR.

Hands-off USA, 1949 (day 1 = 23 May). Day 2 submits content-style requests through `cwic_trade_record_request` only:
  SGP steel 3 <- USA, JAP steel 2 <- USA (competing buyers), ENG steel 2 <- USA (interrupted),
  SGP steel 2 <- CAN (second request, same buyer and item), SGP basic goods 5 <- USA (price .09, rounding),
  FRA steel 1000000 <- ENG (ordinary, larger than any surplus) and then one ENG subject steel 1000000 <- ENG
  (class 1, submitted later but allocated first).
UNS allocates every request monthly; deliveries are the signed `cwic_trade_delivery` modifier, so `resource_imported@`
and `resource_exported@` stay 0. Day 5 USA embargoes ENG through the CWIC array only. Day 12 calls the buyer settlement
again unarmed and, in Full, armed (duplicate guard). Day 20 is the binary checkpoint. Day 38 SGP cash is set to 0
(content requests stay compulsory). Day 45 USA embargoes SGP: the next allocation gives SGP's USA rows 0 and the next
close ends them with reason 1. The reload runs to day 75.

--succession (Full only, day 30 checkpoint, run to day 110): day 2 records SUCCESSION_REQUESTS, then countries
vanish between allocation and billing. Day 10, after the 1 June closes and before the first allocation, PHI annexes
RYU (nothing unbilled: cancelled). Day 12 MEX annexes PAN (inherits steel, a partial aluminium order and a
zero-delivery chromium order) and DOM annexes COS (USA
embargoes DOM on day 13: closed for access); day 13 repeats PAN's and RYU's succession (no effect). Chains: HON ->
GUA (14) -> ELS (16); LEB's states to SYR (25) and SYR's to TUR (26), so NEP's SYR oil is owed to TUR. Day 45 SAU
annexes KUW (SGP's oil repointed, KUW's receivable moved) and TUR annexes IRQ with on_annex suppressed: YEM's IRQ
oil closes as seller gone and the August UNS sweep writes IRQ off. Day 46-47 RAJ annexes AFG and TUR annexes PER
(AFG's PER oil inherited, then repointed). Day 50 PAR annexes BOL and NIC, ISR annexes JOR and LIB (same-heir rows
extinguished). Day 73, after the 2 August allocation, COL annexes ECU. Day 104 MEX releases PAN and TUR releases IRQ,
both clean. Debt: CUB annexes HAI mid-war and ARG annexes PRU after BRA makes it capitulate (day 12), which repudiates
their whole debt; every other vanished country passes all its debt to its states' owners, so none keeps any on day 103.

--commitments (Full only, day 20 checkpoint, run to day 75): held against available cash and FX. Day 2: PAN has cash for
3 steel and places automatic orders of 3 (exactly its cash: rejected), 2 (accepted) and 2 (fits its cash but not what the
first left: rejected); URG has no cash for a manual order; SGP places three manual orders of 1; NIC, HON and PAR order 2
steel; ECU orders 1000000 aluminium as compulsory content with 0.5 X and no cash; BOL holds 8 X. With ample cash, GUA has no reserves and ELS
exactly one bill of them (both rejected); DOM has 1.5 bills, takes one unit of aid and one manual unit, and is refused
another; USA orders with reserves at 0; ITA starts at -1000 X, so its automatic buyers stop. CHA is released for the first time
on day 8; GUA annexes ELS on day 16 and releases it on day 18. Freight: MEX orders steel from USA
by land, RAJ from ENG by sea through Suez, which is closed from day 5 to 45. SGP cancels one order
before delivery (day 5, free) and one after delivery but before billing in June (day 15) and in July (day 45), both
billed at the next close. Day 13 runs USA's consumer-goods buyer against ENG without cash, then with it: only the
accepted order promises ENG's stock. Day 12 USA embargoes NIC after the allocation.
Day 14 MEX annexes HON. Day 25 BOL adopts a peg (2 X). Day 38 PAR's cash is spent before its July bill. Live FX: day 6
checks that an issuer owing more than its reserves loses 0.02 trust; day 50 HUN leaves COMECON and becomes free, day 52
SOV annexes ALB: both lose their clearing balance.

--reserves (either start and rule, day 20 checkpoint, run to day 95, three closes after every change): the reserve
cases of --commitments alone. FIRST_RELEASE is released for the first time on day 8. With --disabled the same orders,
releases and annexation run with a peg, a printed 15 D and a foreign loan and its payoff added, and no country may move
any X after day 3.

--sea (Full only, day 20 checkpoint, run to day 75): losses, the war-risk premium and lost ports. The mod's convoy threat is
replaced by SEA_THREAT, everything else is live. Day 2 records SEA_REQUESTS. Day 14 MEX annexes HON (buyer) and SAU annexes KUW
(seller) with goods under way; day 15 SGP cancels its manual order. Day 5 to 45 Suez is closed: ITA's Gulf oil pays the
surcharge, TUR's French steel does not. Day 21 CUB loses its naval bases after the June delivery: July moves nothing and day
45 gives it one back. GUA never had one.

--inputs (Full only, run with -force_text_save to day 106): a full, a half-lost and an absent shipment, followed into production
lines and a consumer goods recipe. INPUT_ORDERS are ISR's steel, read from its lines in the saves, and FRA's oil, which only its
civilian vehicles use. A fixture modifier cancels both countries' own supply of that good and their reserves are held at -50 X, so no
automatic order adds any. June is peaceful, July has threat 1 and the USA embargoes both on day 60. Each shipment is on the
lines within days and in the recipe at the next close.

--automation (Full only, day 20 checkpoint, run to day 75): a human's import controls. The trigger cwic_trade_auto_rules is
replaced by one without `is_ai = no`, so AI countries given priorities follow them. Day 13 runs the raw buyer for FRA (steel,
oil, aluminium in that priority, no limit) and ITA (the same with a limit). Day 14 runs USA's consumer goods buyer with a limit
and again without one: durables, electronics, basic goods in that priority, vehicles off. Day 38 sets BEL to steel only and
switches SWE's automation off; the July matching stops their orders. JAP steps through every limit and priority.

--arms (Full only, day 30 checkpoint, run to day 106): arms contracts for one helicopter type that no army uses, so every unit can be
counted. Sellers offer half of what they are given. SGP receives 4, 4 and 2; URG has no money at any delivery, so its contract ends
after three misses; NIC is embargoed after its first batch; PAR cancels after one batch and BOL before any; MEX annexes HON after
one batch; SAU annexes KUW, the seller, after two; GUA cannot pay; PER asks for more than CAN offers.

--terms (Full only, same days): the same helicopter on credit and as aid. BRA borrows for 4, 4 and 2, CHL is not liked enough, CUB is cut to
what 2% of its GDP leaves, HON's army needs none. PAR receives a whole gift, NIC's is cancelled after one batch and BOL turns
communist before the first. AI aid and credit run alongside; BRA is kept too poor to buy on its own.
--licences (Full only, same days): SGP buys surplus at 55% in one batch, URG gets no credit for it, GUA pays Canada in full. BRA and CUB buy a
licence in cash and on credit, a second one, a stranger and an empty purse are refused, PAR's is cancelled and NIC's held back.
--joint (Full only, day 30 checkpoint, run to day 136): joint production of a USA model no army uses, 3 units a month. BRA and CUB, on
credit, hold too few units for two months, BRA's of its own make and CUB's Canadian, so the rest is billed. GUA has none, pays for a month
and ends it; PAR never has the money. Both are left with a loan. NIC turns communist, which writes its units off.
--industry (Full only, same days): machinery and technical help. BRA buys 4 lots a month in cash, CUB on credit, GUA asks for 5 and gets the one
it can take, CHL's credit and URG's empty purse are refused, PAR ends its contract and NIC turns communist. GUA pays for technical help and
is refused a second programme, HON gets it as a gift, BOL's stops when it turns communist, FIN pays, and ENG is too poor to teach the USA.
Day 135 runs the yearly catch-up growth twice for GUA and FIN: with the months of help, then without.

--gifts (Full only, same days): scripted weapon gifts. GUA gets rifles the USA has, more guns than it has and tanks it lacks, once as a gift and
once as a sale; a gift to the USA itself and one between enemies cost nothing. The USA focus USA_50s_Back_Papa_Doc and the Czech focus
CZE_Soviet_T55_Tanks run as written. Soviet advisors start technical help for ALB outside the three recipients and the allowance.
The same run checks the size limits on money grants and printed money.

--natural (Full): the recorder only, one line per money-printing decision and per country every 30 days (GOODS_LOG), day 20
checkpoint, run to day 410.
--war (Full, 1949): --natural with the USA at war with the USSR from day 3, run to day 260, for the engine's own convoy threat.
"""
import argparse
import collections
import re
import sys
from decimal import Decimal
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules
import arms_catalogue
import arms_gifts
import trade_settlement as ts

MARK = 'TRR;'
CHECKPOINT, DONE = 20, 75
RESERVES_DONE, NATURAL_DONE, WAR_DONE = 95, 410, 260
SEA_SOURCE = 'common/scripted_effects/IC_Trade_Scripted_Effects.txt'
SEA_THREAT = {'URG': '0.04', 'CHL': '0.05', 'COL': '0.68', 'PER': '1', 'MEX': '1', 'CAN': '0.68', 'SGP': '0.68', 'HON': '0.68'}
CUBAN_PORTS = (7622, 13295, 1550, 7546, 16227, 16228)   # Havana first
# Compulsory orders of (buyer, seller, item, units), except SGP's manual one.
SEA_REQUESTS = (('PAR', 'USA', 5, 10), ('URG', 'USA', 5, 10), ('CHL', 'USA', 5, 10), ('COL', 'USA', 5, 10), ('PER', 'USA', 5, 10),
                ('MEX', 'USA', 5, 10), ('DOM', 'CAN', 5, 5), ('SGP', 'USA', 5, 1, 5), ('SGP', 'KUW', 1, 5), ('HON', 'USA', 5, 10),
                ('CUB', 'USA', 5, 4), ('GUA', 'USA', 5, 4), ('ITA', 'SAU', 1, 2), ('TUR', 'FRA', 5, 2))
AUTO_TRIGGERS = 'common/scripted_triggers/IC_Trade_Triggers.txt'
AUTO_TAGS = ('FRA', 'ITA', 'BEL', 'SWE', 'USA')
AUTO_PRI = {'FRA': (2, 3, 0, 0, 1, 0, 0, 0, 0, 0), 'ITA': (2, 3, 0, 0, 1, 0, 0, 0, 0, 0), 'USA': (2, 2, 2, 2, 2, 2, 3, 1, 0, 2)}
AUTO_LIMIT, AUTO_NEED, AUTO_ROOM, AUTO_DAYS = 30, {1: 100, 2: 5, 5: 4}, 8, (12, 14, 42, 73)
ARMS_TYPE, ARMS_TECH = 'cargo_helicopter_equipment_1', 'cargo_helicopter_1'
ARMS_CHECKPOINT, ARMS_DONE, ARMS_DAYS = 30, 106, (3, 13, 45, 105)
ARMS_SELLERS = {'USA': 100, 'KUW': 20, 'CAN': 8}
# (buyer, seller, units, monthly batch); ARMS_SIGNED gives the result and units where they differ from the request.
ARMS_CONTRACTS = (('SGP', 'USA', 10, 4), ('URG', 'USA', 6, 2), ('NIC', 'USA', 6, 2), ('PAR', 'USA', 6, 2), ('BOL', 'USA', 4, 2),
                  ('HON', 'USA', 6, 2), ('SGP', 'KUW', 6, 2), ('GUA', 'USA', 4, 2), ('PER', 'CAN', 1000, 1))
ARMS_SIGNED = {('GUA', 'USA'): ('1', '4'), ('PER', 'CAN'): ('0', '4')}
ARMS_STOCK = ('USA', 'SGP', 'URG', 'NIC', 'PAR', 'BOL', 'CAN', 'PER', 'GUA')
# USA: 100 - 38 signed, + 4 BOL, + 4 PAR, + 4 HON, + 4 NIC, + 6 URG.
ARMS_STOCK_WANT = {(3, 'USA'): 62, (13, 'USA'): 66, (45, 'USA'): 78, (105, 'USA'): 84, (13, 'SGP'): 6, (45, 'SGP'): 12, (105, 'SGP'): 14,
                   (105, 'URG'): 0, (45, 'NIC'): 2, (105, 'NIC'): 2, (105, 'PAR'): 2, (105, 'BOL'): 0, (105, 'GUA'): 0,
                   (3, 'CAN'): 4, (105, 'CAN'): 4, (13, 'PER'): 1, (105, 'PER'): 4}
# (buyer, seller, units, monthly batch, terms, gift): a loan to a country the USA likes, one refused, one cut to 2% of GDP, a full gift,
# one the donor cancels, one stopped by a communist government and aid nobody needs. TERMS_SIGNED as ARMS_SIGNED.
TERMS_CONTRACTS = (('BRA', 'USA', 10, 4, 1, 0), ('CHL', 'USA', 4, 2, 1, 0), ('CUB', 'USA', 40, 40, 1, 0), ('PAR', 'USA', 6, 2, 2, 1),
                   ('NIC', 'USA', 6, 2, 2, 1), ('BOL', 'USA', 6, 2, 2, 1), ('HON', 'USA', 4, 2, 2, 0))
TERMS_ROOM = '0.01'                       # what 2% of Cuba's GDP leaves after its debts to the USA
TERMS_SIGNED = {('CHL', 'USA'): ('5', '0'), ('HON', 'USA'): ('5', '0')}
TERMS_STOCK = ('USA', 'BRA', 'CHL', 'CUB', 'PAR', 'NIC', 'BOL', 'HON')
TERMS_WANT = {(13, 'BRA'): 4, (45, 'BRA'): 8, (105, 'BRA'): 10, (13, 'PAR'): 2, (45, 'PAR'): 4, (105, 'PAR'): 6, (13, 'NIC'): 2, (105, 'NIC'): 2,
              (105, 'BOL'): 0, (105, 'HON'): 0, (105, 'CHL'): 0}
INPUT_ORDERS = (('ISR', 'USA', 5, 8, 'steel'), ('FRA', 'USA', 1, 2, 'oil'))
INPUT_SAVES, INPUT_DONE = {13: '1949_6_5', 43: '1949_7_5', 74: '1949_8_5'}, 106
CATEGORIES = {'basic': 'cg_basic', 'durable': 'cg_durable', 'vehicles': 'cg_vehicles', 'elec': 'cg_consumer_electronics'}
MATERIALS = ('steel', 'aluminium', 'oil', 'tungsten')
GOODS_LOG = ([f'units_{c}_test2' for c in CATEGORIES] + [f'{v}_produced_this_month' for v in CATEGORIES.values()]
             + [f'{v}_demand' for v in CATEGORIES.values()] + [f'{v}_coverage' for v in CATEGORIES.values()]
             + [f'cwic_cg_need_{m}' for m in MATERIALS] + [f'resource@{m}' for m in MATERIALS] + ['cg_crisis_severity']
             + ['units_basic_test3', 'units_basic_test5', 'units_durable_test3', 'units_durable_test4', 'units_durable_test5',
                'units_vehicles_test6']
             + [f'{v}_producible_tier' for v in ('cg_basic', 'cg_durable', 'cg_vehicles')] + [f'cwic_td_{m}' for m in MATERIALS])
CAL_LOG = (['currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves', 'grossdomesticproduct',
            'num_of_civilian_factories', 'num_of_military_factories', 'num_of_naval_factories', 'cg_crisis_severity']
           + [f'{v}_{k}' for k in ('demand', 'produced_this_month', 'coverage') for v in CATEGORIES.values()]
           + [f'cwic_tfree_{m}' for m in ('oil', 'aluminium', 'rubber', 'tungsten', 'steel', 'chromium',
                                           'cg_basic', 'cg_durable', 'cg_vehicles', 'cg_electronics')])
CAL_CASES = ('USA', 'RAJ', 'KUW', 'SGP', 'SOV', 'KOR', 'JAP', 'EGY', 'BRA', 'ENG', 'GHA')
CAL_RAW = ('oil', 'aluminium', 'food', 'rareEarth', 'steel', 'chromium')
CAL_CG = ('cgBasic', 'cgDurable', 'cgVehicles', 'cgElectronics')
BOOKMARKS = {'1949': 'the_gathering_storm.txt', '1980': '1980.txt'}
FIRST_RELEASE = {'1949': 'CHA', '1980': 'EST'}
PRINTING = 'common/scripted_effects/IC_Inflation_Effect.txt'
REQUESTS = (('SGP', 'USA', 5, 3), ('JAP', 'USA', 5, 2), ('ENG', 'USA', 5, 2),
            ('SGP', 'CAN', 5, 2), ('SGP', 'USA', 7, 5), ('FRA', 'ENG', 5, 1000000))
BUYERS = ('SGP', 'JAP', 'ENG', 'FRA')
CONTROLLED = set(BUYERS)
FIXTURE = {(b, s, i) for b, s, i, _ in REQUESTS}
STATE_DAYS = (1, 9, 11, 13, 30, 39, 41, 44, 50, 70, 72)
SUCCESSION_CHECKPOINT, SUCCESSION_DONE = 30, 110
SUCCESSION_REQUESTS = (('PAN', 'USA', 5, 3), ('PAN', 'CAN', 2, 1000000), ('PAN', 'ICE', 6, 2), ('RYU', 'USA', 5, 2),
                       ('SGP', 'KUW', 1, 2), ('NIC', 'BOL', 2, 2), ('JOR', 'LIB', 5, 2), ('HON', 'USA', 5, 2),
                       ('COS', 'USA', 5, 2), ('LEB', 'USA', 5, 2), ('NEP', 'SYR', 1, 2), ('IRQ', 'USA', 5, 2),
                       ('YEM', 'IRQ', 1, 2), ('ECU', 'USA', 5, 2), ('AFG', 'PER', 1, 2))
ANNEXATIONS = {10: (('PHI', 'RYU'),), 12: (('MEX', 'PAN'), ('DOM', 'COS')), 14: (('GUA', 'HON'),), 16: (('ELS', 'GUA'),),
               45: (('SAU', 'KUW'), ('TUR', 'IRQ')), 46: (('RAJ', 'AFG'),), 47: (('TUR', 'PER'),),
               50: (('PAR', 'BOL'), ('PAR', 'NIC'), ('ISR', 'JOR'), ('ISR', 'LIB')), 73: (('COL', 'ECU'),)}
# (buyer, seller, item): succession actions in order (1 cancelled, 2 inherited, 3 repointed, 4 extinguished,
# 5 written off) and the closing leg (payer, payee, reason, billed), or None when no leg follows the succession.
SUCCESSION_OUTCOMES = {
    ('PAN', 'USA', 5): ((2,), ('MEX', 'USA', 4, True)), ('PAN', 'CAN', 2): ((2,), ('MEX', 'CAN', 4, True)),
    ('PAN', 'ICE', 6): ((1,), None), ('RYU', 'USA', 5): ((1,), None),
    ('SGP', 'KUW', 1): ((3,), ('SGP', 'SAU', 4, True)), ('NIC', 'BOL', 2): ((3, 4), None),
    ('JOR', 'LIB', 5): ((2, 4), None), ('HON', 'USA', 5): ((2, 2), ('ELS', 'USA', 4, True)),
    ('COS', 'USA', 5): ((2,), ('DOM', 'USA', 1, False)), ('LEB', 'USA', 5): ((2, 2), ('TUR', 'USA', 4, True)),
    ('NEP', 'SYR', 1): ((3,), ('NEP', 'TUR', 4, True)), ('IRQ', 'USA', 5): ((5,), None),
    ('YEM', 'IRQ', 1): ((), ('YEM', 'IRQ', 5, False)), ('ECU', 'USA', 5): ((2,), ('COL', 'USA', 4, True)),
    ('AFG', 'PER', 1): ((2, 3), ('RAJ', 'TUR', 4, True))}
RELEASED = (('MEX', 'PAN'), ('TUR', 'IRQ'))
CONQUERED = (('CUB', 'HAI'), ('ARG', 'PRU'))
VANISHED = [dead for pairs in (*ANNEXATIONS.values(), CONQUERED) for _, dead in pairs] + ['LEB', 'SYR']
DEBT_DAYS = (9, 103)
DEBT_STATE = (f'set_temp_variable = {{ trr_x = 0 }} if = {{ limit = {{ has_country_flag = cwic_debt_repudiated }} '
              f'set_temp_variable = {{ trr_x = 1 }} }} log = "{MARK}debt;[?global.trr_day];[THIS.GetTag];[?trr_x|.0];'
              '[?currentDebt|.5];[?debtTotalsArray^num|.0]"')
COMMITMENT_REQUESTS = (('PAN', 'USA', 5, 3, 2, 0), ('PAN', 'USA', 5, 2, 2, 0), ('PAN', 'USA', 5, 2, 2, 0), ('URG', 'USA', 5, 1, 5, 0),
                       *(('SGP', 'USA', 5, 1, 5, 0),) * 3, ('NIC', 'USA', 5, 2, 3, 0), ('HON', 'USA', 5, 2, 3, 0),
                       ('PAR', 'USA', 5, 2, 3, 0), ('ECU', 'CAN', 2, 1000000, 3, 0),
                       ('MEX', 'USA', 5, 2, 3, 0), ('RAJ', 'ENG', 5, 2, 3, 0))
# (buyer, reserves in steel units, requests): cash is ample, so only reserves can refuse these.
RESERVE_REQUESTS = (('GUA', 0, (('GUA', 'USA', 5, 1, 5, 0),)), ('ELS', 1, (('ELS', 'USA', 5, 1, 5, 0),)),
                    ('DOM', 1.5, (('DOM', 'USA', 5, 1, 4, 0), ('DOM', 'USA', 5, 1, 5, 0), ('DOM', 'USA', 5, 1, 5, 0))))
ON_ACTIONS = 'common/on_actions/00_on_actions.txt'
SUCCESSION_STATE = (f'set_temp_variable = {{ trr_x = 0 }} if = {{ limit = {{ exists = yes }} set_temp_variable = {{ trr_x = 1 }} }} '
                    f'log = "{MARK}succ;[?global.trr_day];[THIS.GetTag];[?trr_x|.0];[?cwic_trq_id^num|.0];'
                    '[?cwic_trade_receivable|.5];[?cwic_td_steel|.3];[?cwic_td_oil|.3];[?cwic_td_aluminium|.3]"')
# --licences: the USA can build the next model too, five years newer, so its old one is surplus; Canada's is not. (buyer, seller, model
# step, units, batch, terms, result). Step 0 is ARMS_TYPE, step 1 a licence for the next model.
LICENCE_TECH = 'cargo_helicopter_2'
LICENCE_BARE = 'KUW', 'BRA', 'light_tank_artillery_chassis_1'    # Brazil has the technology but no design: nothing granted or billed
LICENCE_DEALS = (('SGP', 'USA', 0, 10, 4, 0, 0), ('URG', 'USA', 0, 10, 4, 1, 5), ('GUA', 'CAN', 0, 4, 2, 0, 0), ('BRA', 'USA', 1, 1, 1, 0, 0),
                 ('BRA', 'USA', 1, 1, 1, 0, 4), ('CUB', 'USA', 1, 1, 1, 1, 0), ('CHL', 'USA', 1, 1, 1, 0, 3), ('PAR', 'USA', 1, 1, 1, 0, 0),
                 ('NIC', 'USA', 1, 1, 1, 0, 0), ('HON', 'USA', 1, 1, 1, 0, 1))
LICENCE_LIKED = ('BRA', 'CUB', 'PAR', 'NIC', 'HON')
LICENCE_HELD = {'BRA': 1, 'CUB': 1, 'PAR': 0, 'NIC': 0, 'CHL': 0, 'HON': 0}      # from the first delivery on
JOINT_TYPE, JOINT_TECH = 'heavy_tank_destroyer_equipment_1', 'tank_destroyer_1'
JOINT_DONE, JOINT_DAYS = 136, (3, 13, 45, 75, 105, 135)
JOINT_DEALS = {'BRA': 0, 'CUB': 1, 'GUA': 0, 'PAR': 0, 'NIC': 0}      # terms
JOINT_GIVEN = {'BRA': (4, 'BRA'), 'CUB': (5, 'CAN')}                  # units and maker
JOINT_UNITS = {'BRA': [3, 1, 0], 'CUB': [3, 2, 0], 'GUA': [0], 'PAR': [], 'NIC': []}    # out of the stockpile, July to September
JOINT_LOANS = {'GUA': 57, 'PAR': 60}                                  # units turned into debt
JOINT_BONUS = {'BRA': JOINT_DAYS[1:], 'CUB': JOINT_DAYS[1:], 'GUA': (13, 45), 'PAR': JOINT_DAYS[1:5], 'NIC': JOINT_DAYS[1:5]}
# (buyer, seller, lots a month, months, terms, result, lots signed)
MACHINERY_DEALS = (('BRA', 'USA', 4, 12, 0, 0, 4), ('CUB', 'USA', 1, 6, 1, 0, 1), ('GUA', 'USA', 5, 24, 0, 0, 1), ('CHL', 'USA', 1, 6, 1, 5, 0),
                   ('URG', 'USA', 1, 6, 0, 1, 0), ('PAR', 'USA', 1, 6, 0, 0, 1), ('NIC', 'USA', 1, 6, 0, 0, 1))
# (recipient, provider, terms, gift, result)
TECH_DEALS = (('GUA', 'USA', 0, 0, 0), ('GUA', 'USA', 0, 0, 4), ('HON', 'USA', 2, 1, 0), ('BOL', 'USA', 2, 1, 0), ('FIN', 'USA', 0, 0, 0), ('USA', 'ENG', 0, 0, 3))
INDUSTRY_IN = {'BRA': (4, 4, 4, 4, 4), 'CUB': (1, 1, 1, 1, 1), 'GUA': (1, 1, 1, 1, 1), 'PAR': (1, 1, 0, 0, 0), 'NIC': (1, 0, 0, 0, 0)}
TECH_MONTHS = {'GUA': 5, 'HON': 5, 'BOL': 1, 'FIN': 5}
LICENCE_STOCK = {(13, 'SGP'): 10, (105, 'SGP'): 10, (13, 'GUA'): 2, (45, 'GUA'): 4, (105, 'URG'): 0, (105, 'BRA'): 0}


def request(buyer, seller, item, qty, src=3, prom=0):
    return (f'{buyer} = {{ set_temp_variable = {{ cwic_trq_in_seller = {seller}.id }} '
            f'set_temp_variable = {{ cwic_trq_in_item = {item} }} set_temp_variable = {{ cwic_trq_in_qty = {qty} }} '
            f'set_temp_variable = {{ cwic_trq_in_src = {src} }} set_temp_variable = {{ cwic_trq_in_prom = {prom} }} '
            'cwic_trade_record_request = yes }')


def bill_for(units, seller='USA'):
    """Fixture effect: temp cwic_frb = D that `units` of steel from `seller` bill in one month, with freight."""
    return (f'set_temp_variable = {{ cwic_trq_k = 5 }} cwic_trade_item_price = yes set_variable = {{ cwic_trq_cur_seller = {seller}.id }} '
            f'cwic_trade_freight_quote = yes set_temp_variable = {{ cwic_tp_cost = {{ value = cwic_trq_p multiply = {units} }} }} '
            'cwic_trade_freight_bill = yes ')


SUBJECT = ('random_country = { limit = { is_subject_of = ENG NOT = { tag = SGP tag = JAP tag = FRA } } '
           'save_event_target_as = trr_sub set_country_flag = trr_sub '
           'set_temp_variable = { cwic_trq_in_seller = ENG.id } set_temp_variable = { cwic_trq_in_item = 5 } '
           'set_temp_variable = { cwic_trq_in_qty = 1000000 } set_temp_variable = { cwic_trq_in_src = 3 } '
           'cwic_trade_record_request = yes }')
ROWS = ('set_temp_variable = { trr_i = 0 } while_loop_effect = { limit = { check_variable = { trr_i < cwic_trq_id^num } } '
        'set_variable = { trr_s = cwic_trq_seller^trr_i } '
        f'log = "{MARK}row;[?global.trr_day];[THIS.GetTag];[?var:trr_s.GetTag];[?cwic_trq_item^trr_i|.0];'
        '[?cwic_trq_qty^trr_i|.2];[?cwic_trq_dlv^trr_i|.2];[?cwic_trq_class^trr_i|.0];[?cwic_trq_src^trr_i|.0]" '
        'add_to_temp_variable = { trr_i = 1 } }')


def state(tag):
    return (f'log = "{MARK}state;[?global.trr_day];[THIS.GetTag];[?currentMoney|.5];[?cwic_trq_id^num];'
            '[?cwic_trade_receivable|.5];[?resource@steel|.3];[?resource_imported@steel|.3];[?resource_exported@steel|.3];'
            '[?cwic_td_steel|.3];[?resource@cg_basic|.3];[?cwic_td_cg_basic|.3];[?resource_exported@oil|.3];'
            '[?resource_exported@cg_basic|.3]"')


def at(day, body):
    return f'if = {{ limit = {{ check_variable = {{ global.trr_day = {day} }} }} {body} }}'


def skeleton(out, disabled, start='1949', last='1950.1.1'):
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/' + BOOKMARKS[start]
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    (out / 'common/defines/zz_trr.lua').write_text(
        'NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n'
        + ('NDefines.NGame.START_DATE = "1980.1.1.12"\n' if start == '1980' else ''))
    (out / 'tests/zz_trr.txt').write_text(f'last_date = {last}\ntests = {{ trr_checkpoint = {{ success = {{ always = no }} '
                                          'fail = { check_variable = { global.trr_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Trade Settlement Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def write_actions(out, actions):
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced trade fixture')
    (out / 'common/on_actions/zz_trr.txt').write_text(actions, encoding='utf-8')


def build(directory, disabled):
    out = Path(directory)
    skeleton(out, disabled)
    tags = BUYERS + ('USA', 'CAN')
    snapshot = (' '.join(f'{t} = {{ {state(t)} {ROWS} }}' for t in tags)
                + f' every_country = {{ limit = {{ has_country_flag = trr_sub }} {state("SUB")} {ROWS} }}')
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in STATE_DAYS)
    embargo = ('if = { limit = { NOT = { is_in_array = { array = cwic_embargoes value = %s.id } } } '
               'add_to_array = { cwic_embargoes = %s.id } }')
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}')}
  {at(2, ' '.join(request(*r) for r in REQUESTS) + ' ' + SUBJECT)}
  {at(5, embargo % ('ENG', 'ENG'))}
  {at(12, ' '.join(f'{t} = {{ cwic_trade_settle_buyer = yes if = {{ limit = {{ cwic_economy_enabled = yes }} set_temp_variable = {{ cwic_trade_settle_armed = 1 }} cwic_trade_settle_buyer = yes }} }}' for t in ('SGP', 'JAP', 'ENG')))}
  {at(38, 'SGP = { set_variable = { currentMoney = 0 } }')}
  {at(45, embargo % ('SGP', 'SGP'))}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  if = {{ limit = {{ OR = {{ {days} }} }} {snapshot} }}
  {at(DONE, f'log = "{MARK}done"')}
 }} }}
}}
'''
    write_actions(out, actions)


def build_succession(directory):
    out = Path(directory)
    skeleton(out, False)
    events = {2: ' '.join(request(*r) for r in SUCCESSION_REQUESTS),
              13: ('PAN = { set_temp_variable = { cwic_tsc_h = 1 } set_variable = { cwic_tsc_heir = MEX.id } '
                   'cwic_trade_succession = yes } RYU = { set_temp_variable = { cwic_tsc_h = 0 } cwic_trade_succession = yes } '
                   'USA = { if = { limit = { NOT = { is_in_array = { array = cwic_embargoes value = DOM.id } } } '
                   'add_to_array = { cwic_embargoes = DOM.id } } }'),
              25: 'LEB = { every_owned_state = { transfer_state_to = SYR } }',
              26: 'SYR = { every_owned_state = { transfer_state_to = TUR } }',
              104: ' '.join(f'{heir} = {{ release = {tag} }}' for heir, tag in RELEASED)}
    events[10] = ' '.join(f'{a} = {{ declare_war_on = {{ target = {b} type = annex_everything }} }}' for a, b in (('CUB', 'HAI'), ('BRA', 'PRU')))
    events[11] = 'PRU = { every_owned_state = { set_state_controller_to = BRA } }'
    for day, pairs in ANNEXATIONS.items():
        pairs += CONQUERED if day == 12 else ()
        annex = ' '.join(f'{heir} = {{ annex_country = {{ target = {dead} transfer_troops = yes }} }}' for heir, dead in pairs)
        events[day] = f'{events[day]} {annex}' if day in events else annex
    debts = ' '.join(f'{tag} = {{ {DEBT_STATE} }}' for tag in VANISHED)
    snapshot = ' '.join(f'{tag} = {{ {SUCCESSION_STATE} }}' for _, tag in RELEASED)
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;succession" }}')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  {at(SUCCESSION_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  if = {{ limit = {{ check_variable = {{ global.trr_day > 103 }} }} {snapshot} }}
  {' '.join(at(day, debts) for day in DEBT_DAYS)}
  {at(SUCCESSION_DONE, f'log = "{MARK}done"')}
 }} }}
}}
'''
    write_actions(out, actions)
    hook = b'limit = { cwic_economy_enabled = yes } # CWIC_economy game rule\r\n\t\t\t\tFROM = {'
    on_actions = (MOD / ON_ACTIONS).read_bytes()
    if on_actions.count(hook) != 1:
        raise ValueError('on_annex trade succession hook not found')
    (out / ON_ACTIONS).write_bytes(on_actions.replace(
        hook, b'limit = { cwic_economy_enabled = yes NOT = { FROM = { tag = IRQ } } }\r\n\t\t\t\tFROM = {'))


def reserve_orders():
    return (' '.join(f'{tag} = {{ {bill_for(units)} set_variable = {{ currentMoney = 1 }} '
                     f'set_variable = {{ CWIC_fx_reserves = cwic_frb }} }} '
                     + ' '.join(request(*r) for r in orders) for tag, units, orders in RESERVE_REQUESTS)
            + ' USA = { set_temp_variable = { trr_x = CWIC_fx_reserves } set_variable = { CWIC_fx_reserves = 0 } } '
            + request('USA', 'CAN', 5, 1, 5) + ' USA = { set_variable = { CWIC_fx_reserves = trr_x } } '
            'ITA = { set_variable = { CWIC_fx_reserves = -1000 } }')


def first_release(tag):
    return f'random_state = {{ limit = {{ is_core_of = {tag} }} owner = {{ release = {tag} }} }}'


# ITA is no longer short of consumer goods by itself, so its buyer runs once on a forced shortage (ROOT must be the buyer).
SHORT_OF_GOODS = ('on_daily_ITA = { effect = { ' + at(9, 'clr_country_flag = cg_import_cd_basic clear_array = cg_basic_tried_sellers '
                  'set_temp_variable = { trr_bal = cg_basic_monthly_balance } set_variable = { cg_basic_monthly_balance = -20 } '
                  'cwic_cg_auto_import = yes set_variable = { cg_basic_monthly_balance = trr_bal }') + ' } }')


def build_reserves(directory, start, disabled):
    out = Path(directory)
    skeleton(out, disabled, start, f'{int(start) + 1}.1.1')
    loan = ('set_temp_variable = { purchase_amount_temp = 2 } set_temp_variable = { loan_years_temp = 10 } '
            'set_temp_variable = { loan_interest_temp = 3 } set_temp_variable = { lender_temp = 10 } '
            'set_temp_variable = { loan_no_payout_temp = 0 } cwic_take_loan = yes ')
    events = {2: reserve_orders(), 8: first_release(FIRST_RELEASE[start]),
              16: 'GUA = { annex_country = { target = ELS transfer_troops = yes } }', 18: 'GUA = { release = ELS }'}
    if disabled:
        events[4] = ('BOL = { add_political_power = 200 cwic_action_adopt_currency_peg = yes } '
                     'PAR = { cwic_money_print_large = yes } COL = { ' + loan + '} CUB = { ' + loan
                     + 'set_temp_variable = { i = { value = debtTotalsArray^num subtract = 1 } } '
                     'if = { limit = { check_variable = { i > -1 } } cwic_fx_loan_payoff = yes } } ' + request('SGP', 'USA', 5, 1))
    else:
        events[18] += ' ELS = { cwic_ft_obs_rebase = yes }'
    snapshot = ('every_country = { log = "' + MARK + 'x;[?global.trr_day|.0];[THIS.GetTag];[?CWIC_fx_reserves|.5];'
                '[?cwic_fx_liability|.5];[?cwic_fx_clearing|.5];[?cwic_fx_loans_pending|.5];[?CWIC_fx_regime|.0]" }')
    mode = 'disabled' if disabled else 'enabled'
    write_actions(out, f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled if = {{ limit = {{ cwic_economy_{mode} = yes }} log = "{MARK}mode;reserves-{mode};{start}" }}')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {' '.join(at(day, snapshot) for day in (3, *range(5, RESERVES_DONE + 1, 5)))}
  {at(RESERVES_DONE, f'log = "{MARK}done"')}
 }} }}
 {'' if disabled else SHORT_OF_GOODS}
}}
''')


def build_sea(directory):
    out = Path(directory)
    skeleton(out, False)
    threatened_source(out)
    steel = ' '.join(f'{tag} = {{ log = "{MARK}steel;[?global.trr_day|.0];{tag};[?resource@steel|.3];[?cwic_td_steel|.3]" }}'
                     for tag in ('COL', 'PER'))
    ports = f'CUB = {{ log = "{MARK}port;[?global.trr_day|.0];CUB;[?cwic_sea_port|.0];[?cwic_trq_id^num|.0]" }}'
    events = {2: (' '.join(f'{tag} = {{ set_variable = {{ trr_threat = {threat} }} }}' for tag, threat in SEA_THREAT.items()) + ' '
                  + 'SGP = { set_variable = { currentMoney = 5 } set_variable = { CWIC_fx_reserves = 5 } } '
                  + ' '.join(request(*r) for r in SEA_REQUESTS)),
              5: 'set_global_flag = SUEZ_CANAL_BLOCKED',
              14: ('MEX = { annex_country = { target = HON transfer_troops = yes } } '
                   'SAU = { annex_country = { target = KUW transfer_troops = yes } }'),
              15: 'SGP = { set_temp_variable = { cwic_trq_in_item = 5 } cwic_trade_manual_sub = yes }',
              21: 'CUB = { ' + ' '.join(f'remove_building = {{ type = naval_base level = 10 province = {p} }}' for p in CUBAN_PORTS) + ' }',
              45: ('clr_global_flag = SUEZ_CANAL_BLOCKED 315 = { add_building_construction = { type = naval_base level = 1 '
                   f'province = {CUBAN_PORTS[0]} instant_build = yes }} }}')}
    write_actions(out, f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;sea"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {' '.join(at(day, steel) for day in (9, 11, 12))}
  {' '.join(at(day, ports) for day in (12, 44, 73))}
  {at(DONE, f'log = "{MARK}done"')}
 }} }}
}}
''')


def threatened_source(out):
    """Copy the trade effects with the engine's convoy threat replaced by the fixture's trr_threat."""
    text = (MOD / SEA_SOURCE).read_bytes()
    live = b'set_variable = { cwic_sea_threat = convoy_threat }'
    if text.count(live) != 1:
        raise ValueError('convoy threat reader not found')
    (out / SEA_SOURCE).parent.mkdir(parents=True)
    (out / SEA_SOURCE).write_bytes(text.replace(live, b'set_variable = { cwic_sea_threat = trr_threat }'))


def build_inputs(directory):
    out = Path(directory)
    skeleton(out, False)
    threatened_source(out)
    (out / 'tests/zz_trr.txt').write_text('last_date = 1950.1.1\ntests = { ' + ' '.join(
        f'trr_day_{day} = {{ success = {{ always = no }} fail = {{ check_variable = {{ global.trr_day > {day - 1} }} }} }}'
        for day in INPUT_SAVES) + ' }\n')
    (out / 'common/dynamic_modifiers').mkdir(parents=True)
    (out / 'common/dynamic_modifiers/zz_trr.txt').write_text(
        'trr_native = { enable = { always = yes } country_resource_cost_steel = trr_native_steel country_resource_cost_oil = trr_native_oil }\n')
    # A write shows in resource_produced@ one day later, so the correction waits for both.
    cancel = ' '.join(f'{b} = {{ add_to_variable = {{ trr_native_{good} = resource_produced@{good} }} '
                      f'add_to_variable = {{ trr_native_{good} = cwic_td_{good} }} }}' for b, _, _, _, good in INPUT_ORDERS)
    events = {2: ' '.join(f'{b} = {{ set_variable = {{ trr_native_{good} = 0 }} add_dynamic_modifier = {{ modifier = trr_native }} }} '
                          + request(b, s, i, q) for b, s, i, q, good in INPUT_ORDERS),
              20: ' '.join(f'{r[0]} = {{ set_variable = {{ trr_threat = 1 }} }}' for r in INPUT_ORDERS),
              60: ' '.join(f'add_to_array = {{ cwic_embargoes = {r[0]}.id }}' for r in INPUT_ORDERS)}
    rows = ' '.join(f'{b} = {{ set_variable = {{ CWIC_fx_reserves = -50 }} log = "{MARK}input;[?global.trr_day|.0];{b};'
                    f'[?resource_produced@{good}|.3];[?cwic_td_{good}|.3];[?resource@{good}|.3];[?units_vehicles_test2|.3];'
                    '[?units_vehicles_test4|.3];[?units_vehicles_test5|.3];[?cg_vehicles_produced_this_month|.3];'
                    '[?cg_vehicles_producible_tier|.3];[?units_basic_test2|.3];[?units_basic_test3|.3];[?units_basic_test5|.3]" }'
                    for b, _, _, _, good in INPUT_ORDERS)
    write_actions(out, f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;inputs"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  {' '.join(at(day, cancel) for start in (4, 13, 43, 74) for day in range(start, start + (6 if start == 4 else 27), 3))}
  if = {{ limit = {{ check_variable = {{ global.trr_day > 1 }} }} {rows} }}
  {at(INPUT_DONE, f'log = "{MARK}done"')}
 }} }}
}}
''')


def calibration_rows():
    """Monthly calibration sample: one CAL row per country, POP rows for the spec cases and one PRICE row."""
    fields = ';'.join(f'[?{v}|.3]' for v in CAL_LOG)
    pops = ' '.join(f'{t} = {{ set_temp_variable = {{ trr_p = 0 }} every_owned_state = {{ add_to_temp_variable = '
                    f'{{ trr_p = state_population_k }} }} log = "{MARK}pop;[?global.trr_day|.0];{t};[?trr_p|.0]" }}'
                    for t in CAL_CASES)
    prices = ';'.join(f'[?global.{p}BasePrice|.3];[?global.{p}MinPrice|.3];[?global.{p}MaxPrice|.3]' for p in CAL_RAW)
    prices += ';' + ';'.join(f'[?global.{p}BasePrice|.3];[?global.{p}StartPrice|.3]' for p in CAL_CG)
    return (f'every_country = {{ log = "{MARK}cal;[?global.trr_day|.0];[GetYear];[GetMonth];[THIS.GetTag];{fields}" }} '
            f'{pops} log = "{MARK}price;[?global.trr_day|.0];[GetYear];[GetMonth];{prices}"')


def build_natural(directory, start, war=False, years=0, extra=''):
    out = Path(directory)
    skeleton(out, False, start, f'{int(start) + (years + 1 if years else 2)}.1.1')
    text = (MOD / PRINTING).read_bytes().decode('utf-8-sig')
    for size in ('small', 'medium', 'large'):
        head, name, tail = text.partition(f'cwic_money_print_{size} = {{')
        post = re.search(r'\t\tadd_to_variable = \{ currentMoney = .*\r\n', tail[:tail.index('\n}')] if name else '')
        if not post:
            raise ValueError(f'cwic_money_print_{size} body not found')
        line = post[0]
        log = f'\t\tlog = "{MARK}print;[?global.trr_day|.0];[THIS.GetTag];{size};[?currentMoney|.5];[?CWIC_inflation_mom|.5]"\r\n'
        text = head + name + tail.replace(line, log + line, 1)
    (out / PRINTING).parent.mkdir(parents=True)
    (out / PRINTING).write_bytes(text.encode('utf-8'))
    last = WAR_DONE if war else years * 365 + 3 if years else NATURAL_DONE
    goods = ' '.join(f'check_variable = {{ global.trr_day = {day} }}' for day in range(75, last, 30))
    fields = ';'.join(f'[?{v}|.3]' for v in GOODS_LOG)
    monthly = (f' on_monthly_UNS = {{ effect = {{ set_global_flag = trr_cal_due }} }}' if years else '')
    sample = (f'if = {{ limit = {{ has_global_flag = {{ flag = trr_cal_due days > 1 }} }} clr_global_flag = trr_cal_due '
              f'{calibration_rows()} {extra} }} log = "{MARK}tick;[?global.trr_day|.0]"' if years else '')
    write_actions(out, f'''on_actions = {{{monthly}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {sample}
  if = {{ limit = {{ OR = {{ {goods} }} }} every_country = {{ log = "{MARK}goods;[?global.trr_day|.0];[THIS.GetTag];{fields}" }} }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;natural;{start}"')}
  {at(2, extra) if extra else ''}
  {at(3, 'USA = { declare_war_on = { target = SOV type = annex_everything } }') if war else ''}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(last, f'log = "{MARK}done"')}
 }} }}
}}
''')


def build_commitments(directory):
    out = Path(directory)
    skeleton(out, False)
    promised = ('set_temp_variable = { trr_p = 0 } every_country = { add_to_temp_variable = { trr_p = cg_basic_promised } } '
                f'log = "{MARK}promise;[?global.trr_day|.0];ALL;[?trr_p|.5]"')
    buy = ('clr_country_flag = cg_import_cd_basic clear_array = cg_basic_tried_sellers '
           'set_variable = { cg_basic_monthly_balance = -20 } cwic_cg_auto_import = yes ' + promised)
    cancel = 'SGP = { set_temp_variable = { cwic_trq_in_item = 5 } cwic_trade_manual_sub = yes }'
    loan = ('set_temp_variable = { purchase_amount_temp = 2 } set_temp_variable = { loan_years_temp = 10 } '
            'set_temp_variable = { loan_interest_temp = 3 } USA = { save_event_target_as = cwic_loan_lender } ')
    later = ('set_variable = { cwic_fxl_owner = CAN.id } set_temp_variable = { cwic_fs_x = 1.2 } '
             'set_temp_variable = { cwic_fs_rate = 0.03 } set_temp_variable = { cwic_fs_years = 10 } '
             'set_temp_variable = { cwic_fs_status = %d } cwic_1949_add_contract = yes cwic_debt_rebuild_projection = yes')
    canadian = ('for_each_loop = { array = debtOwnerArray index = i if = { limit = { check_variable = { debtOwnerArray^i = CAN.id } } '
                f'log = "{MARK}canada;[THIS.GetTag];[?debtOwnerDomesticStatusArray^i|.0];[?debtTotalsArray^i|.5]" }} }}')
    events = {3: f'PAN = {{ {later % 1949} }} PER = {{ {later % 1950} }} HON = {{ {later % 1950} }}',
              26: (f'COL = {{ {loan} set_temp_variable = {{ lender_temp = 11 }} set_temp_variable = {{ loan_no_payout_temp = 0 }} cwic_take_loan = yes }} '
                   f'PER = {{ {loan} set_temp_variable = {{ lender_temp = 11 }} set_temp_variable = {{ loan_no_payout_temp = 1 }} cwic_take_loan = yes }} '
                   f'CUB = {{ {loan} set_temp_variable = {{ lender_temp = 10 }} set_temp_variable = {{ loan_no_payout_temp = 0 }} cwic_take_loan = yes '
                   'set_temp_variable = { i = { value = debtTotalsArray^num subtract = 1 } } cwic_fx_loan_payoff = yes '
                   'cwic_restore_loan_liquidity_on_payoff = yes set_variable = { debtTotalsArray^i = 0 } cwic_debt_rebuild_projection = yes } '
                   'CHL = { set_temp_variable = { debt_forgive_lender_temp = 0 } set_temp_variable = { debt_forgive_share_temp = 0.5 } '
                   'set_temp_variable = { debt_forgive_payer_temp = 0 } cwic_forgive_debt = yes cwic_debt_rebuild_projection = yes }'),
              30: 'NOR = { set_politics = { ruling_party = communism elections_allowed = no } }',
              43: ' '.join(f'{tag} = {{ {canadian} }}' for tag in ('PAN', 'PER', 'MEX', 'ENG')),
              2: ('PAN = { ' + bill_for(3) + 'set_variable = { currentMoney = cwic_frb } } '
                  'URG = { set_variable = { currentMoney = 0 } } ECU = { set_variable = { currentMoney = 0 } set_variable = { CWIC_fx_reserves = 0.5 } } '
                  'BOL = { set_variable = { CWIC_fx_reserves = 8 } set_variable = { CWIC_fx_regime = 0 } } '
                  + ' '.join(request(*r) for r in COMMITMENT_REQUESTS) + ' '
                  + reserve_orders()),
              5: cancel + ' set_global_flag = SUEZ_CANAL_BLOCKED', 15: cancel,
              45: cancel + ' clr_global_flag = SUEZ_CANAL_BLOCKED',
              8: first_release('CHA'),
              16: 'GUA = { annex_country = { target = ELS transfer_troops = yes } }',
              18: 'GUA = { release = ELS } ELS = { cwic_ft_obs_rebase = yes }',
              12: ('NIC = { if = { limit = { NOT = { is_in_array = { array = cwic_embargoes value = USA.id } } } '
                   'add_to_array = { cwic_embargoes = USA.id } } } '
                   'USA = { if = { limit = { NOT = { is_in_array = { array = cwic_embargoes value = NIC.id } } } '
                   'add_to_array = { cwic_embargoes = NIC.id } } }'),
              13: ('USA = { set_temp_variable = { trr_cash = currentMoney } set_temp_variable = { trr_bal = cg_basic_monthly_balance } '
                   'set_variable = { currentMoney = 0 } '
                   f'{promised} {buy} set_variable = {{ currentMoney = trr_cash }} {buy} '
                   'set_variable = { cg_basic_monthly_balance = trr_bal } }'),
              14: 'MEX = { annex_country = { target = HON transfer_troops = yes } }',
              6: ('CAN = { set_temp_variable = { trr_r = CWIC_reserve_currency } set_temp_variable = { trr_t = CWIC_reserve_trust } '
                  'set_temp_variable = { trr_f = CWIC_inflation_mom } set_variable = { CWIC_reserve_currency = 1 } '
                  'set_variable = { CWIC_reserve_trust = 0.5 } set_variable = { CWIC_inflation_mom = 0.005 } '
                  'set_variable = { cwic_fx_liability = CWIC_fx_reserves } cwic_reserve_currency_update = yes '
                  f'log = "{MARK}trust;[?CWIC_reserve_trust|.5]" add_to_variable = {{ cwic_fx_liability = 1 }} '
                  f'cwic_reserve_currency_update = yes log = "{MARK}trust;[?CWIC_reserve_trust|.5]" '
                  'set_variable = { cwic_fx_liability = 0 } set_variable = { CWIC_reserve_currency = trr_r } '
                  'set_variable = { CWIC_reserve_trust = trr_t } set_variable = { CWIC_inflation_mom = trr_f } }'),
              50: ('HUN = { COMECON_member_leave = yes } SOV = { set_autonomy = { target = HUN autonomous_state = autonomy_free } }'),
              52: 'SOV = { annex_country = { target = ALB transfer_troops = yes } }',
              25: ('BOL = { set_variable = { CWIC_fx_regime = 0 } add_political_power = 200 '
                   'cwic_action_adopt_currency_peg = yes }'),
              38: 'PAR = { set_variable = { currentMoney = 0 } }'}
    write_actions(out, f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;commitments"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(DONE, f'log = "{MARK}done"')}
 }} }}
 {SHORT_OF_GOODS}
}}
''')


def import_controls(tag, priorities=(2,) * 10, limit=0):
    return (f'{tag} = {{ set_variable = {{ trade_automation = 2 }} clear_array = cwic_tai_pri add_to_array = {{ cwic_tai_pri = 2 }} '
            + ' '.join(f'add_to_array = {{ cwic_tai_pri = {p} }}' for p in priorities) + f' set_variable = {{ cwic_tai_limit = {limit} }} }}')


def build_automation(directory):
    out = Path(directory)
    skeleton(out, False)
    text = (MOD / AUTO_TRIGGERS).read_bytes().decode()
    head, name, tail = text.partition('cwic_trade_auto_rules = {')
    if not name or tail.count('is_ai = no') != 1:
        raise ValueError('cwic_trade_auto_rules not found')
    (out / AUTO_TRIGGERS).parent.mkdir(parents=True)
    (out / AUTO_TRIGGERS).write_bytes((head + name + tail.replace('is_ai = no', '')).encode())
    mark = lambda what: f'log = "{MARK}auto;[?global.trr_day|.0];{what}"'
    room = lambda extra: ('set_temp_variable = { cwic_tai_on = 1 } set_temp_variable = { cwic_tai_p = 1 } cwic_trade_held = yes '
                          'set_variable = { cwic_tai_limit = cwic_trq_held_a } multiply_variable = { cwic_tai_limit = 1000 } '
                          f'add_to_variable = {{ cwic_tai_limit = {extra} }} set_temp_variable = {{ cwic_tai_on = 0 }} ')
    everything = room(AUTO_LIMIT).replace('cwic_tai_p = 1', 'cwic_tai_p = 0')
    raw = ' '.join(
        f'{tag} = {{ {everything if tag == "ITA" else ""} {mark(tag)} clear_array = cwic_tp_need clear_array = cwic_tp_restr '
        + ' '.join(f'add_to_array = {{ cwic_tp_need = {AUTO_NEED.get(k, 0)} }} add_to_array = {{ cwic_tp_restr = 0 }}' for k in range(7))
        + f' set_temp_variable = {{ cwic_tp_pass = 3 }} cwic_trade_purchase_buyer = yes {mark(tag)} }}' for tag in ('FRA', 'ITA'))
    stock = 'USA = { ' + ' '.join(f'set_variable = {{ cwic_tpu_{k} = 1000 }}' for k in ('oil', 'aluminium', 'steel')) + ' }'
    short = {c: v for c, v in CATEGORIES.items()}
    ready = ' '.join(f'set_temp_variable = {{ trr_{c} = {v}_monthly_balance }} set_variable = {{ {v}_monthly_balance = -40 }}'
                     for c, v in short.items())
    ready += ' ' + ' '.join(f'clr_country_flag = cg_import_cd_{c} clear_array = cg_{c}_tried_sellers'
                            for c in ('basic', 'durable', 'vehicles', 'electronics'))
    restore = ' '.join(f'set_variable = {{ {v}_monthly_balance = trr_{c} }}' for c, v in short.items())
    goods = (f'USA = {{ {ready} {room(AUTO_ROOM)} {mark("limited")} cwic_cg_auto_import = yes {mark("limited")} '
             f'clr_country_flag = cg_import_cd_basic clear_array = cg_basic_tried_sellers '
             f'set_variable = {{ cwic_tai_limit = 0 }} cwic_cg_auto_import = yes {mark("free")} {restore} }}')
    step = lambda way, n: (f'set_temp_variable = {{ cwic_tai_dir = {way} }} cwic_trade_auto_limit_step = yes '
                           f'log = "{MARK}step;{way};[?cwic_tai_limit|.1]" ') * n
    cycle = f'set_temp_variable = {{ cwic_tai_k = 4 }} cwic_trade_auto_cycle = yes log = "{MARK}pri;[?cwic_tai_pri^4|.0]" ' * 4
    totals = ' '.join(f'{tag} = {{ set_temp_variable = {{ cwic_tai_on = 1 }} set_temp_variable = {{ cwic_tai_p = 0 }} cwic_trade_held = yes '
                      f'set_temp_variable = {{ cwic_tai_on = 0 }} multiply_temp_variable = {{ cwic_trq_held_a = 1000 }} '
                      f'log = "{MARK}total;[?global.trr_day|.0];{tag};[?cwic_trq_held_a|.3];[?cwic_tai_limit|.1]" }}' for tag in AUTO_TAGS)
    events = {2: ' '.join(f'{t} = {{ set_variable = {{ currentMoney = 50 }} set_variable = {{ CWIC_fx_reserves = 50 }} }}'
                          for t in ('FRA', 'ITA', 'BEL', 'SWE'))
                 + ' ' + ' '.join(import_controls(t, AUTO_PRI.get(t, (2,) * 10)) for t in AUTO_TAGS),
              6: f'{import_controls("JAP")} JAP = {{ {step(1, 13)} {step(-1, 13)} {cycle} clear_array = cwic_tai_pri }}',
              13: f'{stock} {raw}', 14: goods,
              38: f'{import_controls("BEL", (0, 0, 0, 0, 2, 0, 0, 0, 0, 0))} SWE = {{ set_variable = {{ trade_automation = 1 }} }}'}
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in AUTO_DAYS)
    write_actions(out, f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;automation"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  if = {{ limit = {{ OR = {{ {days} }} }} {totals} }}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(DONE, f'log = "{MARK}done"')}
 }} }}
}}
''')


def build_arms(directory):
    out = Path(directory)
    skeleton(out, False)
    unit = arms_catalogue.catalogue()[0]
    model = next(i for i, m in enumerate(unit, 1) if m['type'] == ARMS_TYPE)
    give = lambda tag, n: f'{tag} = {{ set_technology = {{ {ARMS_TECH} = 1 popup = no }} add_equipment_to_stockpile = {{ type = {ARMS_TYPE} amount = {n} producer = {tag} }} cwic_arms_offers_refresh = yes }} '
    cash = ''.join(f'{t} = {{ set_variable = {{ currentMoney = 5 }} set_variable = {{ CWIC_fx_reserves = 5 }} }} '
                   for t in {b for b, *_ in ARMS_CONTRACTS} | {'MEX'} if t != 'GUA')
    sign = ''.join(f'{b} = {{ set_temp_variable = {{ cwic_trq_in_seller = {s}.id }} set_temp_variable = {{ cwic_arm_m = {model} }} '
                   f'set_temp_variable = {{ cwic_arm_q = {q} }} set_temp_variable = {{ cwic_arm_b = {n} }} cwic_arms_sign = yes '
                   f'log = "{MARK}sign;{b};{s};[?cwic_arm_res|.0];[?cwic_arm_q|.0]" }} ' for b, s, q, n in ARMS_CONTRACTS)
    cancel = lambda tag: (f'{tag} = {{ set_temp_variable = {{ trr_i = 0 }} while_loop_effect = {{ limit = {{ check_variable = {{ trr_i < cwic_trq_id^num }} }} '
                          f'if = {{ limit = {{ check_variable = {{ cwic_trq_mdl^trr_i = {model} }} }} set_temp_variable = {{ cwic_arm_id = cwic_trq_id^trr_i }} }} '
                          'add_to_temp_variable = { trr_i = 1 } } cwic_arms_cancel = yes }')
    stock = ' '.join(f'{t} = {{ log = "{MARK}stock;[?global.trr_day|.0];{t};[?num_equipment@{ARMS_TYPE}|.0]" }}' for t in ARMS_STOCK)
    events = {2: f'cwic_arms_init = yes {cash} GUA = {{ set_variable = {{ currentMoney = 0 }} }} '
                 + ''.join(give(t, n) for t, n in ARMS_SELLERS.items()) + sign,
              5: cancel('BOL'), 15: cancel('PAR'),
              14: 'MEX = { annex_country = { target = HON transfer_troops = yes } }',
              20: 'USA = { add_to_array = { cwic_embargoes = NIC.id } } NIC = { add_to_array = { cwic_embargoes = USA.id } }',
              46: 'SAU = { annex_country = { target = KUW transfer_troops = yes } }'}
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in ARMS_DAYS)
    write_actions(out, f"""on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;arms"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  if = {{ limit = {{ check_variable = {{ global.trr_day > 3 }} }} URG = {{ set_variable = {{ currentMoney = -5 }} }} }}
  if = {{ limit = {{ OR = {{ {days} }} }} {stock} }}
  {at(ARMS_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(ARMS_DONE, f'log = "{MARK}done"')}
 }} }}
}}
""")


def build_terms(directory):
    out = Path(directory)
    skeleton(out, False)
    model = next(i for i, m in enumerate(arms_catalogue.catalogue()[0], 1) if m['type'] == ARMS_TYPE)
    sign = ''.join(f'{b} = {{ set_temp_variable = {{ cwic_trq_in_seller = {s}.id }} set_temp_variable = {{ cwic_arm_m = {model} }} '
                   f'set_temp_variable = {{ cwic_arm_q = {q} }} set_temp_variable = {{ cwic_arm_b = {n} }} '
                   f'set_temp_variable = {{ cwic_arm_trm = {trm} }} set_temp_variable = {{ cwic_arm_gift = {gift} }} cwic_arms_sign = yes '
                   f'log = "{MARK}sign;{b};{s};[?cwic_arm_res|.0];[?cwic_arm_q|.0];[?cwic_arm_lim|.0]" }} '
                   for b, s, q, n, trm, gift in TERMS_CONTRACTS)
    stock = ' '.join(f'{t} = {{ log = "{MARK}stock;[?global.trr_day|.0];{t};[?num_equipment@{ARMS_TYPE}|.0]" }}' for t in TERMS_STOCK)
    debt = ('BRA = { for_each_loop = { array = debtTotalsArray index = trr_x if = { limit = { check_variable = { '
            f'debtOwnerDomesticStatusArray^trr_x = 13 }} }} log = "{MARK}debt;[?global.trr_day|.0];[?debtTotalsArray^trr_x|.5];[?debtPaymentArray^trr_x|.5]" }} }} }}')
    events = {2: f"""cwic_arms_init = yes USA = {{ set_technology = {{ {ARMS_TECH} = 1 popup = no }} add_equipment_to_stockpile = {{
  type = {ARMS_TYPE} amount = 200 producer = USA }} cwic_arms_offers_refresh = yes
  add_opinion_modifier = {{ target = BRA modifier = large_increase }} add_opinion_modifier = {{ target = CUB modifier = large_increase }} }}
  every_country = {{ limit = {{ OR = {{ tag = BRA tag = CUB tag = CHL }} }} set_variable = {{ CWIC_fx_reserves = 5 }} set_variable = {{ currentMoney = 0.05 }} }}
  CUB = {{ set_temp_variable = {{ trr_g = {TERMS_ROOM} }} for_each_loop = {{ array = debtTotalsArray index = trr_x if = {{ limit = {{
  check_variable = {{ debtOwnerArray^trr_x = USA.id }} check_variable = {{ debtOwnerDomesticStatusArray^trr_x > 10 }} }}
  add_to_temp_variable = {{ trr_g = debtTotalsArray^trr_x }} }} }} multiply_temp_variable = {{ trr_g = 50 }} set_variable = {{ grossdomesticproduct = trr_g }} }}
  {sign}""",
              5: 'BOL = { set_politics = { ruling_party = communism elections_allowed = no } }',
              15: 'NIC = { set_temp_variable = { trr_i = 0 } while_loop_effect = { limit = { check_variable = { trr_i < cwic_trq_id^num } } '
                  f'if = {{ limit = {{ check_variable = {{ cwic_trq_mdl^trr_i = {model} }} }} set_temp_variable = {{ cwic_arm_id = cwic_trq_id^trr_i }} }} '
                  'add_to_temp_variable = { trr_i = 1 } } cwic_arms_cancel = yes }'}
    opinion = f'PAR = {{ if = {{ limit = {{ has_opinion_modifier = cwic_military_aid }} log = "{MARK}liked;[?global.trr_day|.0]" }} }}'
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in ARMS_DAYS)
    write_actions(out, f"""on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;terms"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  if = {{ limit = {{ check_variable = {{ global.trr_day > 3 }} }} BRA = {{ set_variable = {{ currentMoney = 0.0015 }} }} }}
  if = {{ limit = {{ OR = {{ {days} }} }} {stock} {debt} {opinion} }}
  {at(ARMS_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(ARMS_DONE, f'log = "{MARK}done"')}
 }} }}
}}
""")


def build_licences(directory):
    out = Path(directory)
    skeleton(out, False)
    old = next(i for i, m in enumerate(arms_catalogue.catalogue()[0], 1) if m['type'] == ARMS_TYPE)
    sign = ''.join(f'{b} = {{ set_temp_variable = {{ cwic_trq_in_seller = {s}.id }} set_temp_variable = {{ cwic_arm_m = {old + step} }} '
                   f'set_temp_variable = {{ cwic_arm_q = {q} }} set_temp_variable = {{ cwic_arm_b = {n} }} set_temp_variable = {{ cwic_arm_trm = {trm} }} '
                   f'{"cwic_arms_licence_sign" if step else "cwic_arms_sign"} = yes log = "{MARK}sign;{b};{s};[?cwic_arm_res|.0]" }} '
                   for b, s, step, q, n, trm, _ in LICENCE_DEALS)
    buyer, seller, kind = LICENCE_BARE
    bare = next(i for i, m in enumerate(arms_catalogue.catalogue()[0], 1) if m['type'] == kind)
    sign += (f'{seller} = {{ cwic_arms_offers_refresh = yes add_opinion_modifier = {{ target = {buyer} modifier = large_increase }} }} {buyer} = {{ '
             f'set_variable = {{ currentMoney = 5 }} set_variable = {{ CWIC_fx_reserves = 5 }} set_temp_variable = {{ cwic_trq_in_seller = {seller}.id }} '
             f'set_temp_variable = {{ cwic_arm_m = {bare} }} cwic_arms_licence_sign = yes log = "{MARK}bare;[?cwic_arm_res|.0]" }} ')
    make = lambda tag, techs, n: (f'{tag} = {{ set_technology = {{ {" ".join(f"{t} = 1" for t in techs)} popup = no }} add_equipment_to_stockpile = {{ '
                                  f'type = {ARMS_TYPE} amount = {n} producer = {tag} }} cwic_arms_offers_refresh = yes ')
    cash = ''.join(f'{t} = {{ set_variable = {{ currentMoney = 5 }} set_variable = {{ CWIC_fx_reserves = 5 }} }} '
                   for t in sorted({d[0] for d in LICENCE_DEALS} - {'HON'}))
    licence = f'equipment = {{ type = {ARMS_TYPE[:-1]}2 }}'
    held = ' '.join(f'{t} = {{ if = {{ limit = {{ has_license = {{ from = USA {licence} }} }} log = "{MARK}held;[?global.trr_day|.0];{t};1" }} '
                    f'else = {{ log = "{MARK}held;[?global.trr_day|.0];{t};0" }} }}' for t in LICENCE_HELD)
    held += (f' {seller} = {{ if = {{ limit = {{ is_in_array = {{ cwic_arm_nod = {bare} }} }} log = "{MARK}nod;[?global.trr_day|.0]" }} }} '
             f'{buyer} = {{ set_temp_variable = {{ cwic_arm_m = {bare} }} if = {{ limit = {{ cwic_arms_has_licence = yes }} log = "{MARK}nogrant" }} }}')
    stock = ' '.join(f'{t} = {{ log = "{MARK}stock;[?global.trr_day|.0];{t};[?num_equipment@{ARMS_TYPE}|.0]" }}' for t in sorted({t for _, t in LICENCE_STOCK}))
    events = {2: f"""cwic_arms_init = yes {make('CAN', [ARMS_TECH], 20)} }} {make('USA', [ARMS_TECH, LICENCE_TECH], 100)}
  {' '.join(f'add_opinion_modifier = {{ target = {t} modifier = large_increase }}' for t in LICENCE_LIKED)}
  log = "{MARK}offer;[?cwic_arm_off^{old}|.0]" }} {cash} HON = {{ set_variable = {{ currentMoney = 0 }} }} {sign}""",
              5: f'NIC = {{ set_politics = {{ ruling_party = communism elections_allowed = no }} }} PAR = {{ set_temp_variable = {{ trr_i = 0 }} '
                 f'while_loop_effect = {{ limit = {{ check_variable = {{ trr_i < cwic_trq_id^num }} }} if = {{ limit = {{ check_variable = {{ '
                 f'cwic_trq_mdl^trr_i = {arms_catalogue.LICENCE + old + 1} }} }} set_temp_variable = {{ cwic_arm_id = cwic_trq_id^trr_i }} }} '
                 'add_to_temp_variable = { trr_i = 1 } } cwic_arms_cancel = yes }'}
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in ARMS_DAYS)
    write_actions(out, f"""on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;licences"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  if = {{ limit = {{ OR = {{ {days} }} }} {stock} {held} }}
  {at(ARMS_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(ARMS_DONE, f'log = "{MARK}done"')}
 }} }}
}}
""")


def build_joint(directory):
    out = Path(directory)
    skeleton(out, False)
    model = next(i for i, m in enumerate(arms_catalogue.catalogue()[0], 1) if m['type'] == JOINT_TYPE)
    ask = lambda tag, trm: (f'{tag} = {{ set_temp_variable = {{ cwic_trq_in_seller = USA.id }} set_temp_variable = {{ cwic_arm_m = {model} }} '
                            f'set_temp_variable = {{ cwic_arm_trm = {trm} }} set_temp_variable = {{ cwic_arm_jnt = 1 }} cwic_arms_licence_sign = yes '
                            f'log = "{MARK}sign;{tag};[?cwic_arm_res|.0]" }} ')
    cash = ''.join(f'{t} = {{ set_variable = {{ currentMoney = 5 }} set_variable = {{ CWIC_fx_reserves = 5 }} }} ' for t in JOINT_DEALS)
    like = ' '.join(f'add_opinion_modifier = {{ target = {t} modifier = large_increase }}' for t in JOINT_DEALS)
    give = ''.join(f'{t} = {{ add_equipment_to_stockpile = {{ type = {JOINT_TYPE} amount = {n} producer = {p} }} }} ' for t, (n, p) in JOINT_GIVEN.items())
    cancel = ('GUA = { set_temp_variable = { trr_i = 0 } while_loop_effect = { limit = { check_variable = { trr_i < cwic_trq_id^num } } '
              'if = { limit = { check_variable = { cwic_trq_trm^trr_i = 3 } } set_temp_variable = { cwic_arm_id = cwic_trq_id^trr_i } } '
              'add_to_temp_variable = { trr_i = 1 } } cwic_arms_cancel = yes }')
    events = {2: f'cwic_arms_init = yes USA = {{ set_technology = {{ {JOINT_TECH} = 1 popup = no }} cwic_arms_offers_refresh = yes {like} }} {cash}'
                 + ''.join(ask(t, trm) for t, trm in JOINT_DEALS.items()) + ask('BRA', 0),
              20: give + 'NIC = { set_politics = { ruling_party = communism elections_allowed = no } }', 50: cancel}
    state = ' '.join(f'{t} = {{ log = "{MARK}stock;[?global.trr_day|.0];{t};[?num_equipment@{JOINT_TYPE}|.0]" }}' for t in ('USA', *JOINT_GIVEN))
    state += ' ' + ' '.join(f'{t} = {{ if = {{ limit = {{ has_dynamic_modifier = {{ modifier = cwic_joint_production }} }} log = "{MARK}bonus;[?global.trr_day|.0];{t}" }} }}'
                            for t in JOINT_DEALS)
    state += ' ' + ' '.join(f'{t} = {{ for_each_loop = {{ array = debtTotalsArray index = trr_x if = {{ limit = {{ check_variable = {{ '
                            f'debtOwnerDomesticStatusArray^trr_x = 13 }} }} log = "{MARK}debt;[?global.trr_day|.0];{t};[?debtTotalsArray^trr_x|.5]" }} }} }}'
                            for t in JOINT_LOANS)
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in JOINT_DAYS)
    write_actions(out, f"""on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;joint"')}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  if = {{ limit = {{ check_variable = {{ global.trr_day > 14 }} }} PAR = {{ set_variable = {{ currentMoney = -5 }} }} }}
  if = {{ limit = {{ OR = {{ {days} }} }} {state} }}
  {at(ARMS_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(JOINT_DONE, f'log = "{MARK}done"')}
 }} }}
}}
""")


def build_industry(directory):
    out = Path(directory)
    skeleton(out, False)
    sign = ''.join(f'{b} = {{ set_temp_variable = {{ cwic_trq_in_seller = {s}.id }} set_temp_variable = {{ cwic_arm_q = {q} }} '
                   f'set_temp_variable = {{ cwic_arm_b = {n} }} set_temp_variable = {{ cwic_arm_trm = {trm} }} cwic_ind_mach_sign = yes '
                   f'log = "{MARK}sign;{b};[?cwic_arm_res|.0];[?cwic_arm_q|.0]" }} ' for b, s, q, n, trm, *_ in MACHINERY_DEALS)
    sign += ''.join(f'{b} = {{ set_temp_variable = {{ cwic_trq_in_seller = {s}.id }} set_temp_variable = {{ cwic_arm_trm = {trm} }} '
                    f'set_temp_variable = {{ cwic_arm_gift = {gift} }} cwic_ind_tech_sign = yes log = "{MARK}tech;{b};[?cwic_arm_res|.0];[?cwic_arm_u|.5]" }} '
                    for b, s, trm, gift, _ in TECH_DEALS)
    buyers = [t for t in dict.fromkeys(d[0] for d in MACHINERY_DEALS + TECH_DEALS) if t != 'USA']
    cash = ''.join(f'{t} = {{ set_variable = {{ currentMoney = 5 }} set_variable = {{ CWIC_fx_reserves = 5 }} }} ' for t in buyers if t != 'URG')
    like = ' '.join(f'add_opinion_modifier = {{ target = {t} modifier = large_increase }}' for t in ('CUB', 'GUA', 'FIN'))
    cancel = ('PAR = { set_temp_variable = { trr_i = 0 } while_loop_effect = { limit = { check_variable = { trr_i < cwic_trq_id^num } } '
              'if = { limit = { check_variable = { cwic_trq_mdl^trr_i = -1 } } set_temp_variable = { cwic_arm_id = cwic_trq_id^trr_i } } '
              'add_to_temp_variable = { trr_i = 1 } } cwic_arms_cancel = yes }')
    red = 'set_politics = { ruling_party = communism elections_allowed = no }'
    grow = ('cwic_growth_inputs = yes set_temp_variable = { trr_t = cwic_gr_tec } capital_scope = { cwic_state_grow = yes '
            'set_temp_variable = { trr_e = HDI_EDU } set_temp_variable = { trr_r = cwic_st_r } } ')
    catch = ''.join(f'{t} = {{ set_temp_variable = {{ cwic_gr_hold = 0 }} set_temp_variable = {{ cwic_econ_steps = 2 }} '
                    f'set_variable = {{ cwic_tec_seen = cwic_tec_m }} subtract_from_variable = {{ cwic_tec_seen = 1 }} ' + ''.join(
                        f'{grow} log = "{MARK}catch;{t};{share};[?trr_t|.5];[?cwic_st_g|.5];[?trr_e|.5];[?trr_r|.5];[?cwic_gr_inv|.5];[?cwic_gr_ord|.5];'
                        '[?grossdomesticproductcapita|.5];[?global.cwic_ref_gdp_pc|.5];[?economic_x_axis|.3]" ' for share in ('0.5', '0')) + '} '
                    for t in ('GUA', 'FIN'))
    events = {2: f'cwic_arms_init = yes USA = {{ {like} }} {cash} URG = {{ set_variable = {{ currentMoney = 0 }} }} CHL = {{ add_opinion_modifier = '
                 f'{{ target = USA modifier = large_increase }} }} {sign}',
              20: f'NIC = {{ {red} }} BOL = {{ {red} }}', 50: cancel, 135: catch}
    state = ' '.join(f'{t} = {{ log = "{MARK}in;[?global.trr_day|.0];{t};[?cwic_mach_in|.0];[?cwic_mach_gain|.5];'
                     f'[?num_of_civilian_factories_available_for_projects|.0];[?modifier@production_speed_infrastructure_factor|.5]" }}' for t in INDUSTRY_IN)
    state += ' ' + ' '.join(f'{t} = {{ log = "{MARK}months;[?global.trr_day|.0];{t};[?cwic_tec_m|.0]" }}' for t in TECH_MONTHS)
    state += (' set_temp_variable = { trr_x = 0 } set_temp_variable = { trr_y = 0 } every_country = { add_to_temp_variable = { trr_x = cwic_mach_in } '
              f'add_to_temp_variable = {{ trr_y = cwic_mach_out }} }} log = "{MARK}sum;[?global.trr_day|.0];[?trr_x|.0];[?trr_y|.0];[?cwic_mach_loss|.5]" '
              f'HON = {{ if = {{ limit = {{ has_opinion_modifier = cwic_technical_aid }} log = "{MARK}liked;[?global.trr_day|.0]" }} }}')
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in JOINT_DAYS)
    write_actions(out, f"""on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;industry"')}
  if = {{ limit = {{ OR = {{ {days} }} }} {state} }}
  {' '.join(at(day, body) for day, body in sorted(events.items()))}
  {at(ARMS_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(JOINT_DONE, f'log = "{MARK}done"')}
 }} }}
}}
""")


def check_industry(paths):
    import math
    logs = [lines(p) for p in paths]
    field = lambda rows, kind: [l.partition(kind + ';')[2].strip().split(';') for l in rows if kind + ';' in l]
    failures = [] if any(f'{MARK}mode;industry' in l for l in logs[0]) else ['fresh log is not the industry fixture']
    signed = [(b, int(res), int(q) if res == '0' else 0) for b, res, q in field(logs[0], MARK + 'sign')]
    if signed != [(d[0], d[5], d[6]) for d in MACHINERY_DEALS]:
        failures.append(f'machinery signed {signed}')
    tech = field(logs[0], MARK + 'tech')
    if [(b, int(res)) for b, res, _ in tech] != [(d[0], d[4]) for d in TECH_DEALS]:
        failures.append(f'technical help signed {tech}')
    for name, rows in zip(('fresh', 'reload'), logs):
        late = [d for d in JOINT_DAYS[1:] if name == 'fresh' or d > ARMS_CHECKPOINT]
        came = {(int(d), t): (int(n), float(gain), int(free), float(speed)) for d, t, n, gain, free, speed in field(rows, MARK + 'in')}
        for t, want in INDUSTRY_IN.items():
            for d, n in zip(JOINT_DAYS[1:], want):
                if d in late and came[d, t][0] != n:
                    failures.append(f'{name}: {t} took {came[d, t][0]} lots on day {d}, expected {n}')
                if d in late and abs(came[d, t][1] - min(1, n / max(1, came[d, t][2]))) > .1:
                    failures.append(f'{name}: {t} builds {came[d, t]} faster on day {d}')
        for d, got, sent, loss in field(rows, MARK + 'sum'):
            if got != sent or (int(got) > 0) != (float(loss) < 0) and int(d) > 3:
                failures.append(f'{name}: day {d} {got} lots arrived, {sent} left, the USA loses {loss}')
        months = {(int(d), t): int(n) for d, t, n in field(rows, MARK + 'months')}
        failures += [f'{name}: {t} had {months.get((135, t))} months of help, expected {n}' for t, n in TECH_MONTHS.items() if months.get((135, t)) != n]
        if [int(d) for d, in field(rows, MARK + 'liked')] != late:
            failures.append(f'{name}: goodwill for technical help on {field(rows, MARK + "liked")}')
        if {r[2] for r in field(rows, 'CWIC_M1;ART')} - {'USA', 'SOV'} or not field(rows, 'CWIC_M1;ART'):
            failures.append(f'{name}: technical aid paid by {field(rows, "CWIC_M1;ART")}')
        catch = field(rows, MARK + 'catch')
        for tag, share, *values in catch:
            tec, got, edu, roads, invest, order, pc, ref, axis = map(float, values)
            school = min(1.2, edu / .3)
            use = school + (max(.25, school * 1.5) - school) * float(share)
            gap = 1.7 * min(4, math.log(ref / pc)) * (.5 if axis < 7 else 1) if pc < ref else 0
            want = min(8, (gap * use + .65 * school) * invest * order * roads)
            if abs(tec - float(share)) > .001 or abs(got - want) > .01:
                failures.append(f'{name}: {tag} grows {got:.3f}% a year with help {tec}, expected {want:.3f}% with {share}')
        if len(catch) != 4:
            failures.append(f'{name}: growth logged {catch}')
        print(name, 'catch-up', catch, 'machinery', {t: came[13 if name == 'fresh' else 45, t] for t in INDUSTRY_IN})
    lent = [Decimal(r[4]) for r in field(logs[0], 'CWIC_M1;ARL') if r[2] == 'CUB']
    if len(lent) < 5 or lent[:5] != [Decimal('.04')] * 5:
        failures.append(f'Cuba borrowed {lent}')
    return check_contracts('industry', paths, failures)


# (recipient, donor, type, units, sale, whether the donor had none, some or all)
GIFTS = (('GUA', 'USA', 'infantry_equipment_0', 500, 0, 'all'), ('GUA', 'USA', 'artillery_equipment_1', 90000, 0, 'some'),
         ('GUA', 'USA', 'medium_tank_chassis_5', 100, 0, 'none'), ('GUA', 'USA', 'medium_tank_chassis_5', 100, 1, 'none'),
         ('USA', 'USA', 'infantry_equipment_0', 500, 0, ''), ('KPA', 'USA', 'infantry_equipment_0', 500, 0, ''))


# (recipient, effect, most as a share of GDP, bounds): a grant is capped, a loan is not, printed money follows GDP.
GRANTS = (('GRE', 'set_temp_variable = { money_change_temp = 50 } cwic_change_money = yes', .1, (1, 50)),
          ('NEP', 'set_temp_variable = { money_change_temp = 50 } cwic_change_money = yes', .1, (1, 50)),
          ('NEP', 'set_temp_variable = { money_change_temp = .5 } cwic_change_money = yes', 0, (.5, .5)),
          ('NEP', 'set_temp_variable = { money_change_temp = 50 } set_temp_variable = { cwic_money_full = 1 } cwic_change_money = yes', 0, (50, 50)),
          ('NEP', 'set_temp_variable = { money_change_temp = 50 } cwic_change_money = yes', .1, (1, 50)),
          ('NEP', 'cwic_money_print_large = yes', .02, (.05, 15)), ('USA', 'cwic_money_print_large = yes', .02, (.05, 15)),
          ('CAM', 'complete_national_focus = CAM_Align_with_French_Socialists', 0, (.1, .1)),
          ('CAM', 'complete_national_focus = CAM_Anti_French_Rhetoric', 0, (.1, .1)),
          ('CAM', 'complete_national_focus = CAM_Launch_International_Pressure_Campaign', 0, (.1, .1)),
          ('SWE', 'complete_national_focus = SWE_Embrace_the_Atoms_for_Peace_Initiative', 0, (.1, .1)))


# (payer, recipient, focus, amount in the script): the payer loses exactly what the recipient may receive.
PAIRS = (('SAU', 'JOR', 'SAU_military_aid_to_jordan', 4), ('SAU', 'SYR', 'SAU_military_aid_to_syria', 4),
         ('WGR', 'ISR', 'WGR_Franke_53_Agree_on_Reparation_Payments_to_Jewish_Refugees', 10))


def build_gifts(directory):
    out = Path(directory)
    skeleton(out, False)
    body = 'KPA = { declare_war_on = { target = USA type = annex_everything } } '
    for i, (to, donor, kind, units, sale, _) in enumerate(GIFTS):
        tank = kind.endswith('chassis_5')
        stock = f'{donor} = {{ set_temp_variable = {{ trr_s = num_equipment@{kind} }} set_temp_variable = {{ trr_c = currentMoney }} }} '
        body += (stock.replace('trr_s', 'trr_a').replace('trr_c', 'trr_b') + f'{to} = {{ set_temp_variable = {{ cwic_gft_q = {units} }} cwic_gft_{kind} = yes '
                 f'cwic_{"sale" if sale else "gift"}_from_{donor} = yes }} ' + stock +
                 'subtract_from_temp_variable = { trr_a = trr_s } subtract_from_temp_variable = { trr_b = trr_c } '
                 f'log = "{MARK}gift;{i};[?trr_a|.0];[?trr_b|.5]" ')
    for payer, to, focus, _ in PAIRS:
        body += (f'{payer} = {{ set_temp_variable = {{ trr_a = currentMoney }} }} {to} = {{ set_temp_variable = {{ trr_b = currentMoney }} }} '
                 f'{payer} = {{ complete_national_focus = {focus} }} '
                 f'{payer} = {{ subtract_from_temp_variable = {{ trr_a = currentMoney }} }} '
                 f'{to} = {{ subtract_from_temp_variable = {{ trr_b = currentMoney }} multiply_temp_variable = {{ trr_b = -1 }} '
                 f'log = "{MARK}pair;{payer};{to};[?trr_a|.5];[?trr_b|.5]" }} ')
    body += ('USA = { complete_national_focus = USA_50s_Back_Papa_Doc } CZE = { complete_national_focus = CZE_Soviet_T55_Tanks } '
             + ''.join(f'{t} = {{ set_temp_variable = {{ trr_b = currentMoney }} {act} set_temp_variable = {{ trr_a = currentMoney }} '
                       f'subtract_from_temp_variable = {{ trr_a = trr_b }} log = "{MARK}grant;{i};[?grossdomesticproduct|.5];[?trr_a|.5]" }} '
                       for i, (t, act, _, _) in enumerate(GRANTS)) +
             f'ALB = {{ cwic_scripted_help_SOV = yes log = "{MARK}help;[?cwic_tec_scr|.0];[?SOV.cwic_tec_n|.0]" }} ')
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in JOINT_DAYS)
    write_actions(out, f"""on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled log = "{MARK}mode;gifts"')}
  if = {{ limit = {{ OR = {{ {days} }} }} ALB = {{ log = "{MARK}months;[?global.trr_day|.0];[?cwic_tec_m|.0];[?SOV.cwic_tec_n|.0]" }} }}
  {at(2, body)}
  {at(ARMS_CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  {at(JOINT_DONE, f'log = "{MARK}done"')}
 }} }}
}}
""")


def check_gifts(paths):
    logs = [lines(p) for p in paths]
    field = lambda rows, kind: [l.partition(kind + ';')[2].strip().split(';') for l in rows if kind + ';' in l]
    failures = [] if any(f'{MARK}mode;gifts' in l for l in logs[0]) else ['fresh log is not the gift fixture']
    index = arms_gifts.models()
    price = {i: m['price'] for i, m in enumerate(arms_catalogue.catalogue()[0], 1)}
    rows = [(a, b, int(m), int(q), int(n), float(d), int(sold)) for _, _, a, b, m, q, n, d, sold in field(logs[0], 'CWIC_M1;ARG')]
    for i, taken, paid in field(logs[0], MARK + 'gift'):
        to, donor, kind, units, sale, had = GIFTS[int(i)]
        taken, paid = int(taken), float(paid)
        bill = 0 if sale or not had else (units - taken) * price[index[kind]] / 1000
        if {'': taken == 0, 'all': taken == units, 'some': 0 < taken < units, 'none': taken == 0}[had] is False or abs(paid - bill) > .003:
            failures.append(f'{units} {kind} from {donor} to {to}: {taken} taken, {paid} paid, expected {had or "nothing"} and {bill:.5f}')
        if bool(had) != any(r[:4] == (donor, to, index[kind], units) for r in rows):
            failures.append(f'{units} {kind} from {donor} to {to}: {"not " if had else ""}recorded')
    if len(field(logs[0], MARK + 'gift')) != len(GIFTS):
        failures.append('not every gift ran')
    for donor, to, kind, units in (('USA', 'HAI', 'infantry_equipment_1', 10000), ('SOV', 'CZE', 'medium_tank_chassis_3', 50)):
        if not any(r[:4] == (donor, to, index[kind], units) for r in rows):
            failures.append(f'the focus gift of {units} {kind} from {donor} to {to} was not charged')
    grants = field(logs[0], MARK + 'grant')
    for i, gdp, got in grants:
        to, act, share, (low, high) = GRANTS[int(i)]
        if abs(float(got) - min(max(float(gdp) * share, low), high)) > .002:
            failures.append(f'{to} got {got} at a GDP of {gdp}: {act}')
    pairs = {tuple(v[:2]): tuple(map(float, v[2:])) for v in field(logs[0], MARK + 'pair')}
    for payer, to, _, most in PAIRS:
        paid, got = pairs.get((payer, to), (0, 0))
        if not 0 < got <= most or abs(paid - got) > .002:
            failures.append(f'{payer} paid {paid} and {to} got {got}')
    if len(grants) != len(GRANTS):
        failures.append(f'{len(grants)} of {len(GRANTS)} grants ran')
    if field(logs[0], MARK + 'help') != [['1', '0']]:
        failures.append(f'Soviet advisors for ALB: {field(logs[0], MARK + "help")}')
    for name, text in zip(('fresh', 'reload'), logs):
        months = {int(d): int(n) for d, n, _ in field(text, MARK + 'months')}
        if months.get(135) != 5:
            failures.append(f'{name}: ALB had {months} months of help')
    print('gifts', field(logs[0], MARK + 'gift'), 'grants', grants, 'pairs', pairs, 'all recorded', len(rows), rows[:12])
    return check_contracts('gifts', paths, failures)


def check_joint(paths):
    logs = [lines(p) for p in paths]
    field = lambda rows, kind: [l.partition(kind + ';')[2].strip().split(';') for l in rows if kind + ';' in l]
    failures = [] if any(f'{MARK}mode;joint' in l for l in logs[0]) else ['fresh log is not the joint production fixture']
    signed = field(logs[0], MARK + 'sign')
    if signed != [[t, '0'] for t in JOINT_DEALS] + [['BRA', '4']]:
        failures.append(f'signed {signed}')
    model = next(m for m in arms_catalogue.catalogue()[0] if m['type'] == JOINT_TYPE)
    price = Decimal(str(model['price']))
    fee, units = price * arms_catalogue.LICENCE_UNITS[model['group']] / 2, arms_catalogue.LICENCE_UNITS[model['group']] * 6 // 10
    asked = {t: [(Decimal(r[6]), Decimal(r[7]), r[13]) for r in field(logs[0], 'CWIC_TR1;REQ') if r[2] == t and r[5] == '11'
                 and Decimal(r[7]) in (fee, price)][:2] for t in JOINT_DEALS}
    for t, trm in JOINT_DEALS.items():
        want = [(Decimal(1), fee, str(trm))] + [(Decimal(units // 20), price, '3')] * (t != 'NIC')
        if asked[t] != want and t != 'NIC' or asked[t][:1] != want[:1]:
            failures.append(f'{t} signed {asked[t]}, expected {want}')
    for name, rows in zip(('fresh', 'reload'), logs):
        late = [d for d in JOINT_DAYS if name == 'fresh' or d > ARMS_CHECKPOINT]
        moved = {t: [int(r[4]) for r in field(rows, 'CWIC_M1;ARJ') if r[2] == t][:len(n)] for t, n in JOINT_UNITS.items()}
        if moved != JOINT_UNITS:
            failures.append(f'{name}: units sent {moved}')
        stock = {(int(d), t): int(n) for d, t, n in field(rows, MARK + 'stock')}
        sent = sum(sum(n if name == 'fresh' else n[1:]) for n in JOINT_UNITS.values())
        if any(stock[135, t] for t in JOINT_GIVEN) or stock[135, 'USA'] - stock[late[0], 'USA'] != sent:
            failures.append(f'{name}: stockpiles {stock}')
        bonus = collections.defaultdict(list)
        for d, t in field(rows, MARK + 'bonus'):
            bonus[t].append(int(d))
        if bonus != {t: [d for d in n if d in late] for t, n in JOINT_BONUS.items()}:
            failures.append(f'{name}: bonus on {dict(bonus)}')
        loans = {r[2]: Decimal(r[4]) for r in field(rows, 'CWIC_M1;ARE')}
        if loans != {t: n * price / 1000 for t, n in JOINT_LOANS.items()}:
            failures.append(f'{name}: loans {loans}')
        debt = {(int(d), t): Decimal(n) for d, t, n in field(rows, MARK + 'debt')}
        if (135, 'PAR') not in debt or (75, 'GUA') not in debt or (45, 'GUA') in debt or (105, 'PAR') in debt:
            failures.append(f'{name}: debts {debt}')
    return check_contracts('joint', paths, failures)


def check_licences(paths):
    logs = [lines(p) for p in paths]
    field = lambda rows, kind: [l.partition(kind + ';')[2].strip().split(';') for l in rows if kind + ';' in l]
    failures = [] if any(f'{MARK}mode;licences' in l for l in logs[0]) else ['fresh log is not the licences fixture']
    models = arms_catalogue.catalogue()[0]
    old = next(i for i, m in enumerate(models) if m['type'] == ARMS_TYPE)
    signed = [int(r[2]) for r in field(logs[0], MARK + 'sign')]
    if signed != [d[-1] for d in LICENCE_DEALS]:
        failures.append(f'signed {signed}, expected {[d[-1] for d in LICENCE_DEALS]}')
    if field(logs[0], MARK + 'offer') != [['100']]:
        failures.append(f"the USA offers {field(logs[0], MARK + 'offer')} of 100 surplus units")
    if field(logs[0], MARK + 'bare') != [['0']]:
        failures.append(f"the licence without a design was signed as {field(logs[0], MARK + 'bare')}")
    price = Decimal(str(models[old]['price']))
    fee = Decimal(str(models[old + 1]['price'])) * arms_catalogue.LICENCE_UNITS[models[old + 1]['group']]
    want = [price * (Decimal('.55') if s == 'USA' else 1) if not step else fee for b, s, step, *_, res in LICENCE_DEALS if res == 0]
    buyers = [d[0] for d in LICENCE_DEALS if d[-1] == 0]
    asked = [(r[2], Decimal(r[7])) for r in field(logs[0], 'CWIC_TR1;REQ') if r[5] == '11' and r[2] in buyers][:len(want)]
    if asked != list(zip(buyers, want)):
        failures.append(f'prices {asked}, expected {list(zip(buyers, want))}')
    lent = [Decimal(r[4]) for r in field(logs[0], 'CWIC_M1;ARL') if r[2] == 'CUB']
    if lent[:1] != [fee * Decimal('.8') / 1000]:
        failures.append(f'Cuba borrowed {lent}')
    for name, rows in zip(('fresh', 'reload'), logs):
        late = [d for d in ARMS_DAYS if name == 'fresh' or d > ARMS_CHECKPOINT]
        stock = {(int(d), t): int(n) for d, t, n in field(rows, MARK + 'stock')}
        held = {(int(d), t): int(n) for d, t, n in field(rows, MARK + 'held')}
        failures += [f'{name}: {t} has {stock.get((d, t))} on day {d}, expected {n}' for (d, t), n in LICENCE_STOCK.items() if d in late and stock.get((d, t)) != n]
        failures += [f'{name}: licence of {t} on day {d} is {held.get((d, t))}' for t, n in LICENCE_HELD.items() for d in late
                     if held.get((d, t)) != (n if d > 3 else 0)]
        if any(f'{MARK}nogrant' in r for r in rows) or [int(r[0]) for r in field(rows, MARK + 'nod')] != [d for d in late if d > 3]:
            failures.append(f'{name}: a missing design was licensed or not remembered')
    return check_contracts('licences', paths, failures)


def loan_schedule(rows, tag):
    """{day: (owed, instalment)} on ARMS_DAYS from the arms loans the log shows: one instalment at each close between deliveries."""
    drawn = collections.defaultdict(list)
    for row in rows:
        if 'CWIC_M1;ARL;' in row:
            year, month, buyer, _, amount = row.partition('CWIC_M1;ARL;')[2].strip().split(';')
            month = ts.ft.MONTHS.index(month) + 1 if month in ts.ft.MONTHS else int(month)
            drawn[int(year) * 12 + month] += [Decimal(amount)] if buyer == tag else []
    owed, instalment, result = Decimal(0), Decimal(0), {}
    for month, day in zip(sorted(drawn), (13, 45, None, 105)):
        owed -= instalment
        owed += sum(drawn[month])
        instalment += sum(max(ts.trunc(d / 60), ts.TICK) for d in drawn[month] if d)
        if day:
            result[day] = owed, instalment
    return result


def check_terms(paths):
    logs = [lines(p) for p in paths]
    field = lambda rows, kind: [l.partition(MARK + kind + ';')[2].strip().split(';') for l in rows if MARK + kind + ';' in l]
    failures = [] if any(f'{MARK}mode;terms' in l for l in logs[0]) else ['fresh log is not the terms fixture']
    price = Decimal(str(next(m['price'] for m in arms_catalogue.catalogue()[0] if m['type'] == ARMS_TYPE)))
    signed = {(b, s): (res, q) for b, s, res, q, _ in field(logs[0], 'sign')}
    cuba = int(Decimal(TERMS_ROOM) * 1000 / (price * Decimal('.8')))
    want = [TERMS_SIGNED.get((b, s), ('0', str(cuba if b == 'CUB' else q))) for b, s, q, *_ in TERMS_CONTRACTS]
    if list(signed.values()) != want:
        failures.append(f'signed {signed}, expected {want}')
    want = TERMS_WANT | {(13, 'CUB'): cuba, (105, 'CUB'): cuba, (105, 'USA'): 200 - 10 - 6 - 2 - cuba}
    before = logs[0][:next((i for i, l in enumerate(logs[0]) if f'{MARK}checkpoint' in l), len(logs[0]))]
    for name, rows in zip(('fresh', 'reload'), logs):
        stock = {(int(d), t): int(n) for d, t, n in field(rows, 'stock')}
        owed = {int(d): (Decimal(a), Decimal(b)) for d, a, b in field(rows, 'debt')}
        late = [d for d in ARMS_DAYS if name == 'fresh' or d > ARMS_CHECKPOINT]
        failures += [f'{name}: {t} has {stock.get((d, t))} on day {d}, expected {n}' for (d, t), n in want.items() if d in late and stock.get((d, t)) != n]
        debt = loan_schedule(logs[0] if name == 'fresh' else before + rows, 'BRA')
        failures += [f'{name}: Brazil owes {owed.get(d)} on day {d}, expected {v}' for d, v in debt.items() if d in late and owed.get(d) != v]
        if [int(d) for d, in field(rows, 'liked')] != [d for d in late if d > 3]:
            failures.append(f'{name}: goodwill for aid seen on {field(rows, "liked")}')
    return check_contracts('terms', paths, failures)


def check_arms(paths):
    fresh, reload = (lines(p) for p in paths)
    failures = [] if any(f'{MARK}mode;arms' in l for l in fresh) else ['fresh log is not the arms fixture']
    signed = [l.partition(MARK + 'sign;')[2].strip().split(';') for l in fresh if MARK + 'sign;' in l]
    want = [[b, s, *ARMS_SIGNED.get((b, s), ('0', str(q)))] for b, s, q, _ in ARMS_CONTRACTS]
    if signed != want:
        failures.append(f'signed {signed}, expected {want}')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        stock = {tuple(r[:2]): int(r[2]) for r in (l.partition(MARK + 'stock;')[2].strip().split(';') for l in rows if MARK + 'stock;' in l)}
        for (day, tag), units in ARMS_STOCK_WANT.items():
            if name == 'reload' and day < ARMS_CHECKPOINT:
                continue
            if stock.get((str(day), tag)) != units:
                failures.append(f'{name}: {tag} has {stock.get((str(day), tag))} on day {day}, expected {units}')
    return check_contracts('arms', paths, failures)


def check_contracts(mode, paths, failures):
    import tempfile
    fresh = lines(paths[0])
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), len(fresh))
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / 'prefix.log'
        prefix.write_text(''.join(fresh[:cut]))
        for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
            try:
                summary, errors = ts.check(logs, ledger=[])
                failures += [f'{name}: {e}' for e in errors]
                print(name, {k: str(v) for k, v in summary.items() if k.startswith(('arms', 'aid', 'closed'))})
            except (ValueError, ArithmeticError, LookupError) as exc:
                failures.append(f'{name}: {exc!r}')
    print('\n'.join(failures) or f'check OK ({mode})')
    return bool(failures)


def lines(path):
    return Path(path).read_text(errors='replace').splitlines(keepends=True)


def records(rows, kind):
    """{(day, tag): [fields]} for TRR state rows, or [(day, buyer, fields)] for request rows."""
    out = {} if kind == 'state' else []
    for line in rows:
        if f'{MARK}{kind};' not in line:
            continue
        v = line.split(f'{MARK}{kind};', 1)[1].strip().split(';')
        day = int(float(v[0]))
        if kind == 'state':
            out[day, v[1]] = [float(x) if x not in ('', '-') else 0.0 for x in v[2:]]
        else:
            out.append((day, v[1], v[2:]))
    return out


def controlled(rows):
    """Settlement rows of the fixture's buyers, without request IDs (AI requests interleave the counter)."""
    out = []
    for line in rows:
        if 'CWIC_TR1;LEG;' in line:
            v = line.split('CWIC_TR1;LEG;', 1)[1].strip().split(';')
            if (v[2], v[3], int(v[5])) in FIXTURE:
                out.append(tuple(v[:4] + v[5:]))   # freight included
    return out


def check_debts(name, rows, opening):
    """No vanished country keeps debt, and only the conquered ones repudiate it."""
    failures, conquered = [], {dead for _, dead in CONQUERED}
    final = {tag: v for day, tag, v in records(rows, 'debt') if day == DEBT_DAYS[-1]}
    if set(final) != set(VANISHED):
        failures.append(f'{name}: debt states {sorted(final)}, expected {sorted(VANISHED)}')
    for tag, (repudiated, debt, count) in final.items():
        if float(debt) or count != '0':
            failures.append(f'{name} {tag}: vanished with {debt} D in {count} loans left behind')
        if (repudiated == '1') != (tag in conquered):
            failures.append(f'{name} {tag}: repudiated {repudiated}')
    for tag in conquered:
        if not float(opening.get(tag, (0, 0))[1]):
            failures.append(f'{tag}: no opening debt to repudiate')
    return failures


def check_succession(paths):
    fresh, reload = (lines(p) for p in paths)
    failures = []
    opening = {tag: v for day, tag, v in records(fresh, 'debt') if day == DEBT_DAYS[0]}
    failures += check_debts('fresh', fresh, opening) + check_debts('reload', reload, opening)
    heirs = {tag for tag, _ in CONQUERED}
    for line in fresh:
        if 'CWIC_FT1;' in line and ';flows;' in line:
            v = line.split('CWIC_FT1;', 1)[1].strip().split(';')
            if v[0] in heirs and v[2] == 'July' and float(v[-1]):
                failures.append(f'{v[0]} inherited {v[-1]} D from the country it conquered')
    if not any(f'{MARK}mode;succession' in l for l in fresh):
        failures.append('fresh log is not the Full succession fixture')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), None)
    if cut is None:
        failures.append('fresh: no checkpoint marker')
        cut = len(fresh)
    fixture, keys = {}, {(b, i): (b, s, i) for b, s, i in SUCCESSION_OUTCOMES}   # REQ logs the seller as an ID
    for line in fresh[:cut]:
        if 'CWIC_TR1;REQ;' in line:
            v = line.split('CWIC_TR1;REQ;', 1)[1].strip().split(';')
            key = keys.get((v[2], int(float(v[5]))))
            if v[9] == '3' and key and key not in fixture.values():
                fixture[int(float(v[3]))] = key
    if sorted(fixture.values()) != sorted(SUCCESSION_OUTCOMES):
        failures.append(f'fixture requests logged: {sorted(fixture.values())}')

    def outcomes(rows, succeeded=()):
        """Fixture succession actions and the legs that follow them ({rid: [...]} each), plus SUC frames.
        Requests without an expected succession keep all their legs; `succeeded` already had one."""
        acts, legs, frames, current = {rid: [] for rid in fixture}, {rid: [] for rid in fixture}, [], None
        for line in rows:
            if 'CWIC_TR1;SUC;' in line:
                v = line.split('CWIC_TR1;SUC;', 1)[1].strip().split(';')
                if v[2] == 'BEGIN':
                    current = [v[3], v[4], 0, None]
                    frames.append(current)
                elif v[2] == 'ROW':
                    current[2] += 1
                    if int(v[6]) in fixture:
                        acts[int(v[6])].append((int(v[3]), v[4], v[5], v[7]))
                elif v[2] == 'REC':
                    current[3] = v[3]
            elif 'CWIC_TR1;LEG;' in line:
                v = line.split('CWIC_TR1;LEG;', 1)[1].strip().split(';')
                rid = int(float(v[4]))
                if rid in fixture and (acts[rid] or rid in succeeded or not SUCCESSION_OUTCOMES[fixture[rid]][0]):
                    legs[rid].append(tuple(v[:4] + v[6:8] + v[10:11]))
        return acts, legs, frames

    acts, legs, frames = outcomes(fresh)
    for rid, key in sorted(fixture.items()):
        want_acts, want_leg = SUCCESSION_OUTCOMES[key]
        got_acts = tuple(a[0] for a in acts[rid])
        if got_acts != want_acts:
            failures.append(f'{key} request {rid}: succession actions {acts[rid]}, expected {want_acts}')
        closing = legs[rid][-1] if legs[rid] else None
        if want_leg is None:
            if legs[rid]:
                failures.append(f'{key} request {rid}: settled after its succession: {legs[rid]}')
            continue
        if not closing or (closing[2], closing[3], int(float(closing[-1])), float(closing[4]) > 0) != want_leg:
            failures.append(f'{key} request {rid}: closing leg {closing}, expected {want_leg}')
    for dead, heir in (('PAN', 'MEX'), ('RYU', '---')):
        if not any(f[:2] == [dead, heir] and f[2] == 0 and f[3] == '0.00000' for f in frames):
            failures.append(f'repeated succession of {dead} was not empty: {[f for f in frames if f[0] == dead]}')
    if not any(f[:2] == ['IRQ', '---'] for f in frames) or any(f[:2] == ['IRQ', 'TUR'] for f in frames):
        failures.append(f'IRQ was not swept without a successor: {[f for f in frames if f[0] == "IRQ"]}')
    if not any(f[:2] == ['KUW', 'SAU'] and f[3] and float(f[3]) > 0 for f in frames):
        failures.append(f'KUW receivable did not move to SAU: {[f for f in frames if f[0] == "KUW"]}')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        released = records(rows, 'succ')
        for day, tag, v in released:
            if v[0] != '1' or v[1] != '0' or any(float(x) for x in v[2:]):
                failures.append(f'{name} day {day} {tag}: released with trade positions {v}')
        if {tag for _, tag, _ in released} != {tag for _, tag in RELEASED}:
            failures.append(f'{name}: released-country states {sorted({tag for _, tag, _ in released})}')
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / 'prefix.log'
        prefix.write_text(''.join(fresh[:cut]))
        for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
            ledger = []
            try:
                summary, errors = ts.check(logs, ledger=ledger)
            except (ValueError, ArithmeticError, IndexError) as exc:
                summary, errors = {}, [str(exc)]
            failures += [f'{name}: {e}' for e in errors]
            failures += [f'{name}: allocation billed late or never: {r}' for r in ledger if r.get('overdue')]
            print(name, {k: str(v) for k, v in sorted(summary.items())})
    succeeded = {rid for rid, a in outcomes(fresh[:cut])[0].items() if a}
    after = outcomes(fresh[cut:], succeeded)
    again = outcomes(reload, succeeded)
    if after[:2] != again[:2]:
        failures.append('reload succession or settlement of the fixture differs from the uninterrupted run')
    print('\n'.join(failures) or 'check OK (succession)')
    return bool(failures)


def reserve_cases(ledger, released):
    """Observed outcome of each reserve case, from one replayed lineage."""
    def events(tag, kind, *sources):
        return [r for r in ledger if r['country'] == tag and r.get('event') == kind and r['source'] in sources]

    def short_of_x(tag, *sources):
        return [r for r in events(tag, 'rejected', *sources) if r['reason'] == 'reserves']

    def openings(tag):
        """Reserves right after each named opening movement."""
        return [r['opening_x'] - sum(x for cause, x in r['named_x'].items() if cause != 'opening')
                for r in ledger if r['country'] == tag and 'event' not in r and r.get('named_x', {}).get('opening')]

    def opened_once(tag):
        reserves = openings(tag)
        return len(reserves) == 1 and reserves[0] >= 5
    return {
        'a new country opens once with 5 X or more': opened_once(released),
        'a country released again reopens once at 5 X or more': opened_once('ELS'),
        'countries seeded at the start are not topped up': not any(openings(tag) for tag in ('GUA', 'ECU', 'ITA')),
        'an order needs reserves': len(short_of_x('GUA', 'manual')) == 1 and not events('GUA', 'order', 'manual'),
        'exact reserves are rejected': len(short_of_x('ELS', 'manual')) == 1 and not events('ELS', 'order', 'manual'),
        'held reserves are not available, aid holds none': len(events('DOM', 'order', 'aid')) == len(events('DOM', 'order', 'manual'))
                                                           == len(short_of_x('DOM', 'manual')) == 1,
        'an issuer orders without reserves': len(events('USA', 'order', 'manual')) == 1,
        'automatic raw orders stop without reserves': bool(short_of_x('ITA', 'raw_auto')) and not events('ITA', 'order', 'raw_auto'),
        'automatic goods orders stop without reserves': bool(short_of_x('ITA', 'cg_auto')) and not events('ITA', 'order', 'cg_auto'),
    }


def commitment_cases(ledger):
    """Observed outcome of each controlled case, from one replayed lineage."""
    def events(tag, kind):
        return [r for r in ledger if r['country'] == tag and r.get('event') == kind]

    def close(tag, period):
        return next(r for r in ledger if r['country'] == tag and r['period'] == period and 'posted_x' in r and 'event' not in r)

    pan, ecu = events('PAN', 'order'), events('ECU', 'order')
    ordered = next(r for r in ecu if r['source'] == 'content')
    delivered = next(r for r in events('ECU', 'allocation') if r['period'] == ordered['period'][:5] + '06')
    exact, second = events('PAN', 'rejected')[:2]
    manual = [r for r in events('URG', 'rejected') if r['source'] == 'manual']
    billed = events('SGP', 'cancelled_billed')
    reductions = events('SGP', 'reduction')
    heir = events('MEX', 'succession')
    july = close('PAR', '1949-07')
    return {
        **reserve_cases(ledger, 'CHA'),
        'first order fits the cash': not pan[0]['overcommitted'],
        'exact cash is rejected': exact['value_d'] == exact['posted_d'] and not exact['held_d'],
        'second order cannot use held cash': second['available_d'] < second['value_d'] < second['posted_d'],
        'manual order needs cash': bool(manual) and not any(r['source'] == 'manual' for r in events('URG', 'order')),
        'compulsory content is accepted': ordered['overcommitted'],
        'free cancellation releases one hold': reductions[0]['period'] == '1949-05' and len(billed) == 2,
        'delivered goods are billed after cancelling': [(r['period'], r['value_d'] > 0, r['reason']) for r in billed]
                                                       == [('1949-07', True, 'terminal'), ('1949-08', True, 'terminal')],
        'partial delivery shrinks the hold': 0 < delivered['held_d'] < ordered['held_d'],
        'commitments exceed low FX': delivered.get('available_x', -delivered['held_x']) < 0,
        'embargo ends the hold unbilled': any(r['country'] == 'NIC' and r.get('access_lost') == '1949-07' for r in ledger),
        'heir holds the inherited bill': bool(heir) and heir[0]['held_d'] > 0
                                         and any(r['country'] == 'HON' and r.get('succession') == 'inherited' for r in ledger),
        'peg adoption is a named FX cause': close('BOL', '1949-07')['named_x'].get('peg_adoption') == -2,
        'leaving the bloc loses its clearing': [r['period'] for r in events('HUN', 'clearing_written_off')] == ['1949-08'],
        'an annexed member loses its clearing': [r['period'] for r in events('ALB', 'clearing_written_off')] == ['1949-07'],
        'a paid content loan moves X once': close('COL', '1949-07')['named_x'].get('loan_event') == 2,
        'an early payoff returns the X': close('CUB', '1949-07')['named_x'].get('loan_event') == 0,
        'book-only loans and relief move no X': not any('loan_event' in close(tag, '1949-07')['named_x'] for tag in ('PER', 'CHL')),
        'Marshall aid arrives': close('ENG', '1949-08')['named_x'].get('aid', 0) > 0,
        'Marshall aid stops for a communist government': close('NOR', '1949-08')['named_x'].get('aid', 0) == 0,
        'the issuer pays with liabilities': close('USA', '1949-08')['liability_x'] > 0,
        'spent cash leaves the bill short': july['paid_d'] > 0 and july['shortfall_d'] == july['paid_d'],
    }


def freight_cases(rows):
    """Freight rates of the fixture's own orders by month billed. Orders inherited on annexation keep the first buyer's rate."""
    legs = [l.split('CWIC_TR1;LEG;', 1)[1].strip().split(';') for l in rows if 'CWIC_TR1;LEG;' in l]
    rates = lambda buyer, seller: [(v[1], v[11]) for v in legs if v[2] == buyer and v[3] == seller and v[10] == '0' and float(v[7]) > 0]
    paid = lambda buyer: sum(float(v[12]) for v in legs if v[2] == buyer)
    suez = dict(rates('RAJ', 'ENG'))
    return {
        'land freight is 3%': {r for _, r in rates('MEX', 'USA')} == {'0.03000'} and paid('MEX') > 0,
        'sea freight is 10%': {r for _, r in rates('PAR', 'USA')} == {'0.10000'} and paid('PAR') > 0,
        'Suez adds half while it is closed': (suez.get('July'), suez.get('August')) == ('0.15000', '0.10000'),
        'the pool pays convoy owners': sum('CWIC_TR1;FRT;' in l for l in rows) > 50,
    }


def sea_cases(log):
    """Outcome of each controlled order at sea, from one lineage's rows."""
    cut = lambda kind, tag='CWIC_TR1': [l.split(f'{tag};{kind};', 1)[1].strip().split(';') for l in log if f'{tag};{kind};' in l]
    keys = {(r[0], r[2]): r for r in SEA_REQUESTS}
    mine = {}
    for v in cut('REQ'):
        key = keys.get((v[2], int(v[5])))
        if key and v[9] in ('3', '5') and v[1] == 'May' and key[:3] not in mine:
            mine[key[:3]] = v[3], v[11]
    allocs = {(v[3], v[1]): v for v in cut('ALLOC', 'CWIC_M1')}
    legs = {(v[4], v[1]): v for v in cut('LEG')}

    def sent(buyer, seller, item=5, month='June'):
        v = allocs[mine[buyer, seller, item][0], month]
        return tuple(float(x) for x in v[5:8])

    def leg(buyer, seller, item=5, month='July'):
        return legs[mine[buyer, seller, item][0], month]

    rate = lambda *a, **k: leg(*a, **k)[11]
    paid = leg('COL', 'USA')
    price = float(next(v[7] for v in cut('REQ') if v[3] == mine['COL', 'USA', 5][0]))
    steel = {(int(v[0]), v[1]): tuple(map(float, v[2:])) for v in cut('steel', 'TRR')}
    ports = {int(v[0]): v[2] for v in cut('port', 'TRR')}
    cuba, cuba_leg = mine['CUB', 'USA', 5][0], leg('CUB', 'USA', month='August')
    heir, seller = leg('HON', 'USA'), leg('SGP', 'KUW', 1)
    return {
        'peace loses nothing': sent('PAR', 'USA') == (10, 10, 0),
        'threat below 0.05 loses nothing': sent('URG', 'USA') == (10, 10, 0),
        'threat 0.05 loses 2.5%': sent('CHL', 'USA') == (10, 9.75, .025),
        'threat 0.68 loses 34%': sent('COL', 'USA') == (10, 6.6, .34),
        'threat 1 loses half': sent('PER', 'USA') == (10, 5, .5),
        'land loses nothing under threat': mine['MEX', 'USA', 5][1] == '1' and sent('MEX', 'USA') == (10, 10, 0),
        "the seller's threat counts": sent('DOM', 'CAN') == (5, 3.3, .34),
        'the buyer pays arrivals, premium and full freight': abs(float(paid[7]) * 1000 - 6.6 * 1.17 * price) < .02
                                                              and abs(float(paid[12]) * 1000 - 10 * .1 * price) < .02,
        # The engine shows the stock in whole units, rounded to the nearest.
        'only arrivals enter the stock': all(abs((steel[12, t][0] - steel[9, t][0]) + (steel[12, t][1] - steel[9, t][1])) <= .5
                                             and steel[12, t][1] < steel[9, t][1] for t in ('COL', 'PER')),
        'a cancelled order bills what arrived': leg('SGP', 'USA')[10] == '4' and float(leg('SGP', 'USA')[6]) == .66,
        'the heir pays the inherited loss': heir[2] == 'MEX' and heir[10] == '4' and float(heir[6]) == 6.6 and float(heir[14]) == 10,
        "the seller's heir is paid": seller[3] == 'SAU' and seller[10] == '4' and float(seller[7]) > 0,
        'a country without ports trades': sent('GUA', 'USA')[1] == 4,
        'a lost port stops the order': ports.get(44) == '2' and allocs[cuba, 'July'][5:8] == ['0.00000', '0.00000', '-1.00000'],
        'the order waits unbilled': float(cuba_leg[7]) == 0 and cuba_leg[10] == '0',
        'a new port resumes it': ports.get(73) == '1' and sent('CUB', 'USA', month='August')[1] > 0,
        'nothing is ordered by sea without a port': not any(v[2] == 'CUB' and v[1] == 'July' and v[11] != '1' for v in cut('REQ')),
        'Gulf oil to Europe pays the Suez surcharge': (rate('ITA', 'SAU', 1), rate('ITA', 'SAU', 1, month='August')) == ('0.15000', '0.10000'),
        'the Mediterranean does not': mine['TUR', 'FRA', 5][1] == '2' and rate('TUR', 'FRA') == '0.10000',
    }


def check_sea(paths):
    import tempfile
    fresh, reload = (lines(p) for p in paths)
    failures = [] if any(f'{MARK}mode;sea' in l for l in fresh) else ['fresh log is not the sea fixture']
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), len(fresh))
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / 'prefix.log'
        prefix.write_text(''.join(fresh[:cut]))
        for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
            ledger, summary = [], {}
            try:
                summary, errors = ts.check(logs, ledger=ledger)
                cases = sea_cases([l for p in logs for l in lines(p)])
            except (ValueError, ArithmeticError, LookupError, StopIteration) as exc:
                errors, cases = [repr(exc)], {}
            failures += [f'{name}: {e}' for e in errors]
            failures += [f'{name}: {case}: not observed' for case, ok in cases.items() if not ok]
            print(name, f'{sum(map(bool, cases.values()))} of {len(cases)} cases,', f'{summary.get("lost_at_sea")} units lost,',
                  sum('event' in r and 'held_d' in r for r in ledger), 'balances compared with the game')
    print('\n'.join(failures) or 'check OK (sea)')
    return bool(failures)


def check_commitments(paths):
    import tempfile
    fresh, reload = (lines(p) for p in paths)
    failures = []
    if not any(f'{MARK}mode;commitments' in l for l in fresh):
        failures.append('fresh log is not the commitments fixture')
    trust = [l.strip().rsplit(';', 1)[1] for l in fresh if f'{MARK}trust;' in l]
    if trust != ['0.50000', '0.48000']:
        failures.append(f'reserve trust with liabilities at and above reserves: {trust}')
    promise = [float(l.rsplit(';', 1)[1]) for l in fresh if f'{MARK}promise;' in l]
    if len(promise) != 3 or promise[0] != promise[1] or not promise[2] > promise[1]:
        failures.append(f'seller promise before, after a refused and after an accepted order: {promise}')
    canada = {tuple(l.strip().split(f'{MARK}canada;', 1)[1].split(';')) for l in fresh if f'{MARK}canada;' in l}
    wanted = {('PAN', '12', '1.18000'), ('PER', '1950', '1.20000'), ('MEX', '1950', '1.20000'),
              ('ENG', '1951', '25.10868'), ('ENG', '1951', '7.25629')}
    if canada != wanted:
        failures.append(f'deferred loans: {sorted(canada ^ wanted)}')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), len(fresh))
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / 'prefix.log'
        prefix.write_text(''.join(fresh[:cut]))
        for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
            ledger = []
            try:
                errors = ts.check(logs, ledger=ledger)[1]
                cases = {**commitment_cases(ledger), **freight_cases([l for p in logs for l in lines(p)])}
            except (ValueError, ArithmeticError, LookupError, StopIteration) as exc:
                errors, cases = [repr(exc)], {}
            failures += [f'{name}: {e}' for e in errors]
            failures += [f'{name}: {case}: not observed' for case, ok in cases.items() if not ok]
            failures += [f'{name}: allocation billed late or never: {r}' for r in ledger if r.get('overdue')]
            print(name, f'{sum(map(bool, cases.values()))} of {len(cases)} cases,',
                  sum('event' in r and 'held_d' in r for r in ledger), 'balances compared with the game')
    print('\n'.join(failures) or 'check OK (commitments)')
    return bool(failures)


def automation_cases(rows, whole):
    """Observed outcome of each import control. The controlled buyers of days 13 and 14 are only in an uninterrupted log."""
    order, inside, stops, totals = collections.defaultdict(list), [], [], []
    monthly = []
    for line in rows:
        body = line.strip().split(']: ', 1)[-1]
        if body.startswith(f'{MARK}auto;'):
            what = body.split(';')[3]
            inside = [] if what == 'free' or inside == [what] else [what]
            if what == 'limited' and not inside:
                inside = ['free']
        elif body.startswith('CWIC_TR1;REQ;'):
            v = body.split(';')[2:]
            row = (v[2], int(v[5]), float(v[6]), float(v[7]), int(v[9]), float(v[12]), v[0], v[1])
            (order[inside[0]] if inside else monthly).append(row)
        elif body.startswith('CWIC_M1;STP;'):
            stops.append(body.split(';')[4])
        elif body.startswith(f'{MARK}total;'):
            v = body.split(';')[2:]
            totals.append((int(v[0]), v[1], float(v[2]), float(v[3])))
    def first(key):
        return list(dict.fromkeys(r[1] for r in order[key]))
    def units(key, item):
        return sum(r[2] for r in order[key] if r[1] == item)
    def bill(key):
        return sum(r[2] * r[3] * (1 + r[5]) for r in order[key])
    late = [r for r in monthly if r[4] < 3 and r[7] in ('July', 'August')]
    cases = {
        'the July matching stops both countries': stops.count('BEL') > 0 and stops.count('SWE') > 0,
        'only the two changed countries are stopped': {'BEL', 'SWE'} == set(stops),
        'a country set to steel orders nothing else': not [r for r in late if r[0] == 'BEL' and r[1] != 5],
        'automatic orders stay within the limit': all(held <= limit + 0.05 for _, _, held, limit in totals if limit > 0),
    }
    if whole:
        steps = [tuple(l.strip().rsplit(';', 2)[1:]) for l in rows if f'{MARK}step;' in l]
        up = [float(v) for way, v in steps if way == '1']
        down = [float(v) for way, v in steps if way == '-1']
        ladder = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]
        cases |= {
            'raw goods go by priority': first('FRA') == [5, 1, 2] and all(units('FRA', k) == n for k, n in AUTO_NEED.items()),
            'the limit fills the first priority': units('ITA', 5) == AUTO_NEED[5],
            'the limit cuts the next order to fit': 0 < units('ITA', 1) < AUTO_NEED[1] and bill('ITA') <= AUTO_LIMIT,
            'a limited goods buyer orders its first priority': first('limited')[:1] == [8] and 0 < units('limited', 8) < 40,
            'what is left buys only a smaller lot': set(first('limited')) <= {8, 7},
            'its orders fit the limit': 0 < bill('limited') <= AUTO_ROOM,
            'without a limit the others follow by priority': first('free') == [10, 7],
            'goods set to off are not ordered': not any(r[0] == 'USA' and r[1] == 9 and r[4] == 2 for r in monthly),
            'BEL ordered other goods before': any(r[0] == 'BEL' and r[1] != 5 and r[7] == 'June' for r in monthly),
            'the limit steps up and wraps': up == ladder + [0],
            'the limit steps down and wraps': down == ladder[::-1] + [0],
            'priorities go round': [l.strip()[-1] for l in rows if f'{MARK}pri;' in l] == ['3', '0', '1', '2'],
        }
    return cases, {k: [r[:4] for r in v] for k, v in order.items()}, totals


def check_automation(paths):
    import tempfile
    fresh, reload = (lines(p) for p in paths)
    failures = []
    if not any(f'{MARK}mode;automation' in l for l in fresh):
        failures.append('fresh log is not the automation fixture')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
        cases, orders, totals = automation_cases(rows, name == 'fresh')
        failures += [f'{name}: {case}: not observed' for case, ok in cases.items() if not ok]
        print(name, f'{sum(map(bool, cases.values()))} of {len(cases)} cases', orders, totals)
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), len(fresh))
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / 'prefix.log'
        prefix.write_text(''.join(fresh[:cut]))
        for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
            try:
                failures += [f'{name}: {e}' for e in ts.check(logs, ledger=[])[1]]
            except (ValueError, ArithmeticError, LookupError) as exc:
                failures.append(f'{name}: {exc!r}')
    print('\n'.join(failures) or 'check OK (automation)')
    return bool(failures)


def check_reserves(paths, disabled):
    import tempfile
    fresh, reload = (lines(p) for p in paths)
    failures = []
    head = next((l.split(f'{MARK}mode;', 1)[1].strip().split(';') for l in fresh if f'{MARK}mode;' in l), ('', ''))
    if head[0] != ('reserves-disabled' if disabled else 'reserves-enabled'):
        failures.append(f'fresh log is {head}')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), len(fresh))
    if disabled:
        for name, rows in (('fresh', fresh), ('reload', fresh[:cut] + reload)):
            seen, days = {}, set()
            for day, tag, v in records(rows, 'x'):
                days.add(day)
                if seen.setdefault(tag, v) != v:
                    failures.append(f'{name} day {day} {tag}: X moved from {seen[tag]} to {v}')
                if any(float(x) for x in v[1:4]):
                    failures.append(f'{name} day {day} {tag}: liability, clearing or pending loans {v[1:4]}')
            posted = [l for l in rows if any(f'CWIC_M1;{k};' in l for k in ('FX', 'POOL', 'INST', 'CLR'))]
            if posted:
                failures.append(f'{name}: {len(posted)} X postings, first {posted[0].strip()}')
            if max(days, default=0) != RESERVES_DONE or not {'ELS', FIRST_RELEASE[head[1]]} <= seen.keys():
                failures.append(f'{name}: snapshots end on day {max(days, default=0)} or lack a released country')
            print(name, len(seen), 'countries,', sum(float(v[0]) > 0 for v in seen.values()), 'with reserves,', len(days), 'snapshots')
    else:
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / 'prefix.log'
            prefix.write_text(''.join(fresh[:cut]))
            for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
                ledger = []
                try:
                    errors = ts.check(logs, ledger=ledger)[1]
                    cases = reserve_cases(ledger, FIRST_RELEASE[head[1]])
                except (ValueError, ArithmeticError, LookupError) as exc:
                    errors, cases = [repr(exc)], {}
                failures += [f'{name}: {e}' for e in errors]
                failures += [f'{name}: {case}: not observed' for case, ok in cases.items() if not ok]
                failures += [f'{name}: allocation billed late or never: {r}' for r in ledger if r.get('overdue')]
                print(name, f'{sum(map(bool, cases.values()))} of {len(cases)} cases')
    print('\n'.join(failures) or f'check OK ({head})')
    return bool(failures)


def line_inputs(save, tag, good):
    """(on lines, still needed, [(on it, needed, speed)]) of one good on a country's production lines in a plaintext save."""
    text = Path(save).read_text(errors='replace')
    start = text.index(f'\n\t{tag}={{', text.index('\ncountries={'))
    lots = [(float(speed), int(amount), int(need)) for speed, body in re.findall(
        r'\n\t\t\t(?:military|naval)_lines=\{.*?\n\t\t\t\tspeed=([\d.]+)(.*?)\n\t\t\t\}', text[start:text.index('\n\t}', start)], re.S)
        for amount, need in re.findall(rf'resource={good}\s+amount=(-?\d+)\s+need=(-?\d+)', body)]
    return sum(a for _, a, _ in lots), sum(n for _, _, n in lots), [(a, n, v) for v, a, n in lots]


def summarise_goods(rows):
    """World averages per sampled day from the GOODS_LOG rows of one natural run."""
    days = {}
    for l in rows:
        if f'{MARK}goods;' in l:
            day, _, *v = l.split(f'{MARK}goods;', 1)[1].strip().split(';')
            days.setdefault(int(day), []).append(dict(zip(GOODS_LOG, (float(x or 0) for x in v))))
    if not days:
        raise ValueError('no goods rows in the log')
    mean = lambda f: sum(map(f, days.values())) / len(days)
    out = {'samples': len(days)}
    for c, v in CATEGORIES.items():
        out[c] = {'planned': round(mean(lambda d: sum(r[f'units_{c}_test2'] for r in d))),
                  'made': round(mean(lambda d: sum(r[f'{v}_produced_this_month'] for r in d))),
                  'coverage %': round(100 * mean(lambda d: sum(min(1, r[f'{v}_coverage']) * r[f'{v}_demand'] for r in d)
                                                 / max(1, sum(r[f'{v}_demand'] for r in d))), 1)}
    out['inputs needed'] = {m: round(mean(lambda d: sum(r[f'cwic_cg_need_{m}'] for r in d))) for m in MATERIALS}
    out['countries short of an input'] = {m: round(mean(lambda d: sum(r[f'resource@{m}'] < r[f'cwic_cg_need_{m}'] for r in d)), 1)
                                          for m in MATERIALS}
    out['countries in goods crisis 2+'] = round(mean(lambda d: sum(r['cg_crisis_severity'] >= 2 for r in d)), 1)
    # Electricity holds basic or durable goods below what the metals allow.
    held = lambda r: r['units_basic_test5'] < r['units_basic_test3'] or r['units_durable_test5'] < r['units_durable_test4']
    unplanned = lambda r: max(0, (r['units_basic_test2'] - r['units_basic_test5']) * (.03 + .01 * r['cg_basic_producible_tier'])
                              + (r['units_durable_test2'] - r['units_durable_test5']) * (.10 + .015 * r['cg_durable_producible_tier']))
    used = lambda r: (r['units_basic_test5'] * (.03 + .01 * r['cg_basic_producible_tier'])
                      + r['units_durable_test5'] * (.10 + .015 * r['cg_durable_producible_tier'])
                      + r['units_vehicles_test6'] * (.20 + .02 * r['cg_vehicles_producible_tier']))
    out['held by electricity'] = {
        'countries': round(mean(lambda d: sum(map(held, d))), 1),
        'steel needed': round(mean(lambda d: sum(r['cwic_cg_need_steel'] for r in d if held(r)))),
        'steel of the plan the held output does not use': round(mean(lambda d: sum(unplanned(r) for r in d if held(r)))),
        'steel needed beyond what the output uses': round(mean(lambda d: sum(max(0, r['cwic_cg_need_steel'] - used(r))
                                                                          for r in d if held(r)))),
        'steel received': round(mean(lambda d: sum(max(0, -r['cwic_td_steel']) for r in d if held(r)))),
        'steel received, world': round(mean(lambda d: sum(max(0, -r['cwic_td_steel']) for r in d)))}
    return out


def check_inputs(log, saves):
    rows = lines(log)
    failures = [] if any(f'{MARK}mode;inputs' in l for l in rows) else ['log is not the inputs fixture']
    if not any(f'{MARK}done' in l for l in rows):
        failures.append('no completion marker')
    failures += ts.check([log])[1]
    day = {}
    for l in rows:
        if f'{MARK}input;' in l:
            v = l.split(f'{MARK}input;', 1)[1].strip().split(';')
            day[int(v[0]), v[1]] = [float(x or 0) for x in v[2:]]
    # Input row: 0 produced, 1 delivery (negative = received), 2 stock, 3 vehicles planned, 4 after metals, 5 after oil, 6 built,
    # 7 tier, 8 basic goods planned, 9 after steel, 10 made. The close reads the day before it.
    for (name, share), at_save, close in zip((('full', 1), ('half lost', .5), ('none', 0)), INPUT_SAVES, (40, 71, 102)):
        for buyer, _, _, units, good in INPUT_ORDERS:
            if day[at_save, buyer][1] != -units * share:
                failures.append(f'{name}: {buyer} received {-day[at_save, buyer][1]} {good}, expected {units * share}')
            if day[close - 1, buyer][0] != units * share:
                failures.append(f'{name}: {buyer} had {day[close - 1, buyer][0]} {good} before the close, expected {units * share}')
        used, short, lots = line_inputs(next(Path(saves).glob(f'*_{INPUT_SAVES[at_save]}.hoi4')), 'ISR', 'steel')
        supply = day[at_save, 'ISR'][0]
        if used != min(supply, used + short):
            failures.append(f'{name}: ISR lines hold {used} steel and lack {short} with {supply} supplied')
        pool, v = day[close - 1, 'FRA'][0], day[close, 'FRA']
        cap = max(0, int(pool / (.06 + .01 * v[7]) - .49 + .5))
        if v[6] != min(v[4], cap):
            failures.append(f'{name}: FRA built {v[6]} vehicles from {pool} oil, expected {min(v[4], cap)}')
        i = day[close, 'ISR']
        if day[close - 1, 'ISR'][2] <= 0 and i[9]:
            failures.append(f'{name}: ISR planned {i[9]} basic goods from steel its lines already use')
        print(f'{name}: ISR steel {supply:g} supplied, {used} on lines, {short} lacking, (held, lacking, speed) {lots}; '
              f'basic goods {i[8]:g} planned, {i[9]:g} after steel, {i[10]:g} made; '
              f'FRA oil {pool:g}, vehicles {v[3]:g} planned, {v[6]:g} built')
    print('\n'.join(failures) or 'check OK (inputs)')
    return bool(failures)


def settled(paths, directory):
    """Copies of a fresh and a reload log that end at the done marker (the game is stopped while it writes on), with the
    checkpoint marker moved behind what still happened before the save was written an hour or two later."""
    def stamp(line):
        found = re.match(r'\[[\d:]+\]\[(\d+)\.(\d+)\.(\d+)\.(\d+)\]', line)
        return tuple(map(int, found.groups())) if found else None

    fresh, reload = (lines(p) for p in paths)
    saved = next((tuple(map(int, l.split('Start-date:', 1)[1].strip().split('.'))) for l in reload if 'Start-date:' in l), None)
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), None)
    if saved and cut is not None:
        marker, end = fresh.pop(cut), cut
        while end < len(fresh) and (stamp(fresh[end]) or saved) <= saved:
            end += 1
        fresh.insert(end, marker)
    out = []
    for name, rows in (('fresh', fresh), ('reload', reload)):
        done = next((i for i, l in enumerate(rows) if f'{MARK}done' in l), len(rows))
        out.append(str(Path(directory) / f'{name}.game.log'))
        Path(out[-1]).write_text(''.join(rows[:done + 1]))
    return out


def check(paths, mode):
    import tempfile
    if len(paths) != 2 or mode in ('inputs', 'goods'):
        return check_logs(paths, mode)
    with tempfile.TemporaryDirectory() as tmp:
        return check_logs(settled(paths, tmp), mode)


def check_logs(paths, mode):
    if mode.startswith('reserves'):
        return check_reserves(paths, mode.endswith('disabled'))
    if mode == 'succession':
        return check_succession(paths)
    if mode == 'commitments':
        return check_commitments(paths)
    if mode == 'arms':
        return check_arms(paths)
    if mode == 'terms':
        return check_terms(paths)
    if mode == 'licences':
        return check_licences(paths)
    if mode == 'joint':
        return check_joint(paths)
    if mode == 'industry':
        return check_industry(paths)
    if mode == 'gifts':
        return check_gifts(paths)
    if mode == 'automation':
        return check_automation(paths)
    if mode == 'sea':
        return check_sea(paths)
    if mode == 'inputs':
        return check_inputs(*paths)
    if mode == 'goods':
        for path in paths:
            print(path)
            for key, value in summarise_goods(lines(path)).items():
                print(f'  {key}: {value}')
        return 0
    fresh, reload = (lines(p) for p in paths)
    failures = []
    full = mode == 'enabled'
    if not any(f'{MARK}mode;{mode}' in l for l in fresh):
        failures.append(f'fresh log is not {mode}')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), None)
    if cut is None:
        failures.append('fresh: no checkpoint marker')
        cut = len(fresh)
    reqs = [l.split('CWIC_TR1;REQ;', 1)[1].split(';') for l in fresh if 'CWIC_TR1;REQ;' in l]
    mine = [r for r in reqs if r[2] in CONTROLLED and r[9] == '3']
    if len(mine) != len(REQUESTS):
        failures.append(f'expected {len(REQUESTS)} fixture requests, logged {len(mine)}')
    states = {**records(fresh, 'state'), **{k: v for k, v in records(reload, 'state').items() if k[0] > CHECKPOINT}}
    rows = records(fresh, 'row') + [r for r in records(reload, 'row') if r[0] > CHECKPOINT]
    # state fields: 0 money, 1 rows, 2 receivable, 3 steel, 4 steel imported, 5 steel exported, 6 td steel,
    # 7 cg_basic, 8 td cg_basic, 9 oil exported, 10 cg_basic exported
    for (day, tag), s in sorted(states.items()):
        if day > 1 and (s[4] or s[5] or s[9] or s[10]):
            failures.append(f'day {day} {tag}: native trade not closed (imported/exported {s[4]} {s[5]} {s[9]} {s[10]})')
    legs = [l.split('CWIC_TR1;LEG;', 1)[1].strip().split(';') for l in fresh if 'CWIC_TR1;LEG;' in l]
    delivered = [(d, b, v) for d, b, v in rows if float(v[3]) > 0]
    if not full:
        if legs or any('CWIC_TR1;RCV;' in l for l in fresh + reload) or delivered:
            failures.append('Disabled settled or delivered a trade leg')
        if any(s[6] or s[8] for s in states.values()):
            failures.append('Disabled carries a delivery modifier value')
    else:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / 'prefix.log'
            prefix.write_text(''.join(fresh[:cut]))
            for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
                summary, errors = ts.check(logs)
                failures += [f'{name}: {e}' for e in errors]
                print(name, {k: str(v) for k, v in sorted(summary.items())})
        first = min((d for d, b, v in rows if b == 'SGP' and v[0] == 'USA' and v[1] == '5' and float(v[3]) == 3), default=None)
        if first is None:
            failures.append('SGP steel 3 <- USA was never allocated exactly 3')
        else:
            after = min((d for d, t in states if t == 'SGP' and d > first), default=None)
            before = max((d for d, t in states if t == 'SGP' and 1 < d < first), default=1)
            if after is None or states[after, 'SGP'][6] > -3:
                failures.append(f'SGP cwic_td_steel after first allocation (day {first}): {states.get((after, "SGP"))}')
            else:
                print(f'SGP steel delivered from day {first}: td {states[after, "SGP"][6]}, '
                      f'stock {states[before, "SGP"][3]} (day {before}) -> {states[after, "SGP"][3]} (day {after})')
        for (day, tag), s in states.items():
            if tag == 'CAN' and s[6] < -0.001:
                failures.append(f'day {day} {tag}: seller with incoming steel {s[6]}')
        big = lambda b, v: v[0] == 'ENG' and v[1] == '5' and float(v[2]) == 1000000 and float(v[3]) >= 0
        cap = [(d, v) for d, b, v in rows if b == 'FRA' and big(b, v)]
        sub = [(d, v) for d, b, v in rows if b not in CONTROLLED and big(b, v)]
        if not cap or not sub:
            failures.append(f'capacity fixture not allocated: FRA {cap[:1]} subject {sub[:1]}')
        else:
            for (d, k), (_, s) in zip(cap, sub):
                if float(k[3]) >= 1000000 or float(s[3]) >= 1000000:
                    failures.append(f'day {d}: uncapped allocation FRA {k[3]} subject {s[3]}')
                if s[4] != '1' or k[4] != '3':
                    failures.append(f'day {d}: classes subject {s[4]} FRA {k[4]}, expected 1 and 3')
                if float(k[3]) > 0 and float(s[3]) < float(s[2]):
                    failures.append(f'day {d}: ordinary FRA got {k[3]} before subject was filled ({s[3]} of {s[2]})')
        june = [l for l in legs if l[0] == '1949' and l[1] == 'June' and l[2] in CONTROLLED]
        eng = [l for l in legs if l[2] == 'ENG' and l[3] == 'USA']
        if not eng or eng[0][10] != '1' or float(eng[0][7]) != 0:
            failures.append(f'ENG embargoed request did not close unbilled: {eng[:1]}')
        if not any(l[2] == 'SGP' and l[3] == 'USA' and l[5] == '5' and float(l[6]) == 3 and float(l[7]) > 0 for l in legs):
            failures.append(f'no SGP steel leg billed for 3 from USA: {june}')
        if not any(l[2] == 'SGP' and l[3] == 'USA' and l[5] == '5' and l[10] == '1' for l in legs):
            failures.append('SGP steel <- USA did not close for access after the day-45 embargo')
        late = [s for (d, t), s in states.items() if t == 'SGP' and d >= 72]
        if late and any(abs(s[6] + 2) > 0.001 for s in late):
            failures.append(f'SGP td_steel after the embargo should be -2 (CAN only): {[s[6] for s in late]}')
        after = lambda rows: [r for r in controlled(rows) if (r[0], r[1]) != ('1949', 'June')]
        if after(fresh[cut:]) != after(reload):
            failures.append('reload settlement differs from the uninterrupted run after the checkpoint')
    print('\n'.join(failures) or f'check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('dir')
    kind = b.add_mutually_exclusive_group()
    for name in ('succession', 'commitments', 'automation', 'arms', 'terms', 'licences', 'joint', 'industry', 'gifts', 'sea', 'inputs', 'reserves', 'natural', 'war'):
        kind.add_argument('--' + name, action='store_true')
    kind.add_argument('--calibration', type=int, metavar='YEARS', help='--natural with a monthly sample, run for YEARS years')
    b.add_argument('--disabled', action='store_true')
    b.add_argument('--start', choices=tuple(BOOKMARKS), default='1949')
    b.add_argument('--human-speed', action='store_true')
    c = sub.add_parser('check')
    c.add_argument('--mode', choices=('enabled', 'disabled', 'succession', 'commitments', 'automation', 'arms', 'terms', 'licences', 'joint', 'industry', 'gifts', 'sea', 'inputs', 'goods', 'reserves', 'reserves-disabled'), required=True)
    c.add_argument('fresh')
    c.add_argument('reload')
    args = parser.parse_args()
    if args.cmd == 'build':
        if args.disabled and (args.succession or args.commitments or args.automation or args.arms or args.terms or args.licences or args.joint or args.industry or args.gifts or args.sea or args.inputs or args.natural or args.war):
            parser.error('--disabled applies to the default and --reserves fixtures')
        if args.start != '1949' and not (args.reserves or args.natural or args.calibration):
            parser.error('--start applies to --reserves, --natural and --calibration')
        if args.reserves:
            build_reserves(args.dir, args.start, args.disabled)
        elif args.calibration:
            build_natural(args.dir, args.start, years=args.calibration)
        elif args.natural or args.war:
            build_natural(args.dir, args.start, args.war)
        elif args.sea:
            build_sea(args.dir)
        elif args.inputs:
            build_inputs(args.dir)
        elif args.succession:
            build_succession(args.dir)
        elif args.arms:
            build_arms(args.dir)
        elif args.terms:
            build_terms(args.dir)
        elif args.licences:
            build_licences(args.dir)
        elif args.joint:
            build_joint(args.dir)
        elif args.industry:
            build_industry(args.dir)
        elif args.gifts:
            build_gifts(args.dir)
        elif args.automation:
            build_automation(args.dir)
        elif args.commitments:
            build_commitments(args.dir)
        else:
            build(args.dir, args.disabled)
        return 0
    return check((args.fresh, args.reload), args.mode)


if __name__ == '__main__':
    sys.exit(main())
