from datetime import date, timedelta

import pytest

from habitlog import __version__
from habitlog.cli import main


@pytest.fixture
def run(tmp_path, capsys):
    """Return a function that runs habitlog on a new database, and returns what it printed."""
    database = str(tmp_path / "habits.sqlite3")

    def run_habitlog(*args):
        status = main(["--db", database, *args])
        captured = capsys.readouterr()
        return status, captured.out, captured.err

    return run_habitlog


def test_add_then_report(run):
    assert run("add", "Read", "--per-week", "5") == (0, "Added Read, 5 days a week.\n", "")
    assert run("done", "Read", "--on", "2026-12-01") == (0, "Done: Read on 2026-12-01.\n", "")
    status, out, err = run("report", "--on", "2026-12-03")
    assert status == 0
    assert out.splitlines() == [
        "Week of 2026-11-30",
        "Habit  This week  Streak",
        "Read   1 of 5     0 weeks",
    ]


def test_done_defaults_to_today(run):
    run("add", "Read")
    assert run("done", "Read") == (0, f"Done: Read on {date.today()}.\n", "")


def test_done_accepts_today_as_a_date(run):
    run("add", "Read")
    today = str(date.today())
    assert run("done", "Read", "--on", today) == (0, f"Done: Read on {today}.\n", "")


def test_done_twice_says_so(run):
    run("add", "Read")
    run("done", "Read", "--on", "2026-12-01")
    assert run("done", "Read", "--on", "2026-12-01") == (
        0,
        "Read was already done on 2026-12-01.\n",
        "",
    )


def test_a_report_with_no_habits_says_how_to_add_one(run):
    status, out, _ = run("report")
    assert status == 0
    assert "habitlog add" in out


def test_remove(run):
    run("add", "Read")
    assert run("remove", "Read") == (0, "Removed Read and its record.\n", "")
    assert "No habits" in run("report")[1]


@pytest.mark.parametrize(
    "args, message",
    [
        (["done", "Walk"], "no habit named 'Walk'"),
        (["remove", "Walk"], "no habit named 'Walk'"),
        (["add", "Read"], "already"),
        (["add", "Walk", "--per-week", "8"], "from 1 to 7"),
        (["add", " Walk"], "space"),
    ],
)
def test_a_command_that_cant_be_done_exits_with_status_1(run, args, message):
    run("add", "Read")
    status, out, err = run(*args)
    assert status == 1
    assert out == ""
    assert err.startswith("habitlog: ")
    assert message in err


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["walk"],
        ["add"],
        ["add", "Read", "--per-week", "two"],
        ["done", "Read", "--on", "2026-11-31"],
        ["report", "--on", "today"],
        ["done", "Read", "--on", str(date.today() + timedelta(days=1))],
    ],
)
def test_a_bad_command_line_exits_with_status_2(run, capsys, args):
    with pytest.raises(SystemExit) as caught:
        run(*args)
    assert caught.value.code == 2
    assert "usage: habitlog" in capsys.readouterr().err


def test_version(capsys):
    with pytest.raises(SystemExit) as caught:
        main(["--version"])
    assert caught.value.code == 0
    assert capsys.readouterr().out == f"habitlog {__version__}\n"


def test_a_database_that_cant_be_opened_exits_with_status_1(tmp_path, capsys):
    status = main(["--db", str(tmp_path / "missing" / "habits.sqlite3"), "report"])
    assert status == 1
    assert capsys.readouterr().err.startswith("habitlog: can't use the database")
