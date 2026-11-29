# PA3 answer key and grading notes

`pa3.py`, paired with `pa3.ipynb`, is the source of PA3: the model solutions, the visible tests,
and the hidden tests. Students receive `assignments/pa3/pa3.ipynb`, which
`tools/student_version.py` makes from it. Change the source, never the student version, and then
make the student version again.

The autograder awards each test cell's points when every test in it passes, 20 points in all. The
written work below, the student's own test set and judge prompt, carries no points; use it to
review the notes a student keeps.

## Reasoning and common mistakes

### Problem 1: Select a contrast set

Jaccard similarity is the size of the intersection of two word sets divided by the size of their
union, so a long ticket that shares many words with the query doesn't win only by being long.
`min` with the key `(-score, id)` takes the highest score and breaks ties by the smallest ID, and
`min` over an empty queue raises `ValueError` on its own. The common mistakes are ranking by the
intersection alone, which favors long tickets, and leaving ties to the pool's order, which a
hidden test catches by reversing the pool. A version that returns `None` for a missing queue
fails the hidden test for an empty account queue.

### Problem 2: Parse and grade a classifier

A run is correct only when its text equals `Label: <expected>` exactly. Students who `strip()`
first, or test with `in`, accept `Label: billing` with a trailing line break, which the exact
label contract rejects.

### Problem 3: Require one final section

Counting the opening and closing tags first rejects a repeated answer and a nested one, such as
`<answer><answer>billing</answer>`, before the regular expression runs. `re.DOTALL` lets `.` match
a line break, so an answer that spans lines still matches. Students often use `re.search`, which
takes the first of two answers, or forget `re.DOTALL`, which rejects a multi-line answer.

### Problem 4: Keep cases paired

Each case's score is its correct runs divided by its runs, so a case with six runs counts no more
than a case with three. The scores go to `paired_bootstrap` as A then B, because it estimates B
minus A. Three mistakes are common: using raw counts instead of proportions, using every row
instead of the requested split, which leaks the held-out cases into development, and passing B
before A, which flips the sign. Changing `repeats` or `seed` gives a different interval from the
reference, and the hidden tests compare with the helper's defaults.

### Problem 5: Agreement and intervals

The bundled judgments give observed agreement 24/30 = 0.8. The human marks 2/3 of rows as passes
and the judge 3/5, so chance agreement is 2/3 × 3/5 + 1/3 × 2/5 = 8/15. Kappa is then
(0.8 − 8/15) / (1 − 8/15) = 4/7, about 0.571. Wilson's interval for 8 of 10 is about
(0.490, 0.943). The common kappa mistakes are taking chance agreement as p × q alone, or dividing
by chance agreement instead of by one minus it; the hidden test checks 4/7. A student who uses the
normal approximation, p ± 1.96 × √(p(1 − p)/n), gets (0.552, 1.048) for 8 of 10, which runs past 1
and fails the visible test. Kappa is `None` when chance agreement is 1, because the formula divides
by zero.

## Review the written work

A good test set includes a receipt that mentions a repair, a mechanical fault that
mentions a price, and a profile question that mentions an appointment. Label by active
request and record which words made the decision. Split by case family if several
tickets are paraphrases. Compare the available versions on development first. Use the
holdout once, and report a comparison on illustrative responses as such.

One judge prompt asks for pass only when a dispatcher can extract exactly one known
queue and it matches the case label. Give it one pass, one wrong queue, and one
malformed output as rubric examples. Record disagreements before changing the rubric.
