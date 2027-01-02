#!/usr/bin/env python3
"""Check a project's dual license, and correct its source headers.

    python3 dual_license.py check [FOLDER]
    python3 dual_license.py package FILE ...
    python3 dual_license.py headers --holder "Example Corp." [--add] FILE ...
    python3 dual_license.py copy [FOLDER] TO

`check` changes nothing. It compares the project's license files, word for word, with the official
texts in the assets folder beside this script's folder. It reads the license field of each
manifest, and it finds packages, READMEs, and source headers that don't offer both licenses. It
exits with 1 if it finds a problem. It leaves out folders that hold other projects' work, such as
vendor/, and the skills of coding agents, such as those in .claude/skills/, and says which. Name a
skill that the project wrote with --own, here and for `headers`.

`package` changes nothing either. It reads packages that are already built, such as `.crate`,
`.tgz`, `.whl`, `.gem`, `.nupkg`, and `.jar` files, and checks that each one holds both texts.

`headers` rewrites the license lines at the top of the files you name, so they offer both licenses,
and with --add it also gives a header to files that have none. A folder stands for the project's
own files of code in it. It leaves a file alone when the file names another copyright holder or
another license, and says so.

`copy` copies the project's files as they are now, without Git's history and without what Git
ignores, to a new or empty folder.

It needs Python 3.9 or later, and 3.11 or later to read TOML manifests such as Cargo.toml. It
installs nothing, and uses no network.
"""

from __future__ import annotations

import argparse
import difflib
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path
from typing import Any, BinaryIO, Callable, NamedTuple

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 and earlier
    tomllib = None  # type: ignore[assignment]

EXPRESSION = "MIT OR Apache-2.0"
DUAL = {"mit", "apache-2.0"}
ASSETS = Path(__file__).resolve().parents[1] / "assets"
# The hash of https://www.apache.org/licenses/LICENSE-2.0.txt.
APACHE_SHA256 = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"
TITLES = {"apache": "Apache License", "mit": "MIT License"}
NAMES = {"apache": "LICENSE-APACHE", "mit": "LICENSE-MIT"}

# Folders that hold other projects' work. `check` leaves them out, and says so.
THIRD_PARTY = {
    "vendor", "vendored", "_vendor", "third_party", "third-party", "thirdparty", "3rdparty",
    "node_modules", "bower_components", "Pods", "Carthage", "third-party-licenses", ".tessl",
}
# Folders to pass over when Git can't list the project's files.
BUILT = {".git", ".hg", ".svn", ".venv", "venv", "__pycache__", "target", "build", "dist"}


# --- Comparing a text with a license ---------------------------------------------------------

# The SPDX matching guidelines say what doesn't count as a difference: line breaks, capitals, list
# markers, the kind of quotation mark or dash, and http or https. Markdown's marks don't either.
SAME = str.maketrans({
    "\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'",
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u00a0": " ",
})
MARKER = re.compile(r"\(?(?:[a-z]|\d{1,2}|i{2,3}|iv)[.)]|[-*•=]+")


class Word(NamedTuple):
    text: str
    line: int


def words(text: str) -> list[Word]:
    """Split a text into the words that count in a comparison, each with its line number."""
    found = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.translate(SAME).lower().replace("https://", "http://")
        line = re.sub(r"<(http[^>\s]*)>", r"\1", line)
        line = re.sub(r"(?<!\S)[`#>*_]+|[`*_]+(?!\S)", " ", line)
        found += [Word(word, number) for word in line.split() if not MARKER.fullmatch(word)]
    return found


def plain(text: str) -> list[str]:
    return [word.text for word in words(text)]


def position(part: list[str], whole: list[str]) -> int:
    """Return the index of the first place where `part` stands in `whole`, or -1."""
    text = f" {' '.join(whole)} "
    at = text.find(f" {' '.join(part)} ")
    return -1 if at < 0 else text[:at].count(" ")


class Official(NamedTuple):
    apache: list[str]  # the terms, without the title before them or the appendix after them
    appendix: list[str]
    notice: list[str]  # the notice that the appendix says to put in each file
    mit: list[str]


def official() -> Official:
    """Read the official texts, and stop if one of them isn't what its publisher offers."""

    def find(part: str, text: list[str], name: str) -> int:
        at = position(plain(part), text)
        if at < 0:
            sys.exit(f"{ASSETS / name} isn't the official text. Install the skill again.")
        return at

    data = (ASSETS / NAMES["apache"]).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != APACHE_SHA256:
        sys.exit(f"{ASSETS / NAMES['apache']} isn't the official text. Install the skill again.")
    apache = plain(data.decode("utf-8"))
    start = find('Definitions. "License" shall mean', apache, NAMES["apache"])
    end = find("END OF TERMS AND CONDITIONS", apache, NAMES["apache"])
    appendix = find("APPENDIX: How to apply", apache, NAMES["apache"])
    notice = find("Licensed under the Apache License, Version 2.0", apache, NAMES["apache"])
    mit = plain((ASSETS / NAMES["mit"]).read_text(encoding="utf-8"))
    return Official(apache[start:end], apache[appendix:], apache[notice:],
                    mit[find("Permission is hereby", mit, NAMES["mit"]):])


class Difference(NamedTuple):
    line: int
    wants: str  # the license's words, which may be none
    has: str  # the file's words, which may be none

    def __str__(self) -> str:
        if not self.has:
            return f"line {self.line}: leaves out {quote(self.wants)}"
        if not self.wants:
            return f"line {self.line}: adds {quote(self.has)}"
        return f"line {self.line}: says {quote(self.has)}, not {quote(self.wants)}"


def quote(text: str, limit: int = 12) -> str:
    parts = text.split()
    return '"' + " ".join(parts[:limit]) + (" …" if len(parts) > limit else "") + '"'


def share(body: list[str], have: list[str]) -> float:
    """Return how much of a license a file holds, from 0 to 1, by its runs of four words."""
    runs = {tuple(body[i:i + 4]) for i in range(len(body) - 3)}
    return len(runs & {tuple(have[i:i + 4]) for i in range(len(have) - 3)}) / len(runs)


def compare(body: list[str], have: list[Word]) -> tuple[int, int, list[Difference]]:
    """Find a license in a file. Return where it starts and ends, and each way it differs."""
    texts = [word.text for word in have]
    at = position(body, texts)
    if at >= 0:
        return at, at + len(body), []
    steps = difflib.SequenceMatcher(None, body, texts, autojunk=False).get_opcodes()
    start, end = 0, len(texts)
    if steps[0][0] == "insert":  # what comes before the license
        start = steps.pop(0)[4]
    if steps[-1][0] == "insert":  # what comes after it
        end = steps.pop()[3]
    spans: list[list[int]] = []
    for step, i1, i2, j1, j2 in steps:
        if step == "equal" or same_mit(body, i1, i2, " ".join(texts[j1:j2])):
            continue
        if spans and i1 - spans[-1][1] <= 3:  # Changes this close read better as one.
            spans[-1][1], spans[-1][3] = i2, j2
        else:
            spans.append([i1, i2, j1, j2])
    return start, end, [
        Difference(have[min(j1, len(have) - 1)].line, " ".join(body[i1:i2]), " ".join(texts[j1:j2]))
        for i1, i2, j1, j2 in spans]


def same_mit(body: list[str], i1: int, i2: int, has: str) -> bool:
    """Say whether the SPDX License List accepts this change to the MIT License's words."""
    if body[0] != "permission":
        return False
    holders = position(plain("the authors or copyright holders be liable"), body)
    if holders <= i1 and i2 <= holders + 5:
        return True
    wants = " ".join(body[i1:i2])
    if not wants:
        return has in ("on", "(including the next paragraph)")
    return "material" in has and has.replace("materials are", "software is").replace(
        "materials", "software") == wants


# --- License files ---------------------------------------------------------------------------

