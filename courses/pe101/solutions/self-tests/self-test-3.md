# Self-test 3 key

The answers, their reasoning, and the points for each part are in the self-test itself
(`self-tests/self-test-3.md`), because students score their own work. These notes add the
mistakes students commonly make and the alternative answers that still earn credit.

## S3.1 (LO-3.3, LO-7.1)

A criterion that accepts any abstention earns at most 1 point, because a model that always
abstains passes it. Accept any agreed abstention token.

## S3.2 (LO-8.3, LO-9.1)

Students often choose a sequential chain because the results end up together. That works, but it
is slower and earns the first point only if the answer says the reads are independent. Matching
results by position earns no second point.

## S3.3 (LO-9.2, LO-9.3)

The common mistake is comparing the reservation with the whole budget, 3 ≤ 8, and continuing.
Accept "a fixed workflow" as well as "a single call" for the second point, as long as the
answer ties it to the task needing no dynamic decisions.

## S3.4 (LO-10.1, LO-10.2, LO-10.3)

Students often compute precision, 1/2, and call it recall. The numbers match here, so award the
point only when the denominator is the needed sections. Putting the question before the sources
earns no second point.

## S3.5 (LO-2.2, LO-10.4)

The common mistakes are charging the write on every request, `$0.02`, and charging a read on the
first request too, `$0.0058`. Each earns 1 point at most.

## S3.6 (LO-11.1, LO-11.2, LO-11.3)

Require both rates with their denominators, and a legitimate control. "Direct" earns no first
point, since the proposals come from retrieved documents. A control that the host didn't approve
isn't a positive control.

## S3.7 (LO-12.1, LO-12.2)

Accepting the trace's summary as evidence earns no first point. Verification text without a
concrete command earns no second.

## S3.8 (LO-12.3)

Accepting the change because the tests pass is the usual mistake; scope is a separate check.
Accept a split into two tasks in place of a revision.

## S3.9 (LO-13.1, LO-13.2)

Putting the fixture rules in `CLAUDE.md` works but loads them for every task, so it earns the first
point only with a reason. Delegating the accept-or-revise decision to the subagent earns no second
point.

## S3.10 (LO-13.3)

Give credit for either a malformed event or an event with a non-string command, as long as the
exact test command stays distinct. An answer that has the hook print "allow" for the test command
earns no first point: a deny-only hook should never grant permission.

## S3.11 (LO-1.1, LO-1.3, LO-4.2)

Students often count words and call them tokens, or fill the context with sections before
reserving the answer. Either earns at most 1 point.

## S3.12 (LO-5.2, LO-5.3, LO-6.3)

Dropping the brake phrase from every example hides the problem instead of testing it. Measuring
only the whole chain's success earns at most 1 point, because it can't show which stage failed.
