"""Serve the bundled CWIC historical market inputs as JSON on localhost."""

import argparse
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from issuers import issuers
from market_data import MarketData, iso_date

ROUTES = {
    "/v1": (),
    "/v1/catalog": (),
    "/v1/issuers": (),
    "/v1/listings": ("on", "asset"),
    "/v1/baselines": ("week_ending", "asset"),
    "/v1/observations": ("series", "from", "to"),
}


def query(market, target):
    url = urlsplit(target)
    if url.path not in ROUTES:
        return 404, {"error": "Unknown endpoint."}
    try:
        params = parse_qs(url.query, keep_blank_values=True, strict_parsing=True) if url.query else {}
        for key, values in params.items():
            if key not in ROUTES[url.path] or len(values) != 1 or not values[0]:
                raise ValueError(f"Unknown, empty or repeated parameter: {key}")
        if url.path == "/v1":
            data = {"routes": list(ROUTES), "coverage_start": market.catalog["coverage_start"]}
        elif url.path == "/v1/issuers":
            data = issuers()
        elif url.path == "/v1/catalog":
            data = market.catalog
        elif url.path == "/v1/observations":
            if "series" not in params:
                raise ValueError("Supply a series ID from the catalog.")
            start = iso_date(params["from"][0]) if "from" in params else None
            end = iso_date(params["to"][0]) if "to" in params else None
            data = market.series_history(params["series"][0], start, end)
        else:
            field, _ = ROUTES[url.path]
            if field not in params:
                raise ValueError(f"Supply {field} as YYYY-MM-DD.")
            day = iso_date(params[field][0])
            asset = params["asset"][0] if "asset" in params else None
            if url.path == "/v1/listings":
                data = market.listings(day, asset)
            else:
                data = market.baselines(day, asset)
            return 200, {"pack_version": market.catalog["version"], field: day.isoformat(), "data": data}
        return 200, {"pack_version": market.catalog["version"], "data": data}
    except ValueError as error:
        return 400, {"error": str(error)}
    except LookupError as error:
        return 404, {"error": str(error)}


def json_number(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Unsupported JSON value: {value!r}")


class MarketHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, result = query(self.server.market, self.path)
        body = json.dumps(result, default=json_number, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Port must be between 0 and 65535.")
    market = MarketData()
    with ThreadingHTTPServer(("127.0.0.1", args.port), MarketHandler) as server:
        server.market = market
        print(f"CWIC stock market API: http://127.0.0.1:{server.server_port}/v1", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
