"""Fill Recorder: record a confirmed fill from a ticket-issue comment.

Usage: python fill_recorder.py --ticket orders/tickets/<id>.json --fill '<json>'
Validates the fill against the open ticket, appends to ledger/fills.jsonl,
updates ledger/positions.json and state/system-status.json.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared import utils, portfolio  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticket", required=True)
    ap.add_argument("--fill", required=True, help="JSON from the /fill comment")
    ap.add_argument("--confirmed-by", default="human")
    args = ap.parse_args()

    ticket = utils.load_json(args.ticket)
    fill = json.loads(args.fill)
    if ticket.get("status") not in ("ISSUED", "EXECUTING"):
        print("ticket %s is %s, not open" % (ticket["ticket_id"], ticket["status"])); return 1
    for field in ("price", "quantity", "executed_at"):
        if field not in fill:
            print("fill missing field: %s" % field); return 1
    if float(fill["quantity"]) <= 0 or float(fill["price"]) <= 0:
        print("fill price/quantity must be positive"); return 1

    positions = utils.load_json(utils.ROOT / "ledger" / "positions.json")
    status = utils.load_json(utils.ROOT / "state" / "system-status.json")

    ref = (ticket["entry_band"]["low"] + ticket["entry_band"]["high"]) / 2
    record = {
        "fill_id": ticket["ticket_id"] + "-fill",
        "ticket_id": ticket["ticket_id"],
        "proposal_id": ticket["proposal_id"],
        "symbol": ticket["symbol"],
        "side": ticket["side"],
        "quantity": float(fill["quantity"]),
        "price": float(fill["price"]),
        "fee": float(fill.get("fee", 0) or 0),
        "slippage_bps": round((float(fill["price"]) - ref) / ref * 10000, 2),
        "executed_at": fill["executed_at"],
        "mode": ticket["mode"],
        "confirmed_by": args.confirmed_by,
    }

    if ticket["side"] == "BUY":
        positions["open_positions"].append({
            "symbol": ticket["symbol"], "side": "long", "status": "open",
            "quantity": record["quantity"], "avg_price": record["price"],
            "opened_at": record["executed_at"], "ticket_id": ticket["ticket_id"],
        })
    else:  # SELL/CLOSE closes the long
        match = next((p for p in positions["open_positions"]
                      if p["symbol"] == ticket["symbol"] and p.get("status") == "open"), None)
        if match:
            pnl = portfolio.long_pnl(match["avg_price"], record["price"], match["quantity"], record["fee"])
            cap = status["capital"]
            cap["current"] = round(float(cap["current"]) + pnl, 8)
            cap["realized_today"] = round(float(cap.get("realized_today", 0) or 0) + pnl, 8)
            match["status"] = "closed"
            match["closed_at"] = record["executed_at"]
            match["realized_pnl"] = pnl
            positions["closed_trades"] = int(positions.get("closed_trades", 0)) + 1
        else:
            print("warning: no open long for %s; recording fill only" % ticket["symbol"])

    with open(utils.ROOT / "ledger" / "fills.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    ticket["status"] = "CONFIRMED"
    utils.save_json(utils.ROOT / args.ticket, ticket)
    positions["updated_at"] = utils.now_iso()
    utils.save_json(utils.ROOT / "ledger" / "positions.json", positions)
    status["pending_ticket"] = None
    status["updated_at"] = utils.now_iso()
    utils.save_json(utils.ROOT / "state" / "system-status.json", status)

    print("FILL_RECORDED=%s" % record["fill_id"])
    print("CAPITAL=%s" % status["capital"]["current"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
