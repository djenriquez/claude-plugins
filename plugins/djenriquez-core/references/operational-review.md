# Is this practical to operate?

A procedure can work exactly as designed and still impose an unreasonable
cost. Ask what a customer or operator has to do on a normal day once this
ships. Include behavior implied by the implementation, even when the diff
contains no deployment files.

## Walk through the change

- Establish today's procedure from the relevant controller, configuration,
  tests, runbook or stated requirements. Trace one realistic use or update
  at the intended scale. Identify who owns each affected resource, what
  access they have and who else loses capacity or service. Separate one-time
  migration work from work repeated per release, customer, node or request.
- Follow the ordinary path first. Where relevant, distinguish deploying
  code, staging settings and enabling the feature. Check what happens to
  existing users and workloads that never opted in. Compare the proposed
  steps with the platform's usual mechanism under the same constraints.
- Interrupt the most consequential step. Consider a mixed fleet, a failed
  update or the operator losing access halfway through. What keeps serving?
  How does the owner detect partial completion, stop, retry or roll back?
  Check who restores previous state and whether that can happen safely
  without the original operator. Account for irreversible changes.

If an existing procedure already fails, apply `protocols/change-scope.md`.
Check whether the proposal expands exposure or removes a recovery option.

## Is the risk limited to the rollout?

Prefer deployment order and existing operational controls when a brief
difference between versions has a bounded, understood and reversible
effect. Start with the ordinary rollout. A team can upgrade the servers,
verify the deployment and then publish the client or enable the feature.
A short-lived rejection of a new option can be acceptable.

- Identify who could actually hit the overlap and how often. Check when
  clients ship, existing traffic, automation, retries and published
  templates. A new option appearing in an API alone says little about
  adoption. Use the expected rollout duration and scope. State uncertainty
  when traffic or timing is unknown.
- Trace the effect through recovery. A retryable rejection before execution
  differs from a successful call that runs twice, changes billing, bypasses
  authorization or persists incompatible data. Check service commitments,
  existing users and other tenants. A short rollout can cause lasting harm.
- Explain how the owner sees completion, stops a stalled change and restores
  service. Consider a disconnected worker returning after the window. Treat
  stale behavior that can recur in ordinary operation as a separate risk.

Before proposing permanent coordination, compare the credible remaining
harm with the cost of maintaining the extra state, failure paths, tests
and rollback logic. Explain why ordinary ordering, readiness checks, a
local rejection or an agreed maintenance window falls short. Use the
smallest safeguard that covers the demonstrated harm.

In review, inspect the mechanisms already in the proposal. For example,
trace who must maintain a new revision table, retry loop or rollback path
after the rollout ends. If a simpler approach preserves the required
behavior and removes a concrete burden, report a finding and ask the
author to remove or simplify the mechanism. Name what can go, what stays
and why. A brief error can be acceptable while the code added to prevent
it warrants a change.

## Can someone enable this safely today?

Each PR in a stack must be safe to deploy and operate on its own. Trace
every supported way to activate the feature at this revision, including
admin APIs, related settings and configuration restored on restart. Check
mixed versions and rollback. A later PR cannot protect today's deployment.

If activation would cause an unintended outage, make it impossible in that
state. Defer exposing the control or have the system reject unsafe requests
before changing live state. Defaults, UI visibility and runbook warnings
cannot protect a callable API. Check that a rejected attempt leaves normal
traffic working and that operators can still disable the feature.

Allow intentional downtime when the people running the operation understand
the impact. For example, a migration may deliberately pause writes for one
tenant until a copy finishes. Check who expects the pause, what bounds it
and how writes resume. If other tenants also lose writes, flag that wider
impact. A warning about an outage alone doesn't establish intent.

## Judge the trade-off

Question a routine operation that requires elevated access to customer
resources, synchronized upgrades, repeated manual work or a broad outage.
Look for a concrete constraint that justifies the cost. Compare a narrower
alternative on safety, disruption, required privileges and recovery. Check
what the platform already handles before proposing new automation.

For example, a routine DaemonSet update might tell an operator to cordon
every customer node, update the agent and uncordon the nodes. Find out why
the normal rolling update cannot meet the safety requirement. Trace the
effect on unrelated scheduling if the update stops after cordoning. Even
on success, a blanket uncordon can undo a customer's prior maintenance
decision. If isolation really is required, check for a bounded rollout
that preserves prior state and recovers after interruption. A justified
maintenance window with those safeguards can be reasonable.

## Act on the evidence

During design or implementation, prefer the simplest approach that meets
the requirement and keeps routine work within the owner's control. Record
material trade-offs and a way to test recovery. Flag unresolved choices
before committing to the design.

In review, apply the caller's evidence and severity rules. Cite the changed
step or code that requires it, the affected actor, the reachable consequence
and the smallest practical correction. A documented happy path can itself
demonstrate the harm. When the design causes the burden, address the design
before asking for more instructions. Missing context alone, a preference
for automation or a hypothetical worst case does not establish a defect.
