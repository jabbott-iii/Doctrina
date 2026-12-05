# Project 1: model game and review notes

`wordguess/` is a model project for the Project 1 brief (`assignments/project1/project1.md`): the
word-guessing game from the brief's first idea, as a learner's repository would hold it. It is a
reference for reviewers and mentors, not a template for learners, and the coursework never links
to it. It uses only what Modules 1–10 teach: no `try`, no classes, and no packages outside the
standard library.

Its checks pass on Python 3.12.3 and 3.15.2, and the example session in its README is the real
output of the command it shows, the same on both versions. The game was also run 150 times with
random typed input (empty lines, spaces, digits, accented letters, several letters at once, and
mixed-case words), with every option combination the brief asks for; no run crashed, apart from
running out of input, which `input` reports as `EOFError` and which the brief excludes.

## How the model meets each criterion

| Criterion | Where to look in the model |
| :- | :- |
| 1. The game works | A round ends in "won" or "lost" by `outcome`; the closing line counts the words found |
| 2. Bad input | `ask_letter` and `ask_yes_no` are input-validation loops; `guess_problem` names each problem; options are checked with `parser.error` |
| 3. Functions and modules | `game.py` holds the rules and never prints; `wordguess.py` holds input and output and a main guard; `words.py` holds the data |
| 4. Data structures | `WORDS` is a dictionary of lists; guesses are a set; results are a `Counter`; `wrong_guesses` sorts a list |
| 5. Command line | `--category`, `--max-wrong`, and `--seed`, each with help text and a check that ends with status 2 |
| 6. Checks | `check_game.py` tests every rule function, the boundary at `max_wrong`, the seed, and the word list itself |
| 7. History | A history like the one below: one change per commit, with messages in the imperative |
| 8. Publication | `README.md` with rules, the command, options, an example session, and the checks; `LICENSE`; `.gitignore` |

## A history that meets criterion 7

The model folder has no `.git` folder, because a repository can't be committed inside another.
This is the history the model would have, oldest first, for comparison with a learner's
`git log --oneline`:

```text
Add a .gitignore for Python's cache and environments
Add a word list in three categories
Add masked, which shows found letters and hides the rest
Add checks for masked
Add guess_problem, which says what is wrong with a guess
Add wrong_guesses and outcome, with checks
Add a game loop that plays one round
Ask again until the player types one new letter
Add --category and --max-wrong options
Add --seed, so that a run can be repeated
Ask whether to play again, and count the words found
Add a README with an example session
Add the MIT License
```

## Scoring notes

Score each criterion with the brief's rubric. These notes cover the cases reviewers ask about.

- **1. The game works.** Play it twice with the same `--seed` and the same typed input; the
  output must match. A game whose rules differ from its README scores 1 at most, even if it
  runs.
- **2. Bad input.** Try an empty line, a space, a word where a number goes, a number out of range,
  and the same answer twice. Before Module 12, learners can't catch the `ValueError` from
  `int("ten")`, so they must check text before converting it, as Module 6 and PA1 did. A game that
  calls `int(input(...))` directly crashes on `ten` and scores 0 here. `isdigit()` passes `"²"`,
  which `int` rejects; a game that relies on it scores 1, not 2, if the reviewer finds that case.
  Pressing Ctrl+C or Ctrl+D (Ctrl+Z on Windows) isn't bad input: the brief excludes it.
- **3. Functions and modules.** The test is whether `check_<game>.py` can import the rules without
  starting the game. Rules that print, or a module with no main guard, score 1. A single file with
  well-named functions and a main guard scores 1; 2 needs the rules in a module of their own.
- **4. Data structures.** Look for a dictionary where the game looks things up (rooms, questions,
  words by category) and a list or set where it keeps a collection. Parallel variables such as
  `room1_name`, `room2_name` score 0.
- **5. Command line.** `--seed` must be applied before the first random choice; seeding after
  `choose_word` (or its equivalent) is the most common mistake, and two runs with the same seed
  then differ. Options checked with `print` and `sys.exit()` end with status 0, which scores 1.
- **6. Checks.** Count the rule functions and check that each has at least one `assert`, with an
  edge case (an empty guess, the last allowed wrong guess, a tie). Checks that only call functions
  without comparing results score 0.
- **7. History.** At least 10 commits, most of them one change each. A history of "update",
  "fix", and "wip" scores 0 even with 10 commits; one commit that adds everything scores 0. A
  committed `__pycache__` or `.venv` folder means the `.gitignore` came too late; it scores 1 if
  a later commit removes it with `git rm -r --cached`.
- **8. Publication.** Clone the repository into an empty folder and follow its README exactly.
  If the command it gives doesn't run, or the example session doesn't match what the game prints,
  the README scores 1 at most. A missing license or AI-tools note scores 1 at most.

## Common problems

- The whole game in one `main` function of 100 lines or more, with the rules mixed into its
  `input` and `print` calls. Suggest pulling out one rule at a time, writing its check first.
- Randomness that can't be repeated: `random.seed()` with no argument, or a seed applied only on
  the second round.
- A text adventure that keeps the player's room as a number and its descriptions in a list of
  strings; the brief asks for a dictionary of rooms.
- A README that says what the game is but not how to run it, or that shows a session nobody ran.
- A license file with no year or name in the copyright line. The learner's GitHub username is
  enough if they would rather not publish their name.
