# Code Review Protocol

Use this for code review findings and synthesis. Keep specialist selection in the invoking skill.

## Review Bar

Only report a finding when all are true:

1. The issue was introduced or materially exposed by this change.
2. It identifies the exact changed contract or invariant and cites its source.
3. It demonstrates a reachable violating path, reproducer, failing verification, or why the path must be reachable. State-machine findings have their own evidence rule below.
4. It has concrete impact on correctness, security, operability, performance, maintainability, or reviewability.
5. It is actionable by the author.
6. It does not depend on guessing the author's intent.

Report every issue that meets this bar, whatever its severity; synthesis
normalizes and deduplicates. The bar filters on evidence, not importance, so
zero findings is the right result when nothing meets it.

Severity describes impact if the finding is true, not confidence in the evidence.
Do not raise severity to compensate for weak evidence.

Rate a design defect in code the change adds by the flaw, not by how rare its
trigger is: a rare trigger does not make the design cheaper to keep. When the
change breaks a contract or invariant that its own code, docs, or PR states,
or leaves a lifecycle transition unguarded into a state that is costly to
leave, the finding is at least `High` once its path is demonstrated. For
ordinary runtime bugs, likelihood still counts toward severity, and the review
bar above still drops speculative paths.

For operational findings, the changed procedure itself can establish a
regression. Cite the current behavior or ownership boundary, then show
what the proposed steps cost or disrupt even when followed correctly.
Check whether a safety constraint justifies that cost. A manual step
alone does not establish a defect.

When a supported way to enable a feature demonstrably causes an unintended
outage, rate it at least `High` even if the feature defaults to off. Show
the triggering action and which service stops working at this revision.
Exclude intentional, understood downtime within the planned scope.
A brief, recoverable rejection of a new option during deployment alone
does not establish an outage. Apply the rollout trade-off in
`references/operational-review.md` before requiring permanent coordination.

For performance findings, require a change-introduced unbounded or asymptotic
path, a measured regression, or a cited workload, service-level, or production
constraint. Do not report an existing bounded path or a small constant-factor
concern without that evidence. Once that evidence is there, today's small scale
does not lower the severity of a change-introduced asymptotic path.

Collapse symptoms at the same seam into one root-cause finding. Rank the
correction the way `protocols/feedback-disposition.md` ranks remedies: remove
or simplify, then fix at the owning seam, then a local patch. A runbook or
process step is not a correction for a code defect, because the defect stays
for every later reader and operator. For a design defect, when the smallest
code fix leaves the underlying design in place, also name the structural fix
and let the author choose.

## Severity

- `Critical`: must resolve before merge; concrete bug, security issue, data loss, broken contract, failing required verification, or unreviewable change.
- `High`: should resolve before merge or immediately after; likely user/operator impact or expensive-to-unwind design risk.
- `Medium`: valid improvement or test gap that can be deferred with conscious acceptance.
- `Low`: nit, small clarity issue, or non-blocking suggestion.

Normalize severity during synthesis. A finding's evidence matters more than the label a reviewer used.

## Verified invariants

A demonstrated regression against a binding verified invariant is a
broken contract. Rate it `Critical` and request changes. Apply the review
bar above and `references/formal-verification.md`. Cite the model property
and show how the changed behavior violates it under its assumptions.
Missing or possibly stale models alone do not affect the verdict.

## State-Machine Findings

One class of finding qualifies without a violating path. When the change
introduces an implicit state machine that meets a hard trigger in
`references/state-machines.md`, or adds flags, values, or writers to one that
already does, report it when you can show the simpler explicit shape. The
evidence is the encoding sites the change adds, the hard trigger met, and
what the explicit version removes (the reference's `ACT` entry). That stands
in for item 3 of the review bar. The other items still apply, so a machine
the change did not touch is not a finding.

Rate it `High`: the encoding gets more expensive to unwind with every reader
added after merge, which is the design risk `High` describes. The lifecycle
does not have to be buggy. A demonstrated defect in it is rated on its own
impact and may be `Critical`. `CONTAIN` and `DELETE` entries follow the
ordinary bar and severity rules.

## Observations

Do not present speculative concerns as findings. An unusually valuable point
that does not meet the review bar may appear under `## Observations` only when it
is labeled `No change requested`, has no severity, makes no file-line action
request, and does not affect the verdict. Downstream feedback workflows must not
treat observations as implied work.

## Context And Prompt Size

Follow the lead's resolved target for every read, including tests and callers.
See `references/review-targets.md` for commands by target.

For large diffs, pass changed-file inventory and targeted commands instead of pasting the full diff into every prompt. Inline full diffs only when they are small enough that duplication is cheaper than tool-driven exploration.

Specialists should inspect relevant neighboring files and tests, but should not wander into unrelated pre-existing code health issues.

## Output

Write findings as comments to the author. Name what fails and when in plain
behavioral terms—with a concrete scenario before internal symbol names when
that makes the failure clearer—explain the concrete consequence, and suggest
a correction when useful. Keep enough evidence to establish the issue; skip a
recap of the diff and repeated impact statements. The review bar guides the
analysis, not the vocabulary of the comment: name the actual check or function
instead of an abstract "owning seam" or "contract gap". Use established
technical terms where precise.

Final output for a completed review (the invoking skill handles incomplete coverage):

```markdown
## Summary
- **One-line assessment**: <what changes for whom and the main concern, if any>
- **Target**: <PR URL and reviewed base/head SHAs, or local target>
- **Risk lane**: L0/L1/L2
- **Coverage**: <what was inspected>

## Critical
**`path:line` - Title**
<issue, concrete harm, suggested fix>

## High
...

## Medium
...

## Low
...

## Observations
No change requested — <rare, non-actionable context worth preserving>

## Verdict: APPROVE
<brief rationale>
```

Omit empty severity and Observations sections. The verdict must be last and must be either `APPROVE` or `REQUEST CHANGES`.

Use `REQUEST CHANGES` when any unresolved Critical or High finding remains.
