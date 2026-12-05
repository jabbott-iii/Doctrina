"""Tests for --station, this project's own feature."""

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

from readings import for_stations

TOOL = Path(__file__).parent / "weathersum.py"


def reading(station):
    """Return a reading from station."""
    return {"station": station, "date": date(2026, 11, 2), "temp_c": 5.0, "rain_mm": 0.0}


def test_for_stations_keeps_the_named_stations_in_order():
    readings = [reading("A"), reading("B"), reading("C"), reading("A")]
    assert for_stations(readings, ["A", "C"]) == [reading("A"), reading("C"), reading("A")]


def test_for_stations_with_an_unknown_name_keeps_nothing():
    assert for_stations([reading("A")], ["a"]) == []


def test_station_option_can_be_repeated(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("station,date,temp_c,rain_mm\nA,2026-11-02,1,0\nB,2026-11-02,2,0\n"
                    "C,2026-11-02,3,0\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(TOOL), str(path), "--station", "C", "--station", "A",
         "--format", "json"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert list(json.loads(result.stdout)) == ["A", "C"]
