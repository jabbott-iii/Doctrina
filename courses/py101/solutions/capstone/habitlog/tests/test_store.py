import sqlite3
from datetime import date

import pytest

from habitlog.habits import Habit
from habitlog.store import open_store


@pytest.fixture
def store(tmp_path):
    """A store in a new database, with the habits Stretch and Read."""
    with open_store(tmp_path / "habits.sqlite3") as store:
        store.add(Habit("Stretch", 7))
        store.add(Habit("Read", 5))
        yield store


def test_habits_are_listed_by_name(store):
    assert store.habits() == [Habit("Read", 5), Habit("Stretch", 7)]


def test_get_finds_a_habit_by_its_exact_name(store):
    assert store.get("Read") == Habit("Read", 5)
    assert store.get("read") is None
    assert store.get("Walk") is None


def test_a_name_with_quotes_is_stored_as_it_is(store):
    store.add(Habit("Ada's 'walk'", 2))
    assert store.get("Ada's 'walk'") == Habit("Ada's 'walk'", 2)


def test_a_habit_cant_be_added_twice(store):
    with pytest.raises(ValueError, match="Read"):
        store.add(Habit("Read", 3))
    assert store.get("Read") == Habit("Read", 5)


def test_check_in_records_a_day_once(store):
    assert store.check_in("Read", date(2026, 12, 1)) is True
    assert store.check_in("Read", date(2026, 12, 1)) is False
    assert store.check_in("Read", date(2026, 11, 30)) is True
    assert list(store.history("Read")) == [date(2026, 11, 30), date(2026, 12, 1)]


def test_check_ins_belong_to_one_habit(store):
    store.check_in("Read", date(2026, 12, 1))
    assert len(store.history("Stretch")) == 0


@pytest.mark.parametrize("name", ["Walk", "read", ""])
def test_check_in_refuses_an_unknown_habit(store, name):
    with pytest.raises(LookupError, match="no habit"):
        store.check_in(name, date(2026, 12, 1))


def test_history_refuses_an_unknown_habit(store):
    with pytest.raises(LookupError, match="Walk"):
        store.history("Walk")


def test_history_holds_the_habit(store):
    assert store.history("Read").habit == Habit("Read", 5)


def test_remove_takes_away_a_habit_and_its_check_ins(store):
    store.check_in("Read", date(2026, 12, 1))
    assert store.remove("Read") is True
    assert store.get("Read") is None
    store.add(Habit("Read", 5))
    assert len(store.history("Read")) == 0


def test_remove_reports_an_unknown_habit(store):
    assert store.remove("Walk") is False
    assert len(store.habits()) == 2


def test_the_data_is_still_there_after_closing(tmp_path):
    path = tmp_path / "habits.sqlite3"
    with open_store(path) as store:
        store.add(Habit("Read", 5))
        store.check_in("Read", date(2026, 12, 1))
    with open_store(path) as store:
        assert list(store.history("Read")) == [date(2026, 12, 1)]


def test_the_store_is_closed_after_its_block(tmp_path):
    with open_store(tmp_path / "habits.sqlite3") as store:
        pass
    with pytest.raises(sqlite3.ProgrammingError):
        store.habits()


def test_a_file_that_isnt_a_database_is_refused(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("These are notes, not a database.\n" * 10, encoding="utf-8")
    with pytest.raises(sqlite3.DatabaseError):
        with open_store(path):
            pass
