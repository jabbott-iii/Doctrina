#!/usr/bin/env python3
"""Build Doctrina's website into site/_build/.

The site has a home page, a page that describes each skill, a page that describes each rule, and
each course's Jupyter Book. The skills and rules pages are generated from the "Skills" and "Rules"
lists in README.md and from each file's front matter, so README.md stays the one place where a
rule or skill is described. The build stops if a rule or skill is missing from README.md, or if a
course page shows an answer that should stay collapsed.

For search engines and answer engines (AI assistants that search the web and cite what they find),
every page gets a canonical URL, link-preview tags, and structured data (JSON-LD, which describes
the page, its courses, rules, and skills in schema.org's vocabulary). The build also writes
sitemap.xml, which lists every page with the date its source last changed in Git; llms.txt, a
Markdown summary of the site for language models; and a copy of every rule and skill, so the
Markdown is served next to the pages that describe it.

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
import json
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
SITE_DESCRIPTION = (
    "Portable rules and skills for LLM coding agents, and free, self-paced courses built with "
    "them."
)
SKILLS_DESCRIPTION = (
    "Doctrina's {count} portable skills for LLM coding agents: slash commands that build courses, "
    "roadmaps, and language packs, and sweep code for bugs."
)
RULES_DESCRIPTION = (
    "Doctrina's {count} portable rules for LLM coding agents: writing, commits, testing, and "
    "standards for each language and platform, ready to copy."
)

# Doctrina is a project site of jabbott.dev, so its pages name the same author, X account, and
# site name as jabbott.dev's, and its structured data points to the Person and WebSite that
# jabbott.dev's pages define, by their @id.
AUTHOR = "Joseph Abbott III"
X_HANDLE = "@jabbottiii"
PERSON = {
    "@type": "Person",
    "@id": "https://jabbott.dev/#person",
    "name": AUTHOR,
    "url": "https://jabbott.dev/",
    "sameAs": ["https://github.com/jabbott-iii"],
}
PERSON_REF = {"@id": PERSON["@id"]}
PARENT_SITE_REF = {"@id": "https://jabbott.dev/#website"}
MIT_LICENSE = "https://opensource.org/licenses/MIT"
CC_BY_LICENSE = "https://creativecommons.org/licenses/by/4.0/"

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
    title: str  # such as "LUA101: Lua 5.4 Full Course"
    label: str  # such as "LUA101"
    name: str  # such as "Lua 5.4 Full Course"
    description: str
    modules: int
    labs: int
    objectives: list[str]  # the course-level learning objectives in its README.md, as text
    prerequisites: str  # the first paragraph under "## Prerequisites" in its README.md, as text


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
        readme = (config.parent / "README.md").read_text(encoding="utf-8")
        # Course-level objectives are bullets such as "- **LO-1:** Write, run, and ...", which may
        # wrap onto more lines; module-level ones, such as "LO-1.1", don't match.
        objectives = re.findall(r"^- \*\*LO-\d+:\*\* (.+?)(?=\n- |\n\n|\Z)", readme, re.M | re.S)
        prerequisites = re.search(r"^## Prerequisites\n+(.+?)(?:\n\n|\Z)", readme, re.M | re.S)
        courses.append(
            Course(
                code=config.parent.name,
                title=project["title"],
                label=label,
                name=name,
                description=project.get("description", ""),
                modules=len(modules),
                labs=labs,
                objectives=[plain(o) for o in objectives],
                prerequisites=plain(prerequisites.group(1)) if prerequisites else "",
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
    """Return Markdown as one line of text, without code spans, bold, or links."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", markdown)
    return " ".join(re.sub(r"[`*]", "", text).split())


def plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


