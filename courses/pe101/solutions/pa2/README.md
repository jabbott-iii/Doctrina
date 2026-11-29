# PA2 answer key and grading notes

`pa2.py`, paired with `pa2.ipynb`, is the source of PA2: the model solutions, the visible tests,
and the hidden tests. Students receive `assignments/pa2/pa2.ipynb`, which
`tools/student_version.py` makes from it. Change the source, never the student version, and then
make the student version again.

The autograder awards each test cell's points when every test in it passes, 22 points in all. The
prompt drafts and their rubric scores are the student's own notes and carry no points. The model
prompts below show what a full-credit revision looks like.

## Reasoning and common mistakes

### Problem 1: Assemble a request

The request has exactly four keys, and the ticket is the only user message, unchanged. The system
prompt carries everything that is the same for every ticket: the three queues, the rule for a
ticket that mentions two topics, and the `Label:` contract. The hidden tests check that two
tickets get the same system prompt, so a student who pastes the ticket into the system prompt
loses the points. Two other mistakes are common. Wrapping the ticket in `<ticket>` tags, as
Module 4 teaches, breaks this problem's "unchanged" requirement. A `max_tokens` sized for the
label alone, such as 60, leaves no room for thinking, which counts toward the limit on Opus 5.5,
so the reply could stop at `max_tokens` before the label. The hidden tests ask for at least 1,000.

### Problem 2: Check a receipt reply

`text == text.strip()` rejects leading and trailing spaces, and `len(text.splitlines()) == 1`
rejects every kind of line break, `\r` included, which a check for `"\n"` alone misses. The
common mistake is an off-by-one in the word limit: `< limit` rejects a reply of exactly `limit`
words, which the hidden tests accept. An empty string needs its own check, because `"".split()`
has zero words and passes a bare `<= limit`.

### Problem 3: Render a versioned prompt

`Template.get_identifiers()` lists the template's fields, and comparing that set with the keys of
`values` catches missing and extra fields in one test. `Template.is_valid()` catches a lone `$`,
which `get_identifiers()` skips. Escaping each value once with `escape` keeps the XML well formed,
and a `$` inside a value stays as it is, because `substitute` doesn't scan the values it inserts.
Students often escape twice, which turns `&` into `&amp;amp;`, or use `safe_substitute` without the
validity check, which leaves a broken placeholder in the prompt.

### Problem 4: Extract and version profile changes

A dictionary lookup on the exact text accepts the three answer forms and nothing else. The common
mistake is to `strip()` or lowercase the text first, which accepts `Field: email` with a trailing
line break or `field: email`. The point of an exact contract is that a format drift shows up as a
failure, not as a silent repair.

### Problem 5: List what changed between versions

`unified_diff` starts with two header lines, `--- ` and `+++ `, so slicing them off with `[2:]`
leaves hunk headers, context lines that start with a space, and changed lines that start with `-`
or `+`. The common mistake is filtering out every line that starts with `---` or `+++`. A removed
line whose own text starts with `--` appears in the diff as `---`, so that filter drops a real
change; a hidden test checks it. A set difference of the two texts' lines misses a repeated line
that was removed while another copy stayed, which another hidden test checks. `ndiff` gives the
same changed lines and passes the tests.

## Model prompt notes

**Routing.** Use one user turn for the ticket. The model version in the notebook's solution
spells out the queue names, the current request rule, and the output form. A prompt that
starts “Sort this” earns 1/10 before context and constraints are added. The revision earns
10/10 on the rubric with “for the dispatcher” as the audience and queue routing as its purpose.

**Receipt reply.** “For a customer who asked about a receipt, acknowledge the request in one
line of at most 20 words. Ask for the invoice reference if it is missing. Avoid promises.”
This states the fallback, format, audience, and scope. Add the original ticket to earn full
context credit.

**Profile change.** “For an account clerk, extract the requested profile field from the
ticket. Return exactly Field: email, Field: address, or Field: unknown. Use unknown for a
missing or ambiguous request.” Save the draft and revision separately, and use Problem 5's
`changes` to point to the new fallback line.
