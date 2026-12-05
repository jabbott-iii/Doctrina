"""Turn habits' histories into a report for the terminal."""

from collections.abc import Sequence
from datetime import date

from habitlog.habits import History, monday_of


def weeks(count: int) -> str:
    """Return count with the word "week" or "weeks", as fits."""
    return f"{count} week" if count == 1 else f"{count} weeks"


def format_report(histories: Sequence[History], today: date) -> str:
    """Return a table of each habit's progress in today's week, and its streak.

    The first line names the week, and the second names the columns. There is no newline at
    the end.
    """
    width = max([len("Habit")] + [len(history.habit.name) for history in histories])
    lines = [f"Week of {monday_of(today)}", f"{'Habit':<{width}}  This week  Streak"]
    for history in histories:
        progress = f"{history.count_in_week(today)} of {history.habit.per_week}"
        streak = weeks(history.streak(today))
        lines.append(f"{history.habit.name:<{width}}  {progress:<9}  {streak}")
    return "\n".join(lines)
