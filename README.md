# trading-agents

A multi-agent AI trading firm that lives in this repository. Five stateless LLM agents and two deterministic services coordinate entirely through files, issues, and commits here. **You are the only executor**: no agent and no bot ever places a trade.

- Full design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Daily operation: [docs/RUNBOOK.md](docs/RUNBOOK.md)

## The one rule

Agents produce exact, pre-validated order tickets. You review, decide, execute on the exchange yourself, then confirm the fill back into the ledger. Nothing in this repo holds exchange credentials or can move money.

## How a decision flows

1. **Data Pipeline** (cron, deterministic) pulls OHLCV + indicators into `data/market/`.
2. **Technical Analyst** and **Sentiment Analyst** read the data and write scored, schema-validated signals into `signals/`.
3. **Trader** synthesizes signals + open positions into one order proposal in `orders/proposals/` (or an explicit NO_TRADE).
4. **Risk Manager** reviews every proposal: APPROVE or VETO in `orders/reviews/`.
5. **Order Desk** (deterministic) turns approved proposals into an exact ticket in `orders/tickets/` and opens a GitHub issue for you.
6. **You** execute the ticket on the exchange and comment `/fill {...}` on the ticket issue.
7. **Fill Recorder** (deterministic) logs the fill into `ledger/`.
8. **Auditor** reviews closed trades weekly and proposes prompt improvements via PR (you merge).

## Repository layout

| Path | Purpose |
|---|---|
| `agents/` | One folder per AI agent: AGENT.md contract, versioned prompt, output rules |
| `services/` | Deterministic Python: data pipeline, order desk, breaker, fill recorder |
| `services/shared/schemas/` | JSON Schema contracts every artifact must pass |
| `config/` | Portfolio, risk limits, watchlist. Owned by you; agent PRs cannot merge |
| `data/` | Market snapshots (written by the pipeline) |
| `signals/` | Analyst outputs (technical, sentiment) |
| `orders/` | proposals -> reviews -> tickets lifecycle |
| `ledger/` | Append-only fill log + current positions |
| `state/` | System status, heartbeats, pending tasks |
| `reports/` | Daily reports, weekly reflections (agent long-term memory) |

## Quick start (paper mode)

1. Add repo secrets only if you run agents inside Actions: `OPENAI_API_KEY` and/or `GEMINI_API_KEY`.
2. Actions -> **01-data-pipeline** -> Run now. Check `data/market/` gets a snapshot.
3. Run **02-technical-analyst** and **03-sentiment-analyst**, inspect `signals/`.
4. Run **04-trader**. Inspect the proposal in `orders/proposals/`.
5. Run **05-risk-manager** on it, then **06-order-desk**. Your ticket appears as an issue.
6. Execute on the exchange, then comment on the ticket issue:
   `/fill {"price": 42000.5, "quantity": 0.01, "executed_at": "2027-01-01T12:00:00Z", "fee": 0.1}`
7. **07-fill-recorder** logs it and closes the ticket.

## Agents on external platforms (Gemini tasks / ChatGPT tasks)

Instead of Actions, any agent can run as a scheduled task on its own platform. Give it a **fine-grained GitHub token scoped to its output folder**, and it follows `agents/<name>/AGENT.md`:

**ORIENT** (read own prompt, system status, inputs, open issues with its label, latest reflection) -> **THINK & ACT** (its MCP tools) -> **COMMIT** (schema-validated output file) -> **LOG** (run entry + heartbeat) -> **DIE** (anything not written to GitHub does not exist).

## Safety rails

- Mode `PAPER | LIVE` in `config/portfolio.yaml`. LIVE additionally requires a `LIVE_APPROVED` issue opened by you.
- Kill switch: commit `config/KILL_SWITCH` to halt everything within one cycle.
- One open ticket at a time; tickets expire; hard limits enforced by code in `services/order_desk/`.


## Agent skills and manual operation

All six agents support manual invocation as well as optional scheduled runs. See [Manual Operating Model](docs/MANUAL_OPERATING_MODEL.md), [Skill Installation Guide](docs/AGENT_SKILL_INSTALLATION.md), and the [Skill Registry](skills/README.md). Every agent cold-boots from GitHub Central Mind and logs immutable run records under `state/agent-runs/`; no chat memory is authoritative.
