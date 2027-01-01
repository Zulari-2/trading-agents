---
name: prompt-improvement-governance
description: Convert audit findings into small, evidence-backed and reviewable prompt-change proposals without self-modifying production controls.
---

# Prompt Improvement Governance

## Gate
No prompt change is proposed unless:
- an audit finding has at least two concrete examples;
- the root cause plausibly relates to an agent instruction;
- relevant code/config causes have been ruled out or separately identified;
- the change is the smallest meaningful edit;
- the expected observable effect and counter-metric are stated.

## PR discipline
- One prompt file per PR.
- Increment the prompt version.
- Include evidence paths, example IDs, before/after behavior and rollback plan.
- Do not change schemas, tools, risk limits, code, workflows or live-mode flags.
- Do not merge or self-approve.
- The owner reviews and merges.

## Avoid overfitting
Do not optimize prompts against a single trade or short recent streak. Require forward observation and evaluate both the intended metric and unintended effects. A change that does not help must be documented honestly.