CODE = set(
    ".py .pyi .js .mjs .cjs .ts .tsx .jsx .json .jsonc .yml .yaml .toml .lock .rs .go .java .kt "
    ".kts .rb .php .c .h .cc .cpp .hpp .cs .swift .dart .lua .pl .pm .sh .ps1 .css .scss .html "
    ".htm .xml .svg .png .jpg .jpeg .gif .webp .ico .pdf .csv .sql .tmpl .j2 .erb .hbs .vue "
    ".svelte .gd .tscn .sha256 .sig .asc .orig .patch".split()
)
COPYRIGHT = re.compile(r"\bcopyright\b|©|\(c\)\s*\d{4}", re.IGNORECASE)
PLACEHOLDER = re.compile(
    r"[<\[{]+[^<>\[\]{}@/]*(?:year|yyyy|name|holder|owner|author|organi[sz]ation|company)"
    r"[^<>\[\]{}@/]*[>\]}]+|\byyyy\b|\b(?:your|full) ?name\b|\bYEAR\b|\bCOPYRIGHT HOLDERS?\b"
)
MIT_TITLE = re.compile(r"(?:the )?(?:mit|expat|mit/expat) licen[cs]e(?: \((?:mit|expat)\))?:?")
NAMED = re.compile(r"(?<![a-z])(?:apache|mit)(?![a-z])", re.IGNORECASE)
APACHE_TITLE = re.compile(
    r"(?:the )?apache licen[cs]e(?:,? (?:version )?2\.0)?(?:,? january 2004)?(?: http\S+)?|"
    r"version 2\.0,? january 2004(?: http\S+)?|http://(?:www\.)?apache\.org/licenses/?\S*|"
    r"terms and conditions for use, reproduction, and distribution"
)


# Words that offer a choice. "MIT and Apache" doesn't, because it can mean that both apply.
CHOICE = re.compile(
    r"\beither\b(?! express)|\bat (?:your|their|the \w+'s) (?:own )?(?:option|choice)\b|"
    r"\bmit\b[^.]{0,40}\bor\b[^.]{0,40}\bapache\b|"
    r"\bapache\b(?:[^.]|\.\d){0,60}\bor\b[^.]{0,40}\bmit\b", re.IGNORECASE)


class File(NamedTuple):
    """A license file, and what is wrong with it."""

    path: str
    holds: frozenset[str]  # "apache", "mit", both, or neither
    problems: list[str]
    notes: list[str]
    copyright: list[str]  # the copyright lines above the MIT License

    def summary(self) -> str:
        titles = " and the ".join(TITLES[kind] for kind in sorted(self.holds))
        lines = f", with {quote('; '.join(self.copyright), 30)}" if self.copyright else ""
        return f"{self.path}: the {titles}, word for word{lines}"


def is_license_name(name: str) -> bool:
    low = name.lower()
    return bool(re.search(r"licen[cs]e|^copying|^copyright|^apache\b|^mit\b", low)) \
        and Path(low).suffix not in CODE


def held(name: str, have: list[str], texts: Official) -> frozenset[str]:
    """Say which of the two licenses a file holds, even if its text was cut short or changed."""
    said = (name.rpartition("/")[2] + " " + " ".join(have[:8])).lower()
    found = set()
    if share(texts.apache, have) > 0.3:
        found.add("apache")
    # Other licenses borrow up to half of MIT's words, and MIT-0 has all but its one condition.
    limit = 0.15 if re.search(r"(?<![a-z])mit(?![a-z])", said) else 0.6
    if share(texts.mit, have) > limit and not re.search(r"no attribution|mit-?0", said):
        found.add("mit")
    return frozenset(found)


def examine(content: str, name: str, texts: Official) -> File:
    """Compare one license file with both official texts."""
    have = words(content)
    holds = held(name, [word.text for word in have], texts)
    problems: list[str] = []
    notes: list[str] = []
    named: list[str] = []
    for kind in sorted(holds):
        start, end, found = compare(getattr(texts, kind), have)
        if found:
            more = f", and {len(found) - 3} more" if len(found) > 3 else ""
            problems.append(f"the {TITLES[kind]} was changed: "
                            + "; ".join(str(item) for item in found[:3]) + more)
        first = have[start].line if start < len(have) else 1
        before = [(number, line.strip()) for number, line in enumerate(content.splitlines(), 1)
                  if number < first and line.strip()]
        if len(holds) == 2:  # Only the last few lines above this license can belong to it.
            before = before[-4:]
        rest = have[end:]
        if kind == "mit":
            problems += check_copyright(before)
            named = [line for _, line in before if COPYRIGHT.search(line)]
        if len(holds) == 2:
            continue  # The other license's text is what stands before or after this one.
        if kind == "apache":
            rest = after_apache(rest, texts, notes)
        extra = [(number, line) for number, line in before if not expected(line, kind)]
        if extra:
            notes.append(f"line {extra[0][0]}: more text before the license: {quote(extra[0][1])}")
        if rest:
            text = " ".join(word.text for word in rest)
            notes.append(f"line {rest[0].line}: more text after the license: {quote(text)}")
    return File(name, holds, problems, notes, named)


def expected(line: str, kind: str) -> bool:
    """Say whether a line may stand above a license: its title, or a copyright line."""
    text = " ".join(plain(line))
    title = MIT_TITLE if kind == "mit" else APACHE_TITLE
    return not text or bool(title.fullmatch(text) or COPYRIGHT.search(line)
                            or text == "all rights reserved.")


def check_copyright(before: list[tuple[int, str]]) -> list[str]:
    """Check the copyright lines above the MIT License, which its first condition refers to."""
    lines = [(number, line) for number, line in before if COPYRIGHT.search(line)]
    if not lines:
        return ['no copyright line above the license, though it says "the above copyright notice"']
    return [f"line {number}: a placeholder is still there: {quote(line)}"
            for number, line in lines if PLACEHOLDER.search(line)]


def after_apache(rest: list[Word], texts: Official, notes: list[str]) -> list[Word]:
    """Take the appendix off what follows the Apache License, and return what is left."""
    end = plain("END OF TERMS AND CONDITIONS")
    if [word.text for word in rest[:len(end)]] == end:
        rest = rest[len(end):]
    only = [word.text for word in rest]
    if only[:3] != texts.appendix[:3]:
        notes.append("leaves out the appendix, which isn't part of the terms")
        return rest
    last = position(texts.notice[-4:], only)
    return rest[last + 4:] if last >= 0 else []


# --- License expressions ---------------------------------------------------------------------


def parse(expression: str) -> object:
    """Read an SPDX license expression as a name, or as ("or", names) or ("and", names)."""
    tokens = re.findall(r"[()]|[A-Za-z0-9.+:-]+", expression)
    if not tokens or "".join(tokens) != re.sub(r"\s+", "", expression):
        raise ValueError(expression)

    def group(operator: str, part: Callable[[], object]) -> object:
        items = [part()]
        while tokens and tokens[0].lower() == operator:
            tokens.pop(0)
            items.append(part())
        flat: list[object] = []
        for item in items:
            flat += item[1] if isinstance(item, tuple) and item[0] == operator else [item]
        return (operator, flat) if len(items) > 1 else items[0]

    def name() -> object:
        if not tokens or tokens[0].lower() in ("or", "and", "with", ")"):
            raise ValueError(expression)
        token = tokens.pop(0)
        if token == "(":
            inner = either()
            if not tokens or tokens.pop(0) != ")":
                raise ValueError(expression)
            return inner
        if tokens and tokens[0].lower() == "with":
            tokens.pop(0)
            if not tokens:
                raise ValueError(expression)
            return f"{token} WITH {tokens.pop(0)}"
        return token

    def either() -> object:
        return group("or", lambda: group("and", name))

    tree = either()
    if tokens:
        raise ValueError(expression)
    return tree


def choices(tree: object, operator: str) -> list[str]:
    """Return the names that an operator joins, in lowercase, or a single name alone."""
    if isinstance(tree, str):
        return [tree.lower()]
    if isinstance(tree, tuple) and tree[0] == operator:
        return [item.lower() if isinstance(item, str) else "" for item in tree[1]]
    return []


def judge(expression: str) -> tuple[str, str]:
    """Say whether a license expression offers both licenses, and what is wrong if not."""
    shown = f'"{expression}"'
    try:
        tree = parse(expression)
    except ValueError:
        if {part.strip().lower() for part in re.split(r"/|,", expression)} == DUAL:
            return "problem", f"{shown} isn't an SPDX license expression. Write {EXPRESSION}"
        return "problem", f"{shown} isn't an SPDX license expression that offers both licenses"
    offered = set(choices(tree, "or"))
    if offered == DUAL:
        return "ok", shown
    if offered > DUAL:
        return "look", f"{shown} offers more than the two licenses"
    if isinstance(tree, tuple) and tree[0] == "and":
        if any(set(choices(item, "or")) == DUAL for item in tree[1]):
            return "look", f"{shown} is right only if it holds code under the other license too"
        if set(choices(tree, "and")) == DUAL:
            return "problem", f"{shown} says that both licenses apply at once. Write {EXPRESSION}"
    return "problem", f"{shown} doesn't offer a choice of the two licenses"


# --- The report ------------------------------------------------------------------------------


