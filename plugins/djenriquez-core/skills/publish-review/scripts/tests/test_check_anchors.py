"""Offline contract tests for the right side of GitHub review comments."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_anchors import check_review


PATCH = """@@ -1,3 +1,4 @@
 context
-old
+new
++also added
 context
@@ -12 +13 @@ function
-before
+after
\\ No newline at end of file"""


class ReviewAnchorsTest(unittest.TestCase):
    def check(self, *comments, head="abc"):
        review = {"commit_id": "abc", "comments": comments}
        files = [
            {"filename": "new name", "previous_filename": "old name", "patch": PATCH},
            {"filename": "removed", "patch": "@@ -1 +0,0 @@\n-all gone"},
            {"filename": "short", "patch": "@@ -0,0 +1,2 @@\n+only one"},
            {"filename": "binary"},
        ]
        return check_review(review, head, files)

    def test_context_additions_and_implicit_count(self):
        self.assertEqual(self.check(
            {"path": "new name", "start_line": 1, "line": 4, "side": "RIGHT", "start_side": "RIGHT"},
            {"path": "new name", "line": 13},
        ), [])

    def test_stale_head_with_same_line(self):
        errors = self.check({"path": "new name", "line": 1}, head="def")
        self.assertIn("PR head", errors[0])

    def test_range_cannot_span_hunks_even_when_both_ends_are_valid(self):
        errors = self.check({"path": "new name", "start_line": 4, "line": 13})
        self.assertIn("one hunk", errors[0])

    def test_reports_all_missing_anchors_without_moving_them(self):
        comments = [{"path": path, "line": 1} for path in ("old name", "removed", "binary", "short")]
        comments.append({"path": "new name", "line": 11})
        errors = self.check(*comments)
        self.assertEqual(len(errors), len(comments))
        self.assertIn("Closest valid line is 13", errors[-1])
        self.assertEqual(comments[-1]["line"], 11)

    def test_invalid_coordinates(self):
        for fields in (
            {"line": True}, {"line": 0}, {"line": 1, "side": "LEFT"}, {"line": 1, "start_side": "RIGHT"},
            {"line": 1, "start_line": 1}, {"line": 2, "start_line": 3},
        ):
            with self.subTest(fields=fields):
                self.assertTrue(self.check({"path": "new name", **fields}))

    def test_cli_reads_every_json_line_and_reports_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            payload = Path(directory) / "review.json"
            files = Path(directory) / "files.jsonl"
            review = {"commit_id": "abc", "comments": [{"path": "new name", "line": 2}]}
            payload.write_text(json.dumps(review))
            rows = [{"filename": "binary", "patch": None}, {"filename": "new name", "patch": PATCH}]
            files.write_text("".join(json.dumps(row) + "\n" for row in rows))
            script = Path(__file__).resolve().parents[1] / "check_anchors.py"
            command = [sys.executable, str(script), str(payload), "abc", str(files)]
            subprocess.run(command, check=True)
            review["comments"][0]["line"] = 5
            payload.write_text(json.dumps(review))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("new name:5", result.stderr)


if __name__ == "__main__":
    unittest.main()
