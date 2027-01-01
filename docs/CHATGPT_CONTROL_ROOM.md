# ChatGPT Manual Control Room

**Status:** interactive/manual operating profile; not a claim that all MCP servers or all six scheduled agents are installed.

**Repository:** `Zulari-2/trading-agents`  
**Working branch:** `architecture/agent-tooling-skills-and-claude-executor`  
**Exchange scope:** Binance Spot only  
**Timezone:** Asia/Karachi  
**Durable state:** GitHub artifacts, not chat memory

## 1. Purpose

This document defines how the connected ChatGPT account can serve as the interactive control room when scheduled-task capacity is exhausted or when an operator requests an immediate task in chat.

A manual invocation is an on-demand run in the current conversation. It does not create another Scheduled task. It is not a continuously running worker, event listener, or independent model process. The assistant must cold-boot from the repository for every requested role and must report exactly what it could and could not inspect or persist.

Use the agent contracts and prompts under `agents/` as the role-specific source of truth. This file coordinates those roles; it does not replace them.

## 2. Current ChatGPT integration inventory

The following is the intended operating inventory for this account. A connection is considered active only when the tool is visible and usable in the current run.

| Integration | Current status | Permitted use |
|---|---|---|
| GitHub app/connector | Connected in ChatGPT | Repository reads and available GitHub actions; still verify permissions and exact operation success |
| Native ChatGPT web research | Available where appropriate | Current public sources, sentiment/news, source verification |
| TradingView MCP | Not connected/verified | Do not claim TradingView tool use |
| Binance public market-data MCP | Not connected/verified | Do not claim direct Binance MCP data |
| CoinGecko MCP | Not connected/verified | Use web research only as a separately labelled secondary source |
| Crypto sentiment MCP (Santiment) | Not connected/verified; selected server requires its own key | Do not invent social-volume or dominance readings |
| Alternative.me Fear & Greed MCP | Not connected/verified | A public webpage may be researched, but label it as a web source, not MCP |
| Gloria MCP | Not connected/verified | Do not claim Gloria results |
| CryptoPanic API | Not connected/verified; requires token | Do not claim API access |
| Restricted Binance Spot Execution Gateway | Not deployed/verified | No order submission, cancellation, replacement, or account mutation |

### Account and plan constraints

ChatGPT custom remote MCP connections are available on eligible Business and Enterprise/Edu workspaces, not this Free account. The missing third-party MCPs cannot be made available merely by pasting their URLs into an agent prompt.

The GitHub app and native web research are not substitutes for a direct market-data MCP, a deterministic indicator pipeline, or the restricted execution gateway.

Role instructions and external skill repositories are reference material; a GitHub `SKILL.md` URL is not automatically imported as an executable ChatGPT skill. Apply the role contract and skill guidance manually, and report which references were actually inspected.

## 3. Manual invocation protocol

When the operator asks to run an agent, the assistant must:

1. Identify the requested agent and task scope.
2. Read its `AGENT.md`, `prompt.md`, linked schema, relevant configuration, state, and required inputs from the working branch.
3. Verify the branch name and the latest commit SHA before relying on repository data.
4. Check timestamps and freshness. Do not infer unseen files or fill gaps from memory.
5. Use only role-authorized tools listed below.
6. Produce the required structured artifact or a clearly labelled blocked/no-op result.
7. Persist only to paths permitted by the role contract and only when the available GitHub operation is authorized and confirmed successful.
8. Report input commit, evidence, tools actually used, outputs, validation, blockers, and whether a repository write actually succeeded.

If the requested branch or any required path cannot be read, stop the affected part of the workflow and report the exact missing dependency. Do not silently fall back to `main`.

A user message asking to run an agent is an on-demand invocation; it does not require creating another Scheduled task. Normal ChatGPT usage and tool limits still apply.

## 4. Agent registry and manual commands

The operator may use these natural-language commands in ChatGPT:

- **Agent 1:** "Run Agent 1 Technical Analyst now for BTCUSDT and ETHUSDT."
- **Agent 2:** "Run Agent 2 Sentiment Analyst now for the watchlist."
- **Agent 3:** "Run Agent 3 Trader now. Produce a proposal or NO_TRADE."
- **Agent 4:** "Run Agent 4 Risk Manager on proposal <proposal_id>."
- **Agent 5:** "Run Agent 5 Auditor for the last <period>."
- **Agent 6:** "Run Agent 6 execution preflight for proposal <proposal_id> — do not submit an order."

