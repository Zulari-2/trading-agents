"""Circuit breaker. Hard-coded, deterministic, evaluated before every ticket.

Rules (config/risk_limits.yaml):
- kill switch committed => halt
- breaker already tripped => halt
- capital fell below starting * (1 - max_drawdown_pct) => trip
- realized PnL today <= -starting * max_daily_loss_pct => trip
- trades today >= max_trades_per_day => halt (soft)
- open positions >= max_open_positions => halt (soft)
"""


def evaluate(status: dict, positions: dict, fills_today: int, open_count: int, limits: dict, today: str) -> tuple:
    reasons = []
    if status.get("kill_switch"):
        reasons.append("kill switch engaged (config/KILL_SWITCH exists)")
    b = status.get("breaker", {})
    if b.get("tripped"):
        reasons.append("breaker already tripped: %s" % b.get("reason"))
    cap = status.get("capital", {})
    starting = float(cap.get("starting", 0) or 0)
    current = float(cap.get("current", starting) or starting)
    if starting > 0 and current <= starting * (1 - limits["max_drawdown_pct"]):
        reasons.append(
            "max drawdown hit: capital %.2f <= floor %.2f" % (current, starting * (1 - limits["max_drawdown_pct"]))
        )
    if starting > 0 and float(cap.get("realized_today", 0) or 0) <= -starting * limits["max_daily_loss_pct"]:
        reasons.append(
            "max daily loss hit: realized today %.2f" % float(cap.get("realized_today", 0))
        )
    if fills_today >= limits["max_trades_per_day"]:
        reasons.append("max trades per day reached (%d)" % limits["max_trades_per_day"])
    if open_count >= limits["max_open_positions"]:
        reasons.append("max open positions reached (%d)" % limits["max_open_positions"])
    return (len(reasons) == 0, reasons)
