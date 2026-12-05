---
description: "Ungraded PY101 Module 1 exercises with answers: choose how to run Python, predict
  output and arithmetic, write a script, and read error messages."
---

# Module 1 practice

These exercises practice what the [Module 1 reading](index.md) explained. They aren't graded. Work
each one on paper or in your head first, then check your answer, and only then run the code to
confirm it, in the interactive interpreter, a notebook cell, or a script. The answers are in the
collapsed blocks; open one only after you have an answer of your own.

## Worked example: predicting a script's output

What does this script print?

```python
print("Start")
10 + 5
print("Sum:", 10 + 5)
print("10 + 5")
```

1. Line 1 prints the string `Start`.
2. Line 2 works out `15` and throws it away: a script shows only what `print` shows.
3. Line 3 gives `print` a string and a calculation. It prints the string, a space, and the result:
   `Sum: 15`.
4. Line 4 gives `print` a string. The quotes make `10 + 5` text, so Python prints it as written.

So it prints:

```text
Start
Sum: 15
10 + 5
```

### Exercise 1.1 (LO-1.1, LO-1.2, ★, about 10 minutes)

The first part is done for you. Predict what each script prints.

1. `print("3 * 4")` then `print(3 * 4)` prints `3 * 4` and then `12`: the first is a string, and
   the second is a calculation.
2. `print("a", "b")` then `print()` then `print("c")`
3. `5 - 2` then `print(5 - 2 - 1)`
4. `print("Area:", 3 * 4, "square meters")`

<details>
<summary>Hint</summary>

Ask of each line: is it a `print`, and is each thing inside the `print` in quotes or not?
</details>

<details>
<summary>Answer</summary>

2. `a b`, then an empty line, then `c`.
3. Only `2`. The first line's value is thrown away, and `5 - 2 - 1` runs from left to right:
   `3 - 1` is `2`.
4. `Area: 12 square meters`. `print` puts one space between each of its three things.
</details>

### Exercise 1.2 (LO-1.1, ★, about 10 minutes)

For each job, choose the way to run Python that suits it best (the interactive interpreter, a
notebook, or a script), and give one reason.

1. You want to check whether `10 / 4` gives `2` or `2.5`.
2. You are writing a program that prints a timetable, which a friend will run on their computer
   every week.
3. You are working through a lab, trying each step and reading the result before the next.

<details>
<summary>Answer</summary>

1. The interactive interpreter: it's one quick question, and the interpreter shows the value
   without `print`. (It gives `2.5`.)
2. A script: it is kept in a file, can be run again every week, and can be given to someone else.
3. A notebook: each step's code, its output, and your notes stay together, in order.
</details>

## Worked example: the order of operations

What does `print(2 + 10 / 5 * 2)` print?

1. `/` and `*` come before `+`, and run from left to right: first `10 / 5`, which is `2.0`.
2. Then `2.0 * 2`, which is `4.0`.
3. Then `2 + 4.0`, which is `6.0`. The result has a decimal point because `/` made one.

It prints `6.0`.

### Exercise 1.3 (LO-1.2, ★, about 10 minutes)

Predict what each line prints. The first is partly done: finish it.

1. `print(20 - 4 * 3)`: `4 * 3` runs first and gives `12`, so the result is ...
2. `print((20 - 4) * 3)`
3. `print(20 / 4 / 5)`
4. `print(1 + 2 * 3 - 4 / 2)`

<details>
<summary>Answer</summary>

1. `8`, because `20 - 12` is `8`.
2. `48`: the parentheses make the subtraction run first, and `16 * 3` is `48`.
3. `1.0`: from left to right, `20 / 4` is `5.0`, and `5.0 / 5` is `1.0`.
4. `5.0`: `2 * 3` is `6` and `4 / 2` is `2.0`; then from left to right, `1 + 6` is `7`, and
   `7 - 2.0` is `5.0`.
</details>

### Exercise 1.4 (LO-1.2, ★★, about 15 minutes)

A cinema ticket costs 9.50 for an adult and 6.00 for a child. Write a script, `tickets.py`, that
prints a receipt for 2 adults and 3 children, in this shape:

```text
Cinema tickets
Adults: 19.0
Children: 18.0
Total: 37.0
```

Start it with a comment that says what it does, and let Python work out every amount. Then change
it to 1 adult and 4 children, and check the new total by hand before you run it.

