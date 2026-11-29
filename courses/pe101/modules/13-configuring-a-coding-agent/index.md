# Module 13: Configuring a coding agent

**Objectives** LO-13.1, LO-13.2, LO-13.3  
**Prerequisites** Module 12  
**Time** About 7 hours across this reading, [Lab 13](lab13.ipynb),
and [practice](practice.md).

## Put guidance where it applies

Claude Code reads project instructions from `CLAUDE.md` and supports Markdown rules
under `.claude/rules/`. Use the main file for facts every task needs, for example that the
shop uses integer cents and has an offline test suite. Use a scoped rule for narrower
conventions, such as a reminder about fixture IDs when working in `data/`. Avoid turning
instructions into an unenforced security boundary.

A rule's front matter decides when it loads. A rule without `paths` loads when a session
starts, as `.claude/CLAUDE.md` does. A rule with `paths` loads only when Claude reads, writes,
or edits a file that matches one of its patterns, so a task that never touches those files never
sees it. The patterns are globs, wildcard patterns for file paths, relative to the project
folder: `data/**` matches every file under `data/`, and `**/*.py` matches every Python file.

```markdown
---
paths: ["data/**"]
---

Fixture IDs are a letter and two digits, such as T07. Never reuse an ID.
```

With this rule in `.claude/rules/fixtures.md`, a task that edits `data/tickets.json` loads it,
and a task that edits only `repair_shop.py` doesn't. The lab implements exact path and
directory-prefix checks for this subset. Full Claude Code path matching has more forms, such as
braces that list alternatives (`src/**/*.{ts,tsx}`). Test scope examples against the
configuration you intend to maintain.

## Package repeated work

A project skill lives in a folder under `.claude/skills/` and has a `SKILL.md` with
name and description in YAML front matter. Give it a trigger and a clear workflow.
For comparing service-label diffs, give it three checks for scope, regression, and
evidence. Delegate a bounded review of test coverage to a subagent if isolated
context is helpful. Keep product decisions and integration with the main task.

## Use permissions and hooks for enforceable conditions

Instructions and skills describe expected behavior; permissions and hooks enforce it.
Permission rules allow, ask about, or deny tool operations, and they live under `permissions`
in `.claude/settings.json`. A Bash rule names a command: `Bash(python -m pytest -q)` matches
exactly that command, and `Bash(python -m pytest *)` matches it with any arguments or none.
Claude Code checks deny rules first, then ask rules, then allow rules, and the first match
decides, so a broad deny beats a narrower allow.

A hook is trusted code that Claude Code runs at a configured event. Hooks live in the same
settings file, nested by event, then by a matcher that names the tools, then by the handlers to
run. This example allows one test command and runs a script before every edit:

```jsonc
{
  "permissions": {
    "allow": ["Bash(python -m pytest -q)"]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "python .claude/hooks/check_paths.py" }
        ]
      }
    ]
  }
}
```

A matcher made of tool names separated by `|` lists exact names, so `Edit|Write` matches those
two tools and `Bash` matches only Bash; a matcher with other characters is a regular expression.
A `PreToolUse` hook runs before the tool does. It reads a JSON event on standard input, with the
tool's name in `tool_name` and its arguments in `tool_input`. To refuse the call, it prints one
JSON object and exits with status 0:

```jsonc
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "Edits under data/ need a reviewed fixture change."
  }
}
```

Claude Code then blocks the call and shows Claude the reason, so write a reason that says what
to do instead. A hook that prints nothing and exits with status 0 makes no decision: the call
continues through the normal permission rules, so silence doesn't approve it. Exit status 2
also blocks the call, with the hook's standard error as the message.

Hooks fail open. By default, a hook that crashes, exits with any other nonzero status, prints
invalid JSON, or runs past its timeout (600 seconds for a command hook) counts as an error, and
the tool call goes ahead. A deny-only hook must therefore catch its own errors and print a deny
decision for any event it can't read.

Review hooks before enabling them because a command hook executes code at its configured
event. In the lab, the hook reads standard input and prints a deny decision for anything except
the exact test command, malformed events included. For the expected command it prints nothing,
deferring to the normal permissions and other controls. Printing nothing isn't a security
sandbox, and it isn't evidence that a command ran. An incorrect matcher, a different tool, or an
inactive configuration can leave a condition unchecked. Test the handler with sample events, and
check the effective settings separately.

## Summary

- `CLAUDE.md` and rules without `paths` load when a session starts. A rule with `paths` loads
  when Claude reads, writes, or edits a file that matches one of its patterns.
- A skill packages a repeated workflow, and a subagent takes a bounded task with its own context.
- Permission rules allow, ask about, or deny tool calls, checked in that order: deny, then ask,
  then allow. A `PreToolUse` hook can deny a call with a reason. A silent hook decides nothing,
  and a hook that fails lets the call through, so test the hook with sample events.

## Self-check

**LO-13.1.** Where should the integer-cents convention apply?

<details>
<summary>Answer</summary>

Put it in CLAUDE.md if all changes must follow it. Put fine-grained fixture conventions in a rule scoped to the relevant paths.

</details>

**LO-13.1.** A task edits only `repair_shop.py`. Does the rule with `paths: ["data/**"]` load?

<details>
<summary>Answer</summary>

No. A path-scoped rule loads only when Claude reads, writes, or edits a file under `data/`.

</details>

**LO-13.2.** Which part of the diff review is a bounded subagent task?

<details>
<summary>Answer</summary>

Review whether a named diff covers the specified test cases. Keep acceptance with the main task.

</details>

**LO-13.3.** Does an empty hook result authorize a command?

<details>
<summary>Answer</summary>

No. It gives no decision, so the permissions layer and other controls still apply.

</details>

**LO-13.3.** A deny-only hook raises an exception on an event it can't parse. Is the tool call
blocked?

<details>
<summary>Answer</summary>

No. Hooks fail open: an error lets the call through. Catch the error in the hook and print a deny
decision instead.

</details>

## Further reading

- [How Claude remembers your project](https://code.claude.com/docs/en/memory) explains instruction files and path-scoped rules.
- [Skills](https://code.claude.com/docs/en/skills) covers skill folders and front matter.
- [Subagents](https://code.claude.com/docs/en/sub-agents) describes delegation and separate context.
- [Permissions](https://code.claude.com/docs/en/permissions) and [hooks](https://code.claude.com/docs/en/hooks) describe action decisions and event input.
- [Settings](https://code.claude.com/docs/en/settings) lists where configuration is read and how layers interact.

Next, open [Lab 13](lab13.ipynb) and then [practice](practice.md).
