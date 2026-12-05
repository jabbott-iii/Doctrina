"""Read weather-station readings from a CSV file, and summarize them by station."""

import csv
import json
from datetime import date

HEADER = ["station", "date", "temp_c", "rain_mm"]
LOWEST_TEMP = -90.0
HIGHEST_TEMP = 60.0
MOST_RAIN = 2000.0


def parse_number(text, column, low, high):
    """Return text as a float from low to high, or raise ValueError naming the column."""
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{column} isn't a number: {text!r}")
    if not low <= value <= high:
        raise ValueError(f"{column} must be from {low} to {high}, not {text}")
    return value


def parse_row(fields):
    """Return a reading from a row's four fields, or raise ValueError saying what is wrong.

    A reading is a dictionary with the keys station, date, temp_c, and rain_mm.
    """
    if len(fields) != 4:
        raise ValueError(f"expected 4 fields, found {len(fields)}")
    station, day, temp, rain = [field.strip() for field in fields]
    if not station:
        raise ValueError("station is empty")
    try:
        when = date.fromisoformat(day)
    except ValueError:
        raise ValueError(f"date isn't a date such as 2026-11-02: {day!r}")
    return {
        "station": station,
        "date": when,
        "temp_c": parse_number(temp, "temp_c", LOWEST_TEMP, HIGHEST_TEMP),
        "rain_mm": parse_number(rain, "rain_mm", 0.0, MOST_RAIN),
    }


def read_readings(path):
    """Return the readings in a CSV file, and a list of problems with its rows.

    Each problem is a string such as "line 7: temp_c isn't a number: 'warm'", where the header is
    line 1. Empty lines are skipped. Raise ValueError if the first line isn't the header, and
    OSError if the file can't be read.
    """
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    if not rows or [name.strip() for name in rows[0]] != HEADER:
        raise ValueError(f"the first line must be the header {','.join(HEADER)}")
    readings = []
    problems = []
    for number, fields in enumerate(rows[1:], start=2):
        if not fields:
            continue
        try:
            readings.append(parse_row(fields))
        except ValueError as error:
            problems.append(f"line {number}: {error}")
    return readings, problems


def in_range(readings, start=None, end=None):
    """Return the readings dated from start to end, both included. None means no limit."""
    chosen = []
    for reading in readings:
        if start is not None and reading["date"] < start:
            continue
        if end is not None and reading["date"] > end:
            continue
        chosen.append(reading)
    return chosen


def summarize(readings):
    """Return a dictionary of each station's summary.

    Each summary is a dictionary with the keys readings (how many), min_temp_c, max_temp_c,
    mean_temp_c, and total_rain_mm.
    """
    by_station = {}
    for reading in readings:
        by_station.setdefault(reading["station"], []).append(reading)
    summary = {}
    for station, rows in by_station.items():
        temps = [row["temp_c"] for row in rows]
        summary[station] = {
            "readings": len(rows),
            "min_temp_c": min(temps),
            "max_temp_c": max(temps),
            "mean_temp_c": sum(temps) / len(temps),
            "total_rain_mm": sum(row["rain_mm"] for row in rows),
        }
    return summary


def format_table(summary):
    """Return the summary as a table, with a header and one line per station, sorted by name."""
    width = max([len("Station")] + [len(station) for station in summary])
    lines = [f"{'Station':<{width}}  Readings  Min °C  Max °C  Mean °C  Rain mm"]
    for station in sorted(summary):
        values = summary[station]
        lines.append(
            f"{station:<{width}}  {values['readings']:>8}  {values['min_temp_c']:>6.1f}"
            f"  {values['max_temp_c']:>6.1f}  {values['mean_temp_c']:>7.1f}"
            f"  {values['total_rain_mm']:>7.1f}"
        )
    return "\n".join(lines)


def format_json(summary):
    """Return the summary as JSON, with every temperature and total rounded to 0.1."""
    rounded = {}
    for station in sorted(summary):
        values = summary[station]
        rounded[station] = {
            "readings": values["readings"],
            "min_temp_c": round(values["min_temp_c"], 1),
            "max_temp_c": round(values["max_temp_c"], 1),
            "mean_temp_c": round(values["mean_temp_c"], 1),
            "total_rain_mm": round(values["total_rain_mm"], 1),
        }
    return json.dumps(rounded, indent=2)


def for_stations(readings, stations):
    """Return the readings from the named stations, in their order in readings."""
    return [reading for reading in readings if reading["station"] in stations]
