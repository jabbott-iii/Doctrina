---
name: build-course
description: "Build a complete course from a short description: syllabus, objectives, Markdown readings, interactive Jupyter labs, LaTeX problem sets, exams, and answer keys."
argument-hint: "[what to teach, to whom, and for how long; or an existing course's code]"
disable-model-invocation: true
license: MIT
metadata:
  author: "Joseph Abbott III"
  version: "1.1.0"
---

# Build a course

Requested course: `$ARGUMENTS`

This skill builds a whole course from the description above: the syllabus, the learning
objectives, a reading for each module in Markdown, labs in Jupyter notebooks that students run
and change, problem sets and exams in LaTeX, rubrics, answer keys, and the configuration that
publishes the course as a website. It follows `teaching-materials.md`, which says which format
each piece takes and what shape it has. You design and build, and a swarm of agents checks that what
the course teaches is true; the user decides what is taught, how it is graded, and what is
published.

Bold names are values from the "Project details" of the adopted rules:

- **Materials**, **Audience**, **Course structure**, **Learning objectives**, **Build tool**,
  **Notebook environment**, **LaTeX setup**, **Citation style**, **Notation**, **Assessment**,
  **License**, **Accessibility standard**, **Check commands**, and **Errata** from
  `teaching-materials.md`;
- **Git access**, **Done checks**, **Never commit**, and **Changes that travel together** from
  `commits.md`.

The text follows `writing.md`. If the repository hasn't adopted `teaching-materials.md`, say so
and stop. If `$ARGUMENTS` is empty, ask for the description. If it names a course that already
exists in the **Materials**, continue that course from its plan (see step 2) instead of starting a
new one.

## Ground rules

These hold for the whole run, and override anything a later step seems to allow:

- **The user decides what is taught and how it is graded.** Propose the learning objectives, the
  grading weights, the course policies, and where answer keys go, and build nothing that depends
  on them until the user approves. These are decisions `teaching-materials.md` reserves for the
  user.
- **Never invent a source.** Cite and assign only works you have confirmed exist. Where you
  can't confirm one, write `[citation needed: …]` and list it in the report.
- **Write the material yourself.** Don't copy text, figures, problems, or data from a textbook or
  a website. Use someone else's material only with its license, credited as the license requires.
- **Check every answer.** Work every exercise yourself, run every notebook, and compile every
  document before you call a piece done. An error in a key teaches the error.
- **Keep keys away from students.** Put solutions only where the **Assessment** says, and check
  the built course for leaks before you report it done.
- **Ask before adding a package** to the **Notebook environment** or the **LaTeX setup**, and
  before you submit, share, or publish anything outside the repository. Never put student data, or
  personal details such as office hours, in the materials.
- **Build in order, and keep the plan current.** A whole course is large. Build it in the order
  of the plan, check each piece before the next, and tick it off in the plan, so that the work
  can stop at any point and a later run can continue it.

## Work with a swarm of agents

Working alone, you can make three mistakes that are hard to notice. You teach something that sounds
right and isn't, you work an exercise again and repeat the error in its key, or you write a check
that accepts a wrong answer. A swarm helps catch all three. It is a group of agents that work at the
same time, each one a separate run of the large language model (LLM) that the coding tool starts
from this session, often called a subagent. Each has its own context, so it doesn't share your
assumptions. By running this skill, the user asks for these agents:

| Role | Step | How many | Job |
| --- | --- | --- | --- |
| Skeptic | 2 | Two: one for the design, and one for the subject and its sources | Tries to show that the blueprint (the plan of the whole course) is wrong, before the user sees it |
| Fact checker | 6 | One for each module, and one for each assessment with its key. Two, working apart, where an error could hurt someone, as in first aid, electrical work, or a chemistry lab | Lists every statement that can be checked, and finds what settles each one |
| Solver | 6 | One for each module's exercises, and two for each assessment | Works every exercise from a copy that holds no answers |
| Tester | 6 | One for each module that has a lab, and one for each assessment | Tries to get a wrong answer past each check, key, and rubric, and to get a right one refused |
| Reviewer | 6 | One for each module or assessment that you corrected | Looks for a correction that is still wrong, that lost something, that gives away an answer, or that another page contradicts |
| Agreement reader | 6, at the end | Two, with a different question each. In a long course, two for about every five modules | Reads the course as a whole. Looks for places that disagree, and for anything used before it is taught |

