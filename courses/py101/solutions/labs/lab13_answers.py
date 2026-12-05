# %% [markdown]
# # Lab 13: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L13.1
#
# Four tests are collected and one fails. The `E` line reads `assert 15.0 == 16 ± 1.6e-05`:
# `kmh_to_ms(54)` returned 15.0, and the test expected 16, give or take `pytest.approx`'s
# tolerance. 54 km/h is 54,000 m in 3,600 s, 15 m/s, so the function is right and the test's
# expected value is wrong. Learners who answer `"code"` usually trusted the test because it is the
# one that "knows the answer"; a test is code too, and the first question after a failure is which
# of the two is wrong. Learners who give `r3 = 16` read the wrong side of the `==`: the left side
# is what the code returned.

# %% tags=["answer-L13.1"]
r1 = 4
r2 = "test_kmh_to_ms_of_a_strong_wind"
r3 = 15
r4 = 15
r5 = "test"

# %% [markdown]
# ## Exercise L13.2
#
# The two broken versions that need care are the ones with `//`. `c_to_f` with `//` still gives
# 32, 212, and -40 for 0, 100, and -40 °C, because each of those times 9 is a multiple of 5, so
# only a case such as 37 °C (98.6 °F) or 38.1 °C catches it. `mean` with `//` gives the right
# answer whenever the mean is a whole number, so `[1, 2, 3]` misses it and `[8.5, 11.0, 6.5]`
# catches it. The empty-list test must use `pytest.raises(ValueError)`: a version that divides by
# zero raises `ZeroDivisionError`, which `pytest.raises(ValueError)` doesn't catch, so the test
# fails, as it should. Learners who compare `c_to_f(37)` with `== 98.6` see their tests fail on the
# correct module: `c_to_f(37)` happens to be exactly `98.6`, but `c_to_f(38.1)` isn't `100.58`.

# %% tags=["answer-L13.2"]
# %%writefile scratch/lab13/test_basics.py
import pytest

from weather import c_to_f, mean


def test_c_to_f_of_freezing_point():
    assert c_to_f(0) == 32


def test_c_to_f_of_boiling_point():
    assert c_to_f(100) == 212


def test_c_to_f_of_body_temperature():
    assert c_to_f(37) == pytest.approx(98.6)


def test_mean_of_several_values():
    assert mean([8.5, 11.0, 6.5]) == pytest.approx(8.667, abs=0.001)


def test_mean_of_one_value():
    assert mean([4.0]) == 4.0


def test_mean_of_negative_values():
    assert mean([-2.5, -0.5]) == -1.5


def test_mean_of_empty_list_raises():
    with pytest.raises(ValueError, match="empty list"):
        mean([])

# %% [markdown]
# ## Exercise L13.3
#
# The error test's `match` is what separates the real check from the `ValueError` that unpacking
# raises: without the check, a line with two fields raises `not enough values to unpack (expected
# 3, got 2)`, which `match="expected 3"` would accept, so the pattern needs the word `fields`.
# `match=""` accepts any message, which suits the case where `float` raises. The negative case
# catches the version that checks the text with `isdigit`; so does `match="could not convert"` on
# the case that isn't a number, because that version raises its own message. The four-field case
# catches the version that keeps the first three fields. Learners often forget the newline case,
# which passes here anyway, because `parse_reading` strips the line; it still documents that lines
# from a file work.

# %% tags=["answer-L13.3"]
# %%writefile scratch/lab13/test_parse.py
import pytest

from weather import parse_reading


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Harbor,2026-11-02,8.5", ("Harbor", "2026-11-02", 8.5)),
        ("Hilltop,2026-01-15,-3.5", ("Hilltop", "2026-01-15", -3.5)),
        ("Harbor,2026-11-03,11.0\n", ("Harbor", "2026-11-03", 11.0)),
    ],
)
def test_parse_good_lines(line, expected):
    assert parse_reading(line) == expected


@pytest.mark.parametrize(
    "line, pattern",
    [
        ("Harbor,2026-11-02", "expected 3 fields"),
        ("Harbor,2026-11-02,8.5,extra", "expected 3 fields"),
        ("Harbor,2026-11-02,warm", "could not convert"),
    ],
)
def test_parse_bad_lines(line, pattern):
    with pytest.raises(ValueError, match=pattern):
        parse_reading(line)

# %% [markdown]
# ## Exercise L13.4
#
# Each test has its own `tmp_path`, so the second save in test 2 really writes to a file that
# already exists, which is the only way to catch the version that appends. The exact text in
# test 1 catches the version that leaves out the last newline, which `read_rain` would still read
# correctly. Learners who write `save_rain("rain.txt", ...)` instead of a path in `tmp_path` are
# caught by the version that always writes `rain.txt` in the current folder, because their test
# then reads the same file the broken code wrote. `str(2.4)` is `"2.4"` and `str(0.0)` is `"0.0"`,
# so the expected text is `"2.4\n0.0\n12.0\n"`.

# %% tags=["answer-L13.4"]
# %%writefile scratch/lab13/test_rain.py
import pytest

from weather import read_rain, save_rain


def test_save_rain_writes_one_reading_per_line(tmp_path):
    path = tmp_path / "rain.txt"
    save_rain(path, [2.4, 0.0, 12.0])
    assert path.read_text(encoding="utf-8") == "2.4\n0.0\n12.0\n"


