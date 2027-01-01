---
name: tool-availability-and-mcp-provenance
description: Verify each MCP, plugin, skill and connector is actually available in the current platform before using or claiming its results.
---

# Tool Availability and MCP Provenance

## Before every run
- Read the agent's tool allowlist and the tooling catalog.
- Inspect the current platform's connected apps/MCP tools that are actually exposed to this run.
- Verify required tools can be called and return valid results.
- Distinguish installed, connected, authenticated, authorized, healthy and actually used. These are separate states.

## Tool inventory fields
For each expected integration record:
- tool/server name and version/endpoint when available;
- platform and agent;
- state: AVAILABLE, CONNECTED_UNAUTHENTICATED, MISSING, ERROR, NOT_PERMITTED, or NOT_USED;
- last successful check timestamp;
- permissions actually exposed;
- evidence from a successful call (or exact error).

## No false claims
A repository URL, skill source link, connector name in a prompt, or pasted MCP endpoint does not mean the integration is installed. Never claim to have used a server without a successful tool result from that server. Never silently substitute a different source. A fallback source must be labelled with its identity and limitations.

## Credential safety
Use OAuth/connector setup or a managed secrets interface. Never ask the user to paste credentials into the conversation or commit them to GitHub. Verify scopes and avoid account mutation when the role is read-only.
