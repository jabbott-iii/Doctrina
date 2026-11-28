# Errata

Corrections to published PE101 material, newest first, grouped by the edition they correct, which
is named by its release date. Each entry gives the date, the file, and what changed, so you can
tell whether the version you used had the error.

## The 2026-11-26 edition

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
