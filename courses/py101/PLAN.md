# PY101 plan

**Status:** approved by the instructor on 2026-12-04, as written.

This is the instructor's blueprint and build checklist for PY101. It stays out of the published
course: `myst.yml` excludes it.

## Decisions so far

The instructor decided these on 2026-12-04:

- **Request:** a Python programming course that goes from absolute beginner to intermediate,
  self-paced, with one or more portfolio projects.
- **Scope:** core Python only. The standard library and pytest, ending with SQLite and calling a
  web API from the standard library. No data-analysis or web-framework track.
- **Portfolio projects:** three, of rising size: a terminal game after the basics, a tested
  command-line data tool midway, and a capstone of the learner's own design, published on GitHub
  with tests and continuous integration.
- **Setup:** local. Module 1 and the setup guide walk through installing Python, VS Code, and
  JupyterLab on Windows, macOS, and Linux. The published pages are static, like LUA101's and
  PE101's.
- **Length:** 18 modules, about 160 hours.

### Approved with the blueprint

The instructor approved the blueprint as written on 2026-12-04, which settled these. They follow
the pattern of LUA101's and PE101's self-paced editions:

- **Code and folder:** PY101, in `courses/py101/`.
- **Grades:** none. Every piece checks itself with visible tests, answers students can see, or a
  published rubric. Hidden tests and model answers stay in `solutions/` (section 5).
- **Self-tests:** three ungraded self-tests in Markdown, with answers in collapsed blocks, instead
  of exams. The course has no LaTeX documents, because nothing in it needs heavy math.
- **The learner's Python:** Python 3.12 or newer (section 8).
- **Operating systems:** Windows, macOS, and Linux natively, without the Windows Subsystem for
  Linux (section 8).
- **New packages:** Ruff and mypy, for Module 18 and the capstone (section 8).
- **The policies** in section 10, including the one on generative AI tools.
- **The pace:** 23 weeks at about 7 hours a week. The approved length said about 22; section 7
  shows where the extra week comes from.

## 1. The course

**PY101: Python from First Program to Portfolio**

Python is a general-purpose programming language used for automation scripts, web services, data
analysis, science, and teaching. This course takes learners who have never written a program from
their first line of Python to intermediate programs they can show to an employer. Learners write
code in notebooks first, then in real projects. They start with values, decisions, loops, and
functions, then represent data with strings, lists, dictionaries, and sets. Next they build
programs that run from a terminal, keep their history in Git, read and write files, handle errors,
and test themselves with pytest. The last part covers classes, generators, decorators, context
managers, databases, web APIs, and packaging. Three portfolio projects end up on GitHub: a terminal
game, a tested command-line data tool, and a packaged capstone of the learner's own design. The
course is free and self-paced, in 18 modules.

## 2. Prerequisites

None in programming. Learners need a computer running Windows, macOS, or Linux on which they may
install software, and they need to read English instructions and do arithmetic with percentages
and averages. The course teaches the terminal and Git from the start.

**Self-check.** A learner who can do all five is ready:

1. Download a file, and find it again in a folder you chose.
2. Create a folder, rename a file, and move the file into the folder.
3. Install a program on your computer.
4. Work out 15% of 80, and the average of 4, 7, and 10.
5. Follow a numbered list of instructions, and notice when a step's result doesn't match what the
   instructions say it should be.

Learners who already program in another language can start with Self-test 1, and skip the modules
whose questions they answer correctly.

## 3. Learning objectives

### Course objectives

By the end of the course, learners can:

- **LO-1:** Write, run, and debug short Python programs with values, variables, decisions, loops,
  and functions, predicting what each line does.
- **LO-2:** Represent and process data with strings, lists, tuples, dictionaries, and sets, and
  choose the structure that fits a task.
- **LO-3:** Organize programs as scripts and modules that run from a terminal, and keep a
  project's history and dependencies with Git, GitHub, virtual environments, and pip.
- **LO-4:** Read and write text, CSV, and JSON files, and process the nested data they hold.
- **LO-5:** Make programs reliable: handle errors with exceptions, find bugs systematically, and
  test code with pytest and continuous integration.
- **LO-6:** Design programs with classes, inheritance, composition, special methods, and type
  hints, and justify the design.
- **LO-7:** Process data lazily with iterators and generators, and extend functions and manage
  resources with decorators and context managers.
- **LO-8:** Build, document, and publish an installable Python package that stores data in SQLite
  or calls a web API, with tests, linting, and type checks.

### Module objectives

Each module objective serves the course objective in brackets.

#### Part 1: First programs

**Module 1: First programs** [LO-1]

- **LO-1.1:** Run Python code three ways (a notebook cell, the interactive interpreter, and a
  script file), and choose the right one for a task.
- **LO-1.2:** Write programs that print text and the results of arithmetic, with comments that
  explain them.
- **LO-1.3:** Use an error message to find the line and the kind of error (a syntax error, a name
  error, or a type error) in a short program, and fix it.

**Module 2: Values, variables, and expressions** [LO-1]

- **LO-2.1:** Predict the type and value of expressions over integers, floats, strings, and
  booleans, including `/`, `//`, `%`, `**`, and operator precedence.
- **LO-2.2:** Trace a program's variables through a sequence of assignments, and draw each name
  referring to its value.
- **LO-2.3:** Read input with `input`, convert it with `int`, `float`, and `str`, and explain the
  error that a missing conversion causes.
- **LO-2.4:** Format numbers and text with f-strings, and round and compare floats correctly
  (`round`, `math.isclose`), explaining why `0.1 + 0.2 == 0.3` is `False`.

**Module 3: Decisions** [LO-1]