def test_save_rain_replaces_the_file(tmp_path):
    path = tmp_path / "rain.txt"
    save_rain(path, [2.4, 0.0])
    save_rain(path, [5.0])
    assert path.read_text(encoding="utf-8") == "5.0\n"


def test_read_rain_reads_what_save_rain_saved(tmp_path):
    path = tmp_path / "rain.txt"
    save_rain(path, [2.4, 0.0, 12.0])
    assert read_rain(path) == pytest.approx(14.4)


def test_read_rain_skips_blank_lines(tmp_path):
    path = tmp_path / "rain.txt"
    path.write_text("2.4\n\n12.0\n", encoding="utf-8")
    assert read_rain(path) == pytest.approx(14.4)

# %% [markdown]
# ## Exercise L13.5
#
# In these readings, Hilltop has the highest mean (7.0), Harbor the highest single reading
# (12.0), and Harbor the highest total (19.0), so `warmest` must really compare means. Data where
# one station wins on every measure can't tell the four versions of `warmest` apart. Learners
# who define `readings` as a plain list at the top of the file, without `@pytest.fixture`, fail the
# check's first test; the list works, but every test then shares one list, which a function that
# changes its argument could spoil for the tests after it.

# %% tags=["answer-L13.5"]
# %%writefile scratch/lab13/test_means.py
import pytest

from weather import station_means, warmest


@pytest.fixture
def readings():
    """Harbor has the highest reading and total, and Hilltop the highest mean."""
    return [
        "Harbor,2026-11-02,12.0",
        "Harbor,2026-11-03,1.0",
        "Harbor,2026-11-04,6.0",
        "Hilltop,2026-11-02,7.0",
    ]


def test_station_means(readings):
    assert station_means(readings) == {"Harbor": pytest.approx(6.333, abs=0.001), "Hilltop": 7.0}


def test_warmest(readings):
    assert warmest(readings) == "Hilltop"

# %% [markdown]
# ## Exercise L13.6
#
# The six boundary cases are -0.1, 0, 9.9, 10, 19.9, and 20; each pair catches one of the `<=`
# mistakes, and -0.1 catches the version without a freezing case. A common mistake is testing only
# typical values, such as -5, 5, 15, and 25, which every broken version gets right. Learners who
# write `classify` before the tests, and then choose cases their code already passes, miss the
# point of step 2: every test must fail first.

# %% tags=["answer-L13.6-tests"]
# %%writefile scratch/lab13/test_comfort.py
import pytest

from comfort import classify


@pytest.mark.parametrize(
    "temp, label",
    [
        (-8.0, "freezing"),
        (-0.1, "freezing"),
        (0, "cold"),
        (9.9, "cold"),
        (10, "mild"),
        (19.9, "mild"),
        (20, "warm"),
        (27.5, "warm"),
    ],
)
def test_classify(temp, label):
    assert classify(temp) == label

# %% tags=["answer-L13.6-code"]
# %%writefile scratch/lab13/comfort.py
"""Labels for a thermostat's display."""


def classify(temp):
    """Return freezing, cold, mild, or warm for a temperature in degrees Celsius."""
    if temp < 0:
        return "freezing"
    if temp < 10:
        return "cold"
    if temp < 20:
        return "mild"
    return "warm"

# %% [markdown]
# ## Exercise L13.7
#
# The test is the bug report, written as an `assert`: from 50 to 75 is a rise of 25, which is 50%
# of the old value. The buggy version gives 33.3 because it divides by the new value, 75. The fix
# divides by `old`. The values are calculated floats, so the tests use `pytest.approx`, although
# 50.0 and -25.0 happen to come out exact. A test that only prints the result, or that expects
# 33.3, doesn't capture the bug.

# %% tags=["answer-L13.7-test"]
# %%writefile scratch/lab13/test_stats.py
import pytest

from stats import percent_change


@pytest.mark.parametrize(
    "old, new, change",
    [
        (50, 75, 50),
        (80, 60, -25),
    ],
)
def test_percent_change(old, new, change):
    assert percent_change(old, new) == pytest.approx(change)

# %% tags=["answer-L13.7-fix"]
# %%writefile scratch/lab13/stats.py
"""Statistics for the weather station's reports."""


def percent_change(old, new):
    """Return the change from old to new as a percentage of old, which must not be 0."""
    return (new - old) / old * 100

# %% [markdown]
# ## Exercise L13.8
#
# The reading's workflow passes the check. The usual mistakes are an unquoted `3.12`, which the
# check reports because YAML reads it as a number, indentation with tabs, which YAML refuses, and
# `runs-on` placed under `steps` instead of under the job.

# %% tags=["answer-L13.8"]
# %%writefile scratch/lab13/tests.yml
name: "Tests"

on: [push]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: "Check out the repository"
        uses: actions/checkout@v7
      - name: "Set up Python"
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: "Install the requirements"
        run: python -m pip install -r requirements.txt
      - name: "Run the tests"
        run: python -m pytest

# %% [markdown]
# ## Exercise L13.9
#
# `w1`: a missing pytest would fail earlier, or name `pytest` in its error; `No module named 'dice'`
# means the runner's copy of the repository has no `dice.py`. `w2`: by default, a step runs only if
# every step before it succeeded. `w3`: `on: [push]` has no branch filter.

# %% tags=["answer-L13.9"]
w1 = "B"
w2 = "B"
w3 = "B"
