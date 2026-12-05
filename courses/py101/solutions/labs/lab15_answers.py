# %% [markdown]
# # Lab 15: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L15.1
#
# `Warning` has no `message`, so `Warning().message("wind")` runs `Alert.message`, but its
# `self.level()` looks the name up on the object, whose class is `Warning`, and finds
# `Warning.level` first. `Storm.message` uppercases the text and hands it to the next `message`
# in the method resolution order, `Alert.message`, where `self` is still the `Storm` object, so
# `self.level()` finds `Warning.level`. Learners who answer `m2 = "[info] wind"` think a method
# defined in `Alert` calls `Alert`'s other methods; learners who answer `m3 = "[info] WIND"` think
# `super()` changes the class of `self`.

# %% tags=["answer-L15.1"]
m1 = "[info] wind"
m2 = "[warning] wind"
m3 = "[warning] WIND"
m4 = ["Storm", "Warning", "Alert", "object"]

# %% [markdown]
# ## Exercise L15.2
#
# Each method that extends `Sensor`'s calls it through `super()` first: `Barometer.check` keeps the
# number check, and `RainSensor.__init__` keeps `name` and the empty list. `record` needs no
# change: `Sensor.record` calls `self.check`, which finds the subclass's version. Writing the
# range as "accept only what is in range" (`not 870 <= value <= 1085`, `not value >= 0`) refuses
# `nan`, as in Lab 14. Common mistakes: forgetting `super().__init__(name)`, which leaves the
# sensor without `values`, so `record` raises `AttributeError`; checking the range before the
# number check, so `"1013"` raises a `TypeError` from comparing a string with a number, whose
# message doesn't say what was wrong; and copying `Sensor`'s `isinstance` check instead of calling
# `super().check`, which the check cell refuses.

# %% tags=["answer-L15.2"]
class Barometer(Sensor):
    """A sensor of air pressure, in hectopascals."""

    unit = "hPa"

    def check(self, value):
        super().check(value)
        if not 870 <= value <= 1085:
            raise ValueError(f"a pressure must be from 870 to 1085 hPa, not {value}")


class RainSensor(Sensor):
    """A rain gauge with a funnel of a given area, in square centimeters."""

    unit = "mm"

    def __init__(self, name, area_cm2):
        super().__init__(name)
        self.area_cm2 = area_cm2

    def check(self, value):
        super().check(value)
        if not value >= 0:
            raise ValueError(f"rain can't be negative: {value}")

    def describe(self):
        return super().describe() + f", funnel {self.area_cm2} cm²"

# %% [markdown]
# ## Exercise L15.3
#
# `Registry` holds its dictionary and offers four methods, each of which keeps the invariant, so
# there is no other way in. `__iter__` returns a new iterator over a sorted list of the names each
# time it is called, which is why two loops over one registry both start from the beginning.
# `get` raises `KeyError` with its own message; letting the dictionary's `KeyError` through would
# also name the sensor, but as a bare `'Pier'`. The best reason is `"B"`: `"A"` is not why
# composition is chosen, and `"C"` is false, as `DictRegistry` shows. Learners sometimes write
# `return sorted(self._sensors)` in `__iter__`, which raises a `TypeError` that says `__iter__`
# returned a list rather than an iterator: `__iter__` must return an iterator, which `iter()` makes
# from the list.

# %% tags=["answer-L15.3"]
class Registry:
    """Sensors by name. Invariant: each key is its sensor's name, registered once."""

    def __init__(self):
        self._sensors = {}

    def register(self, sensor):
        """Add sensor under its own name, which must not be registered already."""
        if sensor.name in self._sensors:
            raise ValueError(f"a sensor named {sensor.name!r} is already registered")
        self._sensors[sensor.name] = sensor

    def get(self, name):
        """Return the sensor with this name."""
        if name not in self._sensors:
            raise KeyError(f"no sensor named {name!r}")
        return self._sensors[name]

    def __len__(self):
        return len(self._sensors)

    def __iter__(self):
        return iter(sorted(self._sensors))


why = "B"

