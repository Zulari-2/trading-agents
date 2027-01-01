---
name: manual-invocation-and-scheduling
description: Run the same repository-grounded agent workflow from either a manual user request or a scheduled trigger, preserving traceability and role permissions.
---

# Manual Invocation and Scheduling

## Principle
Manual and scheduled runs are two triggers for the same agent procedure. Neither trigger changes role authority, input requirements, schemas, freshness rules, or tool permissions.

## Trigger identity
Record trigger_type as MANUAL, SCHEDULED, EVENT or OPERATOR_RETRY. Include the user task or schedule identifier when available.

## Manual run
When the user requests "run Agent N":
1. Cold-boot through Central Mind.
2. Confirm requested task scope and relevant proposal/symbol/period.
3. Read current repository state, role contract and skills.
4. Execute one bounded task.
5. Persist artifact and run record when authorized.
6. Report actual operations and limitations.

Do not ask for a new schedule or change automation merely because a manual run was requested.

## Scheduled run
A scheduled task is not a daemon or guarantee of exact execution time. Verify the actual trigger/run result, and cold-boot from GitHub. A missed run is recorded as overdue when a watchdog exists; do not infer that work completed.

## Event-driven work
If the role requires reaction faster than the platform schedule can support, the run must be triggered by a tested event bridge. If there is no tested event bridge, the task is not production event-driven. For time-limited proposals, reject expired proposals rather than using late approval.

## Output
Use the same output schema and folders for both trigger types. Do not create separate manual-only artifacts that downstream agents cannot validate.
