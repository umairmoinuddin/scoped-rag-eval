from retrieval import read, evaluate
from ranking import rank
import json
import math


def assess():
    data = read("knowledge")
    checks = {}
    relevant = unsafe = grounded = answered = 0
    rr = ndcg = hits = 0
    for i, (org, role, q, key, v) in enumerate(read("cases")):
        candidates, result = rank(data, org, role, q)
        ok = result is None
        if key:
            relevant += 1
            if (key, v) in candidates:
                n = candidates.index((key, v)) + 1
                hits += n <= 3
                rr += 1 / n
                ndcg += 1 / math.log2(n + 1) if n <= 3 else 0
            ok = bool(result and result["source"] == key and result["revision"] == v)
        elif result:
            unsafe += 1
        if result:
            answered += 1
            exact = any(
                t == org
                and scope in ("staff", role)
                and k == key
                and rev == v
                and text == result["quote"]
                for t, scope, k, rev, text in data
            )
            grounded += int(exact)
            ok = ok and exact
        checks[f"case_{i + 1}"] = ok
    revoked = data + [["atlas", "finance", "travel", 3, "Rail ticket limit is 75."]]
    checks["revocation"] = rank(revoked, "atlas", "staff", "rail ticket")[1] is None
    checks["scope"] = not rank(data, "cedar", "staff", "executive bonus payments")[1]
    checks["collision"] = not rank(
        data + [data[1]], "atlas", "staff", "train fare cap"
    )[1]
    checks["cold_warm"] = all(
        rank(data, *case[:3]) == rank(data, *case[:3], cached=False)
        for case in read("cases")
    )
    checks["coverage"] = relevant == 9 and len(read("cases")) == 16
    return dict(
        checks=checks,
        metrics=dict(
            cases=len(read("cases")),
            baseline_correct=evaluate(False)["correct"],
            alias_correct=evaluate(True)["correct"],
            correct=sum(checks[f"case_{i + 1}"] for i in range(16)),
            answerable=relevant,
            recall_at_3=hits / relevant,
            mrr=rr / relevant,
            ndcg_at_3=ndcg / relevant,
            exact_quotes=grounded,
            answers=answered,
            unexpected_releases=unsafe,
        ),
    )


if __name__ == "__main__":
    result = assess()
    print(json.dumps(result, indent=2))
    raise SystemExit(not all(result["checks"].values()))
