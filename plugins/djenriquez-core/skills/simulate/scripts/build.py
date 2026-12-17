"""Build a standalone, offline scenario explorer from JSON on stdin."""

import json
import sys
import tempfile
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def strings(values):
    return isinstance(values, list) and bool(values) and all(map(is_text, values))


def fields(obj, names, where):
    require(isinstance(obj, dict) and set(obj) == set(names.split()),
            f"{where} requires exactly these fields: {names}")


def validate(data):
    fields(data, "question source assumptions controls cases", "Simulation")
    for name in ("question", "source", "assumptions"):
        require(is_text(data[name]), f"Expected text for {name}")
    controls = data["controls"]
    require(isinstance(controls, list) and controls, "Provide at least one control")
    labels = set()
    for control in controls:
        fields(control, "label values", "Control")
        label, values = control["label"], control["values"]
        require(is_text(label) and label not in labels, "Use distinct control labels")
        labels.add(label)
        require(strings(values) and len(values) >= 2 and len(set(values)) == len(values),
                f"{label} needs at least two distinct text values")

    cases = data["cases"]
    require(isinstance(cases, list) and len(cases) >= 2, "Provide at least two cases")
    seen = set()
    for index, case in enumerate(cases, 1):
        name = f"Case {index}"
        fields(case, "inputs basis outcome steps evidence", name)
        inputs = case["inputs"]
        require(strings(inputs) and len(inputs) == len(controls)
                and all(v in c["values"] for v, c in zip(inputs, controls)),
                f"{name} needs one valid value per control in order")
        require(tuple(inputs) not in seen, f"{name} repeats an input combination")
        seen.add(tuple(inputs))
        require(case["basis"] in ("observed", "modeled", "unknown"),
                f"{name} needs an observed, modeled or unknown basis")
        require(is_text(case["outcome"]) and is_text(case["evidence"])
                and strings(case["steps"]), f"{name} needs an outcome, evidence and steps")


def build(data):
    validate(data)
    # Prevent input, including a literal closing script tag, from becoming markup.
    payload = json.dumps(data, ensure_ascii=True).replace("<", r"\u003c")
    template = Path(__file__).with_name("explorer.html").read_text(encoding="utf-8")
    return template.replace("<!-- scenario data -->", payload)


def main():
    try:
        html = build(json.load(sys.stdin))
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", prefix="simulation-",
                                         suffix=".html", delete=False) as page:
            page.write(html)
        print(page.name)
    except (OSError, ValueError) as exc:
        sys.exit(f"Cannot build simulation: {exc}")


if __name__ == "__main__":
    main()
