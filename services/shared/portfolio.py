"""Pure sizing math. No I/O, fully unit-tested."""


def position_size(capital: float, max_position_pct: float, entry_band: dict) -> dict:
    """Fixed-fractional sizing against the middle of the entry band."""
    if capital <= 0:
        raise ValueError("capital must be positive")
    if not 0 < max_position_pct <= 1:
        raise ValueError("max_position_pct must be in (0, 1]")
    low, high = entry_band["low"], entry_band["high"]
    if not 0 < low <= high:
        raise ValueError("entry band must satisfy 0 < low <= high")
    notional = round(capital * max_position_pct, 2)
    reference = (low + high) / 2
    quantity = round(notional / reference, 8)
    return {"notional": notional, "quantity": quantity, "reference_price": round(reference, 8)}


def stop_and_target(side: str, reference: float, atr: float) -> dict:
    """Long-only v1: risk 2x ATR, target 3x ATR (1.5R)."""
    if side == "BUY":
        return {"stop_loss": round(reference - 2 * atr, 8), "take_profit": round(reference + 3 * atr, 8)}
    return {"stop_loss": None, "take_profit": None}


def long_pnl(entry: float, exit_price: float, quantity: float, fee: float = 0.0) -> float:
    return round((exit_price - entry) * quantity - fee, 8)
