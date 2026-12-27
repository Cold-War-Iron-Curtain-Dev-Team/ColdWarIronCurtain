import json
import unittest
from datetime import date

from api import json_number, query
from export_history import weekly_rows
from market_data import MarketData


# Dollars an ounce, and US cents: for a pound, a mark, a (new) French franc, a Swiss franc and a hundred yen.
OFFICIAL_1949 = {"gold": 35, "pound": 403, "mark": 30, "french-franc": 46.64353, "swiss-franc": 22.86854, "yen": 27.77778}


class MarketApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = MarketData()

    def setUp(self):
        self.market = self.shared

    def test_reopening(self):
        before = self.market.listings(date(1949, 5, 15))
        after = self.market.listings(date(1949, 5, 16))
        later = {"sao-paulo-basket", "ford-motor"}   # listed in 1968 and 1956
        self.assertEqual({row["asset"] for row in before}, set(self.market.assets) - later - {"tokyo-basket"})
        self.assertEqual({row["asset"] for row in after}, set(self.market.assets) - later)

    def test_saved_portfolio_slot_assignments(self):
        # A slot written by a released catalogue must keep its underlying asset.
        expected = (
            "nyse-basket", "tokyo-basket", "ibm-common", "london-basket",
            "bombay-basket", "johannesburg-basket", "sao-paulo-basket", "general-electric", "ford-motor",
        )
        for slot, asset in enumerate(expected):
            with self.subTest(asset=asset):
                self.assertEqual(self.market.assets[asset]["slot"], slot)

    def test_rejects_an_ambiguous_game_slot(self):
        market = MarketData()
        market.assets["ibm-common"]["slot"] = market.assets["nyse-basket"]["slot"]
        with self.assertRaisesRegex(ValueError, "unique"):
            market.validate_catalog()

    def test_discovery_and_catalog_without_query_string(self):
        status, result = query(self.market, "/v1")
        self.assertEqual(status, 200)
        self.assertIn("/v1/catalog", result["data"]["routes"])
        status, result = query(self.market, "/v1/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(result["data"]["assets"]["ibm-common"]["slot"], 2)

    def test_bookmark_week(self):
        status, result = query(self.market, "/v1/baselines?week_ending=1949-05-28")
        self.assertEqual(status, 200)
        rows = {row["asset"]: row for row in json.loads(json.dumps(result, default=json_number))["data"]}
        self.assertEqual(set(rows), set(self.market.assets) - {"sao-paulo-basket", "ford-motor"})
        for asset, row in rows.items():
            with self.subTest(asset=asset):
                # Every lot is priced at its catalogued opening value in the week of the 1949 bookmark; gold and
                # the currencies stand at the official price of the day.
                opening = self.market.assets[asset].get("initial_points", OFFICIAL_1949.get(asset))
                self.assertAlmostEqual(row["level_points"], opening, places=4)
                self.assertEqual(row["week_starting"], "1949-05-23")
        for asset in ("nyse-basket", "ibm-common"):
            self.assertTrue(rows[asset]["anchor"])
            self.assertEqual(rows[asset]["basis"], "comparable")
            self.assertEqual(rows[asset]["series"], "sec-nyse-composite")
            self.assertIn(rows[asset]["source"], self.market.catalog["sources"])
        self.assertNotIn("sao-paulo-basket", rows)
        self.assertFalse(self.market.listings(date(1968, 2, 1), "sao-paulo-basket"))
        self.assertTrue(self.market.listings(date(1968, 2, 2), "sao-paulo-basket"))

    def test_ibm_per_share_closes_are_restated_for_splits(self):
        from history_path import chain_observations
        printed = {row.end: float(row.value) for row in self.market.observations["ibm-quarter-close"]}
        ratios = {row.end: value / printed[row.end] for row, value, _ in chain_observations(self.market, "ibm-common")
                  if row.series == "ibm-quarter-close"}
        # Six events from 1964 to 1979 make 1.25 x 1.5 x 1.025 x 2 x 1.25 x 4 = 19.21875 shares of one share of 1962.
        self.assertAlmostEqual(ratios[date(1962, 3, 30)] * 19.21875, ratios[date(1986, 12, 31)], places=7)
        self.assertAlmostEqual(ratios[date(1979, 3, 30)] * 4, ratios[date(1979, 6, 29)], places=7)
        broken = dict(self.market.assets["ibm-common"], corporate_actions={"events": []})
        market = MarketData()
        market.assets["ibm-common"] = broken
        with self.assertRaisesRegex(ValueError, "per-share"):
            market.validate_catalog()

    def test_a_week_between_figures_is_marked_interpolated(self):
        row = self.market.baselines(date(1975, 6, 7), "london-basket")[0]
        self.assertEqual((row["basis"], row["anchor"], row["source"]), ("interpolated", False, None))
        self.assertGreater(row["level_points"], 0)

    def test_series_range_preserves_the_original_observation_dates(self):
        path = "/v1/observations?series=sec-nyse-composite"
        status, result = query(self.market, path + "&from=1949-05-21&to=1949-05-28")
        self.assertEqual(status, 200)
        self.assertEqual([row["period_end"] for row in result["data"]], ["1949-05-21", "1949-05-28"])
        self.assertEqual([str(row["value"]) for row in result["data"]], ["117.1", "115.5"])
        self.assertEqual(query(self.market, path + "&from=1950-01-01")[1]["data"], [])
        self.assertEqual(query(self.market, path + "&from=1950-01-01&to=1949-01-01")[0], 400)
        self.assertEqual(query(self.market, "/v1/observations?series=unknown")[0], 404)

    def test_1949_composite_has_all_published_weeks(self):
        rows = self.market.series_history("sec-nyse-composite")
        self.assertEqual(len(rows), 39)
        self.assertEqual((rows[0]["period_end"], rows[-1]["period_end"]), ("1949-04-09", "1949-12-31"))
        self.assertEqual(str(rows[-1]["value"]), "133.9")

    def test_every_figure_names_a_catalogued_source_with_a_link(self):
        sources = self.market.catalog["sources"]
        for series, rows in self.market.observations.items():
            with self.subTest(series=series):
                self.assertTrue(rows, "a catalogued series without figures")
                for row in rows:
                    self.assertTrue(sources[row.source]["url"].startswith("http"))
        for key, asset in self.market.assets.items():
            if asset.get("market_value"):
                self.assertIn(asset["market_value"]["source"], sources, key)

    def test_excluded_figures_stay_out(self):
        for (series, end), reason in self.market.excluded.items():
            self.assertTrue(reason)
            self.assertNotIn(end, [row.end for row in self.market.observations[series]])

    def test_invalid_queries_and_empty_listing(self):
        for path, expected in [
            ("/v1/listings?on=1949-05-15&asset=tokyo-basket", 200),
            ("/v1/listings?on=1949-05-15&asset=unknown", 404),
            ("/v1/listings?on=1945-01-01", 400),
            ("/v1/baselines?week_ending=1949-05-27", 400),
            ("/v1/listings?on=1949-02-30", 400),
            ("/v1/baselines", 400),
            ("/v1/listings?on=1949-05-15&on=1949-05-16", 400),
            ("/v1/catalog?extra=1", 400), ("/missing", 404),
        ]:
            with self.subTest(path=path):
                status, result = query(self.market, path)
                self.assertEqual(status, expected)
                if expected == 200:
                    self.assertEqual(result["data"], [])

    def test_legacy_and_midchunk_upgrade(self):
        # New assets begin at different points in the existing 512-week chunks.
        count = 1026
        first = [0, 0, 0, 511, 513, 514, 1024]
        cells = {"cwic_stock_history_count": str(count)}
        for week in range(count):
            chunk, offset = divmod(week, 512)
            cells[f"cwic_stock_archive_day_{chunk}^{offset}"] = str(date(1949, 5, 27).toordinal() - 1 + 7 * week)
            for slot, start in enumerate(first):
                if week < start:
                    continue
                chunk, offset = divmod(week - start, 512)
                cell = f"{slot}_{chunk}^{offset}"
                cells[f"cwic_stock_archive_close_{cell}"] = str(100 + slot + week)
                cells[f"cwic_stock_archive_return_{cell}"] = "0"
        legacy = weekly_rows(cells)
        self.assertEqual(len(legacy), 3 * count)
        cells.update({f"cwic_stock_archive_first^{i}": str(n) for i, n in enumerate(first)})
        cells["cwic_stock_archive_first^num"] = "5"
        rows = weekly_rows(cells)
        legacy_names = {row[1] for row in legacy[:3]}
        self.assertEqual([row for row in rows if row[1] in legacy_names], legacy)
        cells["cwic_stock_archive_first^num"] = "7"
        expanded = weekly_rows(cells)
        former_names = {row[1] for row in rows}
        self.assertEqual([row for row in expanded if row[1] in former_names], rows)
        for key in ["london-basket", "bombay-basket", "johannesburg-basket", "sao-paulo-basket"]:
            slot, name = self.market.assets[key]["slot"], self.market.assets[key]["name"]
            prices = [int(r[2]) for r in expanded if r[1] == name]
            self.assertEqual(prices, list(range(100 + slot + first[slot], 100 + slot + count)))
        del cells["cwic_stock_archive_close_4_0^0"]
        with self.assertRaises(KeyError):
            weekly_rows(cells)


if __name__ == "__main__":
    unittest.main()
