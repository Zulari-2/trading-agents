---
name: artifact-provenance-and-run-logging
description: Create reproducible, append-only artifact provenance and execution logs for trading-system agents.
---

# Artifact Provenance and Run Logging

Use this skill whenever an agent creates or updates a signal, proposal, review, audit, execution plan or run record.

## Required provenance

Every decision artifact must identify:
- exact input paths and their commit SHA;
- source timestamp and observation timestamp;
- agent name, platform/model when available;
- prompt and skill version;
- run ID;
- schema/version used;
- tools actually used, not merely configured;
- output path and commit SHA after successful write.

For external market/news sources, preserve source URL, source publisher/feed, event publication time, retrieval time and asset scope.

## Immutable records

Write a new artifact per run. Do not overwrite a prior signal/proposal/review or run record. Use UTC timestamps in file names. A duplicate run must not create a duplicate trading decision; use run ID and task/proposal ID to detect replay.

For per-agent logs use:
state/agent-runs/<agent-name>/<UTC timestamp>-<run-id>.json

For per-agent summary memory use:
state/agent-memory/<agent-name>.md

For cross-agent reflections use:
reports/reflections/

## Write protocol

1. Read the existing target file and blob SHA before an update.
2. Prefer creating a new immutable file.
3. If a mutable per-agent memory summary must be updated, use the latest blob SHA and handle conflicts without force-pushing.
4. After every successful write, verify the commit SHA and re-fetch the file if the downstream consumer requires proof.
5. If the connector is read-only, report DRAFT_NOT_COMMITTED. Never claim a write.
6. If schema validation fails, do not publish the artifact as valid.

## Decision summaries

Write concise, evidence-based summaries. Do not disclose hidden chain-of-thought or internal private reasoning. Preserve the facts needed to reproduce the conclusion: evidence, calculations performed by deterministic services, rule checks, source quality, uncertainty and final status.
