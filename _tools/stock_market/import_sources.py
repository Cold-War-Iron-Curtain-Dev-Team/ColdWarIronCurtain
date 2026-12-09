"""Rebuild data/observations.csv from the public source files named in the catalogue.

Usage, from the repository root:
    py -3.9 _tools/stock_market/import_sources.py <folder with the downloads>

The downloads folder holds one sub-folder per file, as listed in IMPORTS below.
Each file comes from the "download" address of its source in data/catalog.json.
Hand-read figures live in data/transcribed.csv and are copied through unchanged.
The raw downloads are not part of the repository; data/source_files.json records
their size and SHA-256 so a later import can be compared with this one.
"""

import argparse
import calendar
import csv
import hashlib
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from market_data import DATA, load_catalog


FIRST, LAST = date(1948, 1, 1), date(1992, 12, 31)
COLUMNS = ("series", "period_start", "period_end", "kind", "value", "source")
# Ipeadata publishes the exchange rate in reais. One real is 2.75e15 pre-1967 cruzeiros.
REAIS_TO_OLD_CRUZEIROS = 2.75e15

# series id -> (reader, relative file, reader argument)
IMPORTS = {
    "ibm-weekly-1959": ("ibm_weekly", "ibm_ir/ibm-stock1.txt", "ibm_ir/nyse-session-dates.json"),
    "ibm-monthly-close": ("ibm", "ibm_ir/IBM_1962_1992.json", None),
    "bea-gdp-deflator": ("fred", "fred_GDPDEF/GDPDEF.csv", 3),
    "bea-gdp-nominal": ("fred", "fred_GDPA/GDPA.csv", 12),
    "nber-us-all-common": ("fred", "fred_M1125AUSM343NNBR/M1125AUSM343NNBR.csv", 1),
    "oecd-usa-share": ("fred", "fred_SPASTT01USM661N/SPASTT01USM661N.csv", 1),
    "oecd-gbr-share": ("fred", "fred_SPASTT01GBM661N/SPASTT01GBM661N.csv", 1),
    "oecd-ind-share": ("fred", "fred_SPASTT01INM661N/SPASTT01INM661N.csv", 1),
    "oecd-zaf-share": ("fred", "fred_SPASTT01ZAM661N/SPASTT01ZAM661N.csv", 1),
    "boe-uk-share": ("fred", "fred_SPPUKQ/SPPUKQ.csv", 3),
    "oecd-fx-gbp": ("fred", "fred_CCUSMA02GBM618N/CCUSMA02GBM618N.csv", 1),
    "oecd-fx-jpy": ("fred", "fred_CCUSMA02JPM618N/CCUSMA02JPM618N.csv", 1),
    "oecd-fx-inr": ("fred", "fred_CCUSMA02INM618N/CCUSMA02INM618N.csv", 1),
    "oecd-fx-zar": ("fred", "fred_CCUSMA02ZAM618N/CCUSMA02ZAM618N.csv", 1),
    "imf-usa-share": ("imf", "imf_mfs_fmp/MFS_FMP_EQTS_M.csv", "USA"),
    "imf-jpn-share": ("imf", "imf_mfs_fmp/MFS_FMP_EQTS_M.csv", "JPN"),
    "ipea-ibovespa": ("ipea_change", "ipeadata_GM12_IBVSP12/ValoresSerie_GM12_IBVSP12.json", None),
    "ipea-fx-brl": ("ipea_level", "ipeadata_BM12_ERV12/ValoresSerie_BM12_ERV12.json", REAIS_TO_OLD_CRUZEIROS),
}


def period(year, month, months):
    """First and last day of a period of whole months."""
    end_month = month + months - 1
    end_year = year + (end_month - 1) // 12
    end_month = (end_month - 1) % 12 + 1
    return date(year, month, 1), date(end_year, end_month, calendar.monthrange(end_year, end_month)[1])


