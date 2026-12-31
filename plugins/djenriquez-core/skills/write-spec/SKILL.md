---
name: write-spec
description: "Authors a human-first design spec: a plain-language narrative reviewers can absorb in minutes, backed by an implementation appendix with the exhaustive detail agents need. Use when the user asks to write a spec or design doc from a discussion or investigation, or to rewrite an existing spec that is too verbose for human review."
argument-hint: "[topic, or path to an existing spec to rewrite]"
disable-model-invocation: false
allowed-tools:
  - Bash(git:*)
  - Bash(quint:*)
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Skill
  - AskUserQuestion
---

# Write Spec

Produce a spec at `docs/specs/<name>.md` that a human reviewer can grok in one sitting and an implementer can build from without the original conversation.

Before drafting, load `<plugin-root>/references/spec-style.md`. The plugin root
is the installed `djenriquez-core` directory that contains `.claude-plugin/`,
`skills/`, and `references/` as siblings — **not** this skill's own directory.
(`skills/write-spec/references/spec-style.md` does not exist.) The style
reference governs structure, layering, budgets, and prose; this skill owns only
the workflow.

If the target repo has `docs/specs/CLAUDE.md` (or similar local spec guidance),
honor both: use this plugin's layered narrative + appendix shape, and apply any
repo rules that do not conflict (for example present-tense standalone prose, no
branch edit-history narration). When they conflict on structure, this plugin's
`spec-style.md` wins; when they conflict on repo-specific voice or invariants,
the repo file wins for content written into that repository.

## Resolve the mode

- When asked to rewrite an existing spec or given just its path, edit that
  file in place unless the user requests another destination. A spec cited
  as background for a new design stays unchanged.
- Otherwise: **author mode** — write a new spec from `$ARGUMENTS` and the conversation (a design discussion, interview, or investigation is the primary source). If neither contains a clear goal, ask what to spec.

## Author mode

1. **Gather context.** Use the conversation first. Explore the codebase to fill gaps and to verify every file, symbol, and behavior claim the spec will make — an unverified `file:line` reference is worse than none. If writing the spec would require guessing an important product decision, ask; if the uncertainty is minor, record an explicit assumption and continue.
   For changes to customer workflows, feature activation, deployment or
   recovery, apply `references/operational-review.md` while choosing the design.
   Explain recurring duties and customer impact in the narrative.
   When a limitation predates the proposal, apply `protocols/change-scope.md`.
   Document relevant limits and keep independent repairs out of the design.
   Show how the proposed guarantees hold despite those limits.
2. **Name the file.** Use an explicit destination when supplied. Otherwise
   choose a free kebab-case name under `docs/specs/` (3–6 words from the goal
   or issue title). Create the directory if needed. Record the source ticket
   in the header when there is one.
3. **Draft per the style reference.** Narrative layer on top, implementation appendix at the bottom. Everything an implementer needs survives — demoted, not deleted.
4. **Structural sanity pass.** Only if the spec introduces new packages or modules: load `<plugin-root>/references/structure-standards.md` (plus `<plugin-root>/references/structure-standards-go.md` when the target repo has a root `go.mod`) and validate the proposed shape. Make each new package's responsibility, exports, and separation legible in the Design section; redesign before presenting if a package fails a standard.
5. **State-machine pass.** If the design introduces or changes a lifecycle, status, phase, retry or cancellation flow, or persisted state: load `<plugin-root>/references/state-machines.md` and name each machine in the Design section — its states, allowed transitions and guards, terminal states, and what happens on an invalid transition. Any field or flag whose meaning changes over time names its machine there, or is split until it no longer needs one. A lifecycle the spec leaves implicit has to meet the reference's acceptable case on the record, not by omission.
6. **Formal verification.** Check for existing models of the affected
   behavior under `formal-verification/` or the repo's model directory.
   When the proposal changes modeled behavior or a consequential guarantee
   depends on ordering or partial failure, load
   `references/formal-verification.md`. Run `/formal-verify` on the
   draft before finalizing it. Without nested skills, follow
   `<plugin-root>/skills/formal-verify/SKILL.md` inline. Reflect corrections
   in the design and recheck the affected transitions. State the guarantee
   and any unresolved limits in the narrative. Link the model and its
   reproducible checks in the appendix. Keep the spec blocked on any
   unresolved reachable counterexample to a binding guarantee. Record
   explicitly accepted behavior and verify the remaining guarantees.
7. **Completeness and readability pass.** First run the style reference's implementer test: diff the gathered context against the draft, and place every fact, constraint, and decision that shaped the design into the narrative or the appendix — the narrative budget is never met by dropping facts. Then run the reviewer test against the narrative layer alone. Fix what fails.
8. **Humanizer (required, narrative only).** Apply `spec-narrative` inline
   (local humanizer). Do not grow length or drop constraints; leave the
   appendix untouched. Optional `technical-writing` only for procedure-heavy
   design docs.
9. **Present.** Link the complete spec. In chat, explain the proposed
   outcome and any choice the reader still needs to make. Show the full
   text when requested or when the user cannot open the file. Apply
   requested adjustments before finishing.

## Rewrite mode

1. Read the existing spec fully. Inventory every technical fact it contains — constraints, code references, mappings, decisions. Nothing may be lost, only moved.
2. Restructure it into the style reference's layered form: distill the narrative, move implementer detail into the appendix, add diagrams and decision tables where the reference calls for them.
3. Verify code references and record the revision or date. Update a moved
   reference when verified. If the current code contradicts a requirement,
   preserve the requirement and flag the discrepancy. Keep unverified claims
   labeled so a rewrite cannot silently change a design decision.
4. Run the completeness and readability pass using the inventory from step 1.
   Apply the required `spec-narrative` humanizer pass to the narrative only.
   Present as in author mode and summarize anything corrected or flagged as stale.

## Harness notes

Invoke via host (`/write-spec` or orchestrators). Without nested Skill tools,
read this `SKILL.md` and `references/spec-style.md` and apply humanizer inline.
Unqualified `references/` means the plugin root, sibling to `skills/`.
