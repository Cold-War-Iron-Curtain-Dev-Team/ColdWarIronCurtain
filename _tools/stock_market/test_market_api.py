import json
import unittest
from datetime import date
from decimal import Decimal

from api import json_number, query
from build_baselines import OUTPUT, render
from market_data import MarketData


class MarketApiTest(unittest.TestCase):
    def setUp(self):
        self.market = MarketData()

    def test_reopening(self):
        before = self.market.listings(date(1949, 5, 15))
        after = self.market.listings(date(1949, 5, 16))
        self.assertEqual({row["asset"] for row in before}, {"nyse-basket", "ibm-common"})
        self.assertEqual({row["asset"] for row in after}, {"nyse-basket", "ibm-common", "tokyo-basket"})

    def test_rejects_an_ambiguous_game_slot(self):
        self.market.assets["ibm-common"]["slot"] = self.market.assets["nyse-basket"]["slot"]
        with self.assertRaisesRegex(ValueError, "unique"):
            self.market.validate_catalog()

    def test_discovery_and_catalog_without_query_string(self):
        status, result = query(self.market, "/v1")
        self.assertEqual(status, 200)
        self.assertIn("/v1/catalog", result["data"]["routes"])
        status, result = query(self.market, "/v1/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(result["data"]["assets"]["ibm-common"]["slot"], 2)

    def test_bookmark_week_and_missing_data(self):
        status, result = query(self.market, "/v1/baselines?week_ending=1949-05-28")
        self.assertEqual(status, 200)
        rows = {row["asset"]: row for row in json.loads(json.dumps(result, default=json_number))["data"]}
        for asset in ["nyse-basket", "ibm-common"]:
            self.assertEqual(rows[asset]["basis"], "comparable")
            self.assertEqual(rows[asset]["index_level"], 115.5)
            self.assertEqual(rows[asset]["return_percent"], -1.4)
            self.assertIn(rows[asset]["source"], self.market.catalog["sources"])
        self.assertIsNone(rows["tokyo-basket"]["return_percent"])
        self.assertEqual(rows["tokyo-basket"]["basis"], "simulation")

    def test_gaps_and_reported_zero(self):
        for week in [date(1949, 4, 2), date(1949, 7, 9)]:
            self.assertIsNone(self.market.baselines(week, "nyse-basket")[0]["return_percent"])
        self.assertEqual(self.market.baselines(date(1949, 4, 16), "nyse-basket")[0]["return_percent"], 0)

    def test_series_range_preserves_the_original_observation_dates(self):
        path = "/v1/observations?series=sec-nyse-composite"
        status, result = query(self.market, path + "&from=1949-05-21&to=1949-05-28")
        self.assertEqual(status, 200)
        self.assertEqual([row["week_ending"] for row in result["data"]], ["1949-05-21", "1949-05-28"])
        self.assertEqual(query(self.market, path + "&from=1950-01-01")[1]["data"], [])
        self.assertEqual(query(self.market, path + "&from=1950-01-01&to=1949-01-01")[0], 400)
        self.assertEqual(query(self.market, "/v1/observations?series=unknown")[0], 404)

    def test_direct_observation_precedes_comparable_and_cross_listing_counts_once(self):
        week = date(1949, 5, 28)
        self.market.assets["ibm-common"]["series"] = "ibm-test"
        self.market.observations["ibm-test", week] = {
            "series": "ibm-test", "source": "fixture", "index_level": Decimal("101"),
            "return_percent": Decimal("1"),
        }
        self.market.catalog["listings"].append({"asset": "ibm-common", "venue": "tokyo", "from": "1949-05-16"})
        rows = self.market.baselines(week, "ibm-common")
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["basis"], rows[0]["return_percent"]), ("direct", 1))
        self.assertEqual(self.market.baselines(date(1949, 6, 4), "ibm-common")[0]["basis"], "comparable")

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

    def test_compiled_bookmark_rate_and_shipped_file(self):
        script = render(self.market)
        self.assertEqual(script, OUTPUT.read_text(encoding="utf-8"))
        week = script.split("# Week ending 1949-05-28\n", 1)[1].split("# Week ending", 1)[0]
        monday = date(1949, 5, 23).toordinal() - 1
        self.assertIn(f"cwic_stock_week_monday = {monday} ", week)
        self.assertIn("cwic_stock_close_rate = 98.6 ", week)
        self.assertIn("cwic_stock_asset = 0 ", week)
        self.assertIn("cwic_stock_asset = 2 ", week)
        self.assertNotIn("cwic_stock_asset = 1 ", week)


if __name__ == "__main__":
    unittest.main()
