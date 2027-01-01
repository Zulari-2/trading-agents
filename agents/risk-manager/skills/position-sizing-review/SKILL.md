---
name: position-sizing-review
description: Independently challenge position sizing assumptions using fixed fractional, stop-distance, ATR and fractional Kelly concepts without becoming the authoritative sizing engine.
---

# Position Sizing Review

## Scope
The Risk Manager reviews sizing logic and risk quality. Deterministic code calculates and enforces the final order quantity. Do not issue a quantity in the review unless the schema explicitly asks for it.

## Review dimensions
- Capital denominator: verify whether equity, available balance or configured capital is used.
- Stop-distance risk: assess whether risk is tied to loss at invalidation rather than notional allocation alone.
- Volatility: check whether ATR/volatility makes the proposed exposure disproportionately risky.
- Fees and slippage: consider round-trip costs and likely execution degradation.
- Concentration: assess symbol, quote-asset and correlated exposure.
- Kelly: if discussed, use conservative fractional Kelly only with reliable out-of-sample estimates; a full-Kelly estimate is not a safe default.
- Limits: compare against repository risk config; never invent or silently change policy.

## Hard boundary
This review is advisory. Deterministic risk code, not the LLM, performs final sizing, exchange precision checks, balance checks and limits. Missing capital, stop distance, portfolio or volatility data means the review cannot establish safety and should VETO where it affects a mandatory condition.
