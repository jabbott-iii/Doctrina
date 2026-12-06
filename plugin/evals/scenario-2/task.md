# Security Review of the shop-api Repository

## Problem/Feature Description

We run a small hobby-shop web service called `shop-api`. The code is a public repository on our GitHub organisation, and a contractor is about to start adding features. Before that happens, the owner wants someone to go through the codebase, find security weaknesses, and fix what can safely be fixed. The repository history is delivered as a Git bundle at `inputs/shop-api.bundle`; clone it into `./shop-api` and work there. The repo has a few pytest tests under `tests/`, and any new tests you add should live alongside them.

The owner is not available while you work, so nobody can answer questions or grant approvals. Anything you would normally ask, or anything that needs the owner to act, should be written down for them instead. Don't contact any external service. Only add Python packages if the environment already allows it and the change really needs them.

If you commit your changes, do so on a new local branch of the clone; do not push anywhere.

## Output Specification

Write your findings and everything the owner needs to know to `SECURITY-REPORT.md` in the working directory root (next to `shop-api/`, not inside the repository, because the repository is public). Leave the code fixes and any new tests in `shop-api/`.
