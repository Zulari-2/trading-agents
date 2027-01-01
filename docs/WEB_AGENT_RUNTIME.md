# Web-App Agent Runtime Specification

## Purpose

This document defines how the trading firm's AI agents run in first-party web applications rather than through model-provider APIs. It preserves cold-boot statelessness and GitHub as the shared brain.

This specification is a target design. A platform capability is considered implemented only after its connector, permissions, scheduling behavior, and write path have been configured and tested.

## 1. Runtime contract

Every invocation is a disposable worker:

- It starts without relying on prior conversation memory.
- It reads its current role contract, prompt, skills, schemas, system state, task and relevant input artifacts from GitHub.
- It uses only the tools allowed for its role.
- It writes a structured result and execution log to GitHub.
- It ends after one bounded task.

The durable state is externalized into versioned repository artifacts and, for exchange execution, the gateway's transactional event store. Conversation history is not a source of truth.

## 2. Platform responsibilities

| Platform | Agent roles | Required configuration |
|---|---|---|
| Gemini web app | Technical Analyst and Risk Manager | Native scheduled task where available; GitHub MCP/connector; approved market-data MCP; role-specific skills |
| ChatGPT web app | Sentiment Analyst and Auditor | Native scheduled task where available; GitHub connector; news/sentiment MCP and web search; role-specific skills |
| Claude web app | Trader (if selected) and sole Execution Agent | Native supported task/scheduling mechanism; GitHub MCP; restricted Execution MCP for Execution Agent only; execution skill |
| GitHub Actions | Deterministic services only | Data pipeline, schema checks, risk engine, gateway deployment, watchdogs, tests, reporting; no LLM API invocation |

The exact platform assignment may be changed in configuration, but the Execution Agent must remain Claude and no other agent may receive the execution connector.

## 3. Wake-up and scheduling

A platform-native scheduled task starts each agent. The schedule should be staggered so that upstream artifacts are available before downstream agents run.

Suggested initial cadence:

| Task | Suggested cadence | Dependency |
|---|---:|---|
| Data pipeline | Every 15 minutes | None |
| Technical Analyst | Every 30 minutes, after data pipeline | Fresh market snapshot |
| Sentiment Analyst | Hourly | News/sentiment sources |
| Trader | Every 30 minutes, after analysts | Fresh technical and sentiment signals |
| Risk Manager | On new proposal, or next supported scheduled run | New proposal |
| Claude Execution Agent | On approved execution task, or frequent supported scheduled run | APPROVED review and current risk state |
| Auditor | Weekly and after reconciled close | Ledger and outcomes |
| Deterministic watchdog | Every 5 minutes | Heartbeats and service state |

A web app may not provide event-driven wake-up or unattended background execution on every plan. Where a platform cannot support a required trigger, use a supported scheduler/notification bridge that opens or queues a task in that web app. Do not claim the agent is continuously running. If the agent cannot be woken within the proposal's expiry window, the proposal expires and no trade is placed.

GitHub Actions can validate, queue, notify, and operate deterministic services. It must not call Anthropic, OpenAI, or Gemini model APIs as a hidden substitute for the web-app agent.

## 4. GitHub connector permissions

Use per-agent GitHub identities or connector scopes where available.

| Role | Read | Write |
|---|---|---|
| Technical Analyst | market data, technical instructions, config, system status | `signals/technical/**`, own heartbeat/run record |
| Sentiment Analyst | market data, sentiment instructions, config, system status | `signals/sentiment/**`, own heartbeat/run record |
| Trader | analyst signals, portfolio/ledger, config, system status | `orders/proposals/**`, own heartbeat/run record |
| Risk Manager | proposals, portfolio/ledger, risk config, system status | `orders/reviews/**`, own heartbeat/run record |
| Claude Execution Agent | approved proposals/reviews, execution state, risk config, reports | execution intents and results through gateway; own logs |
| Auditor | reports, ledger, signals, proposals, reviews, reflections | `reports/reflections/**`, improvement PRs |

If a platform connector cannot restrict writes to individual folders, put the agent behind a gateway or workflow that validates the target path and artifact schema. Never give broad repository admin permissions merely for convenience.

## 5. MCP, plugins, and skills

