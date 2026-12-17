---
name: simulate
description: >
  Build a private, offline interactive simulation from a PR, spec, or subsystem
  to let a reader vary inputs and compare what happens. Use for behavior,
  failure or recovery scenarios. Use interactive-review to explore architecture.
argument-hint: "[PR, file, local change or subsystem] [scenario or inputs to vary]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Bash(python3:*)
  - Read
  - Glob
  - Grep
  - AskUserQuestion
---

# Simulate

Use `$ARGUMENTS` or the source under discussion. Ask if missing. Load
`references/understanding-changes.md` at the plugin root. Keep the checkout
untouched. The only deliverable is a local HTML file. No server, uploads,
production calls, live customer data or credentials.

## Choose an experiment

Find a question a reader can answer by changing one input. Trace the
behavior at the selected revision. Choose a small set of meaningful values
on either side of a boundary, including a normal case and a surprise. Make
the first case a useful starting point. Use separate inputs when comparing
independent conditions. If the evidence supports no useful contrast, give
the explanation or missing evidence and stop.

Prefer observed outcomes from the actual implementation when a safe,
isolated, disposable test harness is available at that revision. Use synthetic
inputs, no network or secrets, and no writes to the project. Never run
untrusted PR or document code as part of a simulation. Otherwise derive a
model from the implementation, tests or spec. Label each case honestly.
For ambiguous behavior show what is unknown. Never interpolate unsampled
values. Preserve units, limits, assumptions and the reason the outcome
changes. Keep sensitive source content out of the file.

## Build and deliver

Load the skill-local `scenario.md`. Apply the digest pass to display text.
Use the bundled Python 3 builder there to render the cases. The page lets
readers change inputs, pin a baseline, and compare outcomes instantly.
Check the baseline and a contrasting case against their evidence. If a
browser is available, exercise the controls. Distinguish data validation
from browser checks.

Return a link to the local HTML file, the question to try first, the
observed or modeled scope and any limits. Keep the file local. The browser
uses captured cases and never runs the target. For follow-ups outside
those inputs, verify new cases and generate a new file.
