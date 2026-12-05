# %% [markdown]
# # Lab 4: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L4.1
#
# With a step of 1, a range has `stop - start` values: 7 and 7. `range(0, 20, 5)` is 0, 5, 10, 15,
# and `range(20, 0, -5)` is 20, 15, 10, 5, so both have 4 values; the stop is excluded counting
# down too. `range(10, 3)` is empty, because the start is already past the stop with a step of 1.
# The common mistakes are 8 for `n2` and a last value of 10, 20, or 0, from including the stop.

# %% tags=["answer-L4.1"]
n1 = 7
n2 = 7
n3 = 4
n4 = 4
n5 = 0
last1 = 9
last2 = 15
last3 = 5

# %% [markdown]
# ## Exercise L4.2
#
# Nothing in the block changes `n`, so `n <= 10` stays true. Adding `n = n + 1` at the end of the
# block moves `n` toward 11. Learners who put the new line before `total = total + n` get `65`,
# because they add 2 to 11 instead of 1 to 10; the check catches it.

# %% tags=["answer-L4.2"]
# %%writefile scratch/total.py
total = 0
n = 1
while n <= 10:
    total = total + n
    n = n + 1
print(total)

# %% [markdown]
# ## Exercise L4.3
#
# `amount > 1000` is false at the start, so the block never runs. The loop should keep doubling
# while the amount hasn't yet passed 1,000. `amount < 1000` gives the same result here, because no
# power of 2 equals 1,000.

# %% tags=["answer-L4.3"]
# %%writefile scratch/doubling.py
amount = 1
doublings = 0
while amount <= 1000:
    amount = amount * 2
    doublings = doublings + 1
print(doublings, "doublings reach", amount)

# %% [markdown]
# ## Exercise L4.4
#
# | Pass | `n` | `n % 2 == 0` | `total` | `count` |
# | :- | :- | :- | :- | :- |
# | 1 | 2 | `True` | 2 | 1 |
# | 2 | 5 | `False` | 2 | 1 |
# | 3 | 8 | `True` | 10 | 2 |
# | 4 | 11 | `False` | 10 | 2 |
#
# The common mistake is to include 12, or to think `n` disappears after the loop.

# %% tags=["answer-L4.4"]
passes = 4
last_n = 11
final_total = 10
final_count = 2

# %% [markdown]
# ## Exercise L4.5
#
# `range(1, n + 1)` includes `n`; `range(1, n)` misses the last square, giving 14 instead of 30
# for 4, the most common mistake.

# %% tags=["answer-L4.5"]
# %%writefile scratch/squares.py
n = int(input("n: "))
total = 0
for number in range(1, n + 1):
    total = total + number * number
print(f"Sum of squares from 1 to {n}: {total}")

# %% [markdown]
# ## Exercise L4.6
#
# A counter that adds 1 for each vowel. Learners who test only `"aeiou"` miss the capital letters
# and get 0 for `AEIOU`.

# %% tags=["answer-L4.6"]
# %%writefile scratch/vowels.py
text = input("Text: ")
vowels = 0
for letter in text:
    if letter in "aeiouAEIOU":
        vowels = vowels + 1
print("Vowels:", vowels)

# %% [markdown]
# ## Exercise L4.7
#
# The search stops at the first divisor. Because the range ends at `number`, it always finds one,
# so `divisor` is always defined after the loop. Learners who use `range(2, number)` get a
# `NameError` for 2, whose range is then empty, and the wrong answer for primes.

# %% tags=["answer-L4.7"]
# %%writefile scratch/factor.py
number = int(input("Number: "))
for divisor in range(2, number + 1):
    if number % divisor == 0:
        break
print(f"Smallest factor of {number}: {divisor}")

# %% [markdown]
# ## Exercise L4.8
#
# The condition describes a bad answer, and the loop asks again while the answer is bad. The
# common mistake is `while players < 2 and players > 6`, which is never true, so the loop never
# runs.

# %% tags=["answer-L4.8"]
# %%writefile scratch/players.py
players = int(input("Players (2-6): "))
while players < 2 or players > 6:
    print("Please enter 2 to 6.")
    players = int(input("Players (2-6): "))
print(f"Starting a game for {players} players.")

# %% [markdown]
# ## Exercise L4.9
#
# `c1` is 4 × 5. In `c2` the inner loop runs `a` times, for `a` from 1 to 4: 1 + 2 + 3 + 4. In
# `c3`, `range(a, 3)` has 3, 2, then 1 values. Learners often multiply in `c2` and `c3` (16 and 9).

# %% tags=["answer-L4.9"]
c1 = 20
c2 = 10
c3 = 6

# %% [markdown]
# ## Exercise L4.10
#
# The outer loop makes the rows, the inner loop the products, and `print()` after the inner loop
# ends each row. Learners who indent `print()` into the inner loop print one product per line.

# %% tags=["answer-L4.10"]
# %%writefile scratch/table.py
size = int(input("Size: "))
for row in range(1, size + 1):
    for column in range(1, size + 1):
        print(f"{row * column:4}", end="")
    print()

# %% [markdown]
# ## Exercise L4.11
#
# A `while True:` loop with a counter, which ends with `break` on the right guess. The other form,
# `while guess != secret:`, needs a first guess before the loop. Learners commonly count from 0
# but forget to count the final, correct guess, or print `Correct!` inside the loop without
# stopping it.

# %% tags=["answer-L4.11"]
# %%writefile scratch/guess.py
import random
random.seed(7)
secret = random.randint(1, 100)
guesses = 0
while True:
    guess = int(input("Guess: "))
    guesses = guesses + 1
    if guess < secret:
        print("Too low")
    elif guess > secret:
        print("Too high")
    else:
        print("Correct! Guesses:", guesses)
        break
