# Retrieval safety and evidence isolation

[Project overview](README.md) · [Study design](RESEARCH.md) · [Results](research-results.json)

The repository column identifies where each experiment runs. Links to companion projects open the public research branch.

## Start here

| Capability | Repository and evidence | What to inspect |
|---|---|---|
| **Prompt injection testing** | [scoped-rag-eval](test_prompt_injection.py) | Test instruction-like queries and injected passages across access scopes. Visible quotes can still carry instructions to a downstream model. |
| **Deterministic and model-based graders** | [snowflake-incident-investigator](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/research-results.json) | The two graders agreed on five of six cases. Always failing would give the same agreement, so this judge cannot authorize a release. |
| **Human-in-the-loop evaluation** | [snowflake-incident-investigator](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/human_review.py) | A reviewer labels proposals before seeing either grade. Uncertain labels and disagreements need adjudication. No human scores are claimed. |
| **MCP and connector architecture** | [snowflake-incident-investigator](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/agent.py) | The Claude Agent SDK registers two read-only MCP tools with no caller-supplied arguments. The fixture determines the incident scope. [Revenue MCP server](https://github.com/umairmoinuddin/enterprise-ontology-semantic-layer/blob/b97e45e6c9809f1a26f3634d359da6c444c9dd4e/revenue_mcp.py). |
| **Tool-calling evaluation** | [snowflake-incident-investigator](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/research_policy.py) | Replay the actual tool sequence and check the proposed route. Removing one required read invalidated six otherwise correct answers. |
| **Agent tracing and observability** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/run.py) | One trace ID per run, unique tool spans, timings and outcomes. The regression runner also exports OpenTelemetry traces and Prometheus metrics. |

## Related research across the portfolio

| Capability | Repository and evidence | What to inspect |
|---|---|---|
| **Multi-agent concurrency** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/worker-trace.jsonl) | Nine tool spans from one run, with three workers active at peak. The workload is local and bounded. |
| **LLM-as-a-Judge** | [snowflake-incident-investigator](https://github.com/umairmoinuddin/snowflake-incident-investigator/blob/research/agent-evaluation/research_prompt.py) | Local Llama 3.2 graded six synthetic proposals in separate contexts. It rejected every proposal, including the one verified success. |
| **OpenAI Agents SDK** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/run.py) | Runner dispatches scripted local tools. A separate optional Llama planner chooses from three learning-rate grids. |
| **Reinforcement fine-tuning** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/post_training.py) | A supervised SQL classifier receives policy-gradient updates from an exact-action reward. No hosted foundation model was fine-tuned. |
| **Autonomous AI research loops** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/post-training.json) | The search adapts learning rates to validation results for at most three trials. It can retain the original checkpoint. |
| **Recursive self-improvement safeguards** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/oversight.py) | A simulation checks checkpoint age, role, explicit approval and a closed tool registry. No worker can promote a successor through this interface. |
| **Mechanistic interpretability** | [governed-text-to-sql](https://github.com/umairmoinuddin/governed-text-to-sql/blob/research/agent-evaluation/research-results.json) | Head patching and feature interventions test whether the gross-versus-net score changes on matched SQL inputs. |
| **Constitutional DPO and sparse autoencoders** | [applied-ai-evaluation-platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/neural.py) | A toy constitutional DPO study uses explicit role and ambiguity rules. A separate top-four sparse autoencoder measures feature effects on a two-layer classifier. [Preference rules](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/post_training.py). |
