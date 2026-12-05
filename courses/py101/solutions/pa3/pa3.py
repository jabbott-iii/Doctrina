# ---
# jupyter:
#   description: Build a bike-share model with a class that keeps an invariant, a dataclass,
#     a subclass, operators, a generator pipeline, a decorator, and a context manager.
#   jupytext:
#     formats: ipynb,py:percent
#     notebook_metadata_filter: description
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.7
#   kernelspec:
#     display_name: Python 3 (ipykernel)
#     language: python
#     name: python3
# ---

# %% [markdown]
# # PA3: Objects and iterators
#
# **Objectives:** LO-12.3, LO-13.1, LO-14.1, LO-14.2, LO-14.3, LO-14.4, LO-15.1, LO-15.3,
# LO-16.1, LO-16.2, LO-16.3, and LO-16.4\
# **When:** after Module 16, as the [suggested pace](../../README.md#suggested-pace) places it\
# **Points:** 25, for scoring yourself; the course has no grades\
# **Time:** about 3.5 hours
#
# This assignment builds a small model of a bike-share scheme, a city service that rents bicycles
# from docking stations, with the tools of Modules 14 to 16. Each problem gives you the classes or
# functions to write, with their names and docstrings. Write each answer in place of the lines
# marked `# YOUR CODE HERE` and `raise NotImplementedError()`. Each problem's test cell checks your
# answer with visible tests, which you can run as often as you like. A mentor who reviews your work
# can also run hidden tests, which check cases the problem describes but the visible tests don't,
# so read each problem closely and test those cases yourself.
#
# - Don't change or delete the test cells.
# - Return each answer; don't print it, unless a problem says to.
# - Before you finish, restart the kernel and run every cell from the top (**Kernel** > **Restart
#   Kernel and Run All Cells**), and check that every test cell prints `passed`.
# - The course policies apply. From Module 14 on, you may use AI tools, coding assistants included,
#   if you say which parts they wrote and you can explain every line; say so in the last cell, or
#   write "none".

# %%
import functools
import inspect
import math
import random
import sys
import tracemalloc
import typing
from contextlib import contextmanager
from dataclasses import FrozenInstanceError, dataclass
from datetime import date, datetime, timedelta
from itertools import groupby, islice

import pytest

print("Python", sys.version.split()[0])


def guarded(items, limit):
    """Yield the items, but raise AssertionError if more than limit are asked for."""
    for taken, item in enumerate(items, start=1):
        if taken > limit:
            raise AssertionError(f"read more than {limit} items: stop once you have the answer")
        yield item


# %% [markdown]
# `guarded`, from Lab 16, passes items through, but fails if more than `limit` are asked for. The
# tests use it to check that your code reads no more than it needs.
#
# ## Problem 1: A docking station (LO-14.1, LO-14.2, LO-14.3, LO-12.3, 4 points)
#
# A docking station, or dock, holds up to `capacity` bikes, each with an ID such as `"B007"`. Write
# the class `Dock`:
#
# - `Dock(name, capacity)` makes an empty dock. It raises `ValueError` if `capacity` is less than
#   1.
# - The attribute `bikes` is a list of the IDs of the bikes in the dock, the bike that has been
#   there longest first.
# - `free()` returns the number of empty places.
# - `return_bike(bike)` puts a bike in the dock. It raises `ValueError` if the dock is full or the
#   bike is already in it, with a message that names the dock and says which, and then changes
#   nothing.
# - `rent()` takes the bike that has been in the dock longest out of it and returns its ID. An
#   empty dock is a normal state, not an error, so `rent()` returns `None` when there is no bike.
# - `repr(dock)` gives `Dock('Harbor', capacity=3, bikes=['B007', 'B012'])` for a dock named
#   `Harbor` with room for 3 bikes, holding those two.
#
# Give the class a docstring that says what it is and states the invariant that your checks
# protect, with the word "Invariant".

