# PA1 answer key and review notes

`pa1.py`, paired with `pa1.ipynb`, is the source of PA1: the model solutions, the visible tests,
and the hidden tests. Learners receive `assignments/pa1/pa1.ipynb`, which
`tools/student_version.py` makes from it. Change the source, never the student version, and then
make the student version again.

Each test cell's points are earned when every test in it passes. The course has no grades: the
points help a learner, or a mentor reviewing their work, see where the gaps are. To run the
hidden tests on a learner's notebook, copy the hidden-test regions from the source's test cells
into theirs, or use nbgrader's autograder with the source as the release.

Problems 2b and 5b test the learner's own tests. Their check cells read the cell run just before
them through IPython's `In` list, so they pass only when run straight after the learner's test
cell, as the problem says; running the whole notebook from the top does that.

## Reasoning and common mistakes

### Problem 1: A temperature table

`range(start, stop + 1, step)` includes `stop` when the count reaches it. `range(start, stop,
step)`, the common mistake, drops the last line, and the visible test with -10 to 10 catches it.
Other mistakes: a newline after the last line, from adding `"\n"` to every line; and widths that
are right for positive numbers only. Building the string with a flag for the first line, as the
model does, or adding `"\n"` before every line but the first, both work.

### Problem 2: Shipping costs

The bands are inclusive at the top, so each condition is `<=`. Writing `<` puts 1 kg and 5 kg in
the next band; only the hidden tests check the boundaries exactly, because Problem 2b asks the
learner to. Doubling only the base 15.00 for express parcels over 20 kg, rather than the whole
cost, gives 33.00 instead of 36.00 for 24 kg; a hidden test catches it.

### Problem 2b: Test the shipping costs

The check runs the learner's tests on their own function first, then on seven versions of it
with one mistake planted in each. It plants each mistake by wrapping the learner's function, so
the visible check cell contains no complete solution to Problem 2. A learner whose function fails
a hidden test will usually find that one of their own tests fails too, which is the intent. Seven
planted mistakes need tests at 1 kg, at most 1.5
kg, 5 kg, at most 5.5 kg, a weight in (20, 20.5], any weight over 20, and an express parcel.
Learners who test one weight inside each band, plus an express parcel, reach every branch but
catch only two of the seven mistakes, which is the point of the problem: mistakes cluster at
boundaries. Learners who compare
`shipping_cost(20.5)` with `15.38` using `==` fail on the correct function; the problem says to
use `math.isclose` and not to round.

### Problem 3: Digit sums

`n % 10` and `n // 10` take the last digit off. `digit_steps` must stop when `n < 10`, so its
condition is `n >= 10`; `n > 10` returns 0 for 10, which a visible test catches. A loop of
`range(1, limit)` misses `limit`, and the visible test with 20 catches it, since 20's digit sum is
2. Learners who convert to strings (`sum(int(d) for d in str(n))`) get correct answers, but the
problem asks for `%` and `//`, which revisit LO-2.1; a reviewer can note it.

### Problem 3b: Counting passes

The numbers from 1 to 999 are 9 with one digit, 90 with two, and 900 with three, so the inner
loop runs 9 + 180 + 2,700 = 2,889 times. The common mistake is 2,997 (999 × 3), from assuming
every number has three digits.

### Problem 4: Reading a price

One digit after the point means tenths, so `"4.5"` is 450, not 405; a visible test catches that
mistake. The hidden tests check the invalid forms the statement lists (`"4."`, `".5"`, three
decimals, two points, signs, spaces) and leading zeros. A learner who uses `float` anyway gets
wrong answers as well as accepting `"1e3"`: `int(float("4.35") * 100)` is 434, because
`4.35 * 100` is `434.99999999999994`. That is the reason the problem forbids it.

### Problem 5: Savings in functions

`next_balance` holds the whole monthly step, and the other functions call it, so the arithmetic
lives in one place. The common mistakes are `while balance <= target`, which counts one month too
many when the target is reached exactly (the hidden test at 0% catches it), and
`range(1, months)` in `balance_after`, which does one month too few (a visible test catches it).
`plan_text` must report the balance in the month the target is reached, not the target itself.

### Problem 5b: Your tests

The check counts at least four `assert` statements and requires that the cell ran; it can't judge
their quality. A reviewer should look for answers worked out by hand, a rate of 0 to make them
easy, and a test on each side of a target that is reached exactly.
