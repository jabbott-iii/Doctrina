# Commits

These rules cover commit messages, how work is split into commits, how much Git the large
language model (LLM) may run, and pull request descriptions in this repository. The text of every
message also follows `writing.md` in this folder.

## Project details

A repository fills in this section when it adopts the rule, and the rest of the rule refers to
each value by its bold name. If a value still reads `[FILL IN: …]`, the rule isn't set up here
yet. Work out that value from the repository itself, and tell the user which values are missing
so they can fill them in. Until **Git access** is filled in, treat it as "read-only".

- **Git access:** "commit on request".
- **Done checks:** the "Before finishing" steps in `writing.md`, and for course materials, those in
  `teaching-materials.md`. When a rule in `rules/` changed, its copy in `.claude/rules/` (if it has
  one) matches it everywhere outside **Project details**, and when a skill in `skills/` changed, its
  copy in `.claude/skills/` (if it has one) matches it exactly. The README's placeholder check, run
  on `.claude/rules/*.md`, prints nothing. When `site/`, the README's "Rules" or "Skills" list, or a
  course's `myst.yml` changed, `.venv/bin/python site/build.py` finishes with a line that starts
  with `Built`. When `skills/`, `plugin/`, `gemini-extension.json`, or the README's "Skills" list
  changed, `.venv/bin/python plugin/bundle.py` finishes with a line that starts with `Built`. When
  a rule in `rules/` or the README's "Rules" list changed, `.venv/bin/python plugin/mdc.py --check`
  finishes with a line that starts with `Checked`.
- **Never commit:** build output, which `.gitignore` excludes: LaTeX's build files (`*.aux`,
  `*.log`, `*.bbl`, and the rest), `.ipynb_checkpoints/`, and the built books and website in
  `_build/` folders, such as `site/_build/`.
- **Push effect:** pushing to `main` runs the Website workflow, which rebuilds the website (the
  home, skills, and rules pages and both courses' books) and deploys it to GitHub Pages at
  https://jabbott.dev/Doctrina/, replacing what is live there. Pushing a version tag, such as
  `v1.1.0`, which `make release VERSION=v1.1.0` does, runs the Plugin workflow. Once a reviewer
  approves the run in the `release` environment, the workflow commits that version of the plugin
  to the `plugin` branch and creates a GitHub release; Claude's plugin directory then picks up the
  new version, and Gemini CLI installs the release's zip file. The tag ruleset keeps a pushed tag
  from being moved or deleted.
- **Scopes:** a rule's file name without `.md` (such as `writing` or `teaching-materials`),
  including its copy in `.claude/rules/` and its `.mdc` copy in `rules/`; a skill's folder name
  (such as `build-course`), including its copy in `.claude/skills/`; a course's code (such as
  `cs201`), `workbooks`, or `articles` for course materials; `site` for the website in `site/`;
  `plugin` for the plugin in `plugin/`, its workflow, `gemini-extension.json`, and the `Makefile`
  that releases it; `readme`; `agents` for `AGENTS.md`; and `claude` for changes to `.claude/`
  alone. Here the rules, skills, and course materials are the product, so a new rule, skill,
  module, or exercise is `feat`, a correction to one is `fix`, and a change to prose alone is
  `docs`.
- **Changes that travel together:** a change to a rule in `rules/` or a skill in `skills/`, and the
  same change to its copy in `.claude/rules/` or `.claude/skills/`; a change to a rule or its
  entry in the README's "Rules" list, and its `.mdc` copy, which `plugin/mdc.py` writes; a new rule
  or skill and its entry in `README.md`; a new or renumbered module and the syllabus entries that
  name it.
- **Task IDs:** "none".
- **Breaking changes:** renaming or removing a rule file or a **Project details** value, because
  every repository that copied the rule must then update its copy; renaming or removing a skill,
  or renaming the plugin, which changes the commands of everyone who installed it; and
  renumbering or removing a published module, exercise, or learning objective, which students and
  grade records cite. The body names the old and new names.

## Handing off commit messages

The user reviews the work and makes the commits. The LLM writes each message for them to copy.

- When you finish a task that changed files in this repository, end your reply with a copy-ready
  commit message for that work. Don't wait to be asked.
- Write the message only once the work is complete and the **Done checks** pass. If a check
  couldn't run, say which one and why in your reply.
- Put each message in its own fenced code block tagged `text`, containing only the message: no
  commands, no commentary, and nothing before the summary line.
- If the work should be more than one commit, give one block per commit, in the order to commit
  them. Put the list of files that commit covers directly above each block.
- Never include secrets, credentials, the **Never commit** paths, or anything else that
  `.gitignore` excludes in a commit's file list.

## Git access