def number(value):
    """Nine significant digits, without exponent notation or trailing zeros."""
    text = format(Decimal(f"{value:.8e}"), "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def read_fred(path, months):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        for day, value in reader:
            if value in ("", "."):
                continue
            start = date.fromisoformat(day)
            yield (*period(start.year, start.month, months), "average", number(float(value)))


def read_imf(path, country):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if (row["COUNTRY"], row["INDICATOR"], row["TYPE_OF_TRANSFORMATION"]) != (country, "EQTS", "PA_IX"):
                continue
            year, month = row["TIME_PERIOD"].split("-M")
            yield (*period(int(year), int(month), 1), "average", number(float(row["OBS_VALUE"])))


def ipea_rows(path):
    for row in json.loads(path.read_text(encoding="utf-8"))["value"]:
        if row["VALVALOR"] is not None:
            yield int(row["VALDATA"][:4]), int(row["VALDATA"][5:7]), float(row["VALVALOR"])


def read_ipea_level(path, factor):
    for year, month, value in ipea_rows(path):
        yield (*period(year, month, 1), "average", number(value * factor))


def read_ipea_change(path, _):
    """Chain monthly percentage changes into a month-end level. The month before the first change is 100."""
    rows = sorted(ipea_rows(path))
    year, month, _ = rows[0]
    before = period(year - (month == 1), (month - 2) % 12 + 1, 1)
    level = 100.0
    yield (*before, "close", number(level))
    expected = (year, month)
    for year, month, change in rows:
        if (year, month) != expected:
            raise ValueError(f"The monthly change series has a gap before {year}-{month:02d}.")
        level *= 1 + change / 100
        yield (*period(year, month, 1), "close", number(level))
        expected = (year + (month == 12), month % 12 + 1)


def read_ibm(path, _):
    result = json.loads(path.read_bytes())["chart"]["result"][0]
    if result["meta"]["symbol"] != "IBM" or result["meta"]["currency"] != "USD":
        raise ValueError("Expected IBM common shares quoted in USD.")
    closes = result["indicators"]["quote"][0]["close"]
    stamps = result["timestamp"]
    if len(stamps) != len(closes) or len(stamps) != 31 * 12:
        raise ValueError("IBM needs one month-end close from January 1962 through December 1992.")
    for i, (stamp, value) in enumerate(zip(stamps, closes)):
        month = date(1970, 1, 1) + timedelta(days=stamp // 86400)
        if month != date(1962 + i // 12, i % 12 + 1, 1) or value is None or value <= 0:
            raise ValueError(f"Missing IBM close at {month}.")
        yield (*period(month.year, month.month, 1), "close", number(value))


def read_ibm_weekly(path, calendar_name):
    session_file = path.parent.parent / calendar_name
    calendar = json.loads(session_file.read_bytes())["chart"]["result"][0]
    prices = path.read_text(encoding="ascii").split()
    sessions = [date(1970, 1, 1) + timedelta(days=t // 86400) for t in calendar["timestamp"]]
    days = [d for d in sessions if date(1959, 6, 29) <= d <= date(1960, 6, 30)]
    if calendar["meta"]["symbol"] != "^GSPC" or len(days) != len(prices) or len(days) != 255:
        raise ValueError("IBM 1959-60 sessions do not match the 255 published prices.")
    last = {}
    for day, price in zip(days, prices):
        last[day.isocalendar()[:2]] = (day, price)
    for day, price in last.values():
        yield day, day, "close", price


READERS = {"ibm_weekly": read_ibm_weekly, "ibm": read_ibm, "fred": read_fred, "imf": read_imf, "ipea_level": read_ipea_level, "ipea_change": read_ipea_change}


def collect(downloads, catalog):
    rows, files = [], {}
    with (DATA / "transcribed.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            rows.append(tuple(row[column] for column in COLUMNS))
    for series, (reader, relative, argument) in IMPORTS.items():
        path = downloads / relative
        source = catalog["series"][series]["source"]
        if catalog["series"][series]["kind"] not in ("average", "close") or source not in catalog["sources"]:
            raise ValueError(f"Incomplete catalogue entry for {series}.")
        content = path.read_bytes()
        files[relative] = {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        count = 0
        for start, end, kind, value in READERS[reader](path, argument):
            if kind != catalog["series"][series]["kind"]:
                raise ValueError(f"{series} is catalogued as {catalog['series'][series]['kind']}.")
            if (date(1947, 1, 1) if series.startswith("bea-") else FIRST) <= start and end <= LAST:
                rows.append((series, start.isoformat(), end.isoformat(), kind, value, source))
                count += 1
        if not count:
            raise ValueError(f"No observations read for {series}.")
    calendar = IMPORTS["ibm-weekly-1959"][2]
    content = (downloads / calendar).read_bytes()
    files[calendar] = {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    return sorted(rows, key=lambda row: (row[0], row[2])), files


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("downloads", type=Path)
    args = parser.parse_args()
    rows, files = collect(args.downloads, load_catalog())
    with (DATA / "observations.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    (DATA / "source_files.json").write_bytes((json.dumps(files, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(f"{len(rows)} observations in {len({row[0] for row in rows})} series from {len(files)} files.")


if __name__ == "__main__":
    main()