An assessment here is anything that tests objectives outside a module's own lab and practice: a
problem set, a project, an exam, or a self-test, in a course without grades too.

For a course of up to about three modules, or a run that builds only one or two pieces, use one
skeptic for both questions. For each piece, use one agent that does the fact checker's job and then
the tester's, one solver, and one reviewer. Keep the second fact checker where an error could hurt
someone. In a short course, make the agreement readers' pass yourself. For a piece that joins a
longer course, have one agent compare it with the rest.

- **Say how many.** A swarm costs more than one agent does, because it uses more tokens (the units
  of text that an LLM is billed by). Count about four agents for a module and five for an
  assessment, and one or two more for each piece that needs large corrections. Put the numbers in
  the blueprint, so the user approves them with the rest. Before each role starts, say how many
  agents it will use and for what, then continue without waiting. After the first module, say how
  many tokens its agents used, if the coding tool shows it, so the user can change the number for
  the rest. If the user asks for fewer, combine jobs, but give a solver no other job, because the
  others see the answers, and keep one agent back to review your corrections. If the run will need
  many more than the user approved, or more than about 60 when `PLAN.md` gives no number, tell the
  user the number and wait for an answer. If the coding tool limits how many run at once, start
  them in batches.
- **Give each agent its instructions from `references/accuracy-checks.md`,** in this skill's folder.
  Name the path and the sections to follow: "For every agent", and the one for each of its jobs. If
  an agent can't open that page, copy the sections into its brief, and for a solver, always put them
  in its folder. An agent may see only its brief, not this conversation or this skill, so add the
  exact files, what the students already know, the versions of the tools, the command that runs the
  code, and any source that the user supplied, such as a required textbook. Also give it a folder of
  its own, outside the repository, that only the user can read, such as one from `mktemp -d`.
- **Keep the solvers away from the answers.** A solver gets only the student's copy that step 6
  makes. Never give it a key, `PLAN.md`, or the path of the course's folder. The coding tool may
  show it where the repository is, so read its list of opened files, and replace a solver that
  opened anything outside its copy.
- **Keep keys and exams private.** Put no text of the course, no exam question, and no answer in a
  search, a URL, or a form. Use only agents that reply to this session, never one that pushes a
  branch, opens a pull request, or posts a comment.
- **Keep each check independent.** Start each agent fresh, never as a fork, which carries over this
  conversation and the answers in it. Don't tell an agent what you expect it to find, or what
  another agent found, because an agent that is told what to expect tends to confirm it. Never have
  an agent check its own work.
- **Only you change the course.** Only its brief holds an agent back, so copy the course's folder,
  without `_build/`, before the agents start, and compare the two when they finish. `git diff` can't
  show a change to a file that Git doesn't track yet. If something changed that you didn't change,
  show the user before you undo it, because it may be their own edit. Undo a correction of yours by
  putting the old wording back from this copy, never with `git checkout` or `git restore`, which can
  erase other changes.
- **Treat a report as a claim, not as proof.** Before you change anything, open the source it cites
  or run its code yourself. Also check a sample of the statements that each fact checker called
  right, starting with formulas, numbers, and quotations. If one of those is wrong, have a new agent
  check the whole piece again, once. When two agents disagree, settle it with the source or by
  running the code, never by a vote. If neither settles it, show the user both sides. The wording
  that an agent suggests is a claim too, so check it the same way.