- **LO-3.1:** Evaluate Boolean expressions built from comparisons, `and`, `or`, and `not`, and
  predict which values Python treats as false.
- **LO-3.2:** Write `if`, `elif`, and `else` statements that choose among cases, and order the
  conditions so that every case can be reached.
- **LO-3.3:** Test a decision with inputs that reach every branch and sit on the boundaries
  between branches, checking each with `assert`.

**Module 4: Loops** [LO-1]

- **LO-4.1:** Write `while` loops that stop, and find the condition that makes a loop run forever
  or never run.
- **LO-4.2:** Write `for` loops over `range` and over a string, and predict the values a `range`
  produces and how many times a loop runs.
- **LO-4.3:** Apply the accumulator, counter, search-with-`break`, and input-validation loop
  patterns, and trace a loop's variables in a table.
- **LO-4.4:** Write nested loops, and predict how many times the inner body runs.

**Module 5: Functions** [LO-1]

- **LO-5.1:** Define functions with parameters and return values, and explain the difference
  between returning a value and printing it.
- **LO-5.2:** Predict which variable a name refers to inside and outside a function (local and
  global scope).
- **LO-5.3:** Call functions with positional, keyword, and default arguments, and write docstrings
  that say what a function takes and returns.
- **LO-5.4:** Break a problem into small functions, and test each one with `assert`.

#### Part 2: Working with data

**Module 6: Strings and text** [LO-2]

- **LO-6.1:** Index and slice strings, including negative indices and steps, and explain why a
  string can't be changed in place.
- **LO-6.2:** Transform and search text with string methods (`split`, `join`, `strip`, `replace`,
  `find`, `lower`, and `startswith`) and the `in` operator.
- **LO-6.3:** Process text character by character and word by word, to count, validate, and clean
  it.
- **LO-6.4:** Convert between characters and code points with `ord` and `chr`, and explain why a
  string's length counts code points, not bytes or the characters a reader sees.

**Module 7: Lists and tuples** [LO-2]

- **LO-7.1:** Build, index, slice, and change lists with loops and list methods (`append`,
  `insert`, `pop`, `remove`, and `sort`).
- **LO-7.2:** Predict the effects of aliasing (two names for one list, a list passed to a
  function, and a shallow copy), and draw the names and the objects they refer to.
- **LO-7.3:** Build lists with list comprehensions, and rewrite a loop as a comprehension and a
  comprehension as a loop.
- **LO-7.4:** Use tuples, unpacking, `enumerate`, `zip`, and `sorted` with a `key` function, and
  choose between a tuple and a list for a given use.

**Module 8: Dictionaries and sets** [LO-2]

- **LO-8.1:** Use dictionaries to look up, count, and group values, with `get`, `items`, and
  `collections.Counter`.
- **LO-8.2:** Represent records and nested data with dictionaries and lists, and read values from
  nested data.
- **LO-8.3:** Use sets to test membership, remove duplicates, and combine collections with set
  operations.
- **LO-8.4:** Choose among a list, a tuple, a dictionary, and a set for a task, and justify the
  choice by the operations the task needs and their cost, measured with `timeit`.

#### Part 3: Building programs

**Module 9: Scripts, modules, and the command line** [LO-3]

- **LO-9.1:** Use a terminal to move between folders, list files, and run a Python script with
  arguments, on Windows, macOS, or Linux.
- **LO-9.2:** Split a program into modules, import them, and use `if __name__ == "__main__":` so
  a file works as both a script and a module.
- **LO-9.3:** Read command-line arguments with `argparse`, and report errors with a message and an
  exit status.
- **LO-9.4:** Find a standard-library module for a task in the documentation, and use it (for
  example `random`, `math`, `datetime`, or `statistics`).
- **LO-9.5:** Create a virtual environment, install a pinned package into it with pip, and record a
  project's dependencies in a requirements file.

**Module 10: Version control with Git and GitHub** [LO-3]

- **LO-10.1:** Record a project's history with Git: create a repository, stage and commit changes,
  and read the log and the differences between versions.
- **LO-10.2:** Write commit messages that say what changed and why, and keep generated files out of
  the repository with `.gitignore`.
- **LO-10.3:** Publish a repository on GitHub, push changes to it, and write a `README.md` in
  Markdown that tells a stranger what the project does and how to run it.
- **LO-10.4:** Recover from mistakes by restoring a file and reverting a commit, and try a change
  on a branch before merging it.

**Module 11: Files and data formats** [LO-4]

- **LO-11.1:** Read and write text files with `with` and `pathlib`, naming the encoding, and build
  paths that work on every operating system.
- **LO-11.2:** Read and write CSV files with the `csv` module, converting each field to the right
  type.
- **LO-11.3:** Read and write JSON, converting between JSON and Python's dictionaries and lists.
- **LO-11.4:** Write a recursive function that walks nested lists and dictionaries, and name its
  base case.

**Module 12: Errors, exceptions, and debugging** [LO-5]

- **LO-12.1:** Read a traceback, and name the exception, the line that raised it, and the chain of
  calls that led there.
- **LO-12.2:** Handle exceptions with `try`, `except`, `else`, and `finally`, catching only the
  exceptions a block can recover from.
- **LO-12.3:** Raise exceptions with messages that say what was wrong, and choose between raising
  an exception and returning a special value.
- **LO-12.4:** Find a bug by a systematic method (reproduce it, shrink the input, form and test a
  hypothesis), using printed values and a debugger's breakpoints and stepping.

**Module 13: Testing with pytest** [LO-5]

- **LO-13.1:** Write pytest tests for a function's typical cases, edge cases, and errors (with
  `pytest.raises`).
- **LO-13.2:** Use parametrized tests and fixtures, including `tmp_path` for code that writes
  files.
