"""Acceptance tests for PY101's Project 2: does the tool meet the specification in the brief?

Copy this file, unchanged, into the top folder of your project, next to readings.py and
weathersum.py, and run `python -m pytest`. These tests check only what the specification fixes.
They are not enough on their own: write your own tests too, as the brief asks.
"""

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from readings import format_json, format_table, in_range, parse_row, read_readings, summarize

TOOL = Path(__file__).parent / "weathersum.py"
HEADER = "station,date,temp_c,rain_mm\n"
GOOD = (
    HEADER
    + "Hilltop,2026-11-02,4.0,2.5\n"
    + "Harbor,2026-11-02,8.5,0.0\n"
    + "Hilltop,2026-11-03,6.0,1.0\n"
    + "Harbor,2026-11-03,11.0,0.4\n"
    + "Harbor,2026-11-04,6.5,0.0\n"
)


def run_tool(*args):
    """Run weathersum.py with args, and return its exit status, output, and error output."""
    result = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


@pytest.fixture
def good_file(tmp_path):
    """Return the path of a file of five good readings from two stations."""
    path = tmp_path / "good.csv"
    path.write_text(GOOD, encoding="utf-8")
    return path


@pytest.fixture
def readings():
    """Return the readings in GOOD, as parse_row returns them."""
    return [
        {"station": "Hilltop", "date": date(2026, 11, 2), "temp_c": 4.0, "rain_mm": 2.5},
        {"station": "Harbor", "date": date(2026, 11, 2), "temp_c": 8.5, "rain_mm": 0.0},
        {"station": "Hilltop", "date": date(2026, 11, 3), "temp_c": 6.0, "rain_mm": 1.0},
        {"station": "Harbor", "date": date(2026, 11, 3), "temp_c": 11.0, "rain_mm": 0.4},
        {"station": "Harbor", "date": date(2026, 11, 4), "temp_c": 6.5, "rain_mm": 0.0},
    ]


# parse_row


def test_parse_row_converts_each_field():
    assert parse_row(["Harbor", "2026-11-02", "8.5", "0.0"]) == {
        "station": "Harbor", "date": date(2026, 11, 2), "temp_c": 8.5, "rain_mm": 0.0,
    }


def test_parse_row_strips_spaces_around_fields():
    reading = parse_row([" Harbor ", " 2026-11-02", "-3.5 ", " 12 "])
    assert reading == {
        "station": "Harbor", "date": date(2026, 11, 2), "temp_c": -3.5, "rain_mm": 12.0,
    }


@pytest.mark.parametrize(
    "fields, column",
    [
        (["Harbor", "2026-11-02", "8.5"], "fields"),
        (["Harbor", "2026-11-02", "8.5", "0.0", "extra"], "fields"),
        (["", "2026-11-02", "8.5", "0.0"], "station"),
        (["Harbor", "2026-11-31", "8.5", "0.0"], "date"),
        (["Harbor", "2026-11-02", "warm", "0.0"], "temp_c"),
        (["Harbor", "2026-11-02", "75", "0.0"], "temp_c"),
        (["Harbor", "2026-11-02", "8.5", "-1.2"], "rain_mm"),
    ],
)
def test_parse_row_rejects_a_bad_row_and_names_the_column(fields, column):
    with pytest.raises(ValueError, match=column):
        parse_row(fields)


# read_readings


def test_read_readings_reads_every_good_row(good_file, readings):
    assert read_readings(good_file) == (readings, [])