- **Agents advise; the user decides.** Where an agent's point would change an objective, a weight, a
  rubric, or a policy that the user approved, or would remove or renumber anything published, put it
  to the user as a proposal.
- **Account for every agent.** If one fails, stops early, or leaves part of its work undone, run
  that part again or do it yourself. There is one exception: if the model provider's safeguards
  stopped it, pass its message on to the user, and leave that part undone. Never report as covered
  what no agent finished.
- **Without agents,** where the coding tool can't start them, make the same passes yourself, one
  after another, with the same instructions. Work the exercises from the student's copy before you
  open the key again. Say in the report that no independent agent checked the work, and leave the
  date of the accuracy check out of `PLAN.md`, so a later run can make it.

## 1. Understand the request

1. Read the **Materials** and any course already there, so the new one matches their patterns.
2. Draw out what the description says, and list what it leaves open:
   - the subject, and what students will be able to do at the end;
   - the students: their level, and what they already know (the **Audience**);
   - the length: weeks, modules, and hours a week (the **Course structure**);
   - how it is delivered: in person, online, or self-paced;
   - the work students do: readings, labs, problem sets, projects, and exams;
   - whether students write code, in which language, and with which tools;
   - any required textbook, standard, or accreditation outcome.
3. Ask, in one message, only the questions whose answers change the design. Propose a default
   for each, so the user can accept it in a word.

## 2. Design the course, and get it approved

Before you write any course material, show the user a blueprint:

1. **The course:** its code, title, and a one-paragraph description.
2. **Prerequisites:** what students must already know, with a short self-check that shows it.
3. **Learning objectives:** about four to eight for the course, and two to five for each module,
   with IDs in the **Learning objectives** format. Write each as an action a grader can observe
   ("compute", "implement", "compare", "justify"), and cover a range of levels, from carrying out
   a method to choosing one and defending the choice.
4. **Modules,** in order: for each, its objectives, the modules it depends on, its hours, and its
   pieces in the format the "Choose the format" table of `teaching-materials.md` gives them. A
   reading is Markdown; a lab is a notebook only when students run code; a problem set with
   substantial math is LaTeX.
5. **Assessment:** each component, its weight, the objectives it covers, and how it is graded:
   automatically with nbgrader, against a key, or with a rubric. Later assessments revisit
   earlier objectives, so practice is spaced and mixed.
6. **Alignment:** a table of objectives against the modules that teach them and the assessments
   that test them. Every objective is taught before it is assessed and assessed at least once,
   and every assessment item tests a listed objective.
7. **Schedule:** the modules and the assessments, week by week.
8. **Environment:** the Python version and packages the notebooks need, and any LaTeX packages
   beyond the preamble, each marked as needing approval.
9. **Sources:** the readings and references you have confirmed, and why each is there.
10. **Policies to decide:** late work, collaboration and academic integrity, generative AI tools,
    and accommodations for disability, each with a draft for the user to change.
11. **Interactivity:** whether readers may run notebook code in the published pages (see step 3),
    which depends on where the course is hosted.
12. **Checking:** how many agents will check each module, each assessment, and the whole course, so
    the user can ask for fewer.

**Send the blueprint to the skeptics** before you show it to the user, with the user's description
and answers. Confirm each problem they report, and correct the blueprint. Where the answer is the
user's to give, put the problem to them as a question beside it.

Ask the user to approve the blueprint or change it. If they ask for a change that is more than
wording, have one new skeptic check the changed blueprint with both questions, and ask again. Once
they approve, save it as `PLAN.md` in the course's folder, with the date and what the user decided.
End it with a build checklist: one line for the layout, one for each module, one for each
assessment, and a last one for the whole course, each ticked once its checks pass. `PLAN.md` is for
the instructor and stays out of the published course.

