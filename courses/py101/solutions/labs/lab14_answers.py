# %% [markdown]
# # Lab 14: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L14.1
#
# `rain.mark(2.4)` makes `rain.marks` one item long, so the second call returns 2. `wind` has its
# own list, made by its own `__init__`: `wind.mark(7)` makes it one item long, and
# `Tally.mark(wind, 3)`, which is `wind.mark(3)`, returns 2. `rain.marks` stays at two items, and
# the two lists are different objects. Learners who answer `p3 = 4` or `p4 = True` think the
# instances share one list, which happens only when the list is a class attribute.

# %% tags=["answer-L14.1"]
p1 = 2
p2 = 2
p3 = 2
p4 = False

# %% [markdown]
# ## Exercise L14.2
#
# The list must be created in `__init__`, on `self`; a `temps = []` in the class body is shared by
# every station, which the check's two stations catch. `mean` and `extremes` check for an empty
# list first: without the check, `mean` raises `ZeroDivisionError` and `extremes` raises a
# `ValueError` from `min` whose message, `min() iterable argument is empty`, doesn't say what was
# wrong in the station's terms. Learners sometimes forget `self.` in `return sum(temps)`, which
# raises `NameError`.

# %% tags=["answer-L14.2"]
class Station:
    """A weather station and the temperatures it has recorded."""

    def __init__(self, name):
        self.name = name
        self.temps = []

    def add(self, temp):
        """Record one temperature, in degrees Celsius."""
        self.temps.append(temp)

    def count(self):
        """Return how many temperatures have been recorded."""
        return len(self.temps)

    def mean(self):
        """Return the mean temperature."""
        if not self.temps:
            raise ValueError(f"{self.name} has no temperatures yet")
        return sum(self.temps) / len(self.temps)

    def extremes(self):
        """Return the lowest and the highest temperature, as a tuple."""
        if not self.temps:
            raise ValueError(f"{self.name} has no temperatures yet")
        return min(self.temps), max(self.temps)

# %% [markdown]
# ## Exercise L14.3
#
# Every change goes through `set_target`, which checks the new value before storing it, so the
# invariant is checked in one place. `warmer` and `cooler` check `step` and then call
# `set_target`, which raises before anything changes if the result is out of range. Writing the
# checks as "accept only what is in range" (`not 10 <= value <= 30`, `not step > 0`) refuses
# `nan`; learners who write `value < 10 or value > 30` let `nan` through, and the check's random
# calls find it. A common mistake is to change the target first and check it after, which leaves
# it out of range when the check raises: the check cell names the call that did it.

# %% tags=["answer-L14.3"]
class Thermostat:
    """A thermostat's target temperature, in degrees Celsius.

    Invariant: 10 <= target <= 30.
    """

    def __init__(self, target=20.0):
        self.target = 20.0
        self.set_target(target)

    def set_target(self, value):
        """Set the target, which must be from 10 to 30."""
        if not 10 <= value <= 30:
            raise ValueError(f"the target must be from 10 to 30, not {value}")
        self.target = value

    def warmer(self, step=0.5):
        """Raise the target by step, which must be more than 0, and return it."""
        if not step > 0:
            raise ValueError(f"the step must be more than 0, not {step}")
        self.set_target(self.target + step)
        return self.target

    def cooler(self, step=0.5):
        """Lower the target by step, which must be more than 0, and return it."""
        if not step > 0:
            raise ValueError(f"the step must be more than 0, not {step}")
        self.set_target(self.target - step)
        return self.target

# %% [markdown]
# ## Exercise L14.4
#
# `!r` gives the direction its quotes. Learners who write `direction={self.direction}` get
# `direction=NW`, which the check rejects. Comparing tuples compares both values in one
# expression. Returning `False` instead of `NotImplemented` for other types passes the `== 12.0`
# check but not the direct one; the reading explains why `NotImplemented` is the right answer.

# %% tags=["answer-L14.4"]
class Wind:
    """A wind speed, in kilometers per hour, and the direction the wind blows from."""

    def __init__(self, speed_kmh, direction):
        self.speed_kmh = speed_kmh
        self.direction = direction

    def __repr__(self):
        return f"Wind(speed_kmh={self.speed_kmh!r}, direction={self.direction!r})"

    def __eq__(self, other):
        if not isinstance(other, Wind):
            return NotImplemented
        return (self.speed_kmh, self.direction) == (other.speed_kmh, other.direction)

# %% [markdown]
# ## Exercise L14.5
#
# The dataclass writes `__init__`, `__repr__`, and `__eq__`, and `frozen=True` adds the error on
# assignment and a hash. The checks in `__post_init__` accept only values in range, which refuses
# `nan`. Learners who forget `frozen=True` fail the assignment check and the set check, because a
# dataclass that isn't frozen gets `__eq__` but no hash. Writing `direction_deg: float` fails the
# type-hint check.

# %% tags=["answer-L14.5"]
@dataclass(frozen=True)
class WindReading:
    """A wind reading at one station."""

    station: str
    speed_kmh: float
    direction_deg: int

    def __post_init__(self):
        if not 0 <= self.speed_kmh <= 500:
            raise ValueError(f"speed_kmh must be from 0 to 500, not {self.speed_kmh}")
        if not 0 <= self.direction_deg <= 359:
            raise ValueError(f"direction_deg must be from 0 to 359, not {self.direction_deg}")

# %% [markdown]
# ## Exercise L14.6
#
# `float` covers ints too, so `gust_factor` needs no `int | float`. Without a hint on `groups`,
# mypy reports `Need type annotation for "groups"`, although the program runs either way.
# `strongest` can return `None`, which its hint must say; `Optional[WindReading]`, from `typing`,
# means the same and passes. In the predictions, `gust_factor(40, 20)` runs and returns 2.0; the
# other two run into the function and fail at the first operation the argument doesn't support.
# mypy reports both of those calls, and not the first, because an int is acceptable where a float
# is expected.

# %% tags=["answer-L14.6-hints"]
def gust_factor(gust_kmh: float, mean_kmh: float) -> float:
    """Return how many times stronger the gust is than the mean wind."""
    return gust_kmh / mean_kmh


def strongest(readings: list[WindReading]) -> WindReading | None:
    """Return the reading with the highest speed, or None if there are no readings."""
    if not readings:
        return None
    return max(readings, key=lambda reading: reading.speed_kmh)


def by_station(readings: list[WindReading]) -> dict[str, list[WindReading]]:
    """Return the readings grouped by station, in their order."""
    groups: dict[str, list[WindReading]] = {}
    for reading in readings:
        groups.setdefault(reading.station, []).append(reading)
    return groups

# %% tags=["answer-L14.6-predict"]
h1 = "runs"
h2 = "error"
h3 = "error"
h4 = ["h2", "h3"]
