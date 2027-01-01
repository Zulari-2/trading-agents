# Immutable Agent Run Records

Every manual, scheduled, event-triggered or retry invocation writes a new JSON run record to:
\`state/agent-runs/<agent-name>/<UTC timestamp>-<run-id>.json\`

Never overwrite a prior run. See \`skills/central-mind/SKILL.md\` and \`skills/shared/artifact-provenance-and-run-logging/SKILL.md\` for the required fields and status values.

A run that is blocked, no-op, NO_TRADE, VETO or failed still gets a record where the agent has authorized GitHub write access. If write access is unavailable, say so and return DRAFT_NOT_COMMITTED; do not claim shared memory was updated.
