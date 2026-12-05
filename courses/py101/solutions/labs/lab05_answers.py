# %% [markdown]
# # Lab 5: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L5.1
#
# The parentheses make the addition run before the division. Without them, `a + b + c / 3` gives
# 47.0 for 18, 21, and 24. Learners who print the average instead of returning it see the right
# number, but the function returns `None`, and the check reports it.

# %% tags=["answer-L5.1"]
def average(a, b, c):
    """Return the average of a, b, and c."""
    return (a + b + c) / 3


# %% [markdown]
# ## Exercise L5.2
#
# `double_return(5)` returns 10 and prints nothing. `double_print(5)` prints `10` and returns
# `None`, so `b` is `None`, and the two lines print one line between them. `None + 1` raises
# `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'`. The common mistake is
# `b = 10`, from seeing `10` on the screen.

# %% tags=["answer-L5.2"]
a = 10
b = None
shown = 1
kind = "TypeError"

# %% [markdown]
# ## Exercise L5.3
#
# `return` replaces `print`. Learners sometimes keep the `print` and add a `return` after it,
# which works but prints as a side effect every time the function is used.

# %% tags=["answer-L5.3"]
def celsius_to_fahrenheit(celsius):
    """Return the temperature celsius, converted to Fahrenheit."""
    return celsius * 9 / 5 + 32


# %% [markdown]
# ## Exercise L5.4
#
# `s1`: `show` reads the global `x`. `s2`: `x = 20` creates a local `x` in `change`. `s3`: `y` is
# local to `make`. `s4`: `total = total + amount` makes `total` local throughout `add`, so reading
# it on the right raises `UnboundLocalError`; learners usually expect `5`, or a `NameError`. `s5`:
# the parameter `n` starts at 3 and becomes 30, and the global `n` is untouched.

# %% tags=["answer-L5.4"]
s1 = "10"
s2 = "10"
s3 = "NameError"
s4 = "UnboundLocalError"
s5 = "30 1"

# %% [markdown]
# ## Exercise L5.5
#
# `call3` needs a keyword only if it skips a parameter, which it doesn't: `describe_pet("Polly",
# "parrot")` works too. `call4` must skip `kind`, so it needs `age=5`; `describe_pet("Ace", 5)`
# makes `kind` 5 and gives "Ace is a 1-year-old 5.", the common mistake.

# %% tags=["answer-L5.5"]
call1 = describe_pet("Rex")
call2 = describe_pet("Tom", "cat", 3)
call3 = describe_pet("Polly", kind="parrot")
call4 = describe_pet("Ace", age=5)

# %% [markdown]
# ## Exercise L5.6
#
# `round(..., 2)` rounds to hundredths of a cup. The check asks only that the summary line starts
# with "Return", so "Returns" passes too, though PEP 257 prefers the command form, "Return". The
# common mistake is to leave out `round`, which fails on `grams_to_cups(10, 3)`.

# %% tags=["answer-L5.6"]
def grams_to_cups(grams, grams_per_cup=125):
    """Return the number of cups that grams of an ingredient fill, to 2 decimal places.

    grams_per_cup is how many grams of the ingredient fill one cup; 125 suits flour.
    """
    return round(grams / grams_per_cup, 2)


# %% [markdown]
# ## Exercise L5.7
#
# The tests below reach every branch, sit on both sides of 0 and 1, of 7 and 8, and include an
# early return (-3) and a very late one (30). Each mistake in the check changes the answer for at
# least one of them. Learners who test only 3, 10, and 0 reach every branch but catch none of the
# five mistakes: none of those values sits next to a boundary, and the uncapped version happens to
# give 5.00 for 10 days too.

# %% tags=["answer-L5.7"]
assert late_fee(-3) == 0.0
assert late_fee(0) == 0.0
assert late_fee(1) == 0.5
assert late_fee(3) == 1.5
assert late_fee(7) == 3.5
assert late_fee(8) == 5.0
assert late_fee(30) == 5.0
print("all tests passed")

# %% [markdown]
# ## Exercise L5.8
#
# Each function does one job, and `bill_text` only arranges the results of the others. The
# boundary test for `energy_cost` is 300 against 301. Learners commonly hard-code 300, 0.12, and
# 0.18 inside `energy_cost` instead of using its parameters, which the check's test with other
# rates catches, or end `bill_text`'s string with `"\n"`.

# %% tags=["answer-L5.8"]
def units_used(start_reading, end_reading):
    """Return the kWh used between two meter readings."""
    return end_reading - start_reading


def energy_cost(units, threshold=300, low_rate=0.12, high_rate=0.18):
    """Return the cost of units kWh: low_rate up to threshold, and high_rate above it."""
    if units <= threshold:
        return units * low_rate
    return threshold * low_rate + (units - threshold) * high_rate


def bill_total(units, days, daily_charge=0.45):
    """Return the energy cost of units kWh plus a charge for each day."""
    return energy_cost(units) + days * daily_charge


def bill_text(start_reading, end_reading, days):
    """Return the two lines of a bill for a period of days between two meter readings."""
    units = units_used(start_reading, end_reading)
    energy = energy_cost(units)
    total = bill_total(units, days)
    first_line = f"Used {units} kWh over {days} days"
    second_line = f"Energy {energy:.2f} + daily charges {total - energy:.2f} = {total:.2f}"
    return first_line + "\n" + second_line


# %% tags=["answer-L5.8-tests"]
assert math.isclose(energy_cost(300), 36.0)
assert math.isclose(energy_cost(301), 36.18)
assert units_used(100, 150) == 50
print("my tests passed")
