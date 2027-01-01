---
name: coingecko-asset-resolution
description: Resolve crypto asset identity and CoinGecko IDs safely before requesting market or historical data.
---

# CoinGecko Asset Resolution

Use when the Technical Analyst needs a CoinGecko market-data lookup or cross-check.

## Resolution

1. Start with the exact configured exchange symbol and quote, for example BTCUSDT.
2. Resolve the base asset to its full name and canonical CoinGecko coin ID/slug using the official CoinGecko MCP or verified CoinGecko reference.
3. Confirm the asset name, ticker, chain/platform and contract address where relevant. Tickers are not unique.
4. Never assume a search-result first match is correct for similarly named tokens, wrapped assets, bridged assets or stablecoins.
5. Record the resolved ID and resolution evidence with the run log.

## Batch requests

- Batch only assets whose IDs have been resolved.
- Keep requested quote currency and time interval explicit.
- Use endpoints/tools that return the actual requested history window; do not infer historical prices from sparse snapshots.
- Respect provider limits, pagination, time zones and rate limits.
- Preserve the source timestamp and retrieval timestamp.

## Use in trading system

CoinGecko is a reference/cross-check source, not the canonical Binance Spot OHLCV or ledger. If CoinGecko and Binance disagree, report the discrepancy; do not average the values or rewrite canonical indicators. If identity remains ambiguous, do not use that asset data.
