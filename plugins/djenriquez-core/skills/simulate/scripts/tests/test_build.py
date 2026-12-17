"""Offline checks for the simulator's rendering and input contract."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from build import build


def scenario():
    return {
        "question": "Can I restore a file?",
        "source": "Fixture §2",
        "assumptions": "Synthetic accounts",
        "controls": [
            {"label": "Role", "values": ["Owner", "Guest"]},
            {"label": "Days", "values": ["6", "7"]},
        ],
        "cases": [
            {"inputs": ["Owner", "6"], "basis": "observed", "outcome": "Restored",
             "steps": ["Owner clicks Restore"], "evidence": "Test 1"},
            {"inputs": ["Guest", "6"], "basis": "modeled", "outcome": "Denied",
             "steps": ["Check role"], "evidence": "Roles §1"},
            {"inputs": ["Guest", "7"], "basis": "unknown", "outcome": "Unspecified",
             "steps": ["Tie at expiry"], "evidence": "No boundary rule in §2"},
        ],
    }


class SimulationTest(unittest.TestCase):
    def test_untrusted_text_round_trips_without_leaving_json(self):
        data = scenario()
        attack = '</ScRiPt><script>alert("untrusted")</script><!--'
        data["question"] = attack
        data["cases"][0]["evidence"] = attack
        html = build(data)
        self.assertNotIn(attack, html)
        embedded = html.split('id="data">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), data)

    def test_case_needs_evidence_and_exact_unique_inputs(self):
        for changes in ({"basis": "guessed"}, {"steps": []}, {"evidence": "  "},
                        {"inputs": ["Guest"]}, {"inputs": ["Guest", "6"]},
                        {"inputs": ["6", "Owner"]}, {"inputs": ["Admin", "6"]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                data = scenario()
                data["cases"][0].update(changes)
                build(data)

    def test_ambiguous_controls(self):
        for changes in ({"values": ["Owner"]}, {"values": ["User", "User"]},
                        {"values": ["1", 2]}, {"label": "Days"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                data = scenario()
                data["controls"][0].update(changes)
                build(data)

    def test_cli_creates_one_private_page_only_on_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(data):
                return subprocess.run([sys.executable, str(SCRIPTS / "build.py")],
                                      env={**os.environ, "TMPDIR": tmp},
                                      input=json.dumps(data), capture_output=True, text=True)
            self.assertNotEqual(run({"cases": []}).returncode, 0)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            result = run(scenario())
            self.assertEqual(result.returncode, 0, result.stderr)
            page = Path(result.stdout.strip())
            self.assertEqual(page.parent.resolve(), Path(tmp).resolve())
            self.assertEqual(page.stat().st_mode & 0o077, 0)
            self.assertEqual(page.read_text(encoding="utf-8"), build(scenario()))


if __name__ == "__main__":
    unittest.main()
