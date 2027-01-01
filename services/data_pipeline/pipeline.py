"""Data Pipeline: pull OHLCV + compute indicators deterministically.

Writes data/market/<UTC date>/<UTCstamp>-<SYMBOL>.json. Public endpoints only; no keys.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from shared import utils  # noqa: E402


def rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, 1e-12)
    return 100 - 100 / (1 + rs)


def compute(df):
    close = df["close"]
    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_hist = macd - macd.ewm(span=9, adjust=False).mean()
    std20 = close.rolling(20).std()
    mid20 = close.rolling(20).mean()
    tr = pd.concat([
        df["high"] - df["low"],
        (df["high"] - close.shift()).abs(),
        (df["low"] - close.shift()).abs(),
    ], axis=1).max(axis=1)
    atr14 = tr.rolling(14).mean()
    last = df.iloc[-1]

    def val(s):
        v = s.iloc[-1]
        return round(float(v), 8) if pd.notna(v) else None

    return {
        "last_price": float(last["close"]),
        "sma20": val(sma20),
        "sma50": val(sma50),
        "rsi14": val(rsi(close)),
        "macd_hist": val(macd_hist),
        "bb_upper": val(mid20 + 2 * std20),
        "bb_lower": val(mid20 - 2 * std20),
        "atr14": val(atr14),
    }


def main() -> int:
    cfg = utils.load_yaml(utils.ROOT / "config" / "portfolio.yaml")
    watch = utils.load_yaml(utils.ROOT / "config" / "watchlist.yaml")
    import ccxt
    ex = getattr(ccxt, cfg["data_source"])({"enableRateLimit": True})
    out_dir = utils.ROOT / "data" / "market" / utils.today_utc()
    out_dir.mkdir(parents=True, exist_ok=True)
    for entry in watch["symbols"]:
        symbol = entry["symbol"]
        ohlcv = ex.fetch_ohlcv(symbol, timeframe=cfg["timeframe"], limit=200)
        df = pd.DataFrame(ohlcv, columns=["ts", "open", "high", "low", "close", "volume"])
        snap = {
            "symbol": symbol,
            "timeframe": cfg["timeframe"],
            "generated_at": utils.now_iso(),
            "source": cfg["data_source"],
            "indicators": compute(df),
            "candles": [
                {"ts": int(r.ts), "open": r.open, "high": r.high, "low": r.low,
                 "close": r.close, "volume": r.volume}
                for r in df.tail(50).itertuples()
            ],
        }
        path = out_dir / ("%s-%s.json" % (utils.now_iso().replace(":", "").replace("-", ""), symbol))
        utils.save_json(path, snap)
        print("wrote %s last_price=%s" % (path.name, snap["indicators"]["last_price"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
