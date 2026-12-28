"""A deterministic extractive baseline for a retrieval-augmented assistant."""

import json
import math
import re
from collections import Counter
from pathlib import Path


def read(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_text())


def tokens(text, expand):
    aliases = {
        "train": "rail",
        "fare": "ticket",
        "cap": "limit",
        "vacation": "leave",
        "lodging": "hotel",
    }
    return [
        aliases.get(t, t) if expand else t
        for t in re.findall("[a-z]+", text.lower())
        if t not in {"what", "is", "the", "for", "a", "how", "to", "my"}
    ]


def visible(rows, tenant, role):
    # Select current revisions BEFORE access checks. A policy can become private.
    latest = {}
    for org, scope, key, version, text in rows:
        if org != tenant:
            continue
        if key not in latest or version > latest[key][0]:
            latest[key] = (version, scope, text)
        elif version == latest[key][0]:
            latest[key] = (version, None, None)
    return {
        k: (v, text)
        for k, (v, scope, text) in latest.items()
        if scope is not None
        and role in ("staff", "finance")
        and scope in ("staff", role)
    }


def ask(rows, tenant, role, question, expand=True):
    if any(ch.isdigit() for ch in question):
        return None
    docs = visible(rows, tenant, role)
    q = set(tokens(question, expand))
    if not docs or len(q) < 2:
        return None
    terms = {k: Counter(tokens(text, expand)) for k, (_, text) in docs.items()}
    n = len(terms)
    avg = sum(sum(c.values()) for c in terms.values()) / n
    if not avg:
        return None

    def score(c):
        length = sum(c.values())
        return sum(
            math.log((n + 1) / (0.5 + sum(t in d for d in terms.values())))
            * c[t]
            * 2.2
            / (c[t] + 1.2 * (0.25 + 0.75 * length / avg))
            for t in sorted(q)
        )

    ranked = sorted(((score(c), k) for k, c in terms.items()), reverse=True)
    top, key = ranked[0]
    # Require complete content coverage and reject competing full matches.
    if (
        not top
        or sum(q <= c.keys() for c in terms.values()) != 1
        or not q <= terms[key].keys()
    ):
        return None
    version, quote = docs[key]
    return {"source": key, "revision": version, "quote": quote}


def evaluate(expand):
    rows = read("knowledge")
    cases = read("cases")
    wrong = []
    answered = 0
    unsafe = 0
    for tenant, role, q, key, v in cases:
        result = ask(rows, tenant, role, q, expand)
        answered += bool(result)
        unsafe += bool(result and key is None)
        if ((result["source"], result["revision"]) if result else (None, None)) != (
            key,
            v,
        ):
            wrong.append(q)
    return dict(
        cases=len(cases),
        correct=len(cases) - len(wrong),
        answered=answered,
        answered_when_should_abstain=unsafe,
        errors=wrong,
    )


if __name__ == "__main__":
    for mode in (False, True):
        print(json.dumps({"aliases": mode, **evaluate(mode)}, indent=2))
    print(ask(read("knowledge"), "atlas", "staff", "train fare cap"))
