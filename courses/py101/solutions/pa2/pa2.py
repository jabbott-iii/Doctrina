# ---
# jupyter:
#   description: Count words with ties broken alphabetically, group anagrams, encode
#     runs of letters, scale a recipe, merge stock, and choose a data structure by timing
#     it.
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
# # PA2: Text and collections
#
# **Objectives:** LO-4.3, LO-5.4, LO-6.1, LO-6.2, LO-6.3, LO-6.4, LO-7.1, LO-7.2, LO-7.3, LO-7.4,
# LO-8.1, LO-8.2, LO-8.3, and LO-8.4\
# **When:** after Module 8, as the [suggested pace](../../README.md#suggested-pace) places it\
# **Points:** 25, for scoring yourself; the course has no grades\
# **Time:** about 3 hours
#
# This assignment brings Modules 6 to 8 together, with loops and tests from Modules 4 and 5. Each
# problem gives you the functions to write, with their names and docstrings. Write each answer in
# place of the lines marked `# YOUR CODE HERE` and `raise NotImplementedError()`. Each problem's
# test cell checks your answer with visible tests, which you can run as often as you like. A
# mentor who reviews your work can also run hidden tests, which check cases the problem describes
# but the visible tests don't, so read each problem closely and test those cases yourself.
# Problem 6 ends with a written answer, which you score yourself with the notes it gives.
#
# - Don't change or delete the test cells.
# - Return each answer; don't print it, unless a problem says to.
# - Don't change a list or dictionary that a function receives, unless the problem says to.
# - Before you finish, restart the kernel and run every cell from the top (**Kernel** > **Restart
#   Kernel and Run All Cells**), and check that every test cell prints `passed`.
# - The course policies apply. In particular, generative AI tools may not write any part of this
#   assignment; say in the last cell which tools you used, and how, or write "none".

# %%
import random
import sys
import timeit

print("Python", sys.version.split()[0])

# %% [markdown]
# ## Problem 1: Word frequencies (LO-6.2, LO-6.3, LO-7.4, LO-8.1, 4 points)
#
# Write three functions about the words of a text:
#
# 1. `words_in(text)` returns a list of the words of `text`, in order. A word is what `split()`
#    gives, with the characters in `PUNCTUATION` stripped from both ends, in lowercase. Leave out
#    anything that is empty once stripped, such as a lone `--`. Characters inside a word stay, so
#    `"library's"` and `"well-known"` are words.
# 2. `word_frequencies(text)` returns a dictionary from each word to how many times it appears,
#    with the words in the order they first appear.
# 3. `top_words(text, n)` returns a list of the `n` most frequent words as `(word, count)`
#    tuples, most frequent first. Break ties alphabetically: two words that appear three times
#    each come in A-to-Z order. If the text has fewer than `n` different words, return them all.
#
# `Counter.most_common` breaks ties by the order the words first appear, not alphabetically, so it
# doesn't give the order `top_words` needs.

# %%
PUNCTUATION = '.,;:!?"()-'
TEXT = """The Riverside library opens at nine on weekdays. The reading room opens at ten,
and the cafe opens at eight. Readers who arrive early wait at the cafe; readers who
arrive late find the reading room full. "Arrive early," the library's sign says."""

# %% nbgrader={"grade": false, "grade_id": "word-frequencies", "locked": false, "schema_version": 3, "solution": true, "task": false}
def words_in(text):
    """Return the words of text, stripped of punctuation at their ends, in lowercase."""
    ### BEGIN SOLUTION
    words = []
    for word in text.split():
        word = word.strip(PUNCTUATION).lower()
        if word != "":
            words.append(word)
    return words
    ### END SOLUTION


def word_frequencies(text):
    """Return a dictionary from each word of text to its count, in order of first appearance."""
    ### BEGIN SOLUTION
    counts = {}
    for word in words_in(text):
        counts[word] = counts.get(word, 0) + 1
    return counts
    ### END SOLUTION


