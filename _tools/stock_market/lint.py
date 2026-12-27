"""Check the stock market Python tools and shipped content without rebuilding the mod."""

import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    # Include the rules used in the initial pass even on machines with a narrower default selection.
    ruff = subprocess.run([
        sys.executable, "-B", "-m", "ruff", "check", "--no-cache", "--no-fix", "--target-version", "py39",
        "--extend-select", "E4,E7,E9,F,I001,B023,C408,ISC004,RUF012,RUF059,RUF100,UP031,FURB167,SIM114,SIM905",
        str(HERE),
    ], check=False)
    suite = unittest.defaultTestLoader.loadTestsFromNames([
        "test_engine.ShippedFiles", "test_content_api", "test_finance_screen", "test_ipo",
    ])
    result = unittest.TextTestRunner().run(suite)
    if ruff.returncode:
        print("Stock market lint failed. See the Ruff output above.", file=sys.stderr)
        return ruff.returncode
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