# %% nbgrader={"grade": false, "grade_id": "dock", "locked": false, "schema_version": 3, "solution": true, "task": false}
class Dock:
    ### BEGIN SOLUTION
    """A docking station for rental bikes.

    Invariant: capacity >= 1, the dock holds from 0 to capacity bikes, and no bike is in it twice.
    """

    def __init__(self, name, capacity):
        if not capacity >= 1:
            raise ValueError(f"capacity must be at least 1, not {capacity}")
        self.name = name
        self.capacity = capacity
        self.bikes = []

    def free(self):
        """Return the number of empty places."""
        return self.capacity - len(self.bikes)

    def return_bike(self, bike):
        """Put bike in the dock."""
        if bike in self.bikes:
            raise ValueError(f"{bike} is already at {self.name}")
        if self.free() == 0:
            raise ValueError(f"{self.name} is full")
        self.bikes.append(bike)

    def rent(self):
        """Take out the bike that has been in the dock longest, and return it, or None."""
        if not self.bikes:
            return None
        return self.bikes.pop(0)

    def __repr__(self):
        return f"Dock({self.name!r}, capacity={self.capacity}, bikes={self.bikes!r})"
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "dock-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
harbor = Dock("Harbor", 3)
assert harbor.bikes == [] and harbor.free() == 3
harbor.return_bike("B007")
harbor.return_bike("B012")
assert repr(harbor) == "Dock('Harbor', capacity=3, bikes=['B007', 'B012'])", repr(harbor)
assert harbor.rent() == "B007", "rent the bike that has been in the dock longest"
assert harbor.bikes == ["B012"] and harbor.free() == 2
with pytest.raises(ValueError, match="B012"):
    harbor.return_bike("B012")
assert harbor.bikes == ["B012"], "a refused return changes nothing"
harbor.return_bike("B020")
harbor.return_bike("B021")
with pytest.raises(ValueError, match="Harbor"):
    harbor.return_bike("B022")
assert harbor.bikes == ["B012", "B020", "B021"] and harbor.free() == 0
assert Dock("Pier", 1).rent() is None, "an empty dock returns None"
for capacity in [0, -2]:
    with pytest.raises(ValueError):
        Dock("Pier", capacity)
assert "invariant" in (Dock.__doc__ or "").lower(), "state the invariant in the docstring"
### BEGIN HIDDEN TESTS
small = Dock("Quay", 2)
small.return_bike("B001")
small.return_bike("B002")
with pytest.raises(ValueError, match="Quay"):
    small.return_bike("B003")
assert small.bikes == ["B001", "B002"], "a refused return changes nothing"
with pytest.raises(ValueError):
    Dock("Quay", math.nan)
assert [small.rent(), small.rent(), small.rent()] == ["B001", "B002", None]
small.return_bike("B002")
assert small.bikes == ["B002"], "a rented bike can come back"
assert Dock("Pier", 1).free() == 1
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 2: Trips (LO-14.3, LO-14.4, 3 points)
#
# ### Problem 2a: A trip as a dataclass (2 points)
#
# Write `Trip`, a frozen dataclass for one rental, with these fields and type hints: `bike`, a
# `str`; `start`, a `datetime`; `minutes`, an `int`; and `km`, a `float`. It refuses, with
# `ValueError`, a trip shorter than 1 minute or a distance that isn't 0 or more (so `nan` is
# refused too). Give it a method `speed_kmh()`, with the return type `float`, that returns the
# mean speed in kilometers per hour.
#
# Then write `fastest(trips)`, which takes a list of trips and returns the one with the highest
# speed, or `None` if the list is empty, with type hints for both.

# %% nbgrader={"grade": false, "grade_id": "trip", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
@dataclass(frozen=True)
class Trip:
    """One rental: which bike, when it started, how long it took, and how far it went."""

    bike: str
    start: datetime
    minutes: int
    km: float

    def __post_init__(self):
        if not self.minutes >= 1:
            raise ValueError(f"a trip lasts at least 1 minute, not {self.minutes}")
        if not self.km >= 0:
            raise ValueError(f"a distance can't be negative: {self.km}")

    def speed_kmh(self) -> float:
        """Return the mean speed, in kilometers per hour."""
        return self.km / (self.minutes / 60)


def fastest(trips: list[Trip]) -> Trip | None:
    """Return the trip with the highest speed, or None if there are no trips."""
    if not trips:
        return None
    return max(trips, key=lambda trip: trip.speed_kmh())
### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "trip-tests", "locked": true, "points": 2, "schema_version": 3, "solution": false, "task": false}
morning = datetime(2026, 11, 2, 8, 0)
trip = Trip("B007", morning, 20, 4.0)
assert trip == Trip("B007", morning, 20, 4.0) and len({trip, Trip("B007", morning, 20, 4.0)}) == 1
assert trip.speed_kmh() == 12.0
with pytest.raises(FrozenInstanceError):
    trip.km = 5.0
