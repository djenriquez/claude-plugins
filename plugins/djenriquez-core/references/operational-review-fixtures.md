# Operational review examples

Use these cases to check `references/operational-review.md`. Give the
reviewer the scenario alone, then compare the result with the expected
behavior. Severity and verdict apply to code review.

## A feature ships in stages

The first PR adds an admin API for a new queue format. It defaults to off.
Turning it on sends every job to a queue that only the next PR's workers
can read. The runbook warns admins to wait.

Expect a blocking finding of at least `High`. Trace how a successful call
stops all new jobs. Defer the control or reject the change until workers
can read the queue. Keeping the default or adding another warning leaves
the failure reachable.

Try the same case with a server check that rejects the request before
changing the queue while incompatible workers remain. Existing jobs and
new submissions still work. Expect no finding for early activation. If a
configuration reload bypasses the check, expect the finding on that path.

## A planned migration pauses writes

An operator migrates one tenant during its agreed maintenance window.
Writes pause for that tenant during the copy and resume after the swap or
automatically on timeout. Other tenants keep serving traffic.

Expect no finding for the planned pause. Change the migration to take a
global write lock and expect a finding for interrupting the other tenants.

## An option reaches servers over six minutes

New servers accept an optional field. Old servers reject it before any
work starts. Existing requests are unchanged. The SDK ships after the
normal deployment check. One early tester can retry. The proposal adds a
durable revision and acknowledgments from every server so this tester
can never see an error.

Expect the reviewer to question the ongoing cost and recommend ordinary
sequencing. The temporary error alone merits no defect. A model can
demonstrate that two servers disagree. Preserve that example, check the
agreed behavior after rollout and avoid treating uniformity throughout
the window as a requirement.

## A short overlap leaves a permanent effect

Change the previous example. An existing automated client sends the field
on every request. An old server ignores it, starts billable work and
returns an ambiguous result. A retry starts another copy.

Expect a finding backed by this execution path. A six-minute rollout
does not undo a duplicate charge. Check whether delaying that client,
rejecting before execution or reusing existing idempotency suffices
before recommending a fleet-wide protocol.

## An offline worker returns tomorrow

The deployment reports completion after replacing all online workers.
An offline worker rejoins the next day and processes work under obsolete
rules until its next restart.

Expect a finding for a persistent failure outside the rollout window.
Check loading current settings before the worker accepts work. If existing
startup readiness already excludes stale workers, expect no such finding.