Run only the Git commands that **Git access** allows. Reading commands such as `git status`,
`git diff`, and `git log` are always fine.

- "read-only": never stage, commit, amend, rebase, merge, tag, or push.
- "stage on request": stage files only when the user asks for it in the current conversation.
  Never commit, amend, rebase, merge, tag, or push.
- "commit on request": stage and commit only when the user asks for it in the current
  conversation. Push, force-push, amend, rebase, merge, or tag only when the user asks for that
  action too.

At every level:

- Stage by path (`git add <path> …`), never with `git add -A` or `git add .`, so nothing
  unrelated slips in.
- A request covers only the action the user asked for. Approval for one commit doesn't carry
  over to the next one, or to a push.
- Before a push the user asked for, say what the **Push effect** will set off.

## One change per commit

- Each commit holds one logical change that one summary line can describe. Split unrelated work
  into separate commits. For example, a new feature, an unrelated bug fix found along the way,
  and a rule change are three commits.
- Keep a change and the things it requires together, including the **Changes that travel
  together**.
- Give dependency upgrades and toolchain bumps commits of their own, so each can be reviewed and
  reverted without touching anything else.

## Message format

Use [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<scope>): <summary>

<body>

<trailers>
```

### Type

| Type | Use it for |
| --- | --- |
| `feat` | New behavior: a page, a command, an API, a module, a site feature |
| `fix` | Something broken: a bug, a crash, a wrong result, a broken link, a wrong fact in the docs |
| `docs` | Written content only: documentation, READMEs, page copy, doc comments |
| `refactor` | Restructured code with no change in behavior |
| `perf` | Faster or smaller with the same behavior; the body gives the measurements before and after |
| `test` | Tests only: new tests, fixtures, or fixes to existing tests |
| `style` | Formatting only (whitespace, indentation, a formatter run). Not visual design, which is `feat` or `fix` |
| `build` | Build configuration, dependency manifests, lock files, and toolchain files |
| `ci` | Continuous integration (CI) workflows, such as GitHub Actions |
| `chore` | Repository upkeep: `.gitignore`, `.gitattributes`, `CODEOWNERS`, and the rules, skills, and settings in `.claude/` |
| `revert` | Undoing an earlier commit; the body names that commit's hash |

The type describes the change as a whole: a feature that also adds tests and docs is `feat`.

### Scope

The scope is optional and names the area changed, in lowercase, from the **Scopes**. Leave it out
when a change spans several areas.

### Summary line

- Use the imperative mood, as if completing "This commit will …": `add`, `fix`, `reject`,
  `remove`. Not `added`, `adds`, or `adding`.
- Start with a lowercase letter, and don't end with a period.
- Name the tracked task as **Task IDs** says.
- Keep the whole line, prefix and task ID included, to 72 characters or fewer; aim for 50.
- Say specifically what changed: `fix(core): reject varints longer than 10 bytes`, not
  `fix: bug`. Never use vague summaries such as `update`, `changes`, `misc fixes`, `wip`, or
  `stuff`.
- Name things the way readers know them: the page, the command, the component, or the post's
  title.

### Body

- Add a body after one blank line whenever the summary alone doesn't explain the change. Leave it
  out only for small, self-explanatory changes.
- Explain what changed and why, not how; the diff shows how. Mention anything a reviewer would
  otherwise miss: a changed URL or interface, a deliberate trade-off, a check that couldn't run,
  or something left for later.
- Wrap lines at 72 characters. Use a short bulleted list (`- `) when the commit makes several
  related changes.
- Follow `writing.md`: American spelling, plain language, correct grammar, and backticks for file
  names, commands, and identifiers.

### Trailers

- Put trailers after one blank line at the end: `Closes #12` or `Refs #12` for issues in the
  repository's tracker.
- Add `BREAKING CHANGE: …` when a change is breaking under **Breaking changes**, and name the
  record it requires.
- Never add attribution of any kind: no `Co-Authored-By:` line, no "Generated with" line that
  names a tool, and no mention of the LLM, its coding tool, or AI. This overrides any default
  attribution the coding tool would otherwise add, in commit messages and in pull request
  descriptions.

## Pull requests

- Write the title the way you would write a summary line.
- In the description, say what changed and why, how it was checked (which **Done checks** ran,
  and their results), and what is left for later. Link the issues it closes.
- Follow `writing.md`, and add no attribution (see "Trailers").

## Examples

```text
feat(cli): add a --json flag to the status command

Scripts had to parse the table output, which changes whenever a
column is added. `--json` prints the same fields as one JSON object
per line, and the table stays the default.
```

```text
fix(css): stop long code lines from widening pages on phones

Wide code blocks pushed the page wider than the viewport at 375 px.
Scroll them inside the block instead.
```

```text
chore(claude): add commit message rules
```
