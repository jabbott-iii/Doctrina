# %% [markdown]
# # Lab 18: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.
#
# The lab installs a package with pip, so run the checker with a Python that has pip, Ruff, and
# mypy, and an internet connection the first time (pip downloads Hatchling).

# %% [markdown]
# ## Exercise L18.1
#
# The reading's `pyproject.toml` without `readme`, `license`, and `license-files`. pip asks the
# backend in `[build-system]` to build the package; `[project.scripts]` makes the command, as
# `module:function`.
#
# Common mistakes: `wordtally = "wordtally.cli.main"`, with a dot where the colon goes, which pip
# refuses with `Invalid script entry point: ... A callable suffix is required` (the check catches
# it before installing); `version = 0.1.0` without quotation marks, which isn't valid TOML (the
# check prints the parse error); `requires-python = "3.12"`, which isn't a valid version
# specifier, because it needs an operator such as `>=`; leaving out `[build-system]`, which makes
# pip fall back to setuptools (the lab's `install` refuses to try); and writing the tables below
# the `[tool...]` tables, which works, but puts the project's description at the end.

# %% tags=["answer-L18.1"]
# %%writefile scratch/lab18/wordtally/pyproject.toml
[build-system]
requires = ["hatchling >= 1.26"]
build-backend = "hatchling.build"

[project]
name = "wordtally"
version = "0.1.0"
description = "Print the most common words in a text file."
requires-python = ">=3.12"
dependencies = []

[project.scripts]
wordtally = "wordtally.cli:main"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B"]

[tool.mypy]
strict = true

# %% [markdown]
# ## Exercise L18.2
#
# An editable install points the environment at `src`, so the heading shows at once. The version
# is part of the details pip recorded at install time, so `--version` still prints 0.1.0 until
# the package is installed again; then it prints 0.1.1. Learners who answer `p2 = "wordtally
# 0.1.1"` think the command reads `pyproject.toml` when it runs.

# %% tags=["answer-L18.2"]
p1 = True
p2 = "wordtally 0.1.0"
p3 = "wordtally 0.1.1"

# %% [markdown]
# ## Exercise L18.3
#
# Ruff reports six findings: I001 (the imports), F401 (`os`), B006 (`seen=[]`), E722 (the bare
# `except`), F541 (the f-string with no placeholders), and E741 (`l`). B006 is the real bug: the
# default list is made once, so the second call starts with the first call's words, and
# `longest_words("dddd e")` returns `["ccc", "bb", "a", "dddd", "e"]` after
# `longest_words("a bb ccc", 2)`. `count_words` returns each word once, as a key, so `seen` was
# never needed: sorting the keys by length and slicing is the whole function. `sorted` is stable,
# so words of the same length keep the order in which they first appear.
#
# `read_text` catches `OSError`, which covers a missing file and a file it may not read, and the
# message now says which file and why. A file that isn't UTF-8 raises `UnicodeDecodeError`, a
# `ValueError`; catching it too, as `(OSError, UnicodeDecodeError)`, also passes the check, and
# matches the docstring better. `sentence_count` only needs a clearer name for its list.
#
# Common mistakes: `seen: list[str] | None = None` with `if seen is None: seen = []`, which is
# correct but keeps a parameter nobody should pass; `except Exception:`, which passes Ruff (E722
# is only about a bare `except`) but catches the `TypeError` from `read_text(None)`, which the
# check catches; renaming `l` to `I` or `O`, which E741 also reports; and fixing the findings
# with `python -m ruff check --fix` in a terminal and then rerunning the cell, which writes the
# old code back.

# %% tags=["answer-L18.3"]
# %%writefile scratch/lab18/wordtally/src/wordtally/report.py
"""Questions about the words in a text."""

import re
import sys

from wordtally.counting import count_words


def longest_words(text: str, limit: int = 5) -> list[str]:
    """Return up to limit different words from text, longest first."""
    return sorted(count_words(text), key=len, reverse=True)[:limit]


def read_text(path: str) -> str:
    """Return the text of a UTF-8 file, or an empty string if the file can't be read."""
    try:
        with open(path, encoding="utf-8") as file:
            return file.read()
    except OSError as error:
        print(f"wordtally: can't read {path}: {error}", file=sys.stderr)
        return ""


def sentence_count(text: str) -> int:
    """Return the number of sentences in text, each ending with ".", "!", or "?"."""
    pieces = re.split(r"[.!?]+", text)
    return len([piece for piece in pieces if piece.strip()])

# %% [markdown]
# ## Exercise L18.4
#
# mypy first reports three errors: `most_common` returns `None` against its `-> str` (line 10),
# `mean_length` returns a `float` against its `-> int` (line 16), and `describe` has no hints
# (line 19). Changing the first hint to `str | None` makes the fourth appear, on line 22:
# `Item "None" of "str | None" has no attribute "upper"`. That is the crash `describe("")`
# would cause, and the `if word is None` check removes it. `mean_length` divides with `/`, which
# always gives a `float`, so the hint changes, not the code.
#
# Common mistakes: `return sum(...) // len(words)` to keep the `-> int`, which mypy accepts but
# which turns 1.5 into 1, and the check catches; `return ""` from `most_common` instead of `None`,
# which mypy accepts, but which breaks the docstring's promise and the check's `is None`;
# `word = most_common(text) or ""`, which hides the empty case instead of handling it; and
# `assert word is not None`, which narrows the type for mypy but crashes on an empty text.

