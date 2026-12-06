"""Export the same weekly stock-market records shown in a CWIC campaign.

Read an HOI4 text save created with save_as_binary=no. UTF-8 CSV goes to stdout.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys
from market_data import load_catalog


WEEKS_PER_CHUNK = 512
# The original unversioned save format predates per-asset archive start weeks.
PILOT_SLOT_COUNT = 3
WEEK_COUNT = "cwic_stock_history_count"
ARCHIVE_PREFIX = "cwic_stock_archive_"


def read_archive(save_path: Path) -> dict[str, str]:
    """Extract the market fields from the global variable store."""
    with save_path.open(encoding="utf-8-sig", errors="replace") as save:
        if save.readline().strip() != "HOI4txt":
            raise ValueError("Expected an HOI4 text save created with save_as_binary=no.")

        for line in save:
            if line.rstrip() == "variables={":
                break
        else:
            raise ValueError("The save has no global variable store.")

        values = {}
        for line in save:
            if line.rstrip() == "}":
                return values
            field = line.strip()
            if field.startswith((ARCHIVE_PREFIX, WEEK_COUNT + "=")):
                key, separator, value = field.partition("=")
                if separator:
                    values[key] = value
        raise ValueError("The global variable store is incomplete.")


def weekly_rows(values: dict[str, str]) -> list[tuple[str, str, str, str]]:
    """Read completed weeks in campaign order, omitting assets with no record."""
    if WEEK_COUNT not in values:
        raise ValueError("The save contains no CWIC stock-market archive.")

    count = Decimal(values[WEEK_COUNT])
    recorded_days = sum(
        key.startswith(ARCHIVE_PREFIX + "day_") and not key.endswith("^num")
        for key in values
    )
    if count != recorded_days:
        raise ValueError("The weekly archive count does not match the saved closing dates.")

    catalog = load_catalog()
    assets = sorted(catalog["assets"].values(), key=lambda asset: asset["slot"])
    versioned = "cwic_stock_archive_first^num" in values
    size = Decimal(values["cwic_stock_archive_first^num"]) if versioned else Decimal(PILOT_SLOT_COUNT)
    if not size.is_finite() or size != size.to_integral_value() or not PILOT_SLOT_COUNT <= size <= len(assets):
        raise ValueError("Unsupported number of archived market slots.")
    first_weeks = []
    for asset in assets[:int(size)]:
        slot = asset["slot"]
        first = Decimal(values[f"cwic_stock_archive_first^{slot}"]) if versioned else Decimal(0)
        if not first.is_finite() or first != first.to_integral_value() or not 0 <= first <= count:
            raise ValueError(f"Invalid first archive week for slot {slot}.")
        first_weeks.append((slot, asset["name"], int(first)))

    rows = []
    for index in range(recorded_days):
        chunk, offset = divmod(index, WEEKS_PER_CHUNK)
        suffix = f"{chunk}^{offset}"
        closing_day = Decimal(values[f"{ARCHIVE_PREFIX}day_{suffix}"])
        if closing_day != closing_day.to_integral_value():
            raise ValueError(f"Week {index + 1} has an invalid closing date.")
        closing_date = date.fromordinal(int(closing_day) + 1).isoformat()

        for asset_id, asset, first in first_weeks:
            if index < first:
                continue
            asset_chunk, asset_offset = divmod(index - first, WEEKS_PER_CHUNK)
            cell = f"{asset_id}_{asset_chunk}^{asset_offset}"
            closing_price = Decimal(values[f"{ARCHIVE_PREFIX}close_{cell}"])
            if closing_price > 0:
                weekly_return = Decimal(values[f"{ARCHIVE_PREFIX}return_{cell}"])
                rows.append((closing_date, asset, format(closing_price, "f"), format(weekly_return, "f")))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save", type=Path, help="CWIC text .hoi4 save")
    args = parser.parse_args()
    try:
        rows = weekly_rows(read_archive(args.save))
    except (OSError, ValueError, InvalidOperation) as error:
        parser.error(str(error))
    except KeyError as error:
        parser.error(f"The market archive is missing {error.args[0]}.")

    sys.stdout.reconfigure(encoding="utf-8")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("week_closed", "asset", "closing_price_millions", "weekly_return_percent"))
    writer.writerows(rows)


if __name__ == "__main__":
    main()
