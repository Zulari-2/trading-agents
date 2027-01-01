"""Order Desk: turn an approved proposal into an exact, human-executable ticket.

Reads the newest PROPOSED order + matching APPROVE review, re-verifies every
check, sizes the position, writes orders/tickets/<id>.json and prints the
GitHub issue body. Deterministic; refuses to run when anything is off.
"""
import json
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared import utils, portfolio  # noqa: E402
from order_desk import breaker  # noqa: E402

ENTRY_BAND_PCT = 0.0025  # +/- 0.25% around reference price
MIN_NOTIONAL = 10.0


def can_issue(proposal: dict, review: dict, status: dict, limits: dict, fills, positions, today: str) -> tuple:
    reasons = []
    if proposal.get("status") != "PROPOSED" or proposal.get("side") not in ("BUY", "SELL", "CLOSE"):
        reasons.append("proposal is not an actionable PROPOSED order")
    if float(proposal.get("confidence", 0)) < limits["min_confidence"]:
        reasons.append("confidence below minimum")
    if utils.age_minutes(proposal["created_at"]) > limits["proposal_expiry_minutes"]:
        reasons.append("proposal expired")
    if review.get("decision") != "APPROVE" or review.get("proposal_id") != proposal.get("proposal_id"):
        reasons.append("no matching APPROVE review for this proposal")
    if utils.age_minutes(review["created_at"]) > limits["proposal_expiry_minutes"]:
        reasons.append("review expired")
    if status.get("pending_ticket"):
        reasons.append("another ticket is pending: %s" % status["pending_ticket"])
    ok, break_reasons = breaker.evaluate(
        status, positions, len([f for f in fills if f.get("executed_at", "").startswith(today)]),
        len([p for p in positions.get("open_positions", []) if p.get("status") == "open"]), limits, today,
    )
    reasons.extend(break_reasons)
    return (len(reasons) == 0, reasons)


def latest_snapshot(symbol: str) -> dict:
    base = utils.ROOT / "data" / "market" / utils.today_utc()
    candidates = sorted(base.glob("*.json")) if base.exists() else []
    for p in reversed(candidates):
        snap = utils.load_json(p)
        if snap.get("symbol") == symbol:
            return snap
    raise FileNotFoundError("no market snapshot for %s today (stale-data guard)" % symbol)


def build_ticket(proposal: dict, review: dict, cfg: dict, limits: dict, status: dict) -> dict:
    symbol = proposal["symbol"]
    snap = latest_snapshot(symbol)
    ind = snap.get("indicators", {})
    price = float(ind.get("last_price", 0))
    atr = float(ind.get("atr14", 0) or 0)
    if price <= 0:
        raise ValueError("snapshot has no usable last_price")
    band_low = round(price * (1 - ENTRY_BAND_PCT), 8)
    band_high = round(price * (1 + ENTRY_BAND_PCT), 8)
    sizing = portfolio.position_size(float(status["capital"]["current"]), limits["max_position_pct"],
                                     {"low": band_low, "high": band_high})
    if sizing["notional"] < MIN_NOTIONAL:
        raise ValueError("notional %.2f below exchange minimum %.2f" % (sizing["notional"], MIN_NOTIONAL))
    stops = portfolio.stop_and_target(proposal["side"], sizing["reference_price"], atr) if proposal["side"] == "BUY" \
        else {"stop_loss": None, "take_profit": None}
    ticket_id = proposal["proposal_id"].replace("prop", "tix", 1)
    now = utils.now_iso()
    return {
        "ticket_id": ticket_id,
        "proposal_id": proposal["proposal_id"],
        "review_id": review["review_id"],
        "symbol": symbol,
        "side": proposal["side"],
        "order_type": "MARKET",
        "quantity": sizing["quantity"],
        "notional": sizing["notional"],
        "entry_band": {"low": band_low, "high": band_high},
        "stop_loss": stops["stop_loss"],
        "take_profit": stops["take_profit"],
        "invalidation": proposal["invalidation"],
        "issued_at": now,
        "expires_at": (utils.parse_iso(now) + timedelta(minutes=limits["ticket_expiry_minutes"])).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "ISSUED",
        "mode": cfg["mode"],
        "issue_url": None,
    }


def main() -> int:
    cfg = utils.load_yaml(utils.ROOT / "config" / "portfolio.yaml")
    limits = utils.load_yaml(utils.ROOT / "config" / "risk_limits.yaml")
    status = utils.load_json(utils.ROOT / "state" / "system-status.json")
    positions = utils.load_json(utils.ROOT / "ledger" / "positions.json")
    fills_path = utils.ROOT / "ledger" / "fills.jsonl"
    fills = [json.loads(l) for l in fills_path.read_text().splitlines() if l.strip()] if fills_path.exists() else []

    if status.get("kill_switch"):
        print("KILL SWITCH engaged: no tickets."); return 1
    if cfg["mode"] == "LIVE" and not (status.get("live_approved") or False):
        print("LIVE mode requires live_approved=true in state, set only after you open LIVE_APPROVED."); return 1

    today = utils.today_utc()
    proposals = sorted((utils.ROOT / "orders" / "proposals").glob("*.json"))
    reviews = sorted((utils.ROOT / "orders" / "reviews").glob("*.json"))
    if not proposals or not reviews:
        print("nothing to do: no proposals or reviews yet"); return 0

    proposal = utils.load_json(proposals[-1])
    review = utils.load_json(reviews[-1])
    ok, reasons = can_issue(proposal, review, status, limits, fills, positions, today)
    if not ok:
        print("REJECTED: " + "; ".join(reasons)); return 1

    ticket = build_ticket(proposal, review, cfg, limits, status)
    out = utils.ROOT / "orders" / "tickets" / ("%s.json" % ticket["ticket_id"])
    utils.save_json(out, ticket)
    status["pending_ticket"] = ticket["ticket_id"]
    status["updated_at"] = utils.now_iso()
    utils.save_json(utils.ROOT / "state" / "system-status.json", status)

    print("TICKET_PATH=%s" % out.relative_to(utils.ROOT))
    print("TICKET_ID=%s" % ticket["ticket_id"])
    print("---ISSUE-BODY---")
    print("## Order ticket %s" % ticket["ticket_id"])
    print("")
    print("| field | value |")
    print("|---|---|")
    for k in ("symbol", "side", "order_type", "quantity", "notional", "stop_loss", "take_profit", "mode"):
        print("| %s | %s |" % (k, ticket[k]))
    print("| entry band | %s - %s |" % (ticket["entry_band"]["low"], ticket["entry_band"]["high"]))
    print("")
    print("**Thesis:** %s" % proposal["thesis"])
    print("")
    print("**Invalidation:** %s" % ticket["invalidation"])
    print("")
    print("Execute manually on the exchange, then comment:")
    print('\u0060/fill {"price": <fill>, "quantity": %s, "executed_at": "<UTC>", "fee": <fee>}\u0060' % ticket["quantity"])
    print("or \u0060/skip <reason>\u0060 to decline. Ticket expires at %s." % ticket["expires_at"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
