"""Command-line entry point: `dallas-decides`"""

import argparse
import logging
import sys
from datetime import date

from .config import Config
from .fetcher import CouncilVoteFetcher
from .storage import save_csv, upsert_parquet

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="Fetch Dallas City Council voting data")
    sub = parser.add_subparsers(dest="command", required=True)

    fetch_p = sub.add_parser("fetch", help="Fetch votes and save locally")
    fetch_p.add_argument(
        "--mode",
        choices=["weekly", "full"],
        default="weekly",
        help="'weekly' fetches the last 7 days; 'full' fetches the entire dataset",
    )
    fetch_p.add_argument(
        "--date-column",
        default="meeting_date",
        help="Socrata column name containing the vote/meeting date",
    )
    fetch_p.add_argument(
        "--format",
        dest="fmt",
        choices=["csv", "parquet"],
        default="csv",
        help="Output format",
    )

    args = parser.parse_args(argv)

    try:
        config = Config()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        sys.exit(1)

    with CouncilVoteFetcher(config) as fetcher:
        if args.mode == "weekly":
            df = fetcher.fetch_last_week(date_column=args.date_column)
        else:
            df = fetcher.fetch_all()

    if df.empty:
        print("No records returned.")
        return

    if args.fmt == "parquet":
        path = upsert_parquet(df, config.data_dir)
    else:
        label = f"{date.today().isoformat()}_{args.mode}"
        path = save_csv(df, config.data_dir, label=label)

    print(f"Saved {len(df)} records to {path}")


if __name__ == "__main__":
    main()
