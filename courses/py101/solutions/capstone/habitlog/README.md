# habitlog

habitlog keeps track of habits from a terminal, week by week. For each habit, you say on how many
days a week you mean to do it, and you record each day you do. habitlog shows how this week is
going, and your **streak**: how many weeks in a row you have done each habit as often as you
meant to.

## Installing it

You need Python 3.12 or later. habitlog uses only Python's standard library. Clone this
repository, and in a terminal, in its folder, create a virtual environment and install habitlog
into it. On macOS and Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
```

On Windows, run `python -m venv .venv`, then `.venv\Scripts\python -m pip install .`.

The install makes a command, `habitlog`, in the environment: `.venv/bin/habitlog` on macOS and
Linux, and `.venv\Scripts\habitlog` on Windows. Below, `habitlog` stands for that path.
`.venv/bin/python -m habitlog` runs it too.

## Using it

Add your habits, with how many days a week you mean to do each one:

```bash
habitlog add Read --per-week 5
habitlog add Stretch --per-week 3
```

```text
Added Read, 5 days a week.
Added Stretch, 3 days a week.
```

Each day you do a habit, record it. `--on` records an earlier day:

```bash
habitlog done Read
habitlog done Read --on 2026-12-01
```

```text
Done: Read on 2026-12-04.
Done: Read on 2026-12-01.
```

Then see how the week is going. This report comes from Friday, December 4, 2026. This week, Read
was done on three days and Stretch on one; last week, Stretch was done on three days, and Read on
none:

```bash
habitlog report
```

```text
Week of 2026-11-30
Habit    This week  Streak
Read     3 of 5     0 weeks
Stretch  1 of 3     1 week
```

A week runs from Monday to Sunday. This week counts toward a streak once you meet its target;
until then, the streak shows the weeks in a row up to last week.

### Commands

| Command | What it does |
| :- | :- |
| `habitlog add NAME [--per-week N]` | Adds a habit to do on `N` days a week, from 1 to 7 (default 7) |
| `habitlog done NAME [--on DATE]` | Records that you did the habit today, or on `DATE`, such as `2026-12-01` |
| `habitlog report [--on DATE]` | Shows each habit's progress in this week, or in the week that holds `DATE`, and its streak |
| `habitlog remove NAME` | Removes a habit and every day recorded for it |

Before the command, `--db PATH` uses another database file, and `--version` prints habitlog's
version. `habitlog --help`, and `habitlog add --help` for each command, describe the options.

A habit's name is up to 40 characters, and it can't start or end with a space. Put a name with
spaces in quotation marks: `habitlog add "Read 20 pages"`.

### When something goes wrong

habitlog prints a message on standard error that says what was wrong, and stops with an exit
status other than 0:

| Status | When |
| :- | :- |
| 0 | The command worked |
| 1 | The command couldn't be carried out: no habit has that name, a habit has it already, the days a week aren't from 1 to 7, or the database can't be opened |
| 2 | The command line is wrong: an unknown command, a missing name, a date such as `2026-11-31` that doesn't exist, or a `done --on` date later than today |

For example:

```bash
habitlog done Walk
```

```text
habitlog: there is no habit named 'Walk'
```

### Where your data is

habitlog keeps everything in one SQLite database, `.habitlog.sqlite3`, in your home folder. To
back it up, copy that file.

## How it works

[`DESIGN.md`](DESIGN.md) describes habitlog's classes and its database, and why they are built
that way.

## Developing it

The tests and checks need pytest, Ruff, and mypy, pinned in `requirements-dev.txt`. Install them
with habitlog in editable mode, so that changes to the code take effect without installing again:

```bash
.venv/bin/python -m pip install -r requirements-dev.txt -e .
```

Then run the four checks:

```bash
.venv/bin/python -m ruff check
.venv/bin/python -m ruff format --check
.venv/bin/python -m mypy src
.venv/bin/python -m pytest
```

The **Checks** workflow runs the same four on GitHub on every push. [`CHANGELOG.md`](CHANGELOG.md)
lists the changes in each version.

## License

habitlog is under the MIT License: see [`LICENSE`](LICENSE).

## AI tools and help

(A learner's README says here which generative AI tools they used and how, or "none", as the
course's policy asks, and names anyone they discussed the project with. This model was written as
the course's reference for reviewers, so it has no such note.)