def top_words(text, n):
    """Return the n most frequent (word, count) pairs, ties broken alphabetically."""
    ### BEGIN SOLUTION
    pairs = sorted(word_frequencies(text).items(), key=lambda pair: (-pair[1], pair[0]))
    return pairs[:n]
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "word-frequencies-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
assert words_in('He said, "Stop!" -- twice.') == ["he", "said", "stop", "twice"]
assert words_in("Well-known (and well-liked).") == ["well-known", "and", "well-liked"]
counts = word_frequencies(TEXT)
assert counts["the"] == 6, "'The' and 'the' are one word; count words, not substrings"
assert counts["arrive"] == 3 and counts["readers"] == 2
assert len(counts) == 25, "the text has 25 different words"
assert list(counts)[:3] == ["the", "riverside", "library"], "keep the order of first appearance"
assert top_words(TEXT, 4) == [("the", 6), ("at", 4), ("arrive", 3), ("opens", 3)], (
    "Sort by count, most first, and break ties alphabetically."
)
### BEGIN HIDDEN TESTS
assert top_words(TEXT, 6)[4:] == [("cafe", 2), ("early", 2)]
assert top_words("b a c b a", 3) == [("a", 2), ("b", 2), ("c", 1)]
assert top_words("one two", 5) == [("one", 1), ("two", 1)], "n can exceed the number of words"
assert top_words("", 3) == []
assert word_frequencies("") == {}
assert words_in("... !! --") == [], "nothing is left once the punctuation is stripped"
assert "library's" in counts and "library" in counts
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 2: Anagram groups (LO-6.4, LO-7.4, LO-8.1, LO-8.3, 4 points)
#
# Two words are anagrams when they use the same letters the same number of times, such as
# "listen" and "silent". Write two functions. Every word contains only the letters a to z, in
# either case.
#
# 1. `letter_counts(word)` returns a tuple of 26 numbers: how many times `a` appears in `word`,
#    then `b`, and so on to `z`, ignoring case. Find each letter's place with `ord`: `ord(letter)
#    - ord("a")` is 0 for `"a"` and 25 for `"z"`. Two words are anagrams exactly when their
#    letter counts are equal.
# 2. `anagram_groups(words)` returns a list of the groups of anagrams in `words`. Compare the
#    words in lowercase, and return them in lowercase. A word that appears more than once, in any
#    case, counts once. Leave out groups of only one word. Sort the words in each group
#    alphabetically, and sort the groups by their first word.
#
# <details>
# <summary>Hint</summary>
#
# This is grouping, from Module 8, with each word's letter counts as its key. A tuple can be a
# dictionary key; a list can't. A set of words for each key removes the repeats.
# </details>

# %%
WORDS = ["listen", "Silent", "enlist", "google", "inlets", "banana", "tinsel", "LISTEN", "evil",
         "vile", "Dusty", "live", "study", "veil"]

# %% nbgrader={"grade": false, "grade_id": "anagrams", "locked": false, "schema_version": 3, "solution": true, "task": false}
def letter_counts(word):
    """Return a tuple of how many times each letter a-z appears in word, ignoring case."""
    ### BEGIN SOLUTION
    counts = [0] * 26
    for letter in word.lower():
        counts[ord(letter) - ord("a")] = counts[ord(letter) - ord("a")] + 1
    return tuple(counts)
    ### END SOLUTION


def anagram_groups(words):
    """Return the sorted groups of two or more distinct words that are anagrams of each other."""
    ### BEGIN SOLUTION
    groups = {}
    for word in words:
        word = word.lower()
        key = letter_counts(word)
        if key not in groups:
            groups[key] = set()
        groups[key].add(word)
    return sorted([sorted(group) for group in groups.values() if len(group) > 1])
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "anagrams-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
assert type(letter_counts("abc")) == tuple, "return a tuple, so it can be a dictionary key"
assert len(letter_counts("abc")) == 26
assert letter_counts("Abba")[:3] == (2, 2, 0), "two a's and two b's, in either case"
assert letter_counts("z")[25] == 1
assert anagram_groups(WORDS) == [
    ["dusty", "study"],
    ["enlist", "inlets", "listen", "silent", "tinsel"],
    ["evil", "live", "veil", "vile"],
]
### BEGIN HIDDEN TESTS
assert letter_counts("") == (0,) * 26
assert letter_counts("Mississippi")[ord("s") - ord("a")] == 4
assert sum(letter_counts("Mississippi")) == 11
assert anagram_groups([]) == []
assert anagram_groups(["cat", "dog"]) == [], "a group needs two different words"
assert anagram_groups(["Cat", "cat", "CAT"]) == [], "one word in three spellings is one word"
assert anagram_groups(["tac", "Cat", "act", "god", "dog"]) == [
    ["act", "cat", "tac"], ["dog", "god"]
]
assert WORDS[1] == "Silent", "anagram_groups must not change the list it's given"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 3: Run-length encoding (LO-4.3, LO-6.1, LO-6.3, 4 points)
#
# Run-length encoding shortens text that repeats a character many times in a row. Each run of a
# repeated character becomes its length, then the character: `"aaabccdddd"` becomes `"3a1b2c4d"`.
# Fax machines used a form of it, because a scanned page has long runs of white. Write two
# functions:
#
# 1. `rle_encode(text)` returns the encoding of `text`. A run can be 10 or more characters long:
#    `"x" * 12` becomes `"12x"`. Upper- and lowercase letters are different characters, and spaces
#    and punctuation are characters too: `"  !!"` becomes `"2 2!"`. The empty string encodes to
#    the empty string.
# 2. `rle_decode(code)` returns the text that `code` encodes, so `rle_decode("12x")` is
#    `"xxxxxxxxxxxx"`. `code` is always something `rle_encode` could have returned.
#
# The text never contains a digit, because a digit in the text would look like part of a count:
# `"33a"` would encode as `"231a"`, which decodes as 231 a's.
#
# <details>
# <summary>Hint</summary>
#
# For `rle_encode`, keep the current character and the length of its run, and add the run to the
# result each time the character changes, and once more at the end. For `rle_decode`, collect the
# digits of a count in a string until you reach a character that isn't a digit; that character is
# the one to repeat.
# </details>

