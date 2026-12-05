"""Build a Git repository from the model capstone, with a history that meets the brief.

Usage: python build_repository.py DESTINATION

DESTINATION must not exist yet. The script copies habitlog/ there and commits it step by step,
as a learner might: 20 commits, with a branch merged with --no-ff, a release commit that sets
version 1.0.0, and an annotated tag, v1.0.0. The commits use a placeholder identity and fixed
dates, and ignore the computer's own Git settings, so every run makes the same history.

The course workflow runs tools/check_project.py --capstone on the result, to check the checker.
"""

import os
import subprocess
import sys
from pathlib import Path

MODEL = Path(__file__).parent / "habitlog"

# Each step: the branch to commit on, the files to commit, and the message, oldest first.
# "merge" merges the branch named in the files column into main.
STEPS = [
    ("main", [".gitignore"], "Add a .gitignore for Python's caches, environments, and databases"),
    ("main", ["DESIGN.md"], "Add the design note: what habitlog does, its data, and its classes"),
    ("main", ["requirements-dev.txt"], "Pin pytest, Ruff, and mypy for development"),
    ("main", ["pyproject.toml"], "Describe the package in pyproject.toml, at version 0.1.0"),
    ("main", ["src/habitlog/__init__.py"], "Read the version from the package's metadata"),
    ("main", ["tests/test_habits.py"], "Add tests for Habit and History"),
    ("main", ["src/habitlog/habits.py"], "Add Habit and History, which count a habit's days"),
    ("main", ["tests/test_store.py"], "Add tests for HabitStore"),
    ("main", ["src/habitlog/store.py"], "Keep habits and check-ins in SQLite with HabitStore"),
    ("main", [".github/workflows/checks.yml"], "Run Ruff, mypy, and pytest on every push"),
    ("report", ["tests/test_report.py"], "Add tests for the weekly report"),
    ("report", ["src/habitlog/report.py"], "Add the weekly report, with each habit's streak"),
    ("main", ["LICENSE"], "Add the MIT License"),
    ("merge", ["report"], "Merge branch 'report'"),
    ("main", ["tests/test_cli.py"], "Add tests for the command line"),
    ("main", ["src/habitlog/cli.py"], "Add the habitlog command: add, done, report, and remove"),
    ("main", ["src/habitlog/__main__.py"], "Let python -m habitlog run the command"),
    ("main", ["README.md"], "Add a README with real runs"),
    ("main", ["CHANGELOG.md"], "Add a changelog, with version 0.1.0"),
    ("main", ["pyproject.toml", "CHANGELOG.md"], "Release 1.0.0"),
]


def git(folder, day, *args):
    """Run git in folder with args, as the placeholder learner on day (2026-11-DD)."""
    stamp = f"2026-{day} 12:00:00 +0000"
    environment = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
        "GIT_AUTHOR_NAME": "PY101 Learner", "GIT_AUTHOR_EMAIL": "learner@example.com",
        "GIT_COMMITTER_NAME": "PY101 Learner", "GIT_COMMITTER_EMAIL": "learner@example.com",
        "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp,
    }
    subprocess.run(["git", *args], cwd=folder, env=environment, check=True, capture_output=True)


def before_release(text, name):
    """Return a file's text as it was before the release commit."""
    if name == "pyproject.toml":
        return text.replace('version = "1.0.0"', 'version = "0.1.0"')
    if name == "CHANGELOG.md":
        start = text.index("## [1.0.0]")
        return text[:start] + text[text.index("## [0.1.0]"):]
    return text


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python build_repository.py DESTINATION")
    destination = Path(sys.argv[1])
    if destination.exists():
        sys.exit(f"error: {destination} exists already")
    destination.mkdir(parents=True)
    git(destination, "11-09", "init", "--initial-branch=main")
    branches = {"main"}
    current = "main"
    for number, (branch, files, message) in enumerate(STEPS):
        day = "12-04" if message == "Release 1.0.0" else f"11-{9 + number:02d}"
        if branch == "merge":
            git(destination, day, "switch", "main")
            git(destination, day, "merge", "--no-ff", "--no-edit", files[0])
            current = "main"
            continue
        if branch != current:
            git(destination, day, "switch", *([] if branch in branches else ["-c"]), branch)
            branches.add(branch)
            current = branch
        for name in files:
            text = (MODEL / name).read_text(encoding="utf-8")
            if message != "Release 1.0.0":
                text = before_release(text, name)
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        git(destination, day, "add", *files)
        git(destination, day, "commit", "-m", message)
    git(destination, "12-04", "tag", "-a", "v1.0.0", "-m", "habitlog 1.0.0")
    git(destination, "12-04", "branch", "-d", "report")
    print(f"Built {destination}: {len(STEPS)} commits, tagged v1.0.0.")


if __name__ == "__main__":
    main()
