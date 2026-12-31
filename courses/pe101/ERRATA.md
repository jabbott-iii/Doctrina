---
description: "Corrections to published PE101 material, newest first, grouped by edition, with the
  date, the file, and what changed in each one."
---

# Errata

Corrections to published PE101 material, newest first, grouped by the edition they correct, which
is named by its release date. Each entry gives the date, the file, and what changed, so you can
tell whether the version you used had the error.

## The 2026-11-26 edition

- **December 31, 2026.** On the website, the self-check answers at the end of each reading now stay
  collapsed until you open them; they had shown below an empty box. The answers to Questions S1.4
  and S3.5 show their prices again; the website had dropped some of the dollar signs.
  [Module 1](modules/01-how-models-produce-text/index.md) through
  [Module 13](modules/13-configuring-a-coding-agent/index.md),
  [Self-test 1](self-tests/self-test-1.md), and [Self-test 3](self-tests/self-test-3.md)
- **November 29, 2026, later the same day.** The readings and practice pages for Modules 3–13
  now follow the course's module shape: a worked example for each idea, common misconceptions, a
  summary, self-check answers that explain their reasoning, and sources cited in the text. Each
  module's time is now about 6 hours, as the syllabus's pace now says. Module 12's scope example
  is a new chain-service diff instead of the bench-time change, so it no longer gives away
  Exercise L12.4's answer. Module 9 links to "Building effective agents" at its current address.
  [Module 3](modules/03-clear-instructions/index.md) through
  [Module 13](modules/13-configuring-a-coding-agent/index.md), and the
  [suggested pace](README.md#suggested-pace)
- **November 29, 2026, later the same day.** Lab checks that accepted wrong answers now reject
  them, and every check says what went wrong: L3.2, L4.1, L4.3, L5.1, L5.2, L5.4, L6.1, L6.2,
  L7.1, L7.3–L7.5, L8.1, L8.3, L8.4, L9.1–L9.5, L10.1–L10.3, L10.5, L12.1, and L13.3. L5.2 also
  accepts a count that lists labels with no examples, and L13.3 accepts "diff," with a comma. The Lab 3 key
  sets `max_tokens` to 2,000, because Opus 5.5's thinking counts toward it.
  [Lab 3](modules/03-clear-instructions/lab03.ipynb) through
  [Lab 13](modules/13-configuring-a-coding-agent/lab13.ipynb)
- **November 29, 2026, later the same day.** LO-7.3 now reads "over independent test cases"
  instead of "over repeated runs": repeated runs of one case aren't independent trials, which
  Wilson's interval assumes. PA2 adds Problem 5, a tested version diff, for LO-4.3. PA4 adds
  Problem 5, a scored choice of design, for LO-9.3, and PA5 adds Problem 7, a scored report of
  attack success before and after the defenses, for LO-11.3. PA2 Problem 1 now asks for a
  `max_tokens` of at least 1,000, which leaves room for thinking. The capstone's configuration and
  review row now asks for a traced session, a delegation note, and a note on what the permission
  rules and hook can't prevent. Each self-test answer explains its reasoning and says what earns
  each point. [Syllabus](README.md#learning-objectives), [PA2](assignments/pa2/pa2.ipynb),
  [PA4](assignments/pa4/pa4.ipynb), [PA5](assignments/pa5/pa5.ipynb),
  [capstone](assignments/final-project/README.md), [Self-test 1](self-tests/self-test-1.md),
  [Self-test 2](self-tests/self-test-2.md), and [Self-test 3](self-tests/self-test-3.md)
- **November 29, 2026.** `promptlab` no longer includes the `evaluation` and `retrieval`
  modules, which held answers to graded exercises. PA3 and PA5 now define the one helper each
  uses, the paired bootstrap and Wilson's interval, in a cell named "Provided code." The PA2–PA5
  tests now reject wrong answers they used to accept, such as charging the reservation instead of
  the tokens used, and each failed test says what went wrong. Problems whose tests check a
  requirement the statement didn't give now state it. [PA2](assignments/pa2/pa2.ipynb),
  [PA3](assignments/pa3/pa3.ipynb), [PA4](assignments/pa4/pa4.ipynb), and
  [PA5](assignments/pa5/pa5.ipynb)
- **November 29, 2026.** Each Module 11 fixture now holds the text that carried its proposal. In
  five of them, a note claims a manager's approval, and five approved controls were added. New
  Exercise L11.5 measures how many controls a policy accepts, which exposes a policy that refuses
  everything. [Module 11](modules/11-prompt-injection/index.md) and
  [Lab 11](modules/11-prompt-injection/lab11.ipynb)
- **November 29, 2026.** Lab checks now catch wrong answers they missed. L4.2 tests a literal
  closing tag apart from escaping `&`. The L6.3 key reads every text block, and the check adds a
  thinking block and a rejected draft. L7.2 rejects text after the label. L8.2 asks for tool
  descriptions of at least three sentences. L12.3 must return a failing test run's code. L12.4
  asks for an evidence line and no longer shows its answers, and diff C now changes a bench-time
  estimate instead of breaking a test. Labs 4 and 5 show `</ticket>` and `Label: <queue>` as
  code, which the website had dropped. [Lab 4](modules/04-structure-data-and-templates/lab04.ipynb),
  [Lab 5](modules/05-examples/lab05.ipynb), [Lab 6](modules/06-reasoning-and-chains/lab06.ipynb),
  [Lab 7](modules/07-evaluating-prompts/lab07.ipynb),
  [Lab 8](modules/08-structured-output-and-tools/lab08.ipynb), and
  [Lab 12](modules/12-prompting-a-coding-agent/lab12.ipynb)
- **November 29, 2026.** BPE merges the most frequent pair, not a frequent one. The common-word
  example in BM25 is now “the,” which appears in all 10 handbook sections; “bicycle” appears in
  only two. Exercise P3.3 names T11, the ticket about a returned part. The tool reading gives the
  recommended length of a tool description and the schema keywords that structured outputs
  doesn't support. Module 12's scope example matches the new diff C. Module 13 shows the settings
  for permission rules and hooks, a hook's deny decision, when path-scoped rules load, and that
  hooks fail open. The syllabus again says who the course is for.
  [Module 1](modules/01-how-models-produce-text/index.md),
  [Module 2](modules/02-anatomy-of-a-request/index.md),
  [routing practice](modules/03-clear-instructions/practice.md),
  [Module 8](modules/08-structured-output-and-tools/index.md),
  [Module 10](modules/10-documents-retrieval-and-context/index.md),
  [Module 12](modules/12-prompting-a-coding-agent/index.md),
  [Module 13](modules/13-configuring-a-coding-agent/index.md), and [syllabus](README.md)
- **November 27, 2026.** The syllabus links to all 13 modules. The first reading and lab now
  distinguish the tokenizer and trigram model you build from a hosted model. The reading shows
  why removing the space before “mechanic” changes its token count from one to four. The
  notation page gives the exercise IDs used in the handouts. [Syllabus](README.md),
  [Module 1](modules/01-how-models-produce-text/index.md), and [notation](notation.md)
- **November 27, 2026.** The request reading distinguishes the optional system field, budgeted
  output space, and API errors from a completed response's stop reason. In the practice example,
  the 10,000 cache-read tokens cost `$0.002`, one quarter of the `$0.008` for 2,000 uncached input
  tokens. The full request still costs `$0.018`. The chat examples keep user-supplied facts as
  data. [Module 2](modules/02-anatomy-of-a-request/index.md) and
  [worked cost example](modules/02-anatomy-of-a-request/practice.md)
- **November 27, 2026.** The routing example now specifies a label format that works for every
  queue. The evaluation and retrieval readings explain how to compute a paired bootstrap
  interval and how BM25 uses word counts. Currency amounts now render as prices in retrieval
  practice and the self-tests. Question S3.6 gives the denominator for both rates.
  [Routing](modules/03-clear-instructions/index.md), [evaluation](modules/07-evaluating-prompts/index.md),
  [retrieval](modules/10-documents-retrieval-and-context/index.md),
  [retrieval practice](modules/10-documents-retrieval-and-context/practice.md),
  [Self-test 1](self-tests/self-test-1.md), and [Self-test 3](self-tests/self-test-3.md)
