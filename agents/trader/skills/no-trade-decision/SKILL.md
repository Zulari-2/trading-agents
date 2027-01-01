---
name: no-trade-decision
description: Produce a precise NO_TRADE decision when evidence, freshness, risk state or proposal quality is insufficient.
---

# NO_TRADE Decision

NO_TRADE is a valid positive control outcome, not a failure to generate output.

Use NO_TRADE when:
- technical/sentiment inputs are absent, stale, invalid or contradictory;
- market regime is unknown or unsupported;
- technical score does not meet the configured threshold;
- confidence is below minimum;
- an equivalent position or pending ticket exists;
- cooldown, max positions, trades-per-day or breaker rules prevent a proposal;
- proposal expiry or scheduling means downstream review/execution cannot happen in time;
- system state cannot be verified.

The proposal schema requires a valid object. Use status NO_TRADE and side HOLD with a factual thesis at least 30 characters. Reference actual missing/stale file names when possible. Do not fabricate a proposal ID or pretend a missing check passed.
