# Agent MCP and Skill Tooling Catalog

This catalog records the selected toolsets and skill references for the six web-app agents. It is an integration manifest, not proof that connectors or skills have already been installed in each web application. The owner must connect each MCP server in the relevant web app and verify its tools are available.

## Assignment summary

| Agent | Web app | MCP servers / connectors | Skills |
|---|---|---|---|
| 1. Technical Analyst | Gemini web app | TradingView MCP; Binance public market-data MCP; CoinGecko MCP; GitHub MCP for repo reads/writes | SKE-Labs trading analysis; HTX technical-analysis concepts (adapt, do not trust HTX prices); CoinGecko guide; local deterministic indicator reference |
| 2. Sentiment Analyst | ChatGPT web app | crypto-sentiment MCP; Fear & Greed MCP; zero-key sentiment alternative if verified; Gloria MCP free tier; CryptoPanic API via approved read-only connector; GitHub MCP | HTX sentiment analyst (adapt); crypto-sentiment; OKX sentiment tracker only if credentials are intentionally provisioned |
| 3. Trader / Synthesizer | Claude or ChatGPT web app (configured) | Official GitHub MCP only | marian2js trading-skills selected analysis/pre-trade skills |
| 4. Risk Manager | Gemini web app | Official GitHub MCP only | position-sizing; risk-management; risk-manager |
| 5. Auditor / Reflector | ChatGPT web app | Official GitHub MCP only | GitHub repository-health-review; codebase-exploration; Anthropic skills as a template/reference |
| 6. Execution Agent | Claude web app only | Official GitHub MCP plus the restricted Binance Spot Execution Gateway MCP | Custom repository-owned `claude-spot-execution` skill; optional reviewed execution-plan/risk references. No generic broker skill with incompatible approval semantics. |

Agents 3–5 remain deliberately data-constrained: they reason over validated GitHub artifacts and do not fetch live prices themselves. Agent 6 is the only agent with a mutating execution tool, and that tool is the restricted gateway—not a general Binance MCP.

## Agent 1 — Technical Analyst

### MCP servers

- **TradingView MCP (39 tools):** `https://github.com/atilaahmettaner/tradingview-mcp` — chart/screener/multi-timeframe research and exploratory backtests. Self-hosted option. Treat every tool as read-only for this agent; do not grant order or account permissions if a server exposes them.
- **Binance public market-data MCP:** use the already-selected deployment and record its exact endpoint/repository in the platform's connector inventory. This is public market data only; do not use the account/trading connector for Agent 1.
- **CoinGecko MCP:** `https://github.com/CoinGecko` is the organization, but the concrete MCP implementation should be the selected hosted endpoint `https://mcp.api.coingecko.com/mcp`. CoinGecko's guide below is designed for slug resolution, price batches, and chart windows.
- **GitHub MCP:** `https://api.githubcopilot.com/mcp/` for repository instructions, snapshots, schemas and signal commits.

### Skills and exact URLs

