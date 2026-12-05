# %% [markdown]
# # Lab 8: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L8.1
#
# `stock` ends as `{"apples": 3, "pears": 0, "plums": 7}`: `plums` is added at the end, and
# `apples` keeps its place when its value changes. The common mistakes are `d4 = False`, from
# confusing a value of 0 with a missing key, and `d5 = True`, from thinking `in` looks at values.

# %% tags=["answer-L8.1"]
d1 = {"apples": 3, "pears": 0, "plums": 7}
d2 = 3
d3 = 0
d4 = True
d5 = False
d6 = "KeyError"
d7 = ["apples", "pears", "plums"]
d8 = 10

# %% [markdown]
# ## Exercise L8.2
#
# `counts.get(word, 0) + 1` replaces the `if` that would check for a new word. Learners commonly
# write `counts[word] = counts[word] + 1`, which stops with a `KeyError` on the first word, or
# return a `Counter` from `word_counts`, which the check rejects because the exercise asks for the
# pattern. `top_words` is one line; `most_common` keeps ties in the order first seen, so `library`
# comes before `friday`, `reading`, `room`, `closes`, and `at`, which also appear twice.

# %% tags=["answer-L8.2"]
def word_counts(text):
    """Return a dictionary from each word of text to how many times it appears."""
    counts = {}
    for word in words_of(text):
        counts[word] = counts.get(word, 0) + 1
    return counts


def top_words(text, n):
    """Return the n most common words of text and their counts, most common first."""
    return Counter(words_of(text)).most_common(n)


# %% [markdown]
# ## Exercise L8.3
#
# The grouping pattern from the reading, with one more test so that a repeated word isn't added
# twice. A dictionary keeps its keys in the order they were added, so the lengths come in the
# order first seen. Learners commonly forget the repeat test, which gives `['tea', 'jam', 'tea']`
# in the wrong order, or create a new empty list for every word, which keeps only the last word of
# each length.

# %% tags=["answer-L8.3"]
def group_by_length(words):
    """Return a dictionary from each length to the distinct words of that length, in order."""
    groups = {}
    for word in words:
        length = len(word)
        if length not in groups:
            groups[length] = []
        if word not in groups[length]:
            groups[length].append(word)
    return groups


# %% [markdown]
# ## Exercise L8.4
#
# Each expression reads from the outside in: a key for a dictionary, an index for a list. In
# `latest_ratings`, an empty list counts as false, so `if member["ratings"]` skips Ben; without
# it, `[-1]` stops with an `IndexError`. Learners commonly use the global `CLUB` inside the
# function instead of its parameter, which the check's second club catches.

# %% tags=["answer-L8.4"]
saturday = CLUB["meetings"]["Sat"]
chen_latest = CLUB["members"][2]["ratings"][-1]
early_members = [member["name"] for member in CLUB["members"] if member["joined"] < 2022]


def latest_ratings(club):
    """Return a dictionary from each member's name to their latest rating, if they have one."""
    latest = {}
    for member in club["members"]:
        if member["ratings"]:
            latest[member["name"]] = member["ratings"][-1]
    return latest


# %% [markdown]
# ## Exercise L8.5
#
# Converting each list to a set removes the repeats; the operators do the rest. The common mistake
# is `one_day_only = either - both`, which is also correct, though `^` says it directly; and
# `distinct_monday = len(MONDAY)`, which counts Ana twice.

# %% tags=["answer-L8.5"]
monday = set(MONDAY)
tuesday = set(TUESDAY)
both = monday & tuesday
either = monday | tuesday
monday_only = monday - tuesday
one_day_only = monday ^ tuesday
distinct_monday = len(monday)

# %% [markdown]
# ## Exercise L8.6
#
# The set of items seen so far makes each `in` fast, whatever the length of `items`. Learners who
# use `items.count(item) > 1` find the first item that is repeated anywhere, which is `"a"`, not
# the first item to be seen twice, `"b"`.

# %% tags=["answer-L8.6"]
def first_repeat(items):
    """Return the first item that appears a second time, or None."""
    seen = set()
    for item in items:
        if item in seen:
            return item
        seen.add(item)
    return None


def has_repeats(items):
    """Return True if any item appears more than once."""
    return len(set(items)) < len(items)


# %% [markdown]
# ## Exercise L8.7
#
# A list lookup compares the number with each item in turn, so the time grows in proportion to the
# length; a set lookup goes straight to the place for the number's hash. A number chosen at random
# is, on average, halfway along the list. Learners sometimes answer 100 for `list_factor`, from
# reading the plot's curve as growing faster than it does; its points lie on a straight line
# through the origin.

# %% tags=["answer-L8.7"]
grows = "list"
list_factor = 10
set_factor = 1
average_fraction = 0.5

# %% [markdown]
# ## Exercise L8.8
#
# A model sentence for each: (1) a set, because `in` is checked after every guess; (2) a
# dictionary, which finds a value from its key without searching; (3) a list, which keeps the
# order and appends at the end; (4) a tuple, because a key must not change; (5) a dictionary or a
# `Counter`, which keeps a count for each word; (6) sets, because the addresses on both lists are
# their intersection. A sentence that names the operation and its cost earns full marks from a
# reviewer; one that only names the structure doesn't.

# %% tags=["answer-L8.8"]
s1 = "set"
s2 = "dict"
s3 = "list"
s4 = "tuple"
s5 = "dict"
s6 = "set"