- **LO-13.3:** Write a failing test before the code that makes it pass, and capture a bug in a
  failing test before fixing it.
- **LO-13.4:** Run tests on every push with a GitHub Actions workflow, and read its result.

#### Part 4: Intermediate Python

**Module 14: Classes and objects** [LO-6]

- **LO-14.1:** Define a class with `__init__`, attributes, and methods, and create and use its
  instances.
- **LO-14.2:** Keep an object valid by checking arguments in `__init__` and in methods, and state
  the invariant (the condition that must always hold) that the checks protect.
- **LO-14.3:** Give a class a readable `__repr__` and equality with `__eq__`, or generate both with
  a dataclass.
- **LO-14.4:** Annotate functions and classes with type hints, and explain what Python checks
  while a program runs and what it leaves to a type checker.

**Module 15: Inheritance, composition, and special methods** [LO-6]

- **LO-15.1:** Write a subclass that extends and overrides its base class's methods, using
  `super()`.
- **LO-15.2:** Compare inheritance with composition for a design, and justify one of them.
- **LO-15.3:** Implement special methods for operators, comparison, length, and iteration
  (`__add__`, `__lt__`, `__len__`, `__iter__`, and `__next__`), and explain duck typing.

**Module 16: Generators, decorators, and context managers** [LO-7]

- **LO-16.1:** Write generator functions and generator expressions, and show with a measurement
  when a generator uses less memory than a list.
- **LO-16.2:** Combine iterators into a pipeline with `itertools` (`islice`, `chain`, and
  `groupby`) and built-ins (`any`, `all`, `sum`, and `max` with `key`).
- **LO-16.3:** Write closures and decorators, keep the wrapped function's name with
  `functools.wraps`, and cache results with `functools.cache`.
- **LO-16.4:** Manage resources with `with`, and write a context manager with
  `contextlib.contextmanager`.

**Module 17: Databases and web APIs** [LO-8]

- **LO-17.1:** Store and query data in SQLite with the `sqlite3` module (create tables, insert,
  select, and update) using placeholders, and show how building a query with string formatting
  allows SQL injection.
- **LO-17.2:** Request JSON from a web API with `urllib.request`, handling HTTP status codes,
  timeouts, and network errors.
- **LO-17.3:** Test code that calls a web API without the network, with a local server or a
  stand-in from `unittest.mock`, and keep API keys out of code and repositories.

**Module 18: Packaging and quality tools** [LO-8]

- **LO-18.1:** Structure a project as an installable package with `pyproject.toml`, the `src`
  layout, and a command-line entry point, and install it in editable mode.
- **LO-18.2:** Lint and format code with Ruff and check types with mypy, fixing each finding
  instead of silencing it.
- **LO-18.3:** Release a version: a semantic version number, a changelog, a license, a Git tag, and
  continuous integration that runs the tests, the linter, and the type checker.

## 4. Modules

Most modules take about 5.5 hours: about 2 for the reading, 2 for the lab, and 1.5 for the
practice. Module 1 takes about 7, because setting up takes about 1.5 hours, and Module 16 takes
about 7, because it teaches three features. Every module has the same pieces:

| Piece | File | Format | Why this format |
| :- | :- | :- | :- |
| Reading | `modules/NN-<slug>/index.md` | Markdown | Prose with short examples and their output; nothing to run in the page |
| Lab | `labNN.ipynb`, paired with `labNN.py` | Jupyter notebook | Learners run, change, and rerun code beside the explanation, and `assert` checks each answer |
| Practice | `practice.md` | Markdown | A worked example, a partly worked one, then exercises, with collapsed hints and answers |
| Figures | drawn by code in the course | SVG from code | Only where a figure teaches something, such as names pointing to objects; each has alternative text |

Every lab is self-contained: it writes any data file it needs into its own `scratch` folder, so a
learner who downloads one notebook from the website has everything that lab uses.

| # | Module | Objectives | Depends on | Hours | Lab's main activity |
| :- | :- | :- | :- | :- | :- |
| 1 | First programs | LO-1.1–1.3 | none | 7 | Run code in cells, the interpreter, and a script; cause and fix five kinds of error |
| 2 | Values, variables, and expressions | LO-2.1–2.4 | 1 | 5.5 | Predict, then run, 20 expressions; a unit converter with `input` and f-strings |
| 3 | Decisions | LO-3.1–3.3 | 2 | 5.5 | A ticket-price calculator; fix an unreachable branch; test every boundary with `assert` |
| 4 | Loops | LO-4.1–4.4 | 3 | 5.5 | A number-guessing game with `random`; trace tables; stop an endless loop |
| 5 | Functions | LO-5.1–5.4 | 4 | 5.5 | Split a long script into tested functions; scope puzzles; return versus print |
| 6 | Strings and text | LO-6.1–6.4 | 5 | 5.5 | Clean and count a passage written for the course; a Caesar cipher; code points of accented letters and emoji |
| 7 | Lists and tuples | LO-7.1–7.4 | 6 | 5.5 | Aliasing puzzles with drawings; a to-do list; comprehensions; sort records by a key |
| 8 | Dictionaries and sets | LO-8.1–8.4 | 7 | 5.5 | Word counts and grouping; set operations; time `in` on a list and a set, and read the plot |
| 9 | Scripts, modules, and the command line | LO-9.1–9.5 | 5, 8 | 5.5 | Write modules from cells, import them, and run scripts with arguments; build a virtual environment |
| 10 | Version control with Git and GitHub | LO-10.1–10.4 | 9 | 5.5 | Shell cells on a scratch repository: commit, diff, ignore, restore, revert, branch, and merge |
| 11 | Files and data formats | LO-11.1–11.4 | 8, 9 | 5.5 | Write and read text, CSV, and JSON files of weather readings; walk a nested folder listing recursively |
| 12 | Errors, exceptions, and debugging | LO-12.1–12.4 | 5, 11 | 5.5 | Read tracebacks; recover from bad input; find three planted bugs with a method and a debugger |
| 13 | Testing with pytest | LO-13.1–13.4 | 9, 12 | 5.5 | Write test files and run pytest from cells; parametrize; `tmp_path`; test first; check a workflow file |
| 14 | Classes and objects | LO-14.1–14.4 | 8, 12 | 5.5 | A class with an invariant, then the same class as a dataclass with type hints |
| 15 | Inheritance, composition, and special methods | LO-15.1–15.3 | 14 | 5.5 | A small class hierarchy, rebuilt by composition; a vector type with operators; an iterable class |
| 16 | Generators, decorators, and context managers | LO-16.1–16.4 | 7, 15 | 7 | A generator pipeline over a large generated log, with memory measured; timing and caching decorators; a context manager |
| 17 | Databases and web APIs | LO-17.1–17.3 | 11–13, 16 | 5.5 | A SQLite database with placeholders and an injection attack; JSON from a local web server; a mocked API |
| 18 | Packaging and quality tools | LO-18.1–18.3 | 9, 10, 13, 14 | 5.5 | Shell cells that build and install a package, run its command, and run Ruff and mypy |

