---
name: behavioral-risk-review
description: Detect revenge trading, overtrading, loss-chasing, thesis drift and process violations from the repository's historical records.
---

# Behavioral Risk Review

Use actual proposal, review, fills, position and reflection records. A behavioral claim must cite exact file paths, proposal IDs and timestamps.

## Patterns
- Revenge trading: new exposure in the same symbol after a recent loss inside cooldown.
- Overtrading: excessive trade/proposal frequency versus configured limits.
- Loss chasing: larger or more frequent positions following losses.
- Confirmation bias: selectively citing supportive indicators while ignoring conflicting artifacts.
- Thesis drift: proposal rationale materially differs from referenced technical/sentiment data.
- Process evasion: attempts to bypass pending-ticket, breaker, expiry, symbol or risk controls.
- Duplicate exposure: equivalent proposals or positions that stack correlated risk.

## Evidence standard
Distinguish observed fact from inference. Do not label a user or strategy as emotional without evidence. A single instance may be a warning flag, but do not claim a repeated pattern without at least two examples.

## Decision
If the evidence is missing or the required cooldown/open-position/trade-count checks cannot be verified, set the corresponding mandatory check false and VETO. Explain the exact missing record.
