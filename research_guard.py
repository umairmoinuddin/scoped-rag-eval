"""The classifier can withhold an answer but can never expand the retriever's scope."""

import json
import sys

from retrieval import ask, read


def guarded(decisions):
    fixtures = read("cases")
    rows = read("knowledge")
    if len(decisions) != len(fixtures):
        raise ValueError("Case count mismatch")
    out = []
    for (t, r, q, key, rev), (expected, predicted) in zip(
        fixtures, decisions, strict=True
    ):
        if expected != ("answer" if key else "abstain") or predicted not in (
            "answer",
            "abstain",
        ):
            raise ValueError("Fixture mismatch")
        result = ask(rows, t, r, q) if predicted == "answer" else None
        if result and (result["source"], result["revision"]) != (key, rev):
            raise ValueError("Wrong evidence")
        out.append([expected, "answer" if result else "abstain"])
    return out


if __name__ == "__main__":
    print(json.dumps(guarded(json.load(sys.stdin))))
