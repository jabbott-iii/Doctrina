r"""Check a PY101 Project 2 or capstone repository against its brief's checklist.

Usage: save this file next to your project's folder, not inside it. Then, in the project's
folder, run it with the Python in the project's virtual environment, which has the project's
tools. On macOS and Linux:

    .venv/bin/python ../check_project.py              for Project 2
    .venv/bin/python ../check_project.py --capstone   for the capstone's release

On Windows: .venv\Scripts\python ..\check_project.py, with --capstone for the capstone.

You can also give the project folder's path as an argument. The script changes nothing. It
prints one line per check, and exits with status 0 if every check passes and 1 if any fails.

For Project 2, it checks that the files the brief asks for are there, that requirements.txt pins
pytest, that .gitignore and the history keep generated files out, that the history has enough
commits, that the workflow runs pytest on every push, that test_acceptance.py is unchanged, and
that every test passes.

For the capstone, it checks that the files the brief asks for are there; that pyproject.toml
describes a package with a command, and sets up Ruff and mypy; that the package is installed in
editable mode at its version; that requirements-dev.txt pins pytest, Ruff, and mypy; that
.gitignore and the history keep generated files out; that the history has enough commits and a
merged branch; that the workflow runs all four checks on every push; that the package has at
least three classes, which DESIGN.md names; that an annotated tag marks the release; and that
Ruff, mypy, and pytest pass.

It can't judge what the rubric judges: whether your code is clear, your tests are thorough, your
design is sound, or your README helps a stranger. Score those with the rubric.
"""

import argparse
import ast
import hashlib
import importlib.metadata
import importlib.util
import os
import subprocess
import sys
import tomllib
from pathlib import Path

REQUIRED_FILES = [
    "readings.py", "weathersum.py", "test_acceptance.py", "requirements.txt", ".gitignore",
    "README.md", "LICENSE",
]
MIN_COMMITS = 10
# The SHA-256 hash of the published test_acceptance.py, with Windows line endings made "\n".
ACCEPTANCE_SHA256 = "ea3e677eb8221ae6999ee5fad7d8f9328df18e816516f8443d2091f799034621"
GENERATED = [
    "__pycache__", ".pytest_cache", ".venv", "venv", ".ipynb_checkpoints", ".mypy_cache",
    ".ruff_cache",
]

CAPSTONE_FILES = [
    "pyproject.toml", "README.md", "LICENSE", "CHANGELOG.md", "DESIGN.md", "requirements-dev.txt",
    ".gitignore",
]
CAPSTONE_MIN_COMMITS = 20
CAPSTONE_MIN_CLASSES = 3
TOOLS = ["pytest", "ruff", "mypy"]
WORKFLOW_STEPS = ["requirements-dev.txt", "ruff check", "ruff format --check", "mypy", "pytest"]


def git(folder, *args):
    """Run git in folder with args, and return its exit status and output."""
    try:
        result = subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True)
    except FileNotFoundError:
        return 127, "git isn't installed, or isn't on the PATH"
    return result.returncode, result.stdout.strip()


def check_files(folder):
    """Every file the brief asks for is there, with at least one test file of your own."""
    missing = [name for name in REQUIRED_FILES if not (folder / name).is_file()]
    if missing:
        return False, "missing: " + ", ".join(missing)
    own = [path.name for path in folder.glob("test_*.py") if path.name != "test_acceptance.py"]
    if not own:
        return False, "no test file of your own: name each one test_<something>.py"
    return True, "your tests: " + ", ".join(sorted(own))


