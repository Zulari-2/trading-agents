import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services"))

from order_desk.order_desk import can_issue  # noqa: E402
from shared import utils  # noqa: E402

LIMITS = {"min_confidence": 0.6, "proposal_expiry_minutes": 15, "max_trades_per_day": 4,
          "max_open_positions": 3, "max_position_pct": 0.1, "ticket_expiry_minutes": 30}


def proposal(status="PROPOSED", side="BUY", confidence=0.7):
    return {"proposal_id": "prop-12345678", "created_at": utils.now_iso(), "symbol": "BTCUSDT",
            "side": side, "confidence": confidence, "status": status,
            "thesis": "x" * 40, "invalidation": "y" * 12}


def review(decision="APPROVE"):
    return {"review_id": "rev-12345678", "proposal_id": "prop-12345678", "decision": decision,
            "reasons": ["ok"], "created_at": utils.now_iso()}


def status():
    return {"kill_switch": False, "breaker": {"tripped": False}, "pending_ticket": None,
            "capital": {"starting": 1000, "current": 1000, "realized_today": 0}}


def test_approves_clean_case():
    ok, reasons = can_issue(proposal(), review(), status(), LIMITS, [], {"open_positions": []}, utils.today_utc())
    assert ok, reasons


def test_rejects_vetoed():
    ok, reasons = can_issue(proposal(), review("VETO"), status(), LIMITS, [], {"open_positions": []}, utils.today_utc())
    assert not ok


def test_rejects_low_confidence():
    ok, reasons = can_issue(proposal(confidence=0.4), review(), status(), LIMITS, [], {"open_positions": []}, utils.today_utc())
    assert not ok and any("confidence" in r for r in reasons)


def test_rejects_pending_ticket():
    s = status()
    s["pending_ticket"] = "tix-99999999"
    ok, reasons = can_issue(proposal(), review(), s, LIMITS, [], {"open_positions": []}, utils.today_utc())
    assert not ok and any("pending" in r for r in reasons)
