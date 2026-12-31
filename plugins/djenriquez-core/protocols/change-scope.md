# Does this problem belong to the change?

When a concern involves existing behavior, settle scope before assigning
severity, deciding a verdict or choosing a fix. Ask what would happen to
the same caller under the same conditions without the change.

## Compare the two paths

Use the old side of the requested diff (`references/review-targets.md`).
For a PR or three-dot range, use its merge base, including in a stack.
Compare staged changes with HEAD and unstaged changes with the index.
For a proposal, compare current behavior and requirements with the proposed
contract. Trace the same trigger through failure and recovery on both sides.
Cite a focused test or the relevant paths. An unchanged helper can have a
new caller.

- **In scope.** The change causes or worsens the failure, exposes new
  callers, increases its likelihood or impact, removes a recovery path,
  or depends on a guarantee the existing system cannot meet. A stated
  goal to fix the defect also puts it in scope. Identify the difference
  and request the simplest correction that preserves the required behavior.
- **Independent.** The failure, exposure and recovery are unchanged and
  the change can meet its requirements while the defect remains. Keep
  it out of findings, severity, verdicts and fix turns, even when the
  underlying harm is serious.
- **Mixed.** Separate the new consequence from the existing defect.
  Address the new consequence here. A separate ticket cannot excuse a
  broken guarantee or justify silently weakening a requirement.

If the comparison is inconclusive, state what evidence is missing. Do not
assume either a regression or independence. Follow the calling workflow's
coverage and blocker rules.

## Track independent defects separately

For a confirmed independent defect worth tracking, suggest separate work.
When authorized to file tickets, search the project's tracker first. Reuse
a matching ticket or file one per distinct cause with baseline evidence,
impact and a regression test to add. Read-only reviewers leave filing to
the caller. Permission to publish a review or resolve threads does not
include creating tickets.

An independent ticket does not gate this PR. Existing required checks
still apply. Report any filing problem separately. In a review, use the
workflow's optional observations or omit the point. In a feedback reply,
explain the comparison and link the ticket when appropriate for that audience.
