# %% [markdown]
# # Lab 1: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L1.1
#
# `print` works the same everywhere, so snippet A shows `20` both ways. A script shows only what
# `print` shows, so snippet B shows nothing as a script; a notebook cell shows the value of its last
# line when that line is a calculation, so snippet B shows `20` in a cell. Snippet C shows `9` both
# ways: the script throws `4 * 5` away, and the cell's last line is a `print`, whose own value
# (`None`) a cell doesn't show. The common mistake is `cell_c = "20"` or `"20 9"`, from thinking a
# cell shows every calculation.

# %% tags=["answer-L1.1"]
script_a = "20"
script_b = "nothing"
script_c = "9"
cell_a = "20"
cell_b = "20"
cell_c = "9"

# %% [markdown]
# ## Exercise L1.2
#
# The third line gives `print` a string and a calculation. Typing `"2 + 2 = 4"` prints the right
# text but doesn't let Python add; the check looks for the calculation `2 + 2` outside quotes.

# %% tags=["answer-L1.2"]
# %%writefile scratch/intro.py
print("Hello, world!")
print("This is my first script.")
print("2 + 2 =", 2 + 2)

# %% [markdown]
# ## Exercise L1.3
#
# Each amount is a calculation. `print()` makes the empty line. Learners often type `3.6` or
# `7.20` themselves, or join a string and a number with `+`, which raises a `TypeError`.

# %% tags=["answer-L1.3"]
# %%writefile scratch/receipt.py
# Prints a receipt for 2 teas and 3 muffins.
print("Bakery receipt")
print("2 teas at 1.80:", 2 * 1.80)
print("3 muffins at 2.40:", 3 * 2.40)
print()
print("Total:", 2 * 1.80 + 3 * 2.40)

# %% [markdown]
# ## Exercise L1.4
#
# Without parentheses Python divides first: `150 / 3` is `50.0`, and `120 + 135 + 50.0` is
# `305.0`. Parentheses make it add first.

# %% tags=["answer-L1.4"]
average = (120 + 135 + 150) / 3

# %% [markdown]
# ## Exercise L1.5
#
# The second string has no closing quote, so the message ends in `SyntaxError: unterminated string
# literal (detected at line 2)`. The script printed nothing, not even line 1, because Python
# couldn't read the file.

# %% tags=["answer-L1.5-fix"]
# %%writefile scratch/welcome.py
print("Welcome to the course!")
print("Let's begin.")

# %% tags=["answer-L1.5"]
kind = "SyntaxError"
line = 2

# %% [markdown]
# ## Exercise L1.6
#
# `Print` with a capital P is a different name from `print`, so line 2 raises `NameError: name
# 'Print' is not defined. Did you mean: 'print'?`. Line 1 had already printed.

# %% tags=["answer-L1.6-fix"]
# %%writefile scratch/week.py
print("Minutes in a day:", 24 * 60)
print("Minutes in a week:", 7 * 24 * 60)

# %% tags=["answer-L1.6"]
kind = "NameError"
line = 2

# %% [markdown]
# ## Exercise L1.7
#
# `+` can't join a string and a number, so line 2 raises `TypeError: can only concatenate str (not
# "int") to str`. Giving `print` two things fixes it; `print` adds the space after the colon. A
# learner who keeps `"Seconds in an hour: "` with its trailing space and adds a comma gets two
# spaces, which the check reports.

# %% tags=["answer-L1.7-fix"]
# %%writefile scratch/hour.py
# Prints how many seconds there are in one hour.
print("Seconds in an hour:", 60 * 60)

# %% tags=["answer-L1.7"]
kind = "TypeError"
line = 2

# %% [markdown]
# ## Exercise L1.8
#
# Python reports the syntax error first, `'(' was never closed` on line 2, because it reads the
# whole file before running any of it; that's why even line 1 printed nothing. After the closing
# parenthesis is added, the script runs, prints line 1, and stops at the name error, `pritn`.

# %% tags=["answer-L1.8-fix"]
# %%writefile scratch/leap.py
print("Days in a leap year:", 365 + 1)
print("Hours in a leap year:", (365 + 1) * 24)

# %% tags=["answer-L1.8"]
first_kind = "SyntaxError"
