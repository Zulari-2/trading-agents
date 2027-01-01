# Architecture

The full design rationale lives in the design document maintained outside this repo (the "AI Trading Ecosystem" blueprint). This file is the operational summary that agents and humans both read.

## Principles

1. **You are the only executor.** Agents produce tickets; you click. No exchange credentials exist anywhere in this repo.
2. **Agents are stateless workers; the repo is the brain.** Every run cold-boots from files and dies. Memory is always a file, never personal.
3. **Deterministic core, intelligent periphery.** Sizing math, ticket building, breakers, fill recording: plain Python. Interpretation and judgment: LLMs.
4. **Structured contracts.** Every hand-off is JSON validated against `services/shared/schemas/`. CI rejects invalid artifacts.
5. **Fail closed.** Missing data, invalid schema, stale inputs, unknown state => no ticket.
6. **One ticket at a time.** The Order Desk refuses a new ticket while one is unconfirmed.

## Components

| Component | Kind | Trigger | Writes |
|---|---|---|---|
| Data Pipeline (`services/data_pipeline`) | deterministic | cron 15 min | `data/market/` |
| Technical Analyst (Gemini) | LLM agent | cron 30 min | `signals/technical/` |
| Sentiment Analyst (ChatGPT) | LLM agent | hourly | `signals/sentiment/` |
| Trader (strong model) | LLM agent | cron 30 min | `orders/proposals/` |
| Risk Manager (Gemini) | LLM agent | on proposal push | `orders/reviews/` |
| Order Desk (`services/order_desk`) | deterministic | on APPROVE push | `orders/tickets/` + ticket issue |
| Fill Recorder (`services/order_desk/fill_recorder.py`) | deterministic | `/fill` comment | `ledger/`, `state/` |
| Circuit Breaker (`services/order_desk/breaker.py`) | deterministic | inside Order Desk | blocks tickets, alerts |
| Auditor (ChatGPT) | LLM agent | weekly + on close | `reports/reflections/` + improvement PRs |

## Cold boot protocol (every agent, every run)

1. **ORIENT**: read `agents/<name>/AGENT.md` + `prompt.md`, `state/system-status.json`, own inputs, open issues labeled `agent:<name>`, latest `reports/reflections/` file.
2. **THINK & ACT**: do the job with your tools exactly as AGENT.md specifies.
3. **COMMIT**: write the output file to your single output folder; it must validate against the schema.
4. **LOG**: append a run entry and update your heartbeat in `state/system-status.json`.
5. **DIE**: anything not written to GitHub does not exist.

## Order lifecycle

PROPOSED -> REVIEWED (APPROVE/VETO) -> TICKETED -> ISSUED -> EXECUTING (you) -> CONFIRMED -> CLOSED.
Side branches: VETOED, EXPIRED (15 min proposal / 30 min ticket), REJECTED (hard limits), SKIPPED (you decline, reason recorded). Every artifact is kept and fed to the Auditor.

## Security model

- Agents never receive exchange credentials, not even read-only.
- Fine-grained GitHub tokens per agent, scoped to its output folder + `state/`.
- Hosted MCP endpoints used by cloud-scheduled agents: GitHub MCP (`https://api.githubcopilot.com/mcp/`), CoinGecko MCP (`https://mcp.api.coingecko.com/mcp`), plus free sentiment/news endpoints. See the design document toolbox section.
- LIVE mode requires BOTH `mode: LIVE` in config AND an open `LIVE_APPROVED` issue created by you.
- Kill switch: commit `config/KILL_SWITCH`.
