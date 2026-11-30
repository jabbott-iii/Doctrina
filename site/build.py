#!/usr/bin/env python3
"""Build Doctrina's website into site/_build/.

The site has a home page, a page that describes each skill, a page that describes each rule, and
each course's Jupyter Book. The skills and rules pages are generated from the "Skills" and "Rules"
lists in README.md and from each file's front matter, so README.md stays the one place where a
rule or skill is described. The build stops if a rule or skill is missing from README.md.

    python site/build.py                                    # the site as GitHub Pages serves it
    python site/build.py --site-url http://localhost:8000/  # for a local preview
    python site/build.py --skip-courses                     # the three pages only

It needs PyYAML, and Jupyter Book to build the courses, both pinned in requirements.txt.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import html
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = SITE / "_build"
REPO_URL = "https://github.com/jabbott-iii/Doctrina"
DEFAULT_SITE_URL = "https://jabbott.dev/Doctrina/"

# Accent colors for the course tiles, in the order of the courses' folder names. CSS defines a
# matching .accent-<name> class for each.
COURSE_ACCENTS = ["violet", "green", "rust", "teal", "amber"]


# ---------- Reading the repository ----------


@dataclass
class Rule:
    name: str  # the file name without .md, such as "writing"
    title: str  # the rule's heading without " standards", such as "Writing"
    description: str  # Markdown, from README.md
    paths: list[str]  # the paths front matter; empty means every session
    adopted: bool  # Doctrina keeps a copy in .claude/rules/


@dataclass
class Skill:
    name: str
    title: str
    command: str  # such as "/build-course <description>"
    description: str  # Markdown, from README.md, without the leading command
    adopted: bool
    manual: bool  # disable-model-invocation: only the user starts it


@dataclass
class Course:
    code: str  # the folder name, such as "lua101"
    label: str  # such as "LUA101"
    name: str  # such as "Lua from Front to Back"
    description: str
    modules: int
    labs: int


def fail(message: str) -> NoReturn:
    sys.exit(f"site/build.py: {message}")


def front_matter(path: Path) -> tuple[dict, str]:
    """Return a Markdown file's front matter and the text after it."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    return yaml.safe_load(head) or {}, body


def heading(body: str, path: Path) -> str:
    match = re.search(r"^# (.+)$", body, re.M)
    if not match:
        fail(f"{path.relative_to(ROOT)} has no '# ' title")
    return match.group(1).strip()


