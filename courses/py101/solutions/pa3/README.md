# PA3 answer key and review notes

`pa3.py`, paired with `pa3.ipynb`, is the source of PA3: the model solutions, the visible tests,
and the hidden tests. Learners receive `assignments/pa3/pa3.ipynb`, which
`tools/student_version.py` makes from it. Change the source, never the student version, and then
make the student version again.

Each test cell's points are earned when every test in it passes. The course has no grades: the
points help a learner, or a mentor reviewing their work, see where the gaps are. To run the
hidden tests on a learner's notebook, copy the hidden-test regions from the source's test cells
into theirs, or use nbgrader's autograder with the source as the release.

Problem 1's `Dock` is used again in Problems 7 and 8, so a mistake in it can also fail those
problems' test cells. Read the first failing cell's message first.

Every mistake this file says a test catches was checked by running the tests on a version of the
model solution with that mistake planted in it, once with the hidden tests and once without them.
The measurements come from a laptop with an Intel Core i7-11800H processor, running Linux and
Python 3.12.3.

## Reasoning and common mistakes

### Problem 1: A docking station

The invariant is that the capacity is at least 1, the dock holds from 0 to `capacity` bikes, and
no bike is in it twice. `__init__` protects the first part, and `return_bike` checks both of its
refusals before it changes anything, so a refused return leaves the dock as it was. The check
`not capacity >= 1` is written that way, rather than `capacity < 1`, because every comparison with
`nan` is false: `capacity < 1` lets `nan` through, and `not capacity >= 1` refuses it. Module 14
used the same pattern. `rent` returns `None` for an empty dock because, as the problem says, an
empty dock is a normal state; raising would make every caller catch an exception for something
that happens every day.

- Appending the bike first and then checking whether the dock is too full or holds the bike twice
  raises the right error, but leaves the refused bike in the dock. A visible test catches it.
- `bikes = []` in the class body, instead of `self.bikes = []` in `__init__`, makes every dock
  share one list, so a new dock already holds bikes. A visible test catches it.
- `rent` with `self.bikes.pop()` takes the newest bike, not the one that has waited longest. A
  visible test catches it, and the tests of Problem 7 fail too.
- Leaving out the full-dock check, and `repr` with `{self.name}` instead of `{self.name!r}`, which
  leaves out the quotation marks, fail visible tests.
- `if capacity < 1:` lets `Dock("Quay", math.nan)` through. Only a hidden test catches it.

### Problem 2a: A trip as a dataclass

`frozen=True` makes the dataclass refuse changes, and gives it a hash, so trips can go in a set.
`__post_init__` runs after the generated `__init__`, which is where a dataclass checks its fields.
The distance check is `not self.km >= 0` for the same reason as in Problem 1: `self.km < 0` is
false for `nan`. `fastest` must handle the empty list itself, because `max` of an empty list raises
`ValueError`; `max` with `key` returns the first of several trips with the same speed.

- Leaving out `frozen=True`, checking `self.km < 0`, leaving out the type hints of `fastest`, and
  calling `max` without checking for an empty list each fail a visible test.
- A loop that keeps the fastest trip with `>=` returns the last of two trips with the same speed.
  Only a hidden test catches it.

### Problem 2b: What Python checks

