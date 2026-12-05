"""The reviewer's tests for PY101's Project 2: the parts of the specification that
test_acceptance.py leaves out.

tools/grade_project.py copies this file into a copy of the learner's project and runs it there.
Every test checks something the brief's specification states; none checks wording it leaves to
the learner.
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


def run_tool(*args):
    """Run weathersum.py with args, and return its exit status, output, and error output."""
    result = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


def write(tmp_path, text, name="data.csv"):
    """Write text to a file in tmp_path, and return the file's path."""
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def reading(station, day, temp, rain=0.0):
    """Return a reading dated day November 2026."""
    return {"station": station, "date": date(2026, 11, day), "temp_c": temp, "rain_mm": rain}


# parse_row: the limits, and values float accepts that the specification doesn't


@pytest.mark.parametrize(
    "temp, rain",
    [("-90", "0"), ("60", "0"), ("-90.0", "2000"), ("0", "2000.0"), ("1e1", "0.5")],
)
def test_parse_row_accepts_values_at_the_limits(temp, rain):
    found = parse_row(["Harbor", "2026-11-02", temp, rain])
    assert (found["temp_c"], found["rain_mm"]) == (float(temp), float(rain))


@pytest.mark.parametrize(
    "temp, rain, column",
    [
        ("-90.1", "0", "temp_c"),
        ("60.1", "0", "temp_c"),
        ("nan", "0", "temp_c"),
        ("inf", "0", "temp_c"),
        ("-inf", "0", "temp_c"),
        ("", "0", "temp_c"),
        ("8.5", "2000.1", "rain_mm"),
        ("8.5", "nan", "rain_mm"),
        ("8.5", "inf", "rain_mm"),
        ("8.5", "-0.1", "rain_mm"),
        ("8.5", "", "rain_mm"),
        ("8.5", "dry", "rain_mm"),
    ],
)
def test_parse_row_rejects_numbers_outside_the_limits(temp, rain, column):
    with pytest.raises(ValueError, match=column):
        parse_row(["Harbor", "2026-11-02", temp, rain])


@pytest.mark.parametrize(
    "fields, column",
    [
        ([], "fields"),
        (["   ", "2026-11-02", "8.5", "0.0"], "station"),
        (["Harbor", "", "8.5", "0.0"], "date"),
        (["Harbor", "yesterday", "8.5", "0.0"], "date"),
        (["Harbor", "2026-02-29", "8.5", "0.0"], "date"),
        (["Harbor", "2026-13-01", "8.5", "0.0"], "date"),
    ],
)
def test_parse_row_rejects_other_bad_fields(fields, column):
    with pytest.raises(ValueError, match=column):
        parse_row(fields)


def test_parse_row_keeps_spaces_inside_a_station_name():
    assert parse_row([" North Ridge ", "2026-11-02", "8.5", "0"])["station"] == "North Ridge"


# read_readings: the header, empty lines, line numbers, and the file


def test_read_readings_skips_empty_lines_but_counts_them(tmp_path):
    path = write(tmp_path, HEADER + "\nHarbor,2026-11-02,8.5,0.0\n\n\nHarbor,2026-11-03,x,0.0\n\n")
    found, problems = read_readings(path)
    assert found == [reading("Harbor", 2, 8.5)]
    assert len(problems) == 1 and problems[0].startswith("line 6: ")


def test_read_readings_lists_problems_in_file_order(tmp_path):
    path = write(tmp_path, HEADER + "A,2026-11-02,x,0\nB,2026-11-02,1,0,0\n,2026-11-02,1,0\n")
    problems = read_readings(path)[1]
    assert [problem.split(":")[0] for problem in problems] == ["line 2", "line 3", "line 4"]


def test_read_readings_accepts_spaces_around_header_names(tmp_path):
    path = write(tmp_path, " station , date,temp_c ,rain_mm\nHarbor,2026-11-02,8.5,0.0\n")
    assert read_readings(path) == ([reading("Harbor", 2, 8.5)], [])


def test_read_readings_accepts_a_path_given_as_a_string(tmp_path):
    path = write(tmp_path, HEADER + "Harbor,2026-11-02,8.5,0.0\n")
    assert read_readings(str(path)) == ([reading("Harbor", 2, 8.5)], [])


def test_read_readings_of_a_header_alone_is_empty(tmp_path):
    assert read_readings(write(tmp_path, HEADER)) == ([], [])


@pytest.mark.parametrize(
    "text",
    [
        "",
        "\n",
        "station,date,temp_c\n",
        "station,date,rain_mm,temp_c\n",
        "Station,Date,Temp_C,Rain_mm\n",
    ],
)
def test_read_readings_rejects_a_missing_or_wrong_header(tmp_path, text):
    with pytest.raises(ValueError):
        read_readings(write(tmp_path, text + "Harbor,2026-11-02,8.5,0.0\n"))


def test_read_readings_raises_oserror_for_a_missing_file(tmp_path):
    with pytest.raises(OSError):
        read_readings(tmp_path / "missing.csv")


# in_range and summarize


def test_in_range_leaves_its_argument_unchanged():
    readings = [reading("Harbor", 2, 8.5), reading("Harbor", 3, 9.5)]
    in_range(readings, date(2026, 11, 3), None)
    assert readings == [reading("Harbor", 2, 8.5), reading("Harbor", 3, 9.5)]


