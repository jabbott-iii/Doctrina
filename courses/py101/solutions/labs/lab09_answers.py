# %% [markdown]
# # Lab 9: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L9.1
#
# From `trip/photos`, `..` is `trip`, where `plan.txt` is. From `trip/notes`, go up to `trip`,
# then down through `photos` and `beach`. In the last part, `cd ../..` from `trip/photos/beach`
# goes up two folders, back to `trip`, so `cd notes` ends in `trip/notes`. The common mistake is
# `../../plan.txt` for `p1`, from counting the file's own folder as a step up.

# %% tags=["answer-L9.1"]
p1 = "../plan.txt"
p2 = "../photos/beach/sunset.txt"
p3 = "notes"

# %% [markdown]
# ## Exercise L9.2
#
# Every argument is a string, so `+` joins them: `"2" + "3"` is `"23"`. With one argument,
# `sys.argv` is `['add.py', '2']`, and index 2 doesn't exist. Learners who answer `5` for `a1` have
# forgotten that arguments arrive as strings, as `input` gives them.

# %% tags=["answer-L9.2"]
a1 = "23"
a2 = "2three"
a3 = "IndexError"

# %% [markdown]
# ## Exercise L9.3
#
# The accumulator pattern over `sys.argv[1:]`, which leaves out the script's own name. Starting
# the total at `0.0` makes the output a float even with no arguments. Learners commonly loop over
# all of `sys.argv`, which tries `float("scratch/add.py")` and stops with a `ValueError`, or start
# at `0`, which prints `0` instead of `0.0` with no arguments.

# %% tags=["answer-L9.3"]
# %%writefile scratch/add.py
import sys

total = 0.0
for argument in sys.argv[1:]:
    total = total + float(argument)
print(total)

# %% [markdown]
# ## Exercise L9.4
#
# The two `print` lines move into `main`, and the guard calls it only when the file runs as a
# script. Learners sometimes put the guard but leave the `print` lines above it, at the top level,
# where they still run on import; or write `if __name__ == "main":`, without the underscores,
# which is never true, so `python shapes.py` prints nothing.

# %% tags=["answer-L9.4"]
# %%writefile scratch/shapes.py
"""Areas of simple shapes."""

import math


def rectangle_area(width, height):
    """Return the area of a width-by-height rectangle."""
    return width * height


def circle_area(radius):
    """Return the area of a circle of the given radius."""
    return math.pi * radius ** 2


def main():
    print("A 3 by 4 rectangle:", rectangle_area(3, 4))
    print(f"A circle of radius 1: {circle_area(1):.2f}")


if __name__ == "__main__":
    main()

# %% [markdown]
# ## Exercise L9.5
#
# `type=float` makes `argparse` convert the value and reject `hot` with its own error. A dash
# inside an option's name becomes an underscore, so `--to-celsius` arrives as `args.to_celsius`.
# Each direction checks its own absolute zero before converting. `argparse` treats `-40` as a
# value, not an option, because no option of this parser looks like a negative number.
#
# Common mistakes: `args.to-celsius`, which Python reads as `args.to` minus `celsius`; comparing
# with `<=` instead of `<`, which is harmless here; checking absolute zero only in Celsius, which
# lets `-460 --to-celsius` through; and `sys.exit` instead of `parser.error`, which exits with
# status 1, not 2, so the check fails.

# %% tags=["answer-L9.5"]
# %%writefile scratch/convert.py
"""Convert temperatures between Celsius and Fahrenheit."""

import argparse

ABSOLUTE_ZERO_C = -273.15
ABSOLUTE_ZERO_F = -459.67


def c_to_f(celsius):
    """Return the Fahrenheit temperature equal to celsius."""
    return celsius * 9 / 5 + 32


def f_to_c(fahrenheit):
    """Return the Celsius temperature equal to fahrenheit."""
    return (fahrenheit - 32) * 5 / 9


def main():
    parser = argparse.ArgumentParser(description="Convert a temperature.")
    parser.add_argument("value", type=float, help="the temperature to convert")
    parser.add_argument("--to-celsius", action="store_true",
                        help="convert from Fahrenheit to Celsius (default: Celsius to Fahrenheit)")
    args = parser.parse_args()
    if args.to_celsius:
        if args.value < ABSOLUTE_ZERO_F:
            parser.error(f"{args.value} F is below absolute zero")
        print(f"{args.value:.1f} F = {f_to_c(args.value):.1f} C")
    else:
        if args.value < ABSOLUTE_ZERO_C:
            parser.error(f"{args.value} C is below absolute zero")
        print(f"{args.value:.1f} C = {c_to_f(args.value):.1f} F")


if __name__ == "__main__":
    main()

# %% [markdown]
# ## Exercise L9.6
#
# Success is 0, an uncaught exception is 1, an `argparse` error is 2, `sys.exit` with a string
# prints it and gives 1, `sys.exit()` with nothing gives 0, and `sys.exit(3)` gives 3. The common
# mistake is `e4 = 0`, from thinking that a program that stops on purpose has succeeded.

# %% tags=["answer-L9.6"]
e1 = 0
e2 = 1
e3 = 2
e4 = 1
e5 = 0
e6 = 3

# %% [markdown]
# ## Exercise L9.7
#
# Subtracting dates gives a `timedelta`, whose `.days` is a whole number; adding one gives a date.
# `math.comb` was added in Python 3.8, which a learner finds on the `math` page. `count_sevens`
# seeds first, so the same seed always gives the same count. Learners commonly roll one die and
# double it (`2 * randint(1, 6)`), which can never make 7; that fails the range check. Another
# mistake is `randint(2, 12)`, which makes every total equally likely, so about 545 of 6,000 rolls
# come out 7, and the range check fails too.

# %% tags=["answer-L9.7"]
import math
import statistics

d1 = (date(2027, 3, 1) - date(2026, 12, 4)).days
d2 = date(2026, 12, 4) + timedelta(days=100)
d3 = date(2027, 1, 1).strftime("%A")
c1 = math.comb(49, 6)
m1 = statistics.median([3, 1, 4, 1, 5, 9, 2, 6])


def count_sevens(seed, rolls):
    """Seed random with seed, roll two dice rolls times, and return how many totals are 7."""
    random.seed(seed)
    sevens = 0
    for _ in range(rolls):
        if random.randint(1, 6) + random.randint(1, 6) == 7:
            sevens = sevens + 1
    return sevens


# %% [markdown]
# ## Exercise L9.8
#
# A new environment holds only Python and its standard library, so `import matplotlib` fails
# there. The versions come from the course environment, which setup pinned: matplotlib 3.11.2 and
# pytest 9.2.0. Learners who installed other versions see those in the cell that prints them, and
# the check compares with whatever is installed.

# %% tags=["answer-L9.8"]
has_matplotlib = False

# %% tags=["answer-L9.8-file"]
# %%writefile scratch/requirements.txt
matplotlib==3.11.2
pytest==9.2.0