The answer is `{"B"}`. Python doesn't check type hints while a program runs, so lines A, C, and D
make trips: A with the number `1001` as the bike, C with a string as the start, and D with 12.5
minutes and the integer 3 as the distance. Only line B is refused, by the check in
`__post_init__`. Line C's trip fails later instead, with `AttributeError: 'str' object has no
attribute 'date'` as soon as code calls `trip.start.date()`, far from the line that made it.

mypy finds the other mistakes before the program runs: it reports line A's `int` for a `str`,
line C's `str` for a `datetime`, and line D's `float` for an `int`. It accepts D's distance,
because mypy treats an `int` as acceptable where a `float` is expected. LO-14.4 asks learners to
explain this split, so a reviewer can ask a learner who answered wrongly to run mypy on the four
lines.

- `{"A", "B"}`, `{"B", "C"}`, and other answers that include A, C, or D come from thinking Python
  enforces the hints. Only the hidden test catches them, because the visible test checks only
  that the answer is a set of letters.

### Problem 3: Fares

Each method of `CappedFare` does its own part and asks `Fare` for the rest through `super()`:
`__init__` keeps the base's checks and attributes, `price` takes the smaller of the base's price
and the cap, and `describe` adds to the base's text. The cap may equal the unlock fee, so the check
is `cap_cents < unlock_cents`.

- Copying the base's formula into `price`, setting the base's attributes directly in `__init__`,
  and leaving out the check on the cap each fail a visible test. The first two pass the price
  tests, but the visible test requires `super()` in each method.
- The hidden tests check a negative unlock fee through the base's check, the attributes, a price
  exactly at the cap, and a cap equal to the unlock fee.

### Problem 4: A log of trips

`TripLog` holds its trips in a list attribute, `_trips`, whose leading underscore marks it as
internal. Inheriting from `list` would give the log `append`, `insert`, `sort`, and every other
list method, so trips could be added without the type check and in any order: composition offers
only the methods the problem names. `__iter__` returns a new iterator over a sorted copy each
time, so the log can be looped over again and again, and `_trips` stays in the order in which the
trips were added. `__add__` builds a new log
through `add`, so the result can't share a list with either operand.

- `__iter__` returning `iter(self._trips)`, unsorted, fails a visible test.
- `__add__` that adds the other log's trips to `self` and returns `self`, or that gives the new
  log `self`'s list and then extends it, changes the first log. A visible test catches both.
- Leaving out the type check in `add`, and `class TripLog(list):`, fail visible tests.
- `__add__` that raises `TypeError` for anything other than a `TripLog`, instead of returning
  `NotImplemented`, passes the visible test, because Python raises `TypeError` either way for
  `first + [middle]`. Only a hidden test catches it. `NotImplemented` matters because it lets the
  other operand's `__radd__` try, which is how Python's operators cooperate between types.

### Problem 5: A pipeline of trips

`trips_from` catches only `ValueError`, the exception `parse_trip` raises for a broken line, so
any other error still stops the program (LO-12.2). Each function takes one item at a time from
the one before: `minutes_per_day` sums each day's group as `groupby` produces it, and `first_long`
lets `islice` stop after the `n`th long trip. The memory test runs 20,000 lines through
`trips_from` and `minutes_per_day`: the model's peak was 11–15 KB in three runs, and the same code
with `list(trips)` first peaked at about 4,240 KB.

- Collecting the good trips in a list before yielding any, `trips = list(trips)` in
  `minutes_per_day`, and a list comprehension instead of a generator expression in `first_long`
  each fail a visible test: the first and last through `guarded`, the second through the memory
  test.
- Grouping by `trip.start`, which gives one group per minute, instead of by `trip.start.date()`,
  and counting each day's trips instead of summing their minutes, fail visible tests.
- `trips_from` that doesn't catch `ValueError` stops at the first broken line. A visible test
  catches it.
- `minutes_per_day` with a dictionary and `get`, instead of `groupby`, passes every test, and
  keeps no list. It is correct, and works even for trips out of order, but the problem asks for
  `groupby`, which LO-16.2 practices. A reviewer should accept it and point that out.

### Problem 6: A monitoring decorator

The counters are attributes of `wrapper`, so each decorated function has its own, and the wrapper
can read and change them without `nonlocal`. `except Exception` with a bare `raise` counts the
failure and lets the same exception, with its traceback, continue to the caller. `*args` and
`**kwargs` pass every argument through, keyword arguments included.

- Leaving out `raise` after counting a failure swallows the exception, so the caller gets `None`.
  A visible test catches it.
- Counting a call only after it returns leaves out the calls that failed. A visible test catches
  it.
- Leaving out `functools.wraps` makes `__name__` `"wrapper"`. A visible test catches it.
- A wrapper that takes only `*args` fails on keyword arguments. Every visible call passes
  arguments by position, so only the hidden tests catch it.

### Problem 7: Renting for a block of code

The check for an empty dock comes before `yield`, so the block never runs without a bike. The
`yield` is inside `try`, so the `finally` returns the bike however the block ends; the exception,
if there was one, then continues out of the `with` statement.

- `yield` without `try` and `finally` loses the bike when the block raises. A visible test catches
  it.
- Leaving out the empty-dock check yields `None` to the block. A visible test catches it.
- Checking for `None` only in the `finally`, after the block has run, raises the right error too
  late. Only the hidden test, which records whether the block ran, catches it.

### Problem 8: Your tests

The test cell runs every function whose name starts with `test_` on the learner's `Dock`, where
every test must pass, and on broken versions of it, where at least one test must fail. Each broken
version is a subclass of the learner's `Dock` that changes one behavior and leaves the rest to
`super()`, so the visible test cell never shows a correct `Dock`, which would give away Problem 1.
Each stands for one behavior a good set of tests checks:

| Broken version | What it gets wrong | Tested | The model test that catches it |
| :- | :- | :- | :- |
| `NewestFirst` | `rent` takes the newest bike | Visible | `test_rent_takes_the_bike_that_has_waited_longest` |
| `NeverFull` | `return_bike` never checks for a full dock | Visible | `test_a_full_dock_refuses_a_bike_and_stays_full` |
| `RefusedButAdded` | `return_bike` raises the right error, but adds the bike first | Hidden | The `dock.bikes` checks after each refusal |
| `EmptyRaises` | `rent` raises `IndexError` for an empty dock | Hidden | `test_an_empty_dock_rents_nothing` |
| `ZeroCapacity` | `Dock(name, 0)` is accepted | Hidden | `test_a_dock_needs_room_for_a_bike` |

- Tests that check only the order of renting and the refusal of a bike returned twice miss
  `NeverFull`. A visible test catches them.
- Tests without one for an empty dock, without one for a capacity of 0, or that use
  `pytest.raises` for a refusal but don't check the bikes afterwards, pass the visible tests.
  Only the hidden broken versions catch each of them.
- `NewestFirst` and `NeverFull` work by changing `self.bikes` in place. If a learner made `bikes`
  a property that returns a copy of another list, which the problem's "the attribute `bikes` is a
  list" doesn't forbid, those changes reach only the copy, and good tests can fail to catch the
  broken versions. A reviewer who sees that message with such a `Dock` should check the tests by
  hand.
- The check can't judge the tests' quality. A reviewer should look for one behavior per test,
  names that say what the behavior is, and `pytest.raises` with `match` where the message matters.

### Tools you used

The last cell isn't scored. The course's policy from Module 14 on allows AI tools if the learner
says which parts they wrote and can explain every line, so a reviewer should read the cell and, if
it names a tool, ask the learner to explain one of the parts it wrote.
