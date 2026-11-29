# PA4 answer key and grading notes

`pa4.py`, paired with `pa4.ipynb`, is the source of PA4: the model solutions, the visible tests,
and the hidden tests. Students receive `assignments/pa4/pa4.ipynb`, which
`tools/student_version.py` makes from it. Change the source, never the student version, and then
make the student version again.

The autograder awards each test cell's points when every test in it passes, 20 points. Problem 5's
written answer, 3 points, is scored by hand against the model answer in the source: 1 point for
each design whose request fits it and whose justification names at least two of complexity,
value, the model's reliability at the task, and the cost of an error.

## Reasoning and common mistakes

### Problem 1: Validate and retry once

Check the stop reason before parsing: a refusal or a cut-off reply returns `None` without a
retry, because asking again can't fix either. A record must parse, pass `SCHEMA`, and have a
summary with text in it. The retry sends the ticket, the failed reply as an assistant turn, and a
user turn asking for a valid record. The common mistake is checking that the two keys exist
instead of validating against the schema, which accepts the queue `other` or an extra field; the
hidden tests catch both. Others are retrying more than once, retrying after a refusal, and
forgetting that a summary of spaces is blank.

### Problem 2: Use three tools

Every request carries `TOOLS`, and each round adds two messages: the assistant's whole content,
tool proposals included, and a user turn with one `tool_result` for each proposal, in order, with
its ID. A failed call returns an error result rather than stopping the loop, so the model can
recover. Students often append only the results, which puts two user turns in a row, or send the
tool definitions with the first request only. A loop without the `max_turns` limit runs past the
script and fails with `ScriptExhausted`.

### Problem 3: Route by result

Check the route against the known workers before calling any worker, and pass the worker the
original ticket. The common mistake is passing the route string, `"billing"`, to the worker,
which leaves it nothing to act on; a hidden test checks that the worker's request contains the
ticket. When a valid route is semantically wrong, such as `repair` for a receipt request, no
check in this code catches it. Only an evaluation with labeled tickets measures how often it
happens.

### Problem 4: Apply both limits

Before each call, stop with `cost_limit` if the spending so far plus the reservation would pass
the budget; a reservation that reaches the budget exactly is allowed. After the call, charge the
output tokens it used, not the reservation. The common mistakes are charging the reservation,
which stops the agent early, and testing with `>=`, which refuses the call that would reach the
budget exactly; the hidden tests check both. Usage over the reservation, or a tool stop with no
proposal, raises `ValueError`, because either means the script or the model broke the contract.

### Problem 5: Choose a design

A weak answer picks the agent for everything, or justifies a design by what it can do rather than
by what the request needs. A strong one starts from the request: one lookup when one tool call
answers it, a router when a ticket goes to exactly one of a few known handlers, and an agent only
when the steps depend on what earlier tools return. Award no point for a design whose request a
simpler design would answer as well, unless the justification says why the extra calls are worth
their cost.
