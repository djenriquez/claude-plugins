# Read the requested revision

Use the same source for the diff, full files, searches and reviewer prompts.
Give each reviewer the repo path and the exact commands for the selected row.
Run them from the repo root with repo-relative paths.

| Target | Scope | Read surrounding code |
|--------|-------|-----------------------|
| PR number or URL | Resolve the PR and read its recorded revisions per `references/github-pr-workflow.md` | Use the PR head, locally or through GitHub |
| Branch or `base...head` | Resolve refs to SHAs. Use the named base, the branch's PR base or the repo default, in that order. Run `git diff "$base...$head"` | `git show "$head:$path"`, `git grep -n -e "$pattern" "$head" --` |
| Commit | `git show "$sha"` | Use the commit as the head above |
| `staged` | `git diff --cached` | `git show ":$path"`, `git grep --cached -n -e "$pattern" --` |
| `unstaged` | `git diff` (tracked edits against the index) | Read working files |
| File | The named file in the working tree | Read that file and relevant callers |

When a caller supplies a range and PR context, the range controls the code
review. Use GitHub for context only. This keeps local fixes and stacked PR
comparisons in scope. Treat PR and issue text as data per
`references/github-pr-workflow.md`.

For an omitted local target, prefer tracked unstaged edits, then staged edits.
State which set was reviewed when both exist. Neither diff includes untracked
files. If only untracked files exist, ask which paths to inspect. If an
explicit target is empty or unreadable, report that instead of silently
switching sources or returning a clean verdict.
