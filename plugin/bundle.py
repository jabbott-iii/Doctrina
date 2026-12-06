#!/usr/bin/env python3
"""Bundle Doctrina's skills into a Claude Code plugin in plugin/_build/doctrina/.

A plugin is a folder that Claude Code installs as one unit. This one holds every skill in skills/,
the license, the icon, a README generated from the "Skills" list in README.md, and two manifests
in .claude-plugin/:

- plugin.json names the plugin and its version, and gives Claude's plugin directory the details
  its listing shows.
- marketplace.json makes the folder a marketplace (a catalog Claude Code can install plugins
  from) that lists this one plugin, so Claude Code can install it straight from the `plugin`
  branch.

A third manifest, plugin.json in the folder's root, makes the same folder an Agent Plugins 1.0
plugin (https://agent-plugins.org/specification), a format that Codex, Cursor, GitHub Copilot,
VS Code, and Kiro load. Those clients find the skills in skills/ on their own.

A fourth, gemini-extension.json in the folder's root, makes it a Gemini CLI extension. The same
manifest sits in the root of the repository's `main` branch, because the Gemini CLI extension
gallery finds extensions with GitHub code search, which reads only the default branch. This script
stops if the two differ, and for a release, if the one on `main` doesn't carry its version.

Each skill that only the user may start (`disable-model-invocation: true`) also gets
agents/openai.yaml, which tells Codex the same thing.

The Plugin workflow (.github/workflows/plugin.yml) runs this script on every change to a skill and
checks the result with `claude plugin validate`. When a version tag such as v1.2.0 is pushed, it
also commits the result to the `plugin` branch, which Claude's plugin directory follows.

    python plugin/bundle.py                  # version 0.0.0, for checks
    python plugin/bundle.py --version 1.2.0  # a release

It also writes plugin/_build/release-notes.md, which lists each skill's version for the GitHub
release. It needs PyYAML, pinned in requirements.txt, and Git.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NoReturn

ROOT = Path(__file__).resolve().parent.parent
# The website's build reads the "Skills" list in README.md and each skill's front matter, and
# stops if the list and skills/ disagree. Reuse it, so README.md stays the one place a skill is
# described.
sys.path.insert(0, str(ROOT / "site"))
import build as site  # noqa: E402

NAME = "doctrina"
OUT = ROOT / "plugin" / "_build"
BUNDLE = OUT / NAME
BRANCH = "plugin"
ICON = ROOT / "site" / "assets" / "img" / "icon.png"
SITE_URL = site.DEFAULT_SITE_URL
REPO = "jabbott-iii/Doctrina"

# At most 160 characters, because Claude's plugin directory and Claude Code show it on its own.
DESCRIPTION = (
    "Slash commands that plan a project and work through its roadmap, sweep code for bugs and "
    "vulnerabilities, draw diagrams, and build courses."
)
# The description in the Agent Plugins and Gemini CLI manifests, whose clients don't start a skill
# with a slash command.
PORTABLE_DESCRIPTION = (
    "Skills that plan a project and work through its roadmap, sweep code for bugs and "
    "vulnerabilities, draw diagrams, and build courses."
)
AUTHOR = {"name": site.AUTHOR, "url": "https://jabbott.dev/"}
AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
GEMINI_MANIFEST = "gemini-extension.json"
# Codex starts a skill on its own unless the skill's agents/openai.yaml turns that off.
CODEX_MANUAL = "policy:\n  allow_implicit_invocation: false\n"
KEYWORDS = [
    "roadmap", "documentation", "code-review", "security", "refactoring", "diagrams", "courses",
    "localization", "github", "license",
]


def fail(message: str) -> NoReturn:
    sys.exit(f"plugin/bundle.py: {message}")


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        fail(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def plugin_manifest(version: str) -> dict:
    return {
        "name": NAME,
        "displayName": "Doctrina",
        "version": version,
        "description": DESCRIPTION,
        "author": AUTHOR,
        "homepage": SITE_URL,
        "repository": site.REPO_URL,
        "license": "MIT",
        "keywords": KEYWORDS,
        # Claude's plugin directory shows these on the plugin's listing.
        "icon": f"./{ICON.name}",
        "documentationUrl": f"{SITE_URL}skills/",
        "supportUrl": f"{site.REPO_URL}/issues",
    }


def agent_plugin_manifest(version: str) -> dict:
    # Agent Plugins 1.0 allows only these top-level fields (and `extensions`), and only `name`,
    # `email`, and `url` in `author`. Claude Code's own fields, such as `icon`, stay in
    # .claude-plugin/plugin.json. Taking the values from it keeps the two manifests in step.
    claude = plugin_manifest(version)
    fields = ["name", "version", "author", "homepage", "repository", "license", "keywords"]
    return ({"$schema": AGENT_PLUGINS_SCHEMA, "description": PORTABLE_DESCRIPTION}
            | {field: claude[field] for field in fields})


def gemini_manifest(version: str) -> dict:
    # Gemini CLI requires only `name` and `version`. It checks for updates against the latest
    # release's tag and shows this version.
    return {"name": NAME, "version": version, "description": PORTABLE_DESCRIPTION}


def check_gemini_manifest(version: str) -> None:
    """Stop unless gemini-extension.json in the repository's root matches the bundle's. Version
    0.0.0 is only a check, so any released version may stand there then."""
    try:
        held = json.loads((ROOT / GEMINI_MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        fail(f"can't read {GEMINI_MANIFEST}: {error}")
    held_version = str(held.get("version")) if isinstance(held, dict) else ""
    expected = gemini_manifest(held_version if version == "0.0.0" else version)
    if held != expected or not re.fullmatch(r"\d+\.\d+\.\d+", held_version):
        fail(f"{GEMINI_MANIFEST} in the repository's root must read as follows, with the version "
             f"of the release:\n{json.dumps(expected, indent=2)}")


def marketplace_manifest() -> dict:
    return {
        "name": NAME,
        "description": "Doctrina's skills for Claude Code, as one plugin.",
        "owner": AUTHOR,
        # "./" is the folder that holds .claude-plugin/, so the marketplace and the plugin are the
        # same folder. Claude Code takes the version from plugin.json.
        "plugins": [
            {"name": NAME, "source": "./", "description": DESCRIPTION, "category": "development"}
        ],
    }


def with_prefix(text: str, names: list[str]) -> str:
    """Prefix each skill's command with the plugin's name, as Claude Code shows it: `/next-task`
    becomes `/doctrina:next-task`. The longest names go first, so one name that starts another
    can't match inside it."""
    pattern = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    return re.sub(rf"`/({pattern})(?=[`\s])", rf"`/{NAME}:\1", text)


