# ---
# jupyter:
#   description: Format a temperature table, price parcels and test every boundary,
#     count with digit sums, parse prices from text, and split a savings plan into functions.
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
# # PA1: Numbers, decisions, and functions
#
# **Objectives:** LO-1.2, LO-2.1, LO-2.3, LO-2.4, LO-3.1, LO-3.2, LO-3.3, LO-4.1, LO-4.2, LO-4.3,
# LO-4.4, LO-5.1, LO-5.3, and LO-5.4\
# **When:** after Module 5, as the [suggested pace](../../README.md#suggested-pace) places it\
# **Points:** 25, for scoring yourself; the course has no grades\
# **Time:** about 3 hours
#
# This assignment brings Modules 1 to 5 together. Each problem asks for one or more functions.
# Write each answer in the cell marked `# YOUR CODE HERE`, replacing the line
# `raise NotImplementedError()`. Each problem's test cell checks your answer with visible tests,
# which you can run as often as you like. A mentor who reviews your work can also run hidden
# tests, which check cases the problem describes but the visible tests don't, so read each problem
# closely and test those cases yourself.
#
# - Don't change or delete the test cells.
# - Return each answer; don't print it, unless a problem says to.
# - Before you finish, restart the kernel and run every cell from the top (**Kernel** > **Restart
#   Kernel and Run All Cells**), and check that every test cell prints `passed`.
# - The course policies apply. In particular, generative AI tools may not write any part of this
#   assignment; say in the last cell which tools you used, and how, or write "none".

# %%
import math
import sys

print("Python", sys.version.split()[0])

# %% [markdown]
# ## Problem 1: A temperature table (LO-1.2, LO-2.4, LO-4.2, 3 points)
#
# Write `temperature_table(start, stop, step=10)`. It **returns** a string with one line for each
# whole Celsius temperature from `start` to `stop`, counting up by `step`. `stop` is included when
# the count reaches it exactly. Each line shows the Celsius temperature right-aligned in 5
# characters, then ` C = `, then the Fahrenheit temperature with one decimal, right-aligned in 6
# characters, then ` F`. Put a newline (`"\n"`) between lines, but not after the last one.
# `step` is always positive; if `start` is greater than `stop`, return the empty string.
#
# Fahrenheit is $F = C \times 9/5 + 32$. For example, `temperature_table(-10, 10)` returns a string
# that prints as:
#
# ```text
#   -10 C =   14.0 F
#     0 C =   32.0 F
#    10 C =   50.0 F
# ```

# %% nbgrader={"grade": false, "grade_id": "temperature-table", "locked": false, "schema_version": 3, "solution": true, "task": false}
def temperature_table(start, stop, step=10):
    """Return a table of Celsius temperatures from start to stop and their Fahrenheit values."""
    ### BEGIN SOLUTION
    table = ""
    for celsius in range(start, stop + 1, step):
        fahrenheit = celsius * 9 / 5 + 32
        line = f"{celsius:5} C = {fahrenheit:6.1f} F"
        if table == "":
            table = line
        else:
            table = table + "\n" + line
    return table
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "temperature-table-tests", "locked": true, "points": 3, "schema_version": 3, "solution": false, "task": false}
assert temperature_table(-10, 10) == (
    "  -10 C =   14.0 F\n    0 C =   32.0 F\n   10 C =   50.0 F"
), "Check the widths, the spaces around C = and F, and that there is no newline at the end."
assert temperature_table(100, 100) == "  100 C =  212.0 F", "a table of one line"
assert temperature_table(37, 38, 1) == "   37 C =   98.6 F\n   38 C =  100.4 F"
### BEGIN HIDDEN TESTS
assert temperature_table(0, 20, 7) == (
    "    0 C =   32.0 F\n    7 C =   44.6 F\n   14 C =   57.2 F"
), "stop isn't reached exactly, so the table ends at 14"
assert temperature_table(5, 0) == "", "start is past stop"
assert temperature_table(-40, -40) == "  -40 C =  -40.0 F"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 2: Shipping costs (LO-3.1, LO-3.2, LO-5.3, 4 points)
#
# A courier charges by weight:
#
# | Weight | Cost |
# | :- | :- |
# | 1 kg or less | 4.50 |
# | More than 1 kg, up to and including 5 kg | 8.00 |
# | More than 5 kg, up to and including 20 kg | 15.00 |
# | More than 20 kg | 15.00, plus 0.75 for each kilogram over 20, fractions of a kilogram included |
#
# Express delivery costs twice as much. Write `shipping_cost(weight_kg, express=False)`, which
# returns the cost of a parcel. Weights are always greater than 0. Don't round the cost.

