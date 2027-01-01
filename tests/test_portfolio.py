import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services"))

import pytest  # noqa: E402

from shared.portfolio import position_size, stop_and_target, long_pnl  # noqa: E402


def test_position_size_basic():
    s = position_size(1000, 0.10, {"low": 99, "high": 101})
    assert s["notional"] == 100.0
    assert abs(s["quantity"] - 1.0) < 1e-6


def test_position_size_rejects_bad_band():
    with pytest.raises(ValueError):
        position_size(1000, 0.10, {"low": 101, "high": 99})


def test_stop_and_target_long():
    s = stop_and_target("BUY", 100, 2)
    assert s["stop_loss"] == 96
    assert s["take_profit"] == 106


def test_long_pnl():
    assert long_pnl(100, 110, 1, fee=1) == 9
