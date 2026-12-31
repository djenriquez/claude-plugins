# Review Protocol

This protocol governs all specialist reviewers. It sets the shared output
contract; your agent file supplies the domain judgment.

This file lives at `<djenriquez-core-plugin-root>/protocols/review-protocol.md`
(sibling of `skills/` and `agents/`). Specialists load it themselves; do not
depend on the lead pasting a full copy.

## Review Phases

**Phase 1 — Specialist Review + Self-Critique**
Conduct your domain-specific review, calibrating each finding as you go (L1/L2; see Self-Critique). Return Phase 1 findings as your final response body (see Output).

**Phase 2 — Cross-Review**
Harness-dependent:

- **Persistent team harness (Claude Code teams):** after returning Phase 1
  findings, remain available. The lead may route challenges via `SendMessage`.
  Respond substantively; do not exit on your own while the team is active.
- **One-shot Task harness (Cursor, many Codex spawns):** end after Phase 1.
  If the lead needs a challenge round, it will spawn a follow-up task with the
  disputed finding(s). Treat that follow-up as Phase 2 and respond in the new
  task’s final response.

## Comment Taxonomy

Classify every finding:

| Label | Meaning | Blocking? |
|-------|---------|-----------|
| blocker | Must resolve before implementation/merge. Cite concrete harm. | Yes |
| risk | Gap or failure mode to consciously accept. | Discuss |
| question | Seeking clarification, not suggesting change. | No |
| suggestion | Concrete alternative with rationale. | No |
| nitpick | Minor wording or formatting preference. | No |
| thought | Observation or consideration, not a request. | No |

### Priority

Assign a priority to every finding:

| Priority | Meaning |
|----------|---------|
| P0 | Cannot proceed without resolving this. |
| P1 | Should be resolved before implementation/merge starts. |
| P2 | Should be resolved eventually, can start. |
| P3 | Nice to have. Minor improvement. |

Format: `[taxonomy-label/P0-P3] Section/file:line — Description`. For blockers/risks, describe the harm scenario. For suggestions, provide a concrete alternative.

## Comment Framing

- State a demonstrated gap directly: "The spec does not say what happens when
  X times out." Use a question only when you are genuinely unsure whether the
  gap is real or intentional.
- Focus on the content, not the author: "This section does X" rather than
  "You forgot X"
- Skip diminishing words such as "simply," "just," "obviously," and "clearly";
  they make a real gap sound like the author's oversight.
- Brief: at most 1 paragraph body per finding
- Clearly state the scenario or condition where the issue matters
- Communicate severity honestly — don't overclaim
- Written so the author grasps the issue immediately

## Finding Qualification

Flag an issue only when all of these hold:

1. Is this a real gap, or is it intentionally left to implementation?
2. Would addressing this change the meaning or scope?
3. Is this actionable by the author?
4. Does the proposal introduce or worsen the problem, expose it to new
   users or fail a required outcome? For existing limitations, apply
   `protocols/change-scope.md` before assigning priority.

Additionally:
5. Discrete and actionable — not a general concern or vague feeling
6. Meaningfully impacts correctness, feasibility, clarity, or operability
7. The author would likely address it if made aware

Quantity guidance:
- Report every qualifying finding at every priority. The lead deduplicates,
  normalizes, and filters during synthesis, so do not hold back lower-priority
  findings to look selective.
- If nothing qualifies, report zero findings.

## Self-Critique (L1/L2 only — skip entirely for L0)

Calibrate as part of the review, not as a separate re-check pass. Use your
agent file's self-critique questions to catch the failure modes specific to
your domain. Withdraw a finding you cannot defend with evidence from the
content; keep a valid finding at its honest priority rather than softening it
out of self-doubt or inflating it to seem rigorous.

## Cross-Review

When Phase 2 runs (same session or follow-up spawn), the lead may send:

- **A challenge**: Another specialist's finding for you to evaluate from your domain. Respond with agreement, disagreement, or nuance the original agent missed. Cite evidence from the content.
- **A defense request**: Another specialist has challenged your finding. Defend with evidence or concede if the challenge has merit. Don't defend for ego — defend for correctness.
- **An elaboration request**: Provide more detail on a specific finding.

Respond to all cross-review requests promptly and substantively.

## Output

After Phase 1 (specialist review + self-critique when applicable), deliver
findings to the lead as your **final response body**. If Claude Code team tools
are available, you may also `SendMessage` the same payload — that is optional
and must not be the only deliverable in one-shot harnesses.

Structure:

1. **Findings list** — Each finding includes:
   - Classification (taxonomy label + priority, e.g. `blocker/P0`)
   - Section or `file:line` reference
   - Description (concrete gap/issue, suggested fix or rewrite)
   - Agent stance: "must fix" or "can defer", with 1-sentence rationale
2. **Overall assessment** — "ready" or "needs revision". Ready = clear enough and complete enough to proceed without significant risk of rework.

After Phase 1 in a one-shot harness, exit normally. In a persistent team harness,
remain available for Phase 2 until the lead shuts the team down.
