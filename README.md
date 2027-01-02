<div align="center">

# Incident AI

**Evidence-grounded incident guidance with explicit human fallback.**

A small, runnable reference for building reliable applied AI workflows around operational incidents.

[Quickstart](#quickstart) · [Architecture](#architecture) · [Evaluation](#evaluation) · [Safety](#safety-and-scope) · [CI](https://github.com/arpit-sat/incident-ai/actions)

</div>

Incident AI turns a synthetic incident description into a structured, read-only recommendation backed by a runbook. It separates retrieval, model inference and output validation so that weak evidence or an invalid response results in human review rather than an invented operational instruction.

**Status:** AI-assisted portfolio prototype. Runs offline without dependencies or API keys; it is not a deployed incident-management service.

## What it demonstrates

| Capability | Implementation |
|---|---|
| Evidence-first retrieval | Tenant-scoped lexical matching; ambiguous or weak matches are withheld |
| Provider abstraction | Deterministic offline test double and optional OpenAI adapter |
| Structured recommendations | Strict action and evidence-ID schema checks |
| Policy enforcement | Only actions associated with the retrieved runbook are admissible |
| Safe failure path | Human review for insufficient evidence, invalid output or failed provider calls |
| Reproducible evaluation | Labeled synthetic routing cases and adversarial unit tests |

## Quickstart

Requires Python 3.10+. The offline path uses the standard library only.

```bash
git clone https://github.com/arpit-sat/incident-ai.git
cd incident-ai
python incident_ai.py "502 gateway upstream timeout"
```

Output:

```json
{
  "status": "advisory",
  "action": "inspect_gateway",
  "evidence_ids": ["demo-api"],
  "reason": "validated_runbook_recommendation"
}
```

Try an incident for which the system lacks evidence:

```bash
python incident_ai.py "unknown issue"
```

```json
{
  "status": "needs_human",
  "action": "review_manually",
  "evidence_ids": [],
  "reason": "insufficient_or_ambiguous_evidence"
}
```

The same workflow can be imported into Python:

```python
from incident_ai import OfflineProvider, assist

result = assist("demo", "postgres connection pool", OfflineProvider())
print(result.action)        # inspect_db_pool
print(result.evidence_ids)  # ('demo-db',)
```

### Optional live provider

The OpenAI adapter requires an `OPENAI_API_KEY` and an `LLM_MODEL` supporting its JSON-object response format. Set them securely in your environment. Use synthetic data only.

```bash
python incident_ai.py "llm schema validation failure" --live
```

Live calls can incur API charges and have not been evaluated. Offline mode does **not** perform real language-model inference.

## Architecture

```mermaid
flowchart TD
    A["Incident text + demo tenant"] --> B["Validate input"]
    B --> C["Scope runbooks + lexical ranking"]
    C -->|Unique match| D["Provider: offline / optional OpenAI"]
    D --> E["Validate exact JSON shape"]
    E --> F["Check evidence IDs + allowed action"]
    F --> G["Advisory recommendation"]
    B -->|Invalid input| H["Human review"]
    C -->|Weak or tied evidence| H
    D -->|Provider error| H
    E -->|Invalid schema| H
    F -->|Mismatch / out of scope| H
```

The retriever requires at least two matching terms and rejects tied top scores. The provider sees only the selected tenant-scoped evidence. Its output is treated as untrusted: unexpected fields, unknown or duplicate citations, and an action that does not match the evidence all fail validation.

The advisory action is a string identifier. It is never executed.

## Evaluation

```bash
python -m unittest discover -s tests -v
python evaluate.py
```

The committed [unit-test report](test_report.txt) records 16 passing tests; the [offline evaluation report](eval_report.json) records 12/12 matching routing decisions.

| Coverage | Examples |
|---|---|
| Normal routing | Gateway failures, database pools, queues, LLM output validation |
| Abstention | Unmatched incidents, single-term matches and tied scores |
| Isolation | Unknown tenant and cross-tenant evidence references |
| Untrusted outputs | Extra fields, duplicate citations, malformed types and disallowed actions |
| Resilience | Provider timeout and invalid input |

These are hand-written synthetic cases, not held-out data or measurements of live LLM quality. See the [evaluation cases](eval_cases.json) to inspect the expected answers. [GitHub Actions](https://github.com/arpit-sat/incident-ai/actions) is configured to run tests and the offline evaluation on pushes and pull requests.

## Repository map

| Path | Purpose |
|---|---|
| [incident_ai.py](incident_ai.py) | Runbooks, retrieval, provider interface, output validation and CLI |
| [evaluate.py](evaluate.py) | Synthetic routing evaluation |
| [eval_cases.json](eval_cases.json) | Labeled test scenarios |
| [eval_report.json](eval_report.json) | Recorded offline evaluation |
| [tests/](tests/) | Regression and failure-case tests |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | Verification workflow |

## Safety and scope

- Tenant names in the CLI are demonstration selectors, **not authenticated identities**.
- Input, runbooks and outputs are synthetic. No employer code, customer data or secrets are included.
- The application offers guidance only; it has no operational tool execution or remediation integration.
- The lexical retriever and deterministic fixture do not establish semantic retrieval quality or resistance to every prompt-injection attempt.
- The optional model adapter has a request timeout, but the prototype lacks production authentication, rate limiting, tracing and a tested deployment.

## Next steps

- Auth-enforced tenant identity and an HTTP interface with request tracing.
- Evaluated retrieval baselines with held-out and adversarial cases.
- Live-provider comparisons for latency, cost, valid-output rate, evidence accuracy and abstention.
- Bounded retry and circuit-breaker policies, privacy review and reproducible deployment.

This repository was created as an AI-assisted portfolio prototype. Its offline tests and evaluation are reproducible; it makes no claim of a production deployment or live-model performance.
