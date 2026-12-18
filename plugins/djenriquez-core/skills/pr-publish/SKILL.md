---
name: pr-publish
description: "Publishes finished work as a GitHub pull request: discovers branch state, drafts or refreshes a layered human-readable PR description (with required humanizer pass), pushes safely, and creates or updates the PR."
argument-hint: "(optional) freeform notes, linked issue, or observability evidence to incorporate"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Glob
  - Grep
  - Skill
  - AskUserQuestion
---

# PR Publish

Publish completed branch work as a PR, or refresh the current branch's existing PR. Treat `$ARGUMENTS` as extra drafting context such as linked issues, incident notes, or validation evidence.

Resolve the following paths from the installed plugin root (the directory
containing `skills/`, `references/` and `protocols/`). Load
`references/github-pr-workflow.md` before branch or PR decisions,
`references/pr-description-style.md` when drafting and
`skills/humanizer/SKILL.md` (`pr-body` mode) before publishing.

A reviewer who reads only the Summary should be able to explain the change
to someone else.

## Invariants

- Stop on dirty tracked files or diverged local/remote; never force-push; do not
  auto-commit tracked changes.
- On default branch with only untracked files, you may create a feature branch
  and commit those explicit paths.
- Describe the merged end state relative to the base branch — never the journey
  through intermediate commits.
- Required `pr-body` humanizer on title and body before print/publish (inline
  Process by default). Summary must skim in plain language without internal
  type/function names. Do not invent test results.
- No figure in the PR body. On private repositories GitHub renders embedded
  images with a short-lived signed token in the URL, and Slack unfurls of the
  PR expose it to secret scanners. Drop a figure embed left in an existing body
  on refresh. Users who want a diagram can run `/pr-figure` separately.
- No hard-wrapped prose in the PR body: each prose paragraph (especially
  Summary) is one unbroken line. Blank lines between paragraphs/sections are
  fine; lists and fenced code keep structure. GitHub soft-wraps — do not insert
  mid-paragraph newlines for terminal width.
- Print final title and body before publishing.

## Workflow

1. Check status and identify the local branch, push destination, default
   branch and any open PR matching the head repository and branch. A
   missing PR is the create path. Never push directly to the default branch.
2. Apply the safety rules in `references/github-pr-workflow.md`. Check the
   remote feature branch if it exists. Stop if its tip is missing from local
   history. Fetch the existing PR's base. For a new PR, fetch the requested
   base or the repository's default branch.
   Draft from the merge-base diff to local `HEAD`, including unpushed commits.
   Stop on an empty diff. On refresh, keep issue links, reviewer notes and
   template sections that still apply.
3. Gather only framing that changes the body (issues, evidence, affected users).
4. Draft the title (<70 chars) and body using `references/pr-description-style.md`.
   Apply `references/pr-explanation.md` directly to the local diff for the
   Summary. Skip calling `pr-brief` because it needs an existing PR and
   would miss unpushed commits.
5. Apply `skills/humanizer/SKILL.md` (`pr-body` mode) to the title and full
   body. Remove repeated ideas across sections, unwrap any remaining hard
   wraps, and re-check the base-branch frame. Optional `technical-writing`
   only for rare long procedure sections.
6. On refresh, retain the existing title unless generated, non-conventional,
   or over 70 chars. Print the final title and body. Push the feature branch
   normally if needed. Create with explicit base and head or edit the
   matching open PR by number.
7. Read back the PR URL, base, head SHA, title and body. Report any
   mismatch before claiming success.

## Output

End with:

```text
PR published: <url>
Title: <title>
```

If stopped for safety, report the exact condition and the next safe command or decision needed from the user.