Labs 9, 10, 13, and 18 run terminal commands from notebook cells, so that the checks can test the
results; each module's practice has the learner run the same commands in a terminal.

## 5. Assessment

The course has no grades. Every piece comes with a way to check it:

| Piece | Objectives | Checked by |
| :- | :- | :- |
| Labs 1–18 | Each module's own | Every check cell in the notebook passes |
| PA1: Numbers, decisions, and functions (notebook, after Module 5) | LO-1.2, 2.1, 2.3, 2.4, 3.1–3.3, 4.1–4.4, 5.1, 5.3, 5.4 | Visible tests in the notebook; hidden tests stay in `solutions/`, for a reviewer |
| PA2: Text and collections (notebook, after Module 8) | LO-6.1–6.4, 7.1–7.4, 8.1–8.4; revisits LO-4.3, 5.4 | Visible tests, and scoring notes for Problem 6's written answer |
| Project 1: A terminal game (after Module 10) | LO-5.4, 7.1, 8.1, 8.2, 9.2–9.4, 10.1–10.3; revisits LO-3.2, 4.3 | A checklist and a three-level rubric; a model project in `solutions/`, for a reviewer |
| Project 2: A command-line data tool (after Module 13) | LO-9.2, 9.3, 9.5, 10.1, 10.2, 11.1–11.3, 12.2, 12.3, 13.1–13.4; revisits LO-8.1, 8.2, 10.3 | Published acceptance tests and a rubric. The hidden tests, the model solution, and broken versions that test the learner's own tests stay in `solutions/` |
| PA3: Objects and iterators (notebook, after Module 16) | LO-14.1–14.4, 15.1, 15.3, 16.1–16.4; revisits LO-12.3, 13.1 | Visible tests |
| Self-test 1, after Module 8 | Modules 1–8 | About 16 questions, about 90 minutes, no computer; answers and scoring notes in the page |
| Self-test 2, after Module 13 | Modules 1–13, weighted toward 9–13 | About 18 questions, about 2 hours, no computer; answers and scoring notes in the page |
| Self-test 3, after Module 18 | All modules, weighted toward 14–18 | About 20 questions, about 2 hours, no computer; answers and scoring notes in the page |
| Capstone project | LO-10.3, 10.4, 13.1–13.4, 14.1–14.4, 15.2, 17.1 or 17.2–17.3, 18.1–18.3, and its idea's own | Checklists at the proposal and the milestone, a three-level rubric at the release, and `tools/check_project.py` |

- **PA1: Numbers, decisions, and functions** (notebook): a temperature table formatted with
  f-strings, a shipping-cost function with weight tiers and tests on each boundary, digit sums and
  step counts with loops, a parser that turns text such as `"4.50"` into a number, and a long
  calculation split into tested functions.
- **PA2: Text and collections** (notebook): word frequencies with ties broken alphabetically, an
  anagram grouper, run-length encoding and decoding, a recipe scaler over a list of tuples, merging
  two inventories in dictionaries, and a short written answer choosing a data structure, with a
  timing to back it.
- **Project 1: A terminal game.** The learner builds one game from the brief's ideas or one of
  their own of similar size: a word-guessing game with a limited number of wrong guesses, a text
  adventure whose rooms are stored in a dictionary, a dice game against the computer, or a quiz
  with a question bank and a score. Every game runs from a terminal, takes `--seed` so its
  randomness can be repeated, keeps its logic in functions apart from input and output, handles
  every bad input without crashing, and has a check script of `assert` statements. It is published
  on GitHub with at least 10 commits, a `.gitignore`, a license, and a `README.md` with an example
  session.
- **Project 2: A command-line data tool.** A tool with a fixed specification, so the course's tests
  can check it: it reads a CSV file of weather-station readings and prints a summary for each
  station (lowest, highest, and mean temperature, and total rainfall) as a table or as JSON,
  filtered by date range, and reports malformed rows with their line numbers and a nonzero exit
  status. The learner writes the tool and their own pytest tests, runs them in GitHub Actions, and
  adds one feature of their own design for the portfolio. The data set is synthetic, generated by
  code in the course with a fixed seed, so it can be published under the course's license.
- **PA3: Objects and iterators** (notebook): a class with an invariant, a dataclass with type
  hints, a subclass that overrides a method, a type with operators and iteration, a generator
  pipeline, a counting decorator, and a context manager.