def check_requirements(folder):
    """requirements.txt pins pytest to one version, such as pytest==9.2.0."""
    text = (folder / "requirements.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        name, _, version = line.strip().partition("==")
        if name.strip().lower() == "pytest" and version.strip():
            return True, line.strip()
    return False, "no line such as pytest==9.2.0"


def check_gitignore(folder):
    """.gitignore leaves out Python's cache and the virtual environment."""
    lines = [line.strip().strip("/") for line in
             (folder / ".gitignore").read_text(encoding="utf-8").splitlines()]
    missing = []
    if "__pycache__" not in lines:
        missing.append("__pycache__")
    if ".venv" not in lines and "venv" not in lines:
        missing.append("your virtual environment's folder, such as .venv")
    if missing:
        return False, "add " + " and ".join(missing)
    return True, "covers __pycache__ and the virtual environment"


def check_acceptance_tests(folder):
    """test_acceptance.py is the published file, unchanged."""
    text = (folder / "test_acceptance.py").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(text).hexdigest() != ACCEPTANCE_SHA256:
        return False, "it differs from the published file: download it again"
    return True, "unchanged"


def check_workflow(folder):
    """A workflow in .github/workflows runs pytest on every push."""
    workflows = sorted((folder / ".github" / "workflows").glob("*.y*ml"))
    for path in workflows:
        text = path.read_text(encoding="utf-8")
        if "push" in text and "pytest" in text and "requirements.txt" in text:
            return True, str(path.relative_to(folder))
    if not workflows:
        return False, "no .yml file in .github/workflows"
    return False, "no workflow installs requirements.txt and runs pytest on push"


def generated_files(folder):
    """Return the generated files that any commit in folder's history tracked."""
    status, output = git(folder, "log", "--all", "--name-only", "--format=")
    return sorted({line for line in output.splitlines()
                   if any(part in GENERATED for part in Path(line).parts)
                   or line.endswith(".pyc")})


def check_history(folder):
    """The history has at least 10 commits, and never tracked a generated file."""
    status, output = git(folder, "rev-list", "--count", "HEAD")
    if status != 0:
        return False, "not a Git repository with at least one commit"
    commits = int(output)
    tracked = generated_files(folder)
    if tracked:
        return False, f"generated files were committed, such as {tracked[0]}"
    if commits < MIN_COMMITS:
        return False, f"{commits} commits; the brief asks for at least {MIN_COMMITS}"
    return True, f"{commits} commits, with no generated files"


def check_tests(folder):
    """Every test passes, run with python -m pytest."""
    try:
        import pytest  # noqa: F401  (only checks that pytest is installed)
    except ImportError:
        return False, "pytest isn't installed: run this with the project's .venv Python"
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        cwd=folder, capture_output=True, text=True,
    )
    return result.returncode == 0, last_line(result)


CHECKS = [
    check_files, check_requirements, check_gitignore, check_acceptance_tests, check_workflow,
    check_history, check_tests,
]


def read_pyproject(folder):
    """Return the settings in folder's pyproject.toml, as a dictionary."""
    with open(folder / "pyproject.toml", "rb") as file:
        return tomllib.load(file)


def packages(folder):
    """Return the names of the packages in folder's src folder, in alphabetical order."""
    src = folder / "src"
    if not src.is_dir():
        return []
    return sorted(path.name for path in src.iterdir() if (path / "__init__.py").is_file())


def run_module(folder, *args):
    """Run python -m with args in folder, and return the result, without color or cache files."""
    environment = {**os.environ, "NO_COLOR": "1"}
    environment.pop("FORCE_COLOR", None)
    return subprocess.run(
        [sys.executable, "-B", "-m", *args], cwd=folder, capture_output=True, text=True,
        env=environment,
    )


def last_line(result):
    """Return the line that sums up a tool's output: its "Found ..." line, or else its last."""
    lines = (result.stdout.strip() or result.stderr.strip()).splitlines()
    found = [line for line in lines if line.startswith("Found ")]
    return (found or lines or ["no output"])[-1]


def check_capstone_files(folder):
    """Every file the brief asks for is there, with a package in src and tests in tests."""
    missing = [name for name in CAPSTONE_FILES if not (folder / name).is_file()]
    if missing:
        return False, "missing: " + ", ".join(missing)
    found = packages(folder)
    if not found:
        return False, "no package in src: it needs a folder such as src/<name>/__init__.py"
    tests = sorted(path.name for path in (folder / "tests").glob("test_*.py"))
    if not tests:
        return False, "no tests in tests: name each file test_<something>.py"
    return True, f"the package {', '.join(found)}, and {len(tests)} test files"


def check_pyproject(folder):
    """pyproject.toml names a build backend, the project, and a command, and sets up the tools."""
    settings = read_pyproject(folder)
    project = settings.get("project", {})
    missing = []
    if "build-backend" not in settings.get("build-system", {}):
        missing.append("build-backend in [build-system]")
    missing += [f"{key} in [project]" for key in ("name", "version", "requires-python")
                if key not in project]
    scripts = project.get("scripts", {})
    if not scripts or not all(":" in str(target) for target in scripts.values()):
        missing.append('a command in [project.scripts], such as name = "package.cli:main"')
    tool = settings.get("tool", {})
    selected = tool.get("ruff", {}).get("lint", {}).get("select", [])
    rules = [] if "ALL" in selected else [rule for rule in "EFIB" if rule not in selected]
    if rules:
        missing.append(f"{', '.join(rules)} in [tool.ruff.lint]'s select")
    if tool.get("mypy", {}).get("strict") is not True:
        missing.append("strict = true in [tool.mypy]")
    if missing:
        return False, "it needs " + "; ".join(missing)
    return True, f"{project['name']} {project['version']}, with the command {', '.join(scripts)}"


