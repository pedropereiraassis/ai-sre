# Roadmap

Product capabilities and learning objectives, by milestone. Only M0 and M1
have detailed acceptance criteria; later milestones are direction, not
commitments, and will be refined from what we learn.

Status legend: **Done**, **In progress**, **Planned**, *Exploratory*.

## M0: Project foundations (Done, 2026-12-15)

Product: repository, tooling, CI, shared agent instructions, documentation.
Learning: modern Python project layout, uv, typing, pytest, Python vs Node
tooling.

Acceptance criteria:

1. `uv sync --locked` succeeds on a clean checkout; `uv.lock` and
   `.python-version` are committed.
2. `uv run ai-sre --version` prints the package version.
3. `ruff check`, `ruff format --check`, `mypy` (strict) and `pytest` pass.
4. Tests need no network or credentials; no runtime dependencies.
5. CI runs the same checks with locked dependencies, pinned actions,
   read-only permissions and no secrets.
6. `AGENTS.md`, `CLAUDE.md`, product docs and ADRs exist and agree.
7. Instruction-consistency tests pass, and a manual check in both Claude Code
   and Codex is recorded in `docs/PROGRESS.md`.
8. `.gitignore` excludes secrets without excluding synthetic fixtures or
   example configs.

All eight were met; evidence and remaining limitations are recorded in
`docs/PROGRESS.md`.

## M1: First investigation agent (Planned)

Product: a CLI agent that investigates a known bug in a synthetic application
using local logs and source code, dynamically choosing read-only tools, and
returns a structured report with traceable evidence.

Learning: Anthropic Python SDK, Messages API, system prompts, tool definitions,
client-side tool execution, tool-use/tool-result handling, stop reasons, a
hand-written agent loop, structured outputs, basic agent testing.

Constraints: the agent loop is written directly against the Anthropic SDK
(no LangChain/LangGraph). Revisit the official Claude API skill and the Claude
Platform docs MCP server during M1 planning.

Open decision for M1 planning: **model and effort**. Choose from current
availability, capabilities, pricing and evaluation results. Claude Sonnet 5.5
is a candidate development baseline with Opus 5.5 for comparison. Model and
effort are configuration, not coupled to investigation logic. (The models
that Claude Code and Codex use to *develop* this project are unrelated.)

Acceptance criteria:

**Scenarios and isolation**
1. At least two synthetic scenarios: (A) a known bug with sufficient evidence;
   (B) insufficient evidence, where the correct result is *inconclusive*.
2. Each scenario separates an **investigation workspace** (logs, source code)
   from **evaluator-only data** (ground truth, expected outcome, metadata).
   Evaluator-only data lives outside every path the tools can reach.
3. Tools are narrow and read-only (e.g. search logs, read a log range, list
   source files, read a file range, search source). Access is confined to the
   authorized workspace in code: resolved paths must stay inside the
   workspace; path traversal, absolute paths and symlinks resolving outside
   it are rejected.

**Execution safety (basic, from the first version)**
4. Explicit limits: maximum model calls/iterations, `max_tokens` per request,
   bounded tool-result size, request timeouts.
5. Cumulative token usage is tracked from actual API `usage` data. Monetary
   cost is computed separately from published pricing and labeled as an
   estimate.
6. Every run ends in an explicit status, distinguishing at least:
   completed with *root cause identified*, completed *inconclusive*,
   *limit reached*, *invalid model response*, *refusal*, and *execution
   error*. An inconclusive investigation is never conflated with a failure.
7. Stop reasons and tool-call contracts for the selected SDK version and API
   features are handled explicitly; no non-`tool_use` response is assumed to
   be a successful completion. Tool failures return error tool results.

**Report validation: three distinct layers**
8. *Schema validation*: the report conforms to a typed schema (Pydantic).
9. *Evidence validation*: every evidence reference exists and was actually
   retrieved in this run. Tool results receive runtime-generated evidence IDs
   recorded in a ledger; the report may cite only ledger IDs; a deterministic
   validator rejects unknown IDs and source ranges never retrieved. The model
   cannot fabricate references. A report that claims *root cause identified*
   must cite at least one valid evidence reference retrieved during that
   investigation; an empty evidence collection fails validation for a
   root-cause finding (it must not pass vacuously).
10. *Root-cause evaluation*: the conclusion is compared against the scenario's
    ground truth by the evaluator, outside the agent. Valid evidence
    references do not by themselves establish that the conclusion is correct
    or that the evidence is relevant, so deterministic reference validation
    (9) and root-cause correctness evaluation (10) are separate steps with
    separate results.

**Testing**
11. Offline, deterministic tests with a scripted fake model client cover the
    loop, tool dispatch, limits, path confinement, invalid reports, evidence
    validation and stop-reason handling. CI needs no credentials.
12. Live runs are explicitly opt-in, manual and subject to an approved
    budget. Initial live evaluation: at least three independent runs per
    scenario (three for scenario A, three for scenario B). Target: scenario A
    identifies the seeded root cause with valid evidence and scenario B ends
    inconclusive. Every run is recorded in `docs/PROGRESS.md`: outcome
    (including failed runs and inconclusive results), token usage and
    estimated cost. These are smoke evaluations, not statistically robust
    reliability benchmarks (that is M2/M6 work).

## M2: Reliable investigation agent (Planned)

Product: stronger reliability and evaluation. Retry strategies and richer
tool error handling; context limits and token/cost budgets; stronger evidence
validation (e.g. quoted content matches retrieved content; claims are covered
by evidence); repeatable evaluation scenarios with known outcomes, run as a
regression suite; tracing of agent runs; prompt-injection defenses for
untrusted telemetry and code.

Learning: context engineering, reliable tool design, prompt engineering,
error handling and retries, guardrails, budgets, agent observability,
deterministic and model-based evaluation, evaluation-driven development.
Revisit ty as the type checker (ADR 0001).

## M3: LangChain and LangGraph (Planned)

Stateful investigation workflow with explicit control flow, persistence and
checkpointing; justified model-provider abstraction; comparison with the M1/M2
SDK baseline, whose behavior is preserved through tests and Git history.
Learning: LangGraph state, nodes, edges, routing, durable execution,
interrupts, framework trade-offs.

## M4: Real observability integrations (Planned)

Incremental integrations for logs, traces, metrics, Git and deployment
metadata; integration contracts from real provider requirements; evaluate
Grafana Loki, Tempo, Prometheus and the OpenTelemetry Demo; MCP concepts.

## M5: Autonomous incident investigation (Planned)

Alerts/webhooks trigger investigations; deduplication; persisted state and
results; notifications. Evaluate FastAPI, PostgreSQL, Docker Compose and
worker/queue technologies when needed.

## M6: Agent reliability lab (Planned)

Fault injection with known ground truth; measure quality, evidence accuracy,
false positives, inconclusive rate, latency and cost; regression evaluations;
model comparison; statistical variability. Consider the OpenTelemetry
Astronomy Shop demo and open-source AI SRE projects as baselines.

## M7: Knowledge and advanced capabilities (*Exploratory*)

Runbooks, documentation and historical incidents via retrieval; specialized
agents only when evaluations show a benefit. Candidates: pgvector, LangGraph,
MCP, prompt caching. No RAG or multi-agent design merely for its own sake.

## M8: Production-ready self-hosted platform (*Exploratory*)

Configuration, dashboard, deployment, security hardening, operational
monitoring, additional LLM and observability providers. Candidates: Next.js,
Docker Compose, PostgreSQL, GitHub Actions.
