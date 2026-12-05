# %% [markdown]
# # Lab 16: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L16.1
#
# Calling `numbered` runs nothing, so `events` is still empty. `next` runs the body from the top
# to the first `yield`: it records `start` and `yield 1`, hands out `"1. tea"`, and pauses.
# `list` calls `next` until the generator ends: the loop records `yield 2` and hands out
# `"2. milk"`, then the loop ends, the body records `end`, and the generator raises
# `StopIteration`, which ends `list`. `rest` holds only `"2. milk"`, because `"1. tea"` was taken
# by `next`, and `again` is empty. Learners who answer `e1 = ["start"]` think calling the function
# runs it up to the first `yield`; learners who leave out `"end"` from `e3` miss that the body
# runs to its end on the call that finds no more items.

# %% tags=["answer-L16.1"]
e1 = []
e2 = ["start", "yield 1"]
e3 = ["start", "yield 1", "yield 2", "end"]
r1 = "1. tea"
r2 = ["2. milk"]
r3 = []

# %% [markdown]
# ## Exercise L16.2
#
# `running_total` keeps the total in a local variable, which survives between `yield`s. `chunks`
# fills a new list for each chunk and yields it when it is full; after the loop it yields what is
# left only if something is. Common mistakes: yielding `chunk` and then calling `chunk.clear()`,
# which empties the list the caller already received, so every chunk ends up the same list (the
# check shows `[[6], [6], [6]]`); yielding the last chunk without checking that it isn't empty,
# which gives `chunks(range(4), 2)` an extra `[]`; and building a list of all the chunks before
# yielding any, which `guarded` stops. `len(items)` raises `TypeError` for a generator, and
# `items[i:i + size]` raises `TypeError: 'generator' object is not subscriptable`.

# %% tags=["answer-L16.2"]
def running_total(numbers):
    """Yield the total so far after each number."""
    total = 0
    for number in numbers:
        total += number
        yield total


def chunks(items, size):
    """Yield lists of size items, and a last, shorter list of what is left."""
    chunk = []
    for item in items:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk

# %% [markdown]
# ## Exercise L16.3
#
# The list version holds about 90,000 sizes at its peak, a few megabytes; the streaming version
# holds two numbers and one line at a time. With the key, the measuring cell printed `with a
# list: 3,325 KB, streaming: 9.0 KB` on the machine the reading names. Both functions divide the
# same integer total by the same integer count, so their results are equal exactly, not only
# close. Common mistakes: calling `len(lines)` in the streaming version, which raises
# `TypeError: object of type 'generator' has no len()`; going through `lines` twice, once for the
# total and once for the count, which gives a count of 0 the second time, because the generator is
# used up; and letting `ZeroDivisionError` escape instead of raising `ValueError`.

# %% tags=["answer-L16.3"]
def mean_size_with_list(lines):
    """Return the mean size of the status-200 responses, keeping the sizes in a list."""
    sizes = [request["size"] for request in parse(lines) if request["status"] == 200]
    if not sizes:
        raise ValueError("no successful responses")
    return sum(sizes) / len(sizes)


def mean_size_streaming(lines):
    """Return the mean size of the status-200 responses, in one pass with no list."""
    count = 0
    total = 0
    for request in parse(lines):
        if request["status"] == 200:
            count += 1
            total += request["size"]
    if count == 0:
        raise ValueError("no successful responses")
    return total / count

# %% [markdown]
# ## Exercise L16.4
#
# `first_paths` filters with a generator expression and lets `islice` stop after `n` matches, so
# it reads exactly up to the `n`th match. `errors_per_day` counts each day's group with a
# generator expression; `sum` of `True` and `False` values counts the `True` ones, because `True`
# is 1 and `False` is 0, and `sum(1 for request in group if request["status"] >= 500)` works as
# well. Every day appears, because `groupby` gives a group for every day, errors or not.
# `server_errors_in` joins the sources with `chain(*sources)`, which spreads the tuple of sources
# into separate arguments; `chain(sources)` would treat the tuple itself as the one iterable, and
# `parse` would get whole generators instead of lines, failing with `AttributeError:
# 'generator' object has no attribute 'split'`. `none_missing` uses `all`, which stops at the
# first `False`. Common mistakes: `list(parse(lines))` first, which reads the whole log and fails
# the `guarded` checks; and `errors_per_day` with a dictionary that only adds days with errors,
# which leaves out days with none.