<details>
<summary>Hint</summary>

Each amount is a number of tickets times a price. The total is the two amounts added together;
since multiplication comes before addition, it needs no parentheses.
</details>

<details>
<summary>Answer</summary>

```python
# Prints a receipt for cinema tickets: 2 adults and 3 children.
print("Cinema tickets")
print("Adults:", 2 * 9.50)
print("Children:", 3 * 6.00)
print("Total:", 2 * 9.50 + 3 * 6.00)
```

For 1 adult and 4 children, the total is `9.50 + 24.00`, which prints as `33.5`.
</details>

### Exercise 1.5 (LO-1.2, ★, about 10 minutes)

Here is a script with comments. Which comment is useful, and which one should be deleted? Why?

```python
# Prints how many hours a 6-week course takes at 7 hours a week.
print(6 * 7)  # multiply 6 by 7
```

<details>
<summary>Answer</summary>

The first comment is useful: it says what the program is for, which the code alone can't say. The
second only repeats what the code already shows, so it adds nothing and should go. A better
comment for that line would say what the numbers mean, if the first comment didn't already.
</details>

## Worked example: reading an error message

A script prints this:

```text
Distance: 42.195
Traceback (most recent call last):
  File "/home/you/py101/race.py", line 2, in <module>
    print("Distance in meters: " + 42.195 * 1000)
          ~~~~~~~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~
TypeError: can only concatenate str (not "float") to str
```

1. The last line says it's a `TypeError`: `+` was asked to join a string to a `float`, Python's
   name for a number with a decimal point.
2. The line above names line 2 of `race.py`, and the `^` points at the `+`.
3. Line 1 ran: its output, `Distance: 42.195`, came before the error.
4. The fix gives `print` two things: `print("Distance in meters:", 42.195 * 1000)`.

### Exercise 1.6 (LO-1.3, ★, about 10 minutes)

For each error message's last line, say what kind of error it is, the most likely cause, and how
to fix it.

1. `NameError: name 'Print' is not defined. Did you mean: 'print'?`
2. `SyntaxError: unterminated string literal (detected at line 4)`
3. `NameError: name 'Goodbye' is not defined`, for the line `print(Goodbye)`

<details>
<summary>Answer</summary>

1. A name error: `print` was written with a capital P, and Python treats `Print` as a different
   name. Write `print`.
2. A syntax error: a string on line 4 is missing its closing quotation mark. Add it.
3. A name error: the text has no quotes, so Python looks for something named `Goodbye`. Write
   `print("Goodbye")`.
</details>

### Exercise 1.7 (LO-1.3, ★★, about 15 minutes)

This script is meant to print three lines. Without running it, list every mistake, in the order
Python will report them, and say for each whether any line prints before Python stops.

```python
print("Line one")
print("Line two"
prnt("Line three")
```

<details>
<summary>Hint</summary>

Python reads the whole file before it runs anything, so it reports one kind of error before any
other.
</details>

<details>
<summary>Answer</summary>

1. First, a syntax error: the `(` on line 2 is never closed. Python reports `SyntaxError: '(' was
   never closed`, naming line 2, and no line prints, because Python couldn't read the file.
2. After you add the `)`, a name error on line 3: `prnt` isn't a name Python knows. This time
   `Line one` and `Line two` print first, because a name error stops the script only when Python
   reaches that line.
3. After you fix `prnt`, the script prints all three lines.
</details>

### Exercise 1.8 (LO-1.1, LO-1.3, ★★, about 15 minutes)

In the terminal in VS Code, start the interactive interpreter and try each line below. For each,
write down whether Python shows a value, prints text, or shows an error, and what kind of error.
Then leave with `exit()`.

1. `100 / 8`
2. `print(100 / 8)`
3. `"100 / 8"`
4. `100 + " pages"`

<details>
<summary>Answer</summary>

1. It shows the value `12.5`.
2. It prints `12.5`. On screen this looks the same as line 1; in a script, only this one would
   show anything.
3. It shows the string's value, `'100 / 8'`, with quotes: the interpreter shows a string as you
   would type it in code, while `print` shows only its text.
4. A type error: `TypeError: unsupported operand type(s) for +: 'int' and 'str'`. With the number
   first, the message is worded differently from the reading's example, but it is the same
   problem: `+` can't add a number and a string.
</details>
