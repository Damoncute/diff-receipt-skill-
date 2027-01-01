---
name: diff-receipt
description: Turn a finished coding change into a one-page receipt: files touched, lines added/removed, and the exact test command with its result. Use after completing a change, before reporting done.
---

# Diff Receipt

One job: prove what changed, in numbers a person can check in ten seconds.

## Steps

1. Run `python3 scripts/receipt.py --test-cmd "<the test command you ran>"`
   from the repository root. It reads `git diff --stat` and
   `git status --porcelain` itself; do not paste numbers from memory.
2. Paste the script's output verbatim into your final report. Do not
   round, summarise, or drop the "untracked" line.
3. If the script prints `tests: NOT RUN`, say so plainly and run the
   tests before claiming the change is done.

## Rules

- Never invent a file count or a test result; the receipt is only as
  good as the commands behind it.
- The receipt covers the working tree only. Committed work needs
  `--base <ref>` so the diff is measured against that ref.
