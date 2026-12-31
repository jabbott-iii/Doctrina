#!/usr/bin/env python3
"""Draw, look at, check, and export pixel art. Needs Python 3.9 or later, and nothing else.

Import it to draw. Each color has a one-character key, and "." is transparent:

    from pixel_art import Canvas, Palette, Sprite

    palette = Palette({"k": "#1a1c2c", "r": "#b13e53", "o": "#ef7d57", "y": "#ffcd75"})
    gem = Canvas(16, 16)
    gem.polygon([(5, 3), (10, 3), (13, 7), (8, 13), (7, 13), (2, 7)], "r")
    gem.polygon([(5, 3), (8, 3), (6, 7), (2, 7)], "o", on="r")  # only where "r" already is
    gem.grid(5, 4, ["yy",
                    "y."])
    gem.outline("k")

    sprite = Sprite("gem", palette)
    sprite.add("idle", [gem], ms=1000)
    sprite.save("export")  # gem.png, gem.json, gem.aseprite, and preview/gem-idle.gif

Run it to work on any PNG, whoever drew it:

    python3 pixel_art.py review gem.png -o review.png
    python3 pixel_art.py check gem.png --palette palette.hex --background 5a8f3d
    python3 pixel_art.py tile grass.png -o tiled.png
    python3 pixel_art.py palette palette.hex -o palette.png
    python3 pixel_art.py godot gem.json --texture res://items/gem.png
    python3 pixel_art.py api                 # what a drawing script can call
    python3 pixel_art.py <command> --help
"""
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Joseph Abbott III

from __future__ import annotations

import argparse
import graphlib
import hashlib
import inspect
import json
import math
import struct
import sys
import zlib
from pathlib import Path
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Sequence, Tuple, Union

CLEAR = "."
RGBA = Tuple[int, int, int, int]
Point = Tuple[int, int]
NOTHING: RGBA = (0, 0, 0, 0)


class PixelArtError(Exception):
    """A mistake in the art or in a file, explained for the person who can fix it."""


# --- Colors -------------------------------------------------------------------------------------


def parse_color(text: str) -> RGBA:
    """Read "#rrggbb" or "#rrggbbaa", with or without the "#"."""
    digits = text.strip().lstrip("#")
    if len(digits) not in (6, 8) or any(c not in "0123456789abcdefABCDEF" for c in digits):
        raise PixelArtError(f'"{text}" is not a color: write it as "#rrggbb" or "#rrggbbaa"')
    red, green, blue = (int(digits[i:i + 2], 16) for i in (0, 2, 4))
    return red, green, blue, int(digits[6:8], 16) if len(digits) == 8 else 255


def to_hex(color: RGBA) -> str:
    red, green, blue, alpha = color
    return f"#{red:02x}{green:02x}{blue:02x}" + (f"{alpha:02x}" if alpha < 255 else "")


def _linear(color: Sequence[int]) -> List[float]:
    """Undo sRGB's gamma, so amounts of light can be added and compared."""
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in (v / 255 for v in color[:3])]


def _encoded(light: Iterable[float]) -> RGBA:
    red, green, blue = (
        round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))
        for c in (min(1.0, max(0.0, v)) for v in light))
    return red, green, blue, 255


def luminance(color: RGBA) -> float:
    """Relative luminance, from 0 (black) to 1 (white), as WCAG defines it."""
    red, green, blue = _linear(color)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: RGBA, second: RGBA) -> float:
    """WCAG's contrast ratio, from 1 to 21."""
    dark, light = sorted((luminance(first), luminance(second)))
    return (light + 0.05) / (dark + 0.05)


def oklab(color: RGBA) -> Tuple[float, float, float]:
    """Lightness from 0 to 1, and two color axes, spaced the way people see differences."""
    red, green, blue = _linear(color)
    long, medium, short = (
        round(value, 12) ** (1 / 3) for value in (
            0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue,
            0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue,
            0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue))
    return (0.2104542553 * long + 0.7936177850 * medium - 0.0040720468 * short,
            1.9779984951 * long - 2.4285922050 * medium + 0.4505937099 * short,
            0.0259040371 * long + 0.7827717662 * medium - 0.8086757660 * short)


def gray(color: RGBA) -> RGBA:
    """The gray that is as light as the color."""
    return _encoded([luminance(color)] * 3)[:3] + (color[3],)


def red_green_blind(color: RGBA) -> RGBA:
    """The color as someone with full deuteranomaly sees it (Machado, Oliveira, Fernandes 2009)."""
    red, green, blue = _linear(color)
    return _encoded((0.367322 * red + 0.860646 * green - 0.227968 * blue,
                     0.280085 * red + 0.672501 * green + 0.047413 * blue,
                     -0.011820 * red + 0.042940 * green + 0.968881 * blue))[:3] + (color[3],)


class Palette:
    """A set of colors, each with a one-character key."""

    def __init__(self, colors: Dict[str, str]):
        self.colors: Dict[str, RGBA] = {}
        for key, value in colors.items():
            if len(key) != 1 or key == CLEAR or key.isspace():
                raise PixelArtError(f'"{key}" can\'t be a color key: use one character, not "."')
            self.colors[key] = parse_color(value)
        if len(self.colors) > 255:
            raise PixelArtError("a palette holds 255 colors at most, besides transparent")

    def __getitem__(self, key: str) -> RGBA:
        return self.colors[key]

    def save(self, path: Union[str, Path]) -> None:
        """Write a .hex file (one color a line) or a .gpl file, which most pixel editors open."""
        path = Path(path)
        if path.suffix == ".gpl":
            rows = [f"{r:3} {g:3} {b:3}\t{key}" for key, (r, g, b, _) in self.colors.items()]
            text = "\n".join(["GIMP Palette", f"Name: {path.stem}", "Columns: 8", "#", *rows])
        else:
            text = "\n".join(to_hex(color)[1:7] for color in self.colors.values())
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")


def load_palette(path: Union[str, Path]) -> List[RGBA]:
    """Read the colors of a .hex or .gpl file, or of a PNG."""
    path = Path(path)
    colors = list(read_png(path).colors()) if path.suffix == ".png" else []
    for line in [] if path.suffix == ".png" else _read(path).decode("utf-8-sig").splitlines():
        words = line.split()
        if path.suffix == ".gpl":
            if len(words) >= 3 and all(word.isdigit() for word in words[:3]):
                colors.append((int(words[0]), int(words[1]), int(words[2]), 255))
        elif words and not line.startswith(";"):
            colors.append(parse_color(words[0]))
    if not colors:
        raise PixelArtError(f"{path} holds no colors")
    return colors


# --- Images and PNG files -----------------------------------------------------------------------


class Image:
    """Rows of RGBA pixels."""

    def __init__(self, width: int, height: int, rows: Optional[List[List[RGBA]]] = None):
        self.width, self.height = width, height
        self.rows = rows if rows is not None else [[NOTHING] * width for _ in range(height)]

    def crop(self, x: int, y: int, width: int, height: int) -> "Image":
        return Image(width, height, [row[x:x + width] for row in self.rows[y:y + height]])

    def mapped(self, change: Callable[[RGBA], RGBA]) -> "Image":
        cache: Dict[RGBA, RGBA] = {}
        for row in self.rows:
            for color in row:
                if color not in cache:
                    cache[color] = change(color) if color[3] else NOTHING
        return Image(self.width, self.height, [[cache[c] for c in row] for row in self.rows])

    def mirrored(self) -> "Image":
        return Image(self.width, self.height, [row[::-1] for row in self.rows])

    def colors(self) -> Dict[RGBA, Point]:
        """Each visible color, with the first place it appears."""
        found: Dict[RGBA, Point] = {}
        for y, row in enumerate(self.rows):
            for x, color in enumerate(row):
                if color[3] and color not in found:
                    found[color] = (x, y)
        return found

    def png(self) -> bytes:
        """Encode as a PNG: indexed when 256 colors or fewer are used, and RGBA otherwise."""
        order: Dict[RGBA, int] = {}
        for row in self.rows:
            for color in row:
                order.setdefault(color if color[3] else NOTHING, len(order))
        if len(order) <= 256:
            # Transparent first, so the tRNS chunk can stop after the last color that needs it.
            ranked = sorted(order, key=lambda color: (color[3] == 255, order[color]))
            index = {color: i for i, color in enumerate(ranked)}
            raw = b"".join(b"\0" + bytes(index[c if c[3] else NOTHING] for c in row)
                           for row in self.rows)
            alphas = bytes(color[3] for color in ranked if color[3] < 255)
            extra = [(b"PLTE", b"".join(bytes(color[:3]) for color in ranked))]
            extra += [(b"tRNS", alphas)] if alphas else []
            kind = 3
        else:
            raw = b"".join(b"\0" + b"".join(bytes(c) for c in row) for row in self.rows)
            extra, kind = [], 6
        return _png(self.width, self.height, kind, extra, raw)


def _png(width: int, height: int, kind: int, extra: List[Tuple[bytes, bytes]],
         raw: bytes) -> bytes:
    chunks = [(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, kind, 0, 0, 0)), *extra,
              (b"IDAT", zlib.compress(raw, 9)), (b"IEND", b"")]
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
        for name, data in chunks)


def _digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


MARK = b"tEXtpixel_art.py\0"


def _write_png(path: Path, png: bytes, overwrite: bool = False) -> None:
    """Write a picture, but never over one that someone changed or that this script didn't make.

    A text chunk holds a hash of the rest of the file, which any other program's changes break.
    """
    if path.exists() and not overwrite:
        old = _read(path)
        start = old.rfind(MARK) - 4
        end = start + 4 + len(MARK) + 64 + 4
        if start < 0 or old[end - 68:end - 4] != _digest(old[:start] + old[end:]).encode():
            raise PixelArtError(f"{path} was changed or made by something else. Keep that work: "
                                "choose another name, or delete the file if it can go")
    text = MARK + _digest(png).encode()
    chunk = struct.pack(">I", len(text) - 4) + text + struct.pack(">I", zlib.crc32(text))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png[:-12] + chunk + png[-12:])


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as error:
        raise PixelArtError(f"can't read {path}: {error.strerror}") from None


