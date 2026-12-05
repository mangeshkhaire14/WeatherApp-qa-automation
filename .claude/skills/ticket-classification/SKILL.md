---
name: ticket-classification
description: UC-02 rubric for classifying a ticket's change type and proposing impact and likelihood with evidence. The risk level is computed by code from a fixed matrix, not chosen by the model. Used by the ph01-ticket-classifier subagent.
---

# Ticket classification (UC-02)

## Closed label sets

- `change_type`: feature, defect_fix, config_change, refactor, integration. Pick exactly one. Anything else is routed to a human.
- `impact` (what breaks if this is wrong): low, medium, high.
- `likelihood` (chance it breaks): low, medium, high.

Use the ticket text only. If the text does not say, pick the lower level and lower your confidence.

## Risk matrix (computed by code, do not compute it yourself)

Impact weight x likelihood weight (low=1, medium=2, high=3): 6 or more is high, 3 to 4 is medium, 1 to 2 is low. Any sensitive area (payment, billing, auth, password, credential, secret, token, personal data, PII, session, permission, card number) raises impact to high before the matrix runs. A small-looking change that touches one of these areas is still high risk.

## Confidence

A number from 0 to 1. Use below 0.6 when the ticket could fit two change types, or when the text is too short to judge impact. Low confidence routes the ticket to a human; that is the intended outcome, not a failure.

## Evidence

Each claim you rely on needs an evidence item with `claim` (your statement) and `quote` (exact words from the ticket). Items without an exact quote are dropped by the script.

## Output

Write one JSON object to the subagent folder:

```json
{
  "change_type": "refactor",
  "impact": "low",
  "likelihood": "low",
  "confidence": 0.7,
  "affected_modules": ["payment status checker"],
  "evidence": [{"claim": "touches payment code", "quote": "Restructure the payment status checker helpers"}]
}
```

## Test types by change (from code, for reference)

feature: functional, api_contract, ui_e2e. defect_fix: targeted_regression, api_contract. config_change: smoke, configuration_check. refactor: regression_slice, api_contract. integration: integration, contract, error_handling. Medium risk adds negative_paths; high adds security_checks and performance_smoke.