def check_installed(folder):
    """The package is installed here in editable mode, at the version in pyproject.toml."""
    project = read_pyproject(folder).get("project", {})
    name, wanted = project.get("name"), project.get("version")
    if not name or not wanted:
        return False, "pyproject.toml needs a name and a version in [project]"
    try:
        installed = importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return False, f"{name} isn't installed: run python -m pip install -e . with this Python"
    if installed != wanted:
        return False, f"{name} {installed} is installed, but pyproject.toml says {wanted}: " \
            "install it again"
    src = (folder / "src").resolve()
    for package in packages(folder):
        spec = importlib.util.find_spec(package)
        origin = None if spec is None else spec.origin
        if origin is None or not Path(origin).resolve().is_relative_to(src):
            return False, f"{package} isn't imported from this folder's src: install it with -e"
    return True, f"{name} {installed}, from src"


def check_dev_requirements(folder):
    """requirements-dev.txt pins pytest, Ruff, and mypy, at the versions installed here."""
    pins = {}
    for line in (folder / "requirements-dev.txt").read_text(encoding="utf-8").splitlines():
        name, _, version = line.partition("#")[0].partition("==")
        if version.strip():
            pins[name.strip().lower()] = version.strip()
    missing = [tool for tool in TOOLS if tool not in pins]
    if missing:
        return False, "pin " + ", ".join(missing) + " with ==, in the form pytest==9.2.0"
    for tool in TOOLS:
        try:
            installed = importlib.metadata.version(tool)
        except importlib.metadata.PackageNotFoundError:
            return False, f"{tool} isn't installed: python -m pip install -r requirements-dev.txt"
        if installed != pins[tool]:
            return False, f"{tool}=={pins[tool]} is pinned, but {installed} is installed here"
    return True, ", ".join(f"{tool}=={pins[tool]}" for tool in TOOLS)


def check_capstone_workflow(folder):
    """A workflow in .github/workflows runs Ruff, mypy, and pytest on every push."""
    workflows = sorted((folder / ".github" / "workflows").glob("*.y*ml"))
    if not workflows:
        return False, "no .yml file in .github/workflows"
    best = None
    for path in workflows:
        text = path.read_text(encoding="utf-8")
        missing = [step for step in WORKFLOW_STEPS if step not in text]
        if "push" not in text:
            missing.insert(0, "on: [push]")
        if not missing:
            return True, str(path.relative_to(folder))
        if best is None or len(missing) < len(best[1]):
            best = (path, missing)
    path, missing = best
    return False, f"{path.relative_to(folder)} doesn't have: {', '.join(missing)}"


def check_capstone_history(folder):
    """The history has at least 20 commits and a merge, and never tracked a generated file."""
    status, output = git(folder, "rev-list", "--count", "HEAD")
    if status != 0:
        return False, "not a Git repository with at least one commit"
    commits = int(output)
    tracked = generated_files(folder)
    if tracked:
        return False, f"generated files were committed, such as {tracked[0]}"
    if commits < CAPSTONE_MIN_COMMITS:
        return False, f"{commits} commits; the brief asks for at least {CAPSTONE_MIN_COMMITS}"
    status, merges = git(folder, "rev-list", "--merges", "--count", "HEAD")
    if status != 0 or int(merges) == 0:
        return False, "no merge commit: merge a branch with git merge --no-ff <branch>"
    merged = "1 merge" if merges == "1" else f"{merges} merges"
    return True, f"{commits} commits, with {merged} and no generated files"


def is_exception(node):
    """Return whether a class statement makes an exception, from its base classes' names."""
    return any(ast.unparse(base).endswith(("Error", "Exception", "Warning")) for base in node.bases)


