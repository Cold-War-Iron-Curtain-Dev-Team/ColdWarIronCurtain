"""Historical inputs shared by the local API and the HOI4 data-pack compiler."""

import csv
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"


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
        self.validate_catalog()
        self.observations = {}
        with (directory / "weekly.csv").open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                week = iso_date(row["week_ending"])
                key = (row["series"], week)
                level, change = Decimal(row["index_level"]), Decimal(row["return_percent"])
                if (week.weekday() != 5 or key in self.observations
                        or row["series"] not in self.catalog["series"]
                        or row["source"] not in self.catalog["sources"]
                        or not level.is_finite() or level <= 0
                        or not change.is_finite() or change < -100):
                    raise ValueError(f"Invalid weekly observation: {key}")
                self.observations[key] = {
                    "series": row["series"], "source": row["source"],
                    "index_level": level, "return_percent": change,
                }

    def validate_catalog(self):
        slots = [asset["slot"] for asset in self.assets.values()]
        if any(type(slot) is not int or slot < 0 for slot in slots) or len(slots) != len(set(slots)):
            raise ValueError("Each underlying asset needs a unique nonnegative game slot.")
        for key, asset in self.assets.items():
            series = set(asset["benchmarks"])
            if "series" in asset:
                series.add(asset["series"])
            if series.difference(self.catalog["series"]):
                raise ValueError(f"Unknown price series for {key}.")
        for listing in self.catalog["listings"]:
            if (listing["asset"] not in self.assets or listing["venue"] not in self.catalog["venues"]
                    or listing["source"] not in self.catalog["sources"]):
                raise ValueError(f"Unknown asset, venue or source in listing: {listing}")
            start = iso_date(listing["from"])
            if "until" in listing and iso_date(listing["until"]) <= start:
                raise ValueError(f"Listing must end after it starts: {listing}")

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
        rows = []
        for (series_id, week), observation in sorted(self.observations.items()):
            if series_id == series and (start is None or start <= week) and (end is None or week <= end):
                rows.append({"week_ending": week.isoformat(), **observation})
        return rows

    def baseline(self, asset, week):
        definition = self.assets[asset]
        # A share price series can take precedence over one or more comparables.
        candidates = ([("direct", definition["series"])] if "series" in definition else [])
        candidates.extend(("comparable", series) for series in definition["benchmarks"])
        for basis, series in candidates:
            observation = self.observations.get((series, week))
            if observation is not None:
                return {"asset": asset, "basis": basis, **observation}
        return {"asset": asset, "basis": "simulation", "series": None, "source": None,
                "index_level": None, "return_percent": None}

    def baselines(self, week, asset=None):
        if week.weekday() != 5:
            raise ValueError("week_ending must be the Saturday labelling the observation week.")
        listings = self.listings(week - timedelta(days=1), asset)
        # Two venues listing the same shares still have one underlying return.
        return [self.baseline(key, week) for key in dict.fromkeys(item["asset"] for item in listings)]
