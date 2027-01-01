# Runbook

## Daily operation (PAPER)

1. Morning: check `state/system-status.json` (heartbeats green, breaker not tripped) and `state/pending-tasks.md`.
2. When a ticket issue appears: read it. If you agree and price is inside the entry band, execute on the exchange. If not, comment `/skip <reason>` on the issue.
3. After executing: comment the fill on the ticket issue:
   `/fill {"price": 42000.5, "quantity": 0.01, "executed_at": "2027-01-01T12:00:00Z", "fee": 0.1}`
4. The Fill Recorder updates `ledger/` and closes the ticket. Verify positions look right.

## Commands on ticket issues

| Command | Effect |
|---|---|
| `/fill {...}` | Record the fill (price, quantity, executed_at, fee) and close the ticket |
| `/skip <reason>` | Mark the ticket SKIPPED with your reason; the Auditor learns from it |

## Kill switch

1. Emergency halt: commit an empty file at `config/KILL_SWITCH` (or edit via web UI). Every workflow checks it first and stops.
2. Resume: delete the file, then check `state/pending-tasks.md`.

## Breaker tripped - what to do

1. Read the alert issue: it names the rule (daily loss / drawdown / trade count).
2. Decide manually whether to flatten open positions on the exchange.
3. Fix the cause (usually: reduce limits in `config/risk_limits.yaml` or fix a failing agent).
4. Reset: set `breaker.tripped` back to false in `state/system-status.json` via a commit.

## Weekly

1. Read the Auditor reflection in `reports/reflections/`.
2. Review its improvement PR: prompt changes and config changes only merge with your approval.
3. Reconcile `ledger/positions.json` against your actual exchange balance; mismatch => open an alert issue.

## Going LIVE (only after the phase gates)

1. Backtest + 4-8 weeks paper with positive expectancy, Sharpe > 1, max drawdown < 15%.
2. Change `mode: LIVE` in `config/portfolio.yaml`.
3. Open an issue titled `LIVE_APPROVED` (only you can open it) and keep it open while trading live.
4. Start with tiny size; scale only in steps.
