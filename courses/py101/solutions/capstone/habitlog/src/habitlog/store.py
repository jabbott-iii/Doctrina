"""Keep habits and the days they were done in an SQLite database."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from habitlog.habits import Habit, History

SCHEMA = """
CREATE TABLE IF NOT EXISTS habits (
    name TEXT PRIMARY KEY,
    per_week INTEGER NOT NULL CHECK (per_week BETWEEN 1 AND 7)
);
CREATE TABLE IF NOT EXISTS check_ins (
    habit TEXT NOT NULL REFERENCES habits (name) ON DELETE CASCADE,
    day TEXT NOT NULL,
    PRIMARY KEY (habit, day)
);
"""


class HabitStore:
    """The habits, and the days each was done, in one SQLite database.

    Open one with open_store, which closes the database when its with block ends.
    """

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.executescript(SCHEMA)

    def add(self, habit: Habit) -> None:
        """Add a habit. Raise ValueError if there is a habit with its name already."""
        if self.get(habit.name) is not None:
            raise ValueError(f"there is a habit named {habit.name!r} already")
        with self._connection:
            self._connection.execute(
                "INSERT INTO habits (name, per_week) VALUES (?, ?)", (habit.name, habit.per_week)
            )

    def get(self, name: str) -> Habit | None:
        """Return the habit with this name, or None if there is none."""
        row = self._connection.execute(
            "SELECT name, per_week FROM habits WHERE name = ?", (name,)
        ).fetchone()
        return None if row is None else Habit(row[0], row[1])

    def habits(self) -> list[Habit]:
        """Return every habit, in alphabetical order of their names."""
        rows = self._connection.execute("SELECT name, per_week FROM habits ORDER BY name")
        return [Habit(name, per_week) for name, per_week in rows]

    def remove(self, name: str) -> bool:
        """Remove a habit and its check-ins, and return whether there was such a habit."""
        with self._connection:
            cursor = self._connection.execute("DELETE FROM habits WHERE name = ?", (name,))
        return cursor.rowcount == 1

    def check_in(self, name: str, day: date) -> bool:
        """Record that a habit was done on day, and return False if that was recorded already.

        Raise LookupError if there is no habit with this name.
        """
        if self.get(name) is None:
            raise LookupError(f"there is no habit named {name!r}")
        with self._connection:
            cursor = self._connection.execute(
                "INSERT OR IGNORE INTO check_ins (habit, day) VALUES (?, ?)",
                (name, day.isoformat()),
            )
        return cursor.rowcount == 1

    def history(self, name: str) -> History:
        """Return the days a habit was done. Raise LookupError if there is no such habit."""
        habit = self.get(name)
        if habit is None:
            raise LookupError(f"there is no habit named {name!r}")
        rows = self._connection.execute("SELECT day FROM check_ins WHERE habit = ?", (name,))
        return History(habit, (date.fromisoformat(day) for (day,) in rows))


@contextmanager
def open_store(path: str | Path) -> Iterator[HabitStore]:
    """Open the database at path, creating it if it doesn't exist, and close it after use."""
    connection = sqlite3.connect(path)
    try:
        yield HabitStore(connection)
    finally:
        connection.close()
