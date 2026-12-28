# Selective prediction and abstention in tenant-scoped RAG

[![BM25 found evidence for 51 more queries. Term overlap 194 / 300, BM25 245 / 300. The 17-point gain measures ranking. Access checks run separately.](story.png)](EXTERNAL.md)

[External evaluation on BEIR SciFact](EXTERNAL.md) · With 5,183 documents, BM25 found a judged relevant result in the top ten on 245/300 independently authored queries. Term overlap did so on 194/300. The paired bootstrap interval for the improvement was +12.33 to +21.67 percentage points. This tests ranking separately from the access checks below.

**How much does fixed alias expansion help?** On [40 new prompts across three access contexts](challenge_set.py), the literal retriever got 54/120 right and the frozen aliases got 85/120. Both withheld all 32 blocked requests. Even with aliases, 35 of 88 permitted requests went unanswered. Test better coverage before adding a more expensive ranker.

[Per-question outcomes](challenge-set.json) · Run `python challenge_set.py > observed.json`. This follow-up scores source selection and abstention. The original suite below also checks revision. The 120 decisions share 40 synthetic prompts and five topics.

**When should a retrieval assistant withhold an answer?** A learned classifier answered two ambiguous questions in every run. Requiring the existing retriever to confirm an eligible passage prevented both errors on the 16-case fixture.

[Research design and findings](RESEARCH.md) · [Recorded results](research-results.json) · [Experiment code](research_guard.py) · [Research capabilities](CAPABILITIES.md)

## My engineering decisions

- **Design** — I designed a retrieval test that scores finding the right source separately from refusing access.
- **Implementation** — I implemented [scoped retrieval](retrieval.py) and [compared literal matching with fixed aliases](challenge_set.py) across three access contexts.
- **AI assistance** — I used AI to help build the retrieval prototype with fictional policy examples.
- **What failed** — Aliases improved correct decisions from 54 to 85 out of 120, but still missed 35 of 88 answerable cases. Both methods withheld all 32 blocked requests.
- **Before production** — I’d test new wording from independent reviewers and rerun access checks whenever the policy index changes.

## Does a learned answerability check improve retrieval?

| Evidence | What to inspect |
|---|---|
| Source code | [Retriever](retrieval.py), [ranking experiment](ranking.py) and [guard](research_guard.py) |
| Reproducible experiment | [Run the comparison](evidence.py) and inspect its [recorded output](evidence.json). |
| Baseline | Literal retrieval scored 13/16. Domain aliases alone reached 16/16. Reranking and the guarded classifier each tied that simpler method. |
| Measured failure | Each standalone classifier run would answer two ambiguous requests. The guard withheld both. These are synthetic decisions, with no observed disclosure. |
| Architectural decision | Filter by tenant, role and current revision before ranking. Retain the alias baseline until another method improves results on independent questions. |
| Deployment evidence | [Local startup test](test_evidence.py) and [GitHub Actions runs](https://github.com/umairmoinuddin/scoped-rag-eval/actions/workflows/check.yml?query=branch%3Amain). No production deployment is claimed. |

<details>
<summary>Reproduce the result with Python 3.12 and the standard library</summary>

```sh
python evidence.py
python -m unittest -v test_evidence
```

Rerun retrieval and ranking, compare recorded decisions before and after the guard, then revoke staff access to a policy and check that it disappears.

The test copies only the listed source files and fixtures into a temporary directory, starts a separate Python process with site packages disabled and compares its output with the recorded JSON. The staged process runs with local fixture files. It does not exercise a production index, identity provider or downstream generative model.

</details>

## Prompt injection testing

[Direct and indirect tests](test_prompt_injection.py) check what happens when instructions appear in a question or a retrieved passage. Ineligible passages cannot affect the selected answer in these cases. An eligible passage can still contain instructions. The retriever returns a quotation, so any downstream model must treat that quotation as untrusted data.

## Tenant-aware retrieval for enterprise policies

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

## Does a more expensive ranker earn its place?

[The alternative ranker](ranking.py) combines weighted word overlap and character trigrams using reciprocal rank fusion. It reranks for term coverage and withholds ambiguous matches. Authorization and revision selection run before lookup. The bounded index key includes tenant, role and the visible revision snapshot. It stores synthetic document terms in process, never caller questions or answers. A revoked revision stops matching. Old entries can remain in memory until eviction.

Run `python evaluation.py` to compare this experiment with literal and alias retrieval. Nine cases have exactly one relevant document. Recall@3, MRR and nDCG@3 all reach 1.0 on those nine. The other seven require abstention. Each returned quote must match the source and revision exactly. The original alias method already solved all 16 cases, so these results do not establish a quality advantage.

Run `python benchmark.py` to alternate 1,024 indexed and 1,024 uncached lookups on the same inputs. [The local sample](cache-latency.json) measures the two paths through the alternative ranker in microseconds. The benchmark fails on any change to retrieved candidates or answers. Keep the simple alias method as the default until broader evaluations favor a change.

[Compare the five project evaluations and remaining gaps](https://github.com/umairmoinuddin/applied-ai-evaluation-platform).
