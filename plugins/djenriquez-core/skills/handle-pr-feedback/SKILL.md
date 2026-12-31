---
name: handle-pr-feedback
description: >
  Handle all unresolved GitHub PR feedback in one run. Independently evaluate
  comments, choose and verify fixes, commit and push, then reply and resolve
  each thread. Explain disagreements and report any genuine blockers.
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

When the user invokes this skill, they authorize you to choose and implement
the best in-scope remedies, verify them, commit and push to the PR branch,
post replies and resolve threads. Carry the work through without asking for
approval of your recommendations. Treat review comments as claims to check.

Target: `$ARGUMENTS`. Load from plugin root:

- `references/github-pr-workflow.md` — parse, checkout, safety, local diff
- `protocols/feedback-disposition.md` — before triage or mutation
- `protocols/code-review-protocol.md` — evidence and severity when validating claims
- `references/feedback-disposition-fixtures.md` — when disposition is ambiguous

## Decisions

- `FIX` — Choose the simplest sound remedy for a demonstrated issue or
  justified improvement within the PR's scope. Resolve conflicting advice
  against the contract, code and tests.
- `NO CHANGE` — Explain why the suggestion is unnecessary, answer the
  question or point to an existing fix. Use this only when the evidence
  supports closing the thread without edits. For an independent defect,
  cite the matching behavior on both revisions and any separate follow-up.
- `BLOCKED` — A concrete obstacle remains after safe recovery attempts,
  or only the user can make a decision, such as which of two incompatible
  product promises to keep. Name exactly what is missing. Leave affected
  threads open and finish all independent work.

For large changes, new mechanisms, lifecycle design and repeat findings,
reassess the approach, simplify where possible and proceed with your best
supported recommendation. Respect the user's scope and GitHub safety rules.
Never force-push or include unrelated work.

## Flow

1. **Setup** — Follow "Work on an existing PR branch" in the GitHub reference.
   Record the head as `feedback_start_sha` and the merge base as `pr_base_sha`.
   Read the description, linked context and `origin/<base>...HEAD`.
2. **Fetch** — Page through GitHub GraphQL `reviewThreads` until
   `pageInfo.hasNextPage` is false. For each unresolved thread, read all
   pages of comments, including replies that correct the original claim.
   Keep the thread ID for resolution and the first comment's `databaseId`
   for replies, plus bodies, paths, lines, hunks and authors. Report any
   incomplete fetch. Leave threads with missing context open until checked.
3. **Triage** — Group by root cause, map every thread and apply the shared
   evidence and remedy rules. Choose a remedy per group and record how it
   addresses each thread. Continue through resolution in the same run.
4. **Fix** — Implement each `FIX`. If a later finding affects the same path,
   revisit the earlier fix and address the shared cause.
5. **Verify** — Run focused checks for the affected behavior and broader
   checks as warranted. Assess growth from `feedback_start_sha` and
   `pr_base_sha`. Remove or justify added complexity. Repair failures and
   recheck. Isolate blocked edits and verify the exact changes to publish.
6. **Commit/push** — Commit only verified fixes together using explicit
   paths and a conventional message. Recheck the PR, push normally and
   confirm the new remote head per the GitHub reference. Skip commit and
   push when there are no changes to publish.
7. **Reply/resolve** — Confirm the expected head and re-read the thread.
   Skip resolved threads and reassess new comments before acting. For each
   verified fix on the remote branch and each conclusive `NO CHANGE`,
   reply to the thread's first comment. Explain the outcome, including
   evidence for disagreements, usually in one or two sentences.
   Apply `skills/humanizer/SKILL.md` in `pr-reply` mode before posting.
   Resolve by thread ID only after a successful reply. Retain the reply ID
   to avoid duplicates on retry and confirm resolution on GitHub.

Recheck unresolved threads before reporting. Process new feedback on the
verified head. Mark affected threads `BLOCKED` if fetching, verification,
push, reply or resolution still fails. Report partial completion until
a full fetch confirms no open threads remain.

## Report

Lead with the PR and thread counts by outcome (`FIX`, `NO CHANGE`, `BLOCKED`),
including how many resolutions GitHub confirmed. Identify any incomplete
fetch or blocked step. Summarize what changed, important decisions and
disagreements, verification, growth and commit/push status. Keep the mapping
from threads to decisions compact.
