# PA2 answer key and review notes

`pa2.py`, paired with `pa2.ipynb`, is the source of PA2: the model solutions, the visible tests,
the hidden tests, and a model answer for Problem 6c. Learners receive `assignments/pa2/pa2.ipynb`,
which `tools/student_version.py` makes from it. Change the source, never the student version, and
then make the student version again.

Each test cell's points are earned when every test in it passes. The course has no grades: the
points help a learner, or a mentor reviewing their work, see where the gaps are. To run the
hidden tests on a learner's notebook, copy the hidden-test regions from the source's test cells
into theirs, or use nbgrader's autograder with the source as the release.

Problem 3b's check cell reads the cell run just before it through IPython's `In` list, so it
passes only when run straight after the learner's test cell, as the problem says; running the
whole notebook from the top does that. Problem 6c is a written answer: the learner scores it with
the three notes the problem publishes, and a reviewer scores it with the notes below.

Every mistake this file says a test catches was checked by running the tests on a version of the
model solution with that mistake planted in it.

## Reasoning and common mistakes

### Problem 1: Word frequencies

`words_in` does the cleaning once, so `word_frequencies` is the counting pattern from Module 8
and `top_words` is one sort. The key `(-count, word)` sorts by count, most first, then by word,
A to Z: negating the number reverses one part of the order and not the other, as Module 7 showed.

- `Counter(words).most_common(n)` keeps tied words in the order they first appear, so it puts
  `opens` before `arrive`. A visible test catches it.
- `sorted(..., key=count, reverse=True)` does the same, because a stable sort keeps tied items in
  their original order, even with `reverse=True`. A visible test catches it.
- `key=lambda pair: (pair[1], pair[0])` with `reverse=True` puts tied words in Z-to-A order. A
  visible test catches it.
- Forgetting `lower()` counts `The` and `the` apart, and forgetting to leave out empty strings
  keeps `""` from a lone `--`. Visible tests catch both.

### Problem 2: Anagram groups

The counts are a tuple because a dictionary key must be a value that can't change: a list as a
key stops with a `TypeError`, because a list is unhashable. A set for each key removes repeated
words. Another good key is the word's letters in sorted order, `"".join(sorted(word.lower()))`;
accept it in `anagram_groups`, but `letter_counts` must still return the counts, because it is
the part of the problem that practices `ord` (LO-6.4).

- Returning a list from `letter_counts` fails the visible type test.
- A list of words for each key, instead of a set, keeps `listen` and `LISTEN` as two words; groups
  of one word left in, groups left unsorted, and words left in their original case also fail.
  Visible tests catch all four.

### Problem 3: Run-length encoding

The model's encoder measures each run with an inner `while` loop and then jumps past it. The
hint's approach, which keeps the current character and its run's length and adds the run when the
character changes and once more at the end, is just as good. The decoder collects digits until a
character that isn't a digit ends the count: the accumulator pattern from Module 4, on a string.

- Forgetting the last run is the most common encoder mistake. A visible test catches it.
- A decoder that reads one digit as the count fails on `"12x"`. A visible test catches it.
- Counting each character with a dictionary, instead of each run, gives the right answer whenever
  each character forms a single run, as in every visible test. Only the hidden test with
  `"aabbaa"` catches it.
- Lowercasing the text loses the difference between `A` and `a`. Only a hidden test catches it.

### Problem 3b: Your tests

The check counts at least four `assert` statements, requires a round trip, and requires that the
cell ran; it can't judge the tests' quality. A reviewer should look for the cases the visible
tests leave out: a run of one, two runs of the same character apart, mixed case, punctuation or
spaces, and a count of 10 or more in a round trip.

### Problem 4: A recipe scaler

Both functions are a comprehension that unpacks each tuple. `largest` filters first, then sorts
a new list with the key `(-quantity, name)`, then slices: `matching[:n]` is safe when `n` is
larger than the list.

- Replacing the items of `recipe` in place, and returning it, changes the caller's list. A
  visible test catches it.
- `recipe.sort(...)` in `largest` changes the caller's list too. A visible test catches it.
- Sorting by quantity alone with `reverse=True` keeps tied ingredients in the recipe's order, and
  the key `(quantity, name)` with `reverse=True` puts them in Z-to-A order. The recipe has no tied
  quantities, so only the hidden test with `TIED` catches these.
- The tests can't see whether the learner used comprehensions (LO-7.3), so a reviewer should
  check: a loop with `append` works, but the problem asks for a comprehension where it fits.

### Problem 5: Merging stock

`dict(first)` makes a new dictionary with `first`'s items in order, and the loop adds `second`'s
quantities to it with `get`. The copy is shallow, which is enough here, because the values are
numbers. `total_stock` merges each warehouse into a running total, and `stocked_everywhere`
intersects the sets of items in stock, starting from `None` so that no warehouses gives an empty
set.

- `merged = first` makes a second name for the same dictionary, so the merge changes `first`. A
  visible test catches it.
- Starting `total_stock` from the first warehouse's own dictionary and adding into it changes
  `WAREHOUSES`. Only a hidden test catches it.
- `set(stock)` includes items with a quantity of 0. That gives the right answer for
  `WAREHOUSES`, because `washers`, its only item with 0, is missing from the other warehouses
  anyway. Only a hidden test catches it.
- Starting the intersection with the first warehouse, through `list(warehouses.values())[0]`,
  fails with an `IndexError` when there are no warehouses. Only a hidden test catches it.
- A union (`|`) instead of an intersection, or an intersection that starts from an empty set,
  gives the wrong set. A visible test catches both.

### Problem 6a: Two ways to find a title

`find_title` is the search pattern from Module 4, returning as soon as it finds the number.

- Returning `""` instead of `None` when no book has the number fails a visible test.
- `return dict(catalog).get(number)` passes every test, but it builds a dictionary of the whole
  catalog on every call, which takes longer than the search it replaces: on the machine described
  under Problem 6c, each such call took 0.0031–0.0034 s, and a list search 0.0005–0.0006 s. A
  reviewer should check that `find_title` searches the list, because Problem 6b compares the two
  structures.

### Problem 6c: Choose, and justify the choice

The model answer is the last Markdown cell of `pa2.py`. Its measurements come from three runs
of Problem 6b on a laptop with an Intel Core i7-11800H processor, running Linux and Python
3.12.3: 1,000 lookups took 0.47–0.61 s in the list and 0.00016–0.00020 s in the dictionary, and
building the dictionary took 0.004–0.005 s.

Score each note 1 point or 0:

1. **The choice and the operation.** The answer chooses the dictionary and names the lookup by
   catalog number as the operation that decides it, with how each structure does it: the list
   compares numbers one at a time, so its time grows with the catalog, and the dictionary uses the
   number's hash. "Dictionaries are faster" alone earns 0, because it names no operation. An
   answer that chooses the list earns 0 here, but can still earn the other two points.
2. **The evidence.** The answer quotes the learner's own times, with the computer or at least the
   version of Python, and scales them to the desk's 200,000 lookups a day or gives the ratio.
   Times on another computer will differ; the ratio, thousands of times, should not.
3. **The other needs.** The answer checks adding books (one assignment in a dictionary) and the
   printout in order (a dictionary keeps the order its keys were added in, since Python 3.7), and
   names a cost: building the dictionary, with the learner's measured time, or the extra memory a
   dictionary uses. An answer that says a dictionary loses the order earns 0 here: it did in old
   versions of Python, but not since 3.7. A set is not an alternative, because it would hold the
   numbers without their titles.
