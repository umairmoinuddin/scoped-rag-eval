# Tenant-aware retrieval for enterprise policies

Atlas reimburses 120 credits for a rail ticket. Cedar reimburses 300. I filter by tenant, revision and role before ranking so that another organization’s policies cannot influence the answer.

![Vocabulary aliases recover three of sixteen decisions](preview.png)

On [16 synthetic questions](cases.json), adding five vocabulary mappings recovered three missed answers. Both versions withheld answers in all seven cases that required abstention. The [retriever](retrieval.py) returns a quoted passage and its revision.

## Quick start

Python 3.10+ with the standard library is sufficient for the local run.

    python3 retrieval.py
    python3 -m unittest -v

| Variant | Correct decisions | Answered | Incorrectly answered blocked cases |
|---|---:|---:|---:|
| Literal tokens | 13/16 | 6 | 0/7 |
| Five domain aliases | 16/16 | 9 | 0/7 |

The [suite](cases.json) is small and the aliases were designed against these examples. These are regression results. Generalization requires unseen phrasing and independently labeled cases.

## Trace a failure

Ask **train fare cap** as Atlas staff. The literal system abstains. The alias layer maps the question to rail, ticket and limit. Atlas travel revision 2 supplies 120 credits. The old 80-credit revision and Cedar's 300-credit policy are excluded before scoring. The question **reimbursement limit** matches both travel and hotel, so even the higher-ranked result is withheld.

~~~mermaid
flowchart LR
  A[Trusted tenant and role] --> B[Latest revision per tenant and document]
  B --> C[Role filter]
  C --> D[BM25 ranking]
  Q[Question and aliases] --> D
  D --> E{Unique full token coverage?}
  E -->|Yes| F[Quote plus source revision]
  E -->|No| G[Abstain]
~~~

## Architecture decision

Compute the corpus statistics after filtering so another tenant's records cannot change the ranking. The conservative coverage rule loses recall. Quotes avoid generative drift but cannot synthesize multiple documents. Numeric questions are rejected. The English tokenizer and fixed aliases can misread other languages and negation.

For deployment, bind identity server-side, enforce tenant scope at storage, test revocation under a real identity and compare a semantic retriever against this baseline on held-out questions. Keep the revision check at answer time. The [recorded output](results.json) is consumed by model-release-review. The tests also check that this snapshot matches the executable evaluator.

## Project notes

An independent prototype by [Umair Moinuddin](https://github.com/umairmoinuddin) using synthetic data. [Implementation background](ORIGIN.md)
