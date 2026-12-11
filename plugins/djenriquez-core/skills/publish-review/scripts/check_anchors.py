"""Check a grouped review against GitHub's per-file patches without posting it."""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterable
from pathlib import Path


HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def right_hunks(patch: str) -> list[tuple[int, int]]:
    """Return inclusive new-side intervals. Ignore incomplete and deletion-only hunks."""
    hunks = []
    for block in re.split(r"(?m)(?=^@@ )", patch):
        header, _, body = block.partition("\n")
        match = HUNK.match(header)
        if not match:
            continue
        start, count = int(match[1]), int(match[2] or 1)
        seen = sum(line.startswith((" ", "+")) for line in body.split("\n"))
        if count and seen == count:
            hunks.append((start, start + count - 1))
    return hunks


def check_comment(comment: dict, hunks: list[tuple[int, int]]) -> str | None:
    line = comment.get("line")
    start = comment.get("start_line", line)
    if any(type(n) is not int or n < 1 for n in (start, line)):
        return "Expected positive integer line numbers."
    if "start_line" in comment and start >= line:
        return "Use start_line only for a range starting before line."
    if "start_side" in comment and "start_line" not in comment:
        return "Omit start_side on a single line."
    if any(comment.get(key, "RIGHT") != "RIGHT" for key in ("side", "start_side")):
        return "Only right-side comments are supported."
    if any(lo <= start <= line <= hi for lo, hi in hunks):
        return None
    if not hunks:
        return "No complete right-side hunk for this path."
    if any(lo <= line <= hi for lo, hi in hunks):
        return "The range must fit within one hunk."
    closest = min((n for hunk in hunks for n in hunk), key=lambda n: abs(n - line))
    return f"Outside the diff. Closest valid line is {closest}."


def check_review(review: dict, head: str, files: Iterable[dict]) -> list[str]:
    if not head or review.get("commit_id") != head:
        return ["Review commit differs from the PR head. Refresh the diff and findings."]
    by_path = {f["filename"]: right_hunks(f.get("patch") or "") for f in files}
    errors = []
    for comment in review.get("comments", []):
        path = comment["path"]
        error = check_comment(comment, by_path.get(path, []))
        if error:
            errors.append(f"{path}:{comment.get('line')}: {error}")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="review JSON")
    parser.add_argument("head", help="headRefOid used to fetch the patches")
    parser.add_argument("files", type=Path, help="one GitHub pull request file object per line")
    args = parser.parse_args()
    try:
        review = json.loads(args.payload.read_text(encoding="utf-8"))
        with args.files.open(encoding="utf-8") as rows:
            errors = check_review(review, args.head, map(json.loads, rows))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(f"Cannot read review or patches: {exc}")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