# %% tags=["answer-L16.4"]
def first_paths(lines, status, n):
    """Return the paths of the first n requests with this status."""
    matching = (request["path"] for request in parse(lines) if request["status"] == status)
    return list(islice(matching, n))


def errors_per_day(lines):
    """Return the number of server errors on each day in the log."""
    counts = {}
    for day, group in groupby(parse(lines), key=lambda request: request["day"]):
        counts[day] = sum(request["status"] >= 500 for request in group)
    return counts


def server_errors_in(*sources):
    """Yield the server errors in each source of log lines, one source after another."""
    for request in parse(chain(*sources)):
        if request["status"] >= 500:
            yield request


def none_missing(lines):
    """Return True if no request has status 404."""
    return all(request["status"] != 404 for request in parse(lines))

# %% [markdown]
# ## Exercise L16.5
#
# `make_threshold` needs no `nonlocal`, because `is_large` only reads `limit`. `make_averager`
# assigns to `count` and `total`, so `add` must declare them `nonlocal`; without that line, the
# first call raises `UnboundLocalError: cannot access local variable 'count' where it is not
# associated with a value`. A common mistake is to keep the count and the total in global
# variables, which makes every averager share them: the check's `wind(7)` then returns the mean of
# 10, 20, 0, and 7.

# %% tags=["answer-L16.5"]
def make_threshold(limit):
    """Return a function that tells whether a request's size is at least limit bytes."""

    def is_large(request):
        return request["size"] >= limit

    return is_large


def make_averager():
    """Return a function that returns the mean of every number it has been given."""
    count = 0
    total = 0

    def add(value):
        nonlocal count, total
        count += 1
        total += value
        return total / count

    return add

# %% [markdown]
# ## Exercise L16.6
#
# The wrapper's `args` is already a tuple, so it can be the dictionary key as it is. The cache
# dictionary lives in the closure, so each decorated function has its own. `paths(3, 3)` reaches
# every pair `(rows, cols)` with both from 0 to 3, except `(0, 0)`: a call with `rows == 0` or
# `cols == 0` returns without recursing, so no call ever subtracts its way down to both being 0.
# That is 4 × 4 − 1 = 15 misses. Learners often answer 16, counting `(0, 0)`, or 20, the result.
# Common mistakes in `memoized`: creating the dictionary inside `wrapper`, which makes a new, empty
# cache on every call, so the check finds the body ran 4 times; and leaving out
# `functools.wraps`, which makes `square.__name__` `"wrapper"`.

# %% tags=["answer-L16.6"]
def memoized(function):
    """Remember function's result for each tuple of arguments."""
    results = {}

    @functools.wraps(function)
    def wrapper(*args):
        if args not in results:
            results[args] = function(*args)
        return results[args]

    return wrapper


misses = 15

# %% [markdown]
# ## Exercise L16.7
#
# In the first run, the outer block enters, records `"A"` (the value `yield` handed out, which
# `as` names `label`), then the inner block enters and exits inside it, and the outer one exits
# last. In the second, `raise` skips `"after"`, and the exception is raised inside the generator at
# its `yield`: the `finally` records `"exit c"` before the exception leaves the `with` statement
# and reaches `except`. In `temporarily`, the key's absence must be remembered before the block
# runs, because afterwards there is no way to tell. Common mistakes: restoring the old value
# after the `yield` without `finally`, which the last check catches; and restoring with
# `dictionary[key] = dictionary.get(key)`, or setting the old value to `None` for a missing key,
# which leaves `"debug": None` in the dictionary instead of removing it.

# %% tags=["answer-L16.7"]
c1 = ["enter a", "A", "enter b", "inside", "exit b", "exit a"]
c2 = ["enter c", "before", "exit c", "caught"]


@contextmanager
def temporarily(dictionary, key, value):
    """Set dictionary[key] to value for the with block, then restore it."""
    had_key = key in dictionary
    old_value = dictionary.get(key)
    dictionary[key] = value
    try:
        yield
    finally:
        if had_key:
            dictionary[key] = old_value
        else:
            del dictionary[key]