def test_read_readings_reports_bad_rows_by_line_number(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text(
        HEADER + "Harbor,2026-11-02,8.5,0.0\n" + "Harbor,2026-11-03,warm,0.0\n"
        + "Hilltop,2026-11-03,4.0,1.0\n" + "Hilltop,2026-11-04,5.5\n",
        encoding="utf-8",
    )
    found, problems = read_readings(path)
    assert [reading["temp_c"] for reading in found] == [8.5, 4.0]
    assert len(problems) == 2
    assert problems[0].startswith("line 3: ") and "temp_c" in problems[0]
    assert problems[1].startswith("line 5: ") and "fields" in problems[1]


def test_read_readings_rejects_a_file_without_the_header(tmp_path):
    path = tmp_path / "no_header.csv"
    path.write_text("Harbor,2026-11-02,8.5,0.0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_readings(path)


# in_range


@pytest.mark.parametrize(
    "start, end, days",
    [
        (None, None, [2, 2, 3, 3, 4]),
        (date(2026, 11, 3), None, [3, 3, 4]),
        (None, date(2026, 11, 3), [2, 2, 3, 3]),
        (date(2026, 11, 3), date(2026, 11, 3), [3, 3]),
        (date(2026, 12, 1), None, []),
    ],
)
def test_in_range_keeps_the_readings_from_start_to_end_inclusive(readings, start, end, days):
    assert [reading["date"].day for reading in in_range(readings, start, end)] == days


# summarize, format_table, and format_json


def test_summarize_gives_each_station_its_summary(readings):
    assert summarize(readings) == {
        "Hilltop": {
            "readings": 2, "min_temp_c": 4.0, "max_temp_c": 6.0, "mean_temp_c": 5.0,
            "total_rain_mm": pytest.approx(3.5),
        },
        "Harbor": {
            "readings": 3, "min_temp_c": 6.5, "max_temp_c": 11.0,
            "mean_temp_c": pytest.approx(26 / 3), "total_rain_mm": pytest.approx(0.4),
        },
    }


def test_summarize_of_no_readings_is_empty():
    assert summarize([]) == {}


def test_format_table_has_a_header_then_one_line_per_station_by_name(readings):
    lines = format_table(summarize(readings)).splitlines()
    assert len(lines) == 3
    assert lines[0].split()[0] == "Station"
    assert lines[1].split() == ["Harbor", "3", "6.5", "11.0", "8.7", "0.4"]
    assert lines[2].split() == ["Hilltop", "2", "4.0", "6.0", "5.0", "3.5"]


def test_format_json_rounds_to_one_decimal_place(readings):
    assert json.loads(format_json(summarize(readings))) == {
        "Harbor": {
            "readings": 3, "min_temp_c": 6.5, "max_temp_c": 11.0, "mean_temp_c": 8.7,
            "total_rain_mm": 0.4,
        },
        "Hilltop": {
            "readings": 2, "min_temp_c": 4.0, "max_temp_c": 6.0, "mean_temp_c": 5.0,
            "total_rain_mm": 3.5,
        },
    }


# The command line


def test_tool_prints_a_table_by_default(good_file):
    status, out, err = run_tool(str(good_file))
    assert (status, err) == (0, "")
    assert [line.split()[0] for line in out.splitlines()] == ["Station", "Harbor", "Hilltop"]


def test_tool_prints_json_and_applies_the_date_range(good_file):
    status, out, err = run_tool(str(good_file), "--format", "json", "--from", "2026-11-03",
                                "--to", "2026-11-03")
    assert (status, err) == (0, "")
    summary = json.loads(out)
    assert summary["Harbor"]["readings"] == 1
    assert summary["Hilltop"]["readings"] == 1


def test_tool_summarizes_good_rows_and_reports_bad_ones(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text(GOOD + "Harbor,2026-11-05,9.0\n", encoding="utf-8")
    status, out, err = run_tool(str(path))
    assert status == 1
    assert out.splitlines()[1].split()[:2] == ["Harbor", "3"]
    assert err.startswith("line 7: ")


def test_tool_reports_a_missing_file_without_a_traceback(tmp_path):
    status, out, err = run_tool(str(tmp_path / "missing.csv"))
    assert status == 1
    assert err.startswith("error:")
    assert "Traceback" not in err


@pytest.mark.parametrize(
    "args",
    [
        ["--from", "2026-11-31"],
        ["--to", "yesterday"],
        ["--from", "2026-11-04", "--to", "2026-11-03"],
        ["--format", "yaml"],
    ],
)
def test_tool_rejects_a_bad_option_with_status_2(good_file, args):
    status, out, err = run_tool(str(good_file), *args)
    assert status == 2
    assert "error" in err
