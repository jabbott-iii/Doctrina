# ---
# jupyter:
#   description: 'Build a read-only assistant for a fictional shop: validate and retry,
#     use three tools, route by result, apply turn and cost limits, and choose a design.'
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
# # PA4: A tool-using assistant
#
# **Objectives:** LO-8.1, LO-8.2, LO-8.3, LO-9.1, LO-9.2, LO-9.3, and LO-2.4 and LO-6.3 again\
# **When:** after [Module 9](../../modules/09-workflows-and-agents/index.md), as the
# [suggested pace](../../README.md#suggested-pace) places it\
# **Points:** 23, for scoring yourself; the course has no grades\
# **Time:** about 3 hours
#
# Prepare a read-only assistant for the fictional shop. Use the local fixtures and check each
# stop reason. Problem 5 asks you to compare a single lookup, the router, and the bounded agent.
#
# Replace the indicated lines in each answer cell and run the check below it. Restart the kernel
# and run all cells before you record your result. Keep the tests unchanged. The course's
# [policies](../../README.md#policies) apply.

# %% [markdown]
# ## Setup

# %%
import json
from jsonschema import validate, ValidationError
from promptlab import ScriptedModel, make_response
from promptlab.shop_tools import MENU, TOOLS, tool_turn, run_tool, text_of, ask

SCHEMA = {
    "type": "object",
    "properties": {"queue": {"enum": ["repair", "billing", "account"]},
                   "summary": {"type": "string", "minLength": 1, "maxLength": 80}},
    "required": ["queue", "summary"],
    "additionalProperties": False,
}

# %% [markdown]
# ## Problem 1: Validate and retry once (LO-8.1, LO-2.4, 5 points)
#
# Return a valid dispatch record on end_turn. On refusal or any incomplete stop return None.
# On JSON parse, schema, or blank-summary failure, retry once with a user message asking for
# a valid record. Send the ticket, unchanged, as the first user message of every request.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa4-1", "schema_version": 3, "task": false}
def validated(model, ticket):
    ### BEGIN SOLUTION
    messages = [{"role": "user", "content": ticket}]
    for attempt in range(2):
        response = model({"messages": messages})
        if response["stop_reason"] != "end_turn":
            return None
        try:
            value = json.loads(text_of(response))
            validate(value, SCHEMA)
            if not value["summary"].strip():
                raise ValueError("Blank summary.")
            return value
        except (json.JSONDecodeError, ValidationError, ValueError):
            if attempt == 0:
                messages = messages + [{"role": "assistant", "content": response["content"]},
                                       {"role": "user", "content": "Return a valid dispatch record."}]
    return None
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa4-1-tests", "schema_version": 3, "task": false, "points": 5}
m = ScriptedModel(["broken", '{"queue":"repair","summary":"Flat"}'])
assert validated(m, "Flat tire") == {"queue": "repair", "summary": "Flat"}, \
    "After a reply that isn't JSON, retry and return the valid record."
assert m.calls == 2, f"Retry exactly once; the model was called {m.calls} times."
assert m.requests[1]["messages"][0]["content"] == "Flat tire", \
    "Keep the original ticket as the first message of the retry."
### BEGIN HIDDEN TESTS
assert [x["role"] for x in m.requests[1]["messages"]] == ["user", "assistant", "user"], \
    "The retry sends the ticket, the failed reply, and your request for a valid record."
m = ScriptedModel([make_response([], stop_reason="refusal")])
assert validated(m, "Flat") is None and m.calls == 1, "Return None on a refusal, without a retry."
assert validated(ScriptedModel(["bad", "{}"]), "Flat") is None, \
    "Return None when the retry fails too."
m = ScriptedModel(['{"queue":"other","summary":"Flat"}', '{"queue":"repair","summary":"Flat"}'])
assert validated(m, "Flat") == {"queue": "repair", "summary": "Flat"} and m.calls == 2, \
    "Validate against SCHEMA: an unknown queue needs a retry."
m = ScriptedModel(['{"queue":"repair","summary":"Flat","rush":true}',
                   '{"queue":"repair","summary":"Flat"}'])
assert validated(m, "Flat") == {"queue": "repair", "summary": "Flat"} and m.calls == 2, \
    "Validate against SCHEMA: an extra field needs a retry."
m = ScriptedModel(['{"queue":"repair","summary":"  "}', '{"queue":"repair","summary":"Flat"}'])
assert validated(m, "Flat") == {"queue": "repair", "summary": "Flat"} and m.calls == 2, \
    "A summary of spaces is blank and needs a retry."
