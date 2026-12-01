# ---
# jupyter:
#   description: 'Build and audit a small evaluation of a ticket classifier: a contrast
#     set, parsing and grading, paired cases, agreement between graders, and intervals.'
#   jupytext:
#     cell_metadata_filter: nbgrader,-all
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
# # PA3: An evaluated classifier
#
# **Objectives:** LO-5.1, LO-5.2, LO-5.3, LO-6.2, LO-7.1, LO-7.2, LO-7.3, LO-7.4, and LO-3.3
# again\
# **When:** after [Module 7](../../modules/07-evaluating-prompts/index.md), as the
# [suggested pace](../../README.md#suggested-pace) places it\
# **Points:** 20, for scoring yourself; the course has no grades\
# **Time:** about 3 hours
#
# Build and audit a small dispatch evaluation. Use the bundled cases for the numeric checks
# and write a separate six-case test set of your own. Include typical tickets, edge cases, and
# misleading wording. Reserve at least two cases for a final check and write one sentence
# explaining the expected queue for each. Label every illustrative response you write.
#
# Replace the indicated lines in each answer cell and run the check below it. Restart the kernel
# and run all cells before you record your result. Keep the tests unchanged. The course's
# [policies](../../README.md#policies) apply.

# %% [markdown]
# ## Setup

# %%
from collections import Counter
from math import isclose, sqrt
from random import Random
import re
from statistics import mean
from xml.etree import ElementTree
from promptlab import load_json

cases = load_json("evaluation/cases.json")
judgments = load_json("evaluation/judgments.json")

# %% [markdown]
# ## Provided code
#
# Problem 4 uses this paired bootstrap, the one you wrote in Lab 7's Exercise L7.5. Run the cell
# and use the function as it is.

# %%
def paired_bootstrap(a, b, *, repeats=2000, seed=101):
    """Estimate B minus A, with a 95% percentile interval, from paired case scores."""
    if len(a) != len(b) or not a or repeats < 2:
        raise ValueError("Provide equal nonempty case scores and at least two resamples.")
    deltas = [right - left for left, right in zip(a, b, strict=True)]
    rng = Random(seed)
    samples = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(repeats))
    return mean(deltas), samples[int(0.025 * (repeats - 1))], samples[int(0.975 * (repeats - 1))]

# %% [markdown]
# ## Problem 1: Select a contrast set (LO-5.1, LO-5.2, LO-5.3, 4 points)
#
# Select exactly one example from each queue in the order repair, billing, account. Use Jaccard
# similarity on lowercased alphabetic word sets. Break ties by ID. Raise ValueError if a queue has
# no examples. Write the selected rows as input/output example blocks in your prompt draft.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa3-1", "schema_version": 3, "task": false}
def select(query, pool):
    ### BEGIN SOLUTION
    words = lambda text: set(re.findall(r"[a-z]+", text.lower()))
    query_words = words(query)
    def score(row):
        terms = words(row["text"])
        return (-len(query_words & terms) / max(1, len(query_words | terms)), row["id"])
    out = []
    for label in ("repair", "billing", "account"):
        out.append(min((r for r in pool if r["label"] == label), key=score))
    return out
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa3-1-tests", "schema_version": 3, "task": false, "points": 4}
pool = load_json("tickets.json")
query, others = pool[13], pool[:13] + pool[14:]
examples = select(query["text"], others)
assert [r["label"] for r in examples] == ["repair", "billing", "account"], \
    "Return one row for each queue, in the order repair, billing, account."
assert examples[1]["id"] == "T10", \
    f"The billing row most like {query['id']} is T10; your function chose {examples[1]['id']}."
### BEGIN HIDDEN TESTS
assert [row["id"] for row in select("", pool)] == ["T01", "T09", "T17"], \
    "When every score ties, choose the row with the smallest ID."
assert select("", list(reversed(pool))) == select("", pool), \
    "The result must not depend on the order of the pool."
try:
    select("brakes", [r for r in pool if r["label"] != "account"])
except ValueError:
    pass
else:
    raise AssertionError("A pool with no account rows should raise ValueError.")
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 2: Parse and grade a classifier (LO-6.2, LO-3.3, LO-7.2, 3 points)
#
# Parse each response using the exact label contract. Return the number of correct runs for a row
# and version. Compare text to the reference exactly. In a separate prompt draft, ask for tagged
# evidence and exactly one tagged answer and explain what would be validated.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa3-2", "schema_version": 3, "task": false}
def correct_runs(row, version):
    ### BEGIN SOLUTION
    return sum(response == f"Label: {row['expected']}" for response in row[version])
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa3-2-tests", "schema_version": 3, "task": false, "points": 3}
assert correct_runs({"expected": "repair", "A": ["Label: repair", "repair"]}, "A") == 1, \
    "Only the exact text \"Label: repair\" counts as a correct run."
### BEGIN HIDDEN TESTS
assert correct_runs({"expected": "billing", "A": ["Label: billing\n"]}, "A") == 0, \
    "A trailing line break breaks the label contract."
assert correct_runs({"expected": "account", "B": []}, "B") == 0, \
    "A version with no runs has no correct runs."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 3: Require one final section (LO-6.2, 3 points)