def readme_list(readme: str, section: str) -> dict[str, str]:
    """Return {linked path: description} for each bullet under a README.md section."""
    match = re.search(rf"^## {section}\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    if not match:
        fail(f"README.md has no '## {section}' section")
    entries = {}
    for block in re.split(r"\n(?=- \[)", match.group(1).strip()):
        bullet = re.match(r"- \[`([^`]+)`\]\([^)]+\):\s*(.*)", block, re.S)
        if not bullet:
            fail(f"can't read this bullet under '## {section}' in README.md:\n{block[:200]}")
        entries[bullet.group(1)] = " ".join(bullet.group(2).split())
    return entries


def read_rules(readme: str) -> list[Rule]:
    listed = readme_list(readme, "Rules")
    files = {f"rules/{p.name}" for p in (ROOT / "rules").glob("*.md")}
    if files - listed.keys():
        fail(f"README.md's Rules list is missing {', '.join(sorted(files - listed.keys()))}")
    if listed.keys() - files:
        extra = ", ".join(sorted(listed.keys() - files))
        fail(f"README.md lists rules that don't exist: {extra}")
    rules = []
    for path, description in listed.items():
        file = ROOT / path
        meta, body = front_matter(file)
        rules.append(
            Rule(
                name=file.stem,
                title=re.sub(r" standards$", "", heading(body, file)),
                # README.md writes each description as a fragment after a colon.
                description=description[:1].upper() + description[1:],
                paths=list(meta.get("paths") or []),
                adopted=(ROOT / ".claude/rules" / file.name).exists(),
            )
        )
    return rules


def read_skills(readme: str) -> list[Skill]:
    listed = readme_list(readme, "Skills")
    folders = {f"skills/{p.parent.name}/" for p in (ROOT / "skills").glob("*/SKILL.md")}
    if folders - listed.keys():
        fail(f"README.md's Skills list is missing {', '.join(sorted(folders - listed.keys()))}")
    if listed.keys() - folders:
        extra = ", ".join(sorted(listed.keys() - folders))
        fail(f"README.md lists skills that don't exist: {extra}")
    skills = []
    for path, description in listed.items():
        file = ROOT / path / "SKILL.md"
        meta, body = front_matter(file)
        name = meta.get("name") or file.parent.name
        # Each README entry starts with the command, such as "`/next-task [task-id]` works
        # through ...". Show the command on its own line and the rest as a sentence.
        command = f"/{name} {meta.get('argument-hint', '')}".strip()
        lead = re.match(r"`(/[^`]+)`\s+(.*)", description)
        if lead:
            command, description = lead.group(1), lead.group(2)
            description = description[:1].upper() + description[1:]
        skills.append(
            Skill(
                name=name,
                title=heading(body, file),
                command=command,
                description=description,
                adopted=(ROOT / ".claude/skills" / file.parent.name).is_dir(),
                manual=bool(meta.get("disable-model-invocation")),
            )
        )
    return skills


def read_courses() -> list[Course]:
    courses = []
    for config in sorted((ROOT / "courses").glob("*/myst.yml")):
        project = yaml.safe_load(config.read_text(encoding="utf-8"))["project"]
        label, _, name = project["title"].partition(": ")
        toc = project.get("toc", [])
        modules = [e for e in toc if str(e.get("title", "")).startswith("Module ")]
        pages = [c.get("file", "") for m in modules for c in m.get("children", [])]
        labs = sum(1 for f in pages if f.endswith(".ipynb"))
        courses.append(
            Course(
                code=config.parent.name,
                label=label,
                name=name,
                description=project.get("description", ""),
                modules=len(modules),
                labs=labs,
            )
        )
    return courses


# ---------- Writing HTML ----------


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def inline(markdown: str, rule_href: str, rule_names: set[str]) -> str:
    """Convert the Markdown README.md's lists use (code spans and bold) to HTML.

    A code span that names a rule, such as `writing.md`, links to that rule's card.
    """
    parts = re.split(r"(`[^`]+`)", markdown)
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            code = part[1:-1]
            tag = f"<code>{esc(code)}</code>"
            if code.endswith(".md") and code[:-3] in rule_names:
                tag = f'<a href="{rule_href}#{code[:-3]}">{tag}</a>'
            out.append(tag)
        else:
            text = html.escape(part, quote=False)
            out.append(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text))
    return "".join(out)


def plain(markdown: str) -> str:
    return re.sub(r"[`*]", "", markdown)


def plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


ICONS = {
    # The Doctrina mark: jabbott.dev's hexagon, with an open book in place of the "A".
    "mark": '<svg class="{cls}" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    '<path d="M32 4 56 18v28L32 60 8 46V18Z" fill="none" stroke="currentColor" stroke-width="2.5"/>'
    '<path d="M32 12 50 22.5v19L32 52 14 41.5v-19Z" fill="currentColor" opacity=".08"/>'
    '<path d="M18 21.5c4.8-1.1 9.3-.5 12.8 1.9v17.4c-3.5-2.2-8-2.8-12.8-1.9Z'
    'M46 21.5c-4.8-1.1-9.3-.5-12.8 1.9v17.4c3.5-2.2 8-2.8 12.8-1.9Z" fill="#eef2f3"/>'
    '<path d="M28.6 45h6.8L32 51Z" fill="#f2c200"/></svg>',
    "home": '<path d="M3 11.5 12 4l9 7.5M5.5 9.5V20h13V9.5M10 20v-5.5h4V20"/>',
    "skills": '<path d="M3 5h18v14H3z"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15H17"/>',
    "rules": '<path d="M6 3h8.5L19 7.5V21H6z"/><path d="M14 3v5h5M9 12h7M9 15.5h7M9 19h4"/>',
    "course": '<path d="M12 6.5C9.8 5 6.8 4.5 3 5v13c3.8-.5 6.8 0 9 1.5 2.2-1.5 5.2-2 9-1.5V5'
    'c-3.8-.5-6.8 0-9 1.5ZM12 6.5v13"/>',
    "arrow": '<path d="M3 12h16M13 6l6 6-6 6"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
}