# %% [markdown]
# ## Exercise L15.4
#
# Each binary method checks the type of `other` and returns `NotImplemented` for anything it
# can't handle, which lets Python try the other operand's method and raise `TypeError` when
# neither works. `__rmul__` handles `0.5 * a`, after `float`'s own `__mul__` has returned
# `NotImplemented`. Without the check in `__mul__`, `a * a` doesn't fail: `self.x * number` is
# `3 * a`, which `__rmul__` answers, so `a * a` returns `Vector(Vector(9, 12), Vector(12, 16))`,
# and `'x' * a` returns `Vector('xxx', 'xxxx')`; the check cell reports both. Without the check
# in `__add__`, `a + 1` raises `AttributeError: 'int' object has no attribute 'x'` instead of a
# `TypeError`. Changing `self.x` in place instead of returning a new `Vector` fails the check that
# the operands are unchanged.

# %% tags=["answer-L15.4"]
class Vector:
    """A two-dimensional vector."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vector({self.x!r}, {self.y!r})"

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __abs__(self):
        return math.hypot(self.x, self.y)

    def __add__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, number):
        if not isinstance(number, (int, float)):
            return NotImplemented
        return Vector(self.x * number, self.y * number)

    def __rmul__(self, number):
        return self * number

    def __neg__(self):
        return Vector(-self.x, -self.y)

# %% [markdown]
# ## Exercise L15.5
#
# Comparing `(hour, minute)` tuples compares the hours first and the minutes only when the hours
# are equal, which is the order of a day. `@functools.total_ordering` writes `<=`, `>`, and `>=`
# from `__eq__` and `__lt__`. Learners who leave out the decorator pass `sorted`, which uses `<`,
# and `max`, whose `>` Python answers with the other operand's `__lt__`, and then fail at `<=`:
# without `__le__` or `__ge__`, nothing answers it. Comparing `self.hour * 60 + self.minute` gives
# the same order and is also correct.

# %% tags=["answer-L15.5"]
@functools.total_ordering
class TimeOfDay:
    """A time on a 24-hour clock."""

    def __init__(self, hour, minute):
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError(f"not a time: {hour}:{minute}")
        self.hour = hour
        self.minute = minute

    def __repr__(self):
        return f"TimeOfDay({self.hour}, {self.minute})"

    def __eq__(self, other):
        if not isinstance(other, TimeOfDay):
            return NotImplemented
        return (self.hour, self.minute) == (other.hour, other.minute)

    def __lt__(self, other):
        if not isinstance(other, TimeOfDay):
            return NotImplemented
        return (self.hour, self.minute) < (other.hour, other.minute)

# %% [markdown]
# ## Exercise L15.6
#
# `Hours.__next__` returns the next hour and moves past it, and raises `StopIteration` once the
# next hour is past `last`. Because it keeps its place in `self.next_hour`, a second pass gives
# nothing, as for any iterator. `Forecast.__iter__` returns a new iterator each time, so a
# `Forecast` can be looped over again and again: it is an iterable, not an iterator. Learners who
# write `return self` in `Forecast.__iter__` without a `__next__` get a `TypeError` that says
# `__iter__` returned a non-iterator. Learners who stop when `self.next_hour == self.last` leave out
# `last` itself, which the first check catches; worse, the hours of `Hours(0, 5, 2)` skip past 5,
# so that test never stops it. Testing with `>` stops every iterator.

# %% tags=["answer-L15.6"]
class Hours:
    """An iterator over the hours from first to last, going up by step."""

    def __init__(self, first, last, step=1):
        self.next_hour = first
        self.last = last
        self.step = step

    def __iter__(self):
        return self

    def __next__(self):
        if self.next_hour > self.last:
            raise StopIteration
        hour = self.next_hour
        self.next_hour += self.step
        return hour


class Forecast:
    """Expected temperatures for one day, by hour."""

    def __init__(self):
        self._temps = {}

    def expect(self, hour, temp):
        """Record the temperature expected at an hour."""
        self._temps[hour] = temp

    def __len__(self):
        return len(self._temps)

    def __iter__(self):
        return iter(sorted(self._temps.items()))

# %% [markdown]
# ## Exercise L15.7
#
# `max(collections, key=len)` calls `len` on each item, which works for any object whose class has
# `__len__`: a `Registry`, a list, a string, a `Forecast`, and a dictionary all do. `Hours` is an
# iterator with no `__len__`, so `len` raises `TypeError: object of type 'Hours' has no len()`.
# An iterator can't know how many items are left without using them up. With two lengths of 0,
# `max` returns the first, the empty `Forecast`.

# %% tags=["answer-L15.7"]
d1 = "works"
d2 = "error"
d3 = "works"
