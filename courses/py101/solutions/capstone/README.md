# Capstone: model project and review notes

These files support reviewing the capstone brief (`assignments/capstone/capstone.md`). They are
for reviewers and mentors, and the coursework never links to them.

| File | What it is |
| :- | :- |
| `habitlog/` | A model capstone, the brief's habit-tracker idea, as a learner's repository holds it at the release |
| `build_repository.py` | Builds a Git repository from `habitlog/`, with a history that meets the brief: 20 commits, a branch merged with `--no-ff`, and the annotated tag `v1.0.0` |
| `../../tools/check_project.py` | With `--capstone`, runs the release checklist's 12 checks; learners download it from the brief |

Every capstone is different, so unlike Project 2 there are no hidden tests or planted bugs to run
on a learner's code. The model shows what "Strong" looks like on each criterion, and the notes
below say how to judge a project that differs from it.

## What was checked

On Python 3.12.3 and 3.15.2, with pytest 9.2.0, Ruff 0.17.6, and mypy 2.4.1:

- The model passes `ruff check`, `ruff format --check`, `mypy src` in strict mode, and its own 79
  tests.
- Its tests catch each of 13 planted bugs, each a one-line change to its code: a target of 8
  days accepted, a week that includes the next Monday, a target that needs one day too many, a
  streak that is 0 whenever this week's target isn't met yet, repeated days kept, a repeated
  check-in that raises instead of being ignored, check-ins left behind when their habit is
  removed, habits listed out of order, a database left open, today refused as a date, a failure
  that exits with status 0, a misaligned column, and "0 week".
- The runs in its README are real runs of `habitlog`, captured on December 4, 2026, with a new,
  empty home folder.
- `build_repository.py` builds the same repository on every run, and
  `check_project.py --capstone` passes all 12 checks on it, on both versions, and leaves no file
  behind in it.
- Each of 25 planted problems in a copy of that repository fails the check it should, with a
  message that says what to fix: for example, a missing `DESIGN.md`, mypy not in strict mode, a
  command target with a dot instead of a colon, a version changed without installing again, a
  pin that differs from the installed tool, a workflow without `ruff format --check`, a committed
  `.pyc` file, a history with no merge, a lightweight tag, a tag on the commit before the release,
  an unused import, an unformatted file, a missing type hint, a failing test, and a package
  installed from another folder. An exception class added to the package, such as
  `class HabitError(ValueError)`, doesn't count as one of the three classes, and `DESIGN.md`
  needn't name it.

## Running the review

1. Read the learner's code first: the tests and the checker run it, and a test can do anything a
   program can. If in doubt, run the review in a throwaway container or virtual machine.
