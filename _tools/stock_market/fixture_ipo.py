"""Part K of the disposable native fixture. No edits to a real portfolio or save."""
from datetime import date

import fixedpoint as fp
from fixture_content import sample
from history_path import game_day


def cases():
    lines = ['log = "CWIC_FX;begin;K"', "clr_country_flag = cwic_stock_screen_open",
             "set_variable = { global.cwic_stock_fixed_seed = 931 }"]
    for day, key, asset in ((date(1949, 5, 23), "early", "intel"), (date(1980, 1, 1), "late", "apple")):
        lines.extend(["cwic_fx_reset = yes", "set_variable = { global.cwic_ipo_cursor = 0 }",
                      f"set_variable = {{ global.cwic_stock_day = {game_day(day)} }}",
                      f"set_variable = {{ global.cwic_stock_weekday = {day.weekday()} }}",
                      "cwic_stock_prepare_day = yes", "cwic_stock_activate_core = yes", "cwic_stock_activate_listings = yes",
                      f"set_temp_variable = {{ cwic_stock_api_asset = constant:cwic_stock_id.{asset} }}",
                      "cwic_stock_api_read_issuer = yes",
                      *sample(key, "deal", "listed", "origin", "global.cwic_ipo_tape^num")])
    lines.extend([
        "clear_array = cwic_vc_pos_uid", "clear_array = cwic_vc_pos_hub",
        "add_to_array = { cwic_vc_pos_uid = 23 }", "add_to_array = { cwic_vc_pos_hub = 0 }",
        ("if = { limit = { check_variable = { global.cwic_vc_hub_ipos^num = 0 } } "
        "add_to_array = { global.cwic_vc_hub_ipos = 0 } }"),
        "set_temp_variable = { cwic_vc_a_id = 23 }", "cwic_vc_ipo_back = yes",
        "set_temp_variable = { cwic_ip_project = 0 }", "set_temp_variable = { cwic_vc_out = 2 }",
        "cwic_vc_ipo_outcome = yes", "cwic_stock_api_read_issuer = yes",
        *sample("offered", "listed", "origin"),
        "set_temp_variable = { cwic_vc_pi = 0 }",
        "cwic_vc_ipo_commit = yes", "cwic_vc_ipo_commit = yes",
        "cwic_stock_api_read_issuer = yes", *sample("sold", "listed", "origin", "global.cwic_ipo_tape^num"),
        "cwic_stock_api_read_asset = yes", *sample("opening", "price"),
        'log = "CWIC_FX;end;K"',
    ])
    return [line.replace("CWIC_FX;api;", "CWIC_FX;ipo;") for line in lines]


def check(market, lines, report):
    want = [("early", [16, 0, 0, 0]), ("late", [23, 0, 0, 0]), ("offered", [0, 0]),
            ("sold", [1, 2, 1]), ("opening", [100])]
    samples = [(line[2], [fp.raw(v) for v in line[3:]]) for line in lines if line[:2] == ["CWIC_FX", "ipo"]]
    report.add("IPO bookmarks, offer, first sale and second seller", samples == [
        (key, [v * fp.SCALE for v in values]) for key, values in want], str(samples))