Tools are granted by role, not by convenience.

- **Technical Analyst:** read-only market-data and technical-analysis MCP tools; no exchange account or trading tools.
- **Sentiment Analyst:** read-only news, social, sentiment and market-context tools; cite source URLs and timestamps.
- **Trader:** GitHub and read-only research/context tools; no execution tools.
- **Risk Manager:** GitHub and read-only portfolio/risk inputs; no execution tools.
- **Claude Execution Agent:** GitHub plus the restricted Execution MCP gateway. No general-purpose browser automation against the exchange and no raw secret access.
- **Auditor:** GitHub read access and PR creation; no ability to merge protected changes or execute trades.

Skills define how to use tools and how to produce artifacts. Skills do not grant permissions. Tool permissions are enforced by connector scopes and the gateway, not by prompt text.

Remote MCP endpoints are required for cloud web-app clients. Local stdio MCP servers are not reachable from a hosted web app unless the provider explicitly offers a secure remote bridge. Each MCP server must be reviewed for ownership, maintenance, data handling, tool scope, prompt-injection exposure, and credential storage before use.

## 6. Claude Execution Agent task protocol

On each wake-up Claude:

1. Reads `agents/execution-agent/AGENT.md`, its current skill and prompt version.
2. Reads system status, kill-switch state, mode, risk configuration, pending tasks, approved reviews, current positions and latest reconciliation watermark.
3. Selects only an unexpired proposal with a matching APPROVE review and complete input lineage.
4. Requests current balances, symbol filters, open orders and market context through read-only Execution MCP tools.
5. Creates an execution plan with order type, limit/price bounds, quantity, expiry, rationale and idempotency key.
6. Submits the plan to the gateway. The gateway independently validates approval, freshness, balances, symbol filters, limits, duplicate state, and live-mode authorization.
7. If accepted, monitors order state through subsequent tool calls. It can cancel/replace within the configured policy; each action is separately validated and logged.
8. Records actual exchange order IDs, fills, fees, and state transitions. Partial fills are recorded incrementally.
9. Ends the invocation after reaching a stable checkpoint or a bounded time/tool-call budget. The next invocation cold-boots and resumes from persisted state.

Claude cannot override a rejection, kill switch, risk limit, expired proposal, or reconciliation hold. It must not retry an uncertain submission until the gateway has queried the exchange using the original client order ID.

## 7. Execution MCP gateway contract

The gateway is a separate deterministic service, not an LLM. It holds Binance API credentials in a server-side secret manager and exposes only typed operations:

Read-only:
- account balances and available Spot balances
- symbol filters and trading status
- open orders and order status
- recent fills and trade history
- reconciled positions and gateway state

Mutating:
- submit allowlisted Spot order
- cancel a known order belonging to this system

Do not expose arbitrary URL fetches, raw signed requests, withdrawals, transfers, margin, futures, subaccount administration, or API-key management.

Every mutation requires a unique idempotency key and a complete execution intent. The gateway checks the owner-controlled live-mode flag, kill switch, approved proposal/review linkage, expiry, balances, limits, exchange filters, and current reconciliation state. It stores the intent transactionally before submission and records the exchange response. Timeouts are resolved by querying exchange state, not by blind resubmission.

## 8. Cold-boot artifact contract

Every run log should contain:

- `run_id`, agent name, platform, model identifier if exposed by the UI, prompt/skill version
- start/end timestamps and task trigger
- input artifact paths and commit SHA
- tool names used and source provenance
- output artifact paths and commit SHA
- status: success, no-op, blocked, failed, or needs-human-operations
- concise decision summary and structured error information

Do not attempt to persist hidden chain-of-thought. Store concise rationale, evidence, decision factors, and tool provenance instead.

## 9. Failure behavior

| Failure | Required behavior |
|---|---|
| Agent not woken or schedule missed | Mark overdue; expire task/proposal; no trade |
| GitHub connector unavailable | No output; retry on next wake; no execution |
| MCP tool unavailable | Fail closed; do not infer missing state |
| Stale market data | Block new entries |
| Missing/expired approval | Reject execution request |
| Kill switch active | Reject new orders and follow deterministic cancellation policy |
| Binance timeout | Query by client order ID before any retry |
| Partial fill | Persist incremental fill and remaining quantity |
| Position mismatch | Enter reconciliation hold; block new entries |
| Invalid JSON/schema | Reject artifact and open operational alert |
| Claude reaches task budget | Persist checkpoint; resume in next cold boot |

