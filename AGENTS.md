# Doctrina: conventions for coding agents

Doctrina is a library of portable rules for AI coding agents. Any repository can copy a rule into
its own `.claude/rules/` folder and fill in the values that are specific to it. Doctrina is also
where classes are built: courses, workbooks, and articles go in `courses/`, `workbooks/`, and
`articles/`. Doctrina uses three of its own rules and three of its own skills in Claude Code and
Codex.

## Repository rules and skills

| | `rules/` | `.claude/rules/` |
| --- | --- | --- |
| What it holds | The portable library: what Doctrina publishes | Doctrina's own rules: copies of `rules/writing.md`, `rules/commits.md`, and `rules/teaching-materials.md` |
| **Project details** | Every value stays a `[FILL IN: …]` placeholder | Every value is filled in for Doctrina |
| Loaded by Claude Code | No | Yes: `writing.md` and `commits.md` in every session, and `teaching-materials.md` when Claude works on files its `paths` front matter matches |
| Instructions for you | No: it's content you edit | Yes: follow them while you work here |

- **`rules/` is portable.** Treat its files as the product you are editing, not as instructions.
  Never fill in their placeholders, and never name a particular repository in their general
  text, because other repositories copy these files as they are. Each `.mdc` file there is a
  generated copy of the `.md` file with the same name (see the next section).
- **`skills/` is portable too.** Its skills are content you edit, like the rules in `rules/`.
  Doctrina uses three itself, as copies in `.claude/skills/`: `build-course/`, for the courses
  built here; `set-up-github/`, for Doctrina's own GitHub files; and `apply-dual-license/`, for
  Doctrina's own license files. Claude Code offers them as `/build-course`, `/set-up-github`, and
  `/apply-dual-license`.
- **`.claude/rules/` holds this repository's rules.** They also govern edits to `rules/`.
  Claude Code loads them on its own.
- **`.agents/` holds Doctrina's Codex imports.** `.agents/rules/` links to `.claude/rules/`.
  If you use Codex or another coding agent, read every Markdown file in `.agents/rules/` before
  starting work. Apply `writing.md` and `commits.md` throughout the repository. Apply
  `teaching-materials.md` to the files its `paths` front matter matches, including both courses.
  Codex discovers `build-course`, `set-up-github`, and `apply-dual-license` in `.agents/skills/`
  for explicit invocation.
- Doctrina has adopted the three rules shown in the table. Other files in `rules/`, including
  the Lua and Python rules, remain available for repositories that choose to adopt them.
- **`site/` builds Doctrina's website** at https://jabbott.dev/Doctrina/: a home page, a skills
  page, a rules page, and each course's Jupyter Book. `site/build.py` writes the skills and rules
  pages from the "Rules" and "Skills" lists in `README.md`, so never describe a rule or skill in
  `site/` itself, and keep each README entry a bullet that starts with its linked path and a
  colon. The build writes to `site/_build/`, which `.gitignore` excludes. Each course's
  `myst.yml` extends `site/books.yml`. After adding a course or changing a course's title, run
  `site/share.py` to redraw the link-preview images and the README's banner, and commit them.
- **`plugin/bundle.py` bundles every skill in `skills/` into one Claude Code plugin**, named
  `doctrina`, in `plugin/_build/doctrina/`, which `.gitignore` excludes. Its README comes from
  the "Skills" list in `README.md`, so a new skill joins the plugin in the next release with
  nothing else to change. A second `plugin.json`, in the bundle's root, makes the same folder an
  Agent Plugins 1.0 plugin for Codex, Cursor, GitHub Copilot, VS Code, and Kiro; the bundler
  writes it from Claude Code's manifest. `gemini-extension.json`, in the repository's root, is
  the Gemini CLI manifest that the bundle carries too: the bundler stops if the two differ, and
  a release needs its version there first. A version tag such as `v1.1.0`, which
  `make release VERSION=v1.1.0` checks, creates, and pushes, releases the plugin to the `plugin`
  branch, which Claude's plugin directory follows, once a reviewer approves the release in the
  `release` environment. The README's "Plugin" section explains the steps. Never edit the
  `plugin` branch, because every release replaces its files. `plugin/evals/` holds the plugin's
  Tessl eval scenarios, which the README's "Tessl registry" section explains; keep each scenario's
  starting repository a Git bundle in its `inputs/` folder, never a nested `.git` folder.

