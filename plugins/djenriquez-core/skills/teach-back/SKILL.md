---
name: teach-back
description: >
  Practice explaining a PR, spec or subsystem through realistic scenarios.
  Use when the user wants to check their understanding, rehearse stakeholder
  questions in the hot seat or prepare an evidence-backed FAQ.
argument-hint: "[PR, file, local change or subsystem] [--as customer|on-call-engineer|leadership|other] [--faq]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Read
  - Glob
  - Grep
  - AskUserQuestion
---

# Teach-back

Resolve `$ARGUMENTS` per `references/understanding-changes.md` at the plugin
root. Use a clearly identified source already under discussion when omitted.
Otherwise ask what to practice. Stay read-only. Everything stays in chat.

## Choose situations

Find the outcomes someone responsible for this work should be able to predict.
Follow the normal path, then vary a condition that changes the outcome, such
as a role, timing boundary, default or failure. Know the supporting evidence
or its limits before asking. Skip trivia and invented product behavior.

With `--as`, play the named stakeholder asking the user questions. A customer
might ask what happens to existing data during an upgrade. An on-call engineer
might ask how to recover after an outage. Step out of character for feedback.
Default to a colleague exploring the user's understanding.

## Practice

1. Identify the source briefly. Ask one concrete, open-ended question and
   stop for the user's answer. Keep the answer, hints and revealing citations
   for later. For example, "A customer reconnects after an hour offline.
   Which messages should they expect to see?"
2. Compare their prediction with the evidence. Acknowledge what holds,
   correct only the gap that matters, and explain the condition that changes
   the result. Give a compact source pointer. If the source can't settle it,
   say what is unknown and what evidence would settle it. Never score a guess
   against an unknown. Recheck challenges at the selected revision.
3. Adapt the next question to the answer. Change one condition to revisit a
   misconception or move on when the reader has the idea. On "I don't know",
   explain and give them a chance to apply it. Wait after each question.
4. Finish when the important outcomes have been covered or the user stops.
   Recap only useful corrections and remaining uncertainties. No grade,
   approval or claim of mastery. If there's nothing meaningful to practice,
   explain why and stop.

## FAQ

With `--faq` or a request for prepared answers, skip the turn-taking.
Deliver the likely questions and concise answers together, using the selected
perspective. Cite the evidence for each answer. Separate questions the
sources leave open so the reader knows which promises to avoid.