# %% nbgrader={"grade": false, "grade_id": "shipping-cost", "locked": false, "schema_version": 3, "solution": true, "task": false}
def shipping_cost(weight_kg, express=False):
    """Return the cost of shipping a parcel of weight_kg, doubled for express delivery."""
    ### BEGIN SOLUTION
    if weight_kg <= 1:
        cost = 4.50
    elif weight_kg <= 5:
        cost = 8.00
    elif weight_kg <= 20:
        cost = 15.00
    else:
        cost = 15.00 + 0.75 * (weight_kg - 20)
    if express:
        cost = cost * 2
    return cost
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "shipping-cost-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
assert math.isclose(shipping_cost(0.5), 4.50)
assert math.isclose(shipping_cost(3), 8.00)
assert math.isclose(shipping_cost(10), 15.00)
assert math.isclose(shipping_cost(24), 18.00), "4 kg over 20 at 0.75 each"
assert math.isclose(shipping_cost(3, express=True), 16.00), "express doubles the cost"
### BEGIN HIDDEN TESTS
assert math.isclose(shipping_cost(1), 4.50), "1 kg is in the first band"
assert math.isclose(shipping_cost(1.01), 8.00)
assert math.isclose(shipping_cost(5), 8.00), "5 kg is in the second band"
assert math.isclose(shipping_cost(5.01), 15.00)
assert math.isclose(shipping_cost(20), 15.00)
assert math.isclose(shipping_cost(20.5), 15.375), "fractions of a kilogram count"
assert math.isclose(shipping_cost(24, True), 36.00), "express applies above 20 kg too"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ### Problem 2b: Test the shipping costs (LO-3.3, LO-5.4, 3 points)
#
# In the next cell, write `assert` tests for `shipping_cost`, one per test. Reach every band and
# express delivery, and test both sides of each boundary, with weights no more than 0.5 kg apart.
# Compare costs with `math.isclose`. Run the cell: your tests should pass on your function.
#
# Then run the test cell **straight after** your test cell. It runs your tests again on seven
# versions of your `shipping_cost`, each with one mistake planted in it, and passes only if your
# tests catch all seven. Your tests must also pass on your own function: if one fails, work out
# whether the test or the function is wrong, and fix it.

# %% nbgrader={"grade": false, "grade_id": "shipping-tests", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
assert math.isclose(shipping_cost(0.5), 4.50)
assert math.isclose(shipping_cost(1), 4.50)
assert math.isclose(shipping_cost(1.5), 8.00)
assert math.isclose(shipping_cost(5), 8.00)
assert math.isclose(shipping_cost(5.5), 15.00)
assert math.isclose(shipping_cost(20), 15.00)
assert math.isclose(shipping_cost(20.5), 15.375)
assert math.isclose(shipping_cost(24), 18.00)
assert math.isclose(shipping_cost(3, express=True), 16.00)
### END SOLUTION
print("my tests passed")

# %% nbgrader={"grade": true, "grade_id": "shipping-tests-check", "locked": true, "points": 3, "schema_version": 3, "solution": false, "task": false}
my_tests = In[-2]  # The cell run just before this one.
assert "assert" in my_tests and "shipping_cost" in my_tests, (
    "Run your test cell, then run this cell straight after it."
)
learner_cost = shipping_cost


def planted(mistake):
    """Return a version of your shipping_cost with one mistake planted in it."""
    def cost_function(weight_kg, express=False):
        times = 2 if express else 1
        if mistake == "1 kg" and weight_kg == 1:
            return 8.00 * times
        if mistake == "1.5 kg" and 1 < weight_kg <= 1.5:
            return 4.50 * times
        if mistake == "5 kg" and weight_kg == 5:
            return 15.00 * times
        if mistake == "5.5 kg" and 5 < weight_kg <= 5.5:
            return 8.00 * times
        if mistake == "20.5 kg" and 20 < weight_kg <= 20.5:
            return 15.00 * times
        if mistake == "rate" and weight_kg > 20:
            return (15.00 + 0.50 * (weight_kg - 20)) * times
        if mistake == "express":
            return learner_cost(weight_kg)
        return learner_cost(weight_kg, express)
    return cost_function


