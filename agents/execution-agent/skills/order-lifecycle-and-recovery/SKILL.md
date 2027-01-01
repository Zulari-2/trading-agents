---
name: order-lifecycle-and-recovery
description: Maintain safe, idempotent Binance Spot order lifecycle state, including ambiguous submissions, partial fills, cancel/replace and recovery.
---

# Order Lifecycle and Recovery

## Preconditions
This skill is usable only by Claude Execution Agent when the restricted Execution MCP gateway is deployed, authenticated, tested and explicitly enabled. ChatGPT/manual control-room use is preflight-only. A skill never grants an exchange permission.

## State machine
Track:
PLANNED -> RISK_GATE_PASSED -> SUBMITTED -> ACKNOWLEDGED -> PARTIALLY_FILLED/FILLED -> RECONCILED -> OPEN_POSITION -> EXIT_REQUESTED -> CLOSED.

Failure and terminal states include REJECTED, EXPIRED, CANCEL_PENDING, CANCELLED, FAILED and RECONCILIATION_HOLD.

## Idempotency and uncertainty
- Generate one stable client order ID/idempotency key per intent.
- Persist intent before submission in the gateway's durable store.
- On timeout or lost response, query the same client order ID before retrying.
- Never submit a duplicate order under a new ID to resolve an ambiguous response.
- A cancel request is not a cancellation until exchange state confirms it.
- A partial fill updates position quantity incrementally.

## Accounting
Record each fill once using exchange trade/fill IDs. Track fee asset, fee quantity, quote/base quantity, execution price and timestamp. Reconcile cumulative fill quantity and fees to exchange history. Do not close more base asset than the reconciled available quantity.

## Recovery
After restart, recover from gateway transaction store and exchange truth, then sync GitHub artifacts. If internal and exchange state disagree, enter RECONCILIATION_HOLD and block new entries.

## Restrictions
No withdrawals, transfers, margin, futures, leverage or arbitrary signed requests. Do not invent a liquidation policy or override the kill switch.