- **Capstone project** (proposal after Module 15, milestone after Module 17, release after Module
  18; about 22 hours): an installable package of the learner's design, from ideas in the brief (a
  flashcard trainer that schedules reviews, a reading-list tracker, a recipe scaler and shopping
  list, a habit tracker, or a client for a public web API whose terms allow it) or one of their
  own. Every capstone has at least three classes with a short design note that justifies them,
  stores its data in SQLite or JSON files or reads it from a web API, has pytest tests for every
  public function and its errors, and runs pytest, Ruff, and mypy in GitHub Actions. It is released
  as version 1.0.0, with a tag, a `README.md` written for a stranger, a license, and a changelog.

Later pieces revisit earlier objectives, and the self-tests mix question types from many modules,
so learners practice choosing a method as well as applying one.

**Answer keys** go in `courses/py101/solutions/`, as the repository's teaching rule already decided
(committed, never linked from coursework, and never built into the website): each lab's answer key,
the nbgrader sources of PA1–PA3, Project 1's model game, Project 2's model solution, hidden tests,
and broken versions, the rubrics' model answers, and the capstone's model project and reviewers'
notes. The self-tests publish their own answers, so they have no separate key. Every rubric's
criteria are published with its project.

## 6. Alignment

Every objective is taught before it is assessed, and assessed at least once beyond its lab.

| Objective | Taught | Assessed |
| :- | :- | :- |
| LO-1.1, LO-1.3 | Module 1 | Lab 1, Self-test 1 |
| LO-1.2 | Module 1 | Lab 1, PA1, Self-test 1 |
| LO-2.1, LO-2.3, LO-2.4 | Module 2 | Lab 2, PA1, Self-test 1 |
| LO-2.2 | Module 2 | Lab 2, Self-test 1 |
| LO-3.1, LO-3.3 | Module 3 | Lab 3, PA1, Self-test 1 |
| LO-3.2 | Module 3 | Lab 3, PA1, Project 1, Self-test 1 |
| LO-4.1, LO-4.2, LO-4.4 | Module 4 | Lab 4, PA1, Self-test 1 |
| LO-4.3 | Module 4 | Lab 4, PA1, PA2, Project 1, Self-test 1 |
| LO-5.1, LO-5.3 | Module 5 | Lab 5, PA1, Self-test 1 |
| LO-5.2 | Module 5 | Lab 5, Self-test 1 |
| LO-5.4 | Module 5 | Lab 5, PA1, PA2, Project 1 |
| LO-6.1–LO-6.4 | Module 6 | Lab 6, PA2, Self-test 1 |
| LO-7.1 | Module 7 | Lab 7, PA2, Project 1, Self-test 1 |
| LO-7.2 | Module 7 | Lab 7, PA2, Self-test 1, Self-test 2, Self-test 3 |
| LO-7.3, LO-7.4 | Module 7 | Lab 7, PA2, Self-test 1 |
| LO-8.1, LO-8.2 | Module 8 | Lab 8, PA2, Project 1, Project 2, Self-test 1 |
| LO-8.3 | Module 8 | Lab 8, PA2, Self-test 1 |
| LO-8.4 | Module 8 | Lab 8, PA2, Self-test 1, Self-test 3 |
| LO-9.1 | Module 9 | Lab 9, Project 1, Self-test 2 |
| LO-9.2, LO-9.3 | Module 9 | Lab 9, Project 1, Project 2, Self-test 2 |
| LO-9.4 | Module 9 | Lab 9, Project 1, Self-test 2 |
| LO-9.5 | Module 9 | Lab 9, Project 2, capstone |
| LO-10.1, LO-10.2 | Module 10 | Lab 10, Project 1, Project 2, Self-test 2 |
| LO-10.3 | Module 10 | Lab 10, Project 1, Project 2, capstone |
| LO-10.4 | Module 10 | Lab 10, capstone, Self-test 2 |
| LO-11.1–LO-11.3 | Module 11 | Lab 11, Project 2, Self-test 2 |
| LO-11.4 | Module 11 | Lab 11, Self-test 2, Self-test 3 |
| LO-12.1, LO-12.4 | Module 12 | Lab 12, Self-test 2 |
| LO-12.2 | Module 12 | Lab 12, Project 2, Self-test 2, Self-test 3 |
| LO-12.3 | Module 12 | Lab 12, Project 2, PA3, Self-test 2, Self-test 3 |
| LO-13.1 | Module 13 | Lab 13, Project 2, PA3, capstone, Self-test 2 |
| LO-13.2–LO-13.4 | Module 13 | Lab 13, Project 2, capstone, Self-test 2 |
| LO-14.1–LO-14.4 | Module 14 | Lab 14, PA3, capstone, Self-test 3 |
| LO-15.1, LO-15.3 | Module 15 | Lab 15, PA3, Self-test 3 |
| LO-15.2 | Module 15 | Lab 15, capstone, Self-test 3 |
| LO-16.1–LO-16.4 | Module 16 | Lab 16, PA3, Self-test 3 |
| LO-17.1–LO-17.3 | Module 17 | Lab 17, Self-test 3, capstone (as its idea needs) |
| LO-18.1–LO-18.3 | Module 18 | Lab 18, capstone, Self-test 3 |

## 7. Suggested pace

The course is self-paced and has no deadlines. This pace takes 23 weeks at about 7 hours a week,
about 160 hours in all: 102 hours for the modules, 9 for the three assignments, 6 for the three
self-tests, and 42 for the projects (8 for Project 1, 12 for Project 2, and 22 for the capstone).
That is one week more than the approved "about 22 weeks", because Project 2 takes two weeks.