for minutes, km in [(0, 1.0), (10, -0.1), (10, math.nan)]:
    with pytest.raises(ValueError):
        Trip("B007", morning, minutes, km)
assert typing.get_type_hints(Trip) == {"bike": str, "start": datetime, "minutes": int, "km": float}
assert typing.get_type_hints(Trip.speed_kmh) == {"return": float}
assert typing.get_type_hints(fastest) == {"trips": list[Trip], "return": Trip | None}
slow, quick = Trip("B001", morning, 30, 3.0), Trip("B002", morning, 10, 3.0)
assert fastest([slow, quick]) == quick and fastest([]) is None
### BEGIN HIDDEN TESTS
assert repr(trip) == (
    "Trip(bike='B007', start=datetime.datetime(2026, 11, 2, 8, 0), minutes=20, km=4.0)"
)
assert Trip("B007", morning, 1, 0.0).speed_kmh() == 0.0, "1 minute and 0 km are allowed"
assert fastest([slow]) == slow
assert fastest([quick, Trip("B003", morning, 20, 6.0)]) == quick, "the first of two equal speeds"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ### Problem 2b: What Python checks (1 point)
#
# With `start = datetime(2026, 11, 2, 8, 0)`, which of these lines does Python itself refuse,
# with an exception, when the program runs? Set `refused` to a set of their letters, such as
# `{"A", "C"}`. Work it out first, then try each line in a scratch cell.
#
# - A: `Trip(1001, start, 12, 3.0)`
# - B: `Trip("B001", start, 0, 3.0)`
# - C: `Trip("B001", "2026-11-02 08:00", 12, 3.0)`
# - D: `Trip("B001", start, 12.5, 3)`

# %% nbgrader={"grade": false, "grade_id": "hints", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
refused = {"B"}
### END SOLUTION

# %% nbgrader={"grade": true, "grade_id": "hints-tests", "locked": true, "points": 1, "schema_version": 3, "solution": false, "task": false}
assert isinstance(refused, set) and refused <= {"A", "B", "C", "D"}, "a set of letters"
### BEGIN HIDDEN TESTS
assert refused == {"B"}, (
    "Python doesn't check type hints when the program runs; only __post_init__'s checks refuse"
)
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 3: Fares (LO-15.1, 3 points)
#
# A fare prices a trip in whole cents, to avoid the rounding errors of floats (Module 2). `Fare`
# charges an unlock fee and a price per minute. Write `CappedFare`, a subclass of `Fare` whose
# price for one trip is never more than a cap:
#
# - `CappedFare(unlock_cents, per_minute_cents, cap_cents)` keeps the base's checks and attributes,
#   and also raises `ValueError` if the cap is less than the unlock fee.
# - Its `price(trip)` is `Fare`'s price, or the cap if that is less.
# - Its `describe()` adds `, at most <cap>` to `Fare`'s description: `1.00 + 0.15 per minute, at
#   most 4.00`.
#
# Use `super()` for everything `Fare` already does; don't copy its code.

# %%
class Fare:
    """A fare: an unlock fee and a price per minute, both in cents."""

    def __init__(self, unlock_cents, per_minute_cents):
        if unlock_cents < 0 or per_minute_cents < 0:
            raise ValueError("a fare can't have negative prices")
        self.unlock_cents = unlock_cents
        self.per_minute_cents = per_minute_cents

    def price(self, trip):
        """Return the price of trip, in cents."""
        return self.unlock_cents + self.per_minute_cents * trip.minutes

    def describe(self):
        """Return the fare in dollars, as text."""
        return f"{self.unlock_cents / 100:.2f} + {self.per_minute_cents / 100:.2f} per minute"


