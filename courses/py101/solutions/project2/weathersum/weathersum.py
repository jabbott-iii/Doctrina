"""Summarize a CSV file of weather-station readings, station by station."""

import argparse
import sys
from datetime import date

import readings


def parse_args():
    """Read the command line, and return its arguments."""
    parser = argparse.ArgumentParser(
        description="Summarize weather-station readings: each station's number of readings, "
        "lowest, highest, and mean temperature, and total rain."
    )
    parser.add_argument("path", help="a CSV file with the header station,date,temp_c,rain_mm")
    parser.add_argument(
        "--from", dest="start", type=date.fromisoformat, metavar="DATE",
        help="leave out readings before DATE, such as 2026-10-01",
    )
    parser.add_argument(
        "--to", dest="end", type=date.fromisoformat, metavar="DATE",
        help="leave out readings after DATE, such as 2026-10-31",
    )
    parser.add_argument(
        "--format", choices=["table", "json"], default="table",
        help="print a table (the default) or JSON",
    )
    parser.add_argument(
        "--station", action="append", metavar="NAME",
        help="summarize only this station; repeat it to name several",
    )
    args = parser.parse_args()
    if args.start is not None and args.end is not None and args.start > args.end:
        parser.error(f"--from {args.start} is later than --to {args.end}")
    return args


def main():
    """Print the summary, and the problems with the file's rows, if any."""
    args = parse_args()
    try:
        rows, problems = readings.read_readings(args.path)
    except OSError as error:
        sys.exit(f"error: {error}")
    except UnicodeDecodeError:
        sys.exit(f"error: {args.path} isn't UTF-8 text")
    except ValueError as error:
        sys.exit(f"error: {args.path}: {error}")
    rows = readings.in_range(rows, args.start, args.end)
    if args.station is not None:
        rows = readings.for_stations(rows, args.station)
    summary = readings.summarize(rows)
    if args.format == "json":
        print(readings.format_json(summary))
    else:
        print(readings.format_table(summary))
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
