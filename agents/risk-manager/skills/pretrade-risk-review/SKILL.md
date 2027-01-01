---
name: pretrade-risk-review
description: Independently review one trade proposal against evidence freshness, five required checks, behavioral risk and portfolio context.
---

# Pre-trade Risk Review

## Cold boot
Load the exact proposal, technical/sentiment artifacts it references, ledger positions and fills, risk configuration, portfolio configuration, system status, pending ticket, current breaker/kill-switch and latest reflection. Record input commit and timestamps.

## Mandatory checks
All five fields must be independently verified:
- confidence_ok: confidence >= configured minimum and proportionate to cited evidence;
- cooldown_ok: symbol cooldown and loss-reentry rule pass using fills;
- open_positions_ok: current reconciled open positions below configured cap;
- trades_today_ok: actual count for the current configured timezone/day below cap;
- no_pending_ticket: no unresolved pending ticket or order blocks this proposal.

A missing file, unparseable data, stale state, unknown value or unavailable history means the relevant check is false. Do not infer that a limit passes.

## Judgment review
Check:
- thesis matches cited signal content and direction;
- signal age and publication/event times are valid;
- duplicate/correlated exposure and concentration;
- event risk and market regime;
- chase risk, volatility and ATR extension when data supports it;
- revenge trading, repeated losses, overtrading and recent vetoes;
- missing invalidation condition or unrealistic assumptions.

## Decision
APPROVE only if every mandatory check is true, proposal remains unexpired, supporting data is fresh, and no unresolved qualitative risk invalidates it. Otherwise VETO with specific reasons. Never edit proposal, config, ledger or state.

## Output
Follow order-review.schema.json exactly. Decision is APPROVE or VETO; reasons is a non-empty string array; all five checks are booleans; include proposal ID, input commit, prompt version and created_at. Never add unsupported schema keys.
