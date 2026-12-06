# Plan CSV export and the date problem behind it

## Problem/Feature Description

The ledgerlite repository in `project/` is a small expense tracker. Our finance volunteer keeps asking for a way to open exported entries in a spreadsheet, and the export command only produces JSON today. Separately, they reported that `ledgerlite export --since 01/03/2026` crashes with a date error, even though the export work was supposedly finished and signed off weeks ago. The repository history is delivered as a Git bundle at `inputs/project.bundle`; clone it into `./project` and work there.

I want this planned, not built. Please plan the work to add spreadsheet-friendly export and to fix the date problem the earlier export work left behind, and update the project's planning documents under `project/docs/` (and anything else in the repo that tracks the plan) so the next developer can pick the work up. There is nobody available to answer questions while you work, so make sensible recommendations yourself and apply the plan directly. Treat the choices that are really mine to make as proposals, and make it obvious in the documents which ones still need my sign-off. The repository's own docs explain how planning documents are kept here.

Do not change any source code or tests.

## Output Specification

Update the documents in `project/` in place. Also write `project/PLAN-REPORT.md`, a short report for me covering what you planned, what you changed, any decisions waiting on me, anything you deliberately left out, the checks you ran on the documents (with their real results), and what should happen next. The team makes its git commits by hand afterwards, so include in the report whatever they need to do that.
