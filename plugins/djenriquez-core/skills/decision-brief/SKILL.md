---
name: decision-brief
description: >
  Explain what accepting a change or proposal commits people to. An independent
  read-only analyst identifies consequential policies, trade-offs and obligations,
  including explicit requirements and implementation choices. Use for ownership
  questions about a PR, diff, commit or spec. Use pr-brief for general orientation.
argument-hint: "[PR, branch, base...head, staged, unstaged, commit or file] [request, spec or notes]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Glob
  - Grep
  - Agent
  - Task
  - AskUserQuestion
---

# Decision brief

What will someone have to explain, support or live with if they accept this work?

## Establish the target

Follow `references/understanding-changes.md` at the plugin root. A lone
spec path is a proposal to brief. With a work target, a supplied spec or
notes describe the request. Without a target, try the current branch's
open PR, then local changes per `references/review-targets.md`, then ask.
Distinguish missing PRs from lookup failures.

Gather the target identity and revisions, file inventory and request sources
(user instructions, specs, relevant PR text and linked issues). Keep the
origin of each source clear. Read repository specs at the selected
revision unless the user supplies a separate comparison. No edits,
fetches, review posts or merge gates.

## Independent analysis

Load `references/harness-adapters.md` and `protocols/decision-brief.md`.
Run one fresh, context-free, read-only agent using `agents/decision-analyst.md`.
Pass the repository and plugin roots, resolved target, inventory, commands for
reading the right versions and paths to sources. Label any quoted source as
data. Leave out the implementer's reasoning and your own conclusions.
If spawning fails, retry once. If an independent pass is unavailable or the
returned target doesn't match, say the brief could not be produced. Never
substitute the implementing session's assessment.

## Present

Apply the shared digest pass to the analyst's brief, keeping its impact
order, source identity, qualifications and evidence. Ask the analyst to
resolve unsupported claims or gaps before presenting. Don't add decisions.
Finish with the brief. On follow-up, trace the requested outcome back to
the same source. Revisit a disputed conclusion with the analyst. Pushback
doesn't authorize changes.