2. Clone the repository, and in its folder create a virtual environment and install the project
   and its tools. On macOS and Linux:

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements-dev.txt -e .
   .venv/bin/python path/to/Doctrina/courses/py101/tools/check_project.py --capstone
   ```

   The checker takes a few seconds, most of them running pytest.
3. Open the repository on GitHub: the **Actions** tab for the run on the release commit, the
   tags, and the README as a stranger sees it.
4. Follow the README in a second, fresh clone, with `python -m pip install .` (not `-e`), and run
   the command from another folder. Try each command it shows, then some bad input: an unknown
   name, a value out of range, a date that doesn't exist, and a data file that is missing or
   damaged.
5. Score each criterion with the brief's rubric, using the notes below.

To try the checker on the model, build its repository and install it into an environment that
has the tools:

```bash
python3 courses/py101/solutions/capstone/build_repository.py /tmp/habitlog
cp courses/py101/tools/check_project.py /tmp/
cd /tmp/habitlog
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt -e .
.venv/bin/python ../check_project.py --capstone
```

The last command prints `All 12 checks passed.` `git log --graph --format=%s` shows the history
the script builds, newest first, with the tag `v1.0.0` on the release commit:

```text
* Release 1.0.0
* Add a changelog, with version 0.1.0
* Add a README with real runs
* Let python -m habitlog run the command
* Add the habitlog command: add, done, report, and remove
* Add tests for the command line
*   Merge branch 'report'
|\
| * Add the weekly report, with each habit's streak
| * Add tests for the weekly report
* | Add the MIT License
|/
* Run Ruff, mypy, and pytest on every push
* Keep habits and check-ins in SQLite with HabitStore
* Add tests for HabitStore
* Add Habit and History, which count a habit's days
* Add tests for Habit and History
* Read the version from the package's metadata
* Describe the package in pyproject.toml, at version 0.1.0
* Pin pytest, Ruff, and mypy for development
* Add the design note: what habitlog does, its data, and its classes
* Add a .gitignore for Python's caches, environments, and databases
```

The script adds each file whole, so its commits are coarser than a learner's should be: a learner
would add `Habit` and its tests before `History`, for example.

## Reviewing the proposal and the milestone

At the **proposal**, read `DESIGN.md` against the brief's checklist, and look for these, which
are the most useful feedback at this stage:

- **Too big.** More than about six commands, or several unrelated features, won't fit in 20
  hours. Suggest the four commands that make the program useful, and move the rest to "Not in
  version 1.0.0".
- **One class does everything,** such as an `App` or a `Manager` with every method, and the
  other classes hold data only. Ask which class owns each rule, and move the rule there.
- **Inheritance for reuse,** such as a `Library(list)` or a `Deck(dict)`. Ask the question from
  Module 15: can a deck be used everywhere a dictionary is, with every dictionary method? If not,
  suggest composition.
- **Invariants that are all "none".** Most classes have one: a name that can't be empty, a count
  that can't be negative, a date that can't be in the future.

At the **milestone**, run the tests, look at the workflow's latest run, and try to break each
invariant through the class's own methods. A milestone with working classes and storage, but
few commands, is on track.

## Scoring notes

These notes cover the cases reviewers ask about. A project the checker passes can still score 0
on a criterion: the checker checks the form, and the rubric judges the work.

- **1. Design.** Compare `DESIGN.md` with the code. The checker catches a class the note doesn't
  name, but not a class the note names that no longer exists, or a note whose classes have
  changed jobs. Classes that hold only static methods, or one class with most of the code, score
  0. A note that says "composition" without saying what inheritance would have cost scores 1.
- **2. Valid objects.** For each invariant, find every method that changes the attribute it
  covers, and check that each one keeps it. Code outside the class that assigns an attribute
  directly breaks Module 14's convention; a frozen dataclass or an underscore name avoids it.
  Objects that print as `<habitlog.habits.Habit object at 0x7f…>` in a message or a test failure
  score 1 at most.
- **3. Data.** Search for queries built from strings, with `grep -rn "execute(f" src` and a look
  at every `execute` call; one such query scores 0, even if its values look safe. For SQLite or
  JSON, delete the data file, and replace it with a text file, and run a command each time; a
  traceback scores 1 at most. For a web API, check every request for a timeout, run the program
  with the network off, and look for the key in the history with `git log -p | grep -i key`.
- **4. Tests.** Read the tests for each public function, then plant a bug of your own: flip a
  comparison in an invariant's check, or an off-by-one in a loop, and run pytest. Tests that miss
  it score 1 at most. Run the tests with the network off, and check that no test uses the default
  data file: a learner's real data file changing during the tests is a common sign.
- **5. Types and style.** Run `grep -rn "noqa\|type: ignore" src tests`. Each match needs a reason
  on the same line; one without a reason scores 1. Look for `Any` and `cast`, which can hide what
  strict mode would report; using them to quiet mypy counts as silencing a finding.
- **6. Package.** Install with `pip install .` in a fresh environment, not `-e`, and run the
  command from another folder: a package that reads a data file from its own folder, or imports
  a module from the project's folder, works in editable mode only. Check `--help` for each
  command, and the exit status after a bad value with `echo $?`.
- **7. Checks on every push.** The run that matters is the one on the release commit. A workflow
  that runs all four checks in one step passes the checker but scores 1, because a failed run
  doesn't show which check failed.
- **8. Release.** `git show v1.0.0` starts with `tag v1.0.0` and a `Tagger:` line for an annotated
  tag; a lightweight tag shows the commit only. A changelog that copies the commit messages, or
  that lists internal changes, such as "Refactor the store", scores 1.
- **9. History.** Read `git log --oneline --graph`. Look for a test commit before its code, and a
  commit message that mentions a test that captured a bug. A learner who merged with a
  fast-forward has a branch's commits but no merge commit, which the checker reports; they can't
  change that without rewriting published history, so suggest building their next change on a
  branch, merging it with `--no-ff`, and releasing 1.0.1.
- **10. README.** Follow it in a fresh clone, exactly as written. Runs that don't match what the
  program prints, or a missing exit status table, data location, or AI-tools note, score 1 at
  most.

## Generative AI tools

From Module 14 on, the course's policy lets learners use AI tools, coding assistants included, if
the README says which parts they wrote and the learner can explain every line. Score the work as
it is; the note itself counts only in criterion 10. If you can talk with the learner, ask them to
walk you through one function the note says a tool wrote, and one it doesn't: why it is written
that way, and what its tests check.

## Common problems

- A data file inside the repository, sometimes committed with the learner's own data. The
  default belongs in the user's home folder, and `.gitignore` should cover data files.
- Functions that call `date.today()` themselves, so their tests pass on the day they were written
  and fail later. The brief's hint shows the fix: pass the date in.
- `--version` printing the old version, because the package wasn't installed again after the
  version changed.
- A tag made before the release commit, or never pushed: `git push` doesn't send tags, so the
  learner runs `git push origin v1.0.0`.
- An API key committed, even once. Removing it from the history doesn't help once the repository
  is public: the learner must revoke the key with the service and make a new one.
