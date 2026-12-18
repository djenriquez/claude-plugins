---
name: pr-brief
description: >
  Explain what a pull request changes and why in a short, read-only briefing.
  Use for a quick PR walkthrough, customer impact, or a stakeholder summary.
  Use guided-review for joint critique and decision-brief for commitments.
argument-hint: "[PR URL, OWNER/REPO#N or #N] [--audience customer-support|leadership|engineer|other]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Glob
  - Grep
  - AskUserQuestion
---

# PR brief

Resolve `$ARGUMENTS` using `references/understanding-changes.md` at the plugin
root. With no PR, try the current branch's open PR, then ask. Stay read-only
and skip the background review, findings, verdict and comment workflow.

Use the reader's stated audience. Default to the person responsible for
the outcome. For support, focus on what to tell a customer and any remedy.
For leadership, explain reach, rollout dependencies and commitments. For
engineers, include the contract and where the behavior changes. Keep the
same factual limits for every audience.

Write the brief using `references/pr-explanation.md` at the plugin root.
Keep evidence compact and finish after the brief. Answer follow-ups at the
same revision without turning the conversation into a review.
