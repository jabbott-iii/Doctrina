# %% [markdown]
# # Lab 17: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L17.1
#
# The first `UPDATE` changes every row whose quantity is more than 2: pens (12) and pads (3), so
# `changed` is 2, and the quantities become 11, 2, and 0. In the `try`, tape's update works, but
# pads' would make it 2 − 5 = −3, which the `CHECK` refuses with `IntegrityError`. The `with`
# block rolls back everything it did, tape's update included, so `final` holds the quantities
# from before the `try`, ordered by item. No row is named glue, so `fetchone` returns `None`, not
# `(None,)` or `0`. Learners who answer `("tape", 10)` think each statement is saved as it runs;
# learners who answer `p1 = 3` count the rows the `WHERE` looked at, not the rows it matched.

# %% tags=["answer-L17.1"]
p1 = 2
p2 = [("pads", 2), ("pens", 11), ("tape", 0)]
p3 = None

# %% [markdown]
# ## Exercise L17.2
#
# `INTEGER PRIMARY KEY` makes SQLite fill in `id`; `NOT NULL` on the other three columns refuses
# a missing value; the `CHECK` refuses a negative rainfall; and `UNIQUE (station, day)` refuses a
# second reading for the same pair. `executemany` inside `with connection:` adds every row in one
# transaction, so one refused row rolls back the rows before it, and the exception continues to
# the caller. `executemany` takes any iterable, so a generator works.
#
# Common mistakes: a loop of `execute` calls with `connection.commit()` after each one, which
# saves the rows before the bad one (the check says the reading before it should be gone); a
# `try`/`except` around the inserts that hides the `IntegrityError`; leaving out `NOT NULL`, which
# lets `None` through; and `CHECK (rain_mm > 0)`, which refuses a dry day's 0.0: the check's last
# call starts with one, and the next exercise's `READINGS` holds three.

# %% tags=["answer-L17.2"]
def create_readings(connection):
    """Create the readings table."""
    connection.execute("""
        CREATE TABLE readings (
            id INTEGER PRIMARY KEY,
            station TEXT NOT NULL,
            day TEXT NOT NULL,
            rain_mm REAL NOT NULL CHECK (rain_mm >= 0),
            UNIQUE (station, day)
        )
    """)


def add_readings(connection, rows):
    """Add (station, day, rain_mm) readings, all of them or none."""
    with connection:
        connection.executemany(
            "INSERT INTO readings (station, day, rain_mm) VALUES (?, ?, ?)", rows
        )

# %% [markdown]
# ## Exercise L17.3
#
# `GROUP BY station` makes one row per station, `SUM(rain_mm)` adds each group's readings, and
# `ORDER BY station` puts them in alphabetical order, which the dictionary keeps. The sums are
# floats, so `round` matters: Mill Lane's 0.8 + 0.0 + 6.6 comes back from SQLite as
# 7.3999999999999995. `correct_reading` uses `AND` to match both columns, and checks `rowcount`
# after the `with` block: 0 means nothing matched, which isn't an error to SQLite, so the function
# raises `LookupError` itself.
#
# Common mistakes: `SELECT station, rain_mm` and adding up in Python, which works but isn't what
# the exercise asks; leaving out `ORDER BY`, which happens to give alphabetical order here but
# isn't promised; an `UPDATE` with `WHERE station = ?` only, which changes every day's reading
# for that station; and checking `cursor.fetchone()` instead of `rowcount`, which is always
# `None` after an `UPDATE`.

# %% tags=["answer-L17.3"]
def rain_by_station(connection):
    """Return each station's total rainfall, in mm, rounded to one decimal place."""
    query = "SELECT station, SUM(rain_mm) FROM readings GROUP BY station ORDER BY station"
    return {station: round(total, 1) for station, total in connection.execute(query)}


def correct_reading(connection, station, day, rain_mm):
    """Change one reading's rain_mm, or raise LookupError if there is no such reading."""
    with connection:
        cursor = connection.execute(
            "UPDATE readings SET rain_mm = ? WHERE station = ? AND day = ?",
            (rain_mm, station, day),
        )
    if cursor.rowcount == 0:
        raise LookupError(f"no reading for {station} on {day}")

# %% [markdown]
# ## Exercise L17.4
#
# With `attack = "x' OR '1'='1"`, the f-string builds `... WHERE station = 'x' OR '1'='1' ORDER
# BY day`: the name's first `'` closes the string the f-string opened, `OR '1'='1'` is true for
# every row, and the f-string's own closing `'` completes `'1'`. Any always-true condition works,
# for example `"' OR 1=1 OR '"`. With a placeholder, the whole name is one value, which matches no
# station.
#
# Common mistakes: `"x' OR 1=1"`, which leaves the f-string's closing quotation mark unmatched
# and raises `OperationalError: unrecognized token`; and a "safe" version that escapes or removes
# quotation marks itself, which the check catches with `"St. Mary's"` when the apostrophe is
# removed.