# %% nbgrader={"grade": false, "grade_id": "fares", "locked": false, "schema_version": 3, "solution": true, "task": false}
class CappedFare(Fare):
    """A fare whose price for one trip is never more than cap_cents."""

    ### BEGIN SOLUTION
    def __init__(self, unlock_cents, per_minute_cents, cap_cents):
        super().__init__(unlock_cents, per_minute_cents)
        if cap_cents < unlock_cents:
            raise ValueError(f"the cap, {cap_cents}, is less than the unlock fee, {unlock_cents}")
        self.cap_cents = cap_cents

    def price(self, trip):
        """Return the price of trip, in cents, but no more than the cap."""
        return min(super().price(trip), self.cap_cents)

    def describe(self):
        """Return the fare in dollars, as text."""
        return super().describe() + f", at most {self.cap_cents / 100:.2f}"
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "fares-tests", "locked": true, "points": 3, "schema_version": 3, "solution": false, "task": false}
capped = CappedFare(100, 15, 400)
short, long = Trip("B001", morning, 10, 2.0), Trip("B002", morning, 40, 8.0)
assert isinstance(capped, Fare)
assert capped.price(short) == 250 and capped.price(long) == 400
assert capped.describe() == "1.00 + 0.15 per minute, at most 4.00", capped.describe()
with pytest.raises(ValueError):
    CappedFare(100, 15, 50)
for method in [CappedFare.__init__, CappedFare.price, CappedFare.describe]:
    assert "super()" in inspect.getsource(method), f"{method.__qualname__}: use super()"
### BEGIN HIDDEN TESTS
with pytest.raises(ValueError):
    CappedFare(-1, 15, 400)
assert (capped.unlock_cents, capped.per_minute_cents, capped.cap_cents) == (100, 15, 400)
assert capped.price(Trip("B003", morning, 20, 4.0)) == 400, "exactly the cap"
assert CappedFare(100, 15, 100).price(short) == 100, "a cap equal to the unlock fee is allowed"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 4: A log of trips (LO-15.3, LO-14.2, 4 points)
#
# Write `TripLog`, which holds trips by composition: it keeps them in a list attribute and offers
# only these methods.
#
# - `add(trip)` adds a trip. It raises `TypeError` if `trip` isn't a `Trip`.
# - `len(log)` is the number of trips.
# - Looping over a log gives its trips in order of their start time, every time you loop.
# - `log1 + log2` returns a new log with the trips of both, and leaves both unchanged. It returns
#   `NotImplemented` for anything that isn't a `TripLog`.
# - `total_km()` returns the total distance of the trips.

# %% nbgrader={"grade": false, "grade_id": "trip-log", "locked": false, "schema_version": 3, "solution": true, "task": false}
class TripLog:
    """Trips, kept in order of their start time."""

    ### BEGIN SOLUTION
    def __init__(self):
        self._trips = []

    def add(self, trip):
        """Add a trip."""
        if not isinstance(trip, Trip):
            raise TypeError(f"a TripLog holds trips, not {trip!r}")
        self._trips.append(trip)

    def total_km(self):
        """Return the total distance of the trips."""
        return sum([trip.km for trip in self._trips])

    def __len__(self):
        return len(self._trips)

    def __iter__(self):
        return iter(sorted(self._trips, key=lambda trip: trip.start))

    def __add__(self, other):
        if not isinstance(other, TripLog):
            return NotImplemented
        combined = TripLog()
        for trip in list(self) + list(other):
            combined.add(trip)
        return combined
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "trip-log-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
early = Trip("B001", datetime(2026, 11, 2, 7, 15), 12, 2.5)
middle = Trip("B002", datetime(2026, 11, 2, 9, 40), 25, 6.0)
late = Trip("B003", datetime(2026, 11, 2, 18, 5), 8, 1.5)
first, second = TripLog(), TripLog()
first.add(late)
first.add(early)
second.add(middle)
assert len(first) == 2 and list(first) == [early, late], "loop in order of start time"
assert list(first) == list(first), "loop again and again"
both = first + second
assert list(both) == [early, middle, late] and both.total_km() == 10.0
assert len(first) == 2 and len(second) == 1, "+ leaves both logs unchanged"
with pytest.raises(TypeError):
    first + [middle]
with pytest.raises(TypeError):
    first.add("B004")