GITHUB_ICON = (
    '<svg class="icon {cls}" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" '
    'focusable="false"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 '
    "5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-"
    ".94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52"
    ".28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 "
    "0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1"
    ".16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 "
    "1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z\"/></svg>"
)


def icon(name: str, cls: str = "", size: int = 18) -> str:
    if name == "mark":
        return ICONS["mark"].format(cls=cls or "icon")
    if name == "github":
        return GITHUB_ICON.format(cls=cls)
    return (
        f'<svg class="icon {cls}" viewBox="0 0 24 24" width="{size}" height="{size}" '
        'aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linecap="square">{ICONS[name]}</svg>'
    )


def render(template: str, **values: str) -> str:
    """Fill each {{ name }} in a template; a name with no value stops the build."""

    def value(match: re.Match) -> str:
        key = match.group(1)
        if key not in values:
            fail(f"no value for {{{{ {key} }}}}")
        return values[key]

    return re.sub(r"\{\{\s*(\w+)\s*\}\}", value, template)


@dataclass
class Page:
    slug: str  # "" for the home page, otherwise the folder name
    title: str
    description: str
    body: str

    @property
    def root(self) -> str:
        """The relative path from this page back to the site's root."""
        return "../" if self.slug else "./"


def nav_tile(page: Page, slug: str, label: str, icon_name: str, modifier: str) -> str:
    current = page.slug == slug
    state = ' is-current" aria-current="page' if current else ""
    href = page.root + (slug + "/" if slug else "")
    return (
        f'<a class="nav-tile nav-tile--{modifier}{state}" href="{href}">'
        f'<span class="nav-tile__fx"></span><span class="nav-tile__icon">{icon(icon_name)}</span>'
        f"<span>{label}</span></a>"
    )


def layout(page: Page, site_url: str, courses: list[Course], assets: dict[str, str]) -> str:
    template = (SITE / "templates/layout.html").read_text(encoding="utf-8")
    nav = "\n        ".join(
        [
            nav_tile(page, "", "Home", "home", "neutral"),
            nav_tile(page, "skills", "Skills", "skills", "skills"),
            nav_tile(page, "rules", "Rules", "rules", "rules"),
            f'<a class="nav-tile nav-tile--neutral" href="{REPO_URL}" rel="noopener" '
            'target="_blank"><span class="nav-tile__fx"></span>'
            f'<span class="nav-tile__icon">{icon("github")}</span><span>GitHub</span>'
            '<span class="sr-only"> (opens in a new tab)</span></a>',
        ]
    )
    course_links = "\n            ".join(
        f'<li><a href="{page.root}{c.code}/">{esc(c.label)}: {esc(c.name)}</a></li>'
        for c in courses
    )
    title = "Doctrina" if not page.slug else f"{page.title} · Doctrina"
    return render(
        template,
        title=esc(title),
        description=esc(page.description),
        canonical=esc(site_url + (page.slug + "/" if page.slug else "")),
        root=page.root,
        css=assets["css"],
        js=assets["js"],
        page=page.slug or "home",
        backdrop=(SITE / "templates/backdrop.html").read_text(encoding="utf-8").rstrip(),
        mark=icon("mark", "brand__mark"),
        nav=nav,
        course_links=course_links,
        repo_url=REPO_URL,
        year=str(datetime.date.today().year),
        content=page.body,
    )