# %% tags=["answer-L17.4"]
attack = "x' OR '1'='1"


def readings_for(connection, station):
    """Return (day, rain_mm) for each of a station's readings, in order of day."""
    query = "SELECT day, rain_mm FROM readings WHERE station = ? ORDER BY day"
    return connection.execute(query, (station,)).fetchall()

# %% [markdown]
# ## Exercise L17.5
#
# `get_json` is the reading's, with a shorter default timeout. `fetch_station` quotes the name,
# so `Mill Lane` becomes `Mill%20Lane`, then sorts the `HTTPError`s by status: 404 becomes `None`,
# 401 becomes a `PermissionError` whose message says what to fix, and anything else is raised
# again with a bare `raise`. `from error` keeps the original `HTTPError` as the new exception's
# cause, so a traceback shows both (Module 12).
#
# Common mistakes: an f-string URL without `quote`, which raises `http.client.InvalidURL` for
# `Mill Lane`; `except URLError` around everything, which also catches `HTTPError` and hides the
# 500; returning `None` for every `HTTPError`, which makes a wrong key look like a missing
# station; and forgetting to pass `timeout` to `urlopen`, which the timing check catches.

# %% tags=["answer-L17.5"]
def get_json(url, key, timeout=2.0):
    """Return the JSON at url, sending key in the X-API-Key header."""
    request = Request(url, headers={"Accept": "application/json", "X-API-Key": key})
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def fetch_station(base_url, name, key):
    """Return a station's JSON, None if there is no such station, or raise."""
    try:
        return get_json(f"{base_url}/stations/{quote(name)}", key)
    except HTTPError as error:
        if error.code == 404:
            return None
        if error.code == 401:
            raise PermissionError("the weather service refused the API key") from error
        raise

# %% [markdown]
# ## Exercise L17.6
#
# The loop counts attempts from 1. `except HTTPError` must come before the `except` for `URLError`,
# because `HTTPError` is a subclass of `URLError`: in the other order, the `URLError` clause
# catches every 404 and tries it again. A failure on the last attempt is raised with a bare
# `raise`, which keeps its traceback; otherwise the loop sleeps `wait * 2 ** (attempt - 1)`
# seconds, which gives 0.5 and 1.0 for `wait=0.5`. The function can't reach the line after the
# loop, because the last attempt either returns or raises.
#
# Common mistakes: the `except` clauses in the wrong order, which the 404 check catches; sleeping
# after the last attempt too, which the `sleep.call_count` check catches; the same wait every
# time; catching `Exception`, which retries a 404, and even a bug in the code; and leaving
# `URLError` out of the errors to retry. The check catches each one.

# %% tags=["answer-L17.6"]
def get_with_retries(url, key, attempts=3, wait=1.0, timeout=2.0):
    """Return the JSON at url, trying again after errors that might go away."""
    for attempt in range(1, attempts + 1):
        try:
            return get_json(url, key, timeout)
        except HTTPError as error:
            if error.code not in {429, 503} or attempt == attempts:
                raise
        except (URLError, TimeoutError):
            if attempt == attempts:
                raise
        time.sleep(wait * 2 ** (attempt - 1))

# %% [markdown]
# ## Exercise L17.7
#
# `api_key` is the reading's, with another variable. The tests patch `urlopen` where `get_json`
# looks it up, `__main__`, so no request leaves the notebook, and check the sentence a person
# would see. Patching `get_json` or `fetch_station` instead works too.
#
# Common mistakes: patching `"urllib.request.urlopen"`, which leaves `__main__`'s `urlopen` alone,
# so the test makes a real request, which the server refuses with a 401 because of the test's
# made-up key, and the test fails with `PermissionError`; `os.environ["LAB17_KEY"]`, which raises
# `KeyError`, not `RuntimeError`, when the variable is missing; tests that call `describe_station`
# without a `patch`, which pass on the broken versions too; and writing both tests with
# `URLError`, which `catches_only_urlerror` passes.

# %% tags=["answer-L17.7"]
def api_key():
    """Return the API key from the environment variable LAB17_KEY."""
    key = os.environ.get("LAB17_KEY", "")
    if not key:
        raise RuntimeError("set the environment variable LAB17_KEY to your API key")
    return key


DOWN = "The weather service didn't answer; try again later."


def test_describe_when_the_service_is_down():
    with patch("__main__.urlopen", side_effect=URLError("connection refused")):
        assert describe_station(BASE, "Harbor", "any-key") == DOWN


def test_describe_when_the_service_is_slow():
    with patch("__main__.urlopen", side_effect=TimeoutError("timed out")):
        assert describe_station(BASE, "Harbor", "any-key") == DOWN
