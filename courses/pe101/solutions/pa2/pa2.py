# ---
# jupyter:
#   description: 'Write and score a versioned library of a bicycle shop''s prompts:
#     routing, receipt replies, and profile-change extraction, rendered from templates
#     and diffed.'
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
# # PA2: A prompt library
#
# **Objectives:** LO-3.1, LO-3.2, LO-3.3, LO-4.1, LO-4.2, LO-4.3, and LO-2.1 again\
# **When:** after [Module 4](../../modules/04-structure-data-and-templates/index.md), as the
# [suggested pace](../../README.md#suggested-pace) places it\
# **Points:** 22, for scoring yourself; the course has no grades\
# **Time:** about 3 hours
#
# You are preparing a versioned set of dispatch prompts for a bicycle repair shop. Write and
# score a routing prompt, a receipt-reply prompt, and a profile-change extraction prompt.
# Use the [prompt rubric](../../prompt-rubric.md) and record your draft and revised scores
# with the words that justify them. Keep both versions in your own work folder. The tests
# check coverage of key terms and exact text contracts. Read your prompts aloud to check whether
# a dispatcher could use them unaided.
#
# Replace the indicated lines in each answer cell and run the check below it. Restart the kernel
# and run all cells before you record your result. Keep the tests unchanged. The course's
# [policies](../../README.md#policies) apply.

# %% [markdown]
# ## Setup

# %%
from difflib import unified_diff
from string import Template
from xml.etree import ElementTree
from xml.sax.saxutils import escape
from promptlab import data_path, load_json

MODELS = load_json("prices.json")["models"]
v1 = data_path("prompts/route-v1.txt").read_text(encoding="utf-8")
v2 = data_path("prompts/route-v2.xml").read_text(encoding="utf-8")

# %% [markdown]
# ## Problem 1: Assemble a request (LO-3.1, LO-3.2, LO-2.1, 5 points)
#
# Write one system prompt for every dispatch ticket. It names the three queues, repair, billing,
# and account, and the exact label contract, `Label: <queue>`. Return a request dictionary with
# exactly the keys model, system, max_tokens, and messages. Use a model ID from `MODELS`, a
# max_tokens of at least 1,000, and one user message whose content is the ticket, unchanged. The
# label is a few tokens, but on a model that thinks before it answers, such as Opus 5.5, the
# thinking counts toward max_tokens too (Module 2).

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa2-1", "schema_version": 3, "task": false}
def request(ticket):
    ### BEGIN SOLUTION
    system = ("Route for the dispatcher. Use repair for service, billing for receipts and "
              "charges, and account for profiles. Prefer the current request. Return exactly "
              "Label: <queue>.")
    return {"model": "claude-opus-5-5", "system": system, "max_tokens": 2000,
            "messages": [{"role": "user", "content": ticket}]}
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa2-1-tests", "schema_version": 3, "task": false, "points": 5}
r = request("Need a receipt")
assert set(r) == {"model", "system", "max_tokens", "messages"}, \
    f"Use exactly the keys model, system, max_tokens, and messages; got {sorted(r)}."
assert r["messages"] == [{"role": "user", "content": "Need a receipt"}], \
    "Send one user message whose content is the ticket, unchanged."
missing = [x for x in ("repair", "billing", "account", "Label:") if x not in r["system"]]
assert not missing, f"The system prompt should name {missing}."
### BEGIN HIDDEN TESTS
assert r["model"] in MODELS, f"Use a model ID from MODELS; got {r['model']!r}."
assert r["max_tokens"] >= 1000, \
    "Leave room for thinking as well as the label: a max_tokens of at least 1,000."
other = request("profile update")
assert other["system"] == r["system"], "Use the same system prompt for every ticket."
assert other["messages"] == [{"role": "user", "content": "profile update"}], \
    "Send each ticket as the only user message."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 2: Check a receipt reply (LO-3.1, LO-3.3, 4 points)
#
# Write a separate prompt for a clerk who acknowledges the receipt request and may ask for
# an invoice reference. Your checker returns True for exactly one nonempty line with at most
# limit whitespace-separated words. Line breaks and leading or trailing spaces are disallowed.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa2-2", "schema_version": 3, "task": false}
def reply_format(text, limit=20):
    ### BEGIN SOLUTION
    return (text == text.strip() and bool(text) and len(text.splitlines()) == 1
            and 1 <= len(text.split()) <= limit)
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa2-2-tests", "schema_version": 3, "task": false, "points": 4}
assert reply_format("Could you share the invoice number?", 8), "One line of six words fits 8."
assert not reply_format("One\nTwo", 5), "Reject a reply with a line break."
assert not reply_format("", 5), "Reject an empty reply."
### BEGIN HIDDEN TESTS
assert not reply_format("Lead space ", 5), "Reject leading or trailing spaces."
assert not reply_format("Too many words", 2), "Reject a reply over the word limit."
assert reply_format("Exactly three words", 3), "A reply of exactly limit words fits."
assert not reply_format("line\rbreak", 5), "A carriage return is a line break too."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 3: Render a versioned prompt (LO-4.1, LO-4.2, LO-4.3, 6 points)
#
# Render an XML template with string.Template. Only text nodes have fields. Require all and
# only the declared keys. Raise ValueError for invalid templates or key mismatches. Escape each
# value once and compare your versioned drafts to see which instructions changed.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa2-3", "schema_version": 3, "task": false}
def render_prompt(text, values):
    ### BEGIN SOLUTION
    template = Template(text)
    required = set(template.get_identifiers())
    if not template.is_valid() or set(values) != required:
        raise ValueError("Supply exactly the template fields.")
    return template.substitute({key: escape(value) for key, value in values.items()})
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa2-3-tests", "schema_version": 3, "task": false, "points": 6}
result = ElementTree.fromstring(render_prompt(v2, {"ticket": "A & B", "rules": "Route"}))
assert [child.tag for child in result] == ["ticket", "instructions", "question"], \
    "The rendered route-v2 prompt has ticket, instructions, and question elements."
