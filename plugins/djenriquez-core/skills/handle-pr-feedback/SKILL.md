---
name: handle-pr-feedback
description: "Reads unresolved GitHub PR feedback, independently validates and groups it by owning seam, applies ranked remove/simplify or seam fixes for proven issues, pauses design-expanding or same-seam stacked changes, verifies the result, and replies with a reasoned disposition."
argument-hint: "#N or N (PR number)"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Skill
  - WebSearch
  - WebFetch
---

# Handle PR Feedback

Process every unresolved review thread. Optimize for minimum correctness risk
and complexity, not comment closure. A comment is a claim to evaluate, not
authorization to change code.

Target: `$ARGUMENTS`. Load from plugin root:

- `references/github-pr-workflow.md` — parse, checkout, safety, local diff
- `protocols/feedback-disposition.md` — before triage or mutation
- `protocols/code-review-protocol.md` — when validating defect claims
- `references/feedback-disposition-fixtures.md` — when disposition is ambiguous

## Invariants

- Cluster by root cause/seam; map every original thread.
- Rank remedies: remove/simplify → owning seam → local patch.
- `NEEDS DECISION` pauses that cluster and any sharing seam/remedy/files.
  Independent `FIX NOW` / conclusive `NO CHANGE` on other seams may continue.
- Resolve only verified `FIX NOW` and conclusive `NO CHANGE`. Leave decision-
  gated threads unresolved.
- Never force-push, never claim a fix before it is on the branch, never modify
  unrelated files or absorb pre-existing dirty worktree changes.
- Humanizer `pr-reply` on every reply before posting.

## Flow

1. **Setup** — Follow "Work on an existing PR branch" in the GitHub reference.
   Record the head as `feedback_start_sha` and the merge base as `pr_base_sha`.
   Read the description, linked context and `origin/<base>...HEAD`.
2. **Fetch** — Page through GitHub GraphQL `reviewThreads` until
   `pageInfo.hasNextPage` is false. For each unresolved thread, read all
   pages of comments, including replies that correct the original claim.
   Keep the thread ID for resolution and the first comment's `databaseId`
   for replies, plus bodies, paths, lines, hunks and authors. Report any
   incomplete fetch. Stop as empty only after checking every page.
3. **Triage** — Disposition each cluster (`FIX NOW` / `NO CHANGE` /
   `NEEDS DECISION`). Show one line per independent disposition; full decision
   packet for gated clusters. Pause gated seams.
4. **Fix** — Independent `FIX NOW` only, ranked remedies. Tests only for
   load-bearing invariants at stable seams.
5. **Verify** — Focused checks for fixed invariants, then broader suite by
   risk. Inspect `git diff --numstat` from `feedback_start_sha` and
   `pr_base_sha`. Soft size → ask before commit; gated mechanism growth →
   reclassify `NEEDS DECISION` before commit/push.
6. **Commit/push** — When code changed, commit explicit paths once with a
   conventional message. Recheck the PR, push and confirm the new remote
   head per the GitHub reference. Skip commit and push for all-`NO CHANGE`.
7. **Reply/resolve** — Confirm the expected head and re-read the thread.
   Skip resolved threads and reassess new comments before acting. Apply
   `skills/humanizer/SKILL.md` in `pr-reply` mode to each reply. Reply to the
   first comment with the change or reason for no change,
   usually in one or two sentences; keep evidence needed to explain a
   disagreement. Resolve only after a successful reply and verified fix or
   conclusive no-change. If resolution fails, keep the reply ID to avoid
   duplicating it on retry. Leave gated threads untouched until the user decides.

Work through every step for every independent cluster before reporting. A
triage table or a fixed first cluster is progress, not the end of the run;
stop early only for a safety condition or when every remaining cluster waits on
a user decision.

## Report

Lead with any remaining `NEEDS DECISION` and what the fixes change for
people using or operating the system. Keep the PR identity, counts, mapping
of threads to clusters by disposition, verification, changes in size and
mechanisms, and commit and push status as supporting detail.
