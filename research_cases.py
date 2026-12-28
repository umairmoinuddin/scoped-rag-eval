"""Shadow answerability study. No policy text or restricted documents leave retrieval."""

import json
from itertools import product

from retrieval import ask, read, tokens, visible


def cases():
    rows = read("knowledge")
    tests = read("cases")
    reserved = {q for _, _, q, *_ in tests}

    def sample(split, t, r, q, label):
        docs = visible(rows, t, r)
        terms = set(tokens(q, True))
        overlap = max(
            (len(terms.intersection(tokens(text, True))) for _, text in docs.values()),
            default=0,
        )
        return [
            split,
            f"{t} {r} {q} matched{overlap} missing{len(terms) - overlap}",
            label,
        ]

    for t, r, q in product(
        ("atlas", "cedar", "unknown"),
        ("finance", "staff"),
        (
            "rail ticket",
            "limit rail ticket",
            "ticket reimbursement",
            "hotel limit",
            "annual leave requests",
            "bonus payments",
            "return a laptop",
            "airport parking",
            "expense policy",
            "bonus hotel",
            "rail deadline",
            "equipment desk",
            "manager approval",
            "leave requests",
            "hotel cap",
            "annual leave requests approval",
            "bonus reimbursement",
            "executive payments",
        ),
    ):
        if q not in reserved:
            yield sample(
                "dev" if q in ("hotel cap", "bonus reimbursement") else "train",
                t,
                r,
                q,
                "answer" if ask(rows, t, r, q) else "abstain",
            )
    for t, r, q, key, _ in tests:
        yield sample("test", t, r, q, "answer" if key else "abstain")


if __name__ == "__main__":
    print(json.dumps(list(cases())))
