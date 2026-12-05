"""Habits, and the days on which each one was done."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date, timedelta

MAX_NAME_LENGTH = 40


@dataclass(frozen=True)
class Habit:
    """A habit, and on how many days a week to do it.

    Invariant: name is 1 to 40 characters long and doesn't start or end with a space, and
    per_week is a whole number from 1 to 7.
    """

    name: str
    per_week: int = 7

    def __post_init__(self) -> None:
        if not self.name or self.name != self.name.strip():
            raise ValueError(
                f"a habit's name can't be empty or start or end with a space: {self.name!r}"
            )
        if len(self.name) > MAX_NAME_LENGTH:
            raise ValueError(
                f"a habit's name can be at most {MAX_NAME_LENGTH} characters, not {len(self.name)}"
            )
        if type(self.per_week) is not int or not 1 <= self.per_week <= 7:
            raise ValueError(
                f"days a week must be a whole number from 1 to 7, not {self.per_week!r}"
            )


def monday_of(day: date) -> date:
    """Return the Monday of the week, Monday to Sunday, that holds day."""
    return day - timedelta(days=day.weekday())


class History:
    """The days on which one habit was done, each day once, oldest first."""

    def __init__(self, habit: Habit, days: Iterable[date] = ()) -> None:
        self.habit = habit
        self._days = sorted(set(days))

    def __repr__(self) -> str:
        return f"History({self.habit!r}, {len(self)} days)"

    def __len__(self) -> int:
        return len(self._days)

    def __iter__(self) -> Iterator[date]:
        return iter(self._days)

    def count_in_week(self, day: date) -> int:
        """Return on how many days the habit was done in the week that holds day."""
        monday = monday_of(day)
        return sum(1 for done in self._days if monday <= done < monday + timedelta(weeks=1))

    def met_target(self, day: date) -> bool:
        """Return whether the habit was done per_week times in the week that holds day."""
        return self.count_in_week(day) >= self.habit.per_week

    def streak(self, today: date) -> int:
        """Return how many weeks in a row, up to today's, met the target.

        This week counts once it meets the target; until then, the streak ends last week.
        """
        week = today if self.met_target(today) else today - timedelta(weeks=1)
        weeks = 0
        while self.met_target(week):
            weeks += 1
            week -= timedelta(weeks=1)
        return weeks
