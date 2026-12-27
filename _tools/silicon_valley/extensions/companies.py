"""What the board does to the companies of the Finance tab. One way: nothing there changes the board."""
from script import ENABLED, Script, add, call, check, clamp, flag, no, since, var, when

# When an American company begins, as _tools/companies/companies.csv has it. Hewlett-Packard is older than the board.
FOUNDED = dict(hp="1949.1.1", texas_instruments="1951.1.1", dec="1957.8.23", intel="1968.7.18",
               microsoft="1975.4.4", apple="1977.1.3")
OTHERS = ("nec", "fujitsu")
BLOC_FIRMS = dict(bell=("att",), ibm=("ibm",), r128=("dec",), valley=("hp", "intel", "apple"), ms=("microsoft",),
                  japan=("nec", "fujitsu", "toshiba"))
PRESENCE, GROWN = 1, 3      # the day it is founded; ten years later, for a bookmark that begins after that
CASH = 2                    # billions, what every company begins with (cwic_mnc_seed_starting_cash)
SHOCK, LONGEST = 24, 120    # months a suit halves what a company invests; the companies' own limit
SHARE_TO_CASH = 100         # a Share of 30 per cent is worth 0.3 billion a year to each company of the bloc
# What happens to a company once: when, and what. The mark of each is USA_sv_co_done_<key>.
ONCE = (
    ("ibm_suit", flag("USA_sv_ibm_suit"), "ibm", "suit"),
    ("att_suit", flag("USA_sv_att_suit"), "att", "suit"),
    ("ms_suit", flag("USA_sv_ms_suit"), "microsoft", "suit"),
    ("att_breakup", check("USA_sv_bell_status", "=", 2), "att", "breakup"),
)
SUED = "{} invests half as much abroad and at home for two years."
WORDS = dict(ibm_suit=SUED.format("IBM"), att_suit=SUED.format("AT&T"), ms_suit=SUED.format("Microsoft"),
             att_breakup="AT&T loses half its cash.", att_divestiture="AT&T loses half its cash on that day.")
ON = ENABLED + " cwic_economy_enabled = yes"


def cash(company):
    return f"global.CWIC_CORP_{company}_cash"


def blow(company, kind):
    if kind == "breakup":
        return [f"divide_variable = {{ {cash(company)} = 2 }}"]
    timer = f"global.CWIC_CORP_{company}_shock_timer"
    return [add(timer, SHOCK), clamp(timer, 0, LONGEST)]


def ten_years_on(day):
    year, rest = day.split(".", 1)
    return f"{int(year) + 10}.{rest}"


def generate():
    s = Script("companies")
    # Suits and a breakup that a late bookmark begins with are old news to the companies.
    s.effect("USA_sv_companies_init", when(
        ON + " " + no(flag("USA_sv_companies_ready")),
        "set_country_flag = USA_sv_companies_ready",
        var("USA_sv_co_year", "global.year"),
        *[when(condition, "set_country_flag = USA_sv_co_done_" + key) for key, condition, _, _ in ONCE]))
    # Shown by the options of the showdown pages (USA_Silicon_Valley_Board_events.txt) while the economy rule is on.
    for key, text in WORDS.items():
        s.label(f"USA_sv_co_{key}_tt", text)
    monthly = [call("USA_sv_companies_init")]
    for company, day in FOUNDED.items():
        presence, mark = f"corp_{company}_presence_electronics", "USA_sv_co_founded_" + company
        monthly.append(when(since(day) + " " + no(flag(mark)), "set_country_flag = " + mark,
                            when(no("has_variable = " + presence), var(presence, PRESENCE),
                                 when(since(ten_years_on(day)), var(presence, GROWN))),
                            when(check(cash(company), "<", CASH), var(cash(company), CASH))))
    for key, condition, company, kind in ONCE:
        mark = "USA_sv_co_done_" + key
        monthly.append(when(condition + " " + no(flag(mark)), "set_country_flag = " + mark, *blow(company, kind)))
    gifts = []
    for bloc, companies in BLOC_FIRMS.items():
        gifts.append(f"set_temp_variable = {{ USA_sv_co_gift = USA_sv_share_{bloc} }}")
        gifts.append(f"divide_temp_variable = {{ USA_sv_co_gift = {SHARE_TO_CASH} }}")
        for company in companies:
            gift = add(cash(company), "USA_sv_co_gift")
            gifts.append(when(flag("USA_sv_co_founded_" + company), gift) if company in FOUNDED else gift)
    monthly.append(when(no(check("USA_sv_co_year", "=", "global.year")), var("USA_sv_co_year", "global.year"), *gifts))
    s.effect("USA_sv_companies_monthly", when(ON, *monthly))
    return s.files()
