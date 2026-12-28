"""Reproduce the synthetic comparison with the Python standard library."""

import json
from pathlib import Path


def compare():

    from evaluation import assess
    from research_guard import guarded
    from retrieval import ask, read

    result = assess()
    if not all(result["checks"].values()):
        raise ValueError("Evidence failure")
    wrong = []
    for trial in json.loads(Path("research-results.json").read_text())["model"][
        "trials"
    ]:
        predictions = trial["decisions"]
        wrong.append(
            [
                sum(a != b for a, b in predictions),
                sum(a != b for a, b in guarded(predictions)),
            ]
        )
    result["metrics"]["errors_before_and_after_guard"] = wrong
    rows = read("knowledge") + [
        ["atlas", "finance", "travel", 3, "Rail ticket limit is 75."]
    ]
    result["metrics"]["revoked_policy_hidden"] = (
        ask(rows, "atlas", "staff", "rail ticket") is None
    )
    return result["metrics"]


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True, allow_nan=False))
