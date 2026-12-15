# Product

## Vision

A self-hosted, extensible, provider-agnostic AI SRE that autonomously
investigates software incidents: it receives an alert, examines telemetry,
source code and change history, forms and tests hypotheses, and produces an
actionable report whose conclusions are backed by verifiable evidence.

It is an **investigation and diagnosis** platform. It is not a telemetry store
or a replacement for existing observability platforms.

## Goals

- Evidence-backed root-cause analysis, with an explicit *inconclusive* outcome
  when evidence is insufficient.
- Investigation sources (eventually): logs, traces, metrics, source code, Git
  history, deployments, infrastructure configuration, documentation,
  runbooks, historical incidents.
- Works across languages and environments; no required cloud provider,
  observability vendor, or LLM provider (long-term objective, not a reason
  for premature abstraction).
- A learning vehicle: each capability is built so its AI engineering
  mechanisms are understood, tested and documented.

## Non-goals

- Automated remediation, production changes, arbitrary shell execution, or
  automatic code modification. The agent is strictly read-only.
- Storing or replacing telemetry.
- Multi-provider support before it is justified (M1 uses the Anthropic API
  directly).

## Constraints and honesty notes

- Self-hosted does **not** mean free or local: with hosted models, incident
  data is sent to the model provider and inference is billed per token.
- A plausible model explanation is not a verified root cause.
- Development uses synthetic data and personal or public repositories only.

## Status

Only the M0 foundation exists. See `docs/PROGRESS.md` and `docs/ROADMAP.md`.
