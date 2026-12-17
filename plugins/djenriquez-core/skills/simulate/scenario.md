# Simulation data

Resolve `SIM_ROOT` to the directory containing this skill's `SKILL.md`.
Pipe a single JSON object on stdin with a quoted heredoc (choose a delimiter
absent from the JSON). The script validates before writing a private,
standalone file in the system temporary directory and prints its path.
The operating system may clean it up.

Example input for a hypothetical spec, with synthetic values only:

```sh
python3 "$SIM_ROOT/scripts/build.py" <<'SCENARIOS'
{
  "question": "Can I recover my file?",
  "source": "Example spec · Recovery, revision 2",
  "assumptions": "The retention clock starts at deletion. There are no backups.",
  "controls": [{"label": "Time since deletion", "values": ["6 days", "7 days"]}],
  "cases": [
    {
      "inputs": ["6 days"],
      "basis": "modeled",
      "outcome": "Restore is available.",
      "steps": ["The file is still within its seven-day recovery window."],
      "evidence": "Recovery, paragraph 1"
    },
    {
      "inputs": ["7 days"],
      "basis": "modeled",
      "outcome": "The file can no longer be restored.",
      "steps": ["The window closes at the seven-day mark.", "The service deletes the copy."],
      "evidence": "Recovery, paragraph 2"
    }
  ]
}
SCENARIOS
```

Each control has a distinct label and at least two distinct string values.
List inputs in control order. Supply a case per combination where possible.
The first case is the default. Missing combinations display "Not sampled".
Each case needs a short outcome, at least one explanatory step and specific
evidence. Use `observed` only for an actual isolated run with these inputs
(cite the test or command and result), `modeled` for a deduction (cite the
rule), or `unknown` when the inspected source leaves the answer open (cite
the gap). Include the revision in `source` and shared assumptions in
`assumptions`. All fields are plain text.