ICONS = {
    # The Doctrina mark: jabbott.dev's hexagon, with an open book in place of the "A".
    "mark": '<svg class="{cls}" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    '<path d="M32 4 56 18v28L32 60 8 46V18Z" fill="none" stroke="currentColor" stroke-width="2.5"/>'
    '<path d="M32 12 50 22.5v19L32 52 14 41.5v-19Z" fill="currentColor" opacity=".08"/>'
    '<path d="M18 21.5c4.8-1.1 9.3-.5 12.8 1.9v17.4c-3.5-2.2-8-2.8-12.8-1.9Z'
    'M46 21.5c-4.8-1.1-9.3-.5-12.8 1.9v17.4c3.5-2.2 8-2.8 12.8-1.9Z" fill="#eef2f3" '
    'class="mark__glyph"/>'
    '<path d="M28.6 45h6.8L32 51Z" fill="#f2c200" class="mark__tip"/></svg>',
    "home": '<path d="M3 11.5 12 4l9 7.5M5.5 9.5V20h13V9.5M10 20v-5.5h4V20"/>',
    "skills": '<path d="M3 5h18v14H3z"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15H17"/>',
    "rules": '<path d="M6 3h8.5L19 7.5V21H6z"/><path d="M14 3v5h5M9 12h7M9 15.5h7M9 19h4"/>',
    "course": '<path d="M12 6.5C9.8 5 6.8 4.5 3 5v13c3.8-.5 6.8 0 9 1.5 2.2-1.5 5.2-2 9-1.5V5'
    'c-3.8-.5-6.8 0-9 1.5ZM12 6.5v13"/>',
    "arrow": '<path d="M3 12h16M13 6l6 6-6 6"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5'
    'M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
    "moon": '<path stroke-linejoin="round" d="M20.5 13.5A8.5 8.5 0 1 1 10.5 3.5a7.5 7.5 0 0 0 '
    '10 10Z"/>',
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
    head_title: str  # the <title>, which search results and link previews show
    description: str
    body: str
    entity: dict  # the page's own node in its structured data

    @property
    def root(self) -> str:
        """The relative path from this page back to the site's root."""
        return "../" if self.slug else "./"


# ---------- Search engines and answer engines ----------


def share_image(site_url: str, code: str = "doctrina") -> str:
    """Return the URL of a link-preview image that site/share.py drew, or Doctrina's own."""
    if not (SITE / f"assets/img/share-{code}.png").exists():
        code = "doctrina"
    return f"{site_url}assets/img/share-{code}.png"


def share_tags(url: str, image: str, image_alt: str, title: str = "",
               description: str = "") -> str:
    """Return the canonical URL, author, crawler, and link-preview tags for a page's <head>.

    Without a title and description, it leaves out the tags that repeat them, for pages whose
    generator already writes og:title and og:description.
    """
    tags = [
        f'<link rel="canonical" href="{esc(url)}">',
        f'<meta name="author" content="{AUTHOR}">',
        '<link rel="author" href="https://jabbott.dev/resume/">',
        '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, '
        'max-video-preview:-1">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{AUTHOR}">',
        '<meta property="og:locale" content="en_US">',
        f'<meta property="og:url" content="{esc(url)}">',
        f'<meta property="og:image" content="{esc(image)}">',
        '<meta property="og:image:type" content="image/png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{esc(image_alt)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:site" content="{X_HANDLE}">',
        f'<meta name="twitter:creator" content="{X_HANDLE}">',
        f'<meta name="twitter:image" content="{esc(image)}">',
        f'<meta name="twitter:image:alt" content="{esc(image_alt)}">',
    ]
    if title:
        tags += [
            f'<meta property="og:title" content="{esc(title)}">',
            f'<meta property="og:description" content="{esc(description)}">',
            f'<meta name="twitter:title" content="{esc(title)}">',
            f'<meta name="twitter:description" content="{esc(description)}">',
        ]
    return "\n  ".join(tags)


def json_ld(site_url: str, *entities: dict) -> str:
    """Return a <script> that holds the site, its author, and the given entities as one graph."""
    site = {
        "@type": "WebSite",
        "@id": f"{site_url}#website",
        "url": site_url,
        "name": "Doctrina",
        "description": SITE_DESCRIPTION,
        "inLanguage": "en-US",
        "isPartOf": PARENT_SITE_REF,
        "isBasedOn": REPO_URL,
        "license": MIT_LICENSE,
        "author": PERSON_REF,
        "publisher": PERSON_REF,
    }
    graph = {"@context": "https://schema.org", "@graph": [site, PERSON, *entities]}
    # "</" would end the <script> element early, so escape its slash, which JSON allows.
    text = json.dumps(graph, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def web_page(kind: str, url: str, name: str, description: str, site_url: str,
             trail: list[tuple[str, str]] | None = None, **extra: object) -> dict:
    """Return a schema.org page node, with a breadcrumb trail of (name, URL) pairs if given."""
    node: dict = {
        "@type": kind,
        "@id": f"{url}#webpage",
        "url": url,
        "name": name,
        "description": description,
        "inLanguage": "en-US",
        "isPartOf": {"@id": f"{site_url}#website"},
        "author": PERSON_REF,
    }
    if trail:
        node["breadcrumb"] = {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": crumb, "item": href}
                for i, (crumb, href) in enumerate(trail, 1)
            ],
        }
    node.update(extra)
    return node


def item_list(items: list[dict]) -> dict:
    return {
        "@type": "ItemList",
        "numberOfItems": len(items),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "item": item} for i, item in enumerate(items, 1)
        ],
    }


