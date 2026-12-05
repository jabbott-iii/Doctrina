"""Tests for weathersum.py, run as a program: its output, error output, and exit status."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).parent / "weathersum.py"
DATA = (
    "station,date,temp_c,rain_mm\n"
    "Hilltop,2026-10-31,1.0,0.0\n"
    "Harbor,2026-11-01,8.0,2.0\n"
    "Hilltop,2026-11-01,3.0,5.0\n"
    "Harbor,2026-11-02,10.0,0.0\n"
)


def run(*args):
    """Run weathersum.py with args, and return its exit status, output, and error output."""
    result = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


@pytest.fixture
def data(tmp_path):
    """Return the path of a file holding DATA."""
    path = tmp_path / "data.csv"
    path.write_text(DATA, encoding="utf-8")
    return path


def test_table_of_every_reading(data):
    status, out, err = run(str(data))
    assert (status, err) == (0, "")
    assert out.splitlines()[1:] == [
        "Harbor          2     8.0    10.0      9.0      2.0",
        "Hilltop         2     1.0     3.0      2.0      5.0",
    ]


def test_json_from_a_date(data):
    status, out, err = run(str(data), "--from", "2026-11-01", "--format", "json")
    assert (status, err) == (0, "")
    assert json.loads(out)["Hilltop"] == {
        "readings": 1, "min_temp_c": 3.0, "max_temp_c": 3.0, "mean_temp_c": 3.0,
        "total_rain_mm": 5.0,
    }


def test_to_includes_its_own_date(data):
    status, out, err = run(str(data), "--to", "2026-11-01", "--format", "json")
    assert {station: values["readings"] for station, values in json.loads(out).items()} == {
        "Harbor": 1, "Hilltop": 2,
    }


def test_bad_rows_are_reported_on_error_output_with_status_1(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text(DATA + "Harbor,2026-11-03,9.0\nHarbor,2026-11-04,9.0,-3\n", encoding="utf-8")
    status, out, err = run(str(path))
    assert status == 1
    assert out.splitlines()[1].split()[:2] == ["Harbor", "2"]
    assert [line.split(":")[0] for line in err.splitlines()] == ["line 6", "line 7"]


@pytest.mark.parametrize("name", ["missing.csv", "."])
def test_a_file_that_cannot_be_read_gives_an_error_and_status_1(tmp_path, name):
    status, out, err = run(str(tmp_path / name))
    assert status == 1
    assert out == ""
    assert err.startswith("error:") and "Traceback" not in err


@pytest.mark.parametrize(
    "args",
    [
        ["--from", "1 November"],
        ["--to", "2026-11-31"],
        ["--from", "2026-11-02", "--to", "2026-11-01"],
        ["--format", "csv"],
    ],
)
def test_bad_options_stop_with_status_2(data, args):
    status, out, err = run(str(data), *args)
    assert status == 2
    assert out == ""
    assert "error:" in err
