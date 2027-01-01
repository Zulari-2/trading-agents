# Pending Agent Tasks

This file is a human-readable coordination index. Immutable run records and GitHub issue state remain authoritative.

## Current rollout

- [ ] Connect/verify each agent's approved MCP servers in its native web app.
- [ ] Import/enable repository-owned skill packs in each platform.
- [ ] Implement a tested run-record/schema validation workflow.
- [ ] Validate the market-data freshness and data pipeline outputs.
- [ ] Implement and test proposal-to-risk-review event trigger; 15-minute proposal expiry cannot be supported by daily manual review.
- [ ] Implement secure restricted Binance Spot Execution Gateway before any Agent 6 order action.
- [ ] Keep execution mode PAPER/DRY_RUN until all activation gates pass.
- [ ] Review and merge architecture/skills PRs only after owner review.

## Operating principle

Any manual agent invocation must load Central Mind, recover the previous agent summary and relevant immutable run records, perform one bounded task, and log the result. Schedules are optional triggers, not prerequisites for agent execution.
