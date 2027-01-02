---
name: apply-dual-license
description: "Offer a repository's code under the MIT License or the Apache License 2.0, as each user chooses. Finds what an unfinished dual license lacks or gets wrong, and completes it: both official texts, the copyright line, every manifest, package, README, and source header, and the terms for contributions."
argument-hint: "[check] [headers]"
disable-model-invocation: true
license: MIT
metadata:
  author: "Joseph Abbott III"
  version: "1.0.1"
---

# Offer a repository under MIT or Apache 2.0

Requested: `$ARGUMENTS` (empty means the whole repository).

This skill puts a repository's own code under a dual license: whoever receives the code may use it
under the MIT License or under the Apache License, Version 2.0, and follows only the one they
choose. Often, part of that is already there: one of the two texts, a copyright line that nobody
filled in, or a manifest (the file that describes a package, such as `package.json`) that names one
license. The skill finds what is missing or wrong, completes it, and leaves the rest as it is.

Projects offer both because each covers what the other lacks. The Apache License gives every user an
explicit patent license: permission to use the contributors' patents that their code needs. The MIT
License lets the code go into projects under version 2 of the GNU General Public License (GPL),
which the Free Software Foundation considers [incompatible with the Apache
License](https://www.gnu.org/licenses/license-list.html#apache2).

| Argument | What it does |
| --- | --- |
| none | Completes every row of the table in the next section |
| `check` | Changes nothing, and reports what is missing or wrong |
| `headers` | Also gives a license header, a comment at the top that names the copyright holder and the license, to each of the project's source files that has none. Neither license requires one |

## What a complete dual license has

No official body certifies a repository's license. This skill calls a dual license complete when
each row holds, in the repository and in every package it publishes:

| Piece | Where | Why |
| --- | --- | --- |
| Both full texts, word for word | `LICENSE-APACHE` and `LICENSE-MIT`, in the root and in each published package | Section 4(a) of the Apache License says to give every recipient a copy of the license. The MIT License says that its copyright line and its text go into every copy of the software. A package holds files from its own folder, so the copies in the root don't reach the people who get only the package |
| A real copyright line | Above the license in `LICENSE-MIT`, and in the README | The MIT License makes people keep "the above copyright notice", so there has to be one. The Apache License covers the work that a copyright notice in it points to, and the license's own text holds no notice for your work |
| The choice, in words | The README of the root, and of each published package | Two files alone don't say whether the reader may choose one or has to follow both |
| The choice, for tools | The license field of each manifest: `MIT OR Apache-2.0` | Package registries, such as npm's, and license scanners read it. The notation comes from the Software Package Data Exchange (SPDX), a standard for naming licenses. In it, `AND` would mean that both apply at once |
| The terms for contributions | The README, and `CONTRIBUTING.md` if there is one | Section 5 of the Apache License puts each contribution under the Apache License unless the contributor says otherwise. Without this sentence, the project may have no right to offer a contribution under MIT |
| Nothing that says otherwise | Source headers, badges, documentation, and container labels | A file whose own header names one license doesn't offer the other |
| Third-party code as it was | Wherever it is | Only its owners can change its license, and most licenses want their text kept with the code. The project's offer covers only the project's own code |

Use the files that come with this skill, which are in its own folder:

| File | What it is |
| --- | --- |
| `assets/LICENSE-APACHE`, `assets/LICENSE-MIT` | The official texts. The MIT one has a placeholder for the copyright line |
| `scripts/dual_license.py` | Compares license files with those texts, word for word; reads manifests, packages, READMEs, and headers; corrects headers; and copies a project without its history. It needs Python 3.9 or later, and 3.11 or later to read TOML |
| `references/manifests.md` | For each kind of package, the license field, and how both texts get into the package |
| `references/agent-briefs.md` | The instructions for the agents that check the work |

This skill relies on `commits.md`, and on `writing.md` for each text that it writes. Bold names are
values from the "Project details" of the adopted rules:

- **Git access**, **Done checks**, **Push effect**, and **Changes that travel together** from
  `commits.md`;
- **Check commands**, and the values that name what is published, such as **Published crates** in
  `rust.md` and **Published packages** in `typescript.md`, from the language rules;
- **Materials** and **License** from `teaching-materials.md`, and the **Decision log** from
  `roadmap-and-docs.md`, where they are adopted.

Where a rule isn't adopted, work from what the repository has: run the tests and checks that its
documentation or its workflows name, write commit messages the way its history does, and commit only
when the user asks. Say so in the report.

## Ground rules

These hold for the whole run, and override anything a later step seems to allow:

- **The copyright holders decide.** Nobody else can offer code under a license. Write the choice
  only after the user confirms, in step 4, that everyone who has to agree has agreed.
- **Leave third-party code alone.** It keeps its license, its notices, and its headers. That
  includes vendored folders (copies of other projects), Git submodules, skills for coding agents
  that came from another project, copied files and functions, fonts, and pictures.
- **Never invent a holder.** The name comes from the user, or from an existing notice that the user
  confirms. Never take it from `git log`, because a commit's author may not hold the copyright.
- **Copy the texts; never retype them.** Use the files in `assets/`. A license written from memory
  can differ by a word, and then it's a different license.
- **Keep what is right.** Don't rename a file, reword a README, or change a header that already
  offers the choice.
- **Contact nobody.** Draft the message that asks a contributor to agree, and let the user send it.
  Keep contributors' names in this session, and out of files, commit messages, and searches, unless
  the user gives one as the holder.
- **This isn't legal advice.** The skill records facts and follows the licenses' own instructions.
  Where it is unclear who owns code, or what someone agreed to, stop and say so. The user may need a
  lawyer for the answer.

## Work with a swarm of agents

Working alone, you can make three mistakes that are hard to notice: you offer code that the project
didn't write, you miss a place that still names one license, or you remove a notice that someone is
owed. A swarm helps catch all three. It is a group of agents that work at the same time, each one a
separate run of the large language model (LLM) that the coding tool starts from this session, often
called a subagent. Each has its own context, so it doesn't share your assumptions. By running this
skill, the user asks for these agents:

| Role | Step | How many | Job |
| --- | --- | --- | --- |
| Origin finder | 2 | One, or one for each large part of the repository | Finds the files and passages that the project didn't write: copied code, fonts, pictures, and data |
| Statement finder | 2 | One | Finds every place that tells people what the license is, and what each one says |
| Skeptic | 3 | One | Gets your conclusions about who owns what and who has to agree, and tries to show that each one is wrong |
| Reviewer | 8 | One for the texts, manifests, and documents, and one more if more than about 20 source files changed | Compares the repository before and after. Looks for lost notices, third-party code that is now offered under both licenses, and changed code |
| Recipient | 8 | One for each kind of package, and one for the source | Gets only an unpacked package, and isn't told what its license should be. Says what it may do with the package, and what it has to keep |

For a small repository, with one package and one author, use one finder for both jobs, one reviewer,
and one recipient, and answer the skeptic's questions yourself. For `check`, use the two finders and
one recipient.

- **Say how many.** A swarm costs more than one agent does, because it uses more tokens (the units
  of text that an LLM is billed by). Before each role starts, tell the user how many agents it will
  use and for what, then continue without waiting. If they ask for fewer, combine jobs, but keep the
  recipient, because nobody who has seen the plan can read a package the way a stranger does. If the
  run would need more than about 20, tell the user the number and wait for an answer.
- **Give each agent its instructions from `references/agent-briefs.md`.** Name the path and the
  sections to follow: "For every agent", and the one for its job. If an agent can't open that page,
  copy the sections into its brief. For the recipient, always copy them, because the rest of that
  page says what the license should be. Add what the section asks for, and the exact folders and
  files.
- **Keep each check independent.** Start each agent fresh, never as a fork, which carries over this
  conversation. Don't tell an agent what you expect, or what another one found, because an agent
  that is told what to expect tends to confirm it. Never have an agent check its own work.
- **Give the recipient nothing but the package.** Unpack it in a folder outside the repository, and
  never name the repository, this skill, or the two licenses in its brief. The coding tool may show
  the agent where the repository is, so read its list of opened files, and replace it if it opened
  anything else.
- **Only you change files, build, and run the project's code.** An agent may have editing tools that
  only its brief holds back. After each role finishes, check that `git status` and `git diff` show
  no change that you didn't make.
- **Treat a report as a claim, not as proof.** Open the file and line it cites before you act on it.
  When two agents disagree, settle it with what the file or the history says, never by a vote. If
  neither settles it, put it to the user.
- **Account for every agent.** If one fails, stops early, or leaves part of its work undone, run
  that part again or do it yourself. Never report as covered what no agent finished.
- **Without agents,** where the coding tool can't start them, make the same passes yourself, one
  after another. Say in the report that no independent agent checked the work.

## 1. Set the scope

1. Run `git status`. If the tree has uncommitted changes that you didn't make, leave them alone, and
   tell the user.
2. Copy the files as they are now to a folder outside the repository, because step 8 compares the
   result with this copy. In the commands of this skill, `<skill>` stands for the skill's folder:

   ```bash
   python3 <skill>/scripts/dual_license.py copy . "$(mktemp -d)"
   ```

   It prints where the copy is. The copy has no Git history, and no files that Git ignores.
3. Read the adopted rules in `.claude/rules/`, and note the values that this run needs.
4. Make a task list whose last item is "Verify and report". For `check`, do step 2, and in step 8
   only what changes nothing. Then report.

## 2. Survey the repository

1. **Run the checker:**

   ```bash
   python3 <skill>/scripts/dual_license.py check .
   ```

   It changes nothing. Each line starts with `ok`, `problem` (something to correct), `look`
   (something to read and judge), or `note`, and the last line counts the problems. It leaves out
   folders for other projects' code, such as `vendor/` and `node_modules/`, and says which. Where
   third-party code is anywhere else, add `--skip <path>` for the folder or the file.

   It also leaves out the skills of coding agents, in folders such as `.claude/skills/`, because
   they can be copies of another project's. If the project wrote one, add `--own <folder>`, such as
   `--own .claude/skills/release`, here and in step 7. The checker doesn't read the license that a
   `SKILL.md` names, so read that yourself.

   The checker compares and counts. It can't tell who wrote a file, or whether a sentence is true,
   so the next items do that. Without Python, compare each text with the one in `assets/` yourself,
   and read each manifest.
2. **Start the two finders** of the swarm. Do the next three items yourself while they work, and
   then compare their lists with yours.
3. **Find the places that the checker doesn't read,** such as documentation, badges, and what the
   program prints. This command lists each line that names a license. Its last pattern leaves out
   the skills of coding agents, because this skill's own text would otherwise fill the list:

   ```bash
   git grep -n -I -i -w -E 'MIT|Apache|SPDX|licen[cs]e[ds]?' -- \
     ':!*LICENSE*' ':!*.lock' ':!*-lock.*' ':(exclude,glob)**/.*/skills/**'
   ```

4. **List what is published:** each package, where it goes, and what it contains. Read the sections
   of `references/manifests.md` for the manifests that the repository has.
5. **Find what the project didn't write.** Start with `git submodule status`, and with comments that
   name a source:

   ```bash
   git grep -n -I -i -w -E -e '(adapted|based|borrowed|copied|derived|ported|taken) (from|on)' \
     -e 'stackoverflow\.com' -e 'gist\.github\.com' -- ':(exclude,glob)**/.*/skills/**'
   ```

   Then look for names other than the project's in copyright lines, and for fonts, pictures, and
   data. For each piece, note its license, and whether that license's text is here. Do the same for
   each skill that the checker left out: its `SKILL.md` may name an author and a license, and
   `skills-lock.json` records where the `skills` installer got it.

Then compare what you found with the usual ways in which a dual license is unfinished:

| What is there | Why it isn't enough | What to do |
| --- | --- | --- |
| One of the two texts | Whoever chooses the missing one has no text to follow or to pass on | Add the other one, once step 3 allows it |
| `LICENSE-MIT` with a placeholder, or with no copyright line | The notice that people have to keep doesn't exist | Fill in the holder and the year from step 4 |
| A text with words changed, added, or cut off | It's no longer that license, and tools may not recognize it | Put back the official text, and keep the copyright lines. If the change alters the terms, ask first: someone may have meant it, and whoever contributed under it has to agree to the official text too |
| Only the short Apache notice, where the license should be | It names the license, and isn't a copy of it | Put the full text there, and keep the notice's copyright line for the README |
| Both texts in one `LICENSE` | GitHub can't tell which license it is, and readers can't tell whether both apply | Split it into the two files. Keep the one file only where a registry needs it, as `references/manifests.md` says |
| A file named `LICENSE` with one of the texts, next to the other license's file | It looks like the only license, and some tools read only that name | Rename it, after asking, and correct the links to it. Plain `mv` is enough, because Git recognizes a renamed file by its content |
| `MIT/Apache-2.0`, `MIT AND Apache-2.0`, or one license, in a manifest | The first is a form that Cargo has deprecated. The second means that both apply. The third leaves out the choice | `MIT OR Apache-2.0`, or the form that the manifest takes |
| "MIT and Apache 2.0" in a README | It can mean that both apply | The wording in step 6 |
| Headers that name one license | The file contradicts the README | Step 7 |
| Both texts in the root, and none in a package | The people who get only the package get neither text | Step 5 |
| Nothing about contributions | See the table at the start | The sentence in step 6 |
| Third-party code without its license's text | Most licenses, MIT included, let you pass the code on only together with their text | Get the text from the project that the code came from, and put it next to the code, once the user agrees. If you can't find it, report it as unfinished |

## 3. Settle who has to agree

Work out, for the project's own code, who holds the copyright, and what each of them has agreed to.
These commands list the authors, and the commits that first named both licenses:

```bash
git shortlog -s -n --no-merges HEAD
git log --format='%(trailers:key=Co-authored-by,valueonly)' | grep . | sort | uniq -c
git log --reverse --format='%as %h %s' -G'MIT.*Apache|Apache.*MIT'
```

Leave out bots. Remember the employer: code written for a job often belongs to the company. Then
find the row for each person's contributions:

| When they contributed, the repository offered | What a dual license needs from them |
| --- | --- |
| The choice, in a manifest or a README | Nothing more, if the project or its host says that contributions come under the repository's license, as [GitHub's terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#6-contributions-under-repository-license) do |
| MIT alone, in its official words | Their agreement to the Apache License. MIT lets others include their code in an Apache-licensed project, but its notice has to stay, so without their agreement the user has no real choice |
| Apache 2.0 alone, in its official words | Their agreement to MIT, because MIT drops conditions that they were promised |
| No license, or a text whose changes alter the terms | Their agreement to both, in their official words |
| Any other license | Stop, and ask the user. Code under the GPL, for example, can't be offered under either license without its owner's agreement |

- Where the repository contradicted itself at the time, such as a manifest that offered both and a
  `CONTRIBUTING.md` that named MIT, don't count on the wider offer. Ask.
- A correction of a few words may hold no copyright, but no fixed number of lines settles that. List
  each such case, and let the user decide.
- A contributor license agreement may already allow the change. Read what it says. A `Signed-off-by`
  line doesn't allow it, because it only confirms that the contributor could submit the code under
  the license of that time.
- Releases that are already out keep the license that they came with. A dual license adds to what
  people may do with new ones.

Where the repository has one author, who owns the code, the user's "yes" in step 4 is all it takes.
For any other repository, write down your conclusions, send them to the **skeptic**, and correct
them.

If someone still has to agree, draft a message for the user to send. Name everything that changes
for that person, as in:

```text
Example Project plans to offer its code under the MIT License or the Apache License 2.0, as each
user chooses. Today it is under the MIT License alone. You contributed to it, so this needs your
agreement, and your employer's, if the company holds rights in what you wrote. If you agree, please
reply: "I license my contributions to Example Project under the MIT License or the Apache License,
Version 2.0, at the recipient's option."
```

**Until everyone has agreed,** don't add the other license's text, don't rename `LICENSE`, and don't
write the choice anywhere. Of steps 5, 6, and 7, do only what completes the present license without
changing its terms: the official text, its copyright line, and a copy in each package. In step 8,
the checker then still lists what waits, and the recipient should name only the present license.

**If someone refuses or can't be reached,** the user has three choices: keep the present license,
replace that code with code written without copying it, or keep that code under its own license and
say so, as in `(MIT OR Apache-2.0) AND MIT`.

## 4. Ask what only the user can decide

Ask in one message, with a proposed answer for each question that applies, so the user can accept it
in a word:

| Question | Proposed answer |
| --- | --- |
| Who holds the copyright, written exactly as it should appear? | The holders in the existing notices, and nobody whom neither a notice nor the user names. If there is none, leave it open. Projects with many holders often write "The", the project's name, and "Authors" |
| Which year goes in a new copyright line? | The year of the first commit that has the code. Keep the years in existing lines |
| Do all the holders agree to offer the code under both licenses? | No proposal. Name the people or companies from step 3, and say what each one has agreed to so far |
| Was this changed text meant? | No: put back the official text, once step 3 allows it. Show the exact words that differ |
| Should `LICENSE` be renamed to `LICENSE-MIT` or `LICENSE-APACHE`? | Yes. Say that links from other websites to the old name will break |
| Which terms do contributions come in under? | Both licenses, with the sentence in step 6, unless a contributor agreement already settles it |
| May the missing license text of this third-party code be added? | Yes, from the project that the code came from. Name the code and the address |
| Does anything here need other terms, such as a logo, a documentation site, or the **Materials**? | Only what the repository already says, such as the **License** of the **Materials**. The README then names it |
| May a license notice change that another program reads, such as one at the top of a file that this program writes? | Yes, if nothing depends on the old words. Name the readers and tests that you found |
| For `headers`: which files get one? | The files that hold the project's own code, and no documents, settings, or data. Say how many there are |

Where `roadmap-and-docs.md` is adopted, offer to record the decision in the **Decision log**.

## 5. Write both texts

1. **Copy the Apache License** from `assets/LICENSE-APACHE` to `LICENSE-APACHE` in the root, and
   change nothing in it. Its last part, the appendix, has `[yyyy] [name of copyright owner]` in it.
   That is an example for source files, not a blank to fill in.
2. **Write `LICENSE-MIT`** from `assets/LICENSE-MIT`, with `<year> <copyright holders>` in its third
   line replaced by the answers from step 4. Where the file exists, keep its copyright lines, and
   replace only the text below them. Several holders get a line each.
3. **Keep a file that is already right** under another name, such as `LICENSE-APACHE.txt`, unless a
   registry needs the names above.
4. **Put both files in each published package's folder,** as its section of
   `references/manifests.md` says. Copy the files, unless a build script already copies the license
   in: then correct that script. A symbolic link can turn into a text file that holds only a path,
   because Git on Windows creates links only where they are turned on. Where the root has a `NOTICE`
   file, copy it too, because section 4(d) of the Apache License makes people who pass the work on
   keep its notices.
5. **Don't add a third file,** such as a `LICENSE` that explains the choice, unless a registry needs
   it. It can keep GitHub from naming the two licenses. The README explains the choice.
6. **Where the repository follows the [REUSE specification](https://reuse.software/spec-3.3/),**
   which asks for license information in every file, it has a `LICENSES/` folder. It then also needs
   `LICENSES/Apache-2.0.txt` and `LICENSES/MIT.txt`. Copy the two assets there without filling in
   the MIT one.

## 6. Say it everywhere the license is named

1. **Set each manifest's license field,** as `references/manifests.md` says for its format.
2. **Write the README's license section.** If the wording that is there offers the choice and links
   to both files, keep it, and add only a copyright line where it has none. Otherwise, use this,
   with the real holder:

   ```markdown
   ## License

   Copyright 2024 Example Corp.

   Licensed under either of

   - the Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE) or
     <https://www.apache.org/licenses/LICENSE-2.0>), or
   - the MIT License ([LICENSE-MIT](LICENSE-MIT) or <https://opensource.org/license/mit>)

   at your option.

   ### Contributions

   Unless you explicitly state otherwise, any contribution that you intentionally submit for
   inclusion in this project, as defined in the Apache License, Version 2.0, is licensed as above,
   without any additional terms or conditions.
   ```

   - Name what has other terms, such as "The files in `vendor/` keep their own licenses."
   - Write the same section in each published package's README. A registry shows that README on a
     page of its own, where a relative link may not work, so link to the files with full URLs in the
     default branch. Without a public address, keep relative links, and tell the user. Where a
     package has no README, its manifest states the choice, so offer to write one, and don't add it
     unasked.
   - Where `CONTRIBUTING.md` exists, put the contribution sentence there as well. Nothing stands
     above it there, so write "under the MIT License or the Apache License, Version 2.0, at the
     recipient's option" in place of "as above". Correct any sentence that promises something else.
3. **Correct the other places** from step 2: documentation, badges, container labels, and the text
   that the program shows to people, such as `--version`, with the tests that compare it. Change a
   notice that another program reads only as the user decided in step 4.
4. **Leave records of the past alone:** old changelog entries, release notes, and tags. Where there
   is a changelog, and the repository didn't clearly offer the choice before, add an entry under its
   heading for unreleased changes, or under a new one.

## 7. Source headers

Neither license requires a header in each file. But a header that names one license contradicts the
README, and the Apache License's own notice goes further: it says that you may not use the file
except under that license. Correct those headers on every run. Add new ones only for `headers`.

The header is two lines, in the file's comment syntax:

```text
// Copyright 2024 Example Corp.
// SPDX-License-Identifier: MIT OR Apache-2.0
```

1. **Look first.** Name the project's folders of code, or `.` for the whole repository. A folder
   stands for the files of code in it, without documents, settings, folders such as `vendor/`, and
   the skills of coding agents. Add `--own <folder>` for each skill that the project wrote:

   ```bash
   python3 <skill>/scripts/dual_license.py headers --holder "Example Corp." --dry-run .
   ```

   Compare its list with the origin finder's. Add `--skip <path>` for third-party files, and for
   files whose exact bytes matter: test fixtures, snapshots, and database migrations that are
   already applied, because the tools that run them record a checksum.
2. **Run it without `--dry-run`.** It replaces each license notice with the
   `SPDX-License-Identifier` line, and keeps the copyright line, the other comments, and the code.
   Repeat `--holder` for each form of the name that the project has used. If the user asked for
   `headers`, add `--add`, and it also writes a header in files that have none, below the lines that
   must come first, such as `#!/bin/sh`. It takes the year from the commit that added the file.
3. **Read what it left alone, and why:**
   - **A generated file:** if it names one license, change what generates it, and generate it again.
   - **A file that names someone else:** leave it. If it also holds the project's code, such as a
     file with one adapted function, give it a header only if the user asks. That header keeps both
     copyright lines, and adds the other license with `AND`, as in
     `(MIT OR Apache-2.0) AND BSD-2-Clause`.
   - **A license in a Python docstring, or a notice in words that the script doesn't know:** correct
     it by hand, if it is the project's own. Keep marks such as `/*!` and `@license`, which tell
     other tools to keep the comment.
   - **A header that already offers the choice in words:** leave it.

## 8. Verify

1. **Run the checker again,** with the same options. It should end with `0 problems`. If one is
   left, such as a package whose build copies the texts in, show what settles it. Read each `look`
   line too, and be able to say why it is right.
2. **Build each package and check what is in it,** with the commands in "Check a built package" in
   `references/manifests.md`. Build into a folder outside the repository. Where a package can't be
   built here, say so in the report.
3. **Check that the code still works:** run the **Check commands**, and remove any file that they
   leave behind. Then read `git status` and `git diff HEAD`, and make sure that source files changed
   only in comments, and in text that names the license.
4. **Check that third-party files didn't change.** With the folders from step 2, and each skill that
   the project didn't write, this prints nothing except a license text that you added:

   ```bash
   git status --short -- vendor/ third_party/ .claude/skills/pdf/
   ```

5. **Send the result to the swarm.** Make a second copy with the command from step 1. Give the
   **reviewer** both copies. Give each **recipient** one unpacked package: `tar -xf` opens crates,
   npm packages, and source archives; `python3 -m zipfile -e <file> <folder>` opens wheels, JARs,
   and NuGet packages; and `gem unpack` opens gems. The recipient for the source gets the second
   copy.

   The recipient should answer that it may choose either license, name the right holder, and find
   each text that it has to pass on. Where it hesitates, the repository isn't clear enough yet.
   Correct that, and ask a new recipient.
6. **Check the files themselves:** each manifest still parses, each relative link in a changed
   document leads to a file, and the **Done checks** pass. A full URL to a new file works only after
   the push.

## 9. Commit only as the project allows

Follow the **Git access** level in `commits.md`, and leave the changes uncommitted unless the user
asked for a commit and that level allows it. Either way, if files changed, end the report with
copy-ready commit messages, in this order:

1. everything that states the license: the texts, manifests, READMEs, corrected headers, and terms
   for contributions, because each depends on the others;
2. the new headers, if the user asked for them;
3. any change to the **Changes that travel together**. Offer to add one there: a new published
   package and its copies of both license files.

Say in the first message whether the offer changed, was only completed, or waits for someone's
agreement, because that decides what people may do with the code. Before a push the user asked for,
say what the **Push effect** sets off.

After a push, GitHub's page for the repository should show "Apache-2.0, MIT licenses found". Its API
names only one of them, which is normal. Registries show the new license once the next version is
published.

## 10. Report

End with a summary that contains:

- **Result:** whether the repository now offers both licenses completely. If anything is missing, or
  waits for someone, say that it isn't finished, and what would finish it.
- **Before and after:** a table with each row of "What a complete dual license has", what was there,
  and what you did.
- **Who agreed:** what the user confirmed, and whose agreement is still missing. Leave out email
  addresses.
- **Third-party code:** what the repository holds, where it is, its license, whether that license's
  text is here, and anything whose origin stayed unclear.
- **Left alone:** each header, file, or sentence that you didn't change, and why.
- **Checks:** the checker's last line, the result for each package, the **Check commands**, and each
  agent's role and result. Name what you couldn't run, and why.
- **Not covered:** the licenses of the project's dependencies, which keep their own terms.
  `/apply-apache-license notice` lists them, where that skill is installed.
- **Commit messages:** in `text` blocks, as `commits.md` describes, with no attribution lines.
