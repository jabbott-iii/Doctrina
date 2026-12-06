#!/usr/bin/env python3
"""Draw the website's link-preview images and the README's banner into site/assets/img/ with
headless Chrome.

Social sites and chat apps show a page's preview image (its og:image) when someone shares a link
to it. Doctrina's own pages use share-doctrina.png, and each course's pages use share-<code>.png,
such as share-lua101.png. banner.png tops README.md, and names the same skills, rules, and courses
as share-doctrina.png. It also draws favicon.ico from favicon.svg, for the course books, whose
pages link to favicon.ico, and icon.png, the Doctrina plugin's icon. Run this after adding a
course, changing a course's title, or changing favicon.svg, then commit the images:

    python site/share.py

It needs PyYAML and Google Chrome or Chromium. Set CHROME to Chrome's path if it isn't on PATH.
"""

from __future__ import annotations

import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import build

WIDTH, HEIGHT = 1200, 630
# The README's banner, drawn at twice this size so it stays sharp on high-density screens.
BANNER_SIZE, BANNER_SCALE = (1280, 400), 2
ACCENTS = {"amber": "#f2c200", "teal": "#5ccbcb", "green": "#3ddc97", "rust": "#f09a4a",
           "violet": "#a58cff"}


def find_chrome() -> str:
    names = [os.environ.get("CHROME", ""), "google-chrome", "google-chrome-stable", "chromium",
             "chromium-browser"]
    for name in names:
        path = name and shutil.which(name)
        if path:
            return path
    build.fail("share.py can't find Chrome; set CHROME to its path")


def fill(template: str, tags: list[tuple[str, str]], **values: str) -> str:
    """Fill one of the image templates in site/templates/, with the stylesheet, backdrop, mark,
    and hexagon-bulleted tags that every image shares."""
    return build.render(
        (build.SITE / "templates" / template).read_text(encoding="utf-8"),
        css=(build.SITE / "assets/css/style.css").as_uri(),
        backdrop=(build.SITE / "templates/backdrop.html").read_text(encoding="utf-8").rstrip(),
        mark=build.icon("mark", "hex-avatar__mark"),
        tags="".join(
            f'<li style="--tag: {ACCENTS[accent]}">{build.esc(text)}</li>' for text, accent in tags
        ),
        **values,
    )


def card(kicker: str, title: str, sub: str, tags: list[tuple[str, str]]) -> str:
    return fill("share.html", tags, kicker=build.esc(kicker), title=build.esc(title),
                sub=f'<p class="card__sub">{build.esc(sub)}</p>' if sub else "")


def banner(kicker: str, title: str, sub: str, tags: list[tuple[str, str]]) -> str:
    return fill("banner.html", tags, kicker=build.esc(kicker), title=build.esc(title),
                sub=build.esc(sub))


def photograph(chrome: str, page: str, dest: Path, scratch: Path,
               size: tuple[int, int] = (WIDTH, HEIGHT), scale: int = 1) -> None:
    """Screenshot an HTML page at the given size in CSS pixels, scale times as many image pixels
    across and down, with a transparent background where the page has none. A separate profile
    keeps Chrome from touching the profile of a Chrome that's open."""
    source = scratch / f"{dest.stem}.html"
    source.write_text(page, encoding="utf-8")
    result = subprocess.run(
        [
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--user-data-dir={scratch / 'profile'}", f"--force-device-scale-factor={scale}",
            "--force-prefers-reduced-motion", f"--window-size={size[0]},{size[1]}",
            "--default-background-color=00000000", "--virtual-time-budget=5000",
            "--allow-file-access-from-files", f"--screenshot={dest}", source.as_uri(),
        ],
        capture_output=True, text=True,
    )
    if result.returncode != 0 or not dest.exists():
        sys.stderr.write(result.stdout + result.stderr)
        build.fail(f"Chrome didn't draw {dest.name}")


def draw_mark(chrome: str, dest: Path, scratch: Path, size: int) -> None:
    """Draw favicon.svg as a square PNG, size pixels across."""
    svg = (build.SITE / "assets/img/favicon.svg").as_uri()
    page = ("<!doctype html><style>html, body { margin: 0; background: transparent; } "
            f"img {{ display: block; width: {size}px; height: {size}px; }}</style>"
            f'<img src="{svg}" alt="">')
    photograph(chrome, page, dest, scratch, size=(size, size))


def draw_icon(chrome: str, scratch: Path) -> None:
    """Draw icon.png, the Doctrina plugin's icon in Claude's plugin directory, which
    plugin/bundle.py copies into the plugin."""
    dest = build.SITE / "assets/img/icon.png"
    draw_mark(chrome, dest, scratch, 512)
    print(f"Drew {dest.relative_to(build.ROOT)}")


def draw_favicon(chrome: str, scratch: Path) -> None:
    """Draw favicon.ico: favicon.svg as a 256-pixel PNG inside an .ico file's header."""
    png = scratch / "favicon.png"
    draw_mark(chrome, png, scratch, 256)
    data = png.read_bytes()
    # An .ico file starts with a header (reserved, type 1 for an icon, one image), then one
    # entry per image: width and height (0 means 256), colors, reserved, planes, bits per pixel,
    # the image's size in bytes, and where it starts. A PNG image follows as it is.
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(data), 6 + 16)
    dest = build.SITE / "assets/img/favicon.ico"
    dest.write_bytes(header + entry + data)
    print(f"Drew {dest.relative_to(build.ROOT)}")


def main() -> None:
    chrome = find_chrome()
    courses = build.read_courses()
    images = build.SITE / "assets/img"
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        tags = [("Skills", "amber"), ("Rules", "teal")] + [
            (c.label, build.COURSE_ACCENTS[i % len(build.COURSE_ACCENTS)])
            for i, c in enumerate(courses)
        ]
        kicker, title, sub = ("jabbott.dev // Library", "Doctrina",
                              "Rules, skills, and courses for LLM coding agents")
        cards = {"doctrina": card(kicker, title, sub, tags)}
        for i, course in enumerate(courses):
            accent = build.COURSE_ACCENTS[i % len(build.COURSE_ACCENTS)]
            cards[course.code] = card("Doctrina // Free course", course.label, course.name,
                                      [("Free", accent), ("Self-paced", accent),
                                       ("Hands-on labs", accent)])
        for name, page in cards.items():
            dest = images / f"share-{name}.png"
            photograph(chrome, page, dest, scratch)
            print(f"Drew {dest.relative_to(build.ROOT)}")
        dest = images / "banner.png"
        photograph(chrome, banner(kicker, title, sub, tags), dest, scratch, size=BANNER_SIZE,
                   scale=BANNER_SCALE)
        print(f"Drew {dest.relative_to(build.ROOT)}")
        draw_favicon(chrome, scratch)
        draw_icon(chrome, scratch)


if __name__ == "__main__":
    main()
