import json
import unittest
from datetime import date, timedelta
from decimal import Decimal

from api import json_number, query
from build_baselines import OUTPUT, render
from build_catalog import render_catalog
from export_history import weekly_rows
from market_data import MarketData


class MarketApiTest(unittest.TestCase):
    def setUp(self):
        self.market = MarketData()

    def test_reopening(self):
        before = self.market.listings(date(1949, 5, 15))
        after = self.market.listings(date(1949, 5, 16))
        self.assertEqual({row["asset"] for row in before}, set(self.market.assets) - {"tokyo-basket"})
        self.assertEqual({row["asset"] for row in after}, set(self.market.assets))

    def test_saved_portfolio_slot_assignments(self):
        # A slot written by a released catalogue must keep its underlying asset.
        expected = (
            "nyse-basket", "tokyo-basket", "ibm-common", "london-basket",
            "bombay-basket", "johannesburg-basket", "sao-paulo-basket",
        )
        for slot, asset in enumerate(expected):
            with self.subTest(asset=asset):
                self.assertEqual(self.market.assets[asset]["slot"], slot)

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
        for asset in ["tokyo-basket", "london-basket", "bombay-basket", "johannesburg-basket", "sao-paulo-basket"]:
            self.assertIsNone(rows[asset]["return_percent"])
            self.assertEqual(rows[asset]["basis"], "simulation")

    def test_gaps_and_reported_zero(self):
        for week in [date(1949, 4, 2), date(1950, 1, 7)]:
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

    def test_1949_composite_has_all_published_weeks(self):
        rows = self.market.series_history("sec-nyse-composite")
        first = date(1949, 4, 9)
        self.assertEqual([r["week_ending"] for r in rows],
                         [(first + timedelta(weeks=i)).isoformat() for i in range(39)])
        self.assertEqual(rows[-2]["return_percent"], 0)
        self.assertEqual((rows[-1]["index_level"], rows[-1]["return_percent"]),
                         (Decimal("133.9"), Decimal("0.4")))
        self.assertTrue(all(row["source"] in self.market.catalog["sources"] for row in rows))

    def test_shipped_catalog_files(self):
        outputs = dict(render_catalog(self.market, OUTPUT.parents[2]))
        for path, content in outputs.items():
            with self.subTest(path=path):
                self.assertEqual(path.read_bytes().replace(b"\r\n", b"\n"), content)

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