assert result.findtext("ticket") == "A & B", "Escape the value so the parser recovers it exactly."
### BEGIN HIDDEN TESTS
assert render_prompt("<r>$value</r>", {"value": "</r> $9"}) == "<r>&lt;/r&gt; $9</r>", \
    "Escape each value once, and leave a $ inside a value alone."
for bad_values in ({}, {"x": "ok", "other": "extra"}):
    try:
        render_prompt("<t>$x</t>", bad_values)
    except ValueError:
        pass
    else:
        raise AssertionError(f"Fields {sorted(bad_values)} don't match the template's; "
                             "raise ValueError.")
try:
    render_prompt("<t>$x costs $</t>", {"x": "ok"})
except ValueError:
    pass
else:
    raise AssertionError("A lone $ makes the template invalid; raise ValueError.")
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 4: Extract and version profile changes (LO-3.1, LO-3.3, LO-4.3, 4 points)
#
# Draft a profile-field extraction prompt. Its versioned files should show an explicit
# fallback for ambiguity. Implement a classifier for the exact answer forms `Field: email`,
# `Field: address`, and `Field: unknown`. Return the field or None for invalid output.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa2-4", "schema_version": 3, "task": false}
def parse_field(text):
    ### BEGIN SOLUTION
    fields = {"Field: email": "email", "Field: address": "address", "Field: unknown": "unknown"}
    return fields.get(text)
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa2-4-tests", "schema_version": 3, "task": false, "points": 4}
assert parse_field("Field: unknown") == "unknown", "Field: unknown is a valid answer."
assert parse_field("Field: street") is None, "Return None for a field outside the three."
### BEGIN HIDDEN TESTS
assert parse_field("Field: email") == "email", "Field: email is a valid answer."
assert parse_field("Field: address") == "address", "Field: address is a valid answer."
assert parse_field("Field: email\n") is None, "Match the whole answer: no trailing line break."
assert parse_field("field: email") is None, "Match the answer's capitalization exactly."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 5: List what changed between versions (LO-4.3, 3 points)
#
# Return a dictionary with two lists of lines: `"removed"`, the lines of `old` that a unified
# diff marks with `-`, and `"added"`, the lines of `new` it marks with `+`, each without its
# marker and in diff order. Leave out the two file header lines (`---` and `+++`), the hunk
# headers (`@@`), and unchanged context lines. Use `unified_diff` with `lineterm=""`. Two
# identical texts give two empty lists. Compare your route prompts' versions with it and say in
# your notes which change addresses which failure.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa2-5", "schema_version": 3, "task": false}
def changes(old, new):
    ### BEGIN SOLUTION
    lines = list(unified_diff(old.splitlines(), new.splitlines(), lineterm=""))[2:]
    return {"removed": [line[1:] for line in lines if line.startswith("-")],
            "added": [line[1:] for line in lines if line.startswith("+")]}
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa2-5-tests", "schema_version": 3, "task": false, "points": 3}
delta = changes(v1, v2)
assert delta["removed"] == ["Sort this ticket.", "$ticket"], \
    f"route-v2 replaces both lines of route-v1; got {delta['removed']}."
assert delta["added"][:2] == ["<dispatch>", "  <ticket>$ticket</ticket>"], \
    "List the added lines without their + marker, keeping their indentation."
assert changes(v1, v1) == {"removed": [], "added": []}, "Identical texts have no changes."
### BEGIN HIDDEN TESTS
assert len(delta["added"]) == 5, "route-v2 adds five lines."
before = "Route the ticket.\nUse repair for service.\nUse billing for receipts.\nReturn a label."
after = "Route the ticket.\nUse repair for service.\nUse billing for charges.\nReturn a label."
assert changes(before, after) == {"removed": ["Use billing for receipts."],
                                  "added": ["Use billing for charges."]}, \
    "Leave out the unchanged context lines."
assert changes("a\n-- note\nb", "a\n-- new note\nb") == {"removed": ["-- note"],
                                                         "added": ["-- new note"]}, \
    "A removed line that starts with -- appears as --- in the diff; skip only the two headers."
assert changes("a\n++ x", "a\n++ y") == {"removed": ["++ x"], "added": ["++ y"]}, \
    "An added line that starts with ++ appears as +++ in the diff; skip only the two headers."
repeat = "Route.\nCheck the stop reason.\nReturn a label.\nCheck the stop reason."
assert changes(repeat, "Route.\nCheck the stop reason.\nReturn a label.") == {
    "removed": ["Check the stop reason."], "added": []}, \
    "Removing one copy of a repeated line is a change, even though the line still appears."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Tools you used
#
# Say which tools you used and how, or write “none.”