def breadcrumbs(title: str) -> str:
    return (
        '<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>'
        f'<li><a href="../">Home</a></li><li aria-current="page">{esc(title)}</li>'
        "</ol></nav>"
    )


def page_head(eyebrow: str, title: str, lede: str) -> str:
    return (
        '<header class="page-head"><div>'
        f'<p class="eyebrow">{eyebrow}</p>'
        f'<h1 class="section-title section-title--xl">{title}</h1></div>'
        f'<p class="page-head__lede">{lede}</p></header>'
    )


def filter_panel(noun: str) -> str:
    return (
        f'<div class="filter side-panel panel" data-filter data-noun="{noun[:-1]}" hidden>'
        f'<h2 class="side-panel__title"><label for="filter-input">Filter {noun}</label></h2>'
        '<div class="filter__field">'
        f'{icon("search", "filter__icon")}'
        '<input id="filter-input" class="filter__input" type="search" autocomplete="off" '
        f'spellcheck="false" placeholder="Name, language, or tool">'
        "</div>"
        '<p class="filter__status" data-filter-status aria-live="polite"></p>'
        "</div>"
    )


def home_page(rules: list[Rule], skills: list[Skill], courses: list[Course]) -> Page:
    def portal(index: int, kind: str, accent: str, href: str, icon_name: str, title: str,
               sub: str, text: str, meta: str) -> str:
        sub_html = f'<p class="portal__sub">{sub}</p>' if sub else ""
        return f"""
      <li class="portal accent-{accent}">
        <span class="portal__fx" aria-hidden="true">{icon(icon_name, "portal__ghost")}</span>
        <div class="portal__top">
          <span class="portal__index">{index:02d} <span class="portal__kind">// {kind}</span></span>
          <span class="portal__icon">{icon(icon_name)}</span>
        </div>
        <h2 class="portal__title"><a href="{href}">{title}</a></h2>
        {sub_html}
        <p class="portal__text">{text}</p>
        <p class="portal__meta"><span>{meta}</span>{icon("arrow", "portal__arrow")}</p>
      </li>"""

    tiles = [
        portal(1, "Library", "amber", "skills/", "skills", "Skills", "",
               "Slash commands that carry out a whole task in Claude Code, from building a course "
               "or a roadmap to sweeping code for bugs and security vulnerabilities.",
               plural(len(skills), "skill")),
        portal(2, "Library", "teal", "rules/", "rules", "Rules", "",
               "Standards that Claude Code follows while it works: writing, commits, testing, and "
               "the languages and platforms a repository uses.",
               plural(len(rules), "rule")),
    ]
    for i, course in enumerate(courses):
        tiles.append(
            portal(3 + i, "Course", COURSE_ACCENTS[i % len(COURSE_ACCENTS)], f"{course.code}/",
                   "course", esc(course.label), esc(course.name), esc(course.description),
                   f"{plural(course.modules, 'module')} · {plural(course.labs, 'lab')}")
        )
    body = f"""<div class="container">
  <section class="welcome" aria-labelledby="welcome-title">
    <span class="hex-avatar hex-avatar--lg" aria-hidden="true">
      <span class="hex-avatar__inner">{icon("mark", "hex-avatar__mark")}</span>
    </span>
    <div class="welcome__copy">
      <p class="kicker">jabbott.dev <span class="kicker__sep">//</span> Library</p>
      <h1 class="welcome__title" id="welcome-title">Doctrina</h1>
      <p class="welcome__text">A library of portable rules and skills for AI coding agents such as
        Claude Code. Any repository can copy one and fill in the values that are specific to it.
        Doctrina is also where free, self-paced courses are written and built.</p>
    </div>
  </section>

  <nav aria-label="Library and courses">
    <ul class="portals">{"".join(tiles)}
    </ul>
  </nav>
</div>"""
    return Page(
        slug="",
        title="Doctrina",
        description="Portable rules and skills for AI coding agents such as Claude Code, and free, "
        "self-paced courses built with them.",
        body=body,
    )


