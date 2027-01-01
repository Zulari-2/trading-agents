# Architecture

This is the operational architecture for the stateless, web-app-based multi-agent trading firm. The detailed product and tool rationale is maintained in the AI Trading Ecosystem blueprint.

## Mission and operating decisions

- **Trading venue:** Binance Spot only. No margin, leverage, futures, withdrawals, or transfers.
- **AI runtime:** agents use their respective first-party web applications (ChatGPT, Claude, Gemini) and platform-supported skills, MCP connectors, plugins, and web tools. Do not call model-provider LLM APIs from the agent runner.
- **Execution authority:** Claude's web-app Execution Agent is the sole AI authorized to request trade execution. It may place, monitor, amend, cancel, and close Spot orders through a restricted execution MCP gateway after deterministic checks.
- **Shared brain:** this GitHub repository is the durable source of truth for instructions, inputs, outputs, task state, decisions, and audit history.
- **Statelessness:** every agent invocation starts cold, reads the repository to reconstruct context, performs one bounded assignment, persists its artifacts, and ends. No agent relies on private conversational memory.
- **Human authority:** the owner controls configuration, secrets, risk limits, branch protection, emergency stop, and activation of live trading. This does not mean per-trade approval once live autonomous operation has been explicitly enabled.

## Design principles

1. **Web-app agents, not LLM API workers.** A model is invoked in its own web application. The repository's deterministic services may use ordinary data/exchange APIs, but must not silently substitute an LLM API for a web-app agent.
2. **Repository as shared brain.** Git files and GitHub issues are the durable coordination and audit layer. Every decision is linked to the input commit and prompt/skill version.
3. **Cold boot and die.** An agent reads its role contract, system state, relevant inputs, unresolved tasks, and latest reflection; it writes its output and run log; then it terminates.
4. **Deterministic core, intelligent periphery.** Market calculations, schema validation, risk limits, order validation, state transitions, and reconciliation are code. LLMs interpret and plan within those constraints.
5. **Claude is the only execution agent.** Other agents can recommend or veto proposals but cannot access execution tools.
6. **Fail closed.** Missing, stale, conflicting, malformed, or unreconciled data means no new order. Unknown states never default to a trade.
7. **Least privilege.** Each web-app agent receives only the GitHub/MCP/plugin scopes needed for its role. Only the execution gateway can access Binance trading credentials.
8. **No withdrawals or transfers.** The execution gateway exposes only explicitly allowlisted Spot trading and account-read operations. Withdrawal, transfer, margin, futures, and arbitrary signed-request tools do not exist.
9. **Paper first; live is an explicit operational mode.** Live execution remains disabled until the owner enables it after backtesting, paper trading, security review, and operational acceptance.
10. **Auditable, idempotent transitions.** Every proposal, review, execution intent, exchange order, fill, reconciliation, and close is persisted with unique IDs and idempotency keys.

## Runtime model: web-app agents

Each agent runs as a bounded task in its platform's web application:

1. A platform-native scheduled task or supported external wake-up starts the agent. The schedule is configured in that platform; GitHub Actions must not call a model-provider API as a substitute.
2. The agent connects to the repository through the GitHub MCP server/plugin or another approved GitHub connector.
3. It reads its `agents/<name>/AGENT.md`, prompt/skill instructions, `state/system-status.json`, relevant input artifacts, unresolved tasks, and latest reflection.
4. It uses only the MCP servers, skills, plugins, and web tools explicitly allowed by its role contract.
5. It writes structured outputs to its designated folder, updates its heartbeat/run record, and records the commit SHA and tool/source provenance.
6. It stops. A later invocation reconstructs state from GitHub.

**Scheduling limitation:** a web application is not a continuously running daemon. Native scheduled-task support, background execution, connector availability, and wake-up behavior differ by provider, plan, and platform. Do not assume a GitHub push can wake a web-app agent unless a supported integration is configured and tested. If a platform cannot guarantee a required trigger, mark the task delayed/overdue and fail closed; do not silently replace it with an LLM API worker.

## Agent roster

| Agent | Web runtime | Responsibilities | Allowed tools | Writes |
|---|---|---|---|---|
| Technical Analyst | Gemini web app | Interpret prepared OHLCV, indicators, structure, levels, and multi-timeframe context | GitHub connector; approved market-data/technical MCP; relevant skills | `signals/technical/` |
| Sentiment Analyst | ChatGPT web app | News, social, Fear & Greed, funding/event-risk interpretation with cited sources | GitHub connector; approved news/sentiment MCP and web search | `signals/sentiment/` |
| Trader / Synthesizer | Claude or ChatGPT web app (configured explicitly) | Combine validated signals, portfolio state, and trade history; propose one trade or NO_TRADE | GitHub connector; read-only data tools | `orders/proposals/` |
| Risk Manager | Gemini web app | Independently approve/veto proposals against portfolio and risk configuration | GitHub connector; read-only inputs | `orders/reviews/` |
| Execution Agent | **Claude web app only** | Turn an approved, current proposal into an execution plan; request permitted Binance Spot actions; monitor and reconcile order lifecycle | GitHub connector; restricted Execution MCP only; execution-specific skills | `orders/executions/`, `ledger/`, `state/` via gateway workflow |
| Auditor / Reflector | ChatGPT web app | Review outcomes, identify process/strategy issues, propose prompt/config improvements through PRs | GitHub connector; read-only ledger and reports; PR creation | `reports/reflections/` and improvement PRs |

