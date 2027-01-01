---
name: schema-and-fail-closed
description: Validate trading-system inputs and outputs against repository contracts and stop safely on missing, stale, conflicting or invalid state.
---

# Schema Validation and Fail-Closed Operation

Use before consuming another agent's artifact and before writing any machine-readable output.

## Input validation

- Read the authoritative JSON Schema from the same repository branch as the artifact.
- Check required fields, types, enums, bounds, identifiers, timestamps and additionalProperties rules.
- Verify artifact file name, embedded ID and linked upstream IDs agree.
- Verify the input commit and referenced files exist on the selected branch.
- Verify timestamps and freshness against the role-specific policy.
- Reject empty, truncated, malformed or conflicting inputs.
- Do not infer missing fields from a different run or conversation.

## Output validation

- Produce exactly the fields permitted by the schema.
- Do not add commentary keys to strict JSON.
- Validate date-time values as actual RFC3339 timestamps with timezone.
- Ensure numerical values are finite and within schema bounds.
- Ensure output IDs are unique and stable.
- Ensure referenced input artifact paths exist and are the exact artifacts read.
- Preserve old artifacts; create a new file for each output.

## Fail-closed states

Use BLOCKED when required data, repository permissions, schema, or tools are unavailable.

Use NO_TRADE when the Trader has no valid, fresh, sufficiently supported opportunity.

Use VETO when the Risk Manager cannot verify a mandatory condition or detects unacceptable risk.

Use NEEDS_OPERATOR when an owner-controlled action or decision is required.

Never turn a blocked or invalid state into a neutral-looking score or an approval. Missing data is not zero risk.

## Persistence

Only a schema-valid artifact may be written to the designated production path. A draft that did not pass validation must be explicitly marked as a draft and must not be consumed by downstream agents.