def item_card(anchor: str, file_label: str, title: str, description_html: str, search: str,
              adopted: bool, extra: str, source: str, source_label: str) -> str:
    status = '<span class="status" data-status="adopted">Used by Doctrina</span>' if adopted else ""
    return f"""
        <li class="item" id="{anchor}" data-search="{esc(search.lower())}">
          <p class="item__meta"><span class="item__file">{file_label}</span>{status}</p>
          <h3 class="item__name"><a href="#{anchor}">{esc(title)}</a></h3>
          {extra}
          <p class="item__summary">{description_html}</p>
          <div class="item__links">
            <a class="btn btn--ghost btn--sm" href="{source}" rel="noopener" target="_blank">
              {icon("github")}<span>{source_label}</span>
              <span class="sr-only">: {esc(title)}, on GitHub (opens in a new tab)</span>
            </a>
          </div>
        </li>"""


def group(anchor: str, title: str, intro: str, cards: list[str], noun: str) -> str:
    return f"""
    <section class="group" aria-labelledby="{anchor}-title" data-group>
      <div class="section-head">
        <h2 class="section-title" id="{anchor}-title">{title}</h2>
        <span class="section-head__count">{plural(len(cards), noun)}</span>
      </div>
      <p class="group__intro">{intro}</p>
      <ul class="item-grid">{"".join(cards)}
      </ul>
    </section>"""


def empty_note(noun: str) -> str:
    return (
        '<div class="archive-empty" data-filter-empty hidden>'
        f'<p class="archive-empty__title">No {noun} match</p>'
        '<p class="archive-empty__text">Try a shorter word, such as a language or a tool.</p>'
        "</div>"
    )


def readme_link(anchor: str) -> str:
    return (
        f'<a class="link-arrow link-arrow--sm" href="{REPO_URL}#{anchor}" rel="noopener" '
        f'target="_blank">Commands in the README{icon("arrow")}'
        '<span class="sr-only"> (opens in a new tab)</span></a>'
    )


def rules_page(rules: list[Rule]) -> Page:
    names = {r.name for r in rules}

    def card(rule: Rule) -> str:
        if rule.paths:
            patterns = "".join(f"<li><code>{esc(p)}</code></li>" for p in rule.paths)
            scope = (
                '<details class="scope"><summary>Loads for '
                f'{plural(len(rule.paths), "file pattern")}</summary>'
                f'<ul class="scope__list">{patterns}</ul></details>'
            )
        else:
            scope = '<p class="scope scope--always">Loads in every session</p>'
        return item_card(
            anchor=rule.name,
            file_label=f"{esc(rule.name)}.md",
            title=rule.title,
            description_html=inline(rule.description, "", names),
            search=f"{rule.name} {rule.title} {plain(rule.description)} {' '.join(rule.paths)}",
            adopted=rule.adopted,
            extra=scope,
            source=f"{REPO_URL}/blob/main/rules/{rule.name}.md",
            source_label="Read the rule",
        )

    always = [card(r) for r in rules if not r.paths]
    scoped = [card(r) for r in rules if r.paths]
    body = f"""<div class="container">
  {breadcrumbs("Rules")}
  {page_head("Portable library", "Rules",
             "A rule is a Markdown file of standards that Claude Code loads from a repository’s "
             "<code>.claude/rules/</code> folder. The values that differ between repositories go "
             "in the rule’s <strong>Project details</strong> section, which each repository fills "
             "in when it copies the rule.")}

  <div class="layout">
    {filter_panel("rules")}
    <div class="groups">{group("rules-always", "Always loaded",
        "Rules without <code>paths</code> front matter. Claude Code loads them in every session.",
        always, "rule")}{group("rules-scoped", "Loaded for matching files",
        "Rules with <code>paths</code> front matter. Claude Code loads one only when it works on a "
        "file that matches one of its patterns; each repository edits the list to fit.",
        scoped, "rule")}
      {empty_note("rules")}
    </div>

    <aside class="adopt side-panel panel panel--brackets" aria-labelledby="adopt-title">
        <h2 class="side-panel__title" id="adopt-title">Adopt a rule</h2>
        <ol class="steps">
          <li>Copy the rule into the repository’s <code>.claude/rules/</code> folder.</li>
          <li>Replace each <code>[FILL IN: …]</code> under <strong>Project details</strong>.</li>
          <li>Adopt the rules it relies on, which its description names.</li>
          <li>Start a new Claude Code session, which loads the rule.</li>
        </ol>
        {readme_link("adopt-a-rule-in-a-repository")}
    </aside>
  </div>
</div>"""
    return Page(
        slug="rules",
        title="Rules",
        description=f"Doctrina's {len(rules)} portable rules for Claude Code: writing, commits, "
        "testing, and standards for each language and platform, ready to copy into a repository.",
        body=body,
    )