class Report:
    """Collect what `check` finds, and print it by part."""

    def __init__(self) -> None:
        self.parts: dict[str, list[tuple[str, str]]] = defaultdict(list)
        self.count: Counter[str] = Counter()

    def add(self, part: str, status: str, message: str) -> None:
        self.parts[part].append((status, message))
        self.count[status] += 1

    def show(self) -> int:
        for part, lines in self.parts.items():
            print(f"\n{part}")
            for status, message in lines:
                print(f"  {status:<8} {message}")
        problems, looks = self.count["problem"], self.count["look"]
        print(f"\n{problems} problem{'s' * (problems != 1)}, and {looks} more "
              f"place{'s' * (looks != 1)} to look at.")
        return 1 if problems else 0


# --- The project -----------------------------------------------------------------------------


def git(root: Path, *arguments: str) -> str | None:
    """Run a Git command that only reads, and return its output, or None if it fails."""
    try:
        done = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return done.stdout.decode("utf-8", errors="replace")


def walk(root: Path) -> Iterator[str]:
    for folder, names, files in os.walk(root):
        names[:] = [name for name in names if name not in BUILT]
        for name in files:
            yield (Path(folder) / name).relative_to(root).as_posix()


def all_files(root: Path) -> list[str]:
    """List the files that Git knows or would add, or every file where there is no Git."""
    listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return sorted(set(listed.split("\0")) - {""}) if listed is not None else sorted(walk(root))


def skipped(path: str, skip: list[str]) -> str | None:
    """Return the item of --skip that is this path, or a folder above it."""
    for item in skip:
        name = item.replace(os.sep, "/").removeprefix("./").rstrip("/")
        if path == name or path.startswith(name + "/"):
            return name
    return None


def foreign_folder(path: str, own: set[str]) -> str | None:
    """Return the folder above a file that holds work the project may not have written.

    That is a folder such as vendor/, or one from which a coding agent reads skills, such as
    .claude/skills/, because a skill can be a copy of another project's. `own` has the folders of
    the skills that the project wrote.
    """
    parts = path.split("/")
    for i, name in enumerate(parts[:-1]):
        if name in THIRD_PARTY:
            return "/".join(parts[:i + 1])
        if re.match(r"\.\w", name) and parts[i + 1:-1][:1] == ["skills"] \
                and "/".join(parts[:i + 3]) not in own:
            return "/".join(parts[:i + 2])
    return None


def skill_of(path: str, own: set[str]) -> str | None:
    """Return the folder of the skill that a file is in, unless the project wrote the skill."""
    folder = foreign_folder(path, own)
    if folder is None or not folder.endswith("/skills"):
        return None
    return "/".join(path.split("/")[:folder.count("/") + 2])


def own_skills(names: list[str], root: Path) -> set[str]:
    """Return the folders that --own names, as paths from the project's root."""
    own = set()
    for name in names:
        folder = Path(name) if Path(name).is_dir() else root / name
        # A skill's folder can be a link to another folder of skills, so keep both paths.
        places = {Path(os.path.relpath(at, root)).as_posix()
                  for at in (folder.parent.resolve() / folder.name, folder.resolve())}
        if not folder.is_dir() or not any(skill_of(f"{at}/.", set()) == at for at in places):
            sys.exit(f"{name} isn't the folder of a skill, such as .claude/skills/pdf")
        own |= places
    return own


def project_files(root: Path, skip: list[str],
                  own: set[str]) -> tuple[list[str], dict[str, list[str]]]:
    """List the project's own files, and the files left out of each folder."""
    kept: list[str] = []
    left: dict[str, list[str]] = defaultdict(list)
    for path in all_files(root):
        folder = skipped(path, skip) or foreign_folder(path, own)
        if folder is not None:
            left[folder].append(path)
        elif (root / path).is_file():
            kept.append(path)
        elif (root / path).is_dir() and not (root / path).is_symlink():
            left[path + " (a Git submodule)"].append(path)
    return kept, left


class Project:
    """The project's files, and the license files in each folder."""

    def __init__(self, root: Path, skip: list[str], own: set[str]) -> None:
        self.root = root
        self.files, self.left = project_files(root, skip, own)
        self.official = official()
        self.report = Report()
        self.licenses: dict[str, list[File]] = defaultdict(list)
        for path in self.files:
            folder, _, name = path.rpartition("/")
            if is_license_name(name):
                self.licenses[folder].append(examine(self.read(path), path, self.official))

    def named(self, *patterns: str) -> list[str]:
        """Return the files whose names match a pattern, such as `*.gemspec`."""
        return [path for path in self.files
                if any(fnmatch.fnmatch(path.rpartition("/")[2], item) for item in patterns)]

    def read(self, path: str) -> str:
        return (self.root / path).read_text(encoding="utf-8", errors="replace")

    def notices(self, folder: str) -> list[str]:
        """Return the folder's NOTICE file, which the Apache License says to pass on."""
        names = {"notice", "notice.txt", "notice.md"}
        return [path for path in self.files
                if path.rpartition("/")[0] == folder and path.rpartition("/")[2].lower() in names]

    def alone(self, folder: str, kind: str) -> list[File]:
        """Return the folder's files that hold one license and not the other."""
        return [file for file in self.licenses[folder] if file.holds == {kind}]


# --- Checks: license files -------------------------------------------------------------------


def check_texts(project: Project) -> None:
    """Check the license files in the root."""
    add = project.report.add
    part = "License files in the root"
    found = project.licenses[""]
    for kind, title in TITLES.items():
        alone = project.alone("", kind)
        if not alone:
            together = [file.path for file in found if kind in file.holds]
            add(part, "problem", f"the {title} has no file of its own. " + (
                f"{together[0]} holds both texts" if together else f"Add {NAMES[kind]}"))
        if len(alone) > 1:
            names = ", ".join(file.path for file in alone)
            add(part, "look", f"more than one file holds the {title}: {names}")
    for file in found:
        for problem in file.problems:
            add(part, "problem", f"{file.path}: {problem}")
        for note in file.notes:
            add(part, "look" if "more text" in note else "note", f"{file.path}: {note}")
        if len(file.holds) == 2:
            add(part, "look", f"{file.path} holds both texts, which GitHub can't identify. Keep it "
                              "only for a registry that reads no other file")
        elif not file.holds:
            add(part, "problem" if NAMED.search(file.path) else "look",
                f"{file.path} doesn't hold the text of either license. Read it")
        elif not file.problems:
            add(part, "ok", file.summary())
            if re.fullmatch(r"(?:licen[cs]e|copying)(?:\.\w+)?", file.path, re.IGNORECASE):
                add(part, "look", f"{file.path}: next to a second license, "
                                  f"{NAMES[next(iter(file.holds))]} is a clearer name for it")
    if any(path.startswith("LICENSES/") for path in project.files):
        for name in ("Apache-2.0.txt", "MIT.txt"):
            if f"LICENSES/{name}" not in project.files:
                add(part, "problem", f"LICENSES/{name} is missing, and the REUSE specification "
                                     "needs the text of each license there")
        for file in project.licenses["LICENSES"]:
            for problem in file.problems:
                if "was changed" in problem:  # Its copyright line stays a template there.
                    add(part, "problem", f"{file.path}: {problem}")


# --- Checks: manifests and packages ----------------------------------------------------------


class Package(NamedTuple):
    """Something that is published on its own, and a test for what its package leaves out."""

    folder: str
    manifest: str
    left_out: Callable[[str], str]  # takes a file name, and returns a reason or ""
    sure: bool = True  # False if nothing in the manifest says whether it is published


def nothing(_: str) -> str:
    return ""


def matches(name: str, patterns: list[str]) -> bool:
    """Say whether a list of Git-style patterns matches a file in the package's folder."""
    found = False
    for pattern in patterns:
        wanted = pattern.startswith("!")
        text = pattern.lstrip("!").removeprefix("./").lstrip("/").removeprefix("**/")
        if fnmatch.fnmatch(name, text) or text in ("", ".", "*", "**"):
            found = not wanted
    return found


def expression(project: Project, path: str, value: object, fix: str = "") -> None:
    """Judge the license field of a manifest."""
    if not isinstance(value, str) or not value.strip():
        project.report.add("Manifests", "problem", f"{path}: no license field that names both. "
                                                   f"{fix or 'Write ' + EXPRESSION}")
        return
    status, message = judge(value)
    project.report.add("Manifests", status, f"{path}: {message}")


def read_toml(project: Project, path: str) -> dict[str, Any] | None:
    if tomllib is None:
        project.report.add("Manifests", "look", f"{path}: read it yourself, or run this with "
                                                "Python 3.11 or later, which can read TOML")
        return None
    try:
        return tomllib.loads(project.read(path))
    except tomllib.TOMLDecodeError as error:
        project.report.add("Manifests", "problem", f"{path} doesn't parse: {error}")
        return None


