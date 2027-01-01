import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services"))

from order_desk.breaker import evaluate  # noqa: E402

LIMITS = {"max_drawdown_pct": 0.15, "max_daily_loss_pct": 0.03,
          "max_trades_per_day": 4, "max_open_positions": 3}


def base_status():
    return {"kill_switch": False, "breaker": {"tripped": False},
            "capital": {"starting": 1000, "current": 1000, "realized_today": 0}}


def test_ok():
    ok, reasons = evaluate(base_status(), {}, 0, 0, LIMITS, "2027-01-01")
    assert ok and reasons == []


def test_kill_switch():
    s = base_status()
    s["kill_switch"] = True
    ok, reasons = evaluate(s, {}, 0, 0, LIMITS, "2027-01-01")
    assert not ok and "kill switch" in reasons[0]


def test_drawdown_trip():
    s = base_status()
    s["capital"]["current"] = 840  # -16%
    ok, reasons = evaluate(s, {}, 0, 0, LIMITS, "2027-01-01")
    assert not ok and any("drawdown" in r for r in reasons)


def test_daily_loss_trip():
    s = base_status()
    s["capital"]["realized_today"] = -35  # -3.5%
    ok, reasons = evaluate(s, {}, 0, 0, LIMITS, "2027-01-01")
    assert not ok and any("daily loss" in r for r in reasons)


def test_trade_count_halt():
    ok, reasons = evaluate(base_status(), {}, 4, 0, LIMITS, "2027-01-01")
    assert not ok and any("trades per day" in r for r in reasons)
