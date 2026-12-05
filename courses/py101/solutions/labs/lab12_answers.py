# %% [markdown]
# # Lab 12: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L12.1
#
# The last line gives `ValueError` and the message `could not convert string to float: 'n/a'`.
# The last frame is line 6, in `parse`, the line with `float(text)`. Reading the `File` lines from
# the top gives the chain: the script's own code called `main`, which called `summarize`, which
# called `parse`. The usual mistakes are giving the first frame's function (`main`) for `t2`, and
# writing the chain from the bottom up. Learners who answer `t2 = "float"` should note that
# built-in functions such as `float` don't get frames of their own.

# %% tags=["answer-L12.1"]
t1 = "ValueError"
t2 = "parse"
t3 = 6
t4 = ["<module>", "main", "summarize", "parse"]
t5 = "n/a"

# %% [markdown]
# ## Exercise L12.2
#
# `int("3.5")` is a `ValueError`, not a `TypeError`: the argument is a string, the right type,
# but its value isn't a whole number. `"8.5" * 2.0` is a `TypeError`, because a string can be
# repeated only a whole number of times (`"8.5" * 2` works). `math.sqrt(-1)` is a `ValueError`
# with the message `math domain error`; learners often guess `ArithmeticError` or a complex
# number. `(8.5).append(1)` is an `AttributeError`: floats have no `append` method.

# %% tags=["answer-L12.2"]
e1 = "ValueError"
e2 = "IndexError"
e3 = "KeyError"
e4 = "TypeError"
e5 = "AttributeError"
e6 = "FileNotFoundError"
e7 = "ValueError"
e8 = "NameError"

# %% [markdown]
# ## Exercise L12.3
#
# The `try` block holds only the conversion, and the range check sits in `else`, so a
# `ValueError` can only mean the text wasn't a whole number. `int(" 31 ")` is 31, because `int`
# ignores spaces around the digits. Common mistakes:
#
# - `except Exception` or a bare `except:`. The check passes `None`, which makes `int` raise
#   `TypeError`, and such a clause reports it as bad input instead of letting it through. If the
#   `try` block also holds `read(prompt)`, the clause catches the `EOFError` too, and the check
#   finds that `ask_number` asked again instead of letting the input end.
# - Returning the text instead of the number, or converting with `float`, which accepts `2.5`.
# - Calling `input` directly instead of `read`, which waits for a keyboard that the check doesn't
#   have; in JupyterLab, an input box appears under the cell.

# %% tags=["answer-L12.3"]
def ask_number(prompt, low, high, read=input):
    """Ask until the user types a whole number from low to high, and return it."""
    while True:
        text = read(prompt)
        try:
            number = int(text)
        except ValueError:
            print(f"{text!r} isn't a whole number.")
        else:
            if low <= number <= high:
                return number
            print(f"Type a number from {low} to {high}.")


# %% [markdown]
# ## Exercise L12.4
#
# For `"4"`, the `try` block succeeds, so `else` prints B, `finally` prints C, and the function
# goes on to print D and return 8. For `"x"`, `except` prints A and starts to return
# `"not a number"`, but `finally` runs first and prints C; D is never printed. The common mistake
# is `p2 = ["A"]`, from thinking that `return` skips `finally`.

# %% tags=["answer-L12.4"]
p1 = ["B", "C", "D"]
p2 = ["A", "C"]
p3 = "not a number"

# %% [markdown]
# ## Exercise L12.5
#
# `enumerate(..., start=2)` gives each row its line number in the file, because the header is
# line 1. The conversion is the only line in the `try` block, and the good row is added in `else`.
# Common mistakes are starting the count at 1, which gives `[2, 4, 6]`, catching `Exception`
# around the whole loop, which stops at the first bad row, and wrapping the `open` in the `try`
# statement, which turns a missing file into an empty result that looks like a file with no
# readings.

# %% tags=["answer-L12.5"]
def read_temperatures(path):
    """Return the good (station, temperature) rows of a CSV file, and the bad rows' lines."""
    readings = []
    bad_lines = []
    with open(path, newline="", encoding="utf-8") as file:
        for number, row in enumerate(csv.DictReader(file), start=2):
            try:
                temperature = float(row["temp_c"])
            except ValueError:
                bad_lines.append(number)
            else:
                readings.append((row["station"], temperature))
    return readings, bad_lines


# %% [markdown]
# ## Exercise L12.6
#
# Checking the number of fields before unpacking gives a clearer message than the one unpacking
# gives (`not enough values to unpack (expected 3, got 2)`), with the line itself in it. The range
# test uses the converted number, so it runs after `float`. Learners who write
# `if temperature < -90 or temperature > 60:` are right too. A common mistake is to catch the
# `ValueError` from `float` and return `None`, which `d1` shows the cost of: `sum` raises
# `TypeError: unsupported operand type(s) for +: 'float' and 'NoneType'`, far from the bad line.

# %% tags=["answer-L12.6"]
def parse_reading(line):
    """Return the station, date, and temperature in a line of a readings file."""
    fields = line.split(",")
    if len(fields) != 3:
        raise ValueError(f"expected 3 fields, found {len(fields)}: {line!r}")
    station, date, text = fields
    temperature = float(text)
    if not -90 <= temperature <= 60:
        raise ValueError(f"temperature out of range: {temperature}")
    return station, date, temperature


d1 = "TypeError"

# %% [markdown]
# ## Exercise L12.7
#
# `range(len(values) - size)` for 5 values and a run of 2 gives the starts 0 to 2, but the last
# run starts at 3, so the loop needs `range(len(values) - size + 1)`. Printing `start` in the
# loop, or stepping through it in the debugger, shows 0, 1, 2 and no 3. Shrinking helps here:
# `moving_average([1, 2], 2)` gives `[]` instead of `[1.5]`. Learners who loop over
# `range(len(values))` get a fifth, wrong mean, `[6.0, 7.0, 4.0, 6.0, 5.0]`: the last slice holds
# only 10, divided by 2.

# %% tags=["answer-L12.7"]
def moving_average(values, size):
    """Return the mean of each run of size values in a row."""
    means = []
    for start in range(len(values) - size + 1):
        window = values[start:start + size]
        means.append(sum(window) / size)
    return means


cause1 = "B"

# %% [markdown]
# ## Exercise L12.8
#
# `values.sort()` sorts the caller's own list, because `values` and `readings` are two names for
# one list (Module 7). Printing `readings` before and after the call shows the change. `sorted`
# makes a new list and leaves the argument alone. Learners who copy first, with
# `values = values.copy()`, are right too.

# %% tags=["answer-L12.8"]
def median(values):
    """Return the middle value of values, or the mean of the two middle ones."""
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 0:
        return (ordered[middle - 1] + ordered[middle]) / 2
    return ordered[middle]


cause2 = "B"

# %% [markdown]
# ## Exercise L12.9
#
# `row["rain_m"]` raises `KeyError` on every row, because the column is `rain_mm`, and
# `except Exception` catches it and skips the row, so the total stays 0. Changing the clause to
# `except Exception as error:` and printing `error` shows `'rain_m'` four times. The fix has two
# parts, and the check tests both: the right column name, and `except ValueError`, so that a
# misspelled or renamed column raises `KeyError` instead of quietly giving 0. Learners who fix
# only the name pass the first assertion and fail the second.

# %% tags=["answer-L12.9"]
def total_rain(path):
    """Return the total of the rain_mm column, skipping values that aren't numbers."""
    total = 0
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            try:
                total = total + float(row["rain_mm"])
            except ValueError:
                pass
    return total


cause3 = "B"
