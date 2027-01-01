# Trading Agents Skill Registry

This repository owns the canonical, versioned skill instructions for the six-agent trading system.

## Mandatory shared skills

- [Central Mind](central-mind/SKILL.md) — cold boot, GitHub memory recovery, run records, memory summaries.
- [Tool availability and MCP provenance](shared/tool-availability-and-mcp-provenance/SKILL.md) — verify actual connectors and tool permissions.
- [Artifact provenance and run logging](shared/artifact-provenance-and-run-logging/SKILL.md) — immutable records and reproducibility.
- [Schema and fail-closed](shared/schema-and-fail-closed/SKILL.md) — validate inputs/outputs and block unsafe decisions.
- [Manual invocation and scheduling](shared/manual-invocation-and-scheduling/SKILL.md) — same workflow for user-triggered and scheduled runs.
- [Skill security and versioning](shared/skill-security-and-versioning/SKILL.md) — review, pin and govern third-party skills.

## Agent skill packs

| Agent | Runtime | Skill pack |
|---|---|---|
| 1 Technical Analyst | Gemini | [Technical Analyst skills](../agents/technical-analyst/skills/README.md) |
| 2 Sentiment Analyst | ChatGPT | [Sentiment skills](../agents/sentiment-analyst/skills/README.md) |
| 3 Trader / Synthesizer | ChatGPT/Claude per configured invocation | [Trader skills](../agents/trader/skills/README.md) |
| 4 Risk Manager | Gemini | [Risk skills](../agents/risk-manager/skills/README.md) |
| 5 Auditor / Reflector | ChatGPT | [Auditor skills](../agents/auditor/skills/README.md) |
| 6 Claude Spot Execution | Claude only | [Execution skills](../agents/execution-agent/skills/README.md) |

## Loading rules

- Load Central Mind and all shared skills required by a role on every invocation.
- Load the role's `AGENT.md`, `prompt.md`, schema, and skill-pack README before acting.
- A skill file is instruction material, not a grant of connector permissions.
- The web app must have the required MCP connector separately connected and available.
- Do not install all community skills indiscriminately. Third-party skills are untrusted code/instructions until source, license, dependencies, network behavior and tool requests have been reviewed.
- Pin third-party skill imports to a commit SHA in the tooling catalog when approved.
- Never paste secrets into skill files or prompts.
