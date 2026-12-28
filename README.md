# Scoped retrieval for enterprise policies

Two organizations use the same policy names but reimburse different amounts. Can a search assistant answer a paraphrase without exposing the other organization's policies?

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

## Provenance

Independent, AI-assisted portfolio prototype inspired by the **Build and Deploy an Enterprise RAG** topic in Krish Naik Academy. All examples are synthetic. The implementation contains no downloaded course code, customer records or employer assets.
