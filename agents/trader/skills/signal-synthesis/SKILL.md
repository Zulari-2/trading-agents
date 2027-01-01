---
name: signal-synthesis
description: Synthesize validated technical and sentiment artifacts, portfolio state and historical reflections into one disciplined proposal or NO_TRADE decision.
---

# Signal Synthesis

## Required inputs
Read the latest validated artifacts:
- technical signal per eligible symbol;
- sentiment signal for market and relevant symbol;
- positions and fills;
- portfolio and risk configuration;
- system status, kill switch, circuit breaker and pending-ticket state;
- latest auditor reflection and unresolved task list.

Each input must be fresh under the Trader contract and linked to the same current repository branch. Record exact paths, timestamps and commit SHA.

## Evidence hierarchy
1. Validated deterministic market snapshot and technical artifact.
2. Validated sentiment artifact with source provenance.
3. Current ledger/portfolio state.
4. Current risk configuration and system state.
5. Auditor reflections as historical lessons, never as substitutes for current data.

Do not browse for prices or add new market facts. Do not use tools beyond GitHub for this role.

## Decision
- NO_TRADE is default.
- Consider an idea only when absolute technical score meets repository threshold, sentiment does not materially contradict it, evidence is fresh, no equivalent position/pending ticket exists, and system state allows a proposal.
- Distinguish BUY (open long) from SELL/CLOSE (reduce/close an existing long); never propose shorting.
- If confidence does not meet repository minimum, return NO_TRADE.
- A proposal is a hypothesis with a falsifiable invalidation condition, not an order ticket.

## Output
Create at most one proposal in the exact order-proposal schema. The thesis references exact input artifacts. Do not add quantity, position size, leverage, exchange order type, stop or target if the schema does not authorize them. Include status NO_TRADE and side HOLD when no trade qualifies.