The operator can also ask for ordinary research or repository maintenance without invoking a trading role. The assistant must not silently turn an informational question into a trade proposal.

## 5. Role boundaries

### Agent 1 — Technical Analyst

Canonical contract: `agents/technical-analyst/AGENT.md` and `agents/technical-analyst/prompt.md`.

- Read-only technical interpretation of committed `data/market/` snapshots and deterministic pipeline indicator values.
- Initial watchlist: BTCUSDT and ETHUSDT from `config/watchlist.yaml`.
- Required schema: `services/shared/schemas/technical-signal.schema.json`.
- Output location: `signals/technical/`.
- No BUY/SELL recommendations, order proposals, position sizing, or exchange permissions.
- CCXT/pandas-ta (or the repository's pinned deterministic equivalent) remains canonical. The assistant must not substitute unverified web prices or recalculate canonical values from unrelated sources.
- A missing or stale market snapshot means no normal signal. Do not manufacture a signal.
- TradingView, Binance public market-data MCP, and CoinGecko MCP must be described as unavailable until actually connected. Native web sources may be used only as supplementary, clearly labelled research and cannot replace the canonical snapshot.

### Agent 2 — Sentiment Analyst

Canonical contract: `agents/sentiment-analyst/AGENT.md` and `agents/sentiment-analyst/prompt.md`.

- Read-only research using GitHub plus native public web research where useful.
- Selected crypto-sentiment, Fear & Greed, Gloria, and CryptoPanic MCP/API integrations are not currently verified as connected.
- Cite source URLs and publication/observation timestamps. Separate confirmed facts from rumours; deduplicate stories; identify asset scope and confidence.
- Never invent social-volume, dominance, Fear & Greed, or feed results.
- Do not recommend trades.
- Follow the actual sentiment schema and output path defined in the repository. If a required schema or feed is missing, mark the run blocked rather than fabricate a complete sentiment score.

### Agent 3 — Trader / Synthesizer

Canonical contract: `agents/trader/AGENT.md` and `agents/trader/prompt.md`.

- GitHub-only evidence. No self-sourced live prices, market browsing, exchange account, or execution tools.
- Reads validated technical and sentiment artifacts, portfolio/ledger state, system status and current risk limits.
- NO_TRADE is the default. Follow the exact thresholds and freshness rules in the role prompt.
- At most one proposal per run, in the repository-defined schema and `orders/proposals/`.
- Never include final size, leverage, or execution claims. Never approve its own proposal.

### Agent 4 — Risk Manager

Canonical contract: `agents/risk-manager/AGENT.md` and `agents/risk-manager/prompt.md`.

- GitHub-only evidence; no market-data or exchange-account MCP.
- Reads the exact proposal, cited signals, `ledger/positions.json`, `ledger/fills.jsonl`, `config/risk_limits.yaml`, `state/system-status.json`, and latest reflection.
- Required schema: `services/shared/schemas/order-review.schema.json`.
- Output location: `orders/reviews/`.
- All five checks must be present: `confidence_ok`, `cooldown_ok`, `open_positions_ok`, `trades_today_ok`, `no_pending_ticket`.
- Any check that cannot be verified from current repository state is false and results in VETO.
- The deterministic risk engine is authoritative for hard limits. The AI review is an independent additional judgment layer.
- A conversation-only APPROVE is not a production approval; do not claim it has been persisted or accepted by the Order Desk unless the exact committed artifact and downstream validation are verified.
- The intended trigger is immediately on a new proposal. The Free account cannot create GitHub event-triggered tasks. Do not approximate this with daily/hourly polling: the current proposal expiry is 15 minutes. Manual review must inspect expiry and reject an expired proposal.

### Agent 5 — Auditor / Reflector

Canonical contract: `agents/auditor/AGENT.md` and `agents/auditor/prompt.md`.

- GitHub-only evidence from trades, fills, fees, ledger, proposals, reviews, veto history, reflections, and risk configuration (read-only).
- Every claimed pattern requires at least two concrete examples.
- Distinguish strategy, calibration, execution, and discipline problems.
- Propose the smallest evidence-backed improvement. Create a narrowly scoped issue only when authorized; do not directly change code, configuration, prompts, risk limits, or merge a PR.

### Agent 6 — Claude Spot Execution Agent

Canonical contract: `agents/execution-agent/AGENT.md`, `agents/execution-agent/prompt.md`, and `agents/execution-agent/skills/claude-spot-execution/SKILL.md`.

- Claude remains the designated execution authority under the approved architecture.
- The restricted Binance Spot Execution Gateway is not deployed or connected to this ChatGPT account.
- ChatGPT may perform a read-only execution preflight, explain missing gates, and draft a non-executable plan for review.
- ChatGPT must never submit, cancel, replace, or claim to have executed an exchange order.
- No general Binance account/trading MCP is allowed as a substitute for the restricted gateway.
- No live execution is enabled by this document.

## 6. Safe on-demand research and actions

The assistant can use tools actually available in the current conversation, including GitHub repository operations where authorized and native web research. It must not overstate tool coverage.

For every action, distinguish:
- **Research completed:** sources fetched and cited.
- **Draft prepared:** content proposed but not written.
- **GitHub write completed:** exact tool operation returned success; cite the path/commit.
- **External action completed:** the external system returned a confirming result.
- **Blocked:** a permission, integration, stale-data, schema, or safety condition prevented the action.

Never tell the operator a file was committed, an MCP was connected, a task ran, or an order executed without a confirming result.

## 7. Credential handling

Never request API keys in chat or put credentials in:
- prompts or agent instructions
- GitHub issues, commits, PR descriptions, or source files
- execution plans or run logs
- scheduled task instructions

Credentials belong in the provider's OAuth flow or a managed secret store. The Binance secret must remain server-side in the future execution gateway. Use public-data-only access for analysis.

If a key is accidentally pasted into chat or GitHub, tell the operator to revoke/rotate it and remove the exposed copy through the relevant provider workflow.

## 8. Current scheduled tasks

The account currently has three active Scheduled tasks:
- Agent 2 Sentiment Analyst — daily, approximately 08:00 Asia/Karachi.
- Agent 3 Trader / Synthesizer — daily, approximately 15:00 Asia/Karachi.
- Agent 5 Auditor / Reflector — weekly Sunday, approximately 19:00 Asia/Karachi.

The Free plan allows up to three active tasks and recurring tasks no more frequently than daily. Keep these tasks intact unless the operator explicitly asks to change them. Agents 1 and 4 are available for manual on-demand invocation; Agent 4 cannot meet its 15-minute event-driven production requirement without an eligible event-triggered integration. Agent 6 remains preflight-only in ChatGPT.

## 9. Operational status checklist

At the start of a multi-agent run, report these statuses rather than assuming them:

- GitHub connected and the repository/branch is readable.
- Working branch is the expected architecture branch.
- Required schemas and configs can be read.
- Market snapshots and ledger files are current.
- Any role-specific MCPs are genuinely available in the current run.
- The system mode and kill switch state are read from current repository state.
- No live-trading permission is inferred from a prompt or from the presence of credentials.

The repository's current checked-in `state/system-status.json` was PAPER mode with `live_approved=false`; always fetch the latest state before using that as a current claim.

## 10. Completion standard

A run is complete only when:
- the correct role contract was read,
- all required inputs were checked,
- output passed its schema or was explicitly marked blocked,
- persistence status is truthful,
- no role boundary was crossed,
- and the final report names evidence, actions, and unresolved dependencies.

A well-justified NO_TRADE, VETO, or BLOCKED result is a valid outcome.

## 11. Loadable skills and Central Mind

Before any manual ChatGPT role invocation, load:
- `skills/central-mind/SKILL.md`
- every mandatory shared skill in `skills/README.md`
- the selected agent's `agents/<agent>/skills/README.md` pack
- role contract, prompt and relevant schema

Every run should recover prior actions from `state/agent-memory/<agent>.md` and recent `state/agent-runs/<agent>/` records, then create a new immutable run record and update the summary if GitHub writes are available. The skill files are repository instructions; GitHub MCP authentication and scope must be connected independently.

## 12. Updated manual-first interaction

Manual requests are first-class, not a fallback mode. The operator can invoke any role from chat by name. Existing schedules can continue independently; when one runs, it uses the same skill stack and Central Mind protocol. The currently enabled task list is provider/account state and is not inferred from this guide.

ChatGPT may perform manual research, GitHub operations, Agent 2/3/5 tasks and preflight checks for any role when tools and inputs permit. It cannot impersonate Gemini or Claude. Agent 6 live/paper order mutations remain unavailable here until the restricted execution gateway is deployed and connected to Claude.