def read_json(project: Project, path: str) -> dict[str, Any] | None:
    try:
        data = json.loads(project.read(path))
    except ValueError as error:
        project.report.add("Manifests", "problem", f"{path} doesn't parse: {error}")
        return None
    return data if isinstance(data, dict) else None


def read_xml(project: Project, path: str) -> ET.Element | None:
    text = project.read(path)
    if "<!ENTITY" in text:  # Entities can expand without limit, and no manifest needs them.
        project.report.add("Manifests", "look", f"{path} declares XML entities. Read it yourself")
        return None
    try:
        tree = ET.fromstring(text.lstrip("\ufeff").encode("utf-8"))
    except (ET.ParseError, ValueError, LookupError) as error:
        project.report.add("Manifests", "problem", f"{path} doesn't parse: {error}")
        return None
    for element in tree.iter():  # Names without their namespaces are easier to look up.
        if isinstance(element.tag, str):
            element.tag = element.tag.rpartition("}")[2]
    return tree


def cargo(project: Project) -> Iterator[Package]:
    shared: dict[str, dict[str, Any]] = {}
    found = {path: data for path in project.named("Cargo.toml")
             if (data := read_toml(project, path)) is not None}
    for path, data in found.items():
        if "workspace" in data:
            shared[path.rpartition("/")[0]] = data["workspace"].get("package", {})

    def value(path: str, package: dict[str, Any], key: str) -> object:
        """Read a field, and follow `key.workspace = true` to the nearest workspace above."""
        field = package.get(key)
        if isinstance(field, dict) and field.get("workspace"):
            folder = path.rpartition("/")[0]
            while folder not in shared and folder:
                folder = folder.rpartition("/")[0]
            return shared.get(folder, {}).get(key)
        return field

    for path, data in found.items():
        package = data.get("package")
        if not isinstance(package, dict):
            continue
        published = value(path, package, "publish") not in (False, [])
        if value(path, package, "license-file"):
            project.report.add("Manifests", "problem", f"{path}: license-file is for a license "
                                                       f"that SPDX doesn't list. Use license")
        elif published or "license" in package:
            expression(project, path, value(path, package, "license"))
        if published:
            include = value(path, package, "include")
            exclude = value(path, package, "exclude")

            def left_out(name: str, include: object = include, exclude: object = exclude) -> str:
                if isinstance(include, list) and include and not matches(name, include):
                    return "include doesn't list it"
                if isinstance(exclude, list) and matches(name, exclude):
                    return "exclude lists it"
                return ""

            yield Package(path.rpartition("/")[0], path, left_out)


def npm(project: Project) -> Iterator[Package]:
    for path in project.named("package.json"):
        data = read_json(project, path)
        if data is None:
            continue
        published = bool(data.get("name") and data.get("version") and not data.get("private"))
        if "licenses" in data or isinstance(data.get("license"), dict):
            project.report.add("Manifests", "problem", f"{path}: npm no longer accepts license "
                                                       f'objects. Write "license": "{EXPRESSION}"')
        elif published or "license" in data:
            expression(project, path, data.get("license"))
        if published:
            files = data.get("files")

            def left_out(name: str, files: object = files) -> str:
                # npm always packs a file named LICENSE, with any extension, and no other name.
                always = re.fullmatch(r"licen[cs]e(?:\..*)?", name, re.IGNORECASE)
                if isinstance(files, list) and not always and not matches(name, files):
                    return 'its "files" don\'t list it'
                return ""

            yield Package(path.rpartition("/")[0], path, left_out)


def python(project: Project) -> Iterator[Package]:
    for path in project.named("pyproject.toml"):
        data = read_toml(project, path)
        if data is None:
            continue
        table = data.get("project")
        if not isinstance(table, dict):
            old = data.get("tool", {}).get("poetry")
            if isinstance(old, dict) and "license" in old:
                expression(project, path, old["license"])
            continue
        classifiers = [str(item) for item in table.get("classifiers", [])]
        published = "build-system" in data and not any(
            item.startswith("Private ::") for item in classifiers)
        if isinstance(table.get("license"), dict):
            project.report.add("Manifests", "problem", f"{path}: license is a table, a form that "
                                                       f'PEP 639 retired. Write "{EXPRESSION}"')
        elif published or "license" in table:
            expression(project, path, table.get("license"))
        for item in classifiers:
            if item.startswith("License ::"):
                message = f'{path}: remove the classifier "{item}". The license field replaces it'
                project.report.add("Manifests", "problem", message)
        if published:
            globs = table.get("license-files")

            def left_out(name: str, globs: object = globs) -> str:
                if not isinstance(globs, list):
                    return "license-files isn't set, and each build tool then decides for itself"
                found = any(fnmatch.fnmatch(name, str(item)) for item in globs)
                return "" if found else "license-files doesn't match it"

            yield Package(path.rpartition("/")[0], path, left_out)


def ruby(project: Project) -> Iterator[Package]:
    for path in project.named("*.gemspec"):
        text = project.read(path)
        several = re.search(r"\.licenses\s*=\s*(\[[^\]]*\]|%w\[[^\]]*\])", text)
        one = re.search(r"\.license\s*=\s*['\"]([^'\"]+)['\"]", text)
        fix = 'RubyGems reads a list: spec.licenses = ["MIT", "Apache-2.0"]'
        names = set(re.findall(r"[\w.+-]+", several.group(1).removeprefix("%w").lower())) \
            if several else set()
        if names == DUAL:
            project.report.add("Manifests", "ok", f"{path}: {several.group(1)}")  # type: ignore
        else:
            shown = several.group(1) if several else f'"{one.group(1)}"' if one else "no license"
            project.report.add("Manifests", "problem", f"{path}: {shown}. {fix}")
        project.report.add("Packages", "look", f"{path}: read spec.files, which must list both "
                                               "license files")
        yield Package(path.rpartition("/")[0], path, nothing)


def composer(project: Project) -> None:
    for path in project.named("composer.json"):
        data = read_json(project, path)
        if data is None:
            continue
        value = data.get("license")
        if isinstance(value, list):
            if {str(item).lower() for item in value} == DUAL:
                project.report.add("Manifests", "ok", f"{path}: {json.dumps(value)}")
            else:
                project.report.add("Manifests", "problem", f"{path}: {json.dumps(value)} doesn't "
                                                           'list "MIT" and "Apache-2.0"')
        elif data.get("name") or value:
            expression(project, path, value, 'Write ["MIT", "Apache-2.0"]')


def dotnet(project: Project) -> None:
    named, packed = False, []
    for path in project.named("*.csproj", "*.fsproj", "*.vbproj", "Directory.Build.props",
                              "*.nuspec"):
        tree = read_xml(project, path)
        if tree is None:
            continue
        for element in tree.iter("PackageLicenseExpression"):
            named = True
            expression(project, path, element.text)
        for element in tree.iter("license"):
            if element.get("type") == "expression":
                expression(project, path, element.text)
        for name in ("PackageLicenseFile", "PackageLicenseUrl", "licenseUrl"):
            if tree.find(f".//{name}") is not None:
                project.report.add("Manifests", "problem", f"{path}: use PackageLicenseExpression "
                                                           f"in place of {name}")
        if path.endswith("proj") and tree.find(".//PackageId") is not None:
            packed.append(path)
            project.report.add("Packages", "look", f"{path}: NuGet packs a license file only where "
                                                   "an item says so. List the package's files")
    for path in packed if not named else []:
        expression(project, path, None, "Add PackageLicenseExpression")


def maven(project: Project) -> None:
    for path in project.named("pom.xml"):
        tree = read_xml(project, path)
        if tree is None:
            continue
        found = [" ".join((item.findtext("name") or "").split())
                 for item in tree.findall("licenses/license")]
        if not found and tree.find("parent") is not None:
            continue  # Maven takes the licenses from the parent.
        named = [any(re.search(pattern, name, re.IGNORECASE) for name in found)
                 for pattern in (r"\bmit\b", r"\bapache\b")]
        if len(found) == 2 and all(named):
            project.report.add("Manifests", "ok", f"{path}: {' and '.join(found)}, which Maven "
                                                  "reads as a choice")
        else:
            shown = ", ".join(found) or "no license"
            project.report.add("Manifests", "problem", f"{path}: {shown}. Give each of the two "
                                                       "licenses a <license> element of its own")


def go(project: Project) -> Iterator[Package]:
    for path in project.named("go.mod"):
        yield Package(path.rpartition("/")[0], path, nothing, sure=False)


