---
description: "PY101 Project 2: build a command-line tool that summarizes weather data from a CSV
  file, test it with pytest, run the tests on GitHub, and publish it."
downloads:
  - file: ./make_data.py
    title: "make_data.py: writes the data set"
  - file: ./test_acceptance.py
    title: "test_acceptance.py: the acceptance tests"
  - file: ../../tools/check_project.py
    title: "check_project.py: checks your repository"
---

# Project 2: A command-line data tool

**Objectives:** LO-9.2, LO-9.3, LO-9.5, LO-10.1, LO-10.2, LO-11.1, LO-11.2, LO-11.3, LO-12.2,
LO-12.3, LO-13.1, LO-13.2, LO-13.3, and LO-13.4, and again LO-8.1, LO-8.2, and LO-10.3\
**Prerequisites:** Modules 1–13, and Project 1\
**Time:** about 12 hours, over two weeks

In this project you build `weathersum`, a tool that reads a file of daily weather readings and
prints a summary for each weather station. Unlike Project 1, where you chose the game, everyone
builds the same tool to the same **specification**: an exact description of what it must do,
down to its functions' names and its exit statuses. A specification is what lets other people's
code and tests rely on yours, and here it lets the course's tests check your tool. You write your
own tests too, run them on GitHub on every push, add one feature of your own design, and publish
the result as the second piece of your portfolio.

This is what the finished tool does with the course's data set:

```bash
python weathersum.py readings.csv
```

```text
Station    Readings  Min °C  Max °C  Mean °C  Rain mm
Airport          91     3.8    22.7     13.5    407.3
Harbor           91     4.8    25.0     14.6    300.1
Hilltop          91     0.3    19.0      9.7    363.5
Riverside        91     3.2    23.1     13.2    206.7
```

## The starting files

Download three files, from the links below, from this page's **Downloads** menu (the arrow at the
top of the page), or from the course's repository on GitHub. The website adds a code to each
file's name, such as `make_data-0cdf1ff5….py`; if your browser keeps it, rename the file to the
name shown here.

- [`make_data.py`](./make_data.py) writes `readings.csv`, the data set: 364 readings from four
  made-up stations, one a day from September 1 to November 30, 2026. Run it with
  `python make_data.py`. It writes the same file every time, and prints
  `Wrote readings.csv: 364 readings from 4 stations.`
- [`test_acceptance.py`](./test_acceptance.py) holds the **acceptance tests**: 29 tests that check
  the main points of the specification. Put it in your project's folder and never change it.
- [`check_project.py`](../../tools/check_project.py) checks your repository against much of the
  checklist at the end of this page. Save it next to your project's folder, not inside it.

The data set is under the Creative Commons Attribution 4.0 International license (CC BY 4.0), like
the rest of the course. If your repository includes `readings.csv`, say in your README that it
came from PY101's Project 2, under CC BY 4.0.

Make a second file by hand, `messy.csv`, to see how the tool handles mistakes. Its 10 readings
include seven malformed ones, and line 4 is empty:

```text
station,date,temp_c,rain_mm
Harbor,2026-11-02,8.5,0.0
Hilltop,2026-11-02,4.1,2.4

Harbor,2026-11-03,warm,0.0
Hilltop,2026-11-31,3.9,0.0
Harbor,2026-11-04,9.0
,2026-11-04,5.2,1.0
Hilltop,2026-11-04,75,0.0
Harbor,2026-11-05,7.5,-1.2
Hilltop,2026-11-05,nan,0.0
Harbor,2026-11-06,10.5,3.0
```

## The specification

Build the tool exactly as this section says. Where it leaves a choice to you, such as the wording
of a message, choose what will help the person reading it.

### The input file

The tool reads a CSV file in UTF-8. Its first line is the **header**: the four column names
`station`, `date`, `temp_c`, and `rain_mm`, in that order and in lowercase, with or without spaces
around each name. Every other line is a **row**, one reading:

