# Central Mind — Agent Memory

Each agent's compact persistent memory summary lives here:
- technical-analyst.md
- sentiment-analyst.md
- trader.md
- risk-manager.md
- auditor.md
- execution-agent.md

The authoritative detailed history is the immutable run record tree under state/agent-runs/<agent-name>/. Memory summaries are navigational indexes, not replacements for source artifacts. Every invocation must load Central Mind and its role's summary/history, then update the summary after the run.

Do not store API keys, secrets, passwords, private user data or hidden chain-of-thought in these files.
