---
name: self-review-loop
description: "Iteratively reviews a PR with fresh read-only reviewers, applies only ranked design-quality fixes for demonstrated blockers, pauses same-seam or mechanism-expanding work for decisions, and pushes one final squashed commit only after a clean review without unexplained complexity growth."
argument-hint: "#N or N (PR number)"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(quint:*)
  - Bash(gh:*)
  - Bash(npm:*)
  - Bash(npx:*)
  - Bash(make:*)
  - Bash(pytest:*)
  - Bash(go:*)
  - Bash(cargo:*)
  - Bash(bundle:*)
  - Bash(dotnet:*)
  - Bash(mvn:*)
  - Bash(gradle:*)
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Agent
  - Skill
  - AskUserQuestion
  - ToolSearch
mcpServers:
  - claude
  - codex
---

# Self-Review Loop

Target: `$ARGUMENTS`. Ask if missing.

Load `references/github-pr-workflow.md` for PR/checkout/diff rules.
Load `protocols/feedback-disposition.md` before triage or mutation (fixtures when
ambiguous). Load `references/harness-adapters.md` only for cross-harness spawn.
Prefer lean `djenriquez-core:code-review`; direct fallback must follow the same
L0/L1/L2 policy. Optimize for a simpler correct design, not clearing findings
with sediment.

## Invariants

- Fresh, context-free, read-only reviewers on local
  `origin/<baseRefName>...HEAD` (plus full self-review delta after fixes).
- Success requires both: no unresolved Critical/High after severity
  normalization, and no unexplained mechanism growth from this run.
- Only demonstrated blockers drive edits. After evidence validation, concrete
  correctness, security, data-loss, broken-contract, or failing-verification
  issues are blocking regardless of Medium/Low label. Remaining Medium/Low and
  Observations do not create fix turns.
- A `High` state-machine finding with no demonstrated defect
  (`code-review-protocol.md`, State-Machine Findings) is `NEEDS DECISION`:
  present the simpler shape and pause that seam. The loop does not reshape a
  lifecycle on its own authority, and the run is not clean while the finding
  is open.
- Rank remedies before mutation: remove/simplify → owning seam → local patch.
- A fix turn does not introduce a new implicit state machine. A fix that
  adds a flag, counter, or status value whose meaning changes over time
  names its machine (see `references/state-machines.md`) or splits the
  field until it no longer needs one; an unnamed one counts as unexplained
  mechanism growth in the turn's account.
- `NEEDS DECISION` and same-seam second blockers pause that seam (and shared
  remedy/files). Independent `FIX NOW` on other seams may continue.
- Approach checkpoint over the self-review delta before the 2nd+ fix-mutation
  turn. Cap fix-mutation turns at 3 without explicit continue (hard cap 10
  review turns). Max turns, oscillation, same-seam escalation without a
  decision, unexplained mechanism growth, and final-review failure are blocked
  states — not success.
- Per-turn commits stay local. Publish one squashed self-review commit only.
  Never force-push. Debate-driven code changes need a final fresh review before
  push.

## Decisions during self-review

Apply these rules to the shared complexity assessment before editing and
again before each local commit. Running this loop grants no blanket approval
for design changes.

- Use `FIX NOW` for demonstrated blockers with a ranked remedy inside the
  current design. Use `NO CHANGE` for dismissed or non-blocking concerns.
- Use `NEEDS DECISION` for a change in approach or scope, adding or widening
  any mechanism listed in `protocols/feedback-disposition.md`, a second
  blocker on a fixed seam, or the lifecycle finding above. Pause affected
  and overlapping work. Explicit authorization for the specific change
  satisfies that decision.
- Present the impact, evidence, alternatives and costs. Include reshaping
  or reverting the approach when relevant. A repeated blocker needs an
  explicit choice before another local patch.
- For size alone, report and ask before editing unless the work is clearly
  mechanical. Keep the pre-commit size check in the loop below.

## Setup

Follow "Work on an existing PR branch" in `references/github-pr-workflow.md`.
Record the initial PR head as `review_base_sha`, the merge base as `pr_base_sha`, refs,
changed-file inventory, empty `fixed_seams`, `fix_mutation_turns=0`, and the
detected verification command (or `no test suite detected`).

## Loop

Each turn:

1. **Review** — Record the local head SHA. Give a fresh reviewer the exact SHA range for
   `origin/<base>...HEAD` and the inventory. Pass the PR number only for
   context. After fixes also inspect `git diff "$review_base_sha"...HEAD`.
   In direct fallback, have the generalist apply
   `references/operational-review.md` when customer workflows, feature
   activation, deployment or recovery change, including as a result of a fix.
   A missing verdict, incomplete review or mismatched range counts as a
   failed review. Keep Observations separate from findings.
2. **Triage** — Revalidate blockers via `code-review-protocol.md` and
   `feedback-disposition.md`. Exclude independent baseline defects before
   escalating severity or counting a repeated finding. Cluster by root
   cause/seam → `FIX NOW` / `NO CHANGE` / `NEEDS DECISION`. Another blocker
   on a previously fixed seam requires `NEEDS DECISION`. Present decision
   packets for gated clusters and pause those seams.
3. **Checkpoint** — Before 2nd+ mutation: would reshape/revert beat another
   patch? If yes, stop gated. If already 3 fix turns, ask before more.
4. **Mutate** — Independent `FIX NOW` only, ranked remedies. Optional Go/
   structure refs when those surfaces change. Verify; fix turn-caused failures
   without evading seam/complexity rules. For fixes affecting modeled
   behavior, apply `references/formal-verification.md` and rerun the
   affected model checks alongside implementation tests. Report any
   missing coverage. A demonstrated violation remains blocking and
   corrections follow the existing decision and turn limits.
5. **Account** — Report growth/mechanisms for turn, self-review run, and total
   PR, including any new state encoding a fix introduced and the machine it
   names. Gated mechanism growth → `NEEDS DECISION` before commit. Soft size →
   report and ask. Local commit; update `fixed_seams` and
   `fix_mutation_turns`.

A turn's account is a progress note, not a stopping point. Start the next
turn in the same response unless the run reached success, a blocked state, or
a decision only the user can make. Ending on a summary that announces the next
turn, or pausing because a turn felt long, leaves the loop half-run.

Retry a failed review path once; then fall back to direct fresh review; two
direct failures → blocked. After turn 2, stop on oscillation (undoing prior
fixes or growing mechanisms on the same seams).

## Optional debate

After a clean main loop, consider `protocols/mcp-debate.md` only for high-risk/
security PRs, disputed skipped blockers, or judgment-sensitive merge calls. Ask
run/skip first. Disposition any debate finding before code changes; if code
changes, one more fresh review before push.

## Squash and push

Require a clean review (including any required post-debate review), explained
growth and a clean tree at the reviewed head. Recheck the remote PR against
the revisions recorded at setup. If `review_base_sha..HEAD` is empty, finish
without a commit or push. Otherwise prove it contains only this run's commits.
Save the reviewed tree ID with `git rev-parse 'HEAD^{tree}'`. Squash multiple
commits with a soft reset to `review_base_sha` and one commit. Push normally
only if the parent is `review_base_sha` and the tree still matches. Changed
content requires verification and another fresh review. Never force-push
or rebase after the final review.

## Summary

Lead with the outcome and any decision that still needs the user. When
fixes change what someone can expect or must operate, explain that change.
Report PR identity, stop reason, turns, review path, dispositions, affected
code and remedies, checkpoint outcome when relevant, verification, growth
and mechanisms, debate status, and push or blocked reason.
