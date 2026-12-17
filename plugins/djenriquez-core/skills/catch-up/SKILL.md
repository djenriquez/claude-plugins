---
name: catch-up
description: >
  Explain how behavior has evolved across commits or merged work in this
  repository. Use for a date, release, revision range or subsystem when someone
  wants to get current, especially assumptions they should retire.
argument-hint: "[since DATE or REF | last week | BASE..HEAD] [topic or path]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Read
  - Glob
  - Grep
  - AskUserQuestion
---

# Catch up

Explain the difference between what the reader knew then and what holds at
the end of the interval. Follow `references/understanding-changes.md` at the
plugin root. Use committed local history, read-only. Never fetch or switch
branches. State the branch or detached tip, resolved interval and any
relevant limits on local history. Exclude uncommitted work. Local HEAD
can include unpublished commits. For a request about merged work only,
use the requested integration branch or the local default-branch ref
and disclose its freshness.

## Resolve the interval

- Default to the last seven days ending at local HEAD, including for a topic
  alone. Interpret "last week" as the previous calendar week, Monday to
  Monday. Use local time, state date boundaries and honor a supplied zone.
- For "since REF" (including a release tag), use that commit as the baseline.
  For `BASE..HEAD`, use the named endpoints. Resolve refs with
  `git rev-parse --verify --end-of-options "$ref^{commit}"`. Check ancestry
  with `git merge-base --is-ancestor`. For divergent endpoints ask which
  history to follow. Don't silently substitute the merge base. If a version
  has no tag, use a unique matching release commit established by manifest
  history and name that evidence. Ask if several candidates remain.
- For dates, use the last first-parent commit strictly before each boundary
  on the chosen history. Use HEAD for an interval ending now. For example,
  use `git log --first-parent --format='%ct %H' "$tip"` and take the first
  row below the cutoff epoch. This counts a merged branch when it landed.
  If the interval starts before the root of complete history, compare
  against an empty tree. If it ends before the root, the interval is empty.
  For shallow or incomplete history, state the gap and ask for a usable
  ref if the baseline cannot be established. Never guess a missing release
  or substitute another window.

## Reconstruct what changed

Compare endpoint trees directly with `git diff --find-renames "$start" "$end"`
and inspect the first-parent history between them for context. Use historical file
reads at both endpoints. A topic can span moved paths, defaults, docs,
callers and tests. Follow those links before filtering by topic.

Group by capability across commits and PRs. Reconcile reversions, renames
and superseded work against the end tree. Omit transient changes unless they
left consequences such as a required migration. Distinguish repository state
from what an environment actually runs.

Lead with the changes that affect people most. When supported, say which
old assumption to retire, what now happens in the same situation and any
action that follows. Link the few relevant commits, PRs or paths as evidence.
Skip the commit diary. If the scoped comparison shows no meaningful change,
say so briefly. Keep unknowns and gaps visible.
