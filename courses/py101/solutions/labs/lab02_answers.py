# %% [markdown]
# # Lab 2: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L2.1
#
# `9 / 3` is `3.0`, a float, because `/` always gives one; `3` is the common wrong answer. `9 // 4`
# is `2` and `9 % 4` is `1`. `9.0 // 4` is `2.0`: one float operand makes the result a float.
# `2 + 3 * 4 ** 2` runs `**` first (16), then `*` (48), then `+`: `50`. `-3 ** 2` is `-9`, because
# `**` runs before the minus sign; `9` is the common mistake. `"3" + "4"` joins two strings into
# `"34"`, and `"ab" * 2 + "c"` repeats, then joins: `"ababc"`.

# %% tags=["answer-L2.1"]
p1 = 3.0
p2 = 2
p3 = 1
p4 = 2.0
p5 = 50
p6 = -9
p7 = "34"
p8 = "ababc"

# %% [markdown]
# ## Exercise L2.2
#
# | After line | `a` | `b` | `c` |
# | :- | :- | :- | :- |
# | 1 | 2 | | |
# | 2 | 2 | 5 | |
# | 3 | 10 | 5 | |
# | 4 | 10 | 5 | 5 |
# | 5 | 10 | 10 | 5 |
#
# Learners who think `b` follows `a` after line 3 get `b = 12` at line 3, and every later value
# wrong.

# %% tags=["answer-L2.2"]
final_a = 10
final_b = 10
final_c = 5

# %% [markdown]
# ## Exercise L2.3
#
# `temp` keeps `left`'s first value before `left` changes. The order matters: copying `right` into
# `temp` first works too, but then the check's last assertion fails, because it asks for `left`'s
# value in `temp`, as the exercise says. Learners who type `left = "coffee"` and `right = "tea"`
# meet the instruction not to; the swap must work for any values.

# %% tags=["answer-L2.3"]
left = "tea"
right = "coffee"
temp = left
left = right
right = temp

# %% [markdown]
# ## Exercise L2.4
#
# `int` converts the typed text before `//` and `%`. Without it, `minutes // 60` raises
# `TypeError: unsupported operand type(s) for //: 'str' and 'int'`. Learners sometimes build the
# line with `+` and `str`, which works if every space is right; giving `print` five things is
# simpler.

# %% tags=["answer-L2.4"]
# %%writefile scratch/hours.py
minutes = int(input("Minutes: "))
print(minutes, "minutes is", minutes // 60, "hours and", minutes % 60, "minutes")

# %% [markdown]
# ## Exercise L2.5
#
# `age` is the string `"30"`, and `+` can't join a string and an integer: `TypeError: can only
# concatenate str (not "int") to str`. Converting with `int` fixes it. Converting with `float`
# prints `31.0`, which the check rejects.

# %% tags=["answer-L2.5-fix"]
# %%writefile scratch/age.py
age = int(input("How old are you? "))
print("Next year you will be", age + 1)

# %% tags=["answer-L2.5"]
kind = "TypeError"

# %% [markdown]
# ## Exercise L2.6
#
# The original prints `Total: 2.501.25`, because `+` joins the two strings. `float` converts each
# price; `int` would fail with a `ValueError` on `"2.50"`. The sum of 10 and 5 prints as `15.0`
# because both are floats.

# %% tags=["answer-L2.6"]
# %%writefile scratch/prices.py
# Adds the prices of two items.
first = float(input("First price: "))
second = float(input("Second price: "))
print("Total:", first + second)

# %% [markdown]
# ## Exercise L2.7
#
# Each line formats a label to 12 characters, lined up on the left, and an amount to 8, lined up
# on the right with two decimals. Unformatted, the total is `12.049999999999999`. Learners often
# forget that the width includes the decimal point and the digits, or type the spaces themselves.

# %% tags=["answer-L2.7"]
# %%writefile scratch/shop.py
# Prints a receipt for 4 pens, 2 notebooks, and 1 eraser.
pens = 4 * 1.15
notebooks = 2 * 3.40
eraser = 1 * 0.65
total = pens + notebooks + eraser
print(f"{'Pens':<12}{pens:>8.2f}")
print(f"{'Notebooks':<12}{notebooks:>8.2f}")
print(f"{'Eraser':<12}{eraser:>8.2f}")
print(f"{'Total':<12}{total:>8.2f}")

# %% [markdown]
# ## Exercise L2.8
#
# `math.isclose(total, 0.6)` is `True`, while `total == 0.6` is `False`, because `total` is
# `0.6000000000000001`. `round` sends a half to the even neighbor, so 0.5, 1.5, 2.5, and 3.5 give
# 0, 2, 2, and 4. The float stored for 2.675 is slightly below it, so `round(2.675, 2)` is `2.67`.
# The common mistakes are 1, 2, 3, 4 (rounding halves up) and `2.68`.

# %% tags=["answer-L2.8"]
equal = math.isclose(total, 0.6)
r1 = 0
r2 = 2
r3 = 2
r4 = 4
r5 = 2.67

# %% [markdown]
# ## Exercise L2.9
#
# `float`, not `int`, because the check types `37.5`. `.1f` writes `21` as `21.0`. Learners who
# write `9 / 5 * C + 32` get the same answers; learners who write `C * 9 / 5 + 32` without
# converting get a `TypeError`.

# %% tags=["answer-L2.9"]
# %%writefile scratch/convert.py
# Converts a temperature from Celsius to Fahrenheit.
celsius = float(input("Celsius: "))
fahrenheit = celsius * 9 / 5 + 32
print(f"{celsius:.1f} C = {fahrenheit:.1f} F")