mistakes = {
    "a 1 kg parcel costs 8.00": planted("1 kg"),
    "a 1.5 kg parcel costs 4.50": planted("1.5 kg"),
    "a 5 kg parcel costs 15.00": planted("5 kg"),
    "a 5.5 kg parcel costs 8.00": planted("5.5 kg"),
    "a 20.5 kg parcel costs 15.00": planted("20.5 kg"),
    "each kilogram over 20 costs 0.50": planted("rate"),
    "express costs the same as standard": planted("express"),
}
try:
    exec(my_tests)  # Your tests must pass on your own shipping_cost.
except AssertionError:
    raise AssertionError(
        "One of your tests fails on your own shipping_cost. Is the test or the function wrong?"
    ) from None
missed = []
try:
    for mistake, version in mistakes.items():
        shipping_cost = version
        try:
            exec(my_tests)
            missed.append(mistake)
        except AssertionError:
            pass
finally:
    shipping_cost = learner_cost
assert not missed, "Your tests pass even when " + "; and when ".join(missed)
print("passed")

# %% [markdown]
# ## Problem 3: Digit sums (LO-2.1, LO-4.1, LO-4.3, 3 points)
#
# The digit sum of a whole number is the sum of its digits: the digit sum of 9875 is
# 9 + 8 + 7 + 5 = 29. Write three functions. Use `%` and `//` to take a number apart, not strings.
#
# 1. `digit_sum(n)` returns the digit sum of `n`, a whole number of 0 or more. The digit sum of 0
#    is 0.
# 2. `digit_steps(n)` returns how many times you must replace `n` by its digit sum until it has a
#    single digit. 9875 takes 3 steps: 9875, then 29, then 11, then 2. A number of one digit takes
#    0 steps.
# 3. `count_with_digit_sum(limit, target)` returns how many of the numbers from 1 to `limit`,
#    inclusive, have a digit sum of `target`. From 1 to 20, three numbers have a digit sum of 2:
#    2, 11, and 20.
#
# <details>
# <summary>Hint</summary>
#
# `n % 10` is the last digit of `n`, and `n // 10` is `n` without its last digit.
# </details>

# %% nbgrader={"grade": false, "grade_id": "digit-sums", "locked": false, "schema_version": 3, "solution": true, "task": false}
def digit_sum(n):
    """Return the sum of the digits of the whole number n."""
    ### BEGIN SOLUTION
    total = 0
    while n > 0:
        total = total + n % 10
        n = n // 10
    return total
    ### END SOLUTION


def digit_steps(n):
    """Return how many digit sums it takes to bring n down to a single digit."""
    ### BEGIN SOLUTION
    steps = 0
    while n >= 10:
        n = digit_sum(n)
        steps = steps + 1
    return steps
    ### END SOLUTION


def count_with_digit_sum(limit, target):
    """Return how many numbers from 1 to limit have a digit sum of target."""
    ### BEGIN SOLUTION
    count = 0
    for number in range(1, limit + 1):
        if digit_sum(number) == target:
            count = count + 1
    return count
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "digit-sums-tests", "locked": true, "points": 3, "schema_version": 3, "solution": false, "task": false}
assert digit_sum(9875) == 29
assert digit_sum(7) == 7
assert digit_steps(9875) == 3
assert digit_steps(10) == 1, "10 becomes 1 in one step"
assert count_with_digit_sum(20, 2) == 3, "2, 11, and 20"
### BEGIN HIDDEN TESTS
assert digit_sum(0) == 0
assert digit_sum(1_000_000) == 1
assert digit_steps(7) == 0, "a single digit needs no steps"
assert digit_steps(0) == 0
assert digit_steps(99_999_999_999) == 3, "99, then 18, then 9"
assert count_with_digit_sum(100, 10) == 9, "19, 28, ..., 91"
assert count_with_digit_sum(999, 27) == 1, "only 999"
assert count_with_digit_sum(50, 0) == 0, "no number from 1 up has a digit sum of 0"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ### Problem 3b: Counting passes (LO-4.4, 1 point)
#
# Suppose `count_with_digit_sum(999, target)` is written with nested loops: an outer `for` loop
# over the numbers from 1 to 999, and an inner `while` loop that removes one digit per pass, as
# `digit_sum` does. How many times does the inner loop's body run in all, whatever `target` is?
# Work it out without running any code, and set `inner_runs` to your answer.

