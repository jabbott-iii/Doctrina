#!/usr/bin/env python3
"""Write a Cursor-format copy of each rule, rules/<name>.mdc, next to its source, rules/<name>.md.

The Grok Build Directory (https://grok-build.directory/), which cursor.directory redirects to, lists
a repository's rules only as rules/*.mdc files on its default branch. An .mdc file is the format
Cursor, now Grok Build, loads from .cursor/rules/: Markdown whose front matter says when the agent
loads the rule.

- `alwaysApply: true` loads it in every session, as Claude Code loads a rule without `paths`.
- `globs` loads it when the agent works on a file that matches one of the patterns, as `paths`
  does in Claude Code. The patterns are the same.

Each copy keeps the text after its source's front matter exactly. Its front matter adds `title`,
the rule's heading, which the directory shows as the rule's name, and `description`, the rule's
entry in README.md's "Rules" list as one line of plain text of 160 characters or fewer.

    python plugin/mdc.py          # write the copies
    python plugin/mdc.py --check  # list the copies that are missing or out of date, and fail

The Copies workflow (.github/workflows/copies.yml) runs the check on every change. It needs PyYAML,
pinned in requirements.txt.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The website's build reads README.md's "Rules" list and each rule's front matter, and stops if the
# list and rules/ disagree. Reuse it, so README.md stays the one place a rule is described.
sys.path.insert(0, str(ROOT / "site"))
import build as site  # noqa: E402

RULES = ROOT / "rules"


def quote(text: str) -> str:
    # A JSON string is also a YAML double-quoted string.
    return json.dumps(text, ensure_ascii=False)


def mdc(rule: site.Rule) -> str:
    source = RULES / f"{rule.name}.md"
    _, body = site.front_matter(source)
    lines = [
        "---",
        f"# Written by plugin/mdc.py from rules/{rule.name}.md. Edit that file instead.",
        f"title: {quote(site.heading(body, source))}",
        f"description: {quote(site.clip(site.plain(rule.description)))}",
    ]
    if rule.paths:
        lines += ["alwaysApply: false", "globs:", *(f"  - {quote(path)}" for path in rule.paths)]
    else:
        lines.append("alwaysApply: true")
    return "\n".join([*lines, "---", body])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true",
                        help="write nothing, and fail if a copy is missing or out of date")
    args = parser.parse_args()

    rules = site.read_rules((ROOT / "README.md").read_text(encoding="utf-8"))
    copies = {RULES / f"{rule.name}.mdc": mdc(rule) for rule in rules}
    stale = [path for path, text in copies.items()
             if not path.exists() or path.read_text(encoding="utf-8") != text]
    # A copy whose rule was renamed or removed. Delete it by hand, after a look.
    orphans = sorted(set(RULES.glob("*.mdc")) - copies.keys())

    problems = [f"{path.relative_to(ROOT)} has no rule; delete it" for path in orphans]
    if args.check:
        problems += [f"{path.relative_to(ROOT)} is missing or out of date" for path in stale]
    else:
        for path in stale:
            path.write_text(copies[path], encoding="utf-8", newline="\n")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        sys.exit("plugin/mdc.py: run `python plugin/mdc.py`, and commit each rule with its copy")
    if args.check:
        print(f"Checked {len(copies)} .mdc copies: each matches its rule")
    else:
        print(f"Wrote {len(stale)} .mdc copies; {len(copies) - len(stale)} were already current")


if __name__ == "__main__":
    main()
