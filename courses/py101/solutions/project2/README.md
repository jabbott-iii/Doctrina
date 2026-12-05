# Project 2: model solution, hidden tests, and review notes

These files support reviewing the Project 2 brief (`assignments/project2/project2.md`). They are
for reviewers and mentors, and the coursework never links to them.

| File | What it is |
| :- | :- |
| `weathersum/` | A model project, as a learner's repository would hold it, with `--station` as its own feature |
| `test_hidden.py` | 56 tests of the specification that the published acceptance tests leave out |
| `broken.py` | Nine planted bugs, each a one-line change to a copy of the model |
| `../../tools/grade_project.py` | Runs all of the above on a learner's project, and prints a report |

`tools/check_project.py`, which learners download from the brief, runs the repository checks;
`grade_project.py` reuses them.

## What was checked

On Python 3.12.3 and 3.15.2, with pytest 9.2.0:

- The model passes the 29 acceptance tests, the 56 hidden tests, and its own 37 tests.
- `make_data.py` writes the same `readings.csv` on both versions (SHA-256
  `56b131cd…6c001da4`), and the outputs in the brief and in the model's README are real runs of
  the model on it and on `messy.csv`, captured in a terminal, so that the problems on standard
  error follow the table, as a learner sees them.
- Each planted bug breaks something the specification states. The acceptance and hidden tests
  together catch all nine; the acceptance tests alone miss two, "reports an empty line as a
  problem" and "accepts nan", which only a careful reading of the specification finds.
- The model's own tests catch all nine planted bugs. A project whose only tests are three
  `parse_row` checks catches none, and the report names each one it missed.

## Running the review

1. Read the learner's code first: `grade_project.py` runs it and its tests, and a test can do
   anything a program can. If in doubt, run the review in a throwaway container or virtual
   machine.
2. Clone the repository, and run the grader from Doctrina's root with the notebook environment:

   ```bash
   .venv/bin/python courses/py101/tools/grade_project.py path/to/clone
   ```

   It takes about 30 seconds: it runs pytest 12 times.
3. Open the repository on GitHub: the **Actions** tab for the latest run on the default branch,
   and the README as a stranger sees it.
4. Score each criterion with the brief's rubric, using the notes below.

The report for the model looks like this, with the history it lists cut short here:

```text
Project 2 report for model

1. The specification
   Acceptance tests: 29 of 29 pass
   Hidden tests: 56 of 56 pass
2. The learner's own tests (test_feature.py, test_readings.py, test_weathersum.py)
   On the model solution: 37 of 37 pass
   Planted bugs caught: 9 of 9
3. The repository
   ok    Every file the brief asks for is there, with at least one test file of your own.
         your tests: test_feature.py, test_readings.py, test_weathersum.py
```

## Scoring notes

- **1. Meets the specification.** Any failed acceptance test scores 0. With every acceptance
  test passing, 1 to 3 failed hidden tests about one rule (such as the three `nan` and `inf`
  cases) score 1; a 2 needs every hidden test to pass, or a failure the reviewer traces to a fault
  in the test rather than the tool. Read each failed test's name: they say which rule broke.
- **2. Errors.** Run the tool on `messy.csv`, a missing file, a folder, and a file saved as Latin-1;
  the acceptance and hidden tests try the last three. A traceback for any of them scores 0. Look at
  each `try`: one that wraps the whole of `main`, or catches `Exception`, scores 1 at most, because
  it hides bugs as well as bad input.
- **3. Modules.** `readings.py` may raise; it must not print, call `sys.exit`, or read
  `sys.argv`. A `parse_row` that returns `None` for a bad row instead of raising is a design
  choice LO-12.3 asks learners to weigh, but the specification fixes raising, so it fails the
  acceptance tests and scores under criterion 1, not here.
- **4. Command line.** `--from 2026-02-30` and `--from 2026-11-04 --to 2026-11-03` must both end
  with status 2. A tool that checks the order with `print` and `sys.exit(1)` scores 1.
- **5. Your tests.** Use the report's second part. As a guide: tests that pass on the model and
  catch at least 7 of the 9 planted bugs, with `parametrize`, a fixture, and `tmp_path` all in
  use, score 2; at least 3, or 7 or more without those tools, score 1; fewer than 3 score 0.
  Tests that fail on the model are left out of the count. Read why: a test of the learner's own
  feature belongs in its own file, as the brief asks, and a test that expects the learner's exact
  message wording tests something the specification leaves open. Neither is a bug in the
  learner's tool, but both cost the learner the planted bugs those tests would have caught. Tests
  copied from `test_acceptance.py` don't count toward the score.
- **6. Environment and workflow.** Open the workflow's latest run on the default branch. A
  workflow that installs pytest with `pip install pytest` instead of `-r requirements.txt` runs,
  but scores 1, because the workflow and the learner may then test with different versions of
  pytest.
- **7. History.** At least 10 commits, most of them one change each, and at least one commit that
  adds a test before the commit that makes it pass (the report lists the history, oldest first).
  A committed `__pycache__` or `.venv` scores 1 if a later commit removes it with
  `git rm -r --cached`; `check_project.py` still reports it, because the checklist says "ever".
- **8. Feature and README.** The feature needs its own tests and a paragraph in the README. Follow
  the README in a fresh clone, from creating the environment to running the tests. A README whose
  example runs don't match what the tool prints scores 1 at most, and so does one without the
  data's source or the AI-tools note.

## A history that meets criterion 7

The model folder has no `.git` folder, because a repository can't be committed inside another.
This is the history it would have, oldest first:

```text
Add a .gitignore for Python's cache and environments
Pin pytest in requirements.txt
Add the course's acceptance tests
Add tests for parse_row
Add parse_row, which checks and converts one row
Add read_readings, with problems by line number
Skip empty lines in read_readings
Add in_range and summarize
Add format_table and format_json
Add the command line, with --from, --to, and --format
Run the tests on every push with GitHub Actions
Reject nan and inf temperatures, with a regression test
Add --station, to summarize chosen stations
Add the course's data set and a file with bad rows
Add a README with examples, and the MIT License
```

## Common problems

- Line numbers off by one, from numbering the rows after the header from 1, or from skipping
  empty lines before counting them.
- A range check written as `value < low or value > high`, which lets `nan` through.
- Problems printed with `print(problem)`, on standard output, where they mix with the summary and
  break `--format json` for any program that reads the output.
- A tool that stops at the first malformed row, instead of summarizing the good ones and
  reporting every problem.
- `float(row[2])` without `strip`, which works (because `float` ignores spaces), next to
  `date.fromisoformat(row[1])` without `strip`, which rejects ` 2026-11-02`.
- Tests that write their files in the project's folder instead of in `tmp_path`, which leave
  files behind and can pass only because an earlier run left the file there.
