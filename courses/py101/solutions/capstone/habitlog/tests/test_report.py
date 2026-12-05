from datetime import date, timedelta

import pytest

from habitlog.habits import Habit, History
from habitlog.report import format_report, weeks

THURSDAY = date(2026, 12, 3)


@pytest.mark.parametrize("count, text", [(0, "0 weeks"), (1, "1 week"), (2, "2 weeks")])
def test_weeks_fits_the_word_to_the_count(count, text):
    assert weeks(count) == text


def test_the_report_shows_each_habits_week_and_streak():
    monday = date(2026, 11, 30)
    last_week = [monday - timedelta(days=offset) for offset in (1, 3, 5)]
    histories = [
        History(Habit("Read", 5), [monday, monday + timedelta(days=1)]),
        History(Habit("Stretch every morning", 3), last_week + [monday, THURSDAY, THURSDAY]),
        History(Habit("Walk", 1)),
    ]
    assert format_report(histories, THURSDAY) == (
        "Week of 2026-11-30\n"
        "Habit                  This week  Streak\n"
        "Read                   2 of 5     0 weeks\n"
        "Stretch every morning  2 of 3     1 week\n"
        "Walk                   0 of 1     0 weeks"
    )


def test_a_short_name_still_fits_the_header():
    report = format_report([History(Habit("Go", 1), [THURSDAY])], THURSDAY)
    assert report.splitlines()[1:] == ["Habit  This week  Streak", "Go     1 of 1     1 week"]


def test_a_report_of_no_habits_has_only_its_headings():
    assert format_report([], THURSDAY) == "Week of 2026-11-30\nHabit  This week  Streak"