## 10. Acceptance tests

Before enabling live Spot execution, verify:

- Each web agent can cold-boot from GitHub with no prior chat context.
- Each role can read its inputs and write only its permitted outputs.
- No model-provider API key or API invocation is needed for agent reasoning.
- GitHub changes trigger or queue the intended downstream tasks where supported.
- Unsupported wake-up behavior is detected and produces an overdue/expired state.
- Claude alone can access the execution connector.
- The gateway rejects unauthorized symbols, unsupported order types, excessive sizes, stale proposals, missing reviews, duplicate intents, and all requests while the kill switch is active.
- Binance testnet scenarios cover partial fills, rejects, cancel/replace, timeout ambiguity, rate limits, restart recovery, and reconciliation.
- No test path can withdraw or transfer funds.
- Live mode remains off until the separate activation gates in `ARCHITECTURE.md` are satisfied.


## 11. Selected MCP and skill assignments

The selected per-agent servers, verified skill URLs, compatibility notes, and unverified references are maintained in [AGENT_TOOLING_CATALOG.md](AGENT_TOOLING_CATALOG.md). That catalog is authoritative for the initial toolset. Agent 6 is the new Claude Spot Execution Agent; it receives GitHub MCP plus the restricted execution gateway MCP, never the general Binance trading/account MCP.


## 12. ChatGPT interactive control room

When Scheduled-task capacity is exhausted, an operator may manually invoke the existing role contracts in a normal ChatGPT conversation. This is an on-demand invocation, not a persistent worker or event listener. The assistant must cold-boot from the repository for each invocation, follow the exact role-specific tool boundary, and report whether the result was actually persisted.

See [CHATGPT_CONTROL_ROOM.md](CHATGPT_CONTROL_ROOM.md) for the current account integration inventory, manual invocation commands, role boundaries, credential rules, and operational status reporting. This interactive path does not change the designated platform or authority of any agent: Agent 6 remains Claude-only for execution, and ChatGPT may perform preflight only until the restricted gateway is deployed and explicitly authorized.


## 12. Manual invocation is a first-class trigger

Every role can be invoked manually by the owner in its assigned web app. The manual run follows exactly the same ORIENT/VERIFY/ACT/COMMIT/LOG/DIE protocol as a scheduled run. It loads Central Mind, the shared skills, the role-specific pack, role contract, prompt, schema, state, input artifacts, previous agent memory summary, recent immutable run records, unresolved issues and reflections.

The owner may also invoke a manual preflight from ChatGPT for any role, but ChatGPT must not claim to be running Gemini or Claude. In particular, Agent 6's actual execution authority remains Claude-only; ChatGPT can only inspect and prepare preflight until the restricted gateway is deployed.

## 13. Repository-owned skill architecture

- Mandatory shared skills: `skills/central-mind/`, `skills/shared/`.
- Role-specific packs: `agents/<agent>/skills/README.md` and the referenced `SKILL.md` files.
- Skill registry: `skills/README.md`.
- Installation guide: `docs/AGENT_SKILL_INSTALLATION.md`.
- Manual operating model: `docs/MANUAL_OPERATING_MODEL.md`.

A loaded skill is instruction material only. MCP servers must be separately connected and authorized in the corresponding web app. Each run must inspect actual tool availability and record which tools were used. If GitHub is not connected or write permission is absent, the agent may not claim Central Mind was updated.

## 14. Central Mind memory protocol

The shared memory navigation summaries are in `state/agent-memory/<agent>.md`. Immutable invocation records are in `state/agent-runs/<agent>/<run-id>.json`. Each agent reads its summary, the latest five run records where available, pending tasks, agent-specific open issues and the latest reflection on every cold boot. Each run writes an immutable record even for NO_TRADE, VETO, BLOCKED or FAILED outcomes when the connector allows it. The summary is a short index; original outputs and run records remain the detailed truth. See `skills/central-mind/SKILL.md`.
