import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.service_store import get_dashboard_snapshot, get_failed_cases


def main():
    parser = argparse.ArgumentParser(description="P3 ops dashboard report")
    parser.add_argument("--days", type=int, default=7, help="lookback window days")
    parser.add_argument("--failed-limit", type=int, default=10, help="number of failed cases")
    args = parser.parse_args()

    snapshot = get_dashboard_snapshot(days=args.days)
    failed = get_failed_cases(limit=args.failed_limit)

    print("=== P3 Dashboard Snapshot ===")
    print(json.dumps(snapshot, ensure_ascii=False, indent=2, default=str))
    print("\n=== Failed Cases ===")
    print(json.dumps(failed, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
