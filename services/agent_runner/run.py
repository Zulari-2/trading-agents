"""Run an LLM agent inside GitHub Actions (alternative to Gemini/ChatGPT tasks).

Usage: python run.py --agent technical-analyst [--proposal <path>]
Reads the agent's prompt.md, builds inputs from repo files, calls the model
(OpenAI-compatible or Gemini), validates the JSON against the schema, writes
the output, updates the heartbeat. Fails closed on invalid output.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests  # noqa: E402
from jsonschema import validate  # noqa: E402

from shared import utils  # noqa: E402

SCHEMA_DIR = utils.ROOT / "services" / "shared" / "schemas"

SCHEMA_FOR = {
    "technical-analyst": "technical-signal.schema.json",
    "sentiment-analyst": "sentiment-signal.schema.json",
    "trader": "order-proposal.schema.json",
    "risk-manager": "order-review.schema.json",
}
OUT_DIR_FOR = {
    "technical-analyst": "signals/technical",
    "sentiment-analyst": "signals/sentiment",
    "trader": "orders/proposals",
    "risk-manager": "orders/reviews",
    "auditor": "reports/reflections",
}


def latest(pattern):
    files = sorted(utils.ROOT.glob(pattern))
    return files[-1] if files else None


def build_inputs(agent: str, proposal_path):
    w = []
    if agent == "technical-analyst":
        d = utils.ROOT / "data" / "market" / utils.today_utc()
        for snap in sorted(d.glob("*.json")) if d.exists() else []:
            data = utils.load_json(snap)
            w.append("SNAPSHOT %s:\n%s" % (snap.name, json.dumps(data.get("indicators", {}))))
    elif agent == "sentiment-analyst":
        try:
            fg = requests.get("https://api.alternative.me/fng/?limit=7", timeout=15).json()
            w.append("FEAR_GREED_LAST_7D: %s" % json.dumps([d["value"] for d in fg["data"]]))
        except Exception as e:  # noqa: BLE001
            w.append("FEAR_GREED unavailable: %s" % e)
    elif agent == "trader":
        for pat in ("signals/technical/*.json", "signals/sentiment/*.json",
                    "ledger/positions.json", "state/system-status.json"):
            f = latest(pat)
            if f:
                w.append("%s:\n%s" % (pat, f.read_text()[:4000]))
    elif agent == "risk-manager":
        if proposal_path:
            w.append("PROPOSAL:\n%s" % json.dumps(utils.load_json(proposal_path)))
        for pat in ("ledger/positions.json", "state/system-status.json"):
            f = latest(pat)
            if f:
                w.append("%s:\n%s" % (pat, f.read_text()[:2000]))
        fills = utils.ROOT / "ledger" / "fills.jsonl"
        if fills.exists():
            w.append("RECENT_FILLS:\n%s" % "\n".join(fills.read_text().splitlines()[-10:]))
    refl = latest("reports/reflections/*.md")
    if refl:
        w.append("LATEST_REFLECTION (%s):\n%s" % (refl.name, refl.read_text()[:3000]))
    if not w:
        w.append("(no inputs found - fail closed)")
    return "\n\n".join(w)


def call_model(system: str, user: str) -> str:
    if os.environ.get("GEMINI_API_KEY"):
        model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
        r = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model,
            params={"key": os.environ["GEMINI_API_KEY"]},
            json={"systemInstruction": {"parts": [{"text": system}]},
                  "contents": [{"parts": [{"text": user}]}],
                  "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}},
            timeout=120,
        )
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    if os.environ.get("OPENAI_API_KEY"):
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": "Bearer %s" % os.environ["OPENAI_API_KEY"]},
            json={"model": model, "temperature": 0.2,
                  "response_format": {"type": "json_object"},
                  "messages": [{"role": "system", "content": system},
                               {"role": "user", "content": user}]},
            timeout=120,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    raise RuntimeError("no model key configured (GEMINI_API_KEY or OPENAI_API_KEY)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True,
                    choices=["technical-analyst", "sentiment-analyst", "trader", "risk-manager", "auditor"])
    ap.add_argument("--proposal")
    args = ap.parse_args()

    if utils.load_json(utils.ROOT / "state" / "system-status.json").get("kill_switch"):
        print("kill switch engaged; agent skipped"); return 1

    system = (utils.ROOT / "agents" / args.agent / "prompt.md").read_text(encoding="utf-8")
    user = build_inputs(args.agent, args.proposal)
    raw = call_model(system, user)

    out_dir = utils.ROOT / OUT_DIR_FOR[args.agent]
    stamp = utils.now_iso().replace(":", "").replace("-", "")
    if args.agent == "auditor":
        (out_dir / ("%s-reflection.md" % stamp[:8])).write_text(raw, encoding="utf-8")
        print("WROTE %s" % out_dir.name)
    else:
        data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        schema = json.loads((SCHEMA_DIR / SCHEMA_FOR[args.agent]).read_text())
        data.setdefault("model", os.environ.get("OPENAI_MODEL", os.environ.get("GEMINI_MODEL", "unknown")))
        data.setdefault("prompt_version", "1")
        data.setdefault("input_commit", os.environ.get("GITHUB_SHA", "local"))
        validate(instance=data, schema=schema)
        key = data.get("symbol") or data.get("scope") or data.get("proposal_id") or data.get("review_id") or "x"
        fname = "%s-%s.json" % (stamp, key)
        utils.save_json(out_dir / fname, data)
        print("WROTE %s/%s" % (OUT_DIR_FOR[args.agent], fname))

    st = utils.load_json(utils.ROOT / "state" / "system-status.json")
    st.setdefault("heartbeats", {})[args.agent] = utils.now_iso()
    st["updated_at"] = utils.now_iso()
    utils.save_json(utils.ROOT / "state" / "system-status.json", st)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