# %% tags=["answer-L18.4"]
# %%writefile scratch/lab18/wordtally/src/wordtally/stats.py
"""Statistics about the words in a text."""

from wordtally.counting import count_words


def most_common(text: str) -> str | None:
    """Return the most common word in text, or None if the text has no words."""
    counts = count_words(text)
    if not counts:
        return None
    return max(counts, key=lambda word: counts[word])


def mean_length(words: list[str]) -> float:
    """Return the mean length of words, in letters; words must not be empty."""
    return sum(len(word) for word in words) / len(words)


def describe(text: str) -> str:
    """Return a sentence about the most common word in text."""
    word = most_common(text)
    if word is None:
        return "The text has no words."
    return f"The most common word is {word.upper()}."

# %% [markdown]
# ## Exercise L18.5
#
# A fix raises PATCH, a new option raises MINOR and resets PATCH, and removing an option breaks
# every script that uses it, so it raises MAJOR and resets the other two. A release with a feature
# and a fix takes the larger raise, MINOR. `version_key` splits on dots and converts each part,
# so tuples compare number by number: `(1, 9, 12) < (1, 10, 0)` because 9 < 10.
#
# Common mistakes: `"2.4.1"` for the new option (PATCH isn't reset); `"3.3.1"` for the removed
# option; `"2.4.1"` for the release with two changes, counting each change separately; and
# `version_key` returning a list of strings, which still compares `"10" < "9"`.

# %% tags=["answer-L18.5"]
next_version = {
    "fixes a crash on empty files": "2.3.2",
    "adds a --min-length option": "2.4.0",
    "removes the --top option": "3.0.0",
    "adds a --json option, and fixes a crash on empty files": "2.4.0",
}


def version_key(text):
    """Return a key that sorts version numbers such as "1.10.0" in order."""
    return tuple(int(part) for part in text.split("."))

# %% [markdown]
# ## Exercise L18.6
#
# Three of the five commits change something for a user: the new `--top` option (Added), the new
# layout of the output (Changed), and the crash that no longer happens (Fixed). Splitting the
# counting code and adding tests change nothing a user can see, so they stay in the Git history
# only. Each entry says what changed for the user, in their terms.
#
# Common mistakes: listing all five commits, as `git log` would; putting the layout under Fixed
# (nothing was broken); leaving the entries under `## [Unreleased]` as well as copying them to
# 1.0.0; and writing the date as `December 4, 2026` or `04/12/2026`, where the format, and the
# check, use `2026-12-04`.

# %% tags=["answer-L18.6"]
# %%writefile scratch/lab18/wordtally/CHANGELOG.md
# Changelog

The notable changes to wordtally, newest first. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and wordtally uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-04

### Added

- The `--top` option, which sets how many words to print.

### Changed

- Each word's count is printed in a column after the words.

### Fixed

- `wordtally` no longer crashes on a file that isn't UTF-8; it prints an error message instead.

## [0.1.0] - 2026-11-30

### Added

- The `wordtally` command, which prints the most common words in a text file.

# %% [markdown]
# ## Exercise L18.7
#
# The reading's workflow, with wordtally's names. The pins come from the versions the setup cell
# printed: pytest 9.2.0, Ruff 0.17.6, and mypy 2.4.1 in the course's environment. If a learner's
# environment has other versions, their pins must match theirs, and the check compares with
# `importlib.metadata.version`, so the key's pins are right only for the course's versions.
#
# Common mistakes: `python-version: 3.12` without quotation marks, which YAML reads as a number;
# `ruff` without a version; one step that runs all four checks with `&&`, which works, but the
# run's page then shows only that the one step failed; and forgetting `-e .`, so pytest can't
# import `wordtally`.

# %% tags=["answer-L18.7-requirements"]
# %%writefile scratch/lab18/wordtally/requirements-dev.txt
pytest==9.2.0
ruff==0.17.6
mypy==2.4.1

# %% tags=["answer-L18.7-workflow"]
# %%writefile scratch/lab18/wordtally/.github/workflows/checks.yml
name: "Checks"

on: [push]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - name: "Check out the repository"
        uses: actions/checkout@v7
      - name: "Set up Python"
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: "Install wordtally and the tools"
        run: python -m pip install -r requirements-dev.txt -e .
      - name: "Lint"
        run: python -m ruff check
      - name: "Check the formatting"
        run: python -m ruff format --check
      - name: "Check the types"
        run: python -m mypy src
      - name: "Run the tests"
        run: python -m pytest

# %% [markdown]
# ## Exercise L18.8
#
# The order matters: the version changes first, the install records it, the commit saves it, and
# the tag names that commit. `git add pyproject.toml` stages the only changed file.
#
# Common mistakes: tagging before committing, which puts the tag on the commit before the release
# (the check says so); `git tag v1.0.0` without `-a`, which makes a lightweight tag with no
# message; and forgetting to install again, so `wordtally --version` still prints 0.1.1.
# `git commit -am "Release 1.0.0"` in place of the two commands works too, because the only
# change is to a file Git already tracks.

# %% tags=["answer-L18.8"]
set_version("1.0.0")
install()
git("add pyproject.toml")
git('commit -m "Release 1.0.0"')
git('tag -a v1.0.0 -m "wordtally 1.0.0"')
