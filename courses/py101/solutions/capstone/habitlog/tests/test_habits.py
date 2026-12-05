from dataclasses import FrozenInstanceError
from datetime import date, timedelta

import pytest

from habitlog.habits import Habit, History, monday_of

# Monday, November 30, 2026, starts the week used in these tests.
MONDAY = date(2026, 11, 30)


def days_of_week(monday, *offsets):
    """Return the days that are offsets days after monday."""
    return [monday + timedelta(days=offset) for offset in offsets]


@pytest.mark.parametrize("name", ["R", "Read", "Read 20 pages", "x" * 40])
def test_a_good_name_makes_a_habit(name):
    assert Habit(name, 3).name == name


@pytest.mark.parametrize("name", ["", " ", " Read", "Read ", "x" * 41])
def test_a_bad_name_is_refused(name):
    with pytest.raises(ValueError, match="name"):
        Habit(name, 3)


@pytest.mark.parametrize("per_week", [1, 7])
def test_per_week_may_be_1_to_7(per_week):
    assert Habit("Read", per_week).per_week == per_week


@pytest.mark.parametrize("per_week", [0, 8, -1, 2.5, "3", True])
def test_a_bad_per_week_is_refused(per_week):
    with pytest.raises(ValueError, match="days a week"):
        Habit("Read", per_week)


def test_per_week_defaults_to_every_day():
    assert Habit("Read").per_week == 7


def test_habits_compare_and_print_by_their_fields():
    assert Habit("Read", 5) == Habit("Read", 5)
    assert Habit("Read", 5) != Habit("Read", 4)
    assert repr(Habit("Read", 5)) == "Habit(name='Read', per_week=5)"


def test_a_habit_cant_be_changed():
    habit = Habit("Read", 5)
    with pytest.raises(FrozenInstanceError):
        habit.per_week = 8


@pytest.mark.parametrize("offset", range(7))
def test_monday_of_finds_the_weeks_monday(offset):
    assert monday_of(MONDAY + timedelta(days=offset)) == MONDAY


def test_a_history_keeps_each_day_once_oldest_first():
    days = [date(2026, 12, 2), date(2026, 11, 30), date(2026, 12, 2)]
    history = History(Habit("Read"), days)
    assert list(history) == [date(2026, 11, 30), date(2026, 12, 2)]
    assert len(history) == 2
    assert repr(history) == "History(Habit(name='Read', per_week=7), 2 days)"


def test_a_new_history_is_empty():
    history = History(Habit("Read"))
    assert len(history) == 0
    assert history.count_in_week(MONDAY) == 0
    assert history.streak(MONDAY) == 0


def test_count_in_week_counts_monday_to_sunday_only():
    days = [MONDAY - timedelta(days=1), MONDAY, MONDAY + timedelta(days=6), MONDAY + timedelta(7)]
    history = History(Habit("Read"), days)
    assert history.count_in_week(MONDAY + timedelta(days=3)) == 2


@pytest.mark.parametrize("done, met", [(2, False), (3, True), (4, True)])
def test_met_target_needs_per_week_days(done, met):
    history = History(Habit("Read", 3), days_of_week(MONDAY, *range(done)))
    assert history.met_target(MONDAY) is met


@pytest.fixture
def three_weeks():
    """A habit done 3 days a week for the three weeks before MONDAY's, then once in MONDAY's."""
    days = [MONDAY]
    for weeks_back in (1, 2, 3):
        days += days_of_week(MONDAY - timedelta(weeks=weeks_back), 0, 2, 4)
    return History(Habit("Read", 3), days)


def test_a_streak_ends_last_week_until_this_week_meets_the_target(three_weeks):
    assert three_weeks.streak(MONDAY + timedelta(days=6)) == 3


def test_a_streak_counts_this_week_once_it_meets_the_target(three_weeks):
    tuesday_and_wednesday = days_of_week(MONDAY, 1, 2)
    history = History(three_weeks.habit, [*three_weeks, *tuesday_and_wednesday])
    assert history.streak(MONDAY + timedelta(days=2)) == 4


def test_a_week_below_the_target_ends_a_streak(three_weeks):
    two_weeks_ago = MONDAY - timedelta(weeks=2)
    days = [day for day in three_weeks if monday_of(day) != two_weeks_ago]
    assert History(three_weeks.habit, days).streak(MONDAY) == 1


def test_a_streak_is_zero_when_last_week_missed_the_target():
    history = History(Habit("Read", 1), [MONDAY - timedelta(weeks=2)])
    assert history.streak(MONDAY) == 0
