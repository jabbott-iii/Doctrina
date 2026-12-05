"""Gather the evidence a reviewer needs to score a PY101 Project 2 repository with its rubric.

Usage, from the repository's root with the notebook environment active:

    python courses/py101/tools/grade_project.py path/to/learner/project

This is a reviewer's tool, and it reads the answer material in solutions/project2/. It never
changes the learner's folder: it works on copies in a temporary folder. It runs the learner's
code and tests, which can do anything a program can, so run it only on a project you have read,
or inside a throwaway container or virtual machine.

1. The specification: the published acceptance tests and the reviewer's hidden tests
   (solutions/project2/test_hidden.py) run on the learner's tool.
2. The learner's own tests: every test_*.py file except test_acceptance.py runs on the model
   solution (solutions/project2/weathersum/), and then on each copy of it with one planted bug
   (solutions/project2/broken.py). Tests that fail on the model are left out of the second step.
   A planted bug is caught when a test that passed on the model fails.
3. The repository: the checks from tools/check_project.py, on the learner's own folder.

The script prints a report. The scores are the reviewer's: solutions/project2/README.md says how
the report maps to the rubric.
"""

import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
COURSE = TOOLS.parent
PUBLISHED = COURSE / "assignments" / "project2" / "test_acceptance.py"
SOLUTIONS = COURSE / "solutions" / "project2"
MODEL = SOLUTIONS / "weathersum"
SKIP = shutil.ignore_patterns(".git", ".venv", "venv", "__pycache__", ".pytest_cache")
TIMEOUT = 300

sys.path.insert(0, str(SOLUTIONS))
sys.path.insert(0, str(TOOLS))
from broken import BROKEN  # noqa: E402
import check_project  # noqa: E402


def run_pytest(folder, files):
    """Run pytest on files in folder, and return each test's outcome by its ID."""
    report = Path(folder) / "report.xml"
    try:
        subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "--continue-on-collection-errors", f"--junitxml={report}", *files],
            cwd=folder, capture_output=True, text=True, stdin=subprocess.DEVNULL,
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return {"(every test)": f"timed out after {TIMEOUT} s"}
    if not report.exists():
        return {"(every test)": "pytest wrote no report"}
    outcomes = {}
    for case in ElementTree.parse(report).getroot().iter("testcase"):
        if case.get("classname"):
            test_id = f"{case.get('classname')}::{case.get('name')}"
        else:
            test_id = f"{case.get('name')} (the whole file: it couldn't be imported)"
        outcome = "passed"
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                outcome = child.tag
        outcomes[test_id] = outcome
    report.unlink()
    return outcomes


def copy_project(source, destination):
    """Copy a project folder, without Git's data, environments, or caches."""
    shutil.copytree(source, destination, ignore=SKIP)


def print_outcomes(title, outcomes):
    """Print how many tests passed, and name each test that didn't."""
    passed = [test for test, outcome in outcomes.items() if outcome == "passed"]
    print(f"   {title}: {len(passed)} of {len(outcomes)} pass")
    for test, outcome in outcomes.items():
        if outcome != "passed":
            print(f"     {outcome}: {test}")


def check_specification(project, work):
    """Run the published and hidden tests on the learner's tool."""
    print("1. The specification")
    folder = work / "specification"
    copy_project(project, folder)
    shutil.copy(PUBLISHED, folder / "test_acceptance.py")
    shutil.copy(SOLUTIONS / "test_hidden.py", folder / "test_hidden.py")
    print_outcomes("Acceptance tests", run_pytest(folder, ["test_acceptance.py"]))
    print_outcomes("Hidden tests", run_pytest(folder, ["test_hidden.py"]))


def model_copy(project, folder, bug=None):
    """Copy the learner's project to folder, with the model's code in place of the learner's."""
    copy_project(project, folder)
    (folder / "test_acceptance.py").unlink(missing_ok=True)
    for name in ["readings.py", "weathersum.py"]:
        text = (MODEL / name).read_text(encoding="utf-8")
        if bug is not None and bug[0] == name:
            assert text.count(bug[1]) == 1, f"broken.py's text isn't in {name}: {bug[1]!r}"
            text = text.replace(bug[1], bug[2])
        (folder / name).write_text(text, encoding="utf-8")


def check_own_tests(project, work):
    """Run the learner's tests on the model, then on each planted bug."""
    files = sorted(path.name for path in project.glob("test_*.py")
                   if path.name != "test_acceptance.py")
    print(f"2. The learner's own tests ({', '.join(files) or 'none'})")
    if not files:
        print("   No test files of their own: none of the planted bugs is caught.")
        return
    folder = work / "model"
    model_copy(project, folder)
    on_model = run_pytest(folder, files)
    print_outcomes("On the model solution", on_model)
    if any(outcome != "passed" for outcome in on_model.values()):
        print("     These are left out below. Check why: a test of the learner's own feature,\n"
              "     or of wording the specification leaves open, fails on the model.")
    good = [test for test, outcome in on_model.items() if outcome == "passed"]
    missed = []
    for number, (what, bug) in enumerate(BROKEN.items(), start=1):
        folder = work / f"bug{number}"
        model_copy(project, folder, bug)
        outcomes = run_pytest(folder, files)
        if all(outcomes.get(test) == "passed" for test in good):
            missed.append(what)
    print(f"   Planted bugs caught: {len(BROKEN) - len(missed)} of {len(BROKEN)}")
    for what in missed:
        print(f"     missed: a version that {what}")


def check_repository(project):
    """Run check_project.py's checks on the learner's folder."""
    print("3. The repository")
    for check in check_project.CHECKS:
        if check is check_project.check_tests:
            continue
        try:
            passed, detail = check(project)
        except (OSError, ValueError) as error:
            passed, detail = False, f"couldn't check: {error}"
        what = check.__doc__.splitlines()[0]
        print(f"   {'ok  ' if passed else 'FAIL'}  {what}\n         {detail}")
    status, log = check_project.git(project, "log", "--reverse", "--format=%s")
    if status == 0:
        print("   The history, oldest first:")
        for line in log.splitlines():
            print(f"     {line}")


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python grade_project.py path/to/learner/project")
    project = Path(sys.argv[1]).resolve()
    if not (project / "readings.py").is_file():
        sys.exit(f"error: no readings.py in {project}")
    print(f"Project 2 report for {project.name}\n")
    with tempfile.TemporaryDirectory() as work:
        check_specification(project, Path(work))
        check_own_tests(project, Path(work))
    check_repository(project)


if __name__ == "__main__":
    main()
