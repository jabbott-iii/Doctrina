# %% [markdown]
# # Lab 7: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L7.1
#
# The list after each line: `[5, 3, 8, 1]`, `[5, 7, 3, 8, 1]`, `[5, 7, 3, 8]` (`last` is 1),
# `[7, 3, 8]` (`first` is 5), `[7, 8]`, `[7, 8, 5]`, and `[5, 7, 8]`. `sort` returns `None`. The
# common mistakes are inserting 7 after index 1 instead of before it, and `returned` as the sorted
# list.

# %% tags=["answer-L7.1"]
last = 1
first = 5
returned = None
final = [5, 7, 8]

# %% [markdown]
# ## Exercise L7.2
#
# The function changes the list it was given, through the parameter, so the caller sees every
# change. `urgent` removes the task first if it is there, so it never appears twice. With no
# space in the command, `find` gives -1, the action is the command without its last character,
# and no branch matches, so nothing happens. Learners commonly return the list as well, which the
# check rejects because the docstring promises `None`, or call `remove` without checking `in`
# first, which stops with a `ValueError` on `"done walk dog"`.

# %% tags=["answer-L7.2"]
def run_command(tasks, command):
    """Carry out one add, urgent, or done command on the list tasks, changing it."""
    space = command.find(" ")
    action = command[:space]
    task = command[space + 1:]
    if action == "add":
        if task not in tasks:
            tasks.append(task)
    elif action == "urgent":
        if task in tasks:
            tasks.remove(task)
        tasks.insert(0, task)
    elif action == "done":
        if task in tasks:
            tasks.remove(task)


# %% [markdown]
# ## Exercise L7.3
#
# A, C, D, E, and F change a list through a second name; B and D's `replace_all` only move a
# name. C is the one most learners get wrong: `+=` on a list extends it in place. In E, the slice
# copies the outer list, so `copy_of_grid[0].append(9)` changes the inner list both share, but
# `copy_of_grid[1] = [7]` replaces an item of the copy only. In F, both rows are one list.

# %% tags=["answer-L7.3"]
pA = [1, 2, 3]
pB = [1, 2]
pC = [1, 2, 3]
pD = [2, 4, 6]
pE = [[1, 9], [2]]
pF = [[0, 5], [0, 5]]

# %% [markdown]
# ## Exercise L7.4
#
# The original `sorted_scores` sorts the caller's list. The original `without_negatives` changes
# it too, and skips items as it removes them: with `[-1, -2, 3, -4, 5]` it returns
# `[-2, 3, 5]`, because removing -1 moves -2 into the place the loop has passed. Building a new
# list fixes both problems. `scores.copy()` followed by `sort()` also works for the first.

# %% tags=["answer-L7.4"]
def sorted_scores(scores):
    """Return a new list of the scores in order, lowest first."""
    return sorted(scores)


def without_negatives(values):
    """Return a new list of the values that aren't negative, in their order."""
    return [value for value in values if value >= 0]


# %% [markdown]
# ## Exercise L7.5
#
# Each comprehension keeps the loop's expression and condition. `list(range(2, 21, 2))` gives the
# same `evens`, but isn't a comprehension, so the check, which counts the `for`s, rejects it.

# %% tags=["answer-L7.5"]
evens = [n for n in range(1, 21) if n % 2 == 0]
shouted = [word.upper() + "!" for word in ["tea", "milk", "juice"]]
lengths = [len(word) for word in "the quick brown fox".split()]

# %% [markdown]
# ## Exercise L7.6
#
# `"fig"` and `"kiwi"` are too short. The loop has the comprehension's parts in the other order:
# the `for`, then the `if`, then `append` with the expression. Learners commonly predict
# `["APPLE", "BANANA", "CHERRY"]`, forgetting the slice.

# %% tags=["answer-L7.6"]
predicted = ["APP", "BAN", "CHE"]
short_loop = []
for word in WORDS:
    if len(word) > 4:
        short_loop.append(word[:3].upper())

# %% [markdown]
# ## Exercise L7.7
#
# The key `(-score, name)` puts the highest score first and breaks ties by name. Sorting with
# `reverse=True` on `(score, name)` instead puts tied names in reverse alphabetical order, the
# common mistake; the check's Barbara and Ada catch it.

# %% tags=["answer-L7.7"]
def ranking_score(pair):
    """Return the sort key for a (name, score) pair: highest score, then name."""
    name, score = pair
    return (-score, name)


def ranking_lines(names, scores):
    """Return lines like "1. Alan 95", best score first, ties in order of name."""
    ranked = sorted(zip(names, scores), key=ranking_score)
    numbered = enumerate(ranked, start=1)
    return [f"{position}. {name} {score}" for position, (name, score) in numbered]


# %% [markdown]
# ## Exercise L7.8
#
# `sorted` is stable, so books of the same year keep their order in `by_year`. A key that returns
# a tuple sorts by its first item, then its second. Learners commonly use `books.sort(...)`, which
# changes `BOOKS` and returns `None`, or return the whole record from `shortest_title` instead of
# its title. Lambdas work as well as named key functions.

# %% tags=["answer-L7.8"]
def by_year(books):
    """Return the books in order of year, oldest first."""
    return sorted(books, key=lambda book: book[2])


def longest_first(books):
    """Return the books in order of pages, most first."""
    return sorted(books, key=lambda book: book[3], reverse=True)


def by_author_then_year(books):
    """Return the books in order of author, then year."""
    return sorted(books, key=lambda book: (book[1], book[2]))


def shortest_title(books):
    """Return the title of the book with the fewest pages."""
    return min(books, key=lambda book: book[3])[0]


def titles_after(books, year):
    """Return the titles of the books published after year, in their order."""
    return [title for title, author, published, pages in books if published > year]


# %% [markdown]
# ## Exercise L7.9
#
# A tuple suits a fixed number of fields with their own meanings, or a value that must not change;
# a list suits a varying number of items of one kind.

# %% tags=["answer-L7.9"]
c1 = "tuple"
c2 = "list"
c3 = "tuple"
c4 = "list"
c5 = "tuple"
