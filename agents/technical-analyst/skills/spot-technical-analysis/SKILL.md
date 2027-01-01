---
name: spot-technical-analysis
description: Interpret validated Binance Spot indicators and multi-timeframe structure into a calibrated technical signal without producing a trade recommendation.
---

# Spot Technical Analysis

## Objective

Describe market structure and technical conviction. Do not propose a trade, say BUY/SELL, size a position or set an execution plan.

## Inputs

Use the latest validated market snapshot per watchlist symbol. Read canonical values for:
- RSI 14;
- MACD histogram and, where supplied, signal/crossover state;
- SMA 20 and SMA 50;
- Bollinger upper/lower/middle bands and band width when available;
- ATR 14 and normalized ATR where available;
- volume and volume average when available;
- closed candle close and timestamp;
- multi-timeframe snapshots only when supplied and fresh.

Never infer absent indicators or use unconfirmed live candles as closed data.

## Analysis sequence

1. Determine data quality and freshness using market-data-integrity.
2. Determine primary trend from price vs SMA20/SMA50 and SMA alignment/slope if supplied.
3. Assess momentum with RSI and MACD histogram; do not read RSI thresholds in isolation.
4. Assess volatility and range expansion using ATR and Bollinger width/position.
5. Assess candle/volume context only when actual OHLCV and volume data exist.
6. Compare timeframes. A lower-timeframe reversal against a higher-timeframe trend reduces confidence; it does not erase the higher-timeframe evidence.
7. Identify clear conflict, exhaustion or missing evidence.
8. Assign a score from -1 to +1, with 0 for neutral, mixed or insufficient conviction.
9. Classify regime as trending_up, trending_down, range, volatile or unknown.
10. Explain the exact indicator confluence and its limits in at least 30 characters.

## Calibration

- Positive score means bullish technical structure; negative means bearish.
- Strong values require several independent signals to agree.
- Mixed indicators pull the score toward zero.
- Overbought/oversold conditions are not standalone reversal signals.
- An ATR expansion may indicate risk/volatility, not direction.
- No score may be more confident than the quality and completeness of its inputs allow.

## Output

Follow services/shared/schemas/technical-signal.schema.json exactly. Copy canonical indicator values into indicators. Include symbol, timeframe, score, regime, rationale, model, prompt_version and input_commit. One immutable signal per symbol per run under signals/technical/.

## Prohibitions

No trading recommendation, entry/exit, leverage, size, stop or target. No fabricated support/resistance levels. No technical values sourced from model memory.