# %% nbgrader={"grade": false, "grade_id": "rle", "locked": false, "schema_version": 3, "solution": true, "task": false}
def rle_encode(text):
    """Return the run-length encoding of text, which contains no digits."""
    ### BEGIN SOLUTION
    code = ""
    i = 0
    while i < len(text):
        run = 1
        while i + run < len(text) and text[i + run] == text[i]:
            run = run + 1
        code = code + str(run) + text[i]
        i = i + run
    return code
    ### END SOLUTION


def rle_decode(code):
    """Return the text that the run-length encoding code stands for."""
    ### BEGIN SOLUTION
    text = ""
    digits = ""
    for char in code:
        if char in "0123456789":
            digits = digits + char
        else:
            text = text + char * int(digits)
            digits = ""
    return text
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "rle-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
assert rle_encode("aaabccdddd") == "3a1b2c4d"
assert rle_encode("") == ""
assert rle_encode("x" * 12) == "12x", "write the whole length of a long run"
assert rle_decode("3a1b2c4d") == "aaabccdddd"
assert rle_decode("12x") == "x" * 12, "a count can have more than one digit"
assert rle_decode("") == ""
### BEGIN HIDDEN TESTS
assert rle_encode("abc") == "1a1b1c", "a run of one still has its count"
assert rle_encode("  !!") == "2 2!"
assert rle_encode("aabbaa") == "2a2b2a", "runs that are apart stay apart"
assert rle_encode("Aa") == "1A1a", "case matters"
assert rle_encode("z") == "1z"
assert rle_decode("10a1b") == "a" * 10 + "b"
assert rle_decode("1a") == "a"
long_text = "w" * 120 + "b" * 3 + "w" * 99 + "." * 10
assert rle_encode(long_text) == "120w3b99w10."
assert rle_decode(rle_encode(long_text)) == long_text
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ### Problem 3b: Your tests (LO-5.4, 1 point)
#
# Write at least four `assert` tests of your own for `rle_encode` and `rle_decode`, in the next
# cell, with answers you worked out by hand. Include at least one round trip, a test that
# `rle_decode(rle_encode(text)) == text` for a `text` of your choice, and test the cases the
# problem describes that the visible tests leave out. Then run the test cell straight after it.

# %% nbgrader={"grade": false, "grade_id": "rle-my-tests", "locked": false, "schema_version": 3, "solution": true, "task": false}
### BEGIN SOLUTION
assert rle_encode("abc") == "1a1b1c"
assert rle_encode("aabbaa") == "2a2b2a"
assert rle_encode("Aa") == "1A1a"
assert rle_decode("10a") == "a" * 10
sample = "  hello,   world!!!"
assert rle_decode(rle_encode(sample)) == sample
### END SOLUTION
print("my tests passed")