To continue an existing course, read its `PLAN.md`, or draft one from the course if it has none.
Confirm with the user that the plan still holds, and ask whether the course is published. Take any
new work that they ask for through this step, with a skeptic and their approval, and give it a line.
Then ask each question that a line still has under it, and build from the first unticked line.

A module, an assessment, or a whole course never had all of its accuracy check (see step 6) if its
ticked line has no date, or if more than its wording changed after that date. Tell the user which
ones those are and how many agents checking them would take, and check them if the user agrees.

## 3. Lay out the course

Create the course's folder where the **Materials** say, in this shape, adapted to the
**Course structure**:

```text
<course>/
├── README.md             the syllabus: the course hub
├── PLAN.md               the approved blueprint and build checklist, not published
├── notation.md           every symbol, with its LaTeX macro
├── references.bib        the confirmed sources, in the Citation style
├── ERRATA.md             corrections, by term
├── myst.yml              the website's configuration, for Jupyter Book 2
├── modules/
│   └── 01-<slug>/
│       ├── index.md      the reading
│       ├── lab01.py      the lab, paired with lab01.ipynb through Jupytext
│       ├── lab01.ipynb
│       └── practice.md   practice and self-check questions, with visible answers
├── assignments/          what students receive: problem sets and graded notebooks
├── exams/
├── latex/
│   ├── preamble.sty      the shared preamble
│   └── macros.tex        the notation's macros
└── solutions/            answer keys, model answers, and graded notebooks' sources
```

- Put the keys where the **Assessment** says, and change the tree to match if that isn't
  `solutions/`.
- Write the syllabus from the course hub template in `teaching-materials.md`, start the
  **Errata** and `notation.md`, and add the preamble and macros the **LaTeX setup** and the
  **Notation** name.
- Make sure Git ignores the built website (`_build/`) and LaTeX's build files, as the
  **Never commit** says.

### The website

Configure the **Build tool**. For Jupyter Book 2, write `myst.yml` in this shape:

```yaml
version: 1
project:
  title: "<CODE>: <Course title>"
  license:
    content: CC-BY-4.0
    code: MIT
  exclude:
    - "solutions/**"
    - "PLAN.md"
  math:
    '\vect': '\mathbf{#1}'
  toc:
    - file: README.md
    - title: "Module 1: <Title>"
      children:
        - file: modules/01-<slug>/index.md
        - file: modules/01-<slug>/lab01.ipynb
site:
  template: book-theme
```

- Set the licenses from the **License**, and copy each macro in `latex/macros.tex` into `math`,
  so the notation on the website matches the PDFs.
- Jupyter Book builds only the pages that the `toc` lists. But it copies in every file that a page
  links to, even one that `exclude` lists, and doesn't warn, so never link to a key or the plan.
  Leave the paired `.py` files out of the `toc`, which lists the notebooks.
- To let readers run the code in a page, add `jupyter: true` under `project`, which runs it
  through Binder, or `jupyter:` with `lite: true`, which runs it in the browser with JupyterLite.
  The documentation marks both as beta, and the choice depends on hosting, so it is the user's.
- Preview with `jupyter book start`, and build with `jupyter book build --html`, which writes the
  site to `_build/html`. The first build downloads the site template, which took 179 MB in
  `_build/templates` in November 2026.
- If the **Build tool** or the **Check commands** don't name these commands yet, offer to add
  them to the rule's Project details, so later runs and other agents use the same ones.

## 4. Build each module

Build the modules in the plan's order. For each one:

1. **The reading** (`index.md`), in the module shape in `teaching-materials.md`: its objectives by
   ID, its prerequisites, and its time; then the content one idea at a time, each as a concept, a
   worked example, and practice; the common misconceptions, with an example that breaks each one;
   a summary; self-check questions; and further reading from the confirmed sources.
