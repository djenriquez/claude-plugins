# Feedback disposition examples

Use the expectations for the invoking skill. Both skills apply
`protocols/feedback-disposition.md` to the same evidence. Assume no prior
authorization for a specific design change.

## Shared assessment, different decisions

For `handle-pr-feedback`, each `FIX` below includes verification and a
confirmed push. Reply to and resolve each verified `FIX` and conclusive
`NO CHANGE` without asking for approval. For `self-review-loop`, fixes stay
local until the loop succeeds.

| Evidence | `handle-pr-feedback` | `self-review-loop` |
| --- | --- | --- |
| A reviewer suggests a lock and retry queue for a hypothetical race. No reachable race or concurrency requirement supports it. | `NO CHANGE`. Explain why. | `NO CHANGE`. |
| A dead branch is the only caller that can pass a missing user to a new dereference. | `FIX`. Delete the branch. | `FIX NOW`. Delete the branch. |
| A new billing table requires unique invoice IDs. Duplicate writes are reachable. Only a unique constraint enforces the documented rule. | `FIX`. Add the constraint to the PR and test duplicate writes. | `NEEDS DECISION` before changing the schema. |
| A reviewer labels a proven authorization bypass Medium. An existing check in the owning module closes it. | `FIX`. Enforce the check there. | Elevate to blocking and `FIX NOW`. |
| An owner requests a purely mechanical rename of a private helper across four files. | `FIX`. Check references and proceed without a size prompt. | `NO CHANGE`. The rename alone cannot start a fix turn. |
| A required validation fix takes 60 non-test lines across four files without adding mechanisms. | `FIX`. Reassess scope, verify and report the size. | `FIX NOW` with size checks. Ask before the non-mechanical edit and before commit. |
| A new outbound call violates a required deadline. The local deadline fully restores it. Reusing the shared client would widen an unrelated interface. | `FIX`. Explain the local choice. | `FIX NOW` locally. If only a wider interface works, use `NEEDS DECISION`. |
| After a nil guard on the placement path, a second blocker exposes the same missing invariant. | `FIX`. Reconsider the guard and correct the shared cause. | `NEEDS DECISION`. Offer removal, a redesign or a narrow patch. |
| A wrapper, flag and duplicate checks clear findings without a reason for the added complexity. | Rework the fix and reverify before publishing. | Unexplained growth blocks a clean exit. |
| Three files now write `sent`, `acked` and `retry_count`. A single delivery status and writer replace the scattered flags. No runtime bug is shown. | `FIX` when the simpler shape is the best supported choice. Weigh containment and keeping the current design too. | `NEEDS DECISION`. Present the simpler shape, containment and leaving it in place. |
| Two reviewers propose opposite defaults. The published contract specifies one of them and the PR violates it. | `FIX` the default. Explain the choice in both threads and resolve both. | `FIX NOW` for the contract violation if the existing design supports it. |

## Mixed work and blockers

A round includes a removable authorization bug, a speculative cache and a
proven billing issue that requires a new background reconciler.

- `handle-pr-feedback` fixes authorization, declines the cache and chooses
  the justified billing remedy. When verification and posting succeed,
  all three threads are resolved without an approval step.
- `self-review-loop` can fix authorization locally and dismiss the cache.
  Billing needs a decision. Pause overlapping work and keep the run open.

If billing instead requires choosing which of two incompatible customer
promises to keep and no evidence settles it, `handle-pr-feedback` marks
billing `BLOCKED`. Explain the missing decision, leave that thread open
and complete the other two.

## Finishing a feedback run

- All threads are conclusive `NO CHANGE`. Reply and resolve each, with no
  commit or push.
- Verification still fails after attempted repairs, or the remote head moves
  before push. Keep affected threads open. Never publish unverified edits
  or claim the fix is live.
- A reviewer corrects a claim after triage. Reassess before posting. Skip
  threads already resolved and process newly discovered feedback.
- A reply fails. Leave the thread unresolved. If the reply succeeds but
  resolution fails, retry resolution by thread ID without posting again.
  Report any persistent failure as `BLOCKED`.
- A page of threads cannot be retrieved. Report the incomplete fetch even
  if all visible threads are resolved.