| Column | What it holds | A good row has |
| :- | :- | :- |
| `station` | The station's name | Any text that isn't empty, such as `Harbor` or `North Ridge` |
| `date` | The day of the reading | A date that `date.fromisoformat` accepts, such as `2026-11-02` |
| `temp_c` | The day's temperature, in degrees Celsius | A number from -90 to 60, ends included |
| `rain_mm` | The day's rain, in millimeters | A number from 0 to 2000, ends included |

- Spaces around a field don't count: ` Harbor ` is the station `Harbor`, and ` 8.5` is 8.5. Two
  station names are the same station only if they match exactly, capitals included.
- A row with more or fewer than four fields is malformed, and so is a row with any field that
  breaks the rules in the table. `float` accepts `nan` and `inf`, which are outside every range.
- An empty line isn't a reading or a problem. The tool skips it.
- Lines are numbered from 1, the header, as an editor numbers them; empty lines count. In
  `messy.csv`, `warm` is on line 5.

### `readings.py`

This module holds the tool's work, as functions that never print, ask for input, or exit. A
**reading** is a dictionary with four keys: `"station"`, a string; `"date"`, a `datetime.date`;
and `"temp_c"` and `"rain_mm"`, floats. For example:

```python
{"station": "Harbor", "date": date(2026, 11, 2), "temp_c": 8.5, "rain_mm": 0.0}
```

It defines these six functions, with these names and parameters. You may add others.

- `parse_row(fields)` takes a list of strings, one row's fields as `csv.reader` gives them, and
  returns the reading. If the row is malformed, it raises `ValueError` with a message that says
  what is wrong and names the column, by its name in the header: `station`, `date`, `temp_c`, or
  `rain_mm`. When the number of fields is wrong, the message says `fields` instead.
- `read_readings(path)` takes a path, as a string or a `Path`, and returns two lists: the readings
  from the good rows, in file order, and the **problems**, one string for each malformed row, in
  file order. Each problem starts with `line N: ` and goes on with the message from `parse_row`,
  such as `line 5: temp_c isn't a number: 'warm'`. If the file's first line isn't the header, an
  empty file included, it raises `ValueError`. If the file can't be read, it lets the exception
  that `open` or reading raised go on to its caller.
- `in_range(readings, start=None, end=None)` returns a new list of the readings dated from `start`
  to `end`, both included, in their order. `None` means no limit at that end.
- `summarize(readings)` returns a dictionary with one entry per station. Each key is the station's
  name, and each value is a dictionary with five keys: `"readings"`, the number of readings; and
  `"min_temp_c"`, `"max_temp_c"`, `"mean_temp_c"`, and `"total_rain_mm"`, unrounded floats.
- `format_table(summary)` takes what `summarize` returns and returns the summary as a table, in
  one string with no newline at the end. Its first line is a header that names the columns.
  After it comes one line per station, in alphabetical order of their names. Each line holds the
  station's name, its number of readings, and its lowest, highest, and mean temperature and total
  rain, in that order, separated by spaces. The four measurements are rounded to one decimal place
  (`f"{value:.1f}"`), and the columns line up.
- `format_json(summary)` returns the same summary as JSON: one object, with each station's name
  as a key and an object with the same five keys as its value. The four measurements are rounded
  to one decimal place with `round(value, 1)`.

### `weathersum.py`

The script reads its command line with `argparse` and uses `readings.py` to do the work. It has
a main guard. Run as `python weathersum.py PATH [options]`, it takes:

- `PATH`: the CSV file to summarize;
- `--from DATE`: leave out readings before `DATE`;
- `--to DATE`: leave out readings after `DATE`;
- `--format table` or `--format json`: print the summary with `format_table` (the default) or
  `format_json`.

It prints the summary of the readings in the date range on standard output. Then it prints each
problem, from every row in the file, dated in the range or not, on standard error, one per line.
It ends with one of these exit statuses:

