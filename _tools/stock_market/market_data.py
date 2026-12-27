"""Historical inputs shared by the local API and the HOI4 data-pack compiler."""

import csv
import json
from collections import namedtuple
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
KINDS = ("close", "average")
REFERENCE_KINDS = ("currency", "commodity")
BASES = ("direct", "comparable")

# One published figure. "close" is the value at period_end; "average" covers the whole period.
Observation = namedtuple("Observation", "series start end kind value source")
# A company share that follows its exchange (an asset with "relative" in the catalogue) has two tables of
# hand-read figures, each per share of its own day. A dated close; reading is clear, faint or uncertain.
ShareClose = namedtuple("ShareClose", "asset day value source place printed reading note")
# The lowest and highest sale of one and the same share between two days. Only the volatility of the
# share's own deviation is taken from it (relative_path.py).
ShareRange = namedtuple("ShareRange", "asset year start end low high source note")
READINGS = ("clear", "faint", "uncertain")


def load_catalog(directory=DATA):
    return json.loads((directory / "catalog.json").read_text(encoding="utf-8"))


def iso_date(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Dates must use YYYY-MM-DD.")
    return parsed


class MarketData:
    def __init__(self, directory=DATA):
        self.catalog = load_catalog(directory)
        self.assets = self.catalog["assets"]
        self.coverage_start = iso_date(self.catalog["coverage_start"])
        self.coverage_end = iso_date(self.catalog["coverage_end"])
        self.validate_catalog()
        self.observations = {series: [] for series in self.catalog["series"]}
        # Published figures the catalogue names as faults: kept in the file, not used.
        self.excluded = {(series, iso_date(item["period_end"])): item["reason"]
                         for series, definition in self.catalog["series"].items()
                         for item in definition.get("exclude", [])}
        found = set()
        seen = set()
        with (directory / "observations.csv").open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                start, end = iso_date(row["period_start"]), iso_date(row["period_end"])
                value = Decimal(row["value"])
                key = (row["series"], end)
                definition = self.catalog["series"].get(row["series"])
                if (definition is None or key in seen or start > end
                        or row["kind"] != definition["kind"]
                        or row["source"] not in self.catalog["sources"]
                        or not value.is_finite() or value <= 0):
                    raise ValueError(f"Invalid observation: {key}")
                seen.add(key)
                if key in self.excluded:
                    found.add(key)
                    continue
                self.observations[row["series"]].append(
                    Observation(row["series"], start, end, row["kind"], value, row["source"]))
        if found != set(self.excluded):
            raise ValueError("The catalogue excludes an observation that is not in the data.")
        for rows in self.observations.values():
            rows.sort(key=lambda item: item.end)
            if any(before.end >= after.start for before, after in zip(rows, rows[1:])):
                raise ValueError(f"Overlapping periods in {rows[0].series}.")
        for key, asset in self.assets.items():
            if asset.get("list_from_first_close"):
                from history_path import close_week, week_of
                first = close_week(self.observations[asset["chain"][0]["series"]][0])
                listing = next(row for row in self.catalog["listings"] if row["asset"] == key)
                if min(week_of(iso_date(asset["base_week"])), week_of(iso_date(listing["from"]))) < first:
                    raise ValueError(f"{key} opens before its first published close.")
        # Real growth of an exchange host in history, percent a year: what the campaign's growth is set against.
        self.host_growth = {}
        with (directory / "host_growth.csv").open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                key = (row["host"], int(row["year"]))
                value = Decimal(row["growth_percent"])
                if key in self.host_growth or row["source"] not in self.catalog["sources"] or not value.is_finite():
                    raise ValueError(f"Invalid growth figure: {key}")
                self.host_growth[key] = value
        self.share_closes = {key: [] for key, asset in self.assets.items() if "relative" in asset}
        self.share_ranges = {key: [] for key in self.share_closes}
        with (directory / "share_closes.csv").open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                day, value = iso_date(row["date"]), Decimal(row["value"])
                rows = self.share_closes.get(row["asset"])
                if (rows is None or any(item.day == day for item in rows) or row["reading"] not in READINGS
                        or row["source"] not in self.catalog["sources"] or not value.is_finite() or value <= 0):
                    raise ValueError(f"Invalid share close: {row['asset']} {row['date']}")
                rows.append(ShareClose(row["asset"], day, value, row["source"], row["place"], row["printed"],
                                       row["reading"], row["note"]))
        with (directory / "share_ranges.csv").open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                rows = self.share_ranges.get(row["asset"])
                year, start, end = int(row["year"]), iso_date(row["start"]), iso_date(row["end"])
                low, high = Decimal(row["low"]), Decimal(row["high"])
                if (rows is None or any(item.year == year for item in rows) or not start < end
                        or start.year != year or end.year != year or not 0 < low <= high
                        or row["source"] not in self.catalog["sources"]):
                    raise ValueError(f"Invalid share range: {row['asset']} {row['year']}")
                rows.append(ShareRange(row["asset"], year, start, end, low, high, row["source"], row["note"]))
        for key, rows in self.share_closes.items():
            rows.sort(key=lambda item: item.day)
            self.share_ranges[key].sort(key=lambda item: item.year)
            if not rows or not self.share_ranges[key]:
                raise ValueError(f"{key} follows its exchange but has no close or no range of its own.")
        for listing in self.catalog["listings"]:
            if "until" in listing:
                last = iso_date(listing["until"]) - timedelta(days=1)
                if not self.share_closes.get(listing["asset"]) or self.share_closes[listing["asset"]][-1].day != last:
                    raise ValueError(f"{listing['asset']} ends with the close of its last trading day, {last}.")
        self._paths = {}

    def host(self, asset):
        """The country whose exchange lists an asset. None for a reference price."""
        listing = next(row for row in self.catalog["listings"] if row["asset"] == asset)
        return self.catalog["venues"][listing["venue"]]["host"]

    def hosts(self):
        """Exchange hosts in the order of their first listing's slot: the order the game visits them in."""
        order = {}
        for key, asset in self.assets.items():
            host = self.host(key)
            if host is not None:
                order[host] = min(asset["slot"], order.get(host, asset["slot"]))
        return sorted(order, key=order.get)

    def references(self):
        """Keys of the reference prices (gold and the currencies), by slot. No exchange lists them and no country hosts them."""
        return sorted((key for key, asset in self.assets.items() if "reference" in asset),
                      key=lambda key: self.assets[key]["slot"])

    def validate_reference(self, key, asset):
        """A price set officially and later by the market: official values as dated steps, then published averages."""
        reference, catalog = asset["reference"], self.catalog
        days = [iso_date(item["from"]) for item in reference["official"]] + [iso_date(reference["market_from"])]
        venues = [catalog["venues"].get(row["venue"], {}) for row in catalog["listings"] if row["asset"] == key]
        if ("chain" in asset or asset["currency"] != "usd" or asset["kind"] not in REFERENCE_KINDS
                or catalog["series"].get(reference["series"], {}).get("kind") != "average"
                or days != sorted(set(days)) or days[0] > self.coverage_start
                or iso_date(reference.get("moves_from", reference["market_from"])) < days[-1]
                or reference.get("market_source") not in catalog["sources"]
                or any(item["source"] not in catalog["sources"] or item.get("price", item.get("units_per_usd", 0)) <= 0
                       for item in reference["official"])
                or any(venue.get("host", "") is not None for venue in venues)):
            raise ValueError(f"{key} needs dated official prices, a series of averages after them, sources and no host.")
        if (asset["kind"] == "currency") != ("units" in reference and "issuer" in asset):
            raise ValueError(f"{key}: a currency, and only a currency, names its unit and the country that issues it.")

    def validate_catalog(self):
        catalog = self.catalog
        slots = [asset["slot"] for asset in self.assets.values()]
        if any(type(slot) is not int or slot < 0 for slot in slots) or len(slots) != len(set(slots)):
            raise ValueError("Each underlying asset needs a unique nonnegative game slot.")
        for key, definition in catalog["series"].items():
            if definition.get("kind") not in KINDS:
                raise ValueError(f"Series {key} must be catalogued as a close or an average.")
            if "source" in definition and definition["source"] not in catalog["sources"]:
                raise ValueError(f"Unknown source for series {key}.")
        for key, currency in catalog["currencies"].items():
            if key == "usd":
                continue
            if currency["series"] not in catalog["series"]:
                raise ValueError(f"Unknown exchange-rate series for {key}.")
            days = [iso_date(item["from"]) for item in currency["par_values"]]
            if days != sorted(days) or any(item["source"] not in catalog["sources"] or item["units_per_usd"] <= 0
                                           for item in currency["par_values"]):
                raise ValueError(f"Par values for {key} need dates in order, a source and a positive rate.")
        for key, asset in self.assets.items():
            chain = asset.get("chain", [])
            series = set(asset.get("benchmarks", [])) | {item["series"] for item in chain}
            if "series" in asset:
                series.add(asset["series"])
            if series.difference(catalog["series"]):
                raise ValueError(f"Unknown price series for {key}.")
            if asset["currency"] not in catalog["currencies"]:
                raise ValueError(f"Unknown currency for {key}.")
            named = [iso_date(item["from"]) for item in asset.get("names", [])]
            if named != sorted(named) or any(not item["name"] or item["source"] not in catalog["sources"]
                                             for item in asset.get("names", [])):
                raise ValueError(f"Later names of {key} need dates in order and a source.")
            relative = asset.get("relative")
            if relative is not None:
                # A company share: its level is its exchange's times a ratio (relative_path.py).
                base = self.assets.get(relative.get("base"))
                if (chain or base is None or "relative" in base or base["slot"] >= asset["slot"]
                        or base["currency"] != asset["currency"] or relative.get("volatility_scale", 1) <= 0):
                    raise ValueError(f"{key} needs a base with a path of its own, an earlier slot and its currency, and no chain.")
            elif "reference" in asset:
                self.validate_reference(key, asset)
            elif not chain or any(item["basis"] not in BASES for item in chain):
                raise ValueError(f"{key} needs a chain of series, each direct or comparable.")
            edges = [(iso_date(item.get("from", "0001-01-01")), iso_date(item.get("until", "9999-12-31")))
                     for item in chain]
            if any(start >= end for start, end in edges) or any(a[1] > b[0] for a, b in zip(edges, edges[1:])):
                raise ValueError(f"The chain of {key} must run forward in time without overlap.")
            actions = asset.get("corporate_actions", {}).get("events", [])
            days = [iso_date(event["date"]) for event in actions]
            if days != sorted(days) or any(event["factor"] <= 0 or event["source"] not in catalog["sources"]
                                           for event in actions):
                raise ValueError(f"Corporate actions of {key} need dates in order, a positive factor and a source.")
            if any(item.get("per_share") for item in chain) and not actions:
                raise ValueError(f"{key} restates per-share figures but lists no corporate action.")
            value = asset.get("market_value")
            if value is not None and (value["source"] not in catalog["sources"] or value["usd_billions"] <= 0):
                raise ValueError(f"Market value of {key} needs a source and a positive amount.")
        for key, venue in catalog["venues"].items():
            if venue["host"] is None:
                if venue["fees"] or any("reference" not in self.assets.get(row["asset"], {})
                                        for row in catalog["listings"] if row["venue"] == key):
                    raise ValueError(f"{key} has no host: it charges nothing and lists reference prices only.")
                continue
            days = [iso_date(item["from"]) for item in venue["fees"]]
            if not days or days != sorted(days) or days[0] > self.coverage_start:
                raise ValueError(f"Fees for {key} must start by the coverage date and run in date order.")
            for item in venue["fees"]:
                if any(not 0 <= item[side] <= 10 for side in ("buy_percent", "sell_percent")) or item["status"] not in ("sourced", "provisional"):
                    raise ValueError(f"Invalid fee for {key}.")
                if item["status"] == "sourced" and item.get("source") not in catalog["sources"]:
                    raise ValueError(f"A sourced fee for {key} needs its source.")
        for listing in catalog["listings"]:
            if (listing["asset"] not in self.assets or listing["venue"] not in catalog["venues"]
                    or listing["source"] not in catalog["sources"]):
                raise ValueError(f"Unknown asset, venue or source in listing: {listing}")
            start = iso_date(listing["from"])
            if "until" in listing and iso_date(listing["until"]) <= start:
                raise ValueError(f"Listing must end after it starts: {listing}")
            ending = listing.get("ending")
            if ("until" in listing) != (ending is not None) or ending is not None and (
                    type(ending["paid"]) is not bool or ending["source"] not in catalog["sources"]
                    or not ending["text"] or set("$[]\"") & set(ending["text"])
                    or (iso_date(listing["until"]) - timedelta(days=1)).weekday() > 4):
                raise ValueError(f"A listing that ends needs its last trading day, a weekday, and what became of the share: {listing}")
            relative = self.assets[listing["asset"]].get("relative")
            if relative is not None and not any(
                    row["asset"] == relative["base"] and row["venue"] == listing["venue"] and row["from"] <= listing["from"]
                    for row in catalog["listings"]):
                raise ValueError(f"{listing['asset']} must be listed where its base is, and not before it.")

    def listings(self, on, asset=None):
        if on < self.coverage_start:
            raise ValueError(f"Pilot listing coverage begins on {self.coverage_start}.")
        if asset is not None and asset not in self.assets:
            raise LookupError(f"Unknown asset: {asset}")
        day = on.isoformat()
        return [listing for listing in self.catalog["listings"]
                if (asset is None or listing["asset"] == asset)
                and listing["from"] <= day
                and ("until" not in listing or day < listing["until"])]

    def series_history(self, series, start=None, end=None):
        if series not in self.catalog["series"]:
            raise LookupError(f"Unknown series: {series}")
        if start and end and start > end:
            raise ValueError("from must be on or before to.")
        return [{"series": item.series, "period_start": item.start.isoformat(),
                 "period_end": item.end.isoformat(), "kind": item.kind,
                 "value": item.value, "source": item.source}
                for item in self.observations[series]
                if (start is None or start <= item.end) and (end is None or item.end <= end)]

    def path(self, asset):
        """The calibrated weekly level path of one asset (see history_path.py)."""
        if asset not in self._paths:
            if "relative" in self.assets[asset]:
                from relative_path import build_relative_path
                self._paths[asset] = build_relative_path(self, asset)
            else:
                from history_path import build_path
                self._paths[asset] = build_path(self, asset)
        return self._paths[asset]

    def conversion(self):
        if "treasury-conversion" not in self._paths:
            from history_path import conversion_path
            self._paths["treasury-conversion"] = conversion_path(self)
        return self._paths["treasury-conversion"]

    def baseline(self, asset, week_ending):
        from history_path import week_of
        return {"asset": asset, **self.path(asset).describe(week_of(week_ending))}

    def baselines(self, week_ending, asset=None):
        if week_ending.weekday() != 5:
            raise ValueError("week_ending must be the Saturday labelling the observation week.")
        listings = self.listings(week_ending - timedelta(days=1), asset)
        # Two venues listing the same shares still have one underlying level.
        return [self.baseline(key, week_ending) for key in dict.fromkeys(item["asset"] for item in listings)]