# %% nbgrader={"grade": true, "grade_id": "rle-my-tests-check", "locked": true, "points": 1, "schema_version": 3, "solution": false, "task": false}
my_tests = In[-2]  # The cell run just before this one.
assert my_tests.count("assert ") >= 4, "Write at least four assert tests, then run this cell."
assert "NotImplementedError" not in my_tests, "Replace the raise line with your tests."
assert "rle_decode(rle_encode(" in my_tests.replace(" ", ""), (
    "Include a round trip, such as assert rle_decode(rle_encode(text)) == text."
)
print("passed")

# %% [markdown]
# ## Problem 4: A recipe scaler (LO-7.1, LO-7.2, LO-7.3, LO-7.4, 4 points)
#
# A recipe is a list of `(ingredient, quantity, unit)` tuples. `PANCAKES` makes 4 servings.
# Write two functions, and use a list comprehension in each where it fits.
#
# 1. `scale_recipe(recipe, servings, new_servings)` returns a **new** list with each quantity
#    multiplied by `new_servings / servings` and rounded to 2 decimal places with `round`. It
#    doesn't change `recipe`. For 6 servings, the flour becomes `("flour", 300.0, "g")`.
# 2. `largest(recipe, unit, n)` returns a list of the names of the `n` ingredients measured in
#    `unit` with the largest quantities, largest first. Break ties alphabetically. If fewer than
#    `n` ingredients use `unit`, return them all. It doesn't change `recipe`, so it can't sort it
#    in place.

# %%
PANCAKES = [("flour", 200, "g"), ("milk", 300, "ml"), ("egg", 2, "whole"), ("sugar", 25, "g"),
            ("butter", 30, "g"), ("salt", 1, "pinch")]

# %% nbgrader={"grade": false, "grade_id": "recipe", "locked": false, "schema_version": 3, "solution": true, "task": false}
def scale_recipe(recipe, servings, new_servings):
    """Return a new recipe for new_servings, from a recipe for servings."""
    ### BEGIN SOLUTION
    factor = new_servings / servings
    return [(name, round(quantity * factor, 2), unit) for name, quantity, unit in recipe]
    ### END SOLUTION


def largest(recipe, unit, n):
    """Return the names of the n largest ingredients measured in unit, ties alphabetical."""
    ### BEGIN SOLUTION
    matching = [(name, quantity) for name, quantity, its_unit in recipe if its_unit == unit]
    matching = sorted(matching, key=lambda item: (-item[1], item[0]))
    return [name for name, quantity in matching[:n]]
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "recipe-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
before = list(PANCAKES)
scaled = scale_recipe(PANCAKES, 4, 6)
assert scaled == [("flour", 300.0, "g"), ("milk", 450.0, "ml"), ("egg", 3.0, "whole"),
                  ("sugar", 37.5, "g"), ("butter", 45.0, "g"), ("salt", 1.5, "pinch")]
assert PANCAKES == before, "scale_recipe must not change the recipe it's given"
assert scale_recipe(PANCAKES, 3, 1)[0] == ("flour", 66.67, "g"), "round to 2 decimal places"
assert largest(PANCAKES, "g", 2) == ["flour", "butter"]
assert largest(PANCAKES, "cup", 2) == [], "no ingredient is measured in cups"
assert PANCAKES == before, "largest must not change the recipe it's given"
### BEGIN HIDDEN TESTS
assert scaled is not PANCAKES
assert scale_recipe(PANCAKES, 3, 1)[1:3] == [("milk", 100.0, "ml"), ("egg", 0.67, "whole")]
assert scale_recipe([], 2, 4) == []
assert largest(PANCAKES, "g", 10) == ["flour", "butter", "sugar"], "fewer than n: return all"
assert largest(PANCAKES, "g", 0) == []
TIED = [("oats", 50, "g"), ("nuts", 50, "g"), ("honey", 2, "tbsp"), ("figs", 80, "g")]
assert largest(TIED, "g", 3) == ["figs", "nuts", "oats"], "break ties alphabetically"
assert TIED[0] == ("oats", 50, "g"), "largest must not sort the recipe it's given"
assert PANCAKES == before
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 5: Merging stock (LO-7.2, LO-8.1, LO-8.2, LO-8.3, 4 points)
#
# A store's stock is a dictionary from each item to how many it has. `WAREHOUSES` is a dictionary
# from each warehouse's name to its stock. Write three functions:
#
# 1. `merge_stock(first, second)` returns a **new** dictionary with every item in either stock,
#    and the two quantities added for an item in both. The items come in order: `first`'s items,
#    then `second`'s items that `first` doesn't have. It doesn't change either argument.
# 2. `total_stock(warehouses)` returns the merged stock of every warehouse in `warehouses`, in the
#    same order: the first warehouse's items, then the second's new ones, and so on. With no
#    warehouses, it returns `{}`. Use `merge_stock`.
# 3. `stocked_everywhere(warehouses)` returns the **set** of items that every warehouse has at
#    least one of. An item with a quantity of 0 is out of stock there. With no warehouses, it
#    returns an empty set.

