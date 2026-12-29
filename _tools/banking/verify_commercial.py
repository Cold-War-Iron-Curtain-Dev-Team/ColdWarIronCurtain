"""Run ten years of AI financial closes per roster in the banking fixture.

This exercises the national banking pulse and the actual commercial close.
It does not simulate the rest of the economy or measure HOI4 performance.
"""

from commercial import BANK, LOAN, LATE, SOV
from test_commercial import ONE, opened, close


def check_books(country, context):
    value = country.value
    saved = country.saved
    for prefix, fields in (("cb_", BANK), ("cb_l_", LOAN), ("cb_a_", LATE), ("cb_s_", SOV)):
        lengths = {len(saved.get(prefix + field, [])) for field in fields}
        assert len(lengths) == 1, (context, prefix, lengths)
    assert sum(saved["cb_deposits"]) == 1000 * value("cwic_bank_deposits"), context
    assert sum(saved["cb_equity"]) == 1000 * value("cwic_bank_capital") + value("cb_net"), context
    assert min(saved["cb_room"]) >= 0, context
    assert all(0 <= stake <= 100 * ONE for stake in saved["cb_share"]), context
    assert sum(saved.get("cb_a_due", [])) == sum(saved["cb_bad"]), context
    private = sum(saved.get("cb_l_principal", [])) + sum(saved.get("cb_l_reserve", []))
    assert private + sum(saved["cb_bad"]) == value("cb_committed"), context


def run():
    if not __debug__:
        raise RuntimeError("Run without -O to enable balance checks")
    runs = contracts = peak = 0
    markets = [(tag, 15) for tag in "USA ENG WGR JAP SWI FRA RAJ BRA SAF".split()]
    markets.extend(("PER", axis) for axis in (3, 9, 16, 21))
    for start in (1949, 1980):
        for tag, axis in markets:
            country = opened(tag, start, x_axis=axis)
            country.ai = True
            for month in range(120):
                country.saved["global.year"] = (start + month // 12) * ONE
                country.temp.clear()
                country.run("cwic_bank_monthly_pulse")
                close(country)
                check_books(country, (start, tag, axis, month))
                peak = max(peak, country.value("cb_l_id^num") // ONE)
                runs += 1
            contracts += country.value("cb_serial") // ONE
    print(f"{runs} financial closes, {contracts} contracts, peak of {peak} concurrent contracts")


if __name__ == "__main__":
    run()
