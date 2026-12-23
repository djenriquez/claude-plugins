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