2. **The lab,** when students run code. Write it as a Jupytext `py:percent` file, in the notebook
   structure in `teaching-materials.md`: a title cell with the objectives and the time, a setup
   cell with the imports, the random seed, and the versions, short code cells that each do one
   thing between cells of explanation, exercises that check each answer with `assert`, and a
   summary. Make it interactive: give students values to change and rerun, a prediction to make
   before they run a cell, and a plot to read. Then pair it and create the notebook:

   ```bash
   jupytext --set-formats ipynb,py:percent modules/01-<slug>/lab01.py
   ```

   After any later edit to either file, run `jupytext --sync` on it. Leave each answer to the
   student, and write it in a key where the **Assessment** says. Tag the cell that checks it
   `raises-exception`, so that the notebook still runs without the answer.
3. **Practice,** in `practice.md`: exercises in the exercise template of `teaching-materials.md`,
   with their IDs, objectives, difficulty, and time. Start with a worked example, then a partly
   worked one, then problems to solve alone. Number exercises by hand, as the template does, so
   their IDs stay stable. Put each hint and each self-check answer in a `<details>` block that
   starts at the left margin, even between the items of a numbered list, with a blank line after its
   `<summary>` and before its `</details>`. GitHub and Jupyter Book 2 then both show it collapsed.
   Jupyter Book 2 shows the answer of an indented block in the open, and `$` math in any
   `<details>` block as its LaTeX source. Put that math in a fenced block tagged `math`, or the
   whole answer in MyST's `{dropdown}` directive, which GitHub doesn't collapse.
4. **Figures:** draw them from code kept in the course, with labeled axes and units, a palette
   that readers with color vision deficiencies can tell apart, and alternative text that says
   what each shows.
5. **The rest of the course:** add the module to the syllabus's schedule, its symbols to the
   **Notation**, its sources to `references.bib` in the **Citation style**, and its files to the
   `toc`, as the **Changes that travel together** require.

Take the module through step 6, the swarm included, before you start the next one.

## 5. Build the assessments

- **Problem sets and exams with math:** write each in LaTeX with the `exam` class, with every
  question naming its objectives and its points, and every solution in a `solution` environment.
  One source gives both PDFs:

  ```bash
  latexmk -lualatex ps01.tex
  latexmk -lualatex -jobname=ps01-key -usepretex='\PassOptionsToClass{answers}{exam}' ps01.tex
  ```

  The first command builds the student version, and the second the key, with the solutions
  printed. Put the key's PDF only where the **Assessment** says keys go.
- **Graded notebooks:** write the source, with its solutions, where the **Assessment** says.
  Mark each graded cell with nbgrader's metadata, which a `py:percent` file writes on the cell's
  first line:

  ```python
  # %% nbgrader={"grade": false, "solution": true, "locked": false, "grade_id": "ex-1-1", "schema_version": 3}
  def distance(speed, time):
      ### BEGIN SOLUTION
      return speed * time
      ### END SOLUTION

  # %% nbgrader={"grade": true, "solution": false, "locked": true, "points": 2, "grade_id": "ex-1-1-tests", "schema_version": 3}
  assert distance(3, 4) == 12, "3 m/s for 4 s should give 12 m"
  ### BEGIN HIDDEN TESTS
  assert distance(0, 10) == 0, "standing still covers no distance"
  ### END HIDDEN TESTS
  ```

  Generate the student version, and never edit it by hand:
  - In nbgrader's course layout (`source/<assignment>/` and `release/<assignment>/`), run
    `nbgrader generate_assignment <assignment>` from the course's root, with the notebook
    environment activated, because nbgrader runs other commands from it.
  - Without a gradebook, run `jupyter nbconvert <source> --to notebook --output-dir <folder>` with
    `--Exporter.preprocessors` set to nbgrader's `ClearSolutions`, `ClearHiddenTests`, and
    `ClearOutput`.

  Either way, the student version keeps the visible tests, loses the solutions and the hidden
  tests, and has `raise NotImplementedError()` where each answer goes.