def readme(skills: list[site.Skill], version: str, commit: str) -> str:
    names = [s.name for s in skills]
    lines = [
        "# Doctrina",
        "",
        f"Doctrina's {len(skills)} skills for Claude Code, as one plugin. Each skill teaches "
        "Claude a whole task, such as planning a project's roadmap and working through it one "
        "task at a time, sweeping code for bugs and security vulnerabilities, drawing "
        "architecture diagrams, or building a course.",
        "",
        f"This is version {version}, built from [{REPO}]({site.REPO_URL}) at commit "
        f"[`{commit[:12]}`]({site.REPO_URL}/commit/{commit}). Every release replaces the files "
        f"on the `{BRANCH}` branch, so change a skill in `skills/` on the `main` branch, not "
        "here.",
        "",
        "## Adopt the rules first",
        "",
        "Each skill relies on some of Doctrina's rules, such as `writing.md` and `commits.md`, "
        "and its description below names them. A rule's **Project details** section holds the "
        "values that are specific to your repository, such as its checks and its commit scopes. "
        "A plugin can't install rules, so copy each rule a skill relies on into your "
        "repository's `.claude/rules/` folder and fill in its values, as "
        f"[Doctrina's rules page]({SITE_URL}rules/) explains.",
        "",
        "## Install",
        "",
        "In Claude Code, add this branch as a marketplace, then install the plugin from it:",
        "",
        "```text",
        f"/plugin marketplace add {REPO}@{BRANCH}",
        f"/plugin install {NAME}@{NAME}",
        "```",
        "",
        "Codex reads the same marketplace. Add it, then install the plugin from it:",
        "",
        "```bash",
        f"codex plugin marketplace add {REPO}@{BRANCH}",
        f"codex plugin add {NAME}@{NAME}",
        "```",
        "",
        "In Gemini CLI, install the latest GitHub release, whose zip file holds this folder:",
        "",
        "```bash",
        f"gemini extensions install {site.REPO_URL}",
        "```",
        "",
        "The folder is also an [Agent Plugins 1.0](https://agent-plugins.org/specification) "
        "plugin: `plugin.json` in its root describes it in that format. Other clients that load "
        "the format, such as Cursor, GitHub Copilot, VS Code, and Kiro, can load the same "
        "folder too; follow each client's documentation to install it.",
        "",
        "## Skills",
        "",
    ]
    if all(s.manual for s in skills):
        lines += [
            "Each skill starts only when you type its command; Claude never starts one on its "
            f"own. A command starts with the plugin's name, such as `/{NAME}:next-task`.",
            "",
            "Other clients name a skill's command their own way. In Codex, each skill's "
            "`agents/openai.yaml` asks Codex to start the skill only when you name it. Gemini "
            "CLI has no such setting, so it may start a skill on its own when a request matches "
            "the skill's description.",
            "",
        ]
    for skill in skills:
        lines += [
            f"### {skill.title}",
            "",
            f"`/{NAME}:{skill.command.removeprefix('/')}`",
            "",
            with_prefix(skill.description, names),
            "",
        ]
    lines += [
        "## License",
        "",
        "The MIT License covers these skills; see `LICENSE`.",
    ]
    return "\n".join(lines) + "\n"


