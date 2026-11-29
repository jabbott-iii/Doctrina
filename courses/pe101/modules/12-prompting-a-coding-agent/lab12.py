# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: tags,-all
#     formats: ipynb,py:percent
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
# # Lab 12: Prompting a coding agent
#
# **Objectives** LO-12.1, LO-12.2, LO-12.3  
# **Prerequisites** The [Module 12 reading](index.md)  
# **Time** About 2.5 hours.
#
# Trace an illustrative session, write two coding task prompts, and test an untouched copy of the fictional shop package before reviewing three diffs.
#
# Use a fresh kernel and run the cells from top to bottom. Fill each answer cell, then run its
# check. The checks raise errors until their exercises are complete. This notebook runs locally.

# %% [markdown]
# ## Setup

# %%
import sys
import hashlib
import pathlib
import shutil
import subprocess
from tempfile import TemporaryDirectory
from promptlab import data_path, load_json

task = load_json("agent/task.json")
session = load_json("agent/session.json")
diffs = load_json("agent/diffs.json")
starter = data_path("agent/task.json").parents[2] / "starter-repo"

print("Python", sys.version.split()[0])

# %% [markdown]
# ## Identify information sources
#
# Predict which event tells the agent how underscores work. Then inspect the trace.

# %%
print(session["source"])
for turn in session["turns"]:
    print(turn["event"], turn["origin"], turn["detail"], sep=" | ")

# %% [markdown]
# ### Exercise L12.1 (LO-12.1, ★★, about 25 minutes)
#
# **Find a decision following evidence.** Return zero-based positions of model events whose origin is tool_result. If an evidence field is absent, do not count the event. Explain exactly what the preceding tool outputs supplied.

# %% tags=["answer-L12.1"]
def decision_positions(turns):
    raise NotImplementedError("L12.1")

# %% tags=["raises-exception"]
assert decision_positions(session["turns"]) == [3, 5]
assert decision_positions([{"event": "model"}]) == []
print("passed")

# %% [markdown]
# ### Exercise L12.2 (LO-12.2, ★★, about 25 minutes)
#
# **Write a checkable agent task.** Return a prompt with the goal verbatim, both file names, each constraint, and the verification command. Score it with the prompt rubric. Draft a second prompt for preventing a pricing regression and score it in your notes.

# %% tags=["answer-L12.2"]
def task_prompt(task):
    raise NotImplementedError("L12.2")

# %% tags=["raises-exception"]
prompt = task_prompt(task)
assert all(item in prompt for item in [task["goal"], task["verification"],
                                       *task["files"], *task["constraints"]])
assert "Report" in prompt
print("passed")

# %% [markdown]
# ### Exercise L12.3 (LO-12.3, ★★, about 25 minutes)
#
# **Supply a local check command.** Copy the starter to a scratch directory. Implement a function that invokes the current Python with unittest discover -v. Run it in the supplied path, capture text output, and return the return code. Use an argument list and let subprocess run without a shell.

# %% tags=["answer-L12.3"]
def check_package(path):
    raise NotImplementedError("L12.3")

# %% tags=["raises-exception"]
with TemporaryDirectory() as scratch:
    work = shutil.copytree(starter, scratch, dirs_exist_ok=True)
    assert check_package(work) == 0, "The untouched starter's tests pass, so return 0."
    shop = pathlib.Path(work, "repair_shop.py")
    shop.write_text(shop.read_text().replace('name.replace("_", " ")', "name"))
    assert check_package(work) != 0, \
        "With service_label broken, a test fails: return the test run's nonzero code."
print("passed")

# %% [markdown]
# ### Exercise L12.4 (LO-12.3, ★★, about 25 minutes)
#
# **Review three diffs.** For A, B, and C, return a dictionary keyed by ID. Each value is a pair:
# the review, one of accept, regression, or out_of_scope, and the changed line that supports it,
# copied from the diff without its leading `+` or `-`. Compare each diff with the task's goal and
# constraints, and run the tests on a scratch copy if that helps. Don't apply a draft to the
# starter folder itself.

# %% tags=["answer-L12.4"]
def reviews():
    raise NotImplementedError("L12.4")

# %% tags=["raises-exception"]
for draft in diffs:
    print(draft["id"], draft["source"], draft["diff"], sep="\n")

# The expected reviews are stored as SHA-256 digests of "<ID>:<review>", so this cell doesn't
# show them.
EXPECTED = {"A": "80d1587141ec684552699bb6d9443402f5b16735563c964906201c6f005e0c7a",
            "B": "768924fd3df4fc717aeb69af75179559d1a40c70dc64c555c4324e295b8c01af",
            "C": "23a1b2064576d45e5c42cd61c41aa81e4a4050eaf1221daa4e8d762e1aadde50"}
answers = reviews()
assert sorted(answers) == ["A", "B", "C"], "Return a review for each of A, B, and C."
for draft in diffs:
    review, line = answers[draft["id"]]
    assert review in {"accept", "regression", "out_of_scope"}, \
        f"{draft['id']}: use accept, regression, or out_of_scope; got {review!r}."
    changed = {row[1:].strip() for row in draft["diff"].splitlines()
               if row[:1] in ("+", "-") and not row.startswith(("+++", "---"))}
    assert line.strip() in changed, \
        f"{draft['id']}: copy one changed line from the diff as your evidence."
    digest = hashlib.sha256(f"{draft['id']}:{review}".encode()).hexdigest()
    assert digest == EXPECTED[draft["id"]], \
        f"{draft['id']}: reread the diff against the task's constraints, and run the tests on a copy."
print("passed")

# %% [markdown]
# ## Summary
#
# You reconstructed a session, scored reproducible task prompts, ran a trusted local check, and reviewed three illustrative changes.