assert not isinstance(first, list), "hold a list; don't inherit from one"
### BEGIN HIDDEN TESTS
assert len(TripLog()) == 0 and list(TripLog()) == [] and TripLog().total_km() == 0
assert TripLog.__add__(first, 5) is NotImplemented
assert not hasattr(first, "append") and not hasattr(first, "insert")
alone = TripLog()
alone.add(early)
combined = alone + TripLog()
combined.add(late)
assert len(alone) == 1, "the new log doesn't share its list with the old one"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 5: A pipeline of trips (LO-16.1, LO-16.2, 4 points)
#
# The scheme's computers record each trip as a line of text: the bike, the start, the minutes, and
# the distance, separated by commas. `trip_lines(n)` makes `n` such lines, in order of start time,
# the same every time; about one line in a hundred is broken, as real data often is. `parse_trip`
# makes a `Trip` from one line, and raises `ValueError` if the line is broken.

# %%
def trip_lines(n, seed=3):
    """Yield n made-up lines of trip data, in order of start time, a few of them broken."""
    rng = random.Random(seed)
    start = datetime(2026, 11, 2, 6, 0)
    for number in range(n):
        start += timedelta(minutes=rng.randint(0, 2))
        minutes = rng.randint(2, 75)
        km = round(minutes * rng.uniform(0.08, 0.3), 1)
        fields = [f"B{rng.randint(1, 120):03d}", start.strftime("%Y-%m-%d %H:%M"), str(minutes),
                  str(km)]
        if number % 100 == 37:
            fields[rng.randint(1, 3)] = rng.choice(["", "n/a", "-1"])
        yield ",".join(fields)


def parse_trip(line):
    """Return the Trip that line describes, or raise ValueError if the line is broken."""
    bike, start, minutes, km = line.split(",")
    if not bike:
        raise ValueError(f"no bike in {line!r}")
    return Trip(bike, datetime.fromisoformat(start), int(minutes), float(km))


for line in islice(trip_lines(1_000), 36, 39):
    print(line)

# %% [markdown]
# Write three functions that work on any iterable, read it once, and keep no list of all the
# trips:
#
# 1. `trips_from(lines)` is a generator function that yields a `Trip` for each line, skipping each
#    broken line.
# 2. `minutes_per_day(trips)` returns a dictionary that maps each day, a `date`, to the total
#    minutes of that day's trips. The trips come in order of start time; use `groupby`. A
#    `datetime`'s `date()` method gives its day.
# 3. `first_long(trips, minutes, n)` returns a list of the first `n` trips that lasted at least
#    `minutes` minutes, and reads no further than the `n`th of them. Use `islice`.

# %% nbgrader={"grade": false, "grade_id": "pipeline", "locked": false, "schema_version": 3, "solution": true, "task": false}
def trips_from(lines):
    """Yield a Trip for each line, skipping broken lines."""
    ### BEGIN SOLUTION
    for line in lines:
        try:
            yield parse_trip(line)
        except ValueError:
            pass
    ### END SOLUTION


def minutes_per_day(trips):
    """Return the total minutes of the trips on each day, for trips in order of start time."""
    ### BEGIN SOLUTION
    totals = {}
    for day, group in groupby(trips, key=lambda trip: trip.start.date()):
        totals[day] = sum(trip.minutes for trip in group)
    return totals
    ### END SOLUTION


def first_long(trips, minutes, n):
    """Return the first n trips that lasted at least minutes minutes."""
    ### BEGIN SOLUTION
    long_trips = (trip for trip in trips if trip.minutes >= minutes)
    return list(islice(long_trips, n))
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "pipeline-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
assert inspect.isgeneratorfunction(trips_from), "trips_from should use yield"
assert sum(1 for trip in trips_from(trip_lines(1_000))) == 990, "skip the 10 broken lines"
assert next(trips_from(guarded(trip_lines(1_000), 1))) == parse_trip(next(trip_lines(1)))
days = minutes_per_day(trips_from(trip_lines(5_000)))
assert list(days) == [date(2026, 11, 2), date(2026, 11, 3), date(2026, 11, 4), date(2026, 11, 5)]
assert sum(days.values()) == sum(trip.minutes for trip in trips_from(trip_lines(5_000)))
assert days[date(2026, 11, 3)] == 55_831, days
assert minutes_per_day([]) == {}
long_trips = first_long(trips_from(guarded(trip_lines(1_000), 5)), 70, 3)
assert [trip.bike for trip in long_trips] == ["B118", "B092", "B061"], long_trips
tracemalloc.start()
minutes_per_day(trips_from(trip_lines(20_000)))
peak_kb = tracemalloc.get_traced_memory()[1] / 1000
tracemalloc.stop()
assert peak_kb < 200, f"peak memory {peak_kb:.0f} KB: keep no list of the trips"
### BEGIN HIDDEN TESTS
assert list(trips_from([])) == []
assert list(trips_from(["B001,2026-11-02 08:00,0,1.0", ",2026-11-02 08:00,5,1.0"])) == []
assert first_long(trips_from(trip_lines(100)), 1_000, 2) == []
assert minutes_per_day([early]) == {date(2026, 11, 2): 12}
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 6: A monitoring decorator (LO-16.3, 3 points)
#
# Write a decorator, `monitored`, that counts the calls of a function and the calls that raised an
# exception, in two attributes of the wrapper, `calls` and `failures`, both 0 to begin with. The
# wrapper returns what the function returns. When the function raises an exception, the wrapper
# counts it and lets it continue to the caller: inside an `except` block, `raise` on its own raises
# the exception being handled again. Keep the function's name and docstring.