def dart(project: Project) -> None:
    for path in project.named("pubspec.yaml"):
        if re.search(r"^publish_to:\s*['\"]?none", project.read(path), re.MULTILINE):
            continue
        folder = path.rpartition("/")[0]
        both = [file for file in project.licenses[folder]
                if file.path.rpartition("/")[2] == "LICENSE" and len(file.holds) == 2]
        if not both:
            project.report.add("Packages", "problem", f"{path}: pub.dev reads only a file named "
                                                      "LICENSE, so it has to hold both texts")


def citation(project: Project) -> None:
    for path in project.named("CITATION.cff"):
        text = re.search(r"^license:[ \t]*(.*(?:\n[ \t]*-[ \t].*)*)", project.read(path),
                         re.MULTILINE)
        if text:
            names = {item.lower() for item in re.findall(r"[A-Za-z][\w.+-]*", text.group(1))}
            good = names == DUAL
            project.report.add("Manifests", "ok" if good else "problem",
                               f"{path}: {' '.join(text.group(1).split())}"
                               + ("" if good else ". List both licenses, which it reads as a "
                                                  "choice"))


def other(project: Project) -> None:
    """Point at license fields in files that only their own tools can read."""
    fields = [
        (("*.rockspec",), r"^\s*license\s*=.*"),
        (("Makefile.PL", "Build.PL", "dist.ini", "META.json"), r"^.*\blicense\b.*"),
        (("build.gradle", "build.gradle.kts", "*.podspec", "setup.py", "setup.cfg", "mix.exs",
          "*.cabal", "meta.yaml", "flake.nix", "default.nix"), r"^.*\blicen[cs]es?\b.*"),
        (("Dockerfile", "Containerfile", "*.Dockerfile"),
         r"^.*org\.opencontainers\.image\.licenses.*"),
    ]
    for names, pattern in fields:
        for path in project.named(*names):
            for number, line in enumerate(project.read(path).splitlines(), 1):
                if re.search(pattern, line, re.IGNORECASE):
                    project.report.add("Manifests", "look", f"{path}:{number}: {line.strip()[:90]}")


def check_packages(project: Project) -> list[Package]:
    """Check each manifest, and whether each published package would hold both texts."""
    packages = [package for read in (cargo, npm, python, ruby, go) for package in read(project)]
    for look in (composer, dotnet, maven, dart, citation, other):
        look(project)
    add = project.report.add
    for package in packages:
        missing = []
        for kind, title in TITLES.items():
            files = project.alone(package.folder, kind)
            if not files:
                missing.append(title)
                continue
            reasons = [package.left_out(file.path.rpartition("/")[2]) for file in files]
            if all(reasons):
                add("Packages", "problem", f"{package.manifest}: its package may leave out "
                                           f"{files[0].path.rpartition('/')[2]}: {reasons[0]}")
        if missing and package.folder:
            texts = " and the ".join(missing)
            add("Packages", "problem" if package.sure else "look",
                f"{package.folder} has no file with the {texts}, so its package holds no copy "
                "unless the build adds one")
        if package.folder:
            root = {line for file in project.alone("", "mit") for line in file.copyright}
            for file in project.licenses[package.folder]:
                for problem in file.problems:
                    add("Packages", "problem", f"{file.path}: {problem}")
                if root and file.copyright and set(file.copyright) != root:
                    add("Packages", "look", f"{file.path} names other copyright holders or years "
                                            "than the copy in the root")
            if project.notices("") and not project.notices(package.folder):
                add("Packages", "look", f"{package.folder} has no copy of the root's NOTICE file, "
                                        "which whoever passes the package on has to keep")
    return packages


# --- Checks: READMEs -------------------------------------------------------------------------


README_APACHE = re.compile(
    r"\bapache(?:[\s_-]*(?:software\s+)?licen[cs]e|[\s_-]*(?:v|version)?[\s._-]*2)|"
    r"licen[cs][^.]{0,80}\bapache\b", re.IGNORECASE)
README_MIT = re.compile(r"\bMIT\b")
# A sentence about the license of contributions, and words that make it mean both licenses.
CONTRIBUTION = re.compile(
    r"contribut.*(?:licen[cs](?:ed|ing)|under\b.*licen[cs])|licen[cs](?:ed|ing)\b.*contribut",
    re.IGNORECASE)
BOTH = re.compile(r"\bas above\b|\bboth\b|\bdual|\bMIT\b.*\bApache\b|\bApache\b.*\bMIT\b",
                  re.IGNORECASE)


def check_readmes(project: Project, packages: list[Package]) -> None:
    """Check that the README of the root and of each package offers the choice."""
    add = project.report.add
    for folder in ["", *sorted({package.folder for package in packages} - {""})]:
        found = [path for path in project.files
                 if path.rpartition("/")[0] == folder
                 and re.match(r"readme(?:\.|$)", path.rpartition("/")[2], re.IGNORECASE)]
        if not found:
            add("READMEs", "look", f"{folder or 'the root'} has no README to say what the license "
                                   "is")
        for path in found:
            text = " ".join(project.read(path).split())
            named = [title for title, pattern in zip(TITLES.values(), (README_APACHE, README_MIT))
                     if pattern.search(text)]
            if len(named) == 1:
                add("READMEs", "problem", f"{path} names only the {named[0]}")
                continue
            if not named:
                add("READMEs", "look" if folder else "problem", f"{path} doesn't say what the "
                                                                "license is")
                continue
            unlinked = []
            for kind in TITLES:
                files = project.alone(folder, kind) or project.alone("", kind)
                names = [file.path.rpartition("/")[2] for file in files] or [NAMES[kind]]
                if not any(name in text for name in names):
                    unlinked.append(names[0])
            if unlinked:
                add("READMEs", "look", f"{path} doesn't link to {' or '.join(unlinked)}")
            if not CHOICE.search(text):
                add("READMEs", "look", f"{path} names both licenses, but may not say that the "
                                       "reader can choose one")
            elif not unlinked:
                add("READMEs", "ok", f"{path} offers the choice, and links to both licenses")
            if not folder and not COPYRIGHT.search(text):
                add("READMEs", "look", f"{path} has no copyright line, which would say whose work "
                                       "the licenses cover")
    told = []
    for path in project.files:
        if re.match(r"(?:readme|contributing|pull_request_template)(?:\.|$)",
                    path.rpartition("/")[2], re.IGNORECASE):
            for block in re.split(r"\n\s*\n", project.read(path)):
                sentences = re.split(r"(?<=[.!?]) (?=[^a-z])", " ".join(block.split()))
                told += [(path, sentence) for sentence in sentences
                         if len(sentence) < 600 and CONTRIBUTION.search(sentence)]
    clear = [path for path, sentence in told
             if CHOICE.search(sentence) or BOTH.search(sentence)]
    if clear:
        add("READMEs", "ok", f"{clear[0]} says that contributions come under both licenses")
    elif told:
        add("READMEs", "look", f"{told[0][0]} mentions the license of contributions. Check that it "
                               f"means both: {quote(told[0][1], 20)}")
    else:
        add("READMEs", "problem", "nothing says that contributions come under both licenses")


# --- Source headers --------------------------------------------------------------------------


class Style(NamedTuple):
    """How a language writes comments: a mark for a line, or a pair around a block."""

    line: str
    start: str = ""
    end: str = ""


SLASH, HASH, BLOCK = Style("//", "/*", "*/"), Style("#"), Style("", "/*", "*/")
MARKUP = Style("", "<!--", "-->")
STYLES: dict[str, Style] = {}
for _style, _suffixes in {
    SLASH: "rs go c h cc cpp cxx hh hpp hxx m mm java kt kts js jsx mjs cjs ts tsx mts cts cs "
           "swift dart scala groovy gradle proto zig scss less php glsl wgsl hlsl metal sv",
    HASH: "py pyi pyw rb rake sh bash zsh fish pl pm r jl ex exs nix tf hcl yml yaml toml gd "
          "cmake mk ps1 psm1 nim tcl awk",
    BLOCK: "css",
    MARKUP: "html htm xhtml xml xsl svg vue svelte xaml",
    Style("--", "--[[", "]]"): "lua",
    Style("--", "/*", "*/"): "sql",
    Style("--", "{-", "-}"): "hs elm",
    Style(";"): "lisp clj cljs el scm",
    Style("%"): "tex sty cls erl hrl",
}.items():
    STYLES.update({"." + suffix: _style for suffix in _suffixes.split()})
WHOLE_NAMES = {"makefile", "gnumakefile", "dockerfile", "containerfile", "cmakelists.txt",
               "rakefile", "gemfile", "justfile", "build.bazel", "workspace.bazel"}
