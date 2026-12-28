# Incident AI — evidence-grounded incident guidance

A runnable Python reference project for applied AI and platform engineering. It retrieves synthetic runbook evidence for an incident, requests a structured advisory result from a provider, and validates the action and cited evidence before returning it. It does not execute operational actions.

## Run locally

Requires Python 3.10+; no third-party dependencies.

```sh
python incident_ai.py "502 gateway upstream timeout"
python -m unittest discover -s tests -v
python evaluate.py
```

The default offline provider is a deterministic test double, not an LLM. The optional OpenAI adapter requires a supported model, OPENAI_API_KEY and LLM_MODEL environment variables. Use only synthetic input with the live flag: `python incident_ai.py "llm schema validation failure" --live`. Live model calls have not been evaluated. The model API may incur charges.

## Architecture

```
Untrusted incident + tenant
    -> tenant-scoped lexical retrieval (weak/tied evidence -> human)
    -> provider interface (offline fixture or optional LLM)
    -> strict shape, cited-evidence and action-allowlist checks
    -> advisory result or human-review fallback
```

No real incident data, employer code, customer data, or secrets are included. The CLI tenant name is a demo selector, not authentication; production authentication/authorization must enforce the tenant. Treat model calls as untrusted and do not use the project to operate real services.

## Verification

- 16 unit tests cover selection, ambiguity, isolate scope, out-of-scope citations, malformed outputs, injection-like action attempts and provider timeout.
- 12 labeled synthetic cases compare expected and actual routing; offline results in eval_report.json. These are hand-written known cases, not independent quality data or live LLM accuracy.
- [GitHub Actions](https://github.com/arpit-sat/incident-ai/actions) runs the unit tests and offline evaluation on pushes and pull requests.

## Next milestones

1. Add a proper HTTP interface, auth-enforced tenant identity and request tracing; no external actions.
2. Replace lexical retrieval with an evaluated retrieval baseline, add held-out and adversarial data.
3. Compare real LLM providers on cost, latency, valid-output rate, evidence accuracy and abstention, documenting model/version and sample size.
4. Add bounded retries, rate limiting, timeout/circuit-breaker tests, privacy review and reproducible containerized deployment.

Created as an AI-assisted portfolio prototype. The included tests and offline evaluation are reproducible; this is not a production deployment or a live-model evaluation.