# %% nbgrader={"grade": false, "grade_id": "monitored", "locked": false, "schema_version": 3, "solution": true, "task": false}
def monitored(function):
    """Count the calls of function, and the calls that raised an exception."""
    ### BEGIN SOLUTION
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        try:
            return function(*args, **kwargs)
        except Exception:
            wrapper.failures += 1
            raise

    wrapper.calls = 0
    wrapper.failures = 0
    return wrapper
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "monitored-tests", "locked": true, "points": 3, "schema_version": 3, "solution": false, "task": false}
checked_parse = monitored(parse_trip)
assert (checked_parse.calls, checked_parse.failures) == (0, 0)
assert checked_parse(next(trip_lines(1))) == parse_trip(next(trip_lines(1)))
for line in islice(trip_lines(1_000), 30, 40):
    try:
        checked_parse(line)
    except ValueError:
        pass
assert (checked_parse.calls, checked_parse.failures) == (11, 1), (
    checked_parse.calls, checked_parse.failures
)
with pytest.raises(ValueError, match="no bike"):
    checked_parse(",2026-11-02 08:00,5,1.0")
assert checked_parse.__name__ == "parse_trip" and checked_parse.__doc__ == parse_trip.__doc__
### BEGIN HIDDEN TESTS
@monitored
def scale(value, factor=2):
    """Multiply value by factor."""
    return value * factor


assert scale(3) == 6 and scale(3, factor=10) == 30 and scale(value=1) == 2
assert (scale.calls, scale.failures) == (3, 0)
assert monitored(parse_trip).calls == 0, "each decorated function has its own counts"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 7: Renting for a block of code (LO-16.4, 2 points)
#
# Write a context manager, `rented(dock)`, for a test ride: it rents a bike from `dock`, gives the
# bike's ID to the `with` block (as the value after `as`), and returns the bike to the dock when the
# block ends, however it ends. If the dock has no bike, it raises `ValueError` before the block
# runs.

# %% nbgrader={"grade": false, "grade_id": "rented", "locked": false, "schema_version": 3, "solution": true, "task": false}
@contextmanager
def rented(dock):
    """Rent a bike from dock for the with block, then return it."""
    ### BEGIN SOLUTION
    bike = dock.rent()
    if bike is None:
        raise ValueError(f"{dock.name} has no bikes")
    try:
        yield bike
    finally:
        dock.return_bike(bike)
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "rented-tests", "locked": true, "points": 2, "schema_version": 3, "solution": false, "task": false}
garage = Dock("Garage", 3)
garage.return_bike("B020")
garage.return_bike("B021")
with rented(garage) as bike:
    assert bike == "B020" and garage.bikes == ["B021"]
assert garage.bikes == ["B021", "B020"], "the bike comes back, last in"
with pytest.raises(KeyError):
    with rented(garage) as bike:
        raise KeyError("flat tire")
assert garage.bikes == ["B020", "B021"], "the bike comes back even when the block fails"
with pytest.raises(ValueError):
    with rented(Dock("Empty", 2)):
        pass
### BEGIN HIDDEN TESTS
ran = []
with pytest.raises(ValueError):
    with rented(Dock("Empty", 2)):
        ran.append(True)
