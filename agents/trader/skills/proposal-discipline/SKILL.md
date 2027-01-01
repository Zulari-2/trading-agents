---
name: proposal-discipline
description: Enforce proposal quality, falsifiability, anti-chasing, anti-duplication and NO_TRADE discipline for the Trader.
---

# Proposal Discipline

Before proposing, answer:
1. What exact validated technical evidence supports the directional thesis?
2. What does the sentiment artifact say, and is it contradictory?
3. What current fact would invalidate the thesis?
4. Is the data recent enough for the intended decision?
5. Is an equivalent position or pending ticket already present?
6. Has the system state, breaker or kill switch blocked activity?
7. Is the confidence at or above the configured threshold and genuinely supported?
8. Would NO_TRADE be more honest?

Reject proposal attempts based on:
- stale signals or missing source files;
- a thesis that paraphrases indicators without connecting them;
- unsupported confidence;
- chasing an already extended move without a valid plan;
- revenge trading after a loss;
- duplicate exposure or pending order/ticket;
- contradictions between technical and sentiment inputs;
- missing invalidation condition.

Do not use a skill-derived default as a replacement for config values. Do not manufacture position size or order parameters. The Order Desk and deterministic risk engine own numeric sizing and hard enforcement.
