# When should a retrieval assistant withhold an answer?

## Prompt injection testing at the retrieval boundary

Run `python -m unittest test_prompt_injection`. The suite checks three requests, two out-of-scope document variants and one visible document containing an instruction. The last case deliberately preserves the instruction in a quote. This demonstrates why filtering by tenant alone cannot establish downstream prompt safety.

## Deterministic and model-based graders

The [retrieval guard](research_guard.py) checks document identity and revision. The [companion grader comparison](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/RESEARCH.md) shows why a model score alone is insufficient. Human-in-the-loop evaluation should examine inappropriate answers separately from missed answers.

[Project evidence and related studies](CAPABILITIES.md)

## Paired evaluation

The [case generator](research_cases.py) uses role, tenant, question text and overlap counts from visible documents. A transformer predicts answer or abstain. I then apply the [retrieval guard](research_guard.py) to exactly those predictions. It can veto an answer but cannot grant access to more documents.

| System | Correct | Answered | Answered when abstention was required |
|---|---:|---:|---:|
| Classifier alone | 14/16 | 11 | 2/7 |
| Existing retriever with aliases | 16/16 | 9 | 0/7 |
| Classifier plus retriever | 16/16 | 9 | 0/7 |

## Error analysis

“Reimbursement limit” matches more than one policy. “Approval” supplies only one content term. Both require abstention under the [existing rule](retrieval.py). These are simulated decisions. No restricted text was released.

The neural stage added no measured accuracy over the retriever alone. I would retain the simpler baseline until a larger, independently labeled evaluation shows a benefit. The separate ranking study in the README tests a different intervention.

## Reproduce the study

Use the matching research versions of the six repositories listed in the [evaluation platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/tree/research/agent-evaluation). From the platform root, install the dependencies in `acceleration/requirements.txt` with Python 3.12. Place all six checkouts under one parent directory.

```sh
python acceleration/run.py .. runs/fixed --age-days 15 --approved-simulation
```

The age and approval flags simulate a checkpoint policy. The [recorded results](research-results.json) use seeds 11, 29 and 47 on the same synthetic cases. Repeated seeds measure training variability and do not increase the number of independent cases.
