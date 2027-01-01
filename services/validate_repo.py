"""CI validation: every artifact must match its schema; config must parse."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jsonschema import validate  # noqa: E402

from shared import utils  # noqa: E402

SCHEMAS = utils.ROOT / "services" / "shared" / "schemas"
MAP = {
    "signals/technical": "technical-signal.schema.json",
    "signals/sentiment": "sentiment-signal.schema.json",
    "orders/proposals": "order-proposal.schema.json",
    "orders/reviews": "order-review.schema.json",
    "orders/tickets": "order-ticket.schema.json",
}

errors = []
for folder, schema_name in MAP.items():
    d = utils.ROOT / folder
    if not d.exists():
        continue
    schema = utils.load_json(SCHEMAS / schema_name)
    for f in sorted(d.glob("*.json")):
        try:
            validate(instance=utils.load_json(f), schema=schema)
        except Exception as e:  # noqa: BLE001
            errors.append("%s: %s" % (f.relative_to(utils.ROOT), str(e)[:200]))

fills = utils.ROOT / "ledger" / "fills.jsonl"
if fills.exists():
    schema = utils.load_json(SCHEMAS / "fill-record.schema.json")
    for i, line in enumerate(fills.read_text().splitlines()):
        if not line.strip():
            continue
        try:
            validate(instance=json.loads(line), schema=schema)
        except Exception as e:  # noqa: BLE001
            errors.append("fills.jsonl line %d: %s" % (i + 1, str(e)[:200]))

for cfg in ("portfolio", "risk_limits", "watchlist"):
    try:
        utils.load_yaml(utils.ROOT / "config" / ("%s.yaml" % cfg))
    except Exception as e:  # noqa: BLE001
        errors.append("config/%s.yaml: %s" % (cfg, str(e)[:200]))

if errors:
    print("INVALID (%d):" % len(errors))
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("all artifacts valid")