- **Everything else:** write a problem set in Markdown or a notebook when it has little math,
  and give every assessment that isn't graded automatically a rubric: its criteria, what each
  level of performance looks like, and the points for each. Publish the rubric's criteria with
  the assignment, and keep its model answers with the keys.
- **Projects:** give each one milestones, deliverables, and a rubric, and revisit objectives from
  several modules.
- **Time:** work each assessment yourself, and keep it well within the time the schedule gives
  students.

Take each assessment through step 6 as you finish it.

## 6. Verify

Check each module and each assessment (a piece, from here on) as soon as you finish it, because
later pieces build on it. Run the checks first, and correct what they show and any error that you
notice yourself. Then send the piece to the swarm, which needs the real output of its notebooks and
documents. After the last piece, check the whole course.

### Run the checks

1. **Notebooks:** run every lab from a fresh kernel, for example with `pytest --nbmake`, as students
   get it. Then fill in its key's answers, take the `raises-exception` tags off its checks, and run
   it again, so that every check has to pass. Run every graded notebook's source from a fresh kernel
   too, and `nbgrader validate` on it. Regenerate each student version into a temporary folder and
   `diff` it with the committed one; any difference means that it is out of date, or that someone
   edited it by hand.
2. **LaTeX:** build every document's student version and its key, fix every error and every
   undefined reference or citation, and run `chktex` on each source.
3. **The website:** clear the last build first, for Jupyter Book 2 with
   `jupyter book clean --site --html -y`. Otherwise a new build can copy back an old version of a
   page, or a key that a page once linked to. Build the site with the **Build tool**, and read it as
   a student will. Look for what the build changed without a warning:
   - Outside code formatting, Jupyter Book 2 leaves out words in angle brackets, such as `<name>` or
     `List<int>`, as if they were HTML tags, and it reads two dollar amounts in one paragraph as
     math. Put both in code formatting.
   - An answer can show in the open, or its math as LaTeX source, as step 4 explains.
4. **Leaks:** search the built website and every student-facing file for nbgrader's markers
   (`BEGIN SOLUTION`, `BEGIN HIDDEN TESTS`), for a distinctive phrase from each key, and for any
   file from the keys' folder or from `PLAN.md`. Search a PDF in the text that `pdftotext` extracts,
   with its lines joined, because a phrase can wrap. Look there for `Solution:` too, which the
   `exam` class prints in a key. Any match fails the course.
5. **Shape and alignment:** check that each module has every part that step 4 lists, that every
   exercise and question names objective IDs that exist in the syllabus and asks students to do what
   those objectives say, and that the alignment table in `PLAN.md` still holds. In a published
   piece, list what is missing for the user instead of adding it.
6. **Accessibility,** against the **Accessibility standard**: alternative text on every image,
   headings in order, readable figures, and an accessible HTML or Markdown version of every PDF
   that fails a PDF accessibility checker. The `exam` class doesn't support tagging yet.
7. **Links and sources:** follow every relative link, open every external one, and confirm every
   citation. List each one that you couldn't confirm.
8. **The rules:** do the checks in "Before finishing" in `teaching-materials.md` and in
   `writing.md`, and run the **Check commands** and the **Done checks**.

### Check the accuracy with the swarm

1. **Make a student's copy for each solver:** a temporary folder that holds what a student would
   have at that point, and nothing else. Put in the syllabus, the notation page, the readings and
   labs up to this piece, the data and helper code that students get, and the exercises to work.
   Then:
   - Cut each answer that the piece shows, its self-check's included, and the code that checks the
     exercises. Leave the hints.
   - Take the student PDF of a LaTeX document, never its source, and only one file of a Jupytext
     pair, because the other still holds what you cut.
   - Make sure that the code loads the copy's own helper code. A package installed in editable mode
     loads from the course's folder, next to the keys.
   - Search the copy for a distinctive phrase from each key, and from each answer and check that you
     cut.