def skills_page(skills: list[Skill], rule_names: set[str]) -> Page:
    cards = []
    for skill in skills:
        signature = (
            f'<p class="signature"><span class="signature__prompt" aria-hidden="true">&gt;</span>'
            f"<code>{esc(skill.command)}</code></p>"
        )
        cards.append(
            item_card(
                anchor=skill.name,
                file_label=f"{esc(skill.name)}/",
                title=skill.title,
                description_html=inline(skill.description, "../rules/", rule_names),
                search=f"{skill.name} {skill.title} {plain(skill.description)}",
                adopted=skill.adopted,
                extra=signature,
                source=f"{REPO_URL}/blob/main/skills/{skill.name}/SKILL.md",
                source_label="Read the skill",
            )
        )
    if all(s.manual for s in skills):
        starts = (
            "Every skill here starts only when you type its command; Claude never starts one on "
            "its own."
        )
    else:
        starts = "Claude can start a skill on its own when a task fits its description."
    body = f"""<div class="container">
  {breadcrumbs("Skills")}
  {page_head("Portable library", "Skills",
             "A skill is a folder with a <code>SKILL.md</code> file that teaches Claude Code a "
             "whole task, started with a slash command. A skill has no values of its own: it uses "
             "the <strong>Project details</strong> of the rules it relies on.")}

  <div class="layout">
    {filter_panel("skills")}
    <div class="groups">{group("skills-all", "Slash commands", starts, cards, "skill")}
      {empty_note("skills")}
    </div>

    <aside class="adopt side-panel panel panel--brackets" aria-labelledby="adopt-title">
        <h2 class="side-panel__title" id="adopt-title">Adopt a skill</h2>
        <ol class="steps">
          <li>Adopt the <a href="../rules/">rules</a> the skill relies on, which its description
            names.</li>
          <li>Copy the skill’s folder into the repository’s <code>.claude/skills/</code>
            folder.</li>
          <li>Type the skill’s command, such as <code>/next-task</code>, in Claude Code.</li>
        </ol>
        {readme_link("adopt-a-skill-in-a-repository")}
    </aside>
  </div>
</div>"""
    return Page(
        slug="skills",
        title="Skills",
        description=f"Doctrina's {len(skills)} portable skills for Claude Code: slash commands "
        "that build courses, roadmaps, and language packs, and sweep code for bugs.",
        body=body,
    )


# ---------- Building ----------


