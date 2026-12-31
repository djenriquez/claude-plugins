---
name: spec-review
description: "Reviews a spec with risk-scaled specialist agents, deduplicates findings, and returns a binary APPROVED / REVISIONS NEEDED verdict."
argument-hint: "[file path, #N (GitHub issue/PR), URL, 'staged', or omit for conversation context]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Glob
  - Grep
  - Agent
  - Task
  - TeamCreate
  - TeamDelete
  - TaskCreate
  - TaskUpdate
  - TaskList
  - TaskGet
  - SendMessage
  - WebSearch
  - WebFetch
  - ToolSearch
mcpServers:
  - codex
---

# Spec Review

Review `$ARGUMENTS`. Ask if missing and conversation has no spec.

Plugin root = directory with `.claude-plugin/`, `skills/`, `references/`,
`protocols/`, `agents/` as siblings. Unqualified `references/` / `protocols/` /
`agents/` mean that root — not `skills/spec-review/`.

Before spawn, load `references/harness-adapters.md` and
`protocols/review-protocol.md` (single source for taxonomy, qualification,
cross-review, output).

## Invariants

- Scale depth to risk; fewest specialists that cover it.
- Pass paths + section anchors — not large pasted specs/diffs.
- Specialists load `review-protocol.md` and their `agents/<name>.md`.
- End completed reviews with `APPROVED` or `REVISIONS NEEDED`.
- Always report debate status (including explicit skip reason).
- Spec is not implementation: require constraints, not every detail. Prefer
  few high-signal findings. Explicitly bounded deferrals are not completeness
  gaps.

## Flow

1. **Gather** — Identify the spec and how every reviewer can read it. For
   `staged`, use `references/review-targets.md` to read the full indexed spec.
   For `#N` or a URL, distinguish an issue or PR body from a spec file in
   the PR. Read files at the PR head per `references/github-pr-workflow.md`.
   For conversation text or sources a specialist cannot access, pass the
   relevant sections as labeled data with their anchors. If the intended
   spec is ambiguous, ask before spawning. For modeled behavior or
   verification claims, pass the relevant model paths and evidence at
   that same revision to the completeness reviewer.
2. **Risk** — `L0` narrow clarification; `L1` feature/API/meaningful choices;
   `L2` architecture, new module/service, public API, data model, security,
   production reliability, cross-team.
3. **Select** — Always consider clarity + completeness. Add product,
   feasibility, api, operations, scope, complexity, structure only when the
   risk warrants. `L0`: clarity+completeness unless another domain is obvious.
   `L2`: all *relevant* specialists, not every specialist.
   For changes to customer workflows, feature activation, deployment or
   recovery, assign `references/operational-review.md` to the operations
   reviewer if selected, otherwise to completeness. Apply it once, including
   on narrow changes.
4. **Spawn** — Each prompt: risk lane, repo + resolved spec source, section anchors,
   load protocol + agent file, return Phase 1 findings as final body. Parallel
   when supported. Retry a failed reviewer once. If a required reviewer or
   their source remains unavailable, report incomplete coverage and stop
   without a verdict.
5. **Cross-review** — Skip `L0`. For `L1`/`L2`, one challenge round on
   contradictions, high-severity needs second view, or clear ownership
   mismatches. Lead arbitrates. Harness follow-up patterns live in
   `harness-adapters.md`.
6. **Debate** — Load `protocols/mcp-debate.md` only for judgment-sensitive `L2`,
   Critical disagreement, or suspected high-severity miss/FP. Otherwise skip
   and state why.
7. **Synthesize** — For findings about existing behavior, apply
   `protocols/change-scope.md` before ranking. Deduplicate and map the
   protocol's labels to tiers. Use Critical for blockers, High for other
   P0/P1 findings, Medium for P2 and Low for P3, nitpicks and thoughts.
   Omit empty tiers. Lead with what the proposal changes and
   the practical consequence of the most important unresolved choice, if
   any. Apply `skills/humanizer/SKILL.md` in `digest` mode inline. Preserve
   the findings, priorities, evidence and verdict. Include the lane,
   specialists run or skipped, failures and debate status in the coverage
   line. End with exactly one verdict block:
   `## Verdict: APPROVED` when no Critical item remains, otherwise
   `## Verdict: REVISIONS NEEDED` naming each Critical item and what must
   change. The verdict is binary because a spec is either ready to implement
   or it is not.
