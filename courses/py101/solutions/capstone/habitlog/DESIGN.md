# habitlog's design

habitlog keeps track of habits from a terminal, week by week. It is for anyone who wants to build
a habit without a phone app or an account: their data stays in one file on their own computer.

## How it is used

```text
habitlog add Read --per-week 5      Added Read, 5 days a week.
habitlog done Read                  Done: Read on 2026-12-04.
habitlog report                     A table: each habit, its days this week, and its streak
habitlog remove Read                Removed Read and its record.
```

A **streak** is the number of weeks in a row in which a habit was done as often as its target.
It is counted in weeks, not days, because a habit meant for three days a week would otherwise
never have a streak longer than three days.

## The data

habitlog keeps its data in SQLite, in one file, `.habitlog.sqlite3` in the user's home folder.
A database, rather than a JSON file, lets each command change only the rows it needs, and lets
the database itself refuse bad data: a second habit with the same name, a target outside 1 to
7, or the same day recorded twice.

```sql
CREATE TABLE habits (
    name TEXT PRIMARY KEY,
    per_week INTEGER NOT NULL CHECK (per_week BETWEEN 1 AND 7)
);
CREATE TABLE check_ins (
    habit TEXT NOT NULL REFERENCES habits (name) ON DELETE CASCADE,
    day TEXT NOT NULL,
    PRIMARY KEY (habit, day)
);
```

Each row of `check_ins` is a **check-in**: one day on which one habit was done. Days are stored
as text such as `2026-12-04`, which sorts in date order. `ON DELETE CASCADE` removes a habit's
check-ins with it. Every query passes its values as placeholders.

## The classes

| Class | Module | Its job | Its invariant |
| :- | :- | :- | :- |
| `Habit` | `habits.py` | A habit's name and target, checked when it is made | The name is 1 to 40 characters, with no space at either end, and `per_week` is a whole number from 1 to 7 |
| `History` | `habits.py` | The days one habit was done, and what they add up to: this week's count, whether the target was met, and the streak | Each day appears once, oldest first |
| `HabitStore` | `store.py` | Reads and writes habits and check-ins in the database, and turns rows into `Habit` and `History` objects | Every habit in the database is a valid `Habit` |

`Habit` is a frozen dataclass, so it is compared and printed by its fields, and it can't be
changed after its checks have run. `History` is an ordinary class with `__len__` and `__iter__`,
so it works with `len` and in a `for` loop, as a list does, but it offers no way to add a day
twice or out of order. `open_store`, a context manager, opens a `HabitStore` and closes its
database at the end of a `with` block, even if the block raises an exception.

The rest is functions: `report.py` turns a list of `History` objects into a table, and `cli.py`
reads the command line, calls the store, and prints. Only `cli.py` prints, so every other module
can be tested by calling it and checking what it returns.

## Composition, not inheritance

- A `History` **has** a `Habit`. It isn't a kind of habit: it can't be added to the database in
  a habit's place, and a habit doesn't need to know the days it was done.
- A `HabitStore` **has** a database connection. Inheriting from `sqlite3.Connection` would give
  the store every one of the connection's methods, so any code could run any SQL on it and
  bypass the checks in `add` and `check_in`. With composition, the store offers only the six
  methods habitlog needs.
- `History` could inherit from `list`, to get `len`, indexing, and iteration for free. But then
  `append` and `extend` would add days without removing duplicates or keeping the order, so
  `History` keeps a list instead, and offers only what keeps its invariant.

No class in habitlog is a kind of another, so it uses no inheritance.

## Not in version 1.0.0

- Habits that repeat other than weekly, such as monthly.
- Undoing a check-in. To correct one, remove the habit and add it again.
- Renaming a habit.
- Reminders or notifications: habitlog does something only when it is run.