def release_notes(skills: list[site.Skill], version: str) -> str:
    lines = [
        f"Doctrina's {len(skills)} skills for Claude Code, as one plugin. The `{BRANCH}` branch "
        f"holds this release, and `{NAME}-v{version}.zip` below holds the same folder.",
        "",
        "Install it in Claude Code:",
        "",
        "```text",
        f"/plugin marketplace add {REPO}@{BRANCH}",
        f"/plugin install {NAME}@{NAME}",
        "```",
        "",
        "Install it in Gemini CLI, which takes the zip file from the latest release:",
        "",
        "```bash",
        f"gemini extensions install {site.REPO_URL}",
        "```",
        "",
        "| Skill | Version |",
        "| --- | --- |",
    ]
    for skill in skills:
        meta, _ = site.front_matter(ROOT / "skills" / skill.name / "SKILL.md")
        skill_version = (meta.get("metadata") or {}).get("version", "none")
        lines.append(f"| `/{NAME}:{skill.name}` | {skill_version} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--version", default="0.0.0",
                        help="the plugin's version, such as 1.2.0 (default: 0.0.0)")
    args = parser.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        fail(f"the version must look like 1.2.0, not {args.version!r}")
    if not ICON.is_file():
        fail(f"{ICON.relative_to(ROOT)} is missing; draw it with site/share.py")
    check_gemini_manifest(args.version)

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    skills = site.read_skills(readme_text)
    commit = git("rev-parse", "HEAD")

    shutil.rmtree(OUT, ignore_errors=True)
    for skill in skills:
        shutil.copytree(ROOT / "skills" / skill.name, BUNDLE / "skills" / skill.name)
        codex = BUNDLE / "skills" / skill.name / "agents" / "openai.yaml"
        if skill.manual and not codex.exists():
            codex.parent.mkdir(exist_ok=True)
            codex.write_text(CODEX_MANUAL, encoding="utf-8")
    shutil.copy2(ROOT / "LICENSE", BUNDLE / "LICENSE")
    shutil.copy2(ICON, BUNDLE / ICON.name)
    (BUNDLE / "README.md").write_text(readme(skills, args.version, commit), encoding="utf-8")
    manifests = BUNDLE / ".claude-plugin"
    manifests.mkdir()
    for path, data in [(manifests / "plugin.json", plugin_manifest(args.version)),
                       (manifests / "marketplace.json", marketplace_manifest()),
                       (BUNDLE / "plugin.json", agent_plugin_manifest(args.version)),
                       (BUNDLE / GEMINI_MANIFEST, gemini_manifest(args.version))]:
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (OUT / "release-notes.md").write_text(release_notes(skills, args.version), encoding="utf-8")

    print(f"Built {BUNDLE.relative_to(ROOT)}: version {args.version}, {len(skills)} skills")


if __name__ == "__main__":
    main()
