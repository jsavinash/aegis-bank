# Data Dictionary

**Source:** `db/schema.ts` (Drizzle). Regenerate after schema changes.

## Core
| Table | Key columns | Notes |
|---|---|---|
| `customers` | id (uuid pk), legal_name, risk_rating (enum), kyc_status (enum) | Customer master |
| `accounts` | id, customer_id (fk), balance (numeric 18,2), currency | FK→customers |
| `transactions` | id, account_id (fk), amount, direction (enum), category, occurred_at | FK→accounts |

## AI risk
| Table | Key columns | Notes |
|---|---|---|
| `alerts` | id, customer_id (fk), kind, risk_score, status (enum) | Monitoring alerts |
| `cases` | id, alert_id (fk), status (enum), risk_score, narrative | Case state |
| `case_events` | id, case_id (fk), from_status, to_status, actor | State-transition trail |

## Compliance / audit
| Table | Key columns | Notes |
|---|---|---|
| `audit_events` | id, actor, action, resource, metadata (jsonb) | Append-only evidence |
| `obligations` | id, text, in_force_from, superseded_on | Temporal regulatory rules |
| `controls` | id, obligation_id (fk), ok, evidence | Control mapping |

## AI ops
| Table | Key columns | Notes |
|---|---|---|
| `model_registry` | id, name, version, metrics (jsonb) | Model versions |
| `feature_values` | entity, feature, value, updated_at | Online feature store |
| `eval_runs` | id, suite, mean_score, passed | Eval history |

## Enums
`risk_level` (low/medium/high/critical) · `case_status` (open/investigating/pending_review/filed/closed/dismissed) · `alert_status` · `kyc_status` · `txn_direction`.