def read_png(path: Union[str, Path]) -> Image:
    """Read any PNG that isn't interlaced."""
    path = Path(path)
    data = _read(path)
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise PixelArtError(f"{path} is not a PNG: export pixel art as PNG, never as JPEG")
    chunks: Dict[bytes, bytes] = {}
    at = 8
    while at + 8 <= len(data):
        size, name = struct.unpack(">I4s", data[at:at + 8])
        chunks[name] = chunks.get(name, b"") + data[at + 8:at + 8 + size]
        at += 12 + size
    try:
        width, height, depth, kind, _, _, interlaced = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
        if interlaced:
            raise PixelArtError(f"{path} is interlaced: export it again without interlacing")
        bits = depth * {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[kind]
        stride, step = (width * bits + 7) // 8, max(1, bits // 8)
        raw, rows = zlib.decompress(chunks[b"IDAT"]), []
        previous = bytearray(stride)
        for start in range(0, height * (stride + 1), stride + 1):
            line = bytearray(raw[start + 1:start + 1 + stride])
            if len(line) < stride:
                raise IndexError
            _unfilter(raw[start], line, previous, step)
            previous = line
            if depth == 16:
                line = line[::2]
            elif depth < 8:
                mask, scale = (1 << depth) - 1, 255 // ((1 << depth) - 1) if kind == 0 else 1
                line = bytearray(
                    ((line[i * depth // 8] >> (8 - depth - i * depth % 8)) & mask) * scale
                    for i in range(width))
            rows.append(_pixels(line, kind, chunks, depth))
    except (KeyError, IndexError, struct.error, zlib.error):
        raise PixelArtError(f"{path} is damaged: export it again") from None
    return Image(width, height, rows)


def _unfilter(kind: int, line: bytearray, above: bytearray, step: int) -> None:
    """Undo one row's PNG filter in place."""
    for i in range(len(line)):
        left = line[i - step] if i >= step else 0
        up = above[i]
        if kind == 1:
            line[i] = (line[i] + left) & 255
        elif kind == 2:
            line[i] = (line[i] + up) & 255
        elif kind == 3:
            line[i] = (line[i] + (left + up) // 2) & 255
        elif kind == 4:
            corner = above[i - step] if i >= step else 0
            guess = left + up - corner
            line[i] = (line[i] + min((left, up, corner), key=lambda v: abs(guess - v))) & 255


def _pixels(line: bytearray, kind: int, chunks: Dict[bytes, bytes], depth: int) -> List[RGBA]:
    """Turn one row of samples into RGBA pixels."""
    clear = chunks.get(b"tRNS", b"")
    if kind == 3:
        table = chunks[b"PLTE"]
        lookup = [(table[i * 3], table[i * 3 + 1], table[i * 3 + 2],
                   clear[i] if i < len(clear) else 255) for i in range(len(table) // 3)]
        return [lookup[i] if lookup[i][3] else NOTHING for i in line]
    if kind == 6:
        pixels = zip(line[::4], line[1::4], line[2::4], line[3::4])
    elif kind == 4:
        pixels = ((g, g, g, a) for g, a in zip(line[::2], line[1::2]))
    else:
        # One color can stand for "transparent" in images with no alpha channel.
        size = 1 if kind == 0 else 3
        key = struct.unpack(f">{size}H", clear) if clear else ()
        hidden = tuple(v >> 8 if depth == 16 else v * 255 // ((1 << depth) - 1) for v in key)
        samples = zip(*(line[i::size] for i in range(size)))
        pixels = ((*(s * 3 if size == 1 else s), 0 if s == hidden else 255) for s in samples)
    return [(r, g, b, a) if a else NOTHING for r, g, b, a in pixels]


# --- Drawing ------------------------------------------------------------------------------------

BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def curve(start: Point, bend: Point, end: Point) -> List[Point]:
    """Points along a curve that leaves `start` toward `bend` and arrives at `end`."""
    steps = max(2, math.ceil(math.dist(start, bend) + math.dist(bend, end)))
    points = []
    for t in (i / steps for i in range(steps + 1)):
        x, y = (round((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c)
                for a, b, c in zip(start, bend, end))
        points.append((x, y))
    return points


def joint(start: Point, degrees: float, length: float) -> Point:
    """The far end of a limb that hangs from `start`: 0 points down, and 90 points right."""
    angle = math.radians(degrees)
    return round(start[0] + length * math.sin(angle)), round(start[1] + length * math.cos(angle))


def knee(hip: Point, foot: Point, thigh: float, shin: float, side: int = 1) -> Point:
    """Where a leg bends to reach from the hip to the foot, or an arm from shoulder to hand.

    On a limb that hangs down, `side` 1 bends it to the right, and -1 to the left. On a raised
    limb, the two trade places.
    """
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    span = min(max(math.hypot(dx, dy), abs(thigh - shin), 0.1), thigh + shin)
    along = (thigh ** 2 - shin ** 2 + span ** 2) / (2 * span)
    out = side * math.sqrt(max(0.0, thigh ** 2 - along ** 2))
    return (round(hip[0] + (dx * along + dy * out) / span),
            round(hip[1] + (dy * along - dx * out) / span))


def _line(start: Point, end: Point) -> List[Point]:
    """The pixels from one point to another. Points that mirror each other give mirrored lines."""
    (x0, y0), (x1, y1) = sorted((start, end), key=lambda point: (point[1], point[0]))
    steps, way = max(1, abs(x1 - x0), y1 - y0), 1 if x1 > x0 else -1
    line = [(x0 + way * math.floor(abs(x1 - x0) * i / steps + 0.5),
             y0 + math.floor((y1 - y0) * i / steps + 0.5)) for i in range(steps + 1)]
    return line if (x0, y0) == tuple(start) else line[::-1]


def _path(points: Sequence[Point]) -> List[Point]:
    """Every pixel on the line through the points, in order, with no doubled corners."""
    path = [tuple(points[0])]
    for start, end in zip(points, points[1:]):
        path += [point for point in _line(start, end) if point != path[-1]]
    i = 1
    while i < len(path) - 1:
        (ax, ay), (bx, by), (cx, cy) = path[i - 1:i + 2]
        corner = (bx == ax and by == cy) or (by == ay and bx == cx)
        if corner and ax != cx and ay != cy:
            del path[i]
        else:
            i += 1
    return path


class Canvas:
    """A grid of color keys. (0, 0) is the top left, and "." is transparent.

    Where a method takes `on`, a string of keys, it draws only on pixels that hold one of those
    keys. on="b" keeps shading inside the shape drawn in "b", and on="." draws behind everything
    that is there. Each drawing method returns the canvas, so calls can be chained.
    """

    def __init__(self, width: int, height: int, fill: str = CLEAR):
        self.width, self.height = width, height
        self.rows = [[fill] * width for _ in range(height)]

    @classmethod
    def from_rows(cls, rows: Union[str, Sequence[str]]) -> "Canvas":
        """Make a canvas from rows of keys, such as [".kk.", "krrk"]."""
        lines = rows.split() if isinstance(rows, str) else list(rows)
        canvas = cls(max(map(len, lines)), len(lines))
        return canvas.grid(0, 0, lines)

    @classmethod
    def from_png(cls, path: Union[str, Path], palette: Palette) -> "Canvas":
        """Read a PNG whose colors are all in the palette, to go on drawing on it."""
        image, keys = read_png(path), {color: key for key, color in palette.colors.items()}
        canvas = cls(image.width, image.height)
        for y, row in enumerate(image.rows):
            for x, color in enumerate(row):
                if color[3] and color not in keys:
                    raise PixelArtError(
                        f"{path}: {to_hex(color)} at ({x}, {y}) isn't in the palette")
                canvas.rows[y][x] = keys[color] if color[3] else CLEAR
        return canvas

    # Shapes

    def dot(self, x: int, y: int, key: str, on: Optional[str] = None) -> "Canvas":
        """Set one pixel."""
        if 0 <= x < self.width and 0 <= y < self.height and (on is None or self.rows[y][x] in on):
            self.rows[y][x] = key
        return self

    def rect(self, x: int, y: int, width: int, height: int, key: str,
             on: Optional[str] = None) -> "Canvas":
        """Fill a rectangle."""
        for py in range(y, y + height):
            for px in range(x, x + width):
                self.dot(px, py, key, on)
        return self

    def ellipse(self, x: int, y: int, width: int, height: int, key: str,
                on: Optional[str] = None) -> "Canvas":
        """Fill the ellipse that fits the box."""
        for j in range(height):
            for i in range(width):
                if ((2 * i + 1 - width) / width) ** 2 + ((2 * j + 1 - height) / height) ** 2 <= 1:
                    self.dot(x + i, y + j, key, on)
        return self

    def polygon(self, points: Sequence[Point], key: str, on: Optional[str] = None) -> "Canvas":
        """Fill the shape, its corners and edges included. A symmetric shape stays symmetric."""
        inside, edges = [], list(zip(points, [*points[1:], points[0]]))
        for py in range(min(y for _, y in points), max(y for _, y in points) + 1):
            cuts = sorted(x0 + (py - y0) * (x1 - x0) / (y1 - y0)
                          for (x0, y0), (x1, y1) in edges if (y0 <= py) != (y1 <= py))
            for left, right in zip(cuts[::2], cuts[1::2]):
                inside += [(px, py) for px in range(math.ceil(left), math.floor(right) + 1)]
        for (x0, y0), (x1, y1) in edges:
            steps = max(1, abs(x1 - x0), abs(y1 - y0))
            for i in range(steps + 1):
                # Where the edge runs exactly between two pixels, both belong to the shape.
                x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
                inside += [(px, py) for px in {math.ceil(x - 0.5), math.floor(x + 0.5)}
                           for py in {math.ceil(y - 0.5), math.floor(y + 0.5)}]
        for px, py in set(inside):
            self.dot(px, py, key, on)
        return self

    def stroke(self, points: Sequence[Point], key: str, width: int = 1,
               on: Optional[str] = None) -> "Canvas":
        """Draw a line through the points with a round brush, as for a limb, a tail, or a rope."""
        brush = Canvas(width, width).ellipse(0, 0, width, width, "#")
        reach, touched = (width - 1) // 2, set()
        for x, y in _path(points):
            touched |= {(x - reach + i, y - reach + j) for j, row in enumerate(brush.rows)
                        for i, cell in enumerate(row) if cell != CLEAR}
        for px, py in touched:
            self.dot(px, py, key, on)
        return self

    def grid(self, x: int, y: int, rows: Union[str, Sequence[str]],
             on: Optional[str] = None) -> "Canvas":
        """Place pixels by hand, from rows of keys of equal length. "." leaves what is there."""
        rows = rows.split() if isinstance(rows, str) else rows
        for j, row in enumerate(rows):
            if len(row) != len(rows[0]):
                raise PixelArtError(
                    f'row {j}, "{row}", has {len(row)} keys, and row 0 has {len(rows[0])}')
            for i, key in enumerate(row):
                if key != CLEAR:
                    self.dot(x + i, y + j, key, on)
        return self

    def paste(self, other: "Canvas", x: int = 0, y: int = 0, on: Optional[str] = None,
              edge: Optional[str] = None) -> "Canvas":
        """Place another canvas on this one. Its transparent pixels leave what is there.

        `edge` is a key for a thin line around it, only where it covers other art. The line keeps
        two parts of one color apart, such as an arm and the body behind it.
        """
        if edge:
            there = {key for row in self.rows for key in row if key != CLEAR and key in (on or key)}
            rim = Canvas(other.width + 2, other.height + 2).paste(other, 1, 1).outline(edge)
            self.paste(rim, x - 1, y - 1, "".join(there))
        return self.grid(x, y, ["".join(row) for row in other.rows], on)

    def erase(self, x: int, y: int, width: int = 1, height: int = 1) -> "Canvas":
        """Make a rectangle transparent."""
        return self.rect(x, y, width, height, CLEAR)

    def fill(self, x: int, y: int, key: str) -> "Canvas":
        """Replace the connected area of one color that holds (x, y)."""
        old, todo = self.rows[y][x], [(x, y)]
        while todo and old != key:
            px, py = todo.pop()
            if 0 <= px < self.width and 0 <= py < self.height and self.rows[py][px] == old:
                self.rows[py][px] = key
                todo += [(px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)]
        return self

    def dither(self, x: int, y: int, width: int, height: int, key: str,
               amount: Union[float, Callable[[int, int], float]],
               on: Optional[str] = None) -> "Canvas":
        """Draw `key` on a share of the pixels, from 0 to 1, in an even checkered pattern.

        `amount` can be a function of x and y, for a share that changes across the area.
        """
        for py in range(y, y + height):
            for px in range(x, x + width):
                share = amount(px, py) if callable(amount) else amount
                if share > (BAYER[py % 4][px % 4] + 0.5) / 16:
                    self.dot(px, py, key, on)
        return self

    def gradient(self, x: int, y: int, width: int, height: int, ramp: str, blend: float = 0.3,
                 on: Optional[str] = None) -> "Canvas":
        """Fill the area with bands, from the first key at the top to the last at the bottom.

        `blend` is how much of each band is dithered into the next, from 0 (none) to 1 (all).
        """
        for j in range(height):
            level = (j + 0.5) / height * len(ramp) - 0.5
            band = min(len(ramp) - 1, max(0, math.floor(level)))
            share = 0.5 + (level - band - 0.5) / blend if blend else float(level - band > 0.5)
            for i in range(width):
                next_band = share > (BAYER[(y + j) % 4][(x + i) % 4] + 0.5) / 16
                self.dot(x + i, y + j, ramp[min(len(ramp) - 1, band + next_band)], on)
        return self

    def outline(self, key: Union[str, Dict[str, str]], corners: bool = False) -> "Canvas":
        """Draw a line one pixel wide around everything on the canvas.

        A dictionary, such as {"g": "G", "s": "S"}, gives each fill color its own outline color. It
        needs every key that the outline touches.
        `corners` also fills the outer corners, for a heavier line.
        """
        near = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        near += [(1, 1), (-1, 1), (1, -1), (-1, -1)] if corners else []
        found = {}
        for y in range(self.height):
            for x in range(self.width):
                if self.rows[y][x] != CLEAR:
                    continue
                beside = [self.rows[y + j][x + i] for i, j in near
                          if 0 <= x + i < self.width and 0 <= y + j < self.height]
                fills = [k for k in beside if k != CLEAR]
                if fills and not isinstance(key, str) and fills[0] not in key:
                    raise PixelArtError(f'the outline at ({x}, {y}) touches "{fills[0]}", and '
                                        "the dictionary has no outline color for that key")
                if fills:
                    found[x, y] = key if isinstance(key, str) else key[fills[0]]
        for (x, y), color in found.items():
            self.rows[y][x] = color
        return self

    # Copies

    def copy(self) -> "Canvas":
        """A copy to change without changing this one."""
        return self.crop(0, 0, self.width, self.height)

    def crop(self, x: int, y: int, width: int, height: int) -> "Canvas":
        """A copy of part of the canvas. Parts outside it are transparent."""
        copy = Canvas(width, height)
        for j in range(max(0, -y), min(height, self.height - y)):
            for i in range(max(0, -x), min(width, self.width - x)):
                copy.rows[j][i] = self.rows[y + j][x + i]
        return copy

    def shifted(self, dx: int, dy: int, wrap: bool = False) -> "Canvas":
        """A copy moved by whole pixels. With `wrap`, what leaves one side enters the other."""
        if not wrap:
            return self.crop(-dx, -dy, self.width, self.height)
        copy = Canvas(self.width, self.height)
        copy.rows = [[self.rows[(y - dy) % self.height][(x - dx) % self.width]
                      for x in range(self.width)] for y in range(self.height)]
        return copy

    def mirrored(self) -> "Canvas":
        """A copy flipped left to right."""
        copy = Canvas(self.width, self.height)
        copy.rows = [row[::-1] for row in self.rows]
        return copy

    def turned(self, quarters: int = 1) -> "Canvas":
        """A copy turned clockwise by quarter turns. Redraw a sprite for any other angle."""
        rows = [row[:] for row in self.rows]
        for _ in range(quarters % 4):
            rows = [list(row) for row in zip(*rows[::-1])]
        copy = Canvas(len(rows[0]), len(rows))
        copy.rows = rows
        return copy

    def recolored(self, change: Dict[str, str]) -> "Canvas":
        """A copy with some keys swapped, as for a second team's color."""
        copy = self.copy()
        copy.rows = [[change.get(key, key) for key in row] for row in self.rows]
        return copy

    def nine_slice(self, width: int, height: int, left: int, top: int, right: int,
                   bottom: int) -> "Canvas":
        """This panel at another size: corners kept, and the edges and middle repeated.

        `left`, `top`, `right`, and `bottom` are the widths of its borders. Something has to be
        left between them, to repeat.
        """
        if left + right >= self.width or top + bottom >= self.height:
            raise PixelArtError(f"these borders leave nothing between them in a panel of "
                                f"{self.width}×{self.height}")
        if width < left + right or height < top + bottom:
            raise PixelArtError(f"{width}×{height} is too small for the panel's borders")

        def source(at: int, size: int, whole: int, first: int, last: int) -> int:
            if at < first:
                return at
            if at >= size - last:
                return whole - (size - at)
            return first + (at - first) % (whole - first - last)
        copy = Canvas(width, height)
        copy.rows = [[self.rows[source(y, height, self.height, top, bottom)]
                      [source(x, width, self.width, left, right)] for x in range(width)]
                     for y in range(height)]
        return copy

    # Output

    def text(self) -> str:
        """The canvas as rows of keys, to read or to edit by hand."""
        return "\n".join("".join(row) for row in self.rows)

    def bounds(self) -> Tuple[int, int, int, int]:
        """The x, y, width, and height of the box around what is drawn."""
        ys = [y for y, row in enumerate(self.rows) if any(key != CLEAR for key in row)]
        xs = [x for x in range(self.width) if any(row[x] != CLEAR for row in self.rows)]
        return (xs[0], ys[0], xs[-1] - xs[0] + 1, ys[-1] - ys[0] + 1) if ys else (0, 0, 0, 0)

    def image(self, palette: Palette) -> Image:
        """The canvas in the palette's colors, for the functions that look at art."""
        rows = []
        for y, row in enumerate(self.rows):
            for x, key in enumerate(row):
                if key != CLEAR and key not in palette.colors:
                    raise PixelArtError(f'the key "{key}" at ({x}, {y}) isn\'t in the palette')
            rows.append([palette[key] if key != CLEAR else NOTHING for key in row])
        return Image(self.width, self.height, rows)

    def save(self, path: Union[str, Path], palette: Palette, zoom: int = 1,
             overwrite: bool = False) -> None:
        """Write one PNG. Enlarge only mockups and previews, never art that a game loads.

        If someone changed the file, or another program made it, this stops rather than replace it.
        """
        image = self.image(palette)
        if zoom > 1:
            rows = [[c for c in row for _ in range(zoom)]
                    for row in image.rows for _ in range(zoom)]
            image = Image(image.width * zoom, image.height * zoom, rows)
        _write_png(Path(path), image.png(), overwrite)


# --- Tiles --------------------------------------------------------------------------------------

NORTH, NORTHEAST, EAST, SOUTHEAST, SOUTH, SOUTHWEST, WEST, NORTHWEST = (1 << i for i in range(8))


def blob_mask(neighbors: int) -> int:
    """Drop each corner neighbor that has no neighbor on both sides of it, since it can't show."""
    for corner, sides in ((NORTHEAST, NORTH | EAST), (SOUTHEAST, SOUTH | EAST),
                          (SOUTHWEST, SOUTH | WEST), (NORTHWEST, NORTH | WEST)):
        if neighbors & sides != sides:
            neighbors &= ~corner
    return neighbors


def blob_tiles(alone: Canvas, row: Canvas, column: Canvas, cross: Canvas,
               full: Canvas) -> Dict[int, Canvas]:
    """Build the 47 tiles that ground of any shape needs, from the quarters of five.

    - `alone` has no neighbors, so its edge shows on all four sides.
    - `row` is the middle of a row: its edge shows at the top and the bottom.
    - `column` is the middle of a column: its edge shows at the left and the right.
    - `cross` has neighbors on its four sides and none at its corners, so only the four inner
      corners show.
    - `full` is surrounded, so no edge shows.

    The result maps each tile's neighbors, the sum of NORTH, NORTHEAST, and so on clockwise, to
    the tile.
    """
    sizes = {(tile.width, tile.height) for tile in (alone, row, column, cross, full)}
    if len(sizes) > 1:
        raise PixelArtError(f"the five tiles differ in size: {sorted(sizes)}")
    half_w, half_h = (full.width + 1) // 2, (full.height + 1) // 2
    quarters = ((0, 0, NORTH, WEST, NORTHWEST), (half_w, 0, NORTH, EAST, NORTHEAST),
                (0, half_h, SOUTH, WEST, SOUTHWEST), (half_w, half_h, SOUTH, EAST, SOUTHEAST))
    tiles = {}
    for mask in sorted({blob_mask(neighbors) for neighbors in range(256)}):
        tile = Canvas(full.width, full.height)
        for x, y, vertical, horizontal, corner in quarters:
            if mask & vertical and mask & horizontal:
                source = full if mask & corner else cross
            elif mask & vertical:
                source = column
            else:
                source = row if mask & horizontal else alone
            tile.paste(source.crop(x, y, half_w, half_h), x, y)
        tiles[mask] = tile
    return tiles


def tile_map(tiles: Dict[int, Canvas], plan: Sequence[str]) -> Canvas:
    """Lay the tiles of a blob set out on a plan, whose "#" cells are ground, to see them meet."""
    first = next(iter(tiles.values()))
    around = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
    scene = Canvas(first.width * max(map(len, plan)), first.height * len(plan))
    ground = {(x, y) for y, line in enumerate(plan) for x, cell in enumerate(line) if cell == "#"}
    for x, y in ground:
        mask = blob_mask(sum(1 << i for i, (dx, dy) in enumerate(around)
                             if (x + dx, y + dy) in ground))
        scene.paste(tiles[mask], x * first.width, y * first.height)
    return scene


def save_tiles(path: Union[str, Path], tiles: Union[Dict[int, Canvas], Dict[str, Canvas]],
               palette: Palette, columns: int = 8, overwrite: bool = False) -> None:
    """Write tiles as one sheet, with a JSON file that gives the name or neighbors of each."""
    path, items = Path(path), list(tiles.items())
    width, height = items[0][1].width, items[0][1].height
    if any((tile.width, tile.height) != (width, height) for _, tile in items):
        raise PixelArtError(f"{path.name}: every tile in a sheet must be the same size")
    sheet = Canvas(columns * width, -(-len(items) // columns) * height)
    listing = []
    for i, (name, tile) in enumerate(items):
        x, y = i % columns * width, i // columns * height
        sheet.paste(tile, x, y)
        label = {"neighbors": name} if isinstance(name, int) else {"name": name}
        listing.append({**label, "frame": {"x": x, "y": y, "w": width, "h": height}})
    _write_all(path.parent, path.stem, {path.name: sheet.image(palette).png()},
               {"tiles": listing, "meta": {"image": path.name,
                                           "size": {"w": sheet.width, "h": sheet.height}}},
               overwrite)


# --- Sprites and their files --------------------------------------------------------------------

Frame = Union[Canvas, Dict[str, Canvas]]


class Sprite:
    """Named animations that share one palette, one frame size, and one pivot."""

    def __init__(self, name: str, palette: Palette, pivot: Optional[Point] = None):
        self.name, self.palette, self.pivot = name, palette, pivot
        self.animations: List[Tuple[str, List[Tuple[Dict[str, Canvas], int]], bool]] = []

    def add(self, name: str, frames: Sequence[Frame], ms: Union[int, Sequence[int]] = 100,
            loop: bool = True) -> "Sprite":
        """Add an animation. `ms` is how long each frame shows, as one number or one per frame.

        A frame is a canvas, or a dictionary of canvases by layer name, from back to front.
        """
        times = [ms] * len(frames) if isinstance(ms, int) else list(ms)
        if not frames or len(times) != len(frames):
            raise PixelArtError(f"{self.name}, {name}: {len(frames)} frames and {len(times)} times")
        layered = [frame if isinstance(frame, dict) else {self.name: frame} for frame in frames]
        sizes = {(c.width, c.height) for frame in layered for c in frame.values()}
        sizes |= {self.size} if self.animations else set()
        if len(sizes) != 1:
            raise PixelArtError(f"{self.name}, {name}: frames differ in size: {sorted(sizes)}")
        self.animations.append((name, list(zip(layered, times)), loop))
        return self

    @property
    def size(self) -> Tuple[int, int]:
        canvas = next(iter(self.animations[0][1][0][0].values()))
        return canvas.width, canvas.height

    def save(self, folder: Union[str, Path], previews: Union[str, Path, None] = None, zoom: int = 6,
             background: str = "#3b3f4a", overwrite: bool = False) -> None:
        """Write the sheet, its data, an Aseprite file, and a GIF preview of each animation.

        The sheet has one row for each animation. The JSON file is in the shape that Aseprite
        exports, which many engines and tools read. The previews go in `previews`, or in a folder
        named preview beside the sheet. If someone changed one of the other files since the last
        export, this stops rather than replace their work.
        """
        if not self.animations:
            raise PixelArtError(f"{self.name} has no animations: add one, even for a still image")
        width, height = self.size
        folder, columns = Path(folder), max(len(frames) for _, frames, _ in self.animations)
        sheet = Canvas(columns * width, len(self.animations) * height)
        entries, tags, gifs = [], [], {}
        for row, (name, frames, loop) in enumerate(self.animations):
            tag = {"name": name, "from": len(entries), "to": len(entries) + len(frames) - 1,
                   "direction": "forward", "color": "#000000ff"}
            tags.append(tag if loop else {**tag, "repeat": "1"})
            stills = []
            for column, (layers, ms) in enumerate(frames):
                x, y, flat = column * width, row * height, Canvas(width, height)
                for canvas in layers.values():
                    flat.paste(canvas)
                sheet.paste(flat, x, y)
                stills.append((flat.image(self.palette), ms))
                entries.append({
                    "filename": str(len(entries)),
                    "frame": {"x": x, "y": y, "w": width, "h": height},
                    "rotated": False, "trimmed": False,
                    "spriteSourceSize": {"x": 0, "y": 0, "w": width, "h": height},
                    "sourceSize": {"w": width, "h": height}, "duration": ms})
            gifs[f"{self.name}-{name}.gif"] = gif(stills, zoom, parse_color(background), loop)
        slices = []
        if self.pivot:
            slices = [{"name": "pivot", "color": "#0000ffff", "keys": [{
                "frame": 0, "bounds": {"x": 0, "y": 0, "w": width, "h": height},
                "pivot": {"x": self.pivot[0], "y": self.pivot[1]}}]}]
        meta = {"app": "pixel_art.py", "version": "1.0", "image": f"{self.name}.png",
                "format": "RGBA8888", "size": {"w": sheet.width, "h": sheet.height},
                "scale": "1", "frameTags": tags, "slices": slices}
        _write_all(folder, self.name, {
            f"{self.name}.png": sheet.image(self.palette).png(),
            f"{self.name}.aseprite": self._aseprite(),
        }, {"frames": entries, "meta": meta}, overwrite)
        shown = Path(previews or folder / "preview")
        shown.mkdir(parents=True, exist_ok=True)
        for file, content in gifs.items():
            (shown / file).write_bytes(content)

    def _aseprite(self) -> bytes:
        """The sprite as an indexed Aseprite file, with its layers, tags, and pivot."""
        def text(value: str) -> bytes:
            return struct.pack("<H", len(value.encode())) + value.encode()

        def chunk(kind: int, data: bytes) -> bytes:
            return struct.pack("<IH", len(data) + 6, kind) + data

        width, height = self.size
        frames = [frame for _, animation, _ in self.animations for frame in animation]
        below: Dict[str, List[str]] = {}
        for frame, _ in frames:
            for i, name in enumerate(frame):
                below.setdefault(name, []).extend(list(frame)[max(0, i - 1):i])
        try:
            layers = list(graphlib.TopologicalSorter(below).static_order())
        except graphlib.CycleError as error:
            names = ", ".join(error.args[1][1:])
            raise PixelArtError(f"{self.name}: the frames disagree on the order of these layers, "
                                f"and an Aseprite file has one order: {names}") from None
        colors = [NOTHING, *self.palette.colors.values()]
        index = {key: i for i, key in enumerate(self.palette.colors, 1)}
        index[CLEAR] = 0
        first = chunk(0x2007, struct.pack("<HHI8x", 1, 0, 0))  # The colors are sRGB.
        first += chunk(0x2019, struct.pack("<III8x", len(colors), 0, len(colors) - 1)
                       + b"".join(struct.pack("<H4B", 0, *color) for color in colors))
        for name in layers:
            first += chunk(0x2004, struct.pack("<HHHHHHB3x", 3, 0, 0, 0, 0, 0, 255) + text(name))
        tags, start = b"", 0
        for name, animation, loop in self.animations:
            tags += struct.pack("<HHBH6x3Bx", start, start + len(animation) - 1, 0,
                                0 if loop else 1, 0, 0, 0) + text(name)
            start += len(animation)
        first += chunk(0x2018, struct.pack("<H8x", len(self.animations)) + tags)
        count = 3 + len(layers)
        if self.pivot:
            first += chunk(0x2022, struct.pack("<III", 1, 2, 0) + text("pivot")
                           + struct.pack("<IiiIIii", 0, 0, 0, width, height, *self.pivot))
            count += 1
        body = b""
        for number, (frame, ms) in enumerate(frames):
            data, chunks = (first, count) if number == 0 else (b"", 0)
            for layer, name in enumerate(layers):
                x, y, w, h = frame[name].bounds() if name in frame else (0, 0, 0, 0)
                if w:
                    raw = bytes(index[key] for row in frame[name].rows[y:y + h]
                                for key in row[x:x + w])
                    data += chunk(0x2005, struct.pack("<HhhBHh5xHH", layer, x, y, 255, 2, 0, w, h)
                                  + zlib.compress(raw))
                    chunks += 1
            body += struct.pack("<IHHH2xI", 16 + len(data), 0xF1FA, chunks, ms, chunks) + data
        return struct.pack("<IHHHHHIH8xB3xHBBhhHH84x", 128 + len(body), 0xA5E0, len(frames), width,
                           height, 8, 1, 100, 0, len(colors), 1, 1, 0, 0, 0, 0) + body


def _write_all(folder: Path, name: str, files: Dict[str, bytes], data: dict,
               overwrite: bool) -> None:
    """Write the files and their JSON, but never over a file that someone else changed."""
    listing = folder / f"{name}.json"
    try:
        old = json.loads(listing.read_text(encoding="utf-8"))
        known = old["meta"].pop("files")
        same = known.get(listing.name) == _digest(json.dumps(old).encode())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        known, same = {}, False
    for file in [*files, listing.name]:
        path = folder / file
        if path.exists() and not overwrite:
            if not same if path == listing else known.get(file) != _digest(path.read_bytes()):
                raise PixelArtError(
                    f"{path} was changed or made by something else since the last export. Keep "
                    "that work: rename one of the two, or pass overwrite=True if it can go")
    folder.mkdir(parents=True, exist_ok=True)
    for file, content in files.items():
        (folder / file).write_bytes(content)
    data["meta"]["files"] = {listing.name: _digest(json.dumps(data).encode()),
                             **{file: _digest(content) for file, content in files.items()}}
    listing.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {', '.join(str(folder / file) for file in [*files, listing.name])}")


def gif(frames: Sequence[Tuple[Image, int]], zoom: int, background: RGBA, loop: bool) -> bytes:
    """An animated GIF of the frames on a plain background, for previews only."""
    width, height = frames[0][0].width * zoom, frames[0][0].height * zoom
    colors, stills = {background[:3]: 0}, []
    for image, ms in frames:
        pixels = bytearray()
        for row in image.rows:
            line = bytearray()
            for color in row:
                shown = color[:3] if color[3] else background[:3]
                if len(colors) == 256 and shown not in colors:
                    raise PixelArtError("a GIF holds 256 colors at most")
                line += bytes([colors.setdefault(shown, len(colors))]) * zoom
            pixels += line * zoom
        stills.append((bytes(pixels), ms))
    bits = max(2, (len(colors) - 1).bit_length())
    table = b"".join(bytes(color) for color in colors).ljust(3 << bits, b"\0")
    out = b"GIF89a" + struct.pack("<HHBBB", width, height, 0xF0 | (bits - 1), 0, 0) + table
    if loop:
        out += b"\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0"
    for pixels, ms in stills:
        # Browsers slow down frames shorter than 20 ms, and GIF counts in hundredths of a second.
        out += b"\x21\xf9\x04\x04" + struct.pack("<H", max(2, round(ms / 10))) + b"\0\0"
        out += b"\x2c" + struct.pack("<HHHHB", 0, 0, width, height, 0) + bytes([bits])
        data = _lzw(pixels, bits)
        out += b"".join(bytes([len(data[i:i + 255])]) + data[i:i + 255]
                        for i in range(0, len(data), 255)) + b"\0"
    return out + b";"


def _lzw(pixels: bytes, bits: int) -> bytes:
    """Compress pixels the way GIF does."""
    clear, end = 1 << bits, (1 << bits) + 1
    size, held, waiting, out = bits + 1, 0, 0, bytearray()

    def put(code: int) -> None:
        nonlocal held, waiting
        held |= code << waiting
        waiting += size
        while waiting >= 8:
            out.append(held & 255)
            held >>= 8
            waiting -= 8

    put(clear)
    table: Dict[Tuple[int, int], int] = {}
    code, new = pixels[0], end + 1
    for value in pixels[1:]:
        if (code, value) in table:
            code = table[code, value]
            continue
        put(code)
        if new < 4096:
            table[code, value] = new
            if new == 1 << size:
                size += 1
            new += 1
        else:
            put(clear)
            table, new, size = {}, end + 1, bits + 1
        code = value
    put(code)
    put(end)
    if waiting:
        out.append(held & 255)
    return bytes(out)


# --- Looking at art -----------------------------------------------------------------------------

Animation = Tuple[str, List[Tuple[Image, int]], bool]  # Its name, its frames with ms, and "loops".
PAGE, INK, DARK, MID, LIGHT = map(
    parse_color, ("#23252b", "#c9ccd4", "#15171c", "#7b808b", "#e6e8ec"))
LIMIT = 1500  # Many tools shrink a larger picture before they show it, which blurs its pixels.
DIGITS = ("111101101101111", "010110010010111", "111001111100111", "111001111001111",
          "101101111001001", "111100111001111", "111100111101111", "111001001001001",
          "111101111101111", "111101111001111")


class View(NamedTuple):
    """One enlarged image on a review page."""
    image: Image
    zoom: int
    background: RGBA
    number: int
    ruler: bool = False
    corner: Point = (0, 0)  # Where the image starts, if it was cut out of a larger frame.


class Picture:
    """An RGB picture that a review page is drawn on."""

    def __init__(self, width: int, height: int, color: RGBA):
        self.width, self.height = width, height
        self.rows = [bytearray(bytes(color[:3]) * width) for _ in range(height)]

    def rect(self, x: int, y: int, width: int, height: int, color: RGBA) -> None:
        width = max(0, min(width, self.width - x))
        for row in self.rows[y:y + height]:
            row[x * 3:(x + width) * 3] = bytes(color[:3]) * width

    def place(self, image: Image, x: int, y: int, zoom: int, background: RGBA) -> None:
        """Enlarge the image onto the background, blending pixels that are partly transparent."""
        cache: Dict[RGBA, bytes] = {}
        for j, row in enumerate(image.rows):
            line = bytearray()
            for color in row:
                if color not in cache:
                    share = color[3] / 255
                    cache[color] = bytes(round(c * share + b * (1 - share))
                                         for c, b in zip(color[:3], background[:3])) * zoom
                line += cache[color]
            for k in range(zoom):
                self.rows[y + j * zoom + k][x * 3:x * 3 + len(line)] = line

    def write(self, number: int, x: int, y: int) -> None:
        """Write a number, 8 pixels wide for each digit and 10 tall."""
        for place, digit in enumerate(str(number)):
            for i, cell in enumerate(DIGITS[int(digit)]):
                if cell == "1":
                    self.rect(x + (place * 4 + i % 3) * 2, y + i // 3 * 2, 2, 2, INK)

    def rule(self, view: View, x: int, y: int) -> None:
        """Mark coordinates along the top and left, with a faint line across the view at each."""
        zoom, image, (left, top) = view.zoom, view.image, view.corner
        step = next(size for size in (4, 8, 16, 32) if size * zoom >= 32 or size == 32)
        for at in range(-left % step, image.width, step):
            if x + at * zoom + 8 * len(str(left + at)) <= self.width:
                self.write(left + at, x + at * zoom, y - 12)
            for row in self.rows[y:y + image.height * zoom]:
                self._fade(row, x + at * zoom, 1)
        for at in range(-top % step, image.height, step):
            self.write(top + at, x - 8 * len(str(top + at)) - 1, y + at * zoom)
            self._fade(self.rows[y + at * zoom], x, image.width * zoom)

    @staticmethod
    def _fade(row: bytearray, x: int, width: int) -> None:
        for i in range(x * 3, (x + width) * 3):
            row[i] = (row[i] * 3 + 128) // 4

    def png(self) -> bytes:
        return _png(self.width, self.height, 2, [], b"".join(b"\0" + row for row in self.rows))


def _arrange(lines: List[List[View]], wrap: bool) -> Tuple[List[Tuple[View, int, int]], int, int]:
    """Give each view a place on the page, and return the page's width and height too."""
    spots, wide, y = [], 0, 0
    for views in lines:
        x, y, tall, top = 12, y + 12, 0, 30 if any(view.ruler for view in views) else 14
        for view in views:
            left = 26 if view.ruler else 0
            width = left + max(view.image.width * view.zoom, 24)
            if wrap and x > 12 and x + width > LIMIT - 12:
                x, y, tall = 12, y + tall + 12, 0
            spots.append((view, x + left, y + top))
            x, tall = x + width + 12, max(tall, top + view.image.height * view.zoom)
            wide = max(wide, x)
        y += tall
    return spots, wide, y + 12


def _page(build: Callable[..., List[List[View]]], largest: int,
          shorter: bool = False) -> Tuple[Picture, int]:
    """Draw the views at the largest zoom that fits. Lines wrap only if 3× is too large for them.

    With `shorter`, `build` also takes how much to show: 2 for everything, 1 for less, or 0.
    """
    tries = [*((zoom, False, 2) for zoom in range(largest, 2, -1)),
             *((zoom, True, 2) for zoom in range(min(largest, 8), 1 if shorter else 0, -1)),
             *([(2, True, 1), (1, True, 1), (1, True, 0)] if shorter else [])]
    for zoom, wrap, much in tries:
        spots, width, height = _arrange(build(zoom, much) if shorter else build(zoom), wrap)
        if width <= LIMIT and height <= LIMIT:
            break
    page = Picture(width, height, PAGE)
    for view, x, y in spots:
        page.place(view.image, x, y, view.zoom, view.background)
        page.write(view.number, x, y - (28 if view.ruler else 12))
        if view.ruler:
            page.rule(view, x, y)
    return page, zoom


def _over(front: Image, back: Image) -> Image:
    """The front image, with the back one showing faintly where the front is transparent."""
    return Image(front.width, front.height, [
        [f if f[3] else (*b[:3], 90) if b[3] else NOTHING for f, b in zip(*rows)]
        for rows in zip(front.rows, back.rows)])


def _listing(path: Path) -> dict:
    """Read a sheet's JSON file, or return an empty one if it describes something else."""
    try:
        data = json.loads(_read(path))
    except ValueError as error:
        raise PixelArtError(f"{path} isn't valid JSON: {error}") from None
    return data if isinstance(data, dict) else {}


def _played(tag: dict) -> List[int]:
    """The numbers of a tag's frames in the order they play, as Aseprite's file format says."""
    frames, way = list(range(tag["from"], tag["to"] + 1)), tag.get("direction", "forward")
    frames, times = frames[::-1] if way.endswith("reverse") else frames, int(tag.get("repeat") or 0)
    if not way.startswith("pingpong"):
        return frames * max(1, times)
    if not times:
        return frames + frames[-2:0:-1]
    return frames + [i for turn in range(1, times)
                     for i in (frames[::-1] if turn % 2 else frames)[1:]]


def load_art(path: Union[str, Path], cell: Optional[Tuple[int, int]] = None) -> List[Animation]:
    """Read a PNG's frames: from the JSON file beside it, from cells of one size, or as one image.

    The JSON file is one that this script or Aseprite wrote. With `cell`, each row of cells is an
    animation at 100 ms a frame.
    """
    path = Path(path)
    if cell:
        sheet, (width, height), art = read_png(path), cell, []
        if sheet.width % width or sheet.height % height:
            raise PixelArtError(f"{path} is {sheet.width}×{sheet.height}, which doesn't divide "
                                f"into cells of {width}×{height}")
        for y in range(0, sheet.height, height):
            cells = [sheet.crop(x, y, width, height) for x in range(0, sheet.width, width)]
            while cells and not cells[-1].colors():
                cells.pop()
            if cells:
                art.append((f"row {y // height}", [(image, 100) for image in cells], True))
        if not art:
            raise PixelArtError(f"every cell of {path} is empty")
        return art
    listing = path.with_suffix(".json")
    data = _listing(listing) if listing.exists() else {}
    image = Path(str(data.get("meta", {}).get("image", path.name))).name
    if path != listing and (image != path.name or "frames" not in data):
        return [(path.stem, [(read_png(path), 100)], False)]
    if "frames" not in data:
        raise PixelArtError(f"{path} lists no frames: name the PNG")
    sheet, stills = read_png(path.with_name(image)), []
    entries = data["frames"]
    for entry in entries.values() if isinstance(entries, dict) else entries:
        box, spot, size = entry["frame"], entry["spriteSourceSize"], entry["sourceSize"]
        still = Image(size["w"], size["h"])
        for j, row in enumerate(sheet.crop(box["x"], box["y"], box["w"], box["h"]).rows):
            still.rows[spot["y"] + j][spot["x"]:spot["x"] + len(row)] = row
        stills.append((still, entry["duration"]))
    tags = data["meta"].get("frameTags") or [{"name": path.stem, "from": 0, "to": len(stills) - 1}]
    art = []
    for tag in tags:
        frames = [stills[i] for i in _played(tag)]
        art.append((tag["name"], frames, len(frames) > 1 and not int(tag.get("repeat") or 0)))
    return art


def _trimmed(stills: List[Image]) -> Tuple[List[Image], Point]:
    """Cut the same empty margins off every frame, but for one pixel, and say where they start."""
    solid = [(x, y) for image in stills for y, row in enumerate(image.rows)
             for x, color in enumerate(row) if color[3]] or [(0, 0)]
    left, top = max(0, min(x for x, _ in solid) - 1), max(0, min(y for _, y in solid) - 1)
    right = min(stills[0].width, max(x for x, _ in solid) + 2)
    bottom = min(stills[0].height, max(y for _, y in solid) + 2)
    return [image.crop(left, top, right - left, bottom - top) for image in stills], (left, top)


def review(art: List[Animation], background: RGBA = MID,
           only: Optional[Tuple[int, int]] = None) -> Tuple[Picture, List[str]]:
    """Draw a page to judge the art by, and return it with a line of text for each part.

    `only` gives the first and the last frame to show, in place of all of them.
    """
    first, legend = art[0][1][0][0], []
    cut = [_trimmed([image for image, _ in frames]) for _, frames, _ in art]
    picked = [range(only[0], only[1] + 1) if only else range(len(frames)) for _, frames, _ in art]
    if len(art) > 1 or len(art[0][1]) > 1:
        fullest = max(picked[0], key=lambda i: len(cut[0][0][i].colors()))
        first = cut[0][0][fullest]
    dark, gone = first.mapped(lambda color: DARK), []

    def looks(zoom: int, number: int, much: int = 2) -> List[List[View]]:
        """One frame, the ways a player might see it, and the ways that show its faults."""
        sizes = [size for size in (1, 2, 4) if size <= max(1, zoom)]
        most, at = sizes[-1], ", ".join(f"{size}×" for size in sizes)
        if any(not color[3] for row in first.rows for color in row):
            groups = [(f"at {at}, on a dark, a middle, and a light background",
                       [(first, size, back)
                        for back in (DARK, background, LIGHT) for size in sizes]),
                      ("as a silhouette", [(dark, most, LIGHT)])]
        else:
            groups = [(f"at {at}", [(first, size, background) for size in sizes])]
        groups += [
            ("in grays, to judge light and dark alone", [(first.mapped(gray), most, background)]),
            ("as someone with red-green color blindness sees it",
             [(first.mapped(red_green_blind), most, background)]),
            ("mirrored, which shows uneven drawing", [(first.mirrored(), most, background)])]
        groups = groups if much == 2 else groups[-3:-1] if much else []
        shown: List[List[View]] = [[], []]
        gone.clear()
        for i, (about, views) in enumerate(groups):
            line = shown[0 if i == 0 and much == 2 else 1]
            line += [View(*view, number + j) for j, view in enumerate(views)]
            last = f"–{number + len(views) - 1}" if len(views) > 1 else ""
            gone.append(f"{number}{last}: {about}")
            number += len(views)
        return [line for line in shown if line]

    if len(art) == 1 and len(art[0][1]) == 1:
        page, zoom = _page(lambda z, much: [[View(first, z, background, 1, True)],
                                            *looks(z // 3, 2, much)], 24, shorter=True)
        size = f"enlarged {zoom}×" if zoom > 1 else "at 1×"
        legend = [f"1: {size}, with a line and a coordinate every few pixels", *gone]
        return page, legend + ([] if len(gone) > 2 else ["The art is too large for more views."])

    def build(zoom: int) -> List[List[View]]:
        lines = []
        for (stills, corner), numbers in zip(cut, picked):
            lines.append([View(stills[i], zoom, background, i, i == numbers[0], corner)
                          for i in numbers])
            if len(stills) > 1:
                lines.append([View(_over(stills[i], stills[i - 1]), zoom, background, i)
                              for i in numbers])
        return [*lines, *looks(zoom, 100)]

    page, zoom = _page(build, 16)
    for (name, frames, loop), numbers in zip(art, picked):
        legend.append(f"{name}: {'frames' if len(numbers) > 1 else 'frame'} {_runs(numbers)} "
                      f"at {zoom}×, {'loops' if loop else 'once'}, "
                      f"ms {' '.join(str(frames[i][1]) for i in numbers)}"
                      + ("; the next line shows each over a ghost of the frame before it"
                         if len(frames) > 1 else ""))
    if max(page.width, page.height) > LIMIT:
        gone.append(f"The page is {page.width}×{page.height}, so your tools may shrink it, which "
                    "blurs its pixels: look at one animation, with --animation, or at a few "
                    "frames of it, with --frames")
    return page, legend + [f"Frame {fullest} of {art[0][0]} again:", *gone]


def line_up(images: List[Image], background: RGBA = MID) -> Picture:
    """Stand several assets on one line, at one zoom, to see whether they belong together."""
    images = [_trimmed([image])[0][0] for image in images]
    tallest = max(image.height for image in images)
    images = [Image(image.width, tallest, [[NOTHING] * image.width
                                           for _ in range(tallest - image.height)] + image.rows)
              for image in images]

    def build(zoom: int) -> List[List[View]]:
        shadows = [image.mapped(lambda color: DARK) for image in images]
        return [[View(image, zoom, back, i) for i, image in enumerate(group)]
                for group, back in ((images, background), (images, DARK), (shadows, LIGHT))]
    return _page(build, 12)[0]


# --- Checking art -------------------------------------------------------------------------------


def _runs(numbers: Iterable[int]) -> str:
    """Rising numbers in short, such as 0–3, 6."""
    runs: List[List[int]] = []
    for number in numbers:
        if runs and number == runs[-1][1] + 1:
            runs[-1][1] = number
        else:
            runs.append([number, number])
    return ", ".join(str(a) if a == b else f"{a}–{b}" for a, b in runs)


def _spots(places: Dict[Point, List[int]], many: bool, every: bool) -> str:
    """Where a fault is, with the frames that show it, and the most frequent places first."""
    order = sorted(places, key=lambda spot: -len(places[spot]))
    shown = [f"({x}, {y})" + (f" in {_runs(places[x, y])}" if many else "")
             for x, y in (order if every else order[:6])]
    more = f"; and {len(order) - 6} more, which --all lists" if len(order) > len(shown) else ""
    return (", by frame: " if many else ": ") + "; ".join(shown) + more


def _distance(first: RGBA, second: RGBA) -> float:
    return math.dist(oklab(first), oklab(second))


def _scale(image: Image) -> int:
    """How many times the art was enlarged, judging by where its colors change.

    The result is 0 if they change in too few places to tell.
    """
    columns = list(zip(*image.rows))
    cuts = [x for x in range(1, image.width) if columns[x] != columns[x - 1]]
    cuts += [y for y in range(1, image.height) if image.rows[y] != image.rows[y - 1]]
    return math.gcd(image.width, image.height, *cuts) if len(cuts) > 3 else 0


def _lone(image: Image) -> List[Point]:
    """Pixels with no pixel of their own color around them."""
    found = []
    for y, row in enumerate(image.rows):
        for x, color in enumerate(row):
            if color[3]:
                near = [c for r in image.rows[max(0, y - 1):y + 2] for c in r[max(0, x - 1):x + 2]]
                if near.count(color) == 1:
                    found.append((x, y))
    return found


def _holes(image: Image) -> List[Point]:
    """Transparent pixels with art on all four sides."""
    return [(x, y) for y in range(1, image.height - 1) for x in range(1, image.width - 1)
            if not image.rows[y][x][3]
            and image.rows[y - 1][x][3] and image.rows[y + 1][x][3]
            and image.rows[y][x - 1][3] and image.rows[y][x + 1][3]]


def _faded(image: Image, background: RGBA) -> Tuple[float, Tuple[int, int, int, int]]:
    """The largest area at the art's edge that fades into the background: its share, and its box.

    An outline may fade without harm beside colors that stand out. So a pixel counts only if its
    contrast is below 3:1, and so is that of the eight pixels around it.
    """
    solid = {(x, y): color for y, row in enumerate(image.rows)
             for x, color in enumerate(row) if color[3]}
    strong = {color: contrast(color, background) >= 3 for color in set(solid.values())}
    left = solid.keys() - {(x + i, y + j) for (x, y), color in solid.items() if strong[color]
                           for i in (-1, 0, 1) for j in (-1, 0, 1)}
    largest = (0.0, (0, 0, 0, 0))
    while left:
        area, todo = set(), [left.pop()]
        while todo:
            x, y = todo.pop()
            area.add((x, y))
            around = {(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & left
            left -= around
            todo += around
        if any({(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} - solid.keys() for x, y in area):
            columns, rows = zip(*area)
            box = min(columns), min(rows), max(columns), max(rows)
            largest = max(largest, (len(area) / len(solid), box))
    return largest


def _chart(color: RGBA) -> Tuple[Tuple[float, float], bool]:
    """The color's place on the CIE 1976 chart, and whether WCAG calls it a saturated red."""
    red, green, blue = _linear(color)
    x = 0.4124564 * red + 0.3575761 * green + 0.1804375 * blue
    y = 0.2126729 * red + 0.7151522 * green + 0.0721750 * blue
    z = 0.0193339 * red + 0.1191920 * green + 0.9503041 * blue
    whole = x + 15 * y + 3 * z
    if not whole:
        return (0.1978, 0.4683), False  # Black has no hue, so use the place of white.
    return (4 * x / whole, 9 * y / whole), red >= 0.8 * (red + green + blue)


def _light_turns(colors: List[RGBA], starts: List[int]) -> List[int]:
    """When the light turns the other way by 0.1 or more, with the darker side below 0.8."""
    turns, last, way = [], luminance(colors[0]), 0
    for color, now in zip(colors, starts):
        level = luminance(color)
        if abs(level - last) >= 0.1 and min(level, last) < 0.8:
            if way == 0 or (level > last) != (way > 0):
                turns.append(now)
            way, last = (1 if level > last else -1), level
        elif (level - last) * way > 0:
            last = level
    return turns


def _red_turns(colors: List[RGBA], starts: List[int]) -> List[int]:
    """When the color goes to or from a saturated red, by more than 0.2 on the CIE 1976 chart."""
    pure, turns, (last, was_red) = _chart((255, 0, 0, 255))[0], [], _chart(colors[0])
    for color, now in zip(colors, starts):
        place, red = _chart(color)
        farther = math.dist(place, pure) > math.dist(last, pure)
        if (red or was_red) and math.dist(place, last) > 0.2:
            turns.append(now)
            last, was_red = place, red
        elif red == was_red and farther != red:
            last = place  # A deeper red, or a color farther from red, is the new extreme.
    return turns


def _flashing(frames: List[Tuple[Image, int]], loop: bool, background: RGBA) -> float:
    """The share of the frame that flashes more than three times in a second.

    A flash is two opposite changes of light, or of a saturated red, as WCAG 2.3.1 defines them.
    """
    frames = frames * (max(1, math.ceil(2000 / max(1, sum(ms for _, ms in frames)))) if loop else 1)
    starts = [sum(ms for _, ms in frames[:i]) for i in range(len(frames))]
    series: Dict[Tuple[RGBA, ...], int] = {}
    for rows in zip(*(image.rows for image, _ in frames)):
        for colors in zip(*rows):
            series[colors] = series.get(colors, 0) + 1
    unsafe = 0
    for colors, count in series.items():
        seen = [color if color[3] else background for color in colors]
        if any(turns[i + 6] - turns[i] < 1000
               for turns in (_light_turns(seen, starts), _red_turns(seen, starts))
               for i in range(len(turns) - 6)):
            unsafe += count
    return unsafe / (frames[0][0].width * frames[0][0].height)


def check(art: List[Animation], palette: Optional[List[RGBA]] = None,
          most: Optional[int] = None, background: Optional[RGBA] = None, tiles: bool = False,
          every: bool = False) -> Tuple[List[str], List[str], List[str]]:
    """Return the problems, the things to look at, and a table of each animation's motion.

    `tiles` says that the art is a set of tiles. `every` lists all the pixels at fault, not a few.
    """
    problems, looks, tables = [], [], []
    colors: Dict[RGBA, str] = {}
    for name, frames, loop in art:
        many = len(frames) > 1
        soft: Dict[Point, List[int]] = {}
        lone: Dict[Point, List[int]] = {}
        holes: Dict[Point, List[int]] = {}
        cut: Dict[str, List[int]] = {}
        empty, scales, faded = [], [], []
        for number, (image, _) in enumerate(frames):
            used = image.colors()
            if not used:
                empty.append(number)
                continue
            place = f"{name}, frame {number}" if many else name
            for color, (x, y) in used.items():
                colors.setdefault(color, f"{place}, at ({x}, {y})")
            partly = [(x, y) for y, row in enumerate(image.rows) for x, c in enumerate(row)
                      if 0 < c[3] < 255]
            for found, spots in ((soft, partly), (lone, _lone(image)), (holes, _holes(image))):
                for spot in spots:
                    found.setdefault(spot, []).append(number)
            if len(used) > 2:
                scales.append(_scale(image))
            sides = {"left": [row[0] for row in image.rows],
                     "right": [row[-1] for row in image.rows], "top": image.rows[0]}
            for side, edge in sides.items():
                if any(c[3] for c in edge) and not all(c[3] for c in edge):
                    cut.setdefault(side, []).append(number)
            if background and any(not c[3] for row in image.rows for c in row):
                faded.append((*_faded(image, background), number))
        if soft:
            problems.append(f"{name}: {len(soft)} pixels are partly transparent"
                            + _spots(soft, many, every))
        if empty:
            looks.append(f"{name}: nothing is drawn"
                         + (f" in frames {_runs(empty)}" if many else ""))
        scale = math.gcd(*scales) if scales else 1
        if scale > 1:
            looks.append(f"{name}: every edge falls on a multiple of {scale} pixels. If the art "
                         f"was saved at {scale} times its size, export it at 1×")
        if faded and max(faded)[0] > 0.2:
            share, (left, top, right, bottom), number = max(faded)
            looks.append(f"{name}: the area at x {left}–{right}, y {top}–{bottom}"
                         + (f" in frame {number}" if many else "") + " fades into "
                         f"{to_hex(background)}. It is {share:.0%} of the art, and nothing in it "
                         "or beside it reaches a contrast of 3:1")
        if cut and not tiles:
            where = [side + (f" in frames {_runs(at)}" if many else "")
                     for side, at in cut.items()]
            looks.append(f"{name}: the art touches the edge of its frame, so check that nothing is "
                         f"cut off: {'; '.join(where)}")
        if lone:
            looks.append(f"{name}: lone pixels, with no neighbor of their color"
                         + _spots(lone, many, every))
        if holes:
            looks.append(f"{name}: holes of one pixel, where the background shows through"
                         + _spots(holes, many, every))
        if len(frames) > 1:
            looks += _motion(name, frames, loop, tables)
            share = _flashing(frames, loop, background or DARK)
            if share > 0.25:
                looks.append(f"{name}: {share:.0%} of the frame flashes more than three times a "
                             "second, which can cause seizures if it covers much of the screen")
    if palette:
        allowed = {color[:3] for color in palette}
        for color, place in colors.items():
            if color[:3] not in allowed:
                problems.append(f"{to_hex(color)} isn't in the palette: {place}")
    if most and len(colors) > most:
        problems.append(f"{len(colors)} colors are used, and the limit is {most}")
    known = list(colors)
    for i, color in enumerate(known):
        for other in known[i + 1:]:
            if _distance(color, other) < 0.03:
                looks.append(f"{to_hex(color)} and {to_hex(other)} look nearly the same: "
                             f"{colors[other]}")
    return problems, looks, tables


def _motion(name: str, frames: List[Tuple[Image, int]], loop: bool, tables: List[str]) -> List[str]:
    """Measure how the art moves from frame to frame, and return what looks wrong."""
    looks, rows = [], []
    for number, (image, ms) in enumerate(frames):
        solid = [(x, y) for y, row in enumerate(image.rows) for x, c in enumerate(row) if c[3]]
        before = frames[number - 1][0]
        changed = sum(a != b for one, two in zip(image.rows, before.rows) for a, b in zip(one, two))
        heights = [y for _, y in solid] or [0]
        rows.append((ms, min(heights), max(heights),
                     sum(x for x, _ in solid) / max(1, len(solid)), len(solid), changed))
    tables.append(f"{name}: {len(frames)} frames, {sum(row[0] for row in rows)} ms, "
                  f"{'loops' if loop else 'plays once'}\n"
                  "  frame    ms   top  bottom  center x  pixels  changed from the frame before")
    for i, (ms, top, bottom, center, area, changed) in enumerate(rows):
        tables[-1] += f"\n  {i:5}{ms:6}{top:6}{bottom:8}{center:10.1f}{area:8}{changed:9}"
        if i and not changed:
            looks.append(f"{name}: frame {i} repeats frame {i - 1}: show that one longer instead")
    if loop and len(rows) > 2 and not rows[0][5]:
        looks.append(f"{name}: the last frame repeats the first, so the loop stops there for a "
                     "moment: leave the last one out")
    jumps = [i for i in range(1, len(rows)) if rows[i][4] and rows[i - 1][4]
             and not 0.8 <= rows[i][4] / rows[i - 1][4] <= 1.25]
    if jumps:
        looks.append(f"{name}: the art grows or shrinks by more than a fifth at frames "
                     f"{', '.join(map(str, jumps))}: check that nothing changes size by accident")
    bottoms = [row[2] for row in rows if row[4]]
    if bottoms and max(bottoms) != min(bottoms):
        looks.append(f"{name}: the lowest pixel moves between rows {min(bottoms)} and "
                     f"{max(bottoms)}: feet stay on one row unless they leave the ground")
    steps = [row[5] for row in rows]
    if loop and len(steps) > 2 and steps[0] > 1.5 * max(steps[1:]):
        looks.append(f"{name}: the loop jumps, because {steps[0]} pixels change from the last "
                     f"frame to the first and at most {max(steps[1:])} change between the others")
    return looks


def seams(image: Image) -> List[str]:
    """Say where a tile's opposite edges meet more sharply than any two lines inside it do."""
    looks = []
    for sides, lines in (("left and right", list(zip(*image.rows))),
                         ("top and bottom", image.rows)):
        steps = [sum(_distance(a, b) for a, b in zip(lines[i - 1], line)) / len(line)
                 for i, line in enumerate(lines)]
        if steps[0] > max(steps[1:], default=steps[0]):
            looks.append(f"the {sides} edges meet in a visible seam: the colors change by "
                         f"{steps[0]:.3f} there, and by at most {max(steps[1:]):.3f} inside "
                         "the tile")
    return looks


def describe_palette(colors: List[RGBA]) -> Tuple[Picture, List[str]]:
    """Draw the palette three ways, and measure each color the way people see it."""
    lines, size = [], max(16, min(64, (LIMIT - 24) // len(colors)))
    for i, color in enumerate(colors):
        light, a, b = oklab(color)
        chroma, hue = math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
        lines.append(f"{i:3}  {to_hex(color)}  lightness {light:4.0%}  colorfulness {chroma:.2f}  "
                     + (f"hue {hue:3.0f}°" if chroma >= 0.02 else "gray"))
    for i, color in enumerate(colors):
        for j, other in enumerate(colors[i + 1:], i + 1):
            seen = _distance(red_green_blind(color), red_green_blind(other))
            if _distance(color, other) < 0.03:
                lines.append(f"look: {i} and {j} look nearly the same")
            elif seen < 0.04 < 0.1 < _distance(color, other):
                lines.append(f"look: {i} and {j} look the same with red-green color blindness")
    page = Picture(24 + size * len(colors), 36 + size * 3, PAGE)
    for i, color in enumerate(colors):
        page.write(i, 12 + i * size, 8)
        for j, shown in enumerate((color, gray(color), red_green_blind(color))):
            page.rect(12 + i * size, 24 + j * size, size, size, shown)
    return page, lines


def godot_tiles(tiles: List[dict], texture: str) -> str:
    """A tile sheet as a Godot 4 TileSet, with a terrain if its tiles list their neighbors."""
    sides = ("top_side", "top_right_corner", "right_side", "bottom_right_corner", "bottom_side",
             "bottom_left_corner", "left_side", "top_left_corner")
    width, height = tiles[0]["frame"]["w"], tiles[0]["frame"]["h"]
    size, terrain = f"Vector2i({width}, {height})", "neighbors" in tiles[0]
    out = ['[gd_resource type="TileSet" format=3]', "",
           f'[ext_resource type="Texture2D" path="{texture}" id="1"]', "",
           '[sub_resource type="TileSetAtlasSource" id="1"]', 'texture = ExtResource("1")',
           f"texture_region_size = {size}"]
    for tile in tiles:
        at = f'{tile["frame"]["x"] // width}:{tile["frame"]["y"] // height}/0'
        out.append(f"{at} = 0")
        if terrain:
            out += [f"{at}/terrain_set = 0", f"{at}/terrain = 0"]
            out += [f"{at}/terrains_peering_bit/{side} = 0" for i, side in enumerate(sides)
                    if tile["neighbors"] >> i & 1]
    out += ["", "[resource]", f"tile_size = {size}"]
    if terrain:
        out += ["terrain_set_0/mode = 0", 'terrain_set_0/terrain_0/name = "Ground"',
                "terrain_set_0/terrain_0/color = Color(0.3, 0.7, 0.4, 1)"]
    return "\n".join([*out, 'sources/0 = SubResource("1")', ""])


def godot_resource(listing: Union[str, Path], texture: str) -> str:
    """The sheet as a Godot 4 resource: SpriteFrames for animations, or a TileSet for tiles."""
    data = _listing(Path(listing))
    if data.get("tiles"):
        return godot_tiles(data["tiles"], texture)
    entries = data.get("frames", {})
    entries = list(entries.values()) if isinstance(entries, dict) else entries
    tags = data.get("meta", {}).get("frameTags")
    if not entries or not tags:
        raise PixelArtError(f"{listing} has no animations: export frames and tags")
    out = ['[gd_resource type="SpriteFrames" format=3]', "",
           f'[ext_resource type="Texture2D" path="{texture}" id="1"]', ""]
    for i, entry in enumerate(entries):
        box, spot, size = entry["frame"], entry["spriteSourceSize"], entry["sourceSize"]
        out += [f'[sub_resource type="AtlasTexture" id="{i}"]', 'atlas = ExtResource("1")',
                f'region = Rect2({box["x"]}, {box["y"]}, {box["w"]}, {box["h"]})']
        if entry.get("trimmed"):
            out.append(f'margin = Rect2({spot["x"]}, {spot["y"]}, {size["w"] - box["w"]}, '
                       f'{size["h"] - box["h"]})')
        out.append("")
    animations = []
    for tag in tags:
        # At 10 frames a second, a frame of 100 ms has a duration of 1.0.
        frames = ", ".join(f'{{"duration": {entries[i]["duration"] / 100}, '
                           f'"texture": SubResource("{i}")}}' for i in _played(tag))
        endless = tag["to"] > tag["from"] and not int(tag.get("repeat") or 0)
        loop = "true" if endless else "false"
        animations.append(f'{{"frames": [{frames}], "loop": {loop}, "name": &"{tag["name"]}", '
                          '"speed": 10.0}')
    return "\n".join([*out, "[resource]", f"animations = [{', '.join(animations)}]", ""])


# --- Command line -------------------------------------------------------------------------------


def _write_resource(path: Path, text: str) -> None:
    """Write a Godot resource, but never over one that someone changed.

    Its last line is a comment with a hash of the rest. Godot leaves comments out when it saves.
    """
    mark = "; pixel_art.py wrote this. Hash: "
    if path.exists():
        body, _, digest = path.read_text(encoding="utf-8").rpartition(mark)
        if digest.strip() != _digest(body.encode()):
            raise PixelArtError(
                f"{path} was changed or made by something else. If each frame or tile kept its "
                "place in the sheet, it needs no update. Otherwise, write a new file with -o")
    path.write_text(f"{text}{mark}{_digest(text.encode())}\n", encoding="utf-8")


def _api() -> str:
    """List what a drawing script can call, with each explanation in full."""
    lines = []

    def add(name: str, thing: Callable, indent: str = "") -> None:
        asks = [str(part).split(":")[0].split("=")[0].strip()
                + (f"={part.default!r}" if part.default is not part.empty else "")
                for part in inspect.signature(thing).parameters.values() if part.name != "self"]
        about = (inspect.getdoc(thing) or "").splitlines()
        lines.append(f"{indent}{name}({', '.join(asks)})")
        lines.extend(f"{indent}    {line}" if line else "" for line in about)

    for kind in (Palette, Canvas, Sprite):
        add(kind.__name__, kind)
        for name, method in vars(kind).items():
            if not name.startswith("_") and not isinstance(method, property):
                add(f".{name}", getattr(kind, name), "  ")
    for function in (curve, joint, knee, blob_tiles, tile_map, save_tiles):
        add(function.__name__, function)
    return "\n".join(lines)


def _size(text: str) -> Tuple[int, int]:
    try:
        width, height = (int(part) for part in text.lower().split("x"))
    except ValueError:
        width = height = 0
    if min(width, height) < 1:
        raise argparse.ArgumentTypeError(f'"{text}" is not a size such as 32x32')
    return width, height


def _color(text: str) -> RGBA:
    try:
        return parse_color(text)
    except PixelArtError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def _range(text: str) -> Tuple[int, int]:
    first, dash, last = text.partition("-")
    last = last if dash else first
    if not (first.isdigit() and last.isdigit() and int(first) <= int(last)):
        raise argparse.ArgumentTypeError(f"{text} isn't a frame, such as 3, or a few, such as 2-5")
    return int(first), int(last)


def _count(text: str) -> int:
    if not text.isdigit() or int(text) < 1:
        raise argparse.ArgumentTypeError(f'"{text}" is not a whole number from 1 up')
    return int(text)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="pixel_art.py", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def command(name: str, about: str, files: str = "1",
                output: bool = True) -> argparse.ArgumentParser:
        sub = commands.add_parser(name, help=about, description=about)
        sub.add_argument("files", nargs=files if files != "1" else 1, type=Path, metavar="file")
        if output:
            sub.add_argument("-o", "--output", type=Path, required=True, help="the file to write")
        return sub

    sub = command("review", "Draw a page to judge one PNG by, or to compare several.", "+")
    sub.add_argument("--cell", type=_size, help="cut the sheet into cells, such as 32x32")
    sub.add_argument("--animation", help="show only this animation")
    sub.add_argument("--frames", type=_range, help="show only these frames of it, such as 2-5")
    sub.add_argument("--background", type=_color, default=MID, help="the color behind the art")
    sub = command("check", "Report faults that a script can find.", "+", output=False)
    sub.add_argument("--cell", type=_size, help="cut the sheet into cells, such as 32x32")
    sub.add_argument("--palette", type=Path, help="a .hex, .gpl, or .png file of allowed colors")
    sub.add_argument("--max-colors", type=_count, help="the most colors one file may use")
    sub.add_argument("--background", type=_color, help="a color the art must stand out from")
    sub.add_argument("--all", action="store_true", help="list every pixel at fault, not only six")
    sub = command("tile", "Repeat a tile, and look for a seam.")
    sub.add_argument("--repeat", type=_count, default=4, help="tiles on each side (4 by default)")
    command("palette", "Measure the colors of a .hex, .gpl, or .png file.")
    sub = command("godot", "Turn a sheet's JSON file into a Godot 4 SpriteFrames or TileSet.",
                  output=False)
    sub.add_argument("--texture", required=True, help="the sheet's path in Godot, res://...")
    sub.add_argument("-o", "--output", type=Path,
                     help="the .tres file (beside the JSON by default)")
    commands.add_parser("api", help="List what a drawing script can call.")

    options = parser.parse_args()
    try:
        return _run(options)
    except (PixelArtError, OSError, KeyError, ValueError) as error:
        reason = f"missing {error}" if isinstance(error, KeyError) else error
        print(f"pixel_art.py: {reason}", file=sys.stderr)
        return 2


def _run(options: argparse.Namespace) -> int:
    if options.command == "api":
        print(_api())
        return 0
    first = options.files[0]
    if options.command == "review" and len(options.files) > 1:
        if options.animation or options.frames:
            raise PixelArtError("--animation and --frames show one file: name only one")
        art = [load_art(file, options.cell)[0][1][0][0] for file in options.files]
        page = line_up(art, options.background)
        lines = [f"{i}: {file.stem}" for i, file in enumerate(options.files)]
        lines.append("Lines: on the background, on a dark background, and as silhouettes")
    elif options.command == "review":
        art = load_art(first, options.cell)
        names = [name for name, _, _ in art]
        if options.animation:
            art = [animation for animation in art if animation[0] == options.animation]
            if not art:
                raise PixelArtError(
                    f"{first} has no {options.animation}: it has {', '.join(names)}")
        if options.frames and len(art) > 1:
            raise PixelArtError(f"--frames also needs --animation: {', '.join(names)}")
        if options.frames and options.frames[1] >= len(art[0][1]):
            raise PixelArtError(f"the frames of {art[0][0]} are {_runs(range(len(art[0][1])))}")
        page, lines = review(art, options.background, options.frames)
    elif options.command == "tile":
        listing = first.with_suffix(".json")
        if listing.exists() and "tiles" in _listing(listing):
            raise PixelArtError(f"{first} holds a set of tiles: save the one that repeats by "
                                "itself, and use tile_map to see how the set meets")
        image, lines = load_art(first)[0][1][0][0], []
        many = Image(image.width * options.repeat, image.height * options.repeat,
                     [row * options.repeat for row in image.rows] * options.repeat)
        page, _ = _page(lambda zoom: [[View(many, zoom, MID, 1)]], 8)
        lines = [f"look: {line}" for line in seams(image)] or ["No seam stands out."]
    elif options.command == "palette":
        page, lines = describe_palette(load_palette(first))
        lines.append("Lines: the colors, in grays, and with red-green color blindness")
    elif options.command == "godot":
        path = options.output or first.with_suffix(".tres")
        _write_resource(path, godot_resource(first, options.texture))
        print(f"Wrote {path}")
        return 0
    else:
        return _check_files(options)
    if options.output.resolve() in [file.resolve() for file in options.files]:
        raise PixelArtError(f"this would replace {options.output}: choose another name after -o")
    _write_png(options.output, page.png())
    print("\n".join([*lines, f"Wrote {options.output}"]))
    return 0


def _check_files(options: argparse.Namespace) -> int:
    palette, failed = load_palette(options.palette) if options.palette else None, 0
    for file in options.files:
        art = load_art(file, options.cell)
        listing = file.with_suffix(".json")
        tiles = listing.exists() and "tiles" in _listing(listing)
        problems, looks, tables = check(art, palette, options.max_colors, options.background,
                                        tiles, options.all)
        still, count = art[0][1][0][0], sum(len(frames) for _, frames, _ in art)
        colors = {color for _, frames, _ in art for image, _ in frames for color in image.colors()}
        print(f"{file}: {count} {'frame' if count == 1 else 'frames'} of "
              f"{still.width}×{still.height}, "
              f"{len(colors)} {'color' if len(colors) == 1 else 'colors'}")
        print("\n".join([*(f"  problem: {line}" for line in problems),
                         *(f"  look: {line}" for line in looks), *tables]) or "  nothing to report")
        failed += len(problems)
    print(f"{failed} {'problem' if failed == 1 else 'problems'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