# %% nbgrader={"grade": false, "grade_id": "inner-runs", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
inner_runs = 9 * 1 + 90 * 2 + 900 * 3
### END SOLUTION

# %% nbgrader={"grade": true, "grade_id": "inner-runs-tests", "locked": true, "points": 1, "schema_version": 3, "solution": false, "task": false}
assert isinstance(inner_runs, int), "inner_runs should be a whole number"
### BEGIN HIDDEN TESTS
assert inner_runs == 2889, "9 one-digit, 90 two-digit, and 900 three-digit numbers"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 4: Reading a price (LO-2.3, LO-3.1, LO-3.2, LO-4.3, 5 points)
#
# A shop's prices arrive as text, such as `"4.50"`. Converting them with `float` would give a
# float, which can't store most amounts exactly, and would accept text that isn't a price, such as
# `"1e3"` or `"nan"`. Write `parse_cents(text)`, which turns a price into a whole number of
# cents, without using `float`.
#
# A valid price is one or more digits, optionally followed by a point (`.`) and one or two more
# digits. It has no spaces, signs, or other characters. Return the price in cents as an `int`:
# `"4.50"` and `"4.5"` both give `450`, `"12"` gives `1200`, and `"0.07"` gives `7`. For any
# other text, return `None`: `""`, `"4."`, `".5"`, `"4.567"`, `"4,50"`, `"-4"`, and `"abc"` are
# all invalid.
#
# <details>
# <summary>Hint 1</summary>
#
# Loop over the characters, and keep track of whether you have seen the point, the digits before
# it, and the digits after it. `int("7")` is `7`, and `ch in "0123456789"` asks whether `ch` is a
# digit.
# </details>
#
# <details>
# <summary>Hint 2</summary>
#
# Return `None` from inside the loop as soon as something is wrong. After the loop, check the
# counts: at least one digit before the point, and, if there was a point, one or two after it.
# </details>

# %% nbgrader={"grade": false, "grade_id": "parse-cents", "locked": false, "schema_version": 3, "solution": true, "task": false}
def parse_cents(text):
    """Return the price in text as a whole number of cents, or None if text isn't a price."""
    ### BEGIN SOLUTION
    whole = 0
    fraction = 0
    digits_before = 0
    digits_after = 0
    seen_point = False
    for character in text:
        if character == ".":
            if seen_point:
                return None
            seen_point = True
        elif character in "0123456789":
            if seen_point:
                fraction = fraction * 10 + int(character)
                digits_after = digits_after + 1
            else:
                whole = whole * 10 + int(character)
                digits_before = digits_before + 1
        else:
            return None
    if digits_before == 0:
        return None
    if seen_point and not 1 <= digits_after <= 2:
        return None
    if digits_after == 1:
        fraction = fraction * 10
    return whole * 100 + fraction
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "parse-cents-tests", "locked": true, "points": 5, "schema_version": 3, "solution": false, "task": false}
assert parse_cents("4.50") == 450
assert parse_cents("4.5") == 450, "one digit after the point means tenths"
assert parse_cents("12") == 1200
assert parse_cents("0.07") == 7
assert parse_cents("abc") is None
assert parse_cents("") is None
assert isinstance(parse_cents("19.99"), int), "return an int, not a float"
### BEGIN HIDDEN TESTS
assert parse_cents("4.") is None, "a point needs a digit after it"
assert parse_cents(".5") is None, "a price needs a digit before the point"
assert parse_cents("4.567") is None, "at most two digits after the point"
assert parse_cents("4,50") is None
assert parse_cents("-4") is None
assert parse_cents("4.5.0") is None, "only one point"
assert parse_cents(" 4") is None, "no spaces"
assert parse_cents("007") == 700, "leading zeros are fine"
assert parse_cents("0") == 0
assert parse_cents("1e3") is None
assert parse_cents("123456789.01") == 12_345_678_901
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 5: Savings in functions (LO-2.4, LO-4.1, LO-5.1, LO-5.3, LO-5.4, 5 points)
#
# This script works out how many months of saving it takes to reach a target. At the end of each
# month, the balance earns a month's interest, a twelfth of the yearly rate, and then the month's
# deposit goes in.

# %%
deposit = 200
annual_percent = 3.0
target = 5000

balance = 0
months = 0
while balance < target:
    balance = balance * (1 + annual_percent / 100 / 12) + deposit
    months = months + 1
print(f"After {months} months the balance is {balance:,.2f}")

