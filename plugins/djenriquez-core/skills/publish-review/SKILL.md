---
name: publish-review
description: "Publish existing code-review findings as one GitHub PR review with inline comments (required humanizer pass in review-comment mode). Use when the user says /publish-review, publish the review, leave these as PR comments, post this review on the PR, drop these in as inline comments, or comment on the PR with these findings. Not for generating review findings, replying to existing threads, handling feedback, or one-off conversational comments."
version: "0.1.7"
license: MIT
compatibility: "Portable Agent Skills format. Requires a POSIX shell, authenticated GitHub CLI, network access to GitHub, and read/write filesystem access for a temporary JSON payload."
dependencies:
  - "gh: GitHub CLI, authenticated with permission to write pull request reviews"
  - "POSIX shell"
  - "read/write filesystem access for a temporary JSON payload file"
allowed-tools: Bash(gh:*) Bash(git:*) Bash(command:*) Bash(rm:*) Bash(rmdir:*) Bash(cat:*) Bash(test:*) Bash(mktemp:*) Bash(python3:*) Read Write Skill AskUserQuestion
---

# Publish Review

Publish already-written review findings as one GitHub PR review. This skill
does not perform code review. It resolves the PR, validates anchors, drafts
wording, runs a required humanizer pass, and posts. Invoking the skill is
consent to publish — do not wait for a second confirmation.

Default event is `COMMENT`. Use `REQUEST_CHANGES` only when a finding is
`critical` or `high` and the caller opted into a blocking review.

## Inputs

- **PR reference**: `#N`, `N`, or a GitHub PR URL. If absent, use the current
  branch's open PR via `gh pr view --json number,url`. Otherwise prompt.
- **Findings list**: `path`, `line`, `body`, `severity`
  (`critical`|`high`|`medium`|`low`|`nit`). Optional `start_line` for ranges.
- **Optional blocking review**: `--request-changes` / `blocking: true`.
- **Optional closed-PR opt-in**: `--include-closed` / `allow_closed: true`
  required before posting on a closed or merged PR.

Carry the reviewed PR URL and base/head SHAs from the review when available.
Exclude separate follow-ups for independent defects from the summary,
inline findings and blocking decision. Stop if no findings remain or the
list belongs to a different PR.

## Comment contracts

**Main review `body` (required):** a brief overall assessment supported by the
supplied findings. Name the main concern without repeating the inline details.
Do not infer merge readiness, remaining effort, or wider review coverage from
a partial findings list. No generic praise, filler preamble, or
`**Severity:**` wrapper.

**Each inline comment:**

```text
**<Severity>: <short label>**

<body>
```

`Severity` is `Critical`|`High`|`Medium`|`Low`|`Nit` matching the finding.
Bold only — never `#` headers. Backtick code/logic refs in the body.

**Voice:** load `skills/humanizer/SKILL.md` and
`references/humanizer-patterns.md` from the plugin root. Apply the Process to
the main body and each inline label and body before posting (inline by default;
nested `/humanizer` optional). Read the assembled review once for repetition
across the summary and comments. Preserve claims, uncertainty, evidence, and
severity; do not add findings.

## Preflight

Run shell commands for preflight. Fail loudly with a clear message, not a raw API error:

```sh
command -v gh >/dev/null 2>&1 || {
  printf '%s\n' 'publish-review requires the GitHub CLI. Install gh and retry.'
  exit 1
}

gh auth status >/dev/null 2>&1 || {
  printf '%s\n' 'publish-review requires an authenticated GitHub CLI. Run: gh auth login'
  exit 1
}
```

## Resolve the PR and check the evidence

Load `references/github-pr-workflow.md` from the plugin root. Resolve the
base repository, PR number, state, base name and both SHAs. Require explicit
closed-PR opt-in for closed or merged PRs. Use `headRefOid` for `$sha` and the
payload's `commit_id`. Stop if either revision is unknown.

