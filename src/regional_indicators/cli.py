import argparse
import csv
import sys
from contextlib import nullcontext

from .analysis import annual_changes
from .data import read_observations
from .output import write_changes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare monthly regional indicators with the same month a year earlier.")
    parser.add_argument("input", help="CSV path or - for standard input")
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--region", help="include only this region")
    parser.add_argument("--indicator", help="include only this indicator")
    args = parser.parse_args(argv)
    try:
        source = nullcontext(sys.stdin) if args.input == "-" else open(args.input, encoding="utf-8-sig", newline="")
        with source as stream:
            records = read_observations(stream)
        if args.region is not None:
            records = [r for r in records if r.region == args.region]
        if args.indicator is not None:
            records = [r for r in records if r.indicator == args.indicator]
        if not records:
            raise ValueError("no observations match the filters")
        write_changes(annual_changes(records), sys.stdout, args.format)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"regional-indicators: {error}", file=sys.stderr)
        return 1
    return 0