# %% [markdown]
# Split the script into these functions, each with a docstring, and each using the ones before it
# where it can:
#
# 1. `next_balance(balance, deposit, annual_percent=3.0)` returns the balance one month later.
# 2. `balance_after(months, deposit, annual_percent=3.0)` returns the balance after `months` months,
#    starting from 0.
# 3. `months_to_reach(target, deposit, annual_percent=3.0)` returns how many months it takes for the
#    balance, starting from 0, to reach `target` or more. A target of 0 or less takes 0 months.
#    `deposit` is always positive.
# 4. `plan_text(target, deposit, annual_percent=3.0)` **returns** the line the script prints, such
#    as `"After 25 months the balance is 5,152.91"`.

# %% nbgrader={"grade": false, "grade_id": "savings", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
def next_balance(balance, deposit, annual_percent=3.0):
    """Return the balance a month later: a month's interest, then the deposit."""
    return balance * (1 + annual_percent / 100 / 12) + deposit


def balance_after(months, deposit, annual_percent=3.0):
    """Return the balance after months of deposits, starting from 0."""
    balance = 0
    for month in range(months):
        balance = next_balance(balance, deposit, annual_percent)
    return balance


def months_to_reach(target, deposit, annual_percent=3.0):
    """Return how many months of deposits it takes to reach target, starting from 0."""
    balance = 0
    months = 0
    while balance < target:
        balance = next_balance(balance, deposit, annual_percent)
        months = months + 1
    return months


def plan_text(target, deposit, annual_percent=3.0):
    """Return a sentence saying when the balance first reaches target, and what it is then."""
    months = months_to_reach(target, deposit, annual_percent)
    balance = balance_after(months, deposit, annual_percent)
    return f"After {months} months the balance is {balance:,.2f}"
### END SOLUTION

# %% nbgrader={"grade": true, "grade_id": "savings-tests", "locked": true, "points": 5, "schema_version": 3, "solution": false, "task": false}
for function in [next_balance, balance_after, months_to_reach, plan_text]:
    assert function.__doc__, f"give {function.__name__} a docstring"
assert math.isclose(next_balance(0, 100), 100)
assert math.isclose(next_balance(1000, 100, 12), 1110), "1% a month on 1000, then 100"
assert math.isclose(balance_after(12, 100, 0), 1200)
assert math.isclose(balance_after(12, 100), 1216.6382765402927)
assert months_to_reach(5000, 200) == 25
assert plan_text(5000, 200) == "After 25 months the balance is 5,152.91"
### BEGIN HIDDEN TESTS
assert balance_after(0, 100) == 0, "no months, no money"
assert math.isclose(balance_after(2, 100, 12), 201), "100, then 100 * 1.01 + 100"
assert months_to_reach(1200, 100, 0) == 12, "exactly reaching the target counts"
assert months_to_reach(1201, 100, 0) == 13
assert months_to_reach(0, 100) == 0, "a target of 0 is reached at once"
assert months_to_reach(-50, 100) == 0
assert months_to_reach(10_000, 100, 6) == 82
assert plan_text(1200, 100, 0) == "After 12 months the balance is 1,200.00"
assert plan_text(0, 100) == "After 0 months the balance is 0.00"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ### Problem 5b: Your tests (LO-5.4, 1 point)
#
# Write at least four `assert` tests of your own for the functions above, in the next cell, with
# answers you worked out by hand. Use a rate of 0 where it makes the arithmetic easy. Then run the
# test cell straight after it.

# %% nbgrader={"grade": false, "grade_id": "savings-my-tests", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
assert math.isclose(next_balance(100, 50, 0), 150)
assert math.isclose(balance_after(3, 10, 0), 30)
assert months_to_reach(30, 10, 0) == 3
assert months_to_reach(31, 10, 0) == 4
assert plan_text(30, 10, 0) == "After 3 months the balance is 30.00"
### END SOLUTION
print("my tests passed")

# %% nbgrader={"grade": true, "grade_id": "savings-my-tests-check", "locked": true, "points": 1, "schema_version": 3, "solution": false, "task": false}
my_tests = In[-2]  # The cell run just before this one.
assert my_tests.count("assert ") >= 4, "Write at least four assert tests, then run this cell."
assert "NotImplementedError" not in my_tests, "Replace the raise line with your tests."
print("passed")

# %% [markdown]
# ## Tools you used
#
# Say which tools you used for this assignment, generative AI tools included, and how, or write
# "none".
#
# *Your answer here.*
