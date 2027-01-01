---
name: trade-performance-audit
description: Audit closed trades and proposals using ledger evidence, separating performance, calibration, strategy, execution and discipline effects.
---

# Trade Performance Audit

## Data integrity first
- Reconcile fills to positions and realized PnL records before calculating performance.
- Confirm fees, quote currency, timestamps, partial fills and closed quantities.
- Exclude or separately label incomplete/unreconciled trades.
- Identify the sample size and coverage window.
- Never treat unrealized PnL as realized performance.

## Metrics
Where source data supports them, report:
- trade count and coverage;
- win rate with sample size;
- average win, average loss and payoff ratio;
- expectancy per trade;
- profit factor;
- realized net PnL after fees;
- maximum drawdown from a timestamped equity series;
- exposure, turnover and average holding period;
- slippage versus ticket/proposal reference;
- strategy/regime breakdown;
- vetoed, expired, skipped and no-trade counts.

Show formulas or calculation method. Do not compute a metric when the underlying series is unavailable or incomplete.

## Root-cause categories
1. Strategy: thesis/regime/entry logic did not generalize.
2. Calibration: signal/proposal confidence did not match outcomes.
3. Execution: fills, fees, slippage, partial fills or operational errors.
4. Discipline: limits, cooldowns, expiry or policy not enforced.
5. Data: stale, missing, inconsistent or contaminated input.

## Evidence
Every asserted pattern requires at least two concrete examples with repository paths and IDs. Separate fact, hypothesis and recommendation. Rank findings by measured cost where possible, not rhetorical severity.

## Output
Write the weekly reflection in the prescribed format. Do not edit source code, risk config, workflows, ledger or prompts directly. Prompt improvements must be a narrow PR with evidence and owner review. Code/config changes become issues only.
