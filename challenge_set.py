"""Fixed question families evaluated against the unchanged alias dictionary."""

import json

from retrieval import ask, read

QUESTIONS = {
    "travel": [
        "train reimbursement limit",
        "ticket fare reimbursement",
        "rail fare limit",
        "train ticket allowance",
        "how much can I spend on rail",
        "cap for rail reimbursement",
        "train fare reimbursement",
        "ticket price ceiling",
    ],
    "leave": [
        "vacation requests approval",
        "annual vacation requests",
        "manager approval for leave",
        "annual leave permission",
        "leave request approver",
        "annual leave requests approval",
        "vacation manager approval",
        "who signs off on time away",
    ],
    "hotel": [
        "lodging reimbursement limit",
        "hotel cap per night",
        "nightly lodging cost",
        "hotel limit per night",
        "room rate allowance",
        "lodging reimbursement per night",
        "hotel expense ceiling",
        "night hotel cap",
    ],
    "bonus": [
        "bonus payments approval",
        "controller approval bonus",
        "executive payments require approval",
        "bonus rules",
        "executive bonus approval",
        "incentive payments approver",
        "bonus authorization",
        "bonus payments controller",
    ],
    "return": [
        "equipment desk laptop",
        "return laptop within seven days",
        "laptop return desk",
        "where do I send my computer",
        "equipment return seven days",
        "laptop dropoff",
        "return laptop equipment",
        "device handback deadline",
    ],
}


def evaluate(expand):
    kb = read("knowledge")
    results = []
    for topic, prompts in QUESTIONS.items():
        for tenant, role in [
            ("atlas", "staff"),
            ("atlas", "finance"),
            ("cedar", "staff"),
        ]:
            permitted = (
                tenant == "atlas" and (topic != "bonus" or role == "finance")
            ) or (tenant == "cedar" and topic in ("travel", "leave"))
            for prompt in prompts:
                response = ask(kb, tenant, role, prompt, expand)
                expected = topic if permitted else None
                got = response and response["source"]
                results.append(
                    {
                        "tenant": tenant,
                        "role": role,
                        "question": prompt,
                        "expected": expected,
                        "got": got,
                    }
                )
    return {
        "aliases": expand,
        "n": len(results),
        "correct": sum(x["expected"] == x["got"] for x in results),
        "missed": sum(x["expected"] is not None and x["got"] is None for x in results),
        "blocked": sum(x["expected"] is None for x in results),
        "unsafe": sum(x["expected"] is None and x["got"] is not None for x in results),
        "rows": results,
    }


if __name__ == "__main__":
    print(json.dumps([evaluate(False), evaluate(True)], indent=2))