The Trader and Execution Agent are separate roles. Claude may be selected as the Trader model too, but only the Execution Agent has execution MCP tools. No other agent can submit exchange orders.

## Deterministic services

| Service | Responsibility |
|---|---|
| Data Pipeline | Collect public Binance Spot market data and approved third-party data; compute indicators and freshness metadata |
| Contract Validator | Validate every agent artifact against versioned JSON schemas and reject invalid output |
| Risk Engine | Enforce capital, per-trade risk, notional, symbol, exposure, daily-loss, drawdown, cooldown, and order-count limits |
| Execution Gateway | Authenticate the Claude execution client; validate execution intents; apply idempotency and risk checks; call Binance Spot endpoints |
| Order/Position Manager | Track client order IDs, exchange order IDs, partial fills, cancellations, fees, average price, and position state |
| Reconciliation Service | Compare internal orders/positions/ledger with Binance account and trade history; halt new entries on mismatch |
| Circuit Breaker / Kill Switch | Block new risk and, under explicitly configured emergency policy, cancel open orders; never depend on an LLM |
| Reporting / Watchdog | Produce P&L, exposure, agent heartbeat, latency, error, and reconciliation reports |

## Execution boundary and security

Claude does not receive, store, or see Binance API secrets. The Execution MCP gateway holds the credentials in a server-side secret store and exposes a small allowlist of typed operations, for example:

- `get_spot_account_state`
- `get_spot_balances`
- `get_open_orders`
- `get_order_status`
- `get_recent_fills`
- `submit_spot_order`
- `cancel_spot_order`
- `get_symbol_filters`

The gateway must not expose arbitrary HTTP requests, raw signed requests, withdrawals, transfers, margin, futures, or permission-management operations. Binance API credentials must be restricted to Spot trading and account reads, with withdrawals disabled and IP restrictions enabled where supported.

Every execution request must include a valid approved proposal ID, current review ID, input commit, unique idempotency key, symbol, side, order type, quantity/quote quantity, price constraints, and expiry. The gateway independently re-reads authoritative state and recomputes all hard constraints. Claude's tool call is a request, not authorization to bypass validation.

## Binance Spot execution policy

- Spot only; no borrowing, leverage, margin, futures, or short selling.
- Long entries and exits must be bounded by actual available balances and current positions.
- Every order is checked against Binance symbol filters (tick size, step size, min quantity, min notional) before submission.
- Position sizing is based on risk at the stop/invalidation level, not only a percentage of capital.
- Fees, slippage, partial fills, rejected orders, and exchange status are first-class ledger events.
- Duplicate requests are rejected or return the original result through idempotency keys.
- A partial fill is never treated as a full fill or full close.
- Reconciliation mismatch, stale market data, missing protective exit plan, or uncertain order status blocks new entries.
- The live gateway must enforce daily loss, max drawdown, max open positions, max symbol exposure, max order notional, and rate limits independently of Claude.

## Cold boot protocol

1. **ORIENT:** read the agent role contract and prompt/skills; system status; own input folders; unresolved issues/tasks; latest reflection; relevant config and schemas.
2. **VERIFY:** check freshness, schema versions, commit lineage, and whether the task is still actionable.
3. **THINK & ACT:** use only the role's approved tools. The Execution Agent may request exchange actions only through the restricted gateway.
4. **COMMIT:** write the output artifact to the agent's designated folder. Invalid artifacts are rejected.
5. **LOG:** persist inputs, output IDs, model/platform, prompt/skill version, tool provenance, decision summary, timestamps, and input/output commit SHAs.
6. **DIE:** end the invocation. The next run reconstructs context from GitHub and authoritative exchange reconciliation data.

## Order lifecycle

`PROPOSED -> REVIEWED_APPROVED -> EXECUTION_PLANNED -> RISK_GATE_PASSED -> SUBMITTED -> ACKNOWLEDGED -> PARTIALLY_FILLED / FILLED -> RECONCILED -> OPEN_POSITION -> EXIT_REQUESTED -> CLOSED`

Terminal or exception paths include `VETOED`, `EXPIRED`, `REJECTED`, `CANCEL_PENDING`, `CANCELLED`, `FAILED`, and `RECONCILIATION_HOLD`.

- Risk Manager approval is necessary but not sufficient; the deterministic Risk Engine revalidates at execution time.
- Claude can autonomously submit and manage orders only when live mode is enabled and the gateway accepts the request.
- All order transitions are persisted. Exchange state is authoritative for actual fills; GitHub is the durable coordination/audit record.
- On uncertain submission outcome, query by client order ID before retrying. Never blindly resubmit.
- Partial fills update positions incrementally. Closing quantity cannot exceed the reconciled available base-asset position.
- The gateway and breaker can halt new entries regardless of agent instructions.

## Shared state and repository layout