def source_file(name: str, description: str, url: str, markdown_url: str) -> dict:
    """Return the schema.org node for a rule or skill: a Markdown file an LLM coding agent reads."""
    return {
        "@type": "SoftwareSourceCode",
        "name": name,
        "description": description,
        "url": url,
        "codeRepository": REPO_URL,
        "programmingLanguage": "Markdown",
        "runtimePlatform": "LLM coding agents",
        "license": MIT_LICENSE,
        "author": PERSON_REF,
        "encoding": {
            "@type": "MediaObject",
            "contentUrl": markdown_url,
            "encodingFormat": "text/markdown",
        },
    }


def course_entity(course: Course, site_url: str,
                  modules: list[tuple[str, str]] | None = None) -> dict:
    """Return a course's schema.org node: a short one, or the full one for its home page.

    The full node needs the course's modules, as (title, URL) pairs.
    """
    url = f"{site_url}{course.code}/"
    node: dict = {
        "@type": "Course",
        "@id": f"{url}#course",
        "name": course.title,
        "courseCode": course.label,
        "url": url,
        "description": course.description,
        "provider": PERSON_REF,
        "isAccessibleForFree": True,
    }
    if modules is None:
        return node
    node.update({
        "inLanguage": "en-US",
        "author": PERSON_REF,
        "license": CC_BY_LICENSE,
        "image": share_image(site_url, course.code),
        "isPartOf": {"@id": f"{site_url}#website"},
        "teaches": course.objectives,
        "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online"},
        "offers": {"@type": "Offer", "category": "Free", "price": 0, "priceCurrency": "USD"},
        "syllabusSections": [
            {"@type": "Syllabus", "name": title, "url": href} for title, href in modules
        ],
    })
    if course.prerequisites:
        node["coursePrerequisites"] = course.prerequisites
    return node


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
    url = site_url + (page.slug + "/" if page.slug else "")
    image_alt = "Doctrina: rules, skills, and courses for LLM coding agents"
    return render(
        template,
        title=esc(page.head_title),
        description=esc(page.description),
        share=share_tags(url, share_image(site_url), image_alt, page.head_title,
                         page.description),
        json_ld=json_ld(site_url, page.entity),
        root=page.root,
        css=assets["css"],
        js=assets["js"],
        page=page.slug or "home",
        backdrop=(SITE / "templates/backdrop.html").read_text(encoding="utf-8").rstrip(),
        mark=icon("mark", "brand__mark"),
        nav=nav,
        theme_icons=icon("sun", "theme-toggle__sun") + icon("moon", "theme-toggle__moon"),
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


def home_page(rules: list[Rule], skills: list[Skill], courses: list[Course],
              site_url: str) -> Page:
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
               "Slash commands that carry out a whole task in an LLM coding agent, from building a "
               "course or a roadmap to sweeping code for bugs and security vulnerabilities.",
               plural(len(skills), "skill")),
        portal(2, "Library", "teal", "rules/", "rules", "Rules", "",
               "Standards that an LLM follows while it works: writing, commits, testing, and "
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
      <p class="welcome__text">A library of portable rules and skills for large language model (LLM)
        coding agents. Any repository can copy one and fill in the values that are specific to it.
        Doctrina is also where free, self-paced courses are written and built.</p>
    </div>
  </section>

  <nav aria-label="Library and courses">
    <ul class="portals">{"".join(tiles)}
    </ul>
  </nav>
</div>"""
    head_title = "Doctrina: LLM Rules, Skills, and Free Courses"
    libraries = [
        web_page("CollectionPage", f"{site_url}skills/", "Skills",
                 SKILLS_DESCRIPTION.format(count=len(skills)), site_url),
        web_page("CollectionPage", f"{site_url}rules/", "Rules",
                 RULES_DESCRIPTION.format(count=len(rules)), site_url),
    ]
    return Page(
        slug="",
        title="Doctrina",
        head_title=head_title,
        description=SITE_DESCRIPTION,
        body=body,
        entity=web_page(
            "CollectionPage", site_url, head_title, SITE_DESCRIPTION, site_url,
            primaryImageOfPage=share_image(site_url),
            mainEntity=item_list(libraries + [course_entity(c, site_url) for c in courses]),
        ),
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


def signature(command: str) -> str:
    """A command, shown as if typed at a prompt. Each word wraps as a unit, so a line breaks at a
    space rather than after the hyphen in a name such as jabbott-iii, which reads as hyphenation.
    A word too long for a line of its own breaks after a slash inside it, if one fits."""
    words = " ".join(
        f'<span class="signature__word">{re.sub(r"(?<=.)/", "/<wbr>", esc(w))}</span>'
        for w in command.split()
    )
    return (
        f'<p class="signature"><span class="signature__prompt" aria-hidden="true">&gt;</span>'
        f"<code>{words}</code></p>"
    )


def readme_link(anchor: str) -> str:
    return (
        f'<a class="link-arrow link-arrow--sm" href="{REPO_URL}#{anchor}" rel="noopener" '
        f'target="_blank">Commands in the README{icon("arrow")}'
        '<span class="sr-only"> (opens in a new tab)</span></a>'
    )


def rules_page(rules: list[Rule], site_url: str) -> Page:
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
             "A rule is a Markdown file of standards that an LLM coding agent follows while it "
             "works in a repository, which keeps it in <code>.claude/rules/</code>. The values "
             "that differ between repositories go "
             "in the rule’s <strong>Project details</strong> section, which each repository fills "
             "in when it copies the rule.")}

  <div class="layout">
    {filter_panel("rules")}
    <div class="groups">{group("rules-always", "Always loaded",
        "Rules without <code>paths</code> front matter, which apply in every session.",
        always, "rule")}{group("rules-scoped", "Loaded for matching files",
        "Rules with <code>paths</code> front matter. One applies only when the LLM works on a file "
        "that matches one of its patterns; each repository edits the list to fit.",
        scoped, "rule")}
      {empty_note("rules")}
    </div>

    <aside class="adopt side-panel panel panel--brackets" aria-labelledby="adopt-title">
        <h2 class="side-panel__title" id="adopt-title">Adopt a rule</h2>
        <ol class="steps">
          <li>Copy the rule into the repository’s <code>.claude/rules/</code> folder.</li>
          <li>Replace each <code>[FILL IN: …]</code> under <strong>Project details</strong>.</li>
          <li>Adopt the rules it relies on, which its description names.</li>
          <li>Start a new session. If the agent doesn’t read <code>.claude/rules/</code> on its own,
            name the rule in the repository’s instructions, such as <code>AGENTS.md</code>.</li>
        </ol>
        {readme_link("adopt-a-rule-in-a-repository")}
    </aside>
  </div>
</div>"""
    url = f"{site_url}rules/"
    head_title = f"LLM Rules: {len(rules)} Portable Rule Files · Doctrina"
    description = RULES_DESCRIPTION.format(count=len(rules))
    return Page(
        slug="rules",
        title="Rules",
        head_title=head_title,
        description=description,
        body=body,
        entity=web_page(
            "CollectionPage", url, head_title, description, site_url,
            trail=[("Doctrina", site_url), ("Rules", url)],
            mainEntity=item_list([
                source_file(r.title, plain(r.description), f"{url}#{r.name}",
                            f"{url}{r.name}.md")
                for r in rules
            ]),
        ),
    )


def skills_page(skills: list[Skill], rule_names: set[str], site_url: str) -> Page:
    cards = []
    for skill in skills:
        cards.append(
            item_card(
                anchor=skill.name,
                file_label=f"{esc(skill.name)}/",
                title=skill.title,
                description_html=inline(skill.description, "../rules/", rule_names),
                search=f"{skill.name} {skill.title} {plain(skill.description)}",
                adopted=skill.adopted,
                extra=signature(skill.command),
                source=f"{REPO_URL}/blob/main/skills/{skill.name}/SKILL.md",
                source_label="Read the skill",
            )
        )
    if all(s.manual for s in skills):
        starts = (
            "Every skill here starts only when you type its command; the LLM never starts one on "
            "its own."
        )
    else:
        starts = "The LLM can start a skill on its own when a task fits its description."
    body = f"""<div class="container">
  {breadcrumbs("Skills")}
  {page_head("Portable library", "Skills",
             "A skill is a folder with a <code>SKILL.md</code> file that teaches an LLM coding "
             "agent a whole task, started with a slash command. A skill has no values of its "
             "own: it uses the <strong>Project details</strong> of the rules it relies on.")}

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
          <li>Copy the skill’s folder into the folder the agent reads skills from, such as
            <code>.claude/skills/</code> or <code>.agents/skills/</code>, or install it with
            <a href="https://skills.sh/">skills.sh</a>’s <code>npx skills add</code>.</li>
          <li>Type the skill’s command, such as <code>/next-task</code>, in the agent.</li>
        </ol>
        <p class="side-panel__note">Or, in Claude Code, install every skill at once as the
          Doctrina plugin. After step 1, type:</p>
        {signature("/plugin marketplace add jabbott-iii/Doctrina@plugin")}
        {signature("/plugin install doctrina@doctrina")}
        <p class="side-panel__note">The plugin’s commands start with <code>doctrina:</code>,
          such as <code>/doctrina:next-task</code>.</p>
        {readme_link("adopt-a-skill-in-a-repository")}
    </aside>
  </div>
</div>"""
    url = f"{site_url}skills/"
    head_title = f"LLM Skills: {len(skills)} Portable Slash Commands · Doctrina"
    description = SKILLS_DESCRIPTION.format(count=len(skills))
    return Page(
        slug="skills",
        title="Skills",
        head_title=head_title,
        description=description,
        body=body,
        entity=web_page(
            "CollectionPage", url, head_title, description, site_url,
            trail=[("Doctrina", site_url), ("Skills", url)],
            mainEntity=item_list([
                source_file(s.title, f"{s.command}: {plain(s.description)}", f"{url}#{s.name}",
                            f"{url}{s.name}/SKILL.md")
                for s in skills
            ]),
        ),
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


@dataclass
class BookPage:
    url: str
    title: str
    description: str
    lastmod: str | None  # when the page's source file last changed in Git
    listed: bool  # llms.txt lists it: a top-level page, a module's reading, or an assignment


# Parts of a page's MyST syntax tree that hold no prose to summarize the page with.
NOT_PROSE = {
    "admonition", "aside", "code", "container", "details", "footnoteDefinition", "heading",
    "list", "math", "mystComment", "mystDirective", "output", "outputs", "table",
}


def node_text(node: dict) -> str:
    if node.get("type") in ("text", "inlineCode", "inlineMath"):
        return node.get("value", "")
    if node.get("type") == "break":
        return " "
    return "".join(node_text(child) for child in node.get("children", []))


def first_paragraph(node: dict) -> str:
    """Return the first paragraph of prose in a page's MyST syntax tree.

    It skips short paragraphs, the block at the top of a module's pages that lists its
    objectives, prerequisites, and time, and nbgrader's instructions for the answer cells, none
    of which says what the page teaches.
    """
    if node.get("type") == "paragraph":
        return " ".join(node_text(node).split())
    if node.get("type") in NOT_PROSE:
        return ""
    for child in node.get("children", []):
        text = first_paragraph(child)
        if len(text) >= 50 and not text.startswith("Objectives:") and "YOUR CODE HERE" not in text:
            return text
    return ""


def empty_blocks(node: dict) -> int:
    """Count the <details> blocks in a page's MyST syntax tree that hold only their summary.

    MyST empties a block inside a list item, and puts its content after it, where it can't be
    collapsed.
    """
    children = node.get("children", [])
    empty = node.get("type") == "details" and all(c.get("type") == "summary" for c in children)
    return empty + sum(empty_blocks(child) for child in children)


def clip(text: str, limit: int = 160) -> str:
    """Shorten text to whole sentences within the limit, or else to whole words and "…"."""
    if len(text) <= limit:
        return text
    kept = ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if len(kept) + len(sentence) + 1 > limit:
            break
        kept = f"{kept} {sentence}".strip()
    if len(kept) >= 100:
        return kept
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def finish_book(course: Course, site_url: str, dates: dict[str, str]) -> list[BookPage]:
    """Add search and link-preview tags and structured data to each page of a built course.

    MyST already writes each page's title, description, og:title, and og:description. The new tags
    go at the end of <head>, where React, which takes over the page in the browser, leaves alone
    the tags it didn't write. Changing a tag that MyST wrote would make React add its own copy.

    The build stops here if a page has an empty <details> block.
    """
    out = OUT / course.code
    course_url = f"{site_url}{course.code}/"
    refs = json.loads((out / "myst.xref.json").read_text(encoding="utf-8"))["references"]
    # Each page's slug, such as "modules.first-steps.lab01", and its path on the site.
    paths = {
        ref["data"].strip("/").removesuffix(".json"): ref["url"].strip("/")
        for ref in refs if ref["kind"] == "page"
    }
    config = ROOT / "courses" / course.code / "_build/site/config.json"
    tree = json.loads(config.read_text(encoding="utf-8"))["projects"][0]["pages"]

    # The tree lists every page after the home page, in order. An entry without a slug is a
    # group's heading, such as "Module 1: First steps", and the level-2 pages after it are its
    # pages. A module's first page is its reading.
    entries, modules, group, first = [("index", True)], [], "", False
    for entry in tree:
        slug = entry.get("slug")
        if not slug:
            group, first = entry.get("title", ""), True
            continue
        if entry.get("level", 1) == 1:
            group = ""
        reading = group.startswith("Module ") and first
        if reading:
            modules.append((group, f"{course_url}{paths[slug]}/"))
        entries.append((slug, reading or not group.startswith("Module ")))
        first = False

    image = share_image(site_url, course.code)
    image_alt = f"{course.title}, a free, self-paced course from Doctrina"
    course_ref = {"@id": f"{course_url}#course"}
    pages, uncollapsed = [], []
    for slug, listed in entries:
        data = json.loads((out / f"{slug}.json").read_text(encoding="utf-8"))
        path = paths.get(slug, "")
        url = course_url + (f"{path}/" if path else "")
        title = data["frontmatter"].get("title") or course.title
        if slug == "index":
            description = course.description
            entities = [
                course_entity(course, site_url, modules),
                web_page("WebPage", url, title, description, site_url,
                         trail=[("Doctrina", site_url), (course.label, url)], about=course_ref),
            ]
        else:
            description = (data["frontmatter"].get("description")
                           or clip(first_paragraph(data["mdast"])) or course.description)
            entities = [
                course_entity(course, site_url),
                web_page("WebPage", url, title, description, site_url,
                         trail=[("Doctrina", site_url), (course.label, course_url), (title, url)],
                         isPartOf=[{"@id": f"{site_url}#website"}, course_ref]),
            ]
        file = out / path / "index.html"
        head = f"  {share_tags(url, image, image_alt)}\n  {json_ld(site_url, *entities)}\n"
        text = file.read_text(encoding="utf-8").replace("</head>", head + "</head>", 1)
        file.write_text(text, encoding="utf-8")
        source = f"courses/{course.code}{data.get('location', '')}"
        pages.append(BookPage(url, title, description, dates.get(source), listed))
        if empty := empty_blocks(data["mdast"]):
            uncollapsed.append(f"{source} ({plural(empty, 'block')})")
    if uncollapsed:
        fail("these pages show what their <details> blocks should hide; start each block at the "
             "left margin, not inside a list item:\n  " + "\n  ".join(uncollapsed))

    # MyST's own sitemap.xml and robots.txt name a placeholder host, http://pre.render, and
    # crawlers read robots.txt only at a domain's root, so the site's sitemap.xml replaces them.
    for name in ("robots.txt", "sitemap.xml", "sitemap_style.xsl"):
        (out / name).unlink(missing_ok=True)
    # The pages link to favicon.ico whatever MyST's favicon option names, so replace MyST's icon.
    if (SITE / "assets/img/favicon.ico").exists():
        shutil.copyfile(SITE / "assets/img/favicon.ico", out / "favicon.ico")
    return pages


def commit_dates() -> dict[str, str]:
    """Return {path: the date of the newest commit that changed it}, or {} without full history.

    A shallow clone would give every file the date of its one commit, so the Website workflow
    fetches the whole history.
    """
    try:
        shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout.strip()
        log = subprocess.run(["git", "log", "--format=%x00%cI", "--name-only"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}
    if shallow != "false":
        return {}
    dates: dict[str, str] = {}
    for commit in log.split("\0")[1:]:
        date, *files = commit.strip().splitlines()
        for file in files:
            if file:
                dates.setdefault(file, date)
    return dates


def last_changed(dates: dict[str, str], *paths: str) -> str | None:
    """Return the newest commit date of any file at or under the given paths."""
    found = [date for file, date in dates.items()
             if any(file == path or file.startswith(path + "/") for path in paths)]
    return max(found, key=datetime.datetime.fromisoformat, default=None)


def sitemap_xml(entries: list[tuple[str, str | None]]) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in entries:
        date = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        lines.append(f"  <url><loc>{esc(url)}</loc>{date}</url>")
    return "\n".join(lines + ["</urlset>", ""])


def llms_txt(rules: list[Rule], skills: list[Skill], courses: list[Course],
             books: dict[str, list[BookPage]], site_url: str) -> str:
    """Return llms.txt: a Markdown summary of the site, in the format llmstxt.org proposes."""
    lines = [
        "# Doctrina",
        "",
        f"> {SITE_DESCRIPTION} Any repository can copy a rule or skill and fill in the values "
        "that are specific to it.",
        "",
        f"Doctrina is written by {AUTHOR} ([jabbott.dev](https://jabbott.dev/)). Its source is "
        f"at {REPO_URL}. The rules, skills, and code are under the MIT License, and the courses' "
        "text and figures are under the Creative Commons Attribution 4.0 International license "
        "(CC BY 4.0).",
        "",
        "- A rule is a Markdown file of standards that a large language model (LLM) coding agent "
        "follows while it works in a repository, which keeps it in `.claude/rules/`. The values "
        "that differ between repositories go in its **Project details** section, as "
        "`[FILL IN: …]` placeholders that each repository fills in when it copies the rule.",
        "- A rule without `paths` front matter applies in every session. A rule with `paths` "
        "applies only when the LLM works on a file that matches one of its patterns.",
        "- A skill is a folder with a `SKILL.md` file that teaches an LLM coding agent a whole "
        "task, started with a slash command. A skill has no values of its own: it uses the "
        "**Project details** of the rules it relies on.",
        "- Each course is a free, self-paced Jupyter Book of readings, notebook labs, practice "
        "exercises, self-tests, and assignments.",
        "- Each link below to a rule or skill is its Markdown file, ready to copy.",
        "",
        "## Pages",
        "",
        f"- [Home]({site_url}): {SITE_DESCRIPTION}",
        f"- [Skills]({site_url}skills/): {SKILLS_DESCRIPTION.format(count=len(skills))}",
        f"- [Rules]({site_url}rules/): {RULES_DESCRIPTION.format(count=len(rules))}",
        "",
        "## Rules",
        "",
    ]
    for rule in rules:
        if rule.paths:
            scope = f"Loads for files that match {', '.join(f'`{p}`' for p in rule.paths)}."
        else:
            scope = "Loads in every session."
        lines.append(f"- [{rule.title}]({site_url}rules/{rule.name}.md): {rule.description} "
                     f"{scope}")
    lines += ["", "## Skills", ""]
    for skill in skills:
        lines.append(f"- [{skill.title}]({site_url}skills/{skill.name}/SKILL.md): Start it with "
                     f"`{skill.command}`. {skill.description}")
    for course in courses:
        lines += [
            "",
            f"## {course.title}",
            "",
            f"- [{course.title}]({site_url}{course.code}/): {course.description} It has "
            f"{plural(course.modules, 'module')} and {plural(course.labs, 'lab')}.",
        ]
        lines += [f"- [{p.title}]({p.url}): {p.description}"
                  for p in books.get(course.code, [])[1:] if p.listed]
    lines += [
        "",
        "## Optional",
        "",
        f"- [Sitemap]({site_url}sitemap.xml): every page on the site",
        f"- [Source on GitHub]({REPO_URL}): the rules, skills, courses, and this site's generator",
        "- [jabbott.dev](https://jabbott.dev/llms.txt): the author's site",
    ]
    return "\n".join(lines) + "\n"


def copy_markdown() -> None:
    """Serve each rule's and skill's Markdown next to the page that describes it."""
    for rule in (ROOT / "rules").glob("*.md"):
        shutil.copyfile(rule, OUT / "rules" / rule.name)
    for skill in (ROOT / "skills").glob("*/SKILL.md"):
        shutil.copytree(skill.parent, OUT / "skills" / skill.parent.name)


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

    pages = [
        home_page(rules, skills, courses, site_url),
        skills_page(skills, {r.name for r in rules}, site_url),
        rules_page(rules, site_url),
    ]
    for page in pages:
        dest = OUT / page.slug / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(layout(page, site_url, courses, assets), encoding="utf-8")
    copy_markdown()

    dates = commit_dates()
    books: dict[str, list[BookPage]] = {}
    if not args.skip_courses:
        for course in courses:
            build_course(course, base_path)
            books[course.code] = finish_book(course, site_url, dates)

    # A page's date is the newest change to anything it shows.
    sources = {
        "": ["README.md", "site", *(f"courses/{c.code}/myst.yml" for c in courses)],
        "skills": ["README.md", "site", "skills"],
        "rules": ["README.md", "site", "rules"],
    }
    entries = [(site_url + (p.slug + "/" if p.slug else ""), last_changed(dates, *sources[p.slug]))
               for p in pages]
    entries += [(b.url, b.lastmod) for book in books.values() for b in book]
    (OUT / "sitemap.xml").write_text(sitemap_xml(entries), encoding="utf-8")
    (OUT / "llms.txt").write_text(llms_txt(rules, skills, courses, books, site_url),
                                  encoding="utf-8")

    skip = {c.code for c in courses} if args.skip_courses else set()
    problems = check_links(pages, skip)
    if problems:
        fail("broken links:\n  " + "\n  ".join(problems))
    built = "no courses" if args.skip_courses else plural(len(courses), "course")
    print(f"Built {len(pages)} pages, {plural(len(rules), 'rule')}, "
          f"{plural(len(skills), 'skill')}, and {built}, with {len(entries)} URLs in sitemap.xml, "
          f"into {OUT.relative_to(ROOT)}/ for {site_url}")


if __name__ == "__main__":
    main()