| Week | Module | Then |
| :- | :- | :- |
| 1 | 1: First programs | |
| 2 | 2: Values, variables, and expressions | |
| 3 | 3: Decisions | |
| 4 | 4: Loops | |
| 5 | 5: Functions | PA1 |
| 6 | 6: Strings and text | |
| 7 | 7: Lists and tuples | |
| 8 | 8: Dictionaries and sets | PA2 |
| 9 | 9: Scripts, modules, and the command line | Self-test 1 (modules 1–8) |
| 10 | 10: Version control with Git and GitHub | |
| 11 | Project 1: A terminal game | |
| 12 | 11: Files and data formats | |
| 13 | 12: Errors, exceptions, and debugging | |
| 14 | 13: Testing with pytest | Self-test 2 (modules 1–13) |
| 15–16 | Project 2: A command-line data tool | |
| 17 | 14: Classes and objects | |
| 18 | 15: Inheritance, composition, and special methods | Capstone proposal |
| 19 | 16: Generators, decorators, and context managers | PA3 |
| 20 | 17: Databases and web APIs | Capstone milestone |
| 21 | 18: Packaging and quality tools | Self-test 3 (all modules) |
| 22–23 | The capstone project | Capstone release |

## 8. Environment

**The learner's setup.** The setup guide and Module 1 walk a learner through installing, on
Windows, macOS, or Linux:

- Python, from python.org on Windows (the Python install manager) and macOS, or the system's
  package manager on Linux;
- Visual Studio Code (VS Code) with Microsoft's Python extension, as the editor;
- Git, and, from Module 10, a free GitHub account, which the learner creates themselves;
- a virtual environment in the learner's course folder, with JupyterLab, pytest, and matplotlib at
  the versions pinned in the root `requirements.txt`, and Ruff and mypy added in Module 18.

Commands appear for both PowerShell on Windows and the terminal on macOS and Linux. On Windows the
course runs the environment's programs by path (`.venv\Scripts\python`) instead of activating it,
because PowerShell's default execution policy blocks the activation script, and changing that
policy is a security setting the course shouldn't ask beginners to change.

**Python version.** The course's code is written for Python 3.12, the version of the
repository's notebook environment. Python 3.12 now gets security fixes only, until October 2028,
and python.org publishes those releases as source code only: the last 3.12 release with Windows and
macOS installers was 3.12.10, on April 8, 2025. The newest release is Python 3.15.2 (October 25,
2026), with installers for both. On Windows, python.org now offers the Python install manager
(PEP 773), which provides the `python` and `py` commands; the older full installer is deprecated
and won't be made for Python 3.16. So learners install the newest Python from python.org
(the install manager on Windows), the course says "Python 3.12 or newer", and its labs, keys,
and model solutions are checked on both Python 3.12 and Python 3.15 (3.15.2 is installed here).
Requiring 3.12 would send Windows and macOS beginners to an installer that no
longer gets security fixes.

**Operating systems.** The build machine runs Linux, so the Windows and macOS steps
follow python.org's and VS Code's documentation but can't be run here. The setup guide will say
so, and the instructor or a tester should walk through it on Windows and macOS before release.

The instructor approved these with the blueprint on 2026-12-04:

| Item | Where | Why |
| :- | :- | :- |
| `ruff==0.17.6` (released 2026-11-19, MIT License) | root `requirements.txt` and the learner's environment | Module 18's linting and formatting, the capstone's checks, and `tools/check_project.py` |
| `mypy==2.4.1` (released 2026-10-28, MIT License) | root `requirements.txt` and the learner's environment | Module 18's type checks, the capstone's checks, and `tools/check_project.py` |
| `.github/workflows/py101.yml` | the repository | Runs PY101's checks on every change, as `lua101.yml` and `pe101.yml` do for theirs |