def build_course(course: Course, base_path: str) -> None:
    """Build a course's Jupyter Book for its place on the site, and copy it into the output."""
    folder = ROOT / "courses" / course.code
    # Look next to this Python first, so a virtual environment's copy wins without activating it.
    search = os.pathsep.join([str(Path(sys.executable).parent), os.environ.get("PATH", "")])
    jupyter_book = shutil.which("jupyter-book", path=search)
    if not jupyter_book:
        fail("can't find jupyter-book; install requirements.txt, or pass --skip-courses")
    shutil.rmtree(folder / "_build/html", ignore_errors=True)
    env = {**os.environ, "BASE_URL": f"{base_path}{course.code}"}
    print(f"Building {course.label} at {env['BASE_URL']}/ ...", flush=True)
    result = subprocess.run(
        [jupyter_book, "build", "--html"], cwd=folder, env=env, capture_output=True, text=True
    )
    if result.returncode != 0 or not (folder / "_build/html/index.html").exists():
        sys.stderr.write(result.stdout + result.stderr)
        fail(f"{course.label}'s Jupyter Book didn't build")
    shutil.copytree(folder / "_build/html", OUT / course.code)


def resolve(slug: str, path: str) -> list[str] | None:
    """Return the parts of a relative link's path from the site's root, or None if it leaves it."""
    resolved: list[str] = []
    for part in f"{slug}/{path}".split("/"):
        if part == "..":
            if not resolved:
                return None
            resolved.pop()
        elif part not in ("", "."):
            resolved.append(part)
    return resolved


def check_links(pages: list[Page], skip: set[str]) -> list[str]:
    """Return every relative link in the three pages whose file or anchor doesn't exist."""
    problems = []
    for page in pages:
        text = (OUT / page.slug / "index.html").read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"]+)"', text):
            if re.match(r"[a-z]+:", href):
                continue
            path, _, anchor = href.partition("#")
            parts = resolve(page.slug, path.partition("?")[0])
            where = f"{page.slug or 'home'}: {href}"
            if parts is None:
                problems.append(f"{where} (outside the site)")
                continue
            if parts and parts[0] in skip:
                continue
            dest = OUT.joinpath(*parts)
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.exists():
                problems.append(f"{where} (no such file)")
            elif anchor and f'id="{anchor}"' not in dest.read_text(encoding="utf-8"):
                problems.append(f"{where} (no such id)")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--site-url", default=DEFAULT_SITE_URL,
        help=f"where the site is served, ending in / (default: {DEFAULT_SITE_URL})",
    )
    parser.add_argument("--skip-courses", action="store_true",
                        help="build only the home, skills, and rules pages")
    args = parser.parse_args()
    site_url = args.site_url if args.site_url.endswith("/") else args.site_url + "/"
    base_path = urlsplit(site_url).path  # "/Doctrina/" on GitHub Pages, "/" locally

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    rules, skills, courses = read_rules(readme), read_skills(readme), read_courses()

    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(SITE / "assets", OUT / "assets")
    assets = {
        key: hashlib.sha256((SITE / "assets" / path).read_bytes()).hexdigest()[:10]
        for key, path in {"css": "css/style.css", "js": "js/site.js"}.items()
    }

    pages = [home_page(rules, skills, courses), skills_page(skills, {r.name for r in rules}),
             rules_page(rules)]
    for page in pages:
        dest = OUT / page.slug / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(layout(page, site_url, courses, assets), encoding="utf-8")

    if not args.skip_courses:
        for course in courses:
            build_course(course, base_path)

    skip = {c.code for c in courses} if args.skip_courses else set()
    problems = check_links(pages, skip)
    if problems:
        fail("broken links:\n  " + "\n  ".join(problems))
    built = "no courses" if args.skip_courses else plural(len(courses), "course")
    print(f"Built {len(pages)} pages, {plural(len(rules), 'rule')}, "
          f"{plural(len(skills), 'skill')}, and {built} "
          f"into {OUT.relative_to(ROOT)}/ for {site_url}")


if __name__ == "__main__":
    main()