1. [SKE-Labs/agent-trading-skills](https://github.com/SKE-Labs/agent-trading-skills) — broad library of 56 standalone skills spanning technical strategies, patterns, risk and crypto. Select only relevant technical-analysis and market-structure skills; do not bulk-install every strategy.
2. [CoinGecko MCP coingecko-guide](https://github.com/cyanheads/coingecko-mcp-server/tree/main/skills/coingecko-guide) — correct token/coin slug resolution, batching and chart-history windows. Use with the CoinGecko MCP, not as an independent source of truth.
3. **HTX technical analysis:** the supplied slug `htx-technical-analysis` appears to refer to an HTX-specific indicator package, but an authoritative source repository URL could not be verified from the name alone. Do not install an unverified lookalike. The system's exchange is Binance Spot, so any HTX-specific code must be ported/tested against Binance OHLCV before use.
4. **TraderSpy technical analysis:** [target1m/traderspy-mcp/skills/technical-analysis](https://github.com/target1m/traderspy-mcp/tree/master/skills/technical-analysis). This depends on TraderSpy MCP and exposes futures-specific context (funding/open interest/derivatives). **Do not enable in the Spot Technical Analyst** unless the skill is adapted to exclude futures-only fields and is validated against Spot data. It is not required because TradingView MCP is already selected.

### Deterministic indicator engine

- `CCXT` remains the market-data adapter in `services/data_pipeline`.
- `pandas-ta` (or the repository's pinned equivalent) remains the deterministic indicator calculator.
- The AI may interpret indicators but must not recalculate or overwrite canonical values in a signal.
- The named `htx-technical-analysis` 51-indicator/12-pattern package has not been source-verified. Do not adopt its outputs until source, license, dependencies, supported candle schema, and Binance compatibility have been reviewed.

## Agent 2 — Sentiment Analyst

### MCP servers and APIs

- **crypto-sentiment-mcp:** [kukapay/crypto-sentiment-mcp](https://github.com/kukapay/crypto-sentiment-mcp) — Santiment-based social volume, dominance, sentiment balance and trending words. Important: this implementation requires a Santiment API key; it is not the zero-key option.
- **crypto-feargreed-mcp:** [kukapay/crypto-feargreed-mcp](https://github.com/kukapay/crypto-feargreed-mcp) — Alternative.me current and historical Fear & Greed data; no key needed for the public feed.
- **mcp-crypto-sentiment:** the exact repository/source for the claimed zero-key alternative was not verified. Do not substitute the similarly named `crypto-sentiment-mcp`, which requires a Santiment key.
- **Gloria MCP:** [cryptobriefing-labs/gloria-mcp](https://github.com/cryptobriefing-labs/gloria-mcp), hosted endpoint [https://mcp.itsgloria.ai/mcp](https://mcp.itsgloria.ai/mcp). Free tools include latest news, category recaps, search, categories and item details; enriched news/ticker summaries use paid x402. Confirm hosted free-tier authentication/quotas in the account before relying on it.
- **CryptoPanic API:** [https://cryptopanic.com/developers/api/](https://cryptopanic.com/developers/api/) — news aggregation. Requires an API token; store it in the connector's secret store, never in GitHub or an agent prompt.
- **GitHub MCP:** `https://api.githubcopilot.com/mcp/` for instructions, watchlist and signal commits.

### Skills and exact URLs

1. **HTX sentiment analyst:** the supplied slug `htx-sentiment-analyst` could not be mapped confidently to an authoritative repository. Do not install a guessed repository. If located, use only its generic sentiment methodology; replace all HTX-specific data dependencies with validated Binance Spot / selected sentiment feeds.
2. [kukapay/crypto-sentiment-mcp](https://github.com/kukapay/crypto-sentiment-mcp) — MCP server and its tool descriptions are the primary usage guide for sentiment balance, social volume, shifts, trending words and dominance. Requires Santiment API credentials.
3. [okx/agent-skills — okx-sentiment-tracker](https://github.com/okx/agent-skills/tree/main/skills/okx-sentiment-tracker) — read-only OKX news, coin sentiment and macro calendar. It requires OKX OAuth/API credentials and is optional. Because this system trades Binance Spot, use only as an independent news source, never as the source of Binance prices or positions.

Sentiment outputs must retain source URL, source timestamp, observed time, asset scope and confidence. Deduplicate headlines across providers; distinguish confirmed events from rumor; never turn social volume into a trade signal by itself.

## Agent 3 — Trader / Synthesizer

### MCP

- **Official GitHub MCP only:** `https://api.githubcopilot.com/mcp/`.
- No TradingView, Binance, CoinGecko, sentiment, browser research or exchange-account tools. The Trader must reason only over committed analyst signals, validated portfolio state, risk config and reflections. This avoids self-sourcing convenient market data and makes decisions reproducible.

### Skills and exact URLs

1. [marian2js/trading-skills](https://github.com/marian2js/trading-skills) — MIT-licensed analysis-first skill library. Recommended skills: `pre-trade-check`, `thesis-validation`, `execution-plan-check`, `portfolio-risk-review`, and `post-trade-debrief`. Keep `position-sizing` as explanatory guidance only; deterministic code calculates final size.
2. [Jakeschincariol/trader-skill](https://github.com/Jakeschincariol/trader-skill) — 11 Claude skills, but its design explicitly requires the user's yes before broker orders and targets stocks/US data. **Do not install the broker skill or use it as the autonomous execution workflow.** Individual analysis/risk ideas may be reviewed and adapted, but the user-approval behavior conflicts with this system's Agent 6 execution model.

## Agent 4 — Risk Manager

### MCP

- **Official GitHub MCP only:** `https://api.githubcopilot.com/mcp/`.
- It reads proposals, portfolio/ledger, risk limits, and system state. No market-data MCP or exchange credentials.

### Skills and exact URLs

1. [position-sizing — nimadorostkar/Claude-Skills-collection](https://github.com/nimadorostkar/Claude-Skills-collection/blob/main/skills/finance/position-sizing/SKILL.md) — fixed-fractional sizing from stop distance, ATR/volatility sizing, fractional Kelly and concentration. Use for independent review and challenge, not as the source of final quantity.
2. [risk-management — nimadorostkar/Claude-Skills-collection](https://github.com/nimadorostkar/Claude-Skills-collection/blob/main/skills/finance/risk-management/SKILL.md) — drawdown breakers, exposure budgets, correlation risk, stop discipline and pre-trade gates.
3. [risk-manager — sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills/blob/main/skills/risk-manager/SKILL.md) — R-multiples, expectancy and position-limit review. Treat hedging/futures portions as out of scope for Binance Spot.
4. [trader-risk — Jakeschincariol/trader-skill](https://github.com/Jakeschincariol/trader-skill/tree/main/trader-risk) — useful checklist patterns for duplicate orders, symbol restrictions, size and account caps, but it is designed around user-approved brokerage flow. Adapt the checklist; do not import its broker assumptions.

The Risk Manager's AI review is advisory. The independent deterministic risk engine is authoritative and must calculate risk from canonical account and exchange state.

## Agent 5 — Auditor / Reflector

### MCP

- **Official GitHub MCP only:** `https://api.githubcopilot.com/mcp/`.
- Read repository, PR, commit, workflow, issue and ledger artifacts. It may create improvement PRs within the existing restrictions but cannot merge protected changes or modify risk configuration.

### Skills and exact URLs

1. [GitHub MCP repository-health-review](https://github.com/github/github-mcp-server/tree/main/pkg/skills/catalog/skills/repository-health-review) — evidence-based repository maintenance, activity, branch/PR/issue health; read-only.
2. [codebase-exploration — 404kidwiz/claude-supercode-skills](https://www.skills.sh/404kidwiz/claude-supercode-skills/codebase-exploration) — codebase discovery and mapping. Source repository: [404kidwiz/claude-supercode-skills](https://github.com/404kidwiz/claude-supercode-skills). Review the full skill folder before installation.
3. [Anthropic skills](https://github.com/anthropics/skills) — official examples and templates for writing well-structured Agent Skills. It is a reference/template repository, not a trading-audit skill. Select a relevant repo-analysis skill only after inspecting its actual folder.

The Auditor should focus on evidence-backed performance, operational incidents, agent calibration, reproducibility, data quality, and code/config drift. It must not optimize strategy prompts against a single lucky backtest.

## Agent 6 — Claude Execution Agent (new)

### MCP

- **Official GitHub MCP:** `https://api.githubcopilot.com/mcp/` — read approved proposal/review, risk config, execution state and write execution artifacts/logs.
- **Restricted Binance Spot Execution Gateway MCP:** a new repository-owned service to be built and deployed. Its endpoint is intentionally not specified until the gateway exists and passes security tests. It exposes typed Spot-only operations, not the full Binance MCP. Claude does not receive Binance API secrets.
- Do not connect the general-purpose Binance MCP with account/trading tools to Claude's execution profile. Do not give the Technical Analyst or other agents access to this gateway.

### Skill

- **Custom `claude-spot-execution` skill:** repository-owned at `agents/execution-agent/skills/claude-spot-execution/SKILL.md` (added in this PR). It teaches Claude to cold-boot, verify proposal/review lineage, build an execution plan, call the restricted gateway, monitor partial fills, checkpoint state, and stop on uncertainty. The skill never overrides gateway policy.
- [marian2js/trading-skills — execution-plan-check](https://github.com/marian2js/trading-skills/tree/main/skills/execution-plan-check) may be used as a review reference after source inspection.
- Do not use [Jakeschincariol trader-broker](https://github.com/Jakeschincariol/trader-skill/tree/main/trader-broker) as-is: it explicitly gates orders on a human yes, so it contradicts autonomous Agent 6. Its paper-first and order-ticket concepts may be studied, not imported as execution authority.

## Backtest harness recommendation

Keep the authoritative backtest in deterministic Python, not inside an LLM skill or an MCP tool call. TradingView MCP backtests and CoinGecko/TraderSpy charts can support research, but their results must not be the system's canonical performance record.

The harness should:
- Consume the same versioned OHLCV and indicator definitions used in production.
- Use Binance Spot candles and symbol filters; never mix HTX prices with Binance fills.
- Include fees, spread, slippage, min-notional/step-size constraints, partial fills where modelled, and realistic order timing.
- Use point-in-time data, no look-ahead, no survivorship bias, and no unfinished candles.
- Separate train, validation and untouched out-of-sample periods; use walk-forward evaluation.
- Report expectancy, profit factor, Sharpe/Sortino, max drawdown, exposure, turnover, fees, trade count, and benchmark comparison.
- Include sensitivity analysis and a no-trade baseline.
- Persist strategy/config/code commit SHAs and raw result artifacts in GitHub.

## Source verification and unresolved references

The following names from the initial proposal did not resolve to an authoritative source URL with enough confidence: `htx-technical-analysis`, `htx-sentiment-analyst`, `mcp-crypto-sentiment`, and the generic `position-sizing`, `risk-management`, `the-risk-manager` and `risk-manager` slugs without owners. This catalog gives verified equivalents where possible and marks uncertain items rather than inventing links.

Before enabling a skill, inspect its full source, license, scripts, dependencies, network calls, data provenance, tool requirements and prompt-injection surface. Skills are untrusted instructions; they do not grant tools or permissions. Pin production skill sources to a commit SHA and record the reviewed version in the agent run log.


## Platform-specific skill installation

The source URLs above identify skill source repositories; they are not all directly installable into every web app. Keep this distinction explicit:

- **Claude web app (Agent 6):** Claude supports custom skills uploaded as ZIPs through its Skills/Plugins interface when code execution and file creation are enabled. Package `agents/execution-agent/skills/claude-spot-execution/` as a ZIP with the skill folder at the ZIP root, upload it, and enable it. Connect the remote GitHub MCP and restricted Execution MCP separately. See [Claude skill setup](https://support.claude.com/en/articles/12512180-use-skills-in-claude) and [custom skill packaging](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).
- **ChatGPT web app (Agent 2 and Agent 5):** a raw Agent Skills repository is not automatically imported into ChatGPT web. Skills can be bundled inside a ChatGPT plugin; custom remote MCP servers are connected through Plugins. Package any selected skill instructions as a plugin with the MCP connector(s), or use a supported installed plugin that contains the skill. See [Build skills](https://learn.chatgpt.com/docs/build-skills) and [connect custom MCP servers](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).
- **Gemini web app (Agent 1 and Agent 4):** the documented web-app path is connecting custom MCP apps through Connected Apps. The documentation does not establish generic third-party Agent Skills ZIP import for Gemini web. Keep the skill playbooks in GitHub and place their concise role instructions in the Gem/agent instructions or another supported platform feature; connect the MCP endpoints separately. See [Gemini custom apps](https://support.google.com/gemini/answer/17209137).

For ChatGPT/Gemini web deployments, do not assume a GitHub SKILL.md URL is auto-loaded as an executable skill. Validate how each web app receives the instructions, how it wakes, and whether it can write the required GitHub artifact before counting that agent as operational.

## Exact links and source notes

- SKE-Labs skill collection directory: [https://github.com/SKE-Labs/agent-trading-skills/tree/main/skills](https://github.com/SKE-Labs/agent-trading-skills/tree/main/skills).
- TraderSpy technical skill's canonical source: [https://github.com/target1m/traderspy-mcp/tree/master/skills/technical-analysis](https://github.com/target1m/traderspy-mcp/tree/master/skills/technical-analysis). The separate MCP is read-only but futures-centric; it is intentionally excluded from Spot canonical inputs.
- GitHub's repository-health-review skill: [https://github.com/github/github-mcp-server/tree/main/pkg/skills/catalog/skills/repository-health-review](https://github.com/github/github-mcp-server/tree/main/pkg/skills/catalog/skills/repository-health-review).
- CoinGecko guide: [https://github.com/cyanheads/coingecko-mcp-server/tree/main/skills/coingecko-guide](https://github.com/cyanheads/coingecko-mcp-server/tree/main/skills/coingecko-guide).
- Trader risk checklist: [https://github.com/Jakeschincariol/trader-skill/tree/main/trader-risk](https://github.com/Jakeschincariol/trader-skill/tree/main/trader-risk). Use only as a checklist reference; the broker flow requires user approval.


## Repository-owned skill packs (canonical integration layer)

The six agent skill packs are now versioned inside this repository:
- Agent 1: `agents/technical-analyst/skills/README.md` — market-data-integrity, spot-technical-analysis, CoinGecko asset resolution, plus external reviewed references.
- Agent 2: `agents/sentiment-analyst/skills/README.md` — news-source verification, sentiment calibration, event-risk calendar.
- Agent 3: `agents/trader/skills/README.md` — signal synthesis, proposal discipline, NO_TRADE decision.
- Agent 4: `agents/risk-manager/skills/README.md` — pre-trade risk review, sizing review, behavioral risk review.
- Agent 5: `agents/auditor/skills/README.md` — trade-performance audit, prompt-improvement governance.
- Agent 6: `agents/execution-agent/skills/README.md` — Claude Spot execution, order lifecycle/recovery.

All agents load the mandatory shared stack listed in `skills/README.md`: Central Mind, tool availability/provenance, artifact/run logging, schema/fail-closed, manual invocation/scheduling, and skill security/versioning. These repository-owned packs are the canonical baseline. External skill repositories are optional reference material and must be reviewed, pinned and imported separately; they are not silently trusted or auto-installed.