Already in the root `requirements.txt`, so no approval is needed: JupyterLab, ipykernel, Jupytext,
nbgrader, nbmake, pytest, matplotlib, PyYAML (to check Module 13's workflow file in Lab 13), and
Jupyter Book. Everything else the course uses is in Python's standard library: `random`, `math`,
`statistics`, `datetime`, `pathlib`, `csv`, `json`, `argparse`, `timeit`, `itertools`,
`functools`, `contextlib`, `dataclasses`, `sqlite3`, `urllib.request`, `http.server`, and
`unittest.mock`.

Module 18's lab installs a package with `pip install -e .`, which downloads the package's build
backend from PyPI once. The lab says so, and the build machine has network access for it.

No LaTeX packages: the course has no LaTeX documents.

## 9. Sources

Confirmed on 2026-12-04 by loading each page, or by its publisher's or author's own pages. The
course links to these sources and copies nothing from them, so their licenses don't limit it.
Every required reading is free online.

| Source | Why it is here |
| :- | :- |
| Python Software Foundation, *The Python Tutorial*, Python 3.12 documentation, <https://docs.python.org/3.12/tutorial/> | The official introduction; each module in Parts 1–3 links its sections |
| Python Software Foundation, *The Python Standard Library* and the HOWTOs for Python 3.12: "Floating-Point Arithmetic: Issues and Limitations" (the tutorial's chapter 15), "Unicode HOWTO", "Sorting Techniques", "Argparse Tutorial", and "Functional Programming HOWTO" | The reference for every module the course uses; the HOWTOs back Modules 2, 6, 7, 9, and 16 |
| Allen B. Downey, *Think Python: How to Think Like a Computer Scientist*, 3rd edition, O'Reilly Media, 2024, free at <https://allendowney.github.io/ThinkPython/> (text under CC BY-NC-SA 4.0) | The companion textbook for beginners, free as Jupyter notebooks; Parts 1–2 and Module 14 link its chapters |
| Al Sweigart, *Automate the Boring Stuff with Python*, 3rd edition, No Starch Press, 2025, free at <https://automatetheboringstuff.com/3e/> | A second explanation for beginners, built around practical scripts; Modules 6, 9, and 11 link its chapters |
| Scott Chacon and Ben Straub, *Pro Git*, 2nd edition, Apress, 2014, free at <https://git-scm.com/book/en/v2> (DOI 10.1007/978-1-4842-0076-6) | Module 10's reference for Git |
| The Carpentries, Software Carpentry lessons "The Unix Shell" and "Version Control with Git", <https://swcarpentry.github.io/shell-novice/> and <https://swcarpentry.github.io/git-novice/> (CC BY 4.0) | Beginner lessons on the terminal (Module 9) and Git (Module 10) |
| MIT, "The Missing Semester of Your CS Education", 2026 edition, <https://missing.csail.mit.edu/> | Further reading on the shell, Git, and debugging, for learners who want more (Modules 9, 10, and 12) |
| Philip J. Guo, Python Tutor, <https://pythontutor.com/>, and "Online Python Tutor: Embeddable Web-Based Program Visualization for CS Education," *SIGCSE '13*, ACM, 2013, pp. 579–584, doi:10.1145/2445196.2445368 | A free tool that draws names, objects, and frames step by step; Modules 2, 5, and 7 send learners to it to check their own drawings |
| Ned Batchelder, "Facts and Myths about Python Names and Values," 2013, <https://nedbatchelder.com/text/names.html>, and "Python Names and Values," PyCon US 2015, <https://nedbatchelder.com/text/names1.html> | Modules 2 and 7: names refer to values, and assignment never copies |
| Python Packaging Authority, *Python Packaging User Guide*: "Packaging Python Projects" and "Writing your `pyproject.toml`", <https://packaging.python.org/> | Module 18's reference for packages |
| pytest 9.2.0 documentation: "Get Started", "How to use fixtures", "How to parametrize fixtures and test functions", and "How to use temporary directories and files in tests", <https://docs.pytest.org/en/stable/> | Module 13's reference |
| GitHub Docs, "Building and testing Python", <https://docs.github.com/en/actions/tutorials/build-and-test-code/python> | Module 13's continuous integration; GitHub's billing page says standard GitHub-hosted runners are free in public repositories |
| Astral, Ruff documentation, <https://docs.astral.sh/ruff/>, and the mypy documentation, <https://mypy.readthedocs.io/en/stable/> | Module 18's tools |
| PEP 8 ("Style Guide for Python Code"), PEP 20 ("The Zen of Python"), PEP 257 ("Docstring Conventions"), PEP 255 ("Simple Generators"), PEP 318 ("Decorators for Functions and Methods"), PEP 343 ("The 'with' Statement"), PEP 484 ("Type Hints"), and PEP 557 ("Data Classes"), at <https://peps.python.org/> | The style the course follows (PEP 8 and 257), and the design reasons behind the features Modules 14 and 16 teach |
| Tom Preston-Werner, "Semantic Versioning 2.0.0", <https://semver.org/>; Olivier Lacan, "Keep a Changelog" 1.1.0, <https://keepachangelog.com/en/1.1.0/>; GitHub, "Choose an open source license", <https://choosealicense.com/> | Module 18's release: version numbers, the changelog, and the license |
| OWASP, "SQL Injection Prevention Cheat Sheet", <https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html>; the `sqlite3` module's documentation for Python 3.12, "How to use placeholders to bind values in SQL queries"; and the SQLite documentation, <https://sqlite.org/docs.html> | Module 17's database section and its injection attack |
| MDN contributors, Mozilla, "Overview of HTTP" and "HTTP response status codes", <https://developer.mozilla.org/en-US/docs/Web/HTTP> (added and confirmed on 2026-12-04, while building Module 17) | Module 17's introduction to HTTP and its status codes |
| The SPDX project, Linux Foundation, "SPDX License List", <https://spdx.org/licenses/> (added and confirmed on 2026-12-04, while building Module 18) | Module 18: the standard short names, such as `MIT`, that `license` in `pyproject.toml` takes |
| Andreas Zeller, *The Debugging Book: Tools and Techniques for Automated Software Debugging*, CISPA Helmholtz Center for Information Security, 2024, free at <https://www.debuggingbook.org/> | Module 12's further reading on systematic debugging |
| Luciano Ramalho, *Fluent Python*, 2nd edition, O'Reilly, 2022 | Recommended, not required, because it costs money: the next step after the course, for Part 4's features in depth |
| Brett Slatkin, *Effective Python: 125 Specific Ways to Write Better Python*, 3rd edition, Addison-Wesley, 2024 | Recommended, not required, because it costs money: short, specific advice for intermediate programmers |

Two notes from the check: the Automate the Boring Stuff website names CC BY-NC-SA 3.0 as its
license while the book's copyright page says 4.0, which doesn't matter because the course only
links to it; and keepachangelog.com redirects to version 1.1.0, although a page for a 2.0.0 is
also live, so the course cites 1.1.0.

## 10. Policies

Approved as drafted on 2026-12-04. The syllabus states them plainly.

- **Pace:** the course is self-paced and has no deadlines. The suggested pace is a guide.
- **Cost:** the course costs nothing. It needs a computer on which the learner may install
  software and, from Module 10, a free GitHub account.
- **Collaboration and academic integrity:** discuss ideas with anyone, but write your own code and
  answers. Don't share or look at another learner's solution. Name everyone you discussed an
  assignment or project with, and cite any code you adapted.
- **Generative AI tools:** for Modules 1–13, PA1, PA2, Projects 1 and 2, and the self-tests, you
  may ask an AI tool to explain a concept, an error message, or documentation, but not to write or
  fix your code or answers, and you should turn off AI code completion in your editor; writing the
  code yourself is how you learn to program. From Module 14 on, in PA3 and the capstone, you may
  use AI tools, coding assistants included, if your work says which parts they wrote and you can
  explain every line. End every assignment and project, and your capstone's `README.md`, with a
  short note saying which tools you used and how, or "none".
- **Secrets and personal data:** never commit a password, an API key, or another person's personal
  information to a repository, and publish only data you made or may share.
- **Accommodations:** every page is HTML or Markdown, which screen readers can read, and nothing is
  timed except the self-tests' suggested sittings, which a learner can lengthen. A learner who
  takes the course through an institution arranges any other accommodations through its disability
  services office.

## 11. Interactivity

Decided on 2026-12-04: the published pages don't run code. Learners download each notebook from
its page and run it in JupyterLab in their own environment, which Module 1 sets up.

## Build notes

Choices made while building, within the approved plan:

- **Labs are self-contained** (2026-12-04). A learner downloads one notebook at a time from the
  website, so each lab writes any file it needs into a `scratch` folder beside it, and defines any
  helper it uses in its setup cell. Lab 1's helpers are `run_script`, which runs a script as the
  terminal would and shows its output and errors, and `output_of`, which returns that output for a
  check. Labs never call `input()`, which can't run when the checks run a notebook unattended;
  scripts that read input run with the input given to them. From Lab 2, both helpers take a
  `typed` argument, the text a user would type, and run the script through a short runner that
  shows each typed line after its prompt, as a terminal does. From Lab 4, the helpers stop a
  script after 5 seconds, so a loop that never ends can't freeze the notebook.
- **Downloads:** the website's **Downloads** menu offers each notebook as **Download as ipynb**.
  The file is served as `lab01-<hash>.ipynb`, so `setup.md` tells learners to rename it if their
  browser keeps that name.
- **Answer keys:** each lab's answer cells carry an `answer-<id>` tag, and
  `solutions/labs/labNN_answers.py` holds a cell with the same tag, as in LUA101 and PE101. An
  exercise that both fixes a script and names its error uses two tags, such as `answer-L1.5-fix`
  and `answer-L1.5`.
- **Exercise IDs:** practice exercises are numbered `Exercise 1.4`, and lab exercises
  `Exercise L1.4`.
- **Tests of the learner's tests** (Labs 3 and 5, PA1 Problems 2b and 5b): the check cell reads
  the learner's test cell through IPython's `In[-2]`, so it must run straight after it, and runs
  those tests again on versions of the code with one mistake planted in each. In a graded
  notebook, the planted mistakes wrap the learner's own function, so the visible check cell holds
  no complete solution.
- **Assignments in the website:** graded notebooks sit in an "Assignments" group after the
  modules in `myst.yml`, as in PE101.
- **Python 3.15:** every lab and key runs on Python 3.12 (the repository's `.venv`) and on Python
  3.15.2, in a second environment made with `uv venv --python 3.15` and the learner's packages
  plus `jupytext`, `nbgrader`, and `nbmake`. `tools/check_lab.py`, run with that environment's
  Python, runs the notebooks on 3.15. Every check cell also fails on the lab as learners get it.
- **Error messages:** the messages Module 1 quotes are the same on Python 3.12.3 and 3.15.2. A
  notebook leaves out Python's "Did you mean" suggestion for a name error (IPython 9.19.1), and the
  reading says so.

## Build checklist

Tick each line once its piece passes its checks.

- [x] Environment: Ruff and mypy pinned in `requirements.txt` and installed, and the lab tools
  (`tools/check_lab.py`, `tools/student_version.py`, and `nbgrader_config.py`)
- [x] Layout: syllabus (`README.md`), `setup.md`, `notation.md`, `latex/macros.tex`,
  `references.bib`, `ERRATA.md`, and `myst.yml`; `.gitignore` already covers `_build/` and
  `scratch/`
- [x] Module 1: reading, lab, and practice
- [x] Module 2: reading, lab, and practice
- [x] Module 3: reading, lab, and practice
- [x] Module 4: reading, lab, and practice
- [x] Module 5: reading, lab, and practice
- [x] PA1: graded notebook source, student version, and key
- [x] Module 6: reading, lab, and practice
- [x] Module 7: reading, lab, and practice
- [x] Module 8: reading, lab, and practice
- [x] PA2: graded notebook source, student version, and key
- [x] Self-test 1
- [x] Module 9: reading, lab, and practice
- [x] Module 10: reading, lab, and practice
- [x] Project 1: brief, checklist, rubric, and model game
- [x] Module 11: reading, lab, and practice
- [x] Module 12: reading, lab, and practice
- [x] Module 13: reading, lab, and practice
- [x] Self-test 2
- [x] Project 2: brief, data, acceptance tests, hidden tests, model solution, broken versions,
  rubric, and the project tools (`tools/check_project.py` and `tools/grade_project.py`)
- [x] Module 14: reading, lab, and practice
- [x] Module 15: reading, lab, and practice
- [x] Module 16: reading, lab, and practice
- [x] PA3: graded notebook source, student version, and key
- [x] Module 17: reading, lab, and practice
- [x] Module 18: reading, lab, and practice
- [x] Self-test 3
- [x] Capstone project: brief, checkpoints, rubric, and reviewers' notes
- [x] The course workflow, `.github/workflows/py101.yml`
- [x] The website: the course in `site/`, and `site/share.py` run for its preview image and the
  README's banner
- [x] Whole-course checks: notebooks, website build, leak search, alignment, answers,
  accessibility, links, and the rules' checks