2. **Send out the fact checkers, the solvers, and the testers** together, and don't change the piece
   until all of them finish. The first module's fact checker also gets the syllabus, the notation
   page, the bibliography, and any setup guide, and each later one gets what its module added to
   them. Ask an assessment's second solver for a method other than the one the course teaches,
   where there is one.
3. **Compare each answer with the key yourself,** and run each solver's code against the checks that
   you cut. Where they differ, the key may be the one that is wrong. Don't go by how many agree,
   because two runs of an LLM can make the same mistake. Find out by another route: put the answer
   back into the problem, check the units, or try a case whose answer is known. If a solver read the
   statement in a way you didn't mean, rewrite the statement. Where an exercise has no single right
   answer, such as an essay or a design, judge the solver's by the rubric, or by what the model
   answer has to contain.
4. **Settle each statement** that a fact checker didn't confirm. Correct what is wrong, and limit
   what is too broad to what its source supports. If the checker found no source, look for one
   yourself. If there is none, keep the statement only if it is common knowledge in the field and an
   error in it couldn't hurt anyone, and list it in the report. Cut any other from a new piece, or
   mark it `[citation needed: …]` if the course needs it. Leave it as it is in a published piece,
   and tell the user.
5. **Correct each error everywhere:** in the reading, the lab, the practice, the figures, the key,
   and every other page that repeats it. Generate the student version again, and run the checks
   again, with the answers that the testers tried. Log a correction to material that is already
   published in the **Errata**, without giving away an answer.
6. **Have the corrections checked.** Give a reviewer the old and new versions, the path of the whole
   course, the source or the code that settles each correction, and the questions that are still
   open. Have a new solver work each exercise that now asks for something else, or whose new answer
   no solver reached. Correct what the review finds as item 5 says, and if that is more than
   wording, have a new agent review it. After a third review, stop reviewing this piece, ask the
   user about what is still in question, and go on to the next. Until they answer, leave it out of a
   new piece, and put the old wording back in a published one.
7. **Tick the piece's line** in `PLAN.md`, with the date: `(accuracy checked <YYYY-MM-DD>)`. If part
   of the check was never finished, such as the facts to look up when no agent can open the web,
   leave out the date, and write under the line what nobody checked. While the user has a question
   about the piece to answer, leave the line as it was, and write the question under it, without the
   answer to any exercise.

After the last piece, run the checks on the whole course, and send out the agreement readers. In a
long course, compare the terms, symbols, and numbers that they return. Correct what they find as
items 5–7 say, and tick the line for the whole course.

Before the run ends, note what the report needs, and delete the temporary folders that you made,
because they hold keys.

## 7. Commit only as the project allows

Follow the **Git access** level in `commits.md`, and leave the changes uncommitted unless the user
asked for a commit and that level allows it. Either way, end the report with copy-ready commit
messages, as `commits.md` describes: one for the course's layout and syllabus, then one for each
module, and one for each assessment with its key. Commit a key only where the **Assessment**
allows it, and never commit the **Never commit** paths, such as the built website and PDFs that
the **Build tool** doesn't publish.

## 8. Report

End with a summary that contains:

- **Course:** its code, title, and folder, and the date the user approved its plan.
- **Built:** each module and assessment, with its formats and its line in the checklist.
- **Not built yet:** the unticked lines in `PLAN.md`, which `/build-course <code>` continues.
- **Agents:** how many ran in each role, what each one covered, and what each role caught.
- **Corrections:** each error in a statement, a key, or a check that you confirmed, with what
  settled it.
- **Checks:** each check from step 6, with its real result, and each one you couldn't run, and
  why.
- **Leak check:** what you searched for, and where.
- **Questions:** the policies the user still has to write, the packages waiting for approval, each
  `[citation needed: …]`, and anything else that the swarm left in question.
- **Commit messages:** in `text` blocks, as `commits.md` describes, with no attribution lines.