| Status | When | What it prints |
| :- | :- | :- |
| 0 | Every row was good | The summary, even if no reading falls in the range |
| 1 | Some rows were malformed | The summary of the good rows, then the problems |
| 1 | The file can't be used: it doesn't exist, it's a folder, it isn't UTF-8 text, or its first line isn't the header | One line on standard error that starts with `error:` and says what is wrong; no summary and no traceback |
| 2 | The command line is wrong: no `PATH`, a date `date.fromisoformat` rejects, `--from` later than `--to`, or a format other than `table` or `json` | `argparse`'s usage line and an error message on standard error |

With `messy.csv`, the table covers three readings, Harbor's two and one from Hilltop, and seven
problems follow it. In a terminal, it looks like this:

```text
Station  Readings  Min °C  Max °C  Mean °C  Rain mm
Harbor          2     8.5    10.5      9.5      3.0
Hilltop         1     4.1     4.1      4.1      2.4
line 5: temp_c isn't a number: 'warm'
line 6: date isn't a date such as 2026-11-02: '2026-11-31'
line 7: expected 4 fields, found 3
line 8: station is empty
line 9: temp_c must be from -90.0 to 60.0, not 75
line 10: rain_mm must be from 0.0 to 2000.0, not -1.2
line 11: temp_c must be from -90.0 to 60.0, not nan
```

Your messages may differ, as long as each one says what is wrong and names the column, and your
table's header and spacing may differ too.

## Requirements beyond the specification

### Your tests

- Write tests of your own with pytest, in files of your own: for example, `test_readings.py` for
  the module and `test_weathersum.py` for the command line. Test every function in the
  specification, and the command line, with typical cases, edge cases, and errors.
- Use `parametrize` where several cases share one test, a fixture where several tests share data,
  and `tmp_path` for every file a test writes.
- Test what the specification fixes, not what it leaves to you. A reviewer runs your tests on the
  course's own version of the tool, and on copies of it with bugs planted in them, as Lab 13 did
  with your tests. A test that expects your exact wording of a message fails on the course's
  version, so check that a message names its column, with `match="temp_c"`, not that it reads
  `"temp_c isn't a number"`.
- Write at least one test before the code that makes it pass, and commit the test first, so your
  history shows it. When you find a bug, capture it in a failing test before you fix it, and say
  so in the fix's commit message.
- Don't copy the acceptance tests into your own files. Your tests should find what they don't.

To test the command line, run the script as a separate program with `subprocess.run`, from the
standard library, and check its exit status, its output, and its error output. This test, in
`test_weathersum.py`, checks the missing-file row of the table above:

```python
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).parent / "weathersum.py"


def test_a_missing_file_gives_an_error_and_status_1(tmp_path):
    result = subprocess.run(
        [sys.executable, str(TOOL), str(tmp_path / "missing.csv")],
        capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith("error:")
```

`sys.executable` is the path of the Python running the tests, so the tool runs in the same
environment. `capture_output=True` collects what the program prints instead of showing it, and
`text=True` turns it into strings: `result.stdout` and `result.stderr`. `result.returncode` is the
exit status.

### Your feature

Add one feature of your own design that makes the tool more useful, such as an option that
summarizes only some stations, a summary for each month, a count of rainy days, or another output
format. Document it in the README, and test it in a file of its own, such as `test_feature.py`,
so that your other tests still run on the course's version of the tool, which doesn't have it.
The feature must not change anything the specification fixes: with no new options, the tool
behaves exactly as specified.

### The environment and the workflow

- Work in a virtual environment in the project's folder, `.venv`, as Module 9 showed, and record
  the dependencies in `requirements.txt`, with pytest pinned with `==`.
- Run every test, the acceptance tests included, on every push with a GitHub Actions workflow, as
  Module 13 showed. The latest run on your default branch passes.

### The repository

- The project is a Git repository with at least 10 commits, each one change, with messages that
  follow Module 10's conventions. Its `.gitignore` keeps Python's caches, `.pytest_cache`, and the
  virtual environment out from the first commit on.
