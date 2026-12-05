"""Tests for readings.py: parsing, reading, choosing, and summarizing readings."""

import json
from datetime import date

import pytest

from readings import format_json, format_table, in_range, parse_row, read_readings, summarize

HEADER = "station,date,temp_c,rain_mm\n"


def reading(station, day, temp, rain=0.0):
    """Return a reading dated day November 2026."""
    return {"station": station, "date": date(2026, 11, day), "temp_c": temp, "rain_mm": rain}


@pytest.fixture
def week():
    """Return readings from two stations, not in order, where Hilltop has the most rain."""
    return [
        reading("Hilltop", 3, -1.5, 4.0),
        reading("Harbor", 2, 6.0),
        reading("Harbor", 3, 9.5, 0.4),
        reading("Hilltop", 2, 2.0, 1.2),
        reading("Harbor", 4, 7.0),
    ]


# parse_row


@pytest.mark.parametrize(
    "fields, expected",
    [
        (["Harbor", "2026-11-02", "8.5", "0.0"], reading("Harbor", 2, 8.5)),
        (["Hilltop", "2026-11-02", "-12", "3"], reading("Hilltop", 2, -12.0, 3.0)),
        ([" Harbor", "2026-11-02 ", " 8.5 ", "0.0 "], reading("Harbor", 2, 8.5)),
        (["Harbor", "2026-11-02", "-90", "2000"], reading("Harbor", 2, -90.0, 2000.0)),
        (["Harbor", "2026-11-02", "60", "0"], reading("Harbor", 2, 60.0)),
    ],
)
def test_parse_row_of_a_good_row(fields, expected):
    assert parse_row(fields) == expected


@pytest.mark.parametrize(
    "fields, column",
    [
        (["Harbor", "2026-11-02", "8.5"], "fields"),
        ([" ", "2026-11-02", "8.5", "0.0"], "station"),
        (["Harbor", "02/11/2026", "8.5", "0.0"], "date"),
        (["Harbor", "2026-11-02", "eight", "0.0"], "temp_c"),
        (["Harbor", "2026-11-02", "nan", "0.0"], "temp_c"),
        (["Harbor", "2026-11-02", "-90.5", "0.0"], "temp_c"),
        (["Harbor", "2026-11-02", "8.5", "-0.5"], "rain_mm"),
        (["Harbor", "2026-11-02", "8.5", "inf"], "rain_mm"),
    ],
)
def test_parse_row_of_a_bad_row(fields, column):
    with pytest.raises(ValueError, match=column):
        parse_row(fields)


# read_readings


def test_read_readings_skips_empty_lines_and_numbers_problems_by_line(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text(HEADER + "Harbor,2026-11-02,6.0,0.0\n\nHarbor,2026-11-03,warm,0.0\n",
                    encoding="utf-8")
    found, problems = read_readings(path)
    assert found == [reading("Harbor", 2, 6.0)]
    assert len(problems) == 1
    assert problems[0].startswith("line 4: temp_c")


def test_read_readings_of_an_empty_file_raises(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="header"):
        read_readings(path)


def test_read_readings_of_a_file_that_is_not_utf8_raises(tmp_path):
    path = tmp_path / "latin1.csv"
    path.write_bytes((HEADER + "Zürich,2026-11-02,8.5,0.0\n").encode("latin-1"))
    with pytest.raises(UnicodeDecodeError):
        read_readings(path)


# in_range


@pytest.mark.parametrize(
    "start, end, expected_days",
    [
        (date(2026, 11, 3), date(2026, 11, 4), [3, 3, 4]),
        (date(2026, 11, 4), None, [4]),
        (None, date(2026, 11, 2), [2, 2]),
        (date(2026, 11, 5), date(2026, 11, 9), []),
    ],
)
def test_in_range_includes_both_ends(week, start, end, expected_days):
    assert sorted(found["date"].day for found in in_range(week, start, end)) == expected_days


# summarize


def test_summarize(week):
    summary = summarize(week)
    assert summary["Harbor"] == {
        "readings": 3, "min_temp_c": 6.0, "max_temp_c": 9.5,
        "mean_temp_c": pytest.approx(7.5), "total_rain_mm": pytest.approx(0.4),
    }
    assert summary["Hilltop"] == {
        "readings": 2, "min_temp_c": -1.5, "max_temp_c": 2.0,
        "mean_temp_c": pytest.approx(0.25), "total_rain_mm": pytest.approx(5.2),
    }


def test_summarize_when_every_temperature_is_above_zero():
    assert summarize([reading("Harbor", 2, 6.0), reading("Harbor", 3, 9.5)])["Harbor"][
        "min_temp_c"] == 6.0


# format_table and format_json


def test_format_table_lists_stations_by_name(week):
    lines = format_table(summarize(week)).splitlines()
    assert lines[0].startswith("Station")
    assert lines[1].split() == ["Harbor", "3", "6.0", "9.5", "7.5", "0.4"]
    assert lines[2].split() == ["Hilltop", "2", "-1.5", "2.0", "0.2", "5.2"]


def test_format_json(week):
    summary = json.loads(format_json(summarize(week)))
    assert list(summary) == ["Harbor", "Hilltop"]
    assert summary["Hilltop"] == {
        "readings": 2, "min_temp_c": -1.5, "max_temp_c": 2.0, "mean_temp_c": 0.2,
        "total_rain_mm": 5.2,
    }
