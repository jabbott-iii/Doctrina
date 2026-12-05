# %% [markdown]
# # Lab 3: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L3.1
#
# `b1`: `2 > 5` is false, so `and` is false. `b2`: `not 7 > 3` is `False`, and `2 < 5` is `True`,
# so `or` is true; learners who read `not` as applying to the whole line answer `False`. `b3`
# means `3 < 5 and 5 < 4`, false. `b4`: `Z` (90) comes before `a` (97). `b5`: numbers compare by
# value. `b6`: a string never equals a number. `b7`: `5 >= 5` is true and `5 > 5` is false, so
# `not 5 > 5` is true. `b8`: floats are approximate (Module 2).

# %% tags=["answer-L3.1"]
b1 = False
b2 = True
b3 = False
b4 = True
b5 = True
b6 = False
b7 = True
b8 = False

# %% [markdown]
# ## Exercise L3.2
#
# Only zero, the empty string, and `None` count as false here. `"0"`, `" "`, and `"False"` are
# non-empty strings, so they count as true; these three are the common mistakes. `-1` is a
# non-zero number.

# %% tags=["answer-L3.2"]
t1 = False
t2 = True
t3 = False
t4 = True
t5 = True
t6 = False
t7 = True
t8 = False

# %% [markdown]
# ## Exercise L3.3
#
# `number % 2 == 0` is true for every even number, negative ones and zero included. Learners who
# test `number % 2 == 1` for odd get the right answer for `-3` too, because Python's `%` gives
# `1` for `-3 % 2`.

# %% tags=["answer-L3.3"]
# %%writefile scratch/parity.py
number = int(input("Number: "))
if number % 2 == 0:
    print(number, "is even")
else:
    print(number, "is odd")

# %% [markdown]
# ## Exercise L3.4
#
# `score >= 50` is true for every pass, merit, and distinction, so the original never reaches the
# other two branches. Checking the highest threshold first fixes it. Learners sometimes add upper
# limits with `and` instead, which works but is what the exercise rules out: the order alone is
# enough.

# %% tags=["answer-L3.4"]
# %%writefile scratch/grade.py
score = int(input("Score: "))
if score >= 85:
    print("Distinction")
elif score >= 70:
    print("Merit")
elif score >= 50:
    print("Pass")
else:
    print("Fail")

# %% [markdown]
# ## Exercise L3.5
#
# The original means `(answer == "yes") or "y"`, and `"y"` counts as true. Each side needs its own
# comparison. `Yes please` stops, because it equals neither word.

# %% tags=["answer-L3.5"]
# %%writefile scratch/proceed.py
answer = input("Continue? ")
if answer == "yes" or answer == "y":
    print("Continuing")
else:
    print("Stopping")

# %% [markdown]
# ## Exercise L3.6
#
# "Under 13" ends at 12, and "65 or over" starts at 65. The common mistake is 13 for the oldest
# child.

# %% tags=["answer-L3.6"]
oldest_child = 12
youngest_adult = 13
oldest_adult = 64
youngest_senior = 65

# %% [markdown]
# ## Exercise L3.7
#
# Four tests sit on the boundaries (12, 13, 64, 65), and each catches one of the check's
# mistakes; two more sit inside the child and senior bands, so every branch has a test away from
# a boundary too. Learners who test only 5, 30, and 80 reach every branch but catch none of the
# four mistakes.

# %% tags=["answer-L3.7"]
assert ticket_for(0) == "Child ticket: 5.00"
assert ticket_for(12) == "Child ticket: 5.00"
assert ticket_for(13) == "Adult ticket: 9.50"
assert ticket_for(30) == "Adult ticket: 9.50"
assert ticket_for(64) == "Adult ticket: 9.50"
assert ticket_for(65) == "Senior ticket: 6.00"
assert ticket_for(90) == "Senior ticket: 6.00"
print("all tests passed")

# %% [markdown]
# ## Exercise L3.8
#
# The narrowest rule comes first. A single condition works too:
# `year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)`. Learners who check `year % 4 == 0`
# first call 1900 and 2100 leap years, because that branch catches them before the century rule.

# %% tags=["answer-L3.8"]
# %%writefile scratch/leap.py
year = int(input("Year: "))
if year % 400 == 0:
    print(year, "is a leap year")
elif year % 100 == 0:
    print(year, "is not a leap year")
elif year % 4 == 0:
    print(year, "is a leap year")
else:
    print(year, "is not a leap year")