def check_classes(folder):
    """The package defines at least three classes, besides exceptions, and DESIGN.md names them."""
    names = []
    for path in sorted((folder / "src").rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as error:
            return False, f"{path.relative_to(folder)} has a syntax error on line {error.lineno}"
        names += [node.name for node in ast.walk(tree)
                  if isinstance(node, ast.ClassDef) and not is_exception(node)]
    if len(names) < CAPSTONE_MIN_CLASSES:
        return False, f"{len(names)} classes; the brief asks for at least {CAPSTONE_MIN_CLASSES}"
    design = (folder / "DESIGN.md").read_text(encoding="utf-8")
    unnamed = [name for name in names if name not in design]
    if unnamed:
        return False, "DESIGN.md doesn't name " + ", ".join(unnamed)
    return True, ", ".join(names)


def check_release(folder):
    """An annotated tag marks the release, with pyproject.toml's version and a changelog entry."""
    version = read_pyproject(folder).get("project", {}).get("version", "")
    major = str(version).split(".")[0]
    if not major.isdigit() or int(major) < 1:
        return False, f"the version is {version!r}: release 1.0.0 or later"
    tag = f"v{version}"
    status, kind = git(folder, "cat-file", "-t", tag)
    if status != 0:
        return False, f'no tag {tag}: commit the release, then git tag -a {tag} -m "..."'
    if kind != "tag":
        return False, f"{tag} isn't an annotated tag: git tag -d {tag}, then make it with -a"
    status, _ = git(folder, "merge-base", "--is-ancestor", tag, "HEAD")
    if status != 0:
        return False, f"{tag} isn't in the current branch's history"
    status, tagged = git(folder, "show", f"{tag}:pyproject.toml")
    tagged_version = None
    if status == 0:
        tagged_version = tomllib.loads(tagged).get("project", {}).get("version")
    if tagged_version != version:
        return False, f"{tag} marks a commit whose version is {tagged_version}: move the tag to " \
            "the release commit"
    if f"## [{version}]" not in (folder / "CHANGELOG.md").read_text(encoding="utf-8"):
        return False, f"CHANGELOG.md has no heading ## [{version}]"
    return True, f"{tag}, with its entry in CHANGELOG.md"


def check_ruff(folder):
    """Ruff finds nothing to fix, and every file is formatted."""
    if importlib.util.find_spec("ruff") is None:
        return False, "Ruff isn't installed: python -m pip install -r requirements-dev.txt"
    lint = run_module(folder, "ruff", "check", "--no-cache")
    if lint.returncode != 0:
        return False, f"ruff check: {last_line(lint)}"
    layout = run_module(folder, "ruff", "format", "--check", "--no-cache")
    if layout.returncode != 0:
        return False, f"ruff format --check: {last_line(layout)}"
    return True, "ruff check and ruff format --check pass"


def check_mypy(folder):
    """mypy finds no errors in src."""
    if importlib.util.find_spec("mypy") is None:
        return False, "mypy isn't installed: python -m pip install -r requirements-dev.txt"
    result = run_module(folder, "mypy", "--cache-dir", os.devnull, "src")
    return result.returncode == 0, last_line(result)


CAPSTONE_CHECKS = [
    check_capstone_files, check_pyproject, check_installed, check_dev_requirements,
    check_gitignore, check_capstone_workflow, check_capstone_history, check_classes,
    check_release, check_ruff, check_mypy, check_tests,
]


def main():
    parser = argparse.ArgumentParser(
        description="Check a PY101 project against its brief's checklist."
    )
    parser.add_argument("--capstone", action="store_true",
                        help="check the capstone's release, instead of Project 2")
    parser.add_argument("folder", nargs="?", default=".",
                        help="the project's folder (default: the current folder)")
    args = parser.parse_args()
    folder = Path(args.folder).resolve()
    if args.capstone:
        checks = CAPSTONE_CHECKS
        if not (folder / "pyproject.toml").is_file() and not (folder / "README.md").is_file():
            sys.exit(f"error: {folder} doesn't look like a capstone folder")
    else:
        checks = CHECKS
        if not (folder / "weathersum.py").is_file():
            if (folder / "pyproject.toml").is_file():
                sys.exit(f"error: {folder} looks like a capstone: add --capstone")
            if not (folder / "README.md").is_file():
                sys.exit(f"error: {folder} doesn't look like a Project 2 folder")
    failed = 0
    for check in checks:
        try:
            passed, detail = check(folder)
        except (OSError, ValueError) as error:
            passed, detail = False, f"couldn't check: {error}"
        failed += not passed
        what = check.__doc__.splitlines()[0]
        print(f"{'ok  ' if passed else 'FAIL'}  {what}\n      {detail}")
    if failed:
        print(f"\n{failed} of {len(checks)} checks failed.")
        sys.exit(1)
    print(f"\nAll {len(checks)} checks passed. Now score your project with the rubric.")


if __name__ == "__main__":
    main()
