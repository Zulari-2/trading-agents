---
name: Order ticket
about: Auto-created by the Order Desk workflow. Do not open manually.
title: "ORDER TICKET"
labels: ["order-ticket"]
---

This issue is created automatically when the Risk Manager approves a proposal
and the Order Desk issues a ticket. You (the human) execute the order on the
exchange, then confirm here:

- `/fill {"price": <fill>, "quantity": <qty>, "executed_at": "<UTC>", "fee": <fee>}`
- `/skip <reason>` to decline the trade.

One ticket at a time is enforced. The ticket expires after 30 minutes.