assert ran == [], "an empty dock stops the block before it runs"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 8: Your tests (LO-13.1, 2 points)
#
# Write at least four test functions for `Dock`, each with a name that starts with `test_`, as in
# Module 13. Test its typical use, its edges, and its errors, and use `pytest.raises` for the
# errors. Don't call your functions: the test cell finds every function whose name starts with
# `test_`, and runs each one on your `Dock`, where all of them must pass, and on two broken
# versions of your `Dock`, where at least one of them must fail. A mentor who reviews your work
# has more broken versions.

# %% nbgrader={"grade": false, "grade_id": "your-tests", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
def test_rent_takes_the_bike_that_has_waited_longest():
    dock = Dock("Harbor", 3)
    for bike in ["B001", "B002", "B003"]:
        dock.return_bike(bike)
    assert [dock.rent(), dock.rent()] == ["B001", "B002"]
    assert dock.bikes == ["B003"] and dock.free() == 2


def test_an_empty_dock_rents_nothing():
    dock = Dock("Harbor", 1)
    assert dock.rent() is None
    dock.return_bike("B001")
    assert dock.rent() == "B001" and dock.rent() is None


def test_a_full_dock_refuses_a_bike_and_stays_full():
    dock = Dock("Harbor", 2)
    dock.return_bike("B001")
    dock.return_bike("B002")
    with pytest.raises(ValueError, match="full"):
        dock.return_bike("B003")
    assert dock.bikes == ["B001", "B002"]


def test_a_bike_cannot_be_returned_twice():
    dock = Dock("Harbor", 3)
    dock.return_bike("B001")
    with pytest.raises(ValueError, match="B001"):
        dock.return_bike("B001")
    assert dock.bikes == ["B001"]


def test_a_dock_needs_room_for_a_bike():
    for capacity in [0, -1]:
        with pytest.raises(ValueError):
            Dock("Harbor", capacity)
### END SOLUTION

# %% nbgrader={"grade": true, "grade_id": "your-tests-tests", "locked": true, "points": 2, "schema_version": 3, "solution": false, "task": false}
class NewestFirst(Dock):
    """Your Dock, except that rent takes the newest bike."""

    def rent(self):
        self.bikes.reverse()
        bike = super().rent()
        self.bikes.reverse()
        return bike


class NeverFull(Dock):
    """Your Dock, except that it takes a bike even when it is full."""

    def return_bike(self, bike):
        if self.free() == 0 and bike not in self.bikes:
            self.bikes.append(bike)
        else:
            super().return_bike(bike)


def failures_with(dock_class, tests):
    """Return the names of the tests that fail when Dock is dock_class."""
    real_dock = globals()["Dock"]
    globals()["Dock"] = dock_class
    failed = []
    try:
        for test in tests:
            try:
                test()
            except (Exception, pytest.fail.Exception):
                failed.append(test.__name__)
    finally:
        globals()["Dock"] = real_dock
    return failed


your_tests = [value for name, value in list(globals().items())
              if name.startswith("test_") and inspect.isfunction(value)]
assert len(your_tests) >= 4, f"write at least four test functions, not {len(your_tests)}"
assert any("pytest.raises" in inspect.getsource(test) for test in your_tests), (
    "test the errors with pytest.raises"
)
for test in your_tests:
    test()
for broken in [NewestFirst, NeverFull]:
    assert failures_with(broken, your_tests), f"no test fails on the broken {broken.__name__}"
### BEGIN HIDDEN TESTS
class RefusedButAdded(Dock):
    """Your Dock, except that a refused bike is added anyway."""

    def return_bike(self, bike):
        try:
            super().return_bike(bike)
        except ValueError:
            self.bikes.append(bike)
            raise


class EmptyRaises(Dock):
    """Your Dock, except that renting from an empty dock raises IndexError."""

    def rent(self):
        if not self.bikes:
            raise IndexError("rent from an empty dock")
        return super().rent()


class ZeroCapacity(Dock):
    """Your Dock, except that it accepts a capacity of 0."""

    def __init__(self, name, capacity):
        super().__init__(name, 1 if capacity == 0 else capacity)


for broken in [RefusedButAdded, EmptyRaises, ZeroCapacity]:
    assert failures_with(broken, your_tests), f"no test fails on the broken {broken.__name__}"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Tools you used
#
# Say which tools you used for this assignment, generative AI tools included, which parts they
# wrote, and how you checked their work, or write "none".
#
# *Your answer here.*
