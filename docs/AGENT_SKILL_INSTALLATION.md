# Agent Skill Installation and Connection Guide

## Core concept

Each web-app agent has three distinct layers:
1. **Role contract and prompt** in \`agents/<agent>/AGENT.md\` and \`prompt.md\`.
2. **Repository-owned skills** in \`agents/<agent>/skills/\` plus mandatory shared skills in \`skills/\`.
3. **Platform MCP connections** configured separately in Gemini, ChatGPT or Claude.

A skill is not a connector. A URL to an MCP server is not proof that the server is connected. A skill may tell the model how to call an available tool, but the MCP connector and OAuth/credentials must be installed and authorized separately in the platform.

## Required stack for every agent

Load these shared skills on every run:
- \`skills/central-mind/SKILL.md\`
- \`skills/shared/tool-availability-and-mcp-provenance/SKILL.md\`
- \`skills/shared/artifact-provenance-and-run-logging/SKILL.md\`
- \`skills/shared/schema-and-fail-closed/SKILL.md\`
- \`skills/shared/manual-invocation-and-scheduling/SKILL.md\`
- \`skills/shared/skill-security-and-versioning/SKILL.md\`

Then load the role-specific skill pack:
- Agent 1: \`agents/technical-analyst/skills/README.md\`
- Agent 2: \`agents/sentiment-analyst/skills/README.md\`
- Agent 3: \`agents/trader/skills/README.md\`
- Agent 4: \`agents/risk-manager/skills/README.md\`
- Agent 5: \`agents/auditor/skills/README.md\`
- Agent 6: \`agents/execution-agent/skills/README.md\`

## Platform installation procedure

### Gemini (Agents 1 and 4)
- Connect the approved remote MCP servers using the Gemini account's supported Connected Apps/MCP feature, if available for the account and region.
- Import the GitHub repository or connect GitHub with the correct branch and write scopes.
- Provide the role prompt and skill-pack README in the relevant Gem/agent/task instructions, or upload skills using a platform-supported feature if offered.
- Verify the actual MCP tool list with one harmless read-only call per server.
- Verify GitHub can read the required files and write only the role's permitted output.
- If Gemini has only a read-only repository import, the agent is not able to commit Central Mind logs; do not call it fully integrated.

### ChatGPT (Agents 2, 3, 5 and manual control room)
- Connect GitHub through the installed GitHub app where available.
- Custom remote MCP availability depends on the ChatGPT plan/workspace and app configuration; do not assume custom MCP endpoints can be added to Free.
- Use repository-owned skills as instructions/reference in the task context; do not claim a raw \`SKILL.md\` URL has been imported as an executable Skill.
- Verify actual tool availability and GitHub write scope before claiming a successful artifact commit.

### Claude (Agents 3 if selected and Agent 6)
- Connect the GitHub MCP server with least-privilege repository scopes.
- Import repository skill directories through Claude's supported custom-skill upload/interface.
- Connect the restricted execution gateway only to Agent 6, after it has been deployed and security-reviewed.
- Do not connect a general-purpose Binance account/trading server to other agents.

## Verification checklist

For each platform/agent, record:
- authenticated GitHub identity and repository/branch access;
- read access to role contract, schemas, system status, memory summary and recent run records;
- write access only to permitted output folders (or explicit read-only status);
- each intended MCP server can be called successfully;
- server version, endpoint and permissions;
- skill paths and version/commit SHA;
- a test run can write an immutable run record and update the agent summary;
- failed/missing integration produces BLOCKED instead of a fabricated output.

Do not enter credentials into a prompt or repository file. Use each provider's secure OAuth/credential UI. Binance secrets belong only in the restricted gateway's managed secret store.
