---
name: sentiment-calibration
description: Calibrate market and asset sentiment scores from verifiable social, news and public sentiment data without treating popularity as direction.
---

# Sentiment Calibration

## Objective
Estimate observed mood and event risk, not predict price with false precision.

## Inputs
Use only feeds actually connected and available in the run. Distinguish:
- Fear & Greed index value and its observation date;
- social volume, social dominance and trending terms;
- news volume and source quality;
- long/short ratios or derivatives metrics (only when explicitly available; identify venue and timestamp);
- macro/event calendar;
- asset-specific versus market-wide observations.

## Scoring
- -1: broad capitulation/panic with multiple independent, current indicators.
- -0.5: meaningful fear or negative event skew.
- 0: mixed, neutral, low-quality or insufficient evidence.
- +0.5: meaningful optimism with corroborating sources.
- +1: broad euphoria/mania supported by independent indicators.

Extreme sentiment can signal crowded positioning or exhaustion; describe that possibility without turning it into a contrarian trade instruction.

## Rules
1. Missing feeds are null/unavailable, never silently zero.
2. One viral post does not establish market sentiment.
3. A change in social volume is not bullish or bearish without context.
4. Separate reach/volume from sentiment polarity.
5. Weight primary and independent sources more heavily than reposts.
6. Include confidence and reasons for uncertainty in prose/rationale where schema permits.
7. Do not blend spot and derivatives data without labelling venue, product and timestamp.
8. Never claim causation from correlation.

## Output
Follow sentiment-signal.schema.json exactly. Keep score within [-1,1], key_events <= 10, source URLs in sources, fear_greed only when observed, and input_commit exact. Do not add unsupported schema fields. If the schema cannot represent required quality metadata, document the limitation in the run log rather than changing the schema without review.