If the supplied review lacks revision information or the target changed,
read the current diff and enough surrounding code to confirm each supplied
claim. A valid line number alone cannot tell you whether a bug was fixed.
Surface stale or unverifiable findings for the user to drop or revise.
Do not silently change the substance or location of a finding.

Draft and humanize the main body and inline comments per Comment contracts.
Use private temporary files for the payload and patches. Keep their paths
across tool calls and clean up both files and the directory on every exit.

```sh
work=$(mktemp -d "${TMPDIR:-/tmp}/publish-review.XXXXXX") || exit 1
tmpfile="$work/review.json"
patches="$work/files.jsonl"
```

If `mktemp` is unavailable, use a fresh private scratch directory from the host.
In separate shells, pass the resolved paths explicitly.

## Build The Payload

Write a JSON object to the temp file. Use valid JSON escaping for all bodies and paths.

Default single-line comment shape:

```json
{
  "commit_id": "<sha>",
  "event": "COMMENT",
  "body": "<main review body summary>",
  "comments": [
    { "path": "path/to/file.go", "line": 42, "side": "RIGHT", "body": "..." }
  ]
}
```

For a range comment, include the caller-provided range:

```json
{
  "path": "path/to/file.go",
  "start_line": 40,
  "start_side": "RIGHT",
  "line": 42,
  "side": "RIGHT",
  "body": "..."
}
```

Use `side: "RIGHT"` on added or context lines. For ranges include
`start_side: "RIGHT"` too. Omit both start fields for a single line.

Set `event`:

- `COMMENT` by default.
- `REQUEST_CHANGES` only if a finding is `critical` or `high` and the caller opted into a blocking review.

## Validate diff anchors

Fetch all pages of file patches for this PR. Stop on a failed fetch. When
Python 3 is available, run the read-only checker on the assembled payload.
`SKILL_DIR` is the directory containing this `SKILL.md`.

```sh
gh api --paginate "repos/$owner/$repo/pulls/$number/files?per_page=100" \
  --jq '.[] | {filename,patch} | @json' > "$patches" || exit 1
python3 "$SKILL_DIR/scripts/check_anchors.py" "$tmpfile" "$sha" "$patches" || exit 1
```

Without Python, check the same rules manually. Match the new filename
exactly. Each hunk's `+start,count` describes the new lines (omitted count
means one). Count context and additions, skip deletions and no-newline
markers. A range must fit in one complete hunk. For a missing or incomplete
patch, check the corresponding hunk in
`gh pr diff "$number" --repo "$owner/$repo" --color never`.

If an anchor is invalid, show the path, line and nearest valid line when
one exists. Ask whether to move it, drop it or include a short note in the
main body. Never silently shift a comment or anchor it to a deleted line.
Rebuild and recheck the payload after any correction. Stop if no findings
remain. Recompute the event from the remaining findings.

## Publish

Immediately before posting, reread PR state, base name and both SHAs. If
anything changed, repeat the state, evidence and anchor checks against the
new diff and rebuild the payload. If the target keeps moving, stop and
report the revisions. Do not post an unchecked payload.

Submit one grouped review:

```sh
gh api -X POST "repos/$owner/$repo/pulls/$number/reviews" \
  --input "$tmpfile" \
  --jq '.html_url'
```

Print the returned `html_url` to the user.

On HTTP 422, identify the rejected field or stale revision. Retry once only
after correcting the cause and repeating the checks above. Never substitute
a newer commit ID alone. If the cause is unclear or the retry fails, report
the error and affected anchors. After an ambiguous transport failure check
the PR for an existing review before resubmitting to avoid duplicates.

## Boundaries

- Do not generate findings.
- Do not publish non-actionable Observations from `code-review` as inline
  findings unless the user explicitly promotes one with evidence and severity.
- Do not skip humanizer or post without the main review body.
- Do not edit code, resolve threads, or reply to existing threads.
- Do not submit an empty review.
- Do not wait for a second publish confirmation. Still pause for invalid
  anchors and closed/merged PR opt-in.
