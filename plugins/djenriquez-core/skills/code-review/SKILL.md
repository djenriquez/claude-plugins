---
name: code-review
description: "Runs a lean, risk-scaled code review: one generalist pass first, specialists only when triggered by evidence, and external debate only for high-risk escalation."
argument-hint: "[PR number or URL, branch name, <base>...<head> range, 'staged', 'unstaged', commit SHA, or file path]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Glob
  - Grep
  - Agent
  - AskUserQuestion
  - ToolSearch
mcpServers:
  - claude
  - codex
---

# Code Review

Review `$ARGUMENTS` or the local changes selected by `references/review-targets.md`.
Ask what to review if neither supplies a target.

Load `protocols/code-review-protocol.md` before writing findings. Load `references/github-pr-workflow.md` only for PR or branch review mechanics. Load `references/harness-adapters.md` only when spawning agents across harnesses.

## Principles

- Start with one strong generalist review.
- Add specialists only when the diff or generalist findings show a concrete risk signal.
- Do not paste large full diffs into every sub-agent prompt.
- Do not run external-model debate as a default phase.
- Reviewers report every finding that meets the evidence bar, at any severity. Selectivity comes from the evidence bar and synthesis, not from reviewers holding back lower-severity issues.

## Gather Target

Load `references/review-targets.md` from the plugin root. Keep the checkout
untouched. When a caller supplies a range with PR context, use that range
even when local commits differ from the hosted PR.

Collect:

- changed-file inventory
- line counts and file count
- PR description, linked issue, and checks when available
- relevant tests for changed production code
- existing models covering the changed behavior, including contracts
  unchanged or removed in the diff. For affected models or verification
  claims, have the generalist apply `references/formal-verification.md`
  at the reviewed revision in every risk lane.

For large targets, keep only the inventory and targeted diff commands in reviewer prompts.

## Classify Risk

- `L0`: docs/config/dependency bump, one-line fix, generated-only change, or established pattern with tiny blast radius.
- `L1`: new feature, refactor, API behavior change, shared code, production code with tests, or 3+ changed files.
- `L2`: auth, security, payments, PII, data model, migrations, public API, architecture boundary, 10+ files, or high production blast radius.

Oversized or mixed-concern PRs are reviewability risks. For >1000 changed lines, explicitly assess whether the change should be split.

## Run The Staged Review

### L0

Run one concise generalist review. Do not spawn a specialist team. Do not run debate.

### L1

Run one generalist review first. Then trigger at most two specialists when evidence warrants:

- `security`: auth, authorization, secrets, user input, network, deserialization, crypto, PII
- `performance`: database queries, hot loops, caching, network calls, unbounded memory or I/O
- `testing`: production code with weak/missing tests, bug fix without regression coverage, flaky-looking tests
- `architecture`: new modules, dependency direction changes, package boundaries, public API shape
- `maintainability`: new abstractions, complex control flow, broad refactors, naming/domain clarity
- `state-machines`: the diff adds or changes a lifecycle, status field, flag cluster, retry or cancellation flow, or persisted/restored state. Load `references/state-machines.md`; the specialist checks each changed lifecycle against its hard triggers and gives it a disposition. `ACT`, `CONTAIN`, and `DELETE` entries that meet the review bar are findings, anchored at the changed line that introduces or exposes them with the encoding sites in the body; `ACCEPT` entries are not findings. An `ACT` entry for a machine the diff introduces or worsens is `High` even without a bug, on the evidence the protocol's State-Machine Findings section names

If no trigger is present and the generalist pass is strong, synthesize immediately.

### L2

Run the generalist pass, then select the minimal specialist set needed for the risk. Cap specialists at four unless the user explicitly asks for a heavy review. Prefer security, correctness, testing, and architecture for high-risk changes.

### Operational impact (every lane)

If a change affects customer workflows, shared resources, feature activation,
deployment or recovery, have the generalist apply
`references/operational-review.md` during the first pass. Trace the procedure
at the reviewed revision, including what someone can enable in an
intermediate PR. Include small configuration and runbook changes. Look
for unnecessary coordination in the code itself, even when deployment
files are unchanged. Request simplification when the evidence meets
the operational complexity rule in the review protocol.

### State question (every lane)

The generalist pass asks one question of any diff that touches state: does a new or changed field or flag's meaning change over time without the change naming its machine — named states, a guard or single mutator, a fallback for unknown values? In L0 the generalist answers it in its own pass against `references/state-machines.md` and spawns nothing. In L1 and L2 a yes is the `state-machines` trigger, even when the rest of the diff is small.

If a consequential guarantee depends on ordering or partial failure,
identify the specific property worth checking with `/formal-verify`. Keep
reviewers read-only. When the user requests verification, the lead runs
`/formal-verify` separately on the same revision and traces counterexamples
back to the diff. Otherwise suggest the check without making a missing
model a finding.

## Reviewer Prompts

Give every reviewer:

- repo path and review target
- risk lane
- changed-file inventory
- relevant PR/issue context
- `protocols/code-review-protocol.md`
- targeted diff, read and search commands from the selected row of
  `references/review-targets.md`

Only include full diff text for small targets. For large targets, require reviewers to state which files and call sites they inspected.

## Optional Debate

Load `protocols/mcp-debate.md` only when one of these is true:

- a Critical/High finding is plausible but uncertain
- specialists disagree on a blocking finding
- the review is `L2` and the final verdict depends on judgment

Use debate to falsify or strengthen findings, not to generate a second full review. Ask one run/skip checkpoint before external-model calls.

## Synthesize

Deduplicate findings, normalize severity with `protocols/code-review-protocol.md`, and remove weak or speculative comments. Include coverage, triggered specialists, skipped specialists, and debate status when relevant.

Before presenting, load `skills/humanizer/SKILL.md` and apply its
`review-comment` Process inline to the findings and synthesis. Keep this
review's sections, anchors, severity, and verdict; the GitHub comment wrapper
belongs to `publish-review`. Edit wording without adding findings or removing
the evidence and conditions that support them.

If the target or a required part of the diff could not be read, identify
the missing coverage and stop without a verdict. End a completed review
with `## Verdict: APPROVE` or `## Verdict: REQUEST CHANGES`.
