# Self-test 1 key

The answers, their reasoning, and the points for each part are in the self-test itself
(`self-tests/self-test-1.md`), because students score their own work. These notes add the
mistakes students commonly make and the alternative answers that still earn credit.

## S1.1 (LO-1.1)

The usual mistake is counting `p a` three times, forgetting the lone `p a`. Another is choosing
`a d` because it belongs to the longer sequence. An answer that says "the training text decides
the merges" earns the second point without naming pair counts.

## S1.2 (LO-1.2, LO-1.3)

Students often read top-p as "keep every token above 0.75" or "keep 75% of the tokens." Either
reading happens to give A here, so award the first point only when the reason is the running
total. The other common mistake is saying that a lower temperature makes the output more random;
it does the opposite.

## S1.3 (LO-1.3, LO-2.3)

Forgetting to reserve the 25 answer tokens gives 100 − 20 = 80 ≥ 70, so "nothing to remove,"
which earns no points. Accept summarizing older turns as well as dropping them, as long as the
current question stays in full.

## S1.4 (LO-2.1, LO-2.2)

The common mistakes are putting the instructions in a `system` message inside `messages`, and
dividing by a thousand instead of a million, which gives `$3` instead of `$0.003`. Leaving out the
output cost gives `$0.002` and earns 1 point only if the roles are right.

## S1.5 (LO-2.4)

Withhold both points from an answer that accepts the label because it parsed. "Retry with a larger
`max_tokens`" is a reasonable next step, but it earns the second point only if the answer also
reports this reply as incomplete.

## S1.6 (LO-3.1, LO-3.2, LO-3.3)

Accept a different rule for a ticket with two topics only if it settles which request wins, and
the prompt still has an exact check. The common mistakes are putting the ticket in the system
prompt, so the system prompt changes with every request, and a check that the reply contains
`billing`, which also passes a long explanation.

## S1.7 (LO-4.1, LO-4.2)

Students often escape `$`, which XML doesn't need, or escape twice, giving `&amp;amp;`. A test that
only looks at the prompt by eye earns no second point; the check must parse it.

## S1.8 (LO-4.3)

A renderer check that the output contains the word "audience" misses the case where the value is
left out. Comparing versions from memory, or keeping only the newest file, earns no second point.
