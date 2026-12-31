# Feedback Disposition Protocol

Assess the evidence, rank remedies and check complexity before changing code.
The calling skill decides who chooses the remedy, which outcomes to report
and when to pause. Use its rules throughout, including before commit.

## Evaluate the concern

Apply `protocols/change-scope.md` to possible pre-existing defects before
normalizing severity. For an independent defect, use `NO CHANGE` on the PR
and handle any ticket separately. In a mixed thread, decide the part the
change owns and explain both parts in the reply.

Group by root cause. Map every original thread or finding to its group and
identify the owning seam (the module, API or lifecycle boundary where the
invariant should hold). Track three questions separately.

- **Severity** — What happens if the concern is true? Normalize the impact
  independently of the reviewer's label.
- **Evidence** — Which contract, specification, test or explicit owner
  decision applies? Identify a reachable path, reproducer, failed check or
  reason the path must be reachable.
- **Change cost** — Which mechanisms would each remedy add, widen or remove?

Check the surrounding code and contrary evidence. A change that introduces
or materially exposes a contract violation, regression or material security,
data-loss or operability risk warrants a fix even when the fix is expensive.
An explicit owner request for a local, contract-neutral simplification can
also be worthwhile. Keep that separate from blocking defects.

Decline false, speculative, unrelated, subjective or superseded concerns
and optional improvements whose benefit does not justify their cost.
If essential evidence is inaccessible, report the gap. A complicated
proposed fix gives a speculative claim no extra weight.

An implicit state machine can qualify without a demonstrated bug. Apply
`protocols/code-review-protocol.md` (State-Machine Findings). Require both
a hard trigger introduced or worsened by the change and a simpler explicit
shape that names what it removes. Compare that shape, a `CONTAIN` guard and
leaving the design in place. Evaluate any demonstrated defect separately.

## Rank the remedy

Record the choice for each actionable group, in order of preference.

1. **Remove or simplify** existing code so the invariant holds without a
   new branch, helper, flag, wrapper or cache.
2. **Fix at the owning seam** even if it spans more than the cited lines.
3. **Local patch** only when the first two remedies are infeasible or add
   unjustified complexity. Explain why the local fix restores the contract.

Reconsider the approach if a fix only adds defensive branches, duplicated
validation or adapters around a flawed design. Include reshaping or reverting
the approach among the alternatives.

When a remedy changes customer workflows, feature activation, deployment
or recovery, compare its operational cost with the alternatives using
`references/operational-review.md` before choosing the fix.

## Assess complexity

Assess the proposed remedy before editing and the actual changes before
commit. Identify additions or expansions of these mechanisms.

- source API, schema or generated-code contracts
- indexes, migrations or the generation pipeline
- public or internal interfaces
- locks, transactions, concurrency or ordering guarantees
- retries, background work, recovery protocols, caches or persistent state
- dynamic queries or batching
- control flow spanning multiple components
- a new lifecycle or more flags, counters or string values encoding one
  outside its owning seam (see `references/state-machines.md`)

Count generated output separately. Regenerating files for an existing
contract does not itself expand a mechanism. Assess changes to the source
contract and generation pipeline directly.

Flag large remedies (roughly more than 50 non-test lines or more than three
production files) and distinguish demonstrably mechanical edits such as
renames, import fixes and regeneration. Size alone says little about design
risk. Assess the whole remedy even when split across commits.

Track where each fix lands during the run. A later blocking finding on a
previously fixed path calls for reconsidering the earlier fix and the
underlying approach before another patch. Compare removing or simplifying
the first fix, reshaping the owning seam and a narrowly scoped local fix.
The same seam includes a shared module boundary, API, lifecycle hook or
control-flow path. When unsure, treat overlapping production files or
caller/callee pairs as the same seam.

## Tests and performance

Treat missing coverage as actionable only for a load-bearing invariant
without coverage at a stable seam. Test observable behavior. Avoid mirroring
incidental branches or adding production mechanisms just to enable a test.

Require evidence for a performance fix. Look for a change-introduced unbounded
or asymptotic path, a measured regression from a benchmark, profile or query
plan, or a violated workload, service-level or production constraint. Leave
existing bounded behavior and small constant-factor costs alone without
such evidence.

## Report change growth

Before committing, report additions and deletions for both the current
operation and the total PR. Use `git diff --numstat <start-sha>` and
`git diff --numstat <pr-base-sha>` with the merge base recorded at setup.
These include tracked edits and staged files. Stage new files by explicit
path or count them separately.

Split each range into production, tests, migrations and schema, generated
artifacts and documentation. Use repository conventions and count ambiguous
paths as production. List mechanisms added, widened and removed in each range.
Distinguish complexity the fixes introduce from what the PR already contains.
Justify each addition against the required invariant and simpler alternatives.
Fewer lines or cleared findings alone cannot establish that a fix is sound.

Keep one line per group with the remedy and reason. Preserve the mapping back
to each thread or finding. For examples by workflow, see
`references/feedback-disposition-fixtures.md`.
