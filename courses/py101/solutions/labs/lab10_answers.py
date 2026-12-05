# %% [markdown]
# # Lab 10: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.
#
# Each section of the lab builds on the repository the one before it left, so a learner who gets
# stuck can't skip ahead: a missing commit in section 1 makes later counts differ. The setup cell
# deletes the repository and starts over, and the lab's introduction says so.

# %% [markdown]
# ## Exercise L10.1
#
# `init` makes the repository, `add` stages only `shopping.py`, and `commit` records it. The common
# mistakes are `git("add .")`, which stages `notes.txt` too (the check says to start over), and
# a message in single quotes inside a single-quoted string, which ends the string early and
# gives a `SyntaxError`. Running the cell twice is harmless: the second `init` reinitializes,
# and the second commit finds nothing new to commit.

# %% tags=["answer-L10.1"]
git("init")
git("add shopping.py")
git('commit -m "Add a shopping list script"')

# %% [markdown]
# ## Exercise L10.2
#
# The point is `s3`: `git add` copies the file as it is at that moment, so the commit would
# record apples only. Learners who answer `"apples and rice"` think `add` marks the file to be
# watched from then on. `git status` shows `MM` for the file, staged and modified at once, which
# the cell after the check prints.

# %% tags=["answer-L10.2"]
s1 = "modified"
s2 = "staged"
s3 = "apples"
s4 = "untracked"

# %% [markdown]
# ## Exercise L10.3
#
# The section's cell makes four commits on top of the learner's one, so `h1` is 5; the check
# compares with the real count, so a learner with an extra commit from section 1 still passes.
# `git show` on "Remove an item that is already at home" has `-ITEMS = ["milk", "eggs", "bread",
# "apples", "rice"]` and a `+` line without `"bread"`. A changed line counts as one removed and
# one added, which is the usual stumble for `h3` and `h4`: learners answer 0 removed, or 2 added.
# `git show --stat HEAD` gives the counts directly: `1 insertion(+), 1 deletion(-)`.

# %% tags=["answer-L10.3"]
h1 = 5
h2 = "bread"
h3 = 1
h4 = 1

# %% [markdown]
# ## Exercise L10.4
#
# `__pycache__/` and `.venv/` match those folders anywhere, `*.log` matches every log at any
# depth, and `notes.txt` names the one file. Common mistakes: `*.py` or `*` to silence the
# cache, which ignores the program too and fails the second loop; `logs/` alone, which misses
# `debug.log`; `/__pycache__`, which matches only at the top folder (harmless here, wrong in a
# larger project); and forgetting to commit `.gitignore`, which the last two asserts catch. The
# check uses `git check-ignore --no-index`, which tests the patterns even against tracked files;
# without it, `*.py` would seem to leave the tracked `shopping.py` alone.

# %% tags=["answer-L10.4-file"]
# %%writefile scratch/lab10/.gitignore
__pycache__/
.venv/
*.log
notes.txt

# %% tags=["answer-L10.4"]
git("add .gitignore")
git('commit -m "Ignore caches, environments, logs, and my notes"')

# %% [markdown]
# ## Exercise L10.5
#
# Any instruction that names the count of items passes: "Fix the item count for one item" or
# "Use the singular for a one-item list". The checks reject past tense ("Fixed"), the "-ing"
# form, and third-person verbs ("Fixes"), a trailing period, and summaries over 50 characters.
# They can't judge whether the body really says why; a reviewer reads it. A good body names the
# symptom ("You need 1 items.") or the cause (the line always added an "s"). Learners often
# repeat the summary in the body, which the last check rejects, or explain how the code changed,
# which the diff already shows.

# %% tags=["answer-L10.5"]
summary = "Say 1 item, not 1 items, for a one-item list"
body = 'The count line always added an "s", so a list with one item printed "You need 1 items."'

# %% [markdown]
# ## Exercise L10.6
#
# The check runs the program and looks for each line it prints inside a fenced block, so the
# example must be copied, not paraphrased. Common mistakes: no blank line before a fenced block
# or heading, which GitHub then shows as plain text (the check can't see this; previewing the
# file can); a `##` heading that doesn't mention running; and writing the file but not
# committing it. The heading's text and the description are the learner's own.

# %% tags=["answer-L10.6-file"]
# %%writefile scratch/lab10/README.md
# Shopping list

A script that prints a shopping list in alphabetical order and says how many items it holds.

## How to run

You need Python 3. In a terminal, in this folder:

```bash
python shopping.py
```

```text
- apples
- eggs
- milk
- rice
You need 4 items.
```

# %% tags=["answer-L10.6"]
git("add README.md")
git('commit -m "Add a README that explains how to run the list"')

# %% [markdown]
# ## Exercise L10.7
#
# `remote add` takes a name and an address; `push -u origin main` sends `main` and makes
# `origin/main` its upstream, which a plain `git push` needs in sections 8 and 9. Learners who
# push without `-u` pass the first two checks and fail the third. A mistyped address is fixed with
# `git remote set-url origin ../lab10-remote.git`; a second `remote add` fails because the name
# is taken.

# %% tags=["answer-L10.7"]
git("remote add origin ../lab10-remote.git")
git("push -u origin main")
git("remote -v")

# %% [markdown]
# ## Exercise L10.8
#
# The README needs two steps: `restore --staged` takes the change out of the staging area, and
# `restore` then discards it from the file. `git restore --staged --worktree README.md` does
# both at once. A learner who runs only `git restore README.md` finds the file still says TODO,
# because `restore` copies from the staging area, which holds TODO; the first check catches
# that. `shopping.py` was never staged, so `restore` alone brings it back.

# %% tags=["answer-L10.8"]
git("restore --staged README.md")
git("restore README.md shopping.py")
git("status")

# %% [markdown]
# ## Exercise L10.9
#
# `revert` makes a new commit with the message `Revert "List the items from Z to A"`, and `push`
# sends it. The commit's hash from `git log --oneline` works as well as `HEAD`. In this notebook
# the helper keeps Git from opening an editor, so `--no-edit` is optional here; in a terminal,
# without it, Git opens the message in the editor. The usual mistakes are editing `shopping.py`
# back by hand and committing that, which fails the first check, and forgetting to push.

# %% tags=["answer-L10.9"]
git("revert --no-edit HEAD")
git("push")

# %% [markdown]
# ## Exercise L10.10
#
# `switch -c` makes the branch and moves to it, so the new `shopping.py` is written while
# `quantities` is checked out, and the commit lands there. After `switch main`, the lab's cell
# commits to `main`, so the branches diverge and `merge` makes a merge commit, with Git's
# message. `branch -d` deletes the merged branch. Common mistakes: skipping the first cell, so
# the change is committed on `main` and there is nothing to merge (the parent count fails);
# forgetting to switch back to `main` in the second cell, so the README commit lands on the
# branch; and `git branch -d` before the merge, which Git refuses because the branch isn't merged.

# %% tags=["answer-L10.10a"]
git("switch -c quantities")

# %% tags=["answer-L10.10b"]
git("add shopping.py")
git('commit -m "Show a quantity for each item"')
git("switch main")

# %% tags=["answer-L10.10c"]
git("merge quantities")
git("branch -d quantities")
