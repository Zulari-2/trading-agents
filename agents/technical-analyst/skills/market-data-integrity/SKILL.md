---
name: market-data-integrity
description: Validate Binance Spot OHLCV snapshots and external market data for freshness, completeness, consistency and symbol identity before technical analysis.
---

# Market Data Integrity

Use before calculating or interpreting any technical signal.

## Canonical source

The repository's deterministic Data Pipeline is authoritative for canonical OHLCV and indicator values. Inspect data/market/ and record the input commit SHA. CCXT is the exchange adapter and pandas-ta (or the pinned deterministic equivalent) computes indicators. The analyst interprets those outputs; it does not overwrite or silently recalculate them.

## Checks

For each symbol and timeframe:
1. Confirm the symbol is in config/watchlist.yaml and is a Binance Spot market symbol.
2. Confirm source exchange, symbol, timeframe, candle timestamps and retrieval timestamp.
3. Exclude unfinished candles from closed-candle analysis unless the snapshot explicitly labels them as provisional and the task is only intrabar observation.
4. Check expected interval continuity, gaps, duplicate candles and out-of-order timestamps.
5. Check OHLC invariants: high is not below open/close/low; low is not above open/close/high; volumes are non-negative.
6. Detect zero prices, impossible values, empty arrays and sudden discontinuities requiring source verification.
7. Verify indicator windows have enough closed candles and indicators are not null/NaN/infinite.
8. Compare snapshot age to the repository freshness rule: older than two expected data intervals is stale.
9. Record whether current market data is primary, secondary, cached or delayed.

## External sources

TradingView, Binance public-data MCP and CoinGecko are supplementary cross-checks. They do not silently replace the committed pipeline snapshot. Compare the same symbol, quote currency, interval and observation time. Explain discrepancies instead of averaging conflicting sources.

## Result

If any critical integrity check fails, set the symbol status to BLOCKED/STALE in the run log and do not publish a normal technical score. Never invent missing candles or indicators. Never mix HTX or another exchange's price history into a Binance Spot signal without explicitly documenting venue differences and revalidating all calculations.