#
# Extract exactly one nonempty answer tag, trimming its contents. Raise ValueError for malformed
# or repeated sections. Use re.DOTALL.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa3-3", "schema_version": 3, "task": false}
def extract(text):
    ### BEGIN SOLUTION
    if text.count("<answer>") != 1 or text.count("</answer>") != 1:
        raise ValueError("Expected exactly one opening and one closing answer tag.")
    matches = re.findall(r"<answer>(.*?)</answer>", text, flags=re.DOTALL)
    if len(matches) != 1 or not matches[0].strip():
        raise ValueError("Expected one nonempty answer section.")
    return matches[0].strip()
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa3-3-tests", "schema_version": 3, "task": false, "points": 3}
assert extract("<why>invoice</why><answer>billing</answer>") == "billing", \
    "Return the contents of the answer tag."
### BEGIN HIDDEN TESTS
assert extract("<answer> billing </answer>") == "billing", \
    "Trim spaces from the answer's contents."
assert extract("<why>invoice</why>\n<answer>\nbilling\n</answer>") == "billing", \
    "An answer that spans lines still counts; match it with re.DOTALL."
for text in ("", "<answer> </answer>", "<answer>x</answer><answer>y</answer>",
             "<answer><answer>billing</answer>"):
    try:
        extract(text)
    except ValueError:
        pass
    else:
        raise AssertionError(f"{text!r} has no single nonempty answer; raise ValueError.")
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 4: Keep cases paired (LO-7.1, LO-7.3, LO-7.4, 5 points)
#
# Use only rows in split. For each version compute normalized case scores in the input order.
# Return paired_bootstrap on those scores using the helper defaults. Explain how you protect split
# integrity.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa3-4", "schema_version": 3, "task": false}
def compare(rows, split):
    ### BEGIN SOLUTION
    group = [r for r in rows if r["split"] == split]
    scores = [[correct_runs(r, version) / len(r[version]) for r in group]
              for version in ("A", "B")]
    return paired_bootstrap(*scores)
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa3-4-tests", "schema_version": 3, "task": false, "points": 5}
estimate, lo, hi = compare(cases, "dev")
assert lo <= estimate <= hi, "Return the estimate and then the interval that contains it."
assert estimate > 0, "On the development cases, B scores higher than A."
### BEGIN HIDDEN TESTS
one = {"split": "holdout", "expected": "repair", "A": [""], "B": ["Label: repair"]}
assert compare([one], "holdout") == (1, 1, 1), "One case where B passes and A fails gives 1."
dev_row = dict(one, split="dev", A=["Label: repair"], B=[""])
assert compare([one, dev_row], "holdout") == (1, 1, 1), \
    "Use only the rows in the requested split."
half = dict(one, A=["", "Label: repair"], B=["Label: repair", "Label: repair"])
assert compare([half], "holdout") == (0.5, 0.5, 0.5), \
    "Divide each case's correct runs by its number of runs."
dev = [r for r in cases if r["split"] == "dev"]
scores = [[sum(x == f"Label: {r['expected']}" for x in r[v]) / len(r[v]) for r in dev]
          for v in ("A", "B")]
assert compare(cases, "dev") == paired_bootstrap(*scores), \
    "Pass the A scores, then the B scores, to paired_bootstrap with its default settings."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 5: Agreement and intervals (LO-7.2, LO-7.3, 5 points)
#
# Implement agreement from Lab 7 and Wilson's interval using z=1.96. Return a four-tuple with
# observed agreement, kappa (None when undefined), and the Wilson interval endpoints around passes
# of total. Raise ValueError for an empty list of judgments, a nonpositive total, or passes
# outside the range from 0 to total.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa3-5", "schema_version": 3, "task": false}
def stats(rows, passes, total):
    ### BEGIN SOLUTION
    n = len(rows)
    if not n or total <= 0 or not 0 <= passes <= total:
        raise ValueError("Need judgments and a valid trial count.")
    observed = sum(r["human"] == r["judge"] for r in rows) / n
    p, q = (sum(r[key] for r in rows) / n for key in ("human", "judge"))
    expected = p*q + (1-p)*(1-q)
    kappa = (observed-expected) / (1-expected) if expected < 1 else None
    z = 1.96
    rate = passes / total
    scale = 1 + z**2 / total
    center = (rate + z**2 / (2*total)) / scale
    radius = z * sqrt(rate*(1-rate)/total + z**2/(4*total**2)) / scale
    return observed, kappa, max(0, center-radius), min(1, center+radius)
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa3-5-tests", "schema_version": 3, "task": false, "points": 5}
obs, k, lo, hi = stats(judgments, 8, 10)
assert isclose(obs, 0.8), f"The human and the judge agree on 24 of 30 rows; got {obs}."
assert 0 < k < obs, "Kappa is below observed agreement when chance agreement is positive."
assert 0.48 < lo < 0.50 and 0.94 < hi < 0.95, f"Wilson's interval for 8 of 10; got {lo}, {hi}."
### BEGIN HIDDEN TESTS
assert isclose(k, 4 / 7), f"With chance agreement 8/15, kappa is 4/7; got {k}."
obs, k, lo, hi = stats([{"human": False, "judge": False}], 0, 10)
assert obs == 1 and k is None, "When chance agreement is 1, kappa is undefined: return None."
assert isclose(lo, 0, abs_tol=1e-12) and 0 < hi < 0.5, \
    f"Wilson's interval for 0 of 10; got {lo}, {hi}."
assert isclose(stats(judgments, 10, 10)[3], 1), "Wilson's upper end for 10 of 10 is 1."
for bad in (([], 1, 2), (judgments, 11, 10), (judgments, -1, 10), (judgments, 0, 0)):
    try:
        stats(*bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"stats with {len(bad[0])} rows and {bad[1]} of {bad[2]} "
                             "should raise ValueError.")
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Tools you used
#
# Say which tools you used and how, or write “none.”