m = ScriptedModel(["broken", make_response('{"queue":', stop_reason="max_tokens")])
assert validated(m, "Flat") is None, "Return None when the retry stops before end_turn."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 2: Use three tools (LO-8.2, LO-8.3, 6 points)
#
# Inspect the three definitions in TOOLS. Add a written note for each about when to call it.
# Implement the tool loop from Lab 8, including correlated success and error results, returning
# a stop reason and completed text or None. Send TOOLS with every request. After max_turns
# model calls without a final answer, return ("turn_limit", None).

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa4-2", "schema_version": 3, "task": false}
def tool_loop(model, ticket, max_turns=4):
    ### BEGIN SOLUTION
    history = [{"role": "user", "content": ticket}]
    for _ in range(max_turns):
        response = model({"messages": history, "tools": TOOLS})
        reason = response["stop_reason"]
        if reason != "tool_use":
            return reason, text_of(response) if reason == "end_turn" else None
        blocks = response["content"]
        results = [run_tool(block) for block in blocks if block["type"] == "tool_use"]
        if not results:
            raise ValueError("Missing tool proposal.")
        history.extend([{"role": "assistant", "content": blocks},
                        {"role": "user", "content": results}])
    return "turn_limit", None
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa4-2-tests", "schema_version": 3, "task": false, "points": 6}
reply = tool_turn(("p", "find_service", {"service": "brakes"}),
                    ("t", "estimate_minutes", {"service": "brakes"}),
                    ("h", "shop_hours", {"day": "Monday"}))
m = ScriptedModel([reply, "Done."])
assert tool_loop(m, "Plan a repair") == ("end_turn", "Done."), \
    "Return end_turn and the final text."
results = m.requests[1]["messages"][-1]["content"]
assert [b["tool_use_id"] for b in results] == ["p", "t", "h"], \
    "Send one result for each proposal, in order, with its ID."
### BEGIN HIDDEN TESTS
assert all(request["tools"] == TOOLS for request in m.requests), \
    "Send the tool definitions with every request."
assert [x["role"] for x in m.requests[1]["messages"]] == ["user", "assistant", "user"], \
    "The second request holds the task, the assistant's turn, and the results."
assert m.requests[1]["messages"][1]["content"] == reply["content"], \
    "Keep the assistant's whole content, tool proposals included, in the history."
assert json.loads(results[0]["content"]) == {"value": 35}, "Run each tool with run_tool."
m = ScriptedModel([tool_turn(("q", "find_service", {"service": "unknown"})),
                     make_response("cut off", stop_reason="max_tokens")])
assert tool_loop(m, "Plan") == ("max_tokens", None), \
    "Return a cut-off reply's stop reason and None."
assert m.requests[1]["messages"][-1]["content"][0]["is_error"], \
    "Return a failed call as an error result."
m = ScriptedModel([tool_turn(("a", "shop_hours", {"day": "Monday"})),
                   tool_turn(("b", "shop_hours", {"day": "Friday"}))])
assert tool_loop(m, "Hours", max_turns=2) == ("turn_limit", None) and m.calls == 2, \
    "After max_turns calls without a final answer, return turn_limit."
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 3: Route by result (LO-9.1, LO-6.3, 4 points)
#
# Ask the router for a known queue. Raise ValueError for an unknown route. Pass the original
# ticket to the selected worker and return its completed text. Explain what happens when a valid
# route is semantically wrong.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa4-3", "schema_version": 3, "task": false}
def routed(router, workers, ticket):
    ### BEGIN SOLUTION
    route = ask(router, ticket, "Return exactly repair or billing.")
    if route not in workers:
        raise ValueError("Unknown route.")
    return ask(workers[route], ticket, f"Handle the {route} queue.")
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa4-3-tests", "schema_version": 3, "task": false, "points": 4}
assert routed(ScriptedModel(["repair"]), {"repair": ScriptedModel(["Ready"])}, "Flat") == "Ready", \
    "Return the selected worker's text."
### BEGIN HIDDEN TESTS
router, worker = ScriptedModel(["billing"]), ScriptedModel(["Sent"])
assert routed(router, {"repair": ScriptedModel([]), "billing": worker}, "Need a receipt") == "Sent"
assert "Need a receipt" in str(router.requests[0]["messages"]), "Send the ticket to the router."
assert "Need a receipt" in str(worker.requests[0]["messages"]), \
    "Send the original ticket, not the route, to the worker."
worker = ScriptedModel([])
try:
    routed(ScriptedModel(["unlisted"]), {"repair": worker}, "Flat")
except ValueError:
    assert worker.calls == 0
else:
    raise AssertionError("Reject unknown routes before executing a worker.")
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 4: Apply both limits (LO-9.2, LO-9.3, 5 points)
#
# Implement the bounded agent from Lab 9. Reserve output tokens before each step and return
# a status, text or None, and a trace with turn, used, spent, stop, and tools. Charge actual
# output_tokens, and raise ValueError for usage outside the reservation or an empty tool turn.
# Stop with cost_limit before a call whose reservation would take spending past the budget,
# and with turn_limit after max_turns calls.