- It has a `LICENSE`, as in Project 1, and it is published as a public repository on GitHub.
- Its `README.md` tells a stranger what the tool does, which Python it needs, how to set up the
  environment, the exact command to run it, its options and your feature, the input format, its
  exit statuses, how to run the tests, where the data came from, and its license. It shows at
  least two real runs, with the command and everything the tool printed: one on `readings.csv` and
  one on a file with malformed rows.
- The README ends with a section that says which generative AI tools you used and how, or "none",
  and names anyone you discussed the project with, as the course's
  [policies](../../README.md#policies) ask. For this project, AI tools may explain a concept, an
  error message, or documentation, but not write or fix your code or your tests.

## Hints

<details>
<summary>The option named --from</summary>

`from` is a Python keyword, so `args.from` is a syntax error. Give the option another name for
its value with `dest`: `parser.add_argument("--from", dest="start", ...)` stores it in
`args.start`. `metavar="DATE"` makes `--help` show `--from DATE`.
</details>

<details>
<summary>Dates on the command line</summary>

`type=date.fromisoformat` makes `argparse` convert the option's text to a `date`, and stop with
status 2 if `date.fromisoformat` raises `ValueError`. For `--from` later than `--to`, call
`parser.error`, as Module 9 showed.
</details>

<details>
<summary>Empty lines and line numbers</summary>

`csv.reader` gives an empty list, `[]`, for an empty line. If you number the rows with
`enumerate`, start where the first row after the header sits in the file.
</details>

<details>
<summary>nan</summary>

Every comparison with `nan` is `False`: `nan < -90` and `nan > 60` are both `False`, so a check
written as "reject the value if it's below the lowest or above the highest" lets `nan` through. A
check written as "accept the value only if it's from the lowest to the highest" doesn't.
</details>

<details>
<summary>Which exceptions to catch</summary>

`open` raises `FileNotFoundError` for a missing file, and `IsADirectoryError` (`PermissionError`
on Windows) for a folder; all three are kinds of `OSError`. Reading a file that isn't UTF-8 raises
`UnicodeDecodeError`, which is a kind of `ValueError`. Catch them in `weathersum.py`, where the
tool can say what went wrong and stop with `sys.exit`, and let `readings.py` raise them.
</details>

## Suggested steps

This order commits working, tested code at every step.

1. **Set up** (about 1 hour). Make the project's folder, `git init`, and commit a `.gitignore`.
   Create `.venv`, install pytest, write `requirements.txt`, and commit it. Run `make_data.py`, and
   add `test_acceptance.py`; pytest reports a `ModuleNotFoundError` until `readings.py` exists.
2. **Parse a row** (about 2 hours). Write tests for `parse_row` first, good rows and every kind of
   bad row, then the function. Commit the tests, then the code.
3. **Read a file** (about 1.5 hours). Test `read_readings` with files your tests write in
   `tmp_path`, then write it.
4. **Choose and summarize** (about 1.5 hours). Test and write `in_range`, `summarize`,
   `format_table`, and `format_json`.
5. **The command line** (about 2 hours). Write `weathersum.py`, test it with `subprocess.run`, and
   run it on `readings.csv` and `messy.csv`. Every acceptance test passes now.
6. **The workflow** (about 30 minutes). Add the workflow, push, and read its run in the
   **Actions** tab.
7. **Your feature** (about 1.5 hours). Design it, test it, and build it.
8. **Publish and review** (about 2 hours). Write the README, with real runs, and add the license.
   Run `check_project.py`, work through the checklist, score your project with the rubric, and
   fix what you can.

## Checklist

Run `check_project.py` from your project's folder with your environment's Python, as its first
lines say. On macOS and Linux, that's `.venv/bin/python ../check_project.py`; on Windows,
`.venv\Scripts\python ..\check_project.py`. It checks the items marked "(checked)", and prints
`All 7 checks passed.` when they pass. Check the rest yourself.

- [ ] `readings.py`, `weathersum.py`, `test_acceptance.py`, `requirements.txt`, `.gitignore`,
      `README.md`, `LICENSE`, and your own test files are there. (checked)
- [ ] `requirements.txt` pins pytest. (checked)
- [ ] `.gitignore` covers `__pycache__` and `.venv`, and no generated file was ever committed.
      (checked)
- [ ] `test_acceptance.py` is unchanged. (checked)
- [ ] A workflow runs the tests on every push. (checked) Its latest run passed.
- [ ] The history has at least 10 commits (checked), each one change with a clear message, and
      shows at least one test committed before its code.
- [ ] Every test passes. (checked)
- [ ] `readings.py` never prints, asks for input, or exits; `weathersum.py` has a main guard.
- [ ] Your tests cover typical cases, edge cases, and errors of every function and of the command
      line, with `parametrize`, a fixture, and `tmp_path`, and check only what the specification
      fixes.
- [ ] Your feature is documented, and tested in a file of its own.
- [ ] The README covers everything the requirements list, with two real runs, the data's source,
      and the AI-tools note.
- [ ] The repository is public on GitHub, and following the README in a fresh clone works.

## Rubric

Score each criterion 0, 1, or 2 points, for a total out of 16. A project that scores at least 1
on every criterion meets the project's objectives; a 2 is work you could show an employer as it
is. A reviewer also runs more tests of the specification, and your tests on copies of the tool
with planted bugs, so a self-score can come out higher than the reviewer's.

| Criterion | Not yet (0) | Working (1) | Strong (2) |
| :- | :- | :- | :- |
| 1. Meets the specification (LO-11.1, 11.2, 11.3, 8.1, 8.2) | Some acceptance tests fail | Every acceptance test passes, but the tool breaks a rule they don't test, such as `nan`, empty lines, or a header with spaces | The tool does everything the specification says |
| 2. Errors (LO-12.2, 12.3) | A bad row or a bad file stops the tool with a traceback | No traceback, but some messages don't say what was wrong, or an exit status is wrong | Every message says what was wrong and where, every exit status is right, and each `try` catches only the exceptions its block can recover from |
| 3. Modules (LO-9.2) | One file does everything, or importing a module runs the tool | `readings.py` and `weathersum.py` are separate, but some functions in `readings.py` print or exit | `readings.py` holds small functions that return values or raise exceptions; `weathersum.py` only reads the command line, prints, and exits |
| 4. Command line (LO-9.3) | No `argparse`, or a bad option gives a traceback | Every option works, but a bad value ends with the wrong status or an unclear message | Every option has help text, and every bad value ends with a clear message and status 2 |
| 5. Your tests (LO-13.1, 13.2, 13.3) | No tests of your own, or tests that don't check results | Tests of every function, but few edge cases or errors, or tests that fail on the course's version of the tool | Typical cases, edge cases, and errors of every function and of the command line, with `parametrize`, fixtures, and `tmp_path`; they find most of the planted bugs |
| 6. Environment and workflow (LO-9.5, 13.4) | No `requirements.txt` or no workflow | A workflow that runs, but fails, or doesn't run the tests on every push, or pytest isn't pinned | Pinned requirements, a README that sets up the environment, and a workflow whose latest run passes |
| 7. History (LO-10.1, 10.2, 13.3) | Fewer than 10 commits, vague messages, or generated files committed | At least 10 commits, but some hold several changes, or no test comes before its code | At least 10 commits, each one change with a clear message, nothing generated ever committed, and tests committed before their code |
| 8. Feature and README (LO-13.1, 10.3) | No feature of your own, or no README | A feature without tests or documentation, or a README a stranger couldn't follow | A useful feature, tested and documented, and a README with which a stranger can set up, run, and test the tool, with real runs, the data's source, the license, and the AI-tools note |

## When you're done

Share your repository's address with anyone you like: a mentor who can review it against the
rubric, or an employer. Then go on to Module 14.
