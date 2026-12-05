"""The habitlog command."""

import argparse
import sqlite3
import sys
from datetime import date
from pathlib import Path

from habitlog import __version__
from habitlog.habits import Habit
from habitlog.report import format_report
from habitlog.store import HabitStore, open_store

DEFAULT_DATABASE = Path.home() / ".habitlog.sqlite3"


def build_parser() -> argparse.ArgumentParser:
    """Return the parser for habitlog's command line."""
    parser = argparse.ArgumentParser(
        prog="habitlog", description="Keep track of habits, week by week."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DATABASE,
        metavar="PATH",
        help="the database file (default: .habitlog.sqlite3 in your home folder)",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    add = commands.add_parser("add", help="add a habit")
    add.add_argument("name", help="the habit's name, such as Read")
    add.add_argument(
        "--per-week", type=int, default=7, metavar="N", help="days a week, 1 to 7 (default: 7)"
    )

    done = commands.add_parser("done", help="record that you did a habit")
    done.add_argument("name", help="the habit's name")
    done.add_argument(
        "--on", type=date.fromisoformat, metavar="DATE", help="the day you did it (default: today)"
    )

    report = commands.add_parser("report", help="show each habit's week so far, and its streak")
    report.add_argument(
        "--on",
        type=date.fromisoformat,
        metavar="DATE",
        help="report on the week that holds DATE (default: today)",
    )

    remove = commands.add_parser("remove", help="remove a habit and its record")
    remove.add_argument("name", help="the habit's name")
    return parser


def run(store: HabitStore, args: argparse.Namespace, today: date) -> None:
    """Carry out the command in args on store, and print what happened.

    Raise ValueError or LookupError if the command can't be carried out.
    """
    if args.command == "add":
        store.add(Habit(args.name, args.per_week))
        print(f"Added {args.name}, {args.per_week} days a week.")
    elif args.command == "done":
        day = args.on or today
        if store.check_in(args.name, day):
            print(f"Done: {args.name} on {day}.")
        else:
            print(f"{args.name} was already done on {day}.")
    elif args.command == "report":
        histories = [store.history(habit.name) for habit in store.habits()]
        if histories:
            print(format_report(histories, args.on or today))
        else:
            print("No habits yet. Add one with: habitlog add NAME")
    elif args.command == "remove":
        if not store.remove(args.name):
            raise LookupError(f"there is no habit named {args.name!r}")
        print(f"Removed {args.name} and its record.")


def main(argv: list[str] | None = None) -> int:
    """Run habitlog with the arguments in argv, and return the exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    today = date.today()
    if args.command == "done" and args.on is not None and args.on > today:
        parser.error(f"--on can't be later than today, {today}")
    try:
        with open_store(args.db) as store:
            run(store, args, today)
    except (ValueError, LookupError) as error:
        print(f"habitlog: {error}", file=sys.stderr)
        return 1
    except sqlite3.Error as error:
        print(f"habitlog: can't use the database {args.db}: {error}", file=sys.stderr)
        return 1
    return 0
