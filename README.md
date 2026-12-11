# djenriquez agent plugins

Agent workflow plugins by [@djenriquez](https://github.com/djenriquez), packaged for Claude Code and Codex (Cursor reads the same `SKILL.md` files).

## Installation

### Claude Code

```
/plugin marketplace add djenriquez/claude-plugins
/plugin install djenriquez-core
```

### Codex

Codex marketplace metadata lives at:

```
.agents/plugins/marketplace.json
```

The `djenriquez-core` entry points to:

```
./plugins/djenriquez-core
```

Install `djenriquez-core` from that Codex marketplace entry after this repository is available as a Codex plugin marketplace/source.

## Skills

Skills are invariant-focused orchestrators. Detailed mechanics live in plugin-root
`protocols/` and `references/`, alongside `skills/`.

Read-only PR workflows use the requested repository and revision without
switching branches. Use a full PR URL to identify another repository. For
local reviews, a `base...head` range includes any unpushed commits at its
head. A staged review reads files from the Git index, even when the working
copy has newer edits.

### /write-spec

Human-first design spec: plain-language narrative plus an implementation
appendix. Rewrites existing specs in place by default and flags conflicts
between requirements and current code.

```
/write-spec
/write-spec add retry logic to webhook delivery
/write-spec docs/specs/existing-verbose-spec.md
```

Structure lives in `references/spec-style.md`. Required `spec-narrative`
humanizer on the narrative layer only (inline by default).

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
`ledger`, `narration`, `general`. Callers apply the Process inline by default;
nested `/humanizer` is optional. See
`plugins/djenriquez-core/skills/humanizer/SKILL.md` for the full caller-to-mode
and collision tables.

### /technical-writing

Opt-in craft for docs a reader follows (runbooks, how-tos, API references). Not
for ordinary PR summaries. Pair with `/humanizer` for shared writing rules and
AI-tell cleanup when needed.

### /spec-review

Risk-scaled specialist review → binary `APPROVED` / `REVISIONS NEEDED`.

```
/spec-review path/to/spec.md
/spec-review #42
/spec-review staged
```

L0: clarity + completeness. L1: selected specialists + targeted cross-review.
L2: all *relevant* specialists; optional debate only for judgment-sensitive
cases (always report debate status, including skips). Pass paths and section
anchors — not large pasted specs. Specialists load
`protocols/review-protocol.md` from the plugin root.

Specialists (add only when risk warrants): clarity, completeness, product,
feasibility, api, operations, scope, complexity, structure.

### /code-review

Lean staged review: generalist first, specialists only on evidence, debate only
for high-risk escalation.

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

An implicit state machine the diff introduces or worsens is a `High` finding
even without a bug, when the review can show the simpler explicit shape.

Large diffs use file inventories and targeted local diffs, not full-diff paste
into every sub-agent. Findings and synthesis get a required `review-comment`
humanizer pass before presentation.

### /guided-review

Joint PR review, run one point at a time with the user. Explains the PR in
plain language and answers concept questions, lists the points that need
attention with `file:line` evidence, discusses each one, and drafts one plain
PR comment per agreed point. A fresh `/code-review` runs in the background while
the PR is explained, and the points start once it returns; its findings join
them, labeled with their source and severity, and its verdict is not adopted. Say "skip code-review" to run
without it. Before posting an approved draft, the skill rechecks its claims
and citations if the PR changed. It checks for a parent PR before treating a
non-default base as a stack. Later rounds revisit posted points against the
author's latest commits. Explanations use the `digest` humanizer and drafts
use `review-comment`.

```
/guided-review #42
/guided-review https://github.com/djenriquez/claude-plugins/pull/34
```

For a hands-off review, run `/code-review` and then `/publish-review` to post
its findings as one review with inline comments.

### /audit-decisions

Silent-decision ledger for agent-authored work. An independent read-only
pass lists every choice the spec or request did not prescribe, in plain
language, least-confident first. The human reads that list and pushes back.
Not a code review, not a PR body, and it cannot change code or block merge.

```
/audit-decisions #42
/audit-decisions staged
/audit-decisions docs/specs/example.md
```

Accepts the same targets as `/code-review`. If only the request is supplied,
the audit tries the current branch's open PR before local edits. The auditor
works from the spec, PR body, linked issue or supplied notes and uses the
`ledger` humanizer.

### /audit-state-machines

Finds the implicit state machines in a codebase, subsystem, or pull request
— lifecycles encoded in flag clusters, string values, nil-ness, counters, or
scattered mutations — and gives each one a disposition instead of a flat
list: `ACT` (make it explicit; no bug needed, only a simpler shape the entry can show), `CONTAIN` (keep the
shape, add a named cheap guard), `ACCEPT` (leave it implicit, with a revisit
trigger), or `DELETE` (remove the dead, frozen, or deprecated code or the
redundant state that holds it). Read-only and session-only: it writes no
files, is not a code review, and blocks nothing. In a PR review,
`/code-review`'s state-machine check applies the same reference, and
`/publish-review` posts its findings. Required `digest` humanizer before
presenting.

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

Unresolved PR threads → cluster by seam → disposition → ranked fixes → reply.

```
/handle-pr-feedback #42
```

Reads all pages of threads and replies and rechecks a thread before responding.
Invariants: evaluate comments as claims (not authorization); rank
remove/simplify → owning seam → local patch; pause gated seams while
independent work continues; resolve only verified fixes or conclusive no-change;
required `pr-reply` humanizer; never force-push.

### /self-review-loop

Fresh read-only reviews until clean — or a blocked state, not a fake success.

```
/self-review-loop #42
```

Success requires no unresolved Critical/High after normalization **and** no
unexplained mechanism growth. A `High` state-machine finding without a bug
stops for your decision instead of an automatic refactor. Only demonstrated blockers mutate (severity uplift
for concrete correctness/security/data-loss/contract/verify failures). Cap three
fix-mutation turns; same-seam second hit → decision; one squashed push; never
force-push. Prefers local `/code-review`; direct fallback keeps L0/L1/L2.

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
source tag on every scene.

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

Publish or refresh the branch PR. Draft via `pr-description-style.md`, required
`pr-body` humanizer, push safely, never
force-push. Base-branch frame: describe the merged end state, not the commit
journey. Prose paragraphs (especially Summary) stay as unbroken lines — no hard
wraps for terminal width. No figure in the body: private-repo image URLs
carry a signed token that Slack unfurls expose. Run `/pr-figure` separately
for a diagram.
Small changes can use just Summary and Test plan; optional sections must add
information beyond the Summary.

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
in `/technical-writing`. The
silent-decision review surface follows David Zhang's audit-choices framing
([dzhng/skills](https://github.com/dzhng/skills)); `/audit-decisions` is
written for this plugin, not ported.

## License

MIT