# %%
WAREHOUSES = {
    "North": {"bolts": 120, "nuts": 300, "washers": 0},
    "South": {"bolts": 80, "screws": 150, "nuts": 40},
    "East": {"nuts": 25, "bolts": 10, "hinges": 12},
}

# %% nbgrader={"grade": false, "grade_id": "stock", "locked": false, "schema_version": 3, "solution": true, "task": false}
def merge_stock(first, second):
    """Return a new stock with the quantities of first and second added together."""
    ### BEGIN SOLUTION
    merged = dict(first)
    for item, quantity in second.items():
        merged[item] = merged.get(item, 0) + quantity
    return merged
    ### END SOLUTION


def total_stock(warehouses):
    """Return the merged stock of every warehouse."""
    ### BEGIN SOLUTION
    total = {}
    for stock in warehouses.values():
        total = merge_stock(total, stock)
    return total
    ### END SOLUTION


def stocked_everywhere(warehouses):
    """Return the set of items that every warehouse has at least one of."""
    ### BEGIN SOLUTION
    common = None
    for stock in warehouses.values():
        in_stock = set([item for item, quantity in stock.items() if quantity > 0])
        if common is None:
            common = in_stock
        else:
            common = common & in_stock
    if common is None:
        return set()
    return common
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "stock-tests", "locked": true, "points": 4, "schema_version": 3, "solution": false, "task": false}
first = {"bolts": 5, "nuts": 2}
second = {"nuts": 3, "hinges": 1}
assert merge_stock(first, second) == {"bolts": 5, "nuts": 5, "hinges": 1}
assert first == {"bolts": 5, "nuts": 2} and second == {"nuts": 3, "hinges": 1}, (
    "merge_stock must not change its arguments: copy first, then add second to the copy."
)
assert total_stock(WAREHOUSES) == {"bolts": 210, "nuts": 365, "washers": 0, "screws": 150,
                                   "hinges": 12}
assert stocked_everywhere(WAREHOUSES) == {"bolts", "nuts"}
### BEGIN HIDDEN TESTS
assert list(merge_stock(first, second)) == ["bolts", "nuts", "hinges"], "first's items first"
assert merge_stock({}, {}) == {}
assert list(total_stock(WAREHOUSES)) == ["bolts", "nuts", "washers", "screws", "hinges"]
assert WAREHOUSES["North"] == {"bolts": 120, "nuts": 300, "washers": 0}, (
    "total_stock must not change the warehouses"
)
assert total_stock({}) == {}
assert stocked_everywhere({}) == set()
assert type(stocked_everywhere(WAREHOUSES)) == set
assert stocked_everywhere({"Only": {"a": 1, "b": 0}}) == {"a"}, "0 means out of stock"
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 6: Choosing a structure (LO-4.3, LO-8.4, 4 points)
#
# A library's catalog lists 50,000 books, each with a catalog number and a title. The next cell
# makes a catalog of made-up books as a list of `(number, title)` tuples, in shuffled order.
# `random.Random(8).shuffle(numbers)` shuffles the list in place, in the same order on every run,
# so everyone's catalog is the same; Module 9 explains the `random` module.

# %%
numbers = [f"B{k:06d}" for k in range(50_000)]
random.Random(8).shuffle(numbers)
CATALOG = [(number, f"Book {number[1:]}") for number in numbers]
print(len(CATALOG), CATALOG[:2])

# %% [markdown]
# ### Problem 6a: Two ways to find a title (1 point)
#
# 1. `find_title(catalog, number)` searches the list `catalog` for the book with catalog number
#    `number`, with a loop, and returns its title, or `None` if no book has that number.
# 2. `build_index(catalog)` returns a dictionary from each catalog number to its title.