def test_in_range_keeps_the_readings_in_their_order():
    readings = [reading("B", 3, 1.0), reading("A", 2, 2.0), reading("C", 4, 3.0)]
    assert in_range(readings, date(2026, 11, 2), date(2026, 11, 3)) == readings[:2]


def test_summarize_of_temperatures_all_above_zero():
    summary = summarize([reading("Harbor", 2, 8.5), reading("Harbor", 3, 12.0)])
    assert summary["Harbor"]["min_temp_c"] == 8.5


def test_summarize_of_temperatures_all_below_zero():
    summary = summarize([reading("Hilltop", 2, -8.5), reading("Hilltop", 3, -2.0)])
    assert (summary["Hilltop"]["min_temp_c"], summary["Hilltop"]["max_temp_c"]) == (-8.5, -2.0)


def test_summarize_treats_station_names_as_different_if_case_differs():
    summary = summarize([reading("Harbor", 2, 8.5), reading("harbor", 2, 9.5)])
    assert sorted(summary) == ["Harbor", "harbor"]


def test_summarize_keeps_stations_apart():
    summary = summarize([reading("A", 2, 10.0, 1.0), reading("B", 2, 20.0, 2.0),
                         reading("A", 3, 30.0, 3.0)])
    assert summary["A"]["mean_temp_c"] == 20.0
    assert summary["A"]["total_rain_mm"] == 4.0
    assert summary["B"]["readings"] == 1


# format_table and format_json


def test_format_table_sorts_stations_by_name_and_keeps_spaces_in_names():
    summary = summarize([reading("Riverside", 2, 7.0), reading("North Ridge", 2, 3.04, 1.25),
                         reading("Airport", 2, 9.0)])
    lines = format_table(summary).splitlines()
    assert [line.rsplit(maxsplit=5)[0] for line in lines[1:]] == ["Airport", "North Ridge",
                                                                  "Riverside"]
    assert lines[2].rsplit(maxsplit=5)[1:] == ["1", "3.0", "3.0", "3.0", "1.2"]


def test_format_table_of_no_stations_is_the_header_alone():
    assert len(format_table({}).splitlines()) == 1


def test_format_json_of_no_stations_is_an_empty_object():
    assert json.loads(format_json({})) == {}


def test_format_json_gives_readings_as_a_whole_number():
    summary = json.loads(format_json(summarize([reading("Harbor", 2, 8.5)])))
    assert summary["Harbor"]["readings"] == 1 and isinstance(summary["Harbor"]["readings"], int)


def test_format_json_rounds_every_number():
    summary = summarize([reading("A", 2, 1.04, 0.33), reading("A", 3, 2.96, 0.33)])
    assert json.loads(format_json(summary))["A"] == {
        "readings": 2, "min_temp_c": 1.0, "max_temp_c": 3.0, "mean_temp_c": 2.0,
        "total_rain_mm": 0.7,
    }


# The command line


def test_tool_sends_problems_to_error_output_only(tmp_path):
    path = write(tmp_path, HEADER + "Harbor,2026-11-02,8.5,0.0\nHarbor,2026-11-03,x,0.0\n")
    status, out, err = run_tool(str(path))
    assert status == 1
    assert "line 3" not in out
    assert err.splitlines() == [line for line in err.splitlines() if line.startswith("line 3: ")]
    assert len(err.splitlines()) == 1


def test_tool_reports_bad_rows_outside_the_date_range(tmp_path):
    path = write(tmp_path, HEADER + "Harbor,2026-11-02,8.5,0.0\nHarbor,2026-10-01,x,0.0\n")
    status, out, err = run_tool(str(path), "--from", "2026-11-01")
    assert status == 1
    assert err.startswith("line 3: ")


def test_tool_with_no_readings_in_the_range_succeeds(tmp_path):
    path = write(tmp_path, HEADER + "Harbor,2026-11-02,8.5,0.0\n")
    status, out, err = run_tool(str(path), "--from", "2026-12-01", "--format", "json")
    assert (status, json.loads(out), err) == (0, {}, "")


def test_tool_accepts_from_equal_to_to(tmp_path):
    path = write(tmp_path, HEADER + "Harbor,2026-11-02,8.5,0.0\n")
    status, out, err = run_tool(str(path), "--from", "2026-11-02", "--to", "2026-11-02")
    assert (status, err) == (0, "")


@pytest.mark.parametrize(
    "make",
    [
        lambda tmp_path: tmp_path,
        lambda tmp_path: write(tmp_path, "station,date\nHarbor,2026-11-02\n"),
        lambda tmp_path: write(tmp_path, ""),
    ],
    ids=["a folder", "a wrong header", "an empty file"],
)
def test_tool_reports_a_file_it_cannot_use_without_a_traceback(tmp_path, make):
    status, out, err = run_tool(str(make(tmp_path)))
    assert status == 1
    assert err.startswith("error:")
    assert "Traceback" not in err


def test_tool_reports_a_file_that_is_not_utf8_without_a_traceback(tmp_path):
    path = tmp_path / "latin1.csv"
    path.write_bytes((HEADER + "Zürich,2026-11-02,8.5,0.0\n").encode("latin-1"))
    status, out, err = run_tool(str(path))
    assert status == 1
    assert err.startswith("error:")
    assert "Traceback" not in err


def test_tool_help_names_every_specified_option():
    status, out, err = run_tool("--help")
    assert status == 0
    for option in ["--from", "--to", "--format"]:
        assert option in out


def test_tool_without_a_path_stops_with_status_2():
    status, out, err = run_tool()
    assert status == 2