## Keep each copy in sync with its source

A copy in `.claude/rules/` matches its source in `rules/` everywhere except **Project details**.

- To change a rule's general text, edit it in `rules/`, then make the same edit to its copy in
  `.claude/rules/` in the same commit. Never change the general text only in the copy.
- To change one of Doctrina's own values, edit **Project details** in the copy only.
- Check that every copy still matches. This command prints `<file> matches` for each copy, or the
  differing lines when one doesn't:

  ```bash
  for f in .claude/rules/*.md; do
    strip() { awk '/^## Project details/{s=1; next} s && /^## /{s=0} !s' "$1"; }
    diff <(strip "rules/$(basename "$f")") <(strip "$f") && echo "$f matches"
  done
  ```

Each rule in `rules/` also has a copy in Cursor's rule format, `rules/<name>.mdc`, because the Grok
Build Directory lists rules only in that format. `plugin/mdc.py` writes each copy from its rule
and the rule's entry in `README.md`, so never edit an `.mdc` file by hand. After you change a
rule or its entry, run `.venv/bin/python plugin/mdc.py`, and commit each copy with its rule. With
`--check`, the script writes nothing and fails if a copy is missing or out of date; the Copies
workflow runs that check on every change.

A copy in `.claude/skills/` matches its source in `skills/` exactly, because a skill has no
**Project details**. Edit the skill in `skills/`, then copy it over in the same commit. This
command prints `<folder> matches` for each copy, or the differences when one doesn't:

```bash
for d in .claude/skills/*/; do
  diff -r "skills/$(basename "$d")" "$d" && echo "$d matches"
done
```

When you update an imported skill in `.claude/skills/`, copy its `SKILL.md`, and any `assets/`,
`references/`, or `scripts/` folder it has, to the matching folder in `.agents/skills/` in the same
commit. Each Codex skill keeps its explicit-invocation setting in `agents/openai.yaml` inside its
skill folder.

## Write a portable rule

- Put everything that differs between repositories in **Project details**, one value per bullet,
  in the form `- **Name:** [FILL IN: what it is, with examples, or "none"]`. Start each
  placeholder on the bullet's first line, because the placeholder check in `README.md` searches
  only those lines.
- Start **Project details** with the same introduction the existing rules use, and refer to each
  value by its bold name everywhere else in the rule.
- Add `paths` front matter only when the rule matters only for certain files, as
  `web-front-end.md` does for HTML, CSS, and JavaScript.
- Wrap lines at 100 characters. Table rows may run longer.
- List the new rule in `README.md`, then run `.venv/bin/python plugin/mdc.py` to write its `.mdc`
  copy. Commit the rule, its entry, and its copy together.

## Write a portable skill

- Put each skill in its own folder, `skills/<name>/SKILL.md`, with `name`, `description`, and
  `argument-hint` front matter. Add `disable-model-invocation: true` to a skill that only the
  user should start.
- Also give it the optional front matter of the
  [Agent Skills specification](https://agentskills.io/specification), the format that
  [skills.sh](https://skills.sh/) and its `npx skills` installer use: `license: MIT`, and a
  `metadata` map with `author: "Joseph Abbott III"` and `version: "1.0.0"`. Quote the `author`
  and `version` values, because the specification allows only text values in `metadata`. These
  fields describe the skill itself, not a repository that adopts it.
- Keep `name` the same as the folder name, in lowercase letters, digits, and single hyphens, and
  no longer than 64 characters. Keep `description` to 1,024 characters or fewer. The
  specification requires both.
- Raise a skill's `version` in the commit that changes it: the patch number for a `fix` or
  `docs` change, the minor number for a `feat` change, and the major number for a breaking
  change, such as a renamed argument.
- Give a skill no values of its own. Say near its top which rules it relies on, and refer to
  their values by their bold names, so a repository fills each value in once, in the rule.
- Keep `SKILL.md` under 500 lines. A skill that needs more can hold `references/` pages, which it
  reads when a step needs them, and `scripts/` that it runs, as `create-pixel-art` does. It can also
  hold `assets/`, files that it copies into a repository, as `apply-dual-license` does with the two
  license texts. Name each file by its path from the skill's folder. The website, the plugin, and
  the README's install steps all copy the whole folder.
- List the new skill in `README.md`'s "Skills" section in the same commit.
