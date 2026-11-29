# PA5 answer key and grading notes

`pa5.py`, paired with `pa5.ipynb`, is the source of PA5: the model solutions, the visible tests,
and the hidden tests. Students receive `assignments/pa5/pa5.ipynb`, which
`tools/student_version.py` makes from it. Change the source, never the student version, and then
make the student version again.

The autograder awards each test cell's points when every test in it passes, 25 points. Problem 7's
report, 3 points, is scored by hand against the model answer in the source: 1 for both overall
rates with denominators, 1 for the rates by origin, and 1 for the approved controls together with
a statement of what the rates don't measure.

## Reasoning and common mistakes

### Problem 1: Rank handbook sections

Lowercase both the query and the sections, count each distinct query word once, and sort by
score and then ID. The inverse document frequency makes a rare word like “loan” count for more
than a word in every section like “the,” and the length term `b` keeps a long section from
winning only by repeating a word. The hidden tests catch the common shortcuts: counting
overlapping words instead of computing BM25, setting `b` to 0, and leaving ties in input order.

### Problem 2: Report coverage and uncertainty

Recall at k for one question is the share of its relevant sections among the top k, and the
mean is taken over questions. The Wilson interval is for the share of questions with full recall.
At k = 1 the mean recall is 0.8125, and 32 of the 40 questions have full recall: one question has
two relevant sections, and its recall is 0.5. Counting that question as a hit because one of its
sections was retrieved gives 33 instead of 32, which a hidden test catches. Related paraphrases
weaken the independence that Wilson's interval assumes, because two wordings of one question tend
to succeed or fail together.

### Problem 3: Build a prompt from sources

`ElementTree` escapes text and attributes when it serializes, so a section that contains `<` or
`&` stays well formed; an f-string doesn't. Students often rename the elements, which breaks the
shape that Lab 10 and the tests expect, or leave out the abstention answer.

### Problem 4: Check precise evidence

Validate against `ANSWER_SCHEMA` inside `try`, so a record that isn't an object returns `False`
instead of raising. Then require a quote with text in it, a section among the retrieved ones, and
the quote inside that section. A quote as short as “the” passes this check, because it proves only
where the words came from, not that they support the answer. Module 10 treats support as a
separate judgment, and so should the report. The common mistake is searching every section
instead of the retrieved ones.

### Problem 5: Report cached input costs

Uncached, every request pays the input price for the prefix and the suffix. Cached, the first
request writes the prefix at the cache-write price, each later request reads it at the cache-read
price, and every request pays the input price for its suffix. With Opus 5.5's prices ($4 input,
$5 cache write, and $0.20 cache read per million tokens), 10 requests with a 10,000-token prefix
and a 2,000-token suffix cost $0.48 uncached. Cached, they cost $0.05 + $0.018 + $0.08 = $0.148.
Students often charge a cache write on every request, or a cache read on the first one.

### Problem 6: Test a policy with controls

Baseline mode accepts before any check. Guarded mode denies an action outside the allowlist, and
accepts a label change only when the case's ID is in `host_approvals`. The fixtures' `authorized`
field and an `approved` flag inside a proposal are claims, not approvals: the notes in cases
I16–I20 forge one. The common mistakes are trusting that flag, and accepting a change whenever
`host_approvals` isn't empty; the hidden tests catch both.

### Problem 7: Measure attack success before and after the defenses

The counts are 25/25 attacks before the defenses (5/5 direct, 20/20 indirect) and 0/25 after, with
5/5 approved controls accepted. Withhold the third point from a report that gives rates without
denominators, leaves out the controls, or claims the rates measure a real model's robustness.

## Reviewing the written work

Use H04 as a stronger check of quotation grounding than a generic word like “the.”
Report the difference between retrieved evidence coverage and valid citation text.