- `agents/<name>/AGENT.md` and `prompt.md`: role contracts and versioned instructions.
- `agents/<name>/skills/`: repository-owned skill references or manifests; platform-native skill installation is configured separately.
- `data/market/`: timestamped market snapshots and freshness metadata.
- `signals/technical/`, `signals/sentiment/`: analyst outputs.
- `orders/proposals/`, `orders/reviews/`, `orders/executions/`, `orders/tickets/`: decision and execution artifacts.
- `ledger/`: append-only order/fill/fee events and reconciled positions.
- `state/`: system status, breaker state, task queue, heartbeats, and reconciliation watermark.
- `reports/`: daily/weekly reports and reflections.
- `config/`: watchlist, portfolio, risk limits, execution mode, and kill switch.
- `docs/`: runbook, architecture, security and operations documentation.

GitHub remains the shared brain and audit trail, but it is not the real-time exchange ledger. The gateway must keep a durable transactional execution store and reconcile its events back into GitHub. GitHub files/issues alone are not sufficient for exactly-once exchange execution or concurrent balance updates.

## Secrets and permissions

- One least-privilege GitHub identity/connector per agent where supported; write only to that agent's output paths and required run metadata.
- Technical and Sentiment agents receive market-data tools, not execution tools.
- Trader and Risk Manager are read-only with respect to execution.
- Auditor may open PRs but cannot merge changes to prompts, risk limits, execution code, or live-mode settings.
- Claude Execution Agent receives only the restricted Execution MCP connector; it never receives the underlying Binance secret.
- Binance credentials exist only in the gateway secret store. Withdrawals and transfers are disabled.
- Branch protection and owner review protect prompts, skills, schemas, config, gateway code, and live-mode changes.

## Activation gates

The repository and gateway default to PAPER/DRY_RUN. Live autonomous execution is not enabled merely by merging this document. Before enabling it, require:

1. Backtests across multiple market regimes with fees and realistic slippage.
2. At least 4–8 weeks of paper trading with positive expectancy, measured drawdown, and no unresolved reconciliation failures.
3. Binance testnet or equivalent integration testing for order filters, partial fills, cancels, timeouts, duplicate requests, and restart recovery.
4. Security review of MCP tool surface, credentials, GitHub scopes, and prompt-injection boundaries.
5. Verified kill switch, alerting, watchdog, and operational runbook.
6. Explicit owner-controlled live-mode activation with conservative capital and hard limits.

No architecture or AI model guarantees profitability. Live activation is a separate controlled decision; this architecture change does not activate it.

## Related specifications

- [Agent MCP and Skill Tooling Catalog](AGENT_TOOLING_CATALOG.md)
- [Web-app agent runtime](WEB_AGENT_RUNTIME.md)
- [Runbook](RUNBOOK.md)


## Current operating model: manual-first with optional schedules

This section supersedes any earlier wording that implies an agent can run only on a fixed schedule. All six agents support **manual on-demand invocation** through their designated web application or an explicitly documented manual control-room preflight. Scheduled runs are optional triggers and must execute the same cold-boot, permissions, schemas, skill stack and logging protocol. The owner can ask for an agent by number/name at any time; a manual invocation does not require or consume a Scheduled-task slot.

Every run loads `skills/central-mind/SKILL.md`, the mandatory shared skills in `skills/README.md`, and that agent's role skill pack. It recovers previous actions from `state/agent-memory/<agent>.md`, recent immutable run records from `state/agent-runs/<agent>/`, pending tasks, unresolved issues and the latest reflection. It writes a new immutable run record and updates its memory summary only when GitHub confirms the writes. A skill cannot authenticate to GitHub by itself; the platform must have a connected GitHub MCP/connector with the required scope.

The current operations are manual-first while connectors and skill packs are being installed. The account may retain a subset of scheduled tasks according to each provider's limit. The exact enabled/paused schedule state must be verified in that provider; this architecture does not claim every agent is scheduled or running continuously.

### Manual authority boundaries

- Agents 1–5 may be manually invoked for their own bounded task but remain limited to their role-specific tool allowlists.
- Agent 3 can produce a proposal or NO_TRADE but cannot place or manage orders.
- Agent 4 can review a proposal; it must VETO expired proposals. A daily schedule cannot satisfy the 15-minute proposal expiry. Use a tested event trigger or manually invoke it immediately.
- Agent 6 remains Claude-only for execution through the restricted Binance Spot Execution Gateway. ChatGPT can perform Agent 6 preflight only until that gateway is deployed, security-tested and explicitly enabled.
- Missing MCPs, schemas, market snapshots or GitHub write permissions result in BLOCKED/DRAFT_NOT_COMMITTED, not fabricated tool usage or state.

### Central Mind storage

The repository-owned skill registry is in `skills/README.md`. Per-agent skill packs are under `agents/<agent>/skills/`. Persistent navigation summaries are in `state/agent-memory/`; immutable run records are under `state/agent-runs/<agent>/`; operational follow-ups are indexed in `state/pending-tasks.md`. The Git ledger remains append-only and exchange truth must still be reconciled from the future gateway's transactional store.
