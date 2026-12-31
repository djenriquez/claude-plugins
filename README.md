# djenriquez agent plugins

Understand the software your agents build. Start with what changes for
people, then explore the decisions, evidence or code as needed.

`djenriquez-core` by [@djenriquez](https://github.com/djenriquez) runs in
Claude Code and Codex. Cursor reads the same `SKILL.md` files.

| What do you want to know? | Start here |
| --- | --- |
| What changes in this PR? | [`/pr-brief`](#pr-brief) |
| What will we have to support? | [`/decision-brief`](#decision-brief) |
| Could I answer a customer's question? | [`/teach-back`](#teach-back) |
| What happens if I change an input? | [`/simulate`](#simulate) |
| What will a routine update or rollback cost? | [`/operational-review`](#operational-review) |
| Can a race or retry break a guarantee? | [`/formal-verify`](#formal-verify) |
| What assumptions have gone stale? | [`/catch-up`](#catch-up) |
| How do the parts fit together? | [`/interactive-review`](#interactive-review) or [`/lecture-video`](#lecture-video) |
| Which points should we review together? | [`/guided-review`](#guided-review) |

## Installation

### Claude Code

```
/plugin marketplace add djenriquez/claude-plugins
/plugin install djenriquez-core
```

### Codex

From the root of this checkout, register the local marketplace and install
the plugin.

```sh
codex plugin marketplace add .
codex plugin add djenriquez-core@djenriquez-plugins
```

The [marketplace entry](.agents/plugins/marketplace.json) points to
[`plugins/djenriquez-core`](plugins/djenriquez-core).

## Skills

Examples use slash commands. In Codex, use the installed skill name,
such as `$djenriquez-core:pr-brief`.

Read-only PR workflows use the requested repository and revision without
switching branches. Use a full PR URL to identify another repository. For
local reviews, a `base...head` range includes any unpushed commits at its
head. A staged review reads files from the Git index, even when the working
copy has newer edits.

### /pr-brief

Get a short explanation of a PR, including who is affected, what used to
happen and what might surprise them. The skill checks the diff and surrounding
code, answers follow-ups at the same revision and leaves the PR untouched.
It skips background review. Omit the PR to use the current branch's open PR.

```
/pr-brief #42
/pr-brief #42 --audience customer-support
/pr-brief https://github.com/djenriquez/claude-plugins/pull/45 --audience leadership
```

### /decision-brief

An independent read-only agent explains consequential commitments in order
of impact. For example, a seven-day deletion policy matters even when the
spec explicitly requires it. The brief distinguishes documented requirements,
implementation choices and unresolved questions when the distinction matters.
A change with no material consequences can get a one-sentence answer.

```
/decision-brief #42
/decision-brief staged
/decision-brief main...feature docs/specs/recovery.md
/decision-brief docs/specs/interactive-review.md
```

A spec alone describes a proposal. With a change, the spec supplies context.
Without a target, the skill tries the current branch's open PR, then local
changes. It needs a host that can run a fresh agent. It has no merge verdict.

**Upgrading from 0.28.0** — In saved prompts, replace `/audit-decisions` with
`/decision-brief`. For editing a brief, use `/humanizer digest`. The old
ledger format and its humanizer mode are gone.

### /teach-back

Practice one real-world question at a time. Predict what happens, then
compare your answer with the source. The next question adapts to your
answer. Use `--as` to rehearse stakeholder questions, or add `--faq` to get
prepared answers and a list of what the evidence leaves open.

```
/teach-back #42
/teach-back docs/specs/interactive-review.md --as customer
/teach-back authentication --as on-call-engineer --faq
```

### /simulate

Open a standalone local HTML file, change inputs and pin a case for
comparison. Each result identifies the evidence and whether the outcome
was observed in an isolated test, modeled from the source or left unknown.
The page works offline with captured cases. Unexplored combinations stay
unanswered. Python 3 builds the page in a temporary directory.

```
/simulate #42
/simulate docs/specs/interactive-review.md compare closing the tab with pressing Stop
```

### /catch-up

Find out which expectations to update across a release, time period or
subsystem. The skill compares committed local history and reconciles
superseded changes. By default it covers the last seven days through
local HEAD. It does not check deployment status.

```
/catch-up since yesterday
/catch-up since v1.2.0
/catch-up last week
/catch-up 4a0ce6e..86a6918 PR diagrams
/catch-up authentication
```

### /write-spec

Human-first design spec: plain-language narrative plus an implementation
appendix. Rewrites existing specs in place by default and flags conflicts
between requirements and current code. The handoff links the complete spec
and explains the outcome and open choices. Ask for the full text in chat
when needed.

```
/write-spec
/write-spec add retry logic to webhook delivery
/write-spec docs/specs/existing-verbose-spec.md
```

Structure lives in `references/spec-style.md`. Required `spec-narrative`
humanizer on the narrative layer only (inline by default).

### /operational-review

Walk through an ordinary change and an interrupted one before committing to
a design. The review checks who needs access, which customers lose service
or capacity, and how to recover. It compares the proposed procedure with a
less disruptive option under the same safety constraints.

For each PR in a stack, reviewers check whether anyone can enable a feature
that would cause an unintended outage. If so, the change needs to prevent
that activation. Planned downtime is acceptable when the people running
the operation understand its scope and how to restore service.

For mixed versions, the review checks who is likely to see the difference,
how long it lasts and whether any harm survives rollback. Prefer deploying
servers before releasing a new client when an early request can safely
retry. Permanent coordination needs a concrete risk that simpler controls
leave exposed, such as duplicate execution or a stale worker returning
after rollout.

Reviewers also flag unnecessary coordination already in a change, even
when it works. They identify the ongoing cost and request a specific
simplification that preserves the required behavior and recovery path.

```
/operational-review Can we update this node agent without pausing customer scheduling?
/operational-review #42
```

Spec authors, spec reviewers and code reviewers apply the same check when
a change affects how people use, deploy or recover the system. It runs
within the existing review, even for a one-line change to a runbook.

### /formal-verify

Check a design before writing code, even when it exists only in the
conversation. With no arguments, the skill uses the latest agreed design.
It saves a [Quint](https://quint.sh/docs) model and repeatable commands
in `formal-verification/<domain>/<concern>.qnt` in the target repository.
It updates existing models when possible and leaves them ready to check in.

```
/formal-verify
/formal-verify can a stale worker commit after reassignment?
/formal-verify docs/specs/webhook-delivery.md
/formal-verify staged
/formal-verify #42
```

In ordinary discussions the agent can suggest a check and wait for you to
request it. `/write-spec` runs verification when authoring a design that
changes modeled behavior or depends on event ordering or recovery for a
consequential guarantee. Reviews and audits inspect existing evidence
without creating models.

The skill seeks a proof for each property and reports the scope of any
weaker result. A reachable violation of a binding guarantee blocks the
affected design. If you explicitly accept a difference during rollout,
the original trace stays visible and the model checks the agreed limits.
You get the failing sequence and a proposed correction. The skill rechecks
in-scope fixes against the original guarantees. A model proof still leaves
the implementation to check.

For a runnable example, see [lease ownership](plugins/djenriquez-core/skills/formal-verify/examples/lease.qnt).
Its commands use the Quint CLI and Java for Apalache. You can reuse the
commands in CI later. The skill leaves CI configuration untouched.

### /humanizer

Shared writing rules (meaning first, behavior before symbols, fewer ideas,
verified evidence) and plain-language cleanup for engineering text. Removes
jargon, repeated ideas, and canned phrasing while preserving facts and
uncertainty. Forked from [`abatilo-core:humanizer`](https://github.com/abatilo);
prefer the local skill.

```
/humanizer pr-body
/humanizer review-comment
/humanizer
```

Modes: `pr-body`, `review-comment`, `digest`, `spec-narrative`, `pr-reply`,
`narration`, `general`. Callers apply the Process inline by default;
nested `/humanizer` is optional. See
`plugins/djenriquez-core/skills/humanizer/SKILL.md` for the full caller-to-mode
and collision tables.

### /technical-writing

Opt-in craft for docs a reader follows (runbooks, how-tos, API references). Not
for ordinary PR summaries. Pair with `/humanizer` for shared writing rules and
AI-tell cleanup when needed.

### /spec-review

See what the proposal changes and which choices still need attention.
Specialists review the design and report `APPROVED` or `REVISIONS NEEDED`.

```
/spec-review path/to/spec.md
/spec-review #42
/spec-review staged
```

Small changes get clarity and completeness checks. Larger designs bring in
specialists for the relevant product, feasibility, API, operations, scope,
complexity or structure questions. The report explains what was checked and
whether external debate ran.

### /code-review

See who the change affects and the main concern first. A generalist reviews
the change, with specialists added as the evidence warrants. External debate
is reserved for high-risk escalation.

```
/code-review #42
/code-review main...feature
/code-review staged
/code-review unstaged
```

With no target, `/code-review` reviews tracked unstaged edits if present,
otherwise staged changes. The summary identifies the target reviewed.

- **L0**: one generalist; no specialists; no debate
- **L1**: generalist, then at most two evidence-triggered specialists
- **L2**: bounded specialist set (cap four unless asked for heavy)

Code and spec reviewers ask whether the same caller could hit the same
failure and recover the same way before the change. A logging change may
leave a duplicate write bug untouched. Adding automatic retries can make
that bug easier to trigger. Reviewers flag the new risk or an unsupported
promise. Independent defects stay out of the verdict and the PR fix list.
When you ask to file tickets, the workflow looks for existing ones first.

An implicit state machine the diff introduces or worsens is a `High` finding
even without a bug, when the review can show the simpler explicit shape.
A demonstrated violation of a binding verified invariant blocks approval.
Missing models or uncertain drift alone do not. When ordering or partial
failure matters, the reviewer suggests a property to verify. On request,
the lead runs `/formal-verify` separately at the reviewed revision.

Large diffs use file inventories and targeted local diffs, not full-diff paste
into every sub-agent. Findings and synthesis get a required `review-comment`
humanizer pass before presentation.

### /guided-review

Review a PR together, one point at a time. A separate `/code-review`
runs while the guide explains the change. Say "skip code-review" to skip
that run. The guide normally waits for the findings before listing points
with their evidence. You decide what to raise and approve each draft before
posting. The guide accounts for stacked PRs and rechecks comments after
new pushes. For just the explanation, use `/pr-brief`.

```
/guided-review #42
/guided-review https://github.com/djenriquez/claude-plugins/pull/34
```

For a hands-off review, run `/code-review` and then `/publish-review` to post
its findings as one review with inline comments.

### /audit-state-machines

Find lifecycles spread across flags, counters and other implicit state.
The read-only report starts with the most consequential lifecycle and
explains the impact on people using or maintaining it. Each entry gets
one recommendation.

| Recommendation | What it means |
| --- | --- |
| `ACT` | Make the states explicit when a hard trigger applies and the change simplifies the code, even without a bug. |
| `CONTAIN` | Keep the design and add a specific local check. |
| `ACCEPT` | Keep the design and name when to revisit it. |
| `DELETE` | Remove obsolete or redundant state. |

```
/audit-state-machines
/audit-state-machines internal/orchestrator
/audit-state-machines 123
```

Definitions, acceptable cases, and hard triggers live in
`references/state-machines.md`, which is also the probe behind the
state-machine checks in `/write-spec`, `/spec-review`, `/code-review`,
`/self-review-loop`, and `/handle-pr-feedback`.

### /handle-pr-feedback

Handle all unresolved review threads in one run. Invoking the skill
authorizes it to choose fixes, verify them, commit and push to the PR
branch, then reply and resolve threads.

```
/handle-pr-feedback #42
```

The agent weighs conflicting suggestions and reconsiders large or complex
fixes without asking you to approve its recommendations. When no change is
needed, it explains why and resolves the thread. It never force-pushes.

The report counts fixes, threads that needed no change and blocked threads.
If a check keeps failing or only you can decide which product promise to
keep, the affected threads stay open while independent work continues.

### /self-review-loop

Run fresh reviews until the PR is clean or the loop is blocked. The
handoff explains remaining decisions and any changes to expected behavior.

```
/self-review-loop #42
```

Only demonstrated blockers trigger edits. A second blocker in the same
area or a proposal to restructure a lifecycle without a demonstrated bug
needs your decision. After three rounds of fixes, continuing requires
your permission. A clean result requires no unresolved Critical or High
findings and no unexplained increase in complexity. The skill combines
its fixes into one commit and never force-pushes.

### /pr-figure

One reviewer diagram of a PR's merged end state. Hosts as a GitHub
user-attachment (no commit) and posts a comment, returns body markdown, or
prints the URL. Works from any checkout when given a PR URL. Verifies every
arrow against an explicit graph and falls back to a code-rendered PNG if image
generation cannot preserve the connections.
Attachments use the PR repository's access rules. Before sharing a URL, the
skill confirms the repository-scoped upload and checks private/internal figures
for anonymous exposure. Raw download responses, including public URL `404`s and
API-token SSO pages, do not establish whether a figure renders on the PR.
Check rendering separately after posting when a browser is available; otherwise,
report it as unverified. Keep the local file when upload or exposure checks fail.

```
/pr-figure
/pr-figure https://github.com/djenriquez/claude-plugins/pull/34
/pr-figure #42 comment
```

Drawing rules live in `references/pr-figure.md`. Default placement is a PR
comment. Skip only when there
is nothing to draw or neither rendering path can produce a verified figure.

### /interactive-review

Explore a PR's merged end state in a local diagram. The page shows the
reviewed commit and summarizes the problem and proposed change. Click a
component to ask the same agent session about that revision. Answers use
the `digest` humanizer. The review is read-only and stays on localhost.
Open the page within two minutes. Use **Stop** to release the chat immediately.
If you close the tab, the session can wait an hour for the page to return.

```
/interactive-review
/interactive-review #42
/interactive-review https://github.com/djenriquez/claude-plugins/pull/34
```

### /lecture-video

Turns a document, spec, or pull request into an animated, narrated explainer
video. Motion graphics are timed to each spoken sentence and explain the
ideas: requests flow between components, failures happen, states change. Not
a slide deck read aloud. For AI-generated work, the video also shows the
decisions made, what was verified and what wasn't, the open questions, and a
source tag on every scene. You can include a `/decision-brief` for the
same revision to supply context about commitments.

```
/lecture-video docs/specs/interactive-review.md
/lecture-video ~/Downloads/design-review.pdf
/lecture-video https://github.com/djenriquez/claude-plugins/pull/34
/lecture-video #42 --review
```

Narration uses Kokoro TTS locally, so confidential documents stay on the
machine. Cloud voices are opt-in. The skill runs end to end on defaults: a
video for developers whose length matches the work (one to three minutes for
a small PR, up to 15–20 for a complex one), voice `af_heart`, saved to
`~/Movies/<slug>/`. Override any of them in the arguments. It asks only on
first use, before installing Kokoro (about 1 GB
with PyTorch) and the renderer (Puppeteer, esbuild, and ffmpeg, all free for
company use) into a reusable `~/.cache/lecture-video/`. After the first scene
sets the style, parallel agents write the remaining scenes.
It checks each scene with stills and filmstrips and delivers the MP4 with
WebVTT captions, a chapter list, and the script and scene files for later
revisions. Pass `--review` to approve the
outline, script, voice, and a style preview clip along the way.
Mechanics live in `references/lecture-video.md`; the renderer and TTS
template lives in the skill's `template/` directory.

### /pr-publish

Publish or refresh the branch PR. The Summary uses the same guidance as
[`/pr-brief`](#pr-brief) to explain who is affected, what changes for them
and why. It flags changed defaults and required actions. Small changes can
use just Summary and Test plan.

The skill compares your branch with the base, including commits you haven't
pushed yet. It runs the `pr-body` humanizer, leaves line wrapping to GitHub
and never force-pushes. It keeps figures out of the body because Slack previews
can expose signed tokens in private image URLs. Run `/pr-figure` separately
for a diagram.

### /publish-review

Post existing findings as one GitHub review. The `review-comment` humanizer
edits the main assessment and inline `**Severity: label**` comments.
If the PR changes, the skill rechecks the findings and their locations
before posting. It uses a local Python 3
checker for line ranges when available and checks them manually otherwise.
Invoking the skill is consent to publish. It pauses for stale findings,
invalid locations and closed or merged PRs without an explicit opt-in.

## Acknowledgments

Spec-review architecture adapted from [@abatilo](https://github.com/abatilo)'s
[`abatilo-core`](https://github.com/abatilo/vimrc). This plugin uses a leaner
staged code-review model and lazy-loaded `protocols/` / `references/`.
`/humanizer` is a fork of `abatilo-core:humanizer`. The humanizer /
technical-writing split follows the lesson that always-on STE was too heavy:
shared writing rules and AI cleanup in `/humanizer`, procedure craft on demand
in `/technical-writing`. The independent analysis in `/decision-brief` grew
out of David Zhang's audit-choices framing
([dzhng/skills](https://github.com/dzhng/skills)).

## License

MIT