# These hold settings, pictures, or documents. `headers` changes one only when you name it.
NOT_CODE = {".yml", ".yaml", ".toml", ".xml", ".svg", ".tex"}
GENERATED = re.compile(r"code generated .*do not edit|@generated\b|<auto-generated|"
                       r"\bauto-?generated\b|generated by .*do not (?:edit|modify)", re.IGNORECASE)
CLOSING = {"*/": " */"}  # A comment in this style lines up its stars.
# A line that names a license by its identifier: SPDX's own, or JSDoc's `@license MIT`.
TAG = re.compile(r"(SPDX-License-Identifier:[ \t]*|"
                 r"@license[ \t]+(?=(?:MIT|Apache-2\.0|OR|AND|[ \t()])+(?:\*/)?[ \t]*$))"
                 r"(.*?)([ \t]*(?:\*/|-->|\]\]|-\})?[ \t]*)$")


def style_of(path: str) -> Style | None:
    name = Path(path).name.lower()
    if name in WHOLE_NAMES or name.startswith("dockerfile."):
        return HASH
    return STYLES.get(Path(name).suffix)


def is_code(path: str) -> bool:
    return style_of(path) is not None and Path(path).suffix.lower() not in NOT_CODE


def bare(line: str) -> str:
    """Return the words of a comment line without the comment's marks."""
    line = re.sub(r"^\s*(?://+!?|/\*+|\*+(?!/)|#+|--(?:\[\[)?|;+|%+|<!--|\{-)?[ \t]?", "", line)
    return re.sub(r"\s*(?:\*+/|-->|\]\]|-\})?\s*$", "", line)


# Comments that a tool reads only at the very top of a file, so a header goes below them.
FIRST = {
    (".py", ".pyi", ".pyw"): r"[ \t\f]*#.*?coding[:=][ \t]*[-\w.]+",
    (".rb", ".rake", "gemfile", "rakefile"):
        r"#\s*-?\*?-?\s*(?:frozen_string_literal|encoding|coding|warn_indent|"
        r"shareable_constant_value|typed)\s*:",
    (".php",): r"\s*<\?php",
    (".css", ".scss"): r"\s*@charset\b",
    ("dockerfile", "containerfile"): r"#\s*(?:syntax|escape|check)\s*=",
    (".swift",): r"//\s*swift-tools-version",
    (".zsh",): r"#(?:compdef|autoload)\b",
}