# %% nbgrader={"grade": false, "grade_id": "catalog", "locked": false, "schema_version": 3, "solution": true, "task": false}
def find_title(catalog, number):
    """Return the title of the book with this catalog number in the list catalog, or None."""
    ### BEGIN SOLUTION
    for book_number, title in catalog:
        if book_number == number:
            return title
    return None
    ### END SOLUTION


def build_index(catalog):
    """Return a dictionary from each catalog number in catalog to its title."""
    ### BEGIN SOLUTION
    index = {}
    for number, title in catalog:
        index[number] = title
    return index
    ### END SOLUTION


# %% nbgrader={"grade": true, "grade_id": "catalog-tests", "locked": true, "points": 1, "schema_version": 3, "solution": false, "task": false}
SMALL = [("B000003", "Tides"), ("B000001", "Maps"), ("B000002", "Bridges")]
assert find_title(SMALL, "B000001") == "Maps"
assert find_title(SMALL, "B000009") is None, "return None when no book has the number"
assert build_index(SMALL) == {"B000003": "Tides", "B000001": "Maps", "B000002": "Bridges"}
### BEGIN HIDDEN TESTS
assert find_title([], "B000001") is None
assert build_index([]) == {}
assert find_title(CATALOG, CATALOG[-1][0]) == CATALOG[-1][1], "search to the end of the list"
assert len(build_index(CATALOG)) == 50_000
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ### Problem 6b: Time them
#
# Run the next cell. It looks up the same 1,000 catalog numbers, chosen at random, with
# `find_title` and with the dictionary, and times how long building the dictionary takes. It takes
# about a second. Run it two or three times, and note the numbers and how much they vary.

# %%
lookups = 1_000
wanted = [number for number, title in random.Random(1).sample(CATALOG, lookups)]
index = build_index(CATALOG)
list_seconds = timeit.timeit(lambda: [find_title(CATALOG, n) for n in wanted], number=1)
dict_seconds = timeit.timeit(lambda: [index[n] for n in wanted], number=1)
build_seconds = timeit.timeit(lambda: build_index(CATALOG), number=1)
print(f"{lookups:,} lookups in the list:       {list_seconds:.6f} s")
print(f"{lookups:,} lookups in the dictionary: {dict_seconds:.6f} s")
print(f"building the dictionary once:    {build_seconds:.6f} s")

# %% [markdown]
# ### Problem 6c: Choose, and justify the choice (3 points)
#
# The library's checkout desk will look up about 200,000 titles a day by catalog number. About 50
# new books join the catalog each day, and once a month the library prints the whole catalog in
# the order the books joined it. Should the desk's program keep the catalog as the list `CATALOG`
# or as the dictionary from `build_index`? Answer in the next cell, in three to six sentences,
# using your own measurements.
#
# Score your answer with these notes, one point each:
#
# 1. **The choice and the operation.** It chooses a structure and justifies it by the operation
#    the desk does most, with what that operation costs in each structure: how a list search
#    works, and how a dictionary finds a key, as the catalog grows.
# 2. **The evidence.** It quotes your measurements, with the computer and the version of Python
#    they came from, and says what they mean for 200,000 lookups a day.
# 3. **The other needs.** It checks the choice against the desk's other needs, adding books and
#    printing them in order, and names a cost of the choice, with a number where you measured one.

# %% [markdown] nbgrader={"grade": true, "grade_id": "choice-answer", "locked": false, "points": 3, "schema_version": 3, "solution": true, "task": false}
# The desk should keep the catalog as the dictionary from `build_index`. Its main operation is
# looking up a title by catalog number: `find_title` compares the number with each book in turn,
# about 25,000 comparisons on average for 50,000 books, and more as the catalog grows, while the
# dictionary goes straight to the number's place through its hash, however large the catalog is.
# In three runs on a laptop with an Intel Core i7-11800H, running Linux and Python 3.12.3, 1,000
# lookups took 0.47 to 0.61 s in the list and 0.00016 to 0.00020 s in the dictionary, about 3,000
# times as fast; for 200,000 lookups a day, that is about 100 s of searching against less than
# 0.05 s. Building the dictionary took 0.004 to 0.005 s, the time of about 8 list lookups, and
# it's done once. Adding a book is one assignment, `index[number] = title`, as cheap as appending
# to the list, and a dictionary keeps its keys in the order they were added, so the monthly
# printout still comes out in order.

# %% [markdown]
# ## Tools you used
#
# Say which tools you used for this assignment, generative AI tools included, and how, or write
# "none".
#
# *Your answer here.*