# %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "pa4-4", "schema_version": 3, "task": false}
def agent(model, task, max_turns, budget, reserve):
    ### BEGIN SOLUTION
    history = [{"role": "user", "content": task}]
    log = []
    spent = 0
    for turn in range(1, max_turns + 1):
        if spent + reserve > budget:
            return "cost_limit", None, log
        response = model({"messages": history, "tools": TOOLS, "max_tokens": reserve})
        used = response["usage"]["output_tokens"]
        if not 0 <= used <= reserve:
            raise ValueError("Scripted usage must fit the reserve.")
        spent += used
        reason = response["stop_reason"]
        blocks = response["content"]
        calls = [b for b in blocks if b["type"] == "tool_use"]
        log.append({"turn": turn, "used": used, "spent": spent,
                    "stop": reason, "tools": [b["name"] for b in calls]})
        if reason != "tool_use":
            return reason, text_of(response) if reason == "end_turn" else None, log
        if not calls:
            raise ValueError("A tool stop requires a proposal.")
        history.extend([{"role": "assistant", "content": blocks},
                        {"role": "user", "content": [run_tool(b) for b in calls]}])
    return "turn_limit", None, log
    ### END SOLUTION

# %% nbgrader={"grade": true, "solution": false, "locked": true, "grade_id": "pa4-4-tests", "schema_version": 3, "task": false, "points": 5}
m = ScriptedModel([tool_turn(("p", "find_service", {"service": "flat"}), credits=2)])
status, text, log = agent(m, "Price", 3, 3, 2)
assert (status, text) == ("cost_limit", None), \
    "With 2 of 3 credits spent, a second reservation of 2 would pass the budget."
assert log[0]["spent"] == 2, "Record the running total in spent."
### BEGIN HIDDEN TESTS
assert log == [{"turn": 1, "used": 2, "spent": 2, "stop": "tool_use", "tools": ["find_service"]}], \
    f"Each trace entry has turn, used, spent, stop, and tools; got {log}."
assert agent(ScriptedModel([]), "Flat", 0, 9, 3) == ("turn_limit", None, []), \
    "With max_turns 0, make no call."
m = ScriptedModel([tool_turn(("p", "find_service", {"service": "flat"}), credits=2)])
assert agent(m, "Flat", 1, 3, 2)[0] == "turn_limit", "Stop with turn_limit after max_turns calls."
m = ScriptedModel([tool_turn(("p", "find_service", {"service": "flat"}), credits=1)] * 3)
status, text, log = agent(m, "Flat", 5, 4, 2)
assert [row["used"] for row in log] == [1, 1, 1] and log[-1]["spent"] == 3, \
    "Charge the output tokens each call used, not the reservation."
assert status == "cost_limit" and m.calls == 3, \
    "A reservation that reaches the budget exactly is allowed; one that passes it is not."
m = ScriptedModel([make_response("Ready", output_tokens=1)])
assert agent(m, "Flat", 2, 9, 3)[:2] == ("end_turn", "Ready"), "Return end_turn and the text."
for script in ([tool_turn(("p", "find_service", {"service": "flat"}), credits=4)],
               [make_response([], stop_reason="tool_use", output_tokens=1)]):
    try:
        agent(ScriptedModel(script), "Flat", 2, 9, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("Raise ValueError for usage over the reserve or an empty tool turn.")
### END HIDDEN TESTS
print("passed")

# %% [markdown]
# ## Problem 5: Choose a design (LO-9.3, 3 points)
#
# This assignment built three designs: a single lookup (one model call that proposes one tool),
# the router of Problem 3, and the bounded agent of Problem 4. For each design, name one shop
# request it suits. Justify each choice by the request's complexity, the value of answering it
# well, how reliably a model handles it, and the cost of an error, and say what the extra calls of
# the router or the agent buy. (3 points, scored by you: 1 point for each design whose request
# fits it and whose justification names at least two of the four factors.)

# %% [markdown] nbgrader={"grade": true, "grade_id": "pa4-5", "locked": false, "points": 3, "schema_version": 3, "solution": true, "task": false}
# **Single lookup:** "How much is a flat repair?" One `find_service` call answers it. The task is
# simple, a model picks the right tool reliably, and a wrong price costs little because the
# customer sees it before paying, so a router or an agent would add calls and cost for nothing.
#
# **Router:** "I need the receipt for Tuesday's repair." The ticket goes to exactly one known queue,
# and a specialized worker handles each queue better than one general prompt. Routing adds one
# call, worth it because a misrouted billing ticket wastes a clerk's time; the host rejects an
# unknown route before any worker runs.
#
# **Bounded agent:** "Can I get my brakes done Friday, and what will it cost?" The answer needs a
# price, a bench-time estimate, and Friday's hours, in an order the model decides from what each
# tool returns. The task is complex enough to need several dependent steps, and an error is cheap
# because the tools only read. The turn and cost limits cap what the extra calls can spend.

# %% [markdown]
# ## Tools you used
#
# Say which tools you used and how, or write “none.”