def kept(lines: list[str], path: str) -> int:
    """Return how many lines must stay above a header, such as `#!/bin/sh`."""
    name, suffix = Path(path).name.lower(), Path(path).suffix.lower()
    at = 0

    def now() -> str:
        return lines[at] if at < len(lines) else ""

    def through(end: str) -> None:
        nonlocal at
        while now() and end not in now():
            at += 1
        at = min(at + 1, len(lines))

    if re.match(r"#!(?!\[)", now()):  # Rust's #![…] is code, not a shebang.
        at = 1
    for names, pattern in FIRST.items():
        if suffix in names or name.split(".")[0] in names:
            while re.match(pattern, now(), re.IGNORECASE):
                at += 1
    if suffix in (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs") and now().startswith("/**"):
        block = "".join(lines[at:at + 30]).split("*/")[0]
        if re.search(r"@(?:jest|vitest)-|@flow\b|@format\b|@prettier\b", block):
            through("*/")
    if STYLES.get(suffix) == MARKUP:
        if now().lstrip().startswith("<?xml"):
            through("?>")
        if re.match(r"\s*<!doctype html", now(), re.IGNORECASE):
            through(">")
    if suffix in (".html", ".css", ".scss", ".js", ".xml") and now().rstrip() == "---":
        at += 1  # Front matter, which site generators read first.
        through("---")
    while at and now() and not now().strip():
        at += 1
    return at


def top_comments(lines: list[str], path: str, style: Style, docstring: bool = False) -> tuple[
        int, int]:
    """Return where a new header would go, and where the comments at the top of a file end.

    With `docstring`, a Python module's docstring counts too, because some projects put their
    license there.
    """
    start = at = kept(lines, path)
    end = at
    while at < len(lines):
        text = lines[at].strip()
        quotes = text[:3] if docstring and path.endswith(".py") else ""
        if not text:
            at += 1
            continue
        if style.start and text.startswith(style.start):
            opening, closing = style.start, style.end
        elif style.line and text.startswith(style.line):
            at = end = at + 1
            continue
        elif quotes in ('"""', "'''"):
            opening = closing = quotes
        else:
            break
        rest = lines[at].split(opening, 1)[1]
        while closing not in rest and at + 1 < len(lines):
            at += 1
            rest = lines[at]
        at = end = at + 1
        if opening == quotes:
            break
    return start, end


def is_generated(lines: list[str], path: str, style: Style) -> bool:
    """Look for a generator's mark in the comments near the top, and not in the code."""
    end = top_comments(lines, path, style, docstring=True)[1]
    later = [line for line in lines[end:20] if re.match(r"\s*(?://|/\*|\*|#|--|;|%|<!--)", line)]
    return bool(GENERATED.search("".join([*lines[:end], *later])))


class Header(NamedTuple):
    """What the comments at the top of a file say about its license."""

    offers: str  # "both", "one", "other", or "none"
    shown: str
    holders: list[str]


def holder(line: str) -> str:
    """Take the name out of a copyright line."""
    text = re.split(r"\ball rights reserved\b", line, flags=re.IGNORECASE)[0]
    text = re.sub(r"SPDX-FileCopyrightText:|copyright|©|\(c\)", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]*>|(?<!\S)\d{4}(?:\s*[-–,]\s*(?:\d{2,4}|present|now))*(?!\w)", " ", text)
    return " ".join(text.split()).lstrip(" ,.-–:;").rstrip(" ,-–:;") or "no name"


# These read a comment in lowercase. The last one, for other licenses, is tried after the others.
APACHE = re.compile(r"\bapache\b.{0,12}(?:licen[cs]e|\b2)|licen[cs]\w*\b.{0,60}\bapache\b")
MIT = re.compile(r"\bmit\b.{0,20}licen[cs]e|licen[cs]\w*\b.{0,40}\bmit\b|"
                 r"permission is hereby granted, free of charge")
OTHER = re.compile(
    r"licen[cs]ed? (?:under|by|as)\b|under (?:the|an?) .{0,60}licen[cs]e|"
    r"\b(?:see|in) (?:the |our )?(?:accompanying )?licen[cs]e|\b[al]?gpl\b|"
    r"\bbsd[ -](?:\d|licen|style)|public domain"
)


def header_of(comments: list[str], texts: Official) -> Header:
    """Read which licenses the comments at the top of a file offer."""
    lines = [bare(line) for line in comments]
    text = " ".join(plain("\n".join(lines)))
    holders = [holder(line) for line in lines
               if re.match(r"\W*(?:SPDX-FileCopyrightText:|copyright\b|©|\(c\)\s*\d)", line,
                           re.IGNORECASE)]
    tags = list(dict.fromkeys(match.group(2) for line in comments
                              if (match := TAG.search(line.rstrip("\r\n")))))
    if tags:
        shown = " and ".join(f'"{tag}"' for tag in tags)
        names = {part.lower() for tag in tags for part in re.findall(r"[\w.+-]+", tag)}
        if {judge(tag)[0] for tag in tags} == {"ok"}:
            if position(texts.notice, text.split()) < 0:
                return Header("both", shown, holders)
            return Header("one", f"{shown}, but also the Apache notice, which allows only that "
                                 "license", holders)
        return Header("one" if names - {"or", "and"} <= DUAL else "other", shown, holders)
    apache, mit = APACHE.search(text), MIT.search(text)
    if apache and mit:
        if CHOICE.search(text):
            return Header("both", "a notice that offers both", holders)
        return Header("other", "a notice that names both, but may not say that the reader can "
                               "choose one", holders)
    if apache or mit:
        title = TITLES["apache" if apache else "mit"]
        return Header("one", f"a notice that names only the {title}", holders)
    if OTHER.search(text):
        return Header("other", "a license notice that names neither of the two", holders)
    return Header("none", "", holders)


def check_headers(project: Project, show_all: bool) -> None:
    """Find source files whose headers name only one of the licenses, or another one."""
    add = project.report.add
    part = "Source headers"
    kinds: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    holders: dict[str, list[str]] = defaultdict(list)
    for path in project.files:
        if (project.root / path).is_symlink() or is_license_name(path.rpartition("/")[2]):
            continue
        with open(project.root / path, "rb") as file:
            lines = file.read(16384).decode("utf-8", errors="replace").lstrip("\ufeff") \
                .splitlines(keepends=True)
        if not lines:
            continue
        style = style_of(path)
        if style is not None:
            end = top_comments(lines, path, style, docstring=True)[1]
            found = header_of(lines[:end], project.official)
        elif any(re.match(r"\W{0,8}SPDX-License-Identifier:", line) for line in lines[:20]):
            found = header_of(lines[:20], project.official)
        else:
            continue
        if found.offers != "none" or is_code(path):
            kinds[found.offers][found.shown].append(path)
        for name in dict.fromkeys(found.holders):
            holders[name].append(path)

    def some(paths: list[str]) -> str:
        limit = len(paths) if show_all else 5
        more = f", and {len(paths) - limit} more (--all lists them)" if len(paths) > limit else ""
        return ", ".join(paths[:limit]) + more

    def count(paths: list[str]) -> str:
        return f"{len(paths)} file{'s' * (len(paths) != 1)}"

    both = [path for paths in kinds["both"].values() for path in paths]
    if both:
        add(part, "ok", f"{count(both)} offer{'s' * (len(both) == 1)} both licenses")
    for offers, status in (("one", "problem"), ("other", "look")):
        for shown, paths in kinds[offers].items():
            add(part, status, f"{count(paths)} with {shown}: {some(paths)}")
    if kinds["none"]:
        none = kinds["none"][""]
        add(part, "note", f"{count(none)} of code without a license line. Neither license requires "
                          f"one{': ' + some(none) if show_all else ''}")
    for name, paths in sorted(holders.items(), key=lambda item: -len(item[1])):
        add(part, "note", f"copyright of {name}: {some(paths)}")


# --- Changing headers ------------------------------------------------------------------------


def find_notice(lines: list[str], body: list[str]) -> tuple[int, int] | None:
    """Find a license's words in comment lines. Return the lines, if they hold nothing else."""
    found = [Word(word, number) for number, line in enumerate(lines) for word in plain(bare(line))]
    at = position(body, [word.text for word in found])
    if at < 0:
        return None
    first, last = found[at].line, found[at + len(body) - 1].line
    around = {word.line for word in found[:at] + found[at + len(body):]}
    return None if {first, last} & around else (first, last + 1)


def tidy(top: list[str], first: int, last: int, style: Style) -> None:
    """Remove the empty comment lines beside lines `first` to `last` that separate nothing now."""
    empty = (style.line, "*")

    def spare(i: int) -> bool:
        if not 0 <= i < len(top) or top[i].strip() not in empty:
            return False
        above = top[i - 1].strip() if i else ""
        below = top[i + 1].strip() if i + 1 < len(top) else ""
        return above in ("", *empty, style.start, style.start + "*") \
            or below in ("", *empty, style.end) \
            or bool(COPYRIGHT.search(above) and TAG.search(below))

    while spare(last):
        del top[last]
    while spare(first - 1):
        first -= 1
        del top[first]


def convert(lines: list[str], end: int, style: Style, texts: Official) -> list[str]:
    """Make the license lines in a file's first comments offer both, and keep its other lines."""
    top = lines[:end]
    tag = f"SPDX-License-Identifier: {EXPRESSION}"
    tagged = any(TAG.search(line.rstrip("\r\n")) for line in top)
    for body in (texts.notice, texts.mit):
        place = find_notice(top, body)
        if place is None:
            continue
        first, last = place
        line, ending = top[first], line_end(top[first])
        opens = bool(style.start) and style.start in line
        closes = bool(style.end) and style.end in top[last - 1]
        new: list[str] = []
        if not tagged:
            new = [line.rstrip("\r\n").replace(bare(line), tag, 1)]
            if closes and style.end not in new[0]:
                new[0] += f" {style.end}"
            new[0] += ending
            tagged = True
        elif opens != closes:  # One of the marks belongs to the rest of the comment.
            new = [(style.start if opens else CLOSING.get(style.end, style.end)) + ending]
        top[first:last] = new
        tidy(top, first, first + len(new), style)
        for i in range(len(top) - 1, -1, -1) if body is texts.mit else ():
            line = top[i]
            if MIT_TITLE.fullmatch(" ".join(plain(bare(line)))):
                opens = bool(style.start) and style.start in line and style.end not in line
                top[i:i + 1] = [line.replace(bare(line), "").rstrip() + line_end(line)] * opens
                tidy(top, i, i + opens, style)
    for i, line in enumerate(top):
        match = TAG.search(line.rstrip("\r\n"))
        if match:
            top[i] = line[:match.start()] + match.group(1) + EXPRESSION + match.group(3) \
                + line_end(line)
    return top + lines[end:]


def line_end(line: str) -> str:
    return line[len(line.rstrip("\r\n")):]


def new_header(name: str, year: str, style: Style, ending: str) -> list[str]:
    said = [f"Copyright {year} {name}", f"SPDX-License-Identifier: {EXPRESSION}"]
    if style.line:
        return [f"{style.line} {text}{ending}" for text in said]
    inner = " * " if style == BLOCK else "  "
    last = " " + style.end if style == BLOCK else style.end
    return [style.start + ending, *(inner + text + ending for text in said), last + ending]


def years_added(folder: Path) -> dict[str, str]:
    """Return the year in which Git first saw each file, followed through renames."""
    if (git(folder, "rev-parse", "--is-shallow-repository") or "").strip() == "true":
        sys.exit("This clone lacks older commits, so Git can't date the files. Give --year")
    root = (git(folder, "rev-parse", "--show-toplevel") or "").rstrip("\n")
    years: dict[str, str] = {}
    year = ""
    for line in (git(folder, "-c", "core.quotePath=false", "log", "--reverse", "--diff-filter=AR",
                     "-M", "--name-status", "--format=%ad", "--date=format:%Y") or "").splitlines():
        what, *names = line.split("\t")
        if names:
            years[f"{root}/{names[-1]}"] = years.get(f"{root}/{names[0]}", year)
        elif what:
            year = what
    return years


def rewrite(path: Path, arguments: argparse.Namespace, texts: Official) -> tuple[str, str]:
    """Give one file a header that offers both licenses. Return what was done, and why."""
    style = style_of(str(path))
    if path.is_symlink() or not path.is_file():
        return "left", "not a regular file"
    if style is None:
        return "left", "a kind of file this script can't write comments in"
    data = path.read_bytes()
    mark = b"\xef\xbb\xbf" if data.startswith(b"\xef\xbb\xbf") else b""
    try:
        text = data[len(mark):].decode("utf-8")
    except UnicodeDecodeError:
        return "left", "not UTF-8 text"
    if not text.strip():
        return "left", "empty"
    lines = text.splitlines(keepends=True)
    if ".min." in path.name or is_generated(lines, str(path), style):
        return "left", "generated. If it names one license, change what generates it"
    if path.suffix.lower() == ".php" and not re.match(r"(?:#!.*\n)?\s*<\?php", text):
        return "left", "a template that starts outside PHP"
    start, end = top_comments(lines, str(path), style)
    found = header_of(lines[:end], texts)
    wider = header_of(lines[:top_comments(lines, str(path), style, docstring=True)[1]], texts)
    own = {name.casefold().strip(" .,") for name in arguments.holder}
    others = [name for name in wider.holders if name.casefold().strip(" .,") not in own]
    if others:
        return "left", f"names another copyright holder: {', '.join(others)}"
    if wider.offers == "both":
        return "same", wider.shown
    if wider.offers == "other":
        return "left", f"has {wider.shown}"
    if wider.offers == "one" and found.offers == "none":
        return "left", f"has {wider.shown}, in its docstring"
    ending = line_end(lines[0]) or "\n"
    if found.offers == "one":
        changed = convert(lines, end, style, texts)
        stop = top_comments(changed, str(path), style)[1]
        if header_of(changed[:stop], texts).offers != "both" or changed[stop:] != lines[end:]:
            return "left", f"has {found.shown}, in words this script doesn't know"
    elif not arguments.add:
        return "none", "no license line"
    elif found.holders:
        at = next(i for i, line in enumerate(lines[:end]) if COPYRIGHT.search(bare(line)))
        line = lines[at]
        if style.start and (style.start in line or style.end in line):
            return "left", "has a copyright line in a one-line comment"
        tag = line.replace(bare(line), f"SPDX-License-Identifier: {EXPRESSION}", 1)
        changed = [*lines[:at + 1], tag, *lines[at + 1:]]
    elif wider.holders:
        return "left", "has a copyright line in its docstring"
    else:
        year = arguments.year or arguments.years.get(str(path.resolve()), time.strftime("%Y"))
        rest = lines[start:]
        gap = [] if not rest or not rest[0].strip() else [ending]
        if start and not line_end(lines[start - 1]):
            lines[start - 1] += ending
        changed = [*lines[:start], *new_header(arguments.holder[0], year, style, ending), *gap,
                   *rest]
    if not arguments.dry_run:
        path.write_bytes(mark + "".join(changed).encode("utf-8"))
    return "changed", found.shown or "had no license line"


# --- Built packages --------------------------------------------------------------------------

LARGEST = 1 << 20  # No license file comes near 1 MB.


def members(file: BinaryIO) -> Iterator[tuple[str, bytes]]:
    """Read the license files in a package, without unpacking it to disk."""
    if zipfile.is_zipfile(file):
        with zipfile.ZipFile(file) as archive:
            for item in archive.infolist():
                if is_license_name(item.filename.rpartition("/")[2]) and item.file_size < LARGEST:
                    yield item.filename, archive.read(item)
        return
    file.seek(0)
    with tarfile.open(fileobj=file) as package:
        for entry in package:
            data = package.extractfile(entry) if entry.isfile() else None
            if data is None:
                continue
            if entry.name == "data.tar.gz":  # A gem keeps its files in a second archive.
                yield from members(io.BytesIO(data.read()))
            elif is_license_name(entry.name.rpartition("/")[2]) and entry.size < LARGEST:
                yield entry.name, data.read()


def check_built(name: str, texts: Official, report: Report) -> None:
    """Check that a built package holds both texts."""
    try:
        with open(name, "rb") as package:
            files = [examine(data.decode("utf-8", errors="replace"), inner, texts)
                     for inner, data in members(package)]
    except (OSError, EOFError, tarfile.TarError, zipfile.BadZipFile) as error:
        report.add(name, "problem", f"can't be read as a package: {error}")
        return
    # Texts deeper in the package belong to other code that it carries.
    top = min((file.path.count("/") for file in files if file.holds), default=0)
    own = [file for file in files if file.holds and file.path.count("/") == top]
    for kind, title in TITLES.items():
        if not any(kind in file.holds for file in own):
            report.add(name, "problem", f"no file in it holds the {title}")
    for file in own:
        for problem in file.problems:
            report.add(name, "problem", f"{file.path}: {problem}")
        if not file.problems:
            report.add(name, "ok", file.summary())
    for file in files:
        if file not in own:
            report.add(name, "note", f"{file.path} is there too")


# --- Commands --------------------------------------------------------------------------------


def run_check(arguments: argparse.Namespace) -> int:
    root = Path(arguments.folder).resolve()
    if not root.is_dir():
        sys.exit(f"{root} isn't a folder")
    own = own_skills(arguments.own, root)
    project = Project(root, arguments.skip, own)
    print(f"Checked {len(project.files)} files in {root}")
    for folder, files in sorted(project.left.items()):
        skills = sorted({skill for path in files if (skill := skill_of(path, own))})
        names = ", ".join(skill.rpartition("/")[2] for skill in skills)
        print(f"Left out {folder}: {len(files)} file{'s' * (len(files) != 1)}"
              + f", in the skill{'s' * (len(skills) != 1)} {names}" * bool(skills))
        # A skill keeps its license file at its top, and files further down can be anything.
        licensed = {path.rpartition("/")[0] if skills else folder for path in files
                    if is_license_name(path.rpartition("/")[2])}
        bare = [place for place in skills or [folder] if place not in licensed
                and (root / place).is_dir() and not (root / place).is_symlink()]
        if bare:
            project.report.add("Third-party code", "look", f"no license file in {', '.join(bare)}. "
                               "Where another project wrote the code, check that the text of its "
                               "license is there")
    check_texts(project)
    packages = check_packages(project)
    check_readmes(project, packages)
    check_headers(project, arguments.all)
    return project.report.show()


def run_package(arguments: argparse.Namespace) -> int:
    texts, report = official(), Report()
    for name in arguments.files:
        check_built(name, texts, report)
    return report.show()


def run_headers(arguments: argparse.Namespace) -> int:
    texts = official()
    first = Path(arguments.files[0]).resolve()
    top = git(first if first.is_dir() else first.parent, "rev-parse", "--show-toplevel")
    root = Path(top.rstrip("\n") if top else ".").resolve()
    own = own_skills(arguments.own, root)
    chosen: dict[str, str] = {}  # Each file's path from the root, and as it was named.
    skills: dict[str, set[str]] = defaultdict(set)
    done: dict[str, list[str]] = defaultdict(list)
    for name in arguments.files:
        folder = Path(name) if Path(name).is_dir() else Path(name).parent
        inside = [Path(name).name] if not Path(name).is_dir() else [
            path for path in all_files(folder) if is_code(path) and (folder / path).is_file()]
        place = folder.resolve()
        for path in inside:
            file = os.path.normpath(folder / path)
            at = Path(os.path.relpath(place / path, root)).as_posix()
            skill = skill_of(at, own)
            if at in chosen or skipped(Path(file).as_posix(), arguments.skip):
                continue
            if skill:
                skills[skill].add(at)
            elif foreign_folder(at, own) is None:
                chosen[at] = file
            elif not Path(name).is_dir():
                done["left"].append(f"{file}: in a folder for other projects' code")
    files = list(chosen.values())
    if not files and not skills and not done:
        sys.exit("There is no file of code here")
    arguments.years = {} if arguments.year or not arguments.add or not files \
        else years_added(Path(files[0]).resolve().parent)
    for name in files:
        what, why = rewrite(Path(name), arguments, texts)
        done[what].append(f"{name}: {why}")
    titles = {"changed": "Would change" if arguments.dry_run else "Changed",
              "left": "Left alone. Look at each one", "none": "No license line. --add gives one",
              "same": "Already offer both"}
    for what, title in titles.items():
        if done[what]:
            print(f"{title}: {len(done[what])}")
            if what != "same":
                print("".join(f"  {line}\n" for line in done[what]), end="")
    if skills:
        print(f"Skills left out. If this project wrote one, add --own <folder>: {len(skills)}")
        for skill, paths in sorted(skills.items()):
            print(f"  {skill}: {len(paths)} file{'s' * (len(paths) != 1)} of code")
    return 0


def run_copy(arguments: argparse.Namespace) -> int:
    root, to = Path(arguments.folder).resolve(), Path(arguments.to).resolve()
    if to == root or root in to.parents:
        sys.exit("Copy the project to a folder outside it")
    if to.exists() and (not to.is_dir() or any(to.iterdir())):
        sys.exit(f"{to} isn't an empty folder")
    files = [path for path in all_files(root)  # Git also lists submodules and deleted files.
             if (root / path).is_symlink() or (root / path).is_file()]
    for path in files:
        (to / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / path, to / path, follow_symlinks=False)
    print(f"Copied {len(files)} files to {to}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check a project that offers its code under MIT or Apache 2.0.")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="find what is missing or wrong, and change nothing")
    check.add_argument("folder", nargs="?", default=".", help="the project's root")
    check.add_argument("--skip", action="append", default=[], metavar="PATH",
                       help="leave out a file or folder, such as third-party code; repeatable")
    check.add_argument("--all", action="store_true", help="list every file, not the first five")
    check.add_argument("--own", action="append", default=[], metavar="FOLDER",
                       help="the folder of a coding agent's skill that the project wrote, which is "
                            "left out otherwise; repeatable")
    check.set_defaults(run=run_check)
    package = commands.add_parser("package", help="check that built packages hold both texts")
    package.add_argument("files", nargs="+", metavar="FILE", help="a built package")
    package.set_defaults(run=run_package)
    headers = commands.add_parser("headers", help="make source headers offer both licenses")
    headers.add_argument("files", nargs="+", metavar="FILE",
                         help="one of the project's own files, or a folder of them")
    headers.add_argument("--skip", action="append", default=[], metavar="PATH",
                         help="leave out a file or folder inside a folder you name; repeatable")
    headers.add_argument("--own", action="append", default=[], metavar="FOLDER",
                         help="the folder of a coding agent's skill that the project wrote, which "
                              "is left out otherwise; repeatable")
    headers.add_argument("--holder", action="append", required=True, metavar="NAME",
                         help="the copyright holder; repeat it for each name the project has used")
    headers.add_argument("--add", action="store_true",
                         help="also give a header to files that name no license")
    headers.add_argument("--year", help="the year in new headers, in place of the one from Git")
    headers.add_argument("--dry-run", action="store_true", help="say what would change")
    headers.set_defaults(run=run_headers)
    copy = commands.add_parser("copy", help="copy the project's files without Git's history")
    copy.add_argument("folder", nargs="?", default=".", help="the project's root")
    copy.add_argument("to", metavar="TO", help="a new or empty folder outside the project")
    copy.set_defaults(run=run_copy)
    arguments = parser.parse_args()
    return int(arguments.run(arguments))


if __name__ == "__main__":
    sys.exit(main())
