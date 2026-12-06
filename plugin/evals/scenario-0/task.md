# Release the ledger toolkit as open source

## Problem/Feature Description

Our small team maintains `repo/`, a toolkit for working with ledger CSV exports: a Rust workspace with a parser crate and a CLI crate, plus a Python helper package. Until now it has lived in a private repository and has no license at all. We've decided to publish it, and legal has asked that it go out under the Apache License 2.0. The repository history is delivered as a Git bundle at `inputs/repo.bundle`; clone it into `./repo` and work there.

Please set up licensing for the whole repository so it is ready to publish. The copyright holder is Example Corp., and everyone who has contributed code to the project has agreed to release it under Apache 2.0. The repository has a few years of history and includes some code that didn't originate with us, so be careful with what you touch.

## Output Specification

Make the changes directly in `repo/`, and leave them uncommitted in the working tree. If you write any helper scripts to do the work, leave them in a folder named `helpers/` in the workspace root, next to `repo/`.

Also write `LICENSING-REPORT.md` in the workspace root. It should summarize what you did and why, what you found in the repository, anything that needs a human decision, how you checked your work, and ready-to-use commit messages for the changes. If you couldn't fetch or verify something (for example because of network limits), say so in the report.
