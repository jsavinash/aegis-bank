# RACI — AI & Platform Ownership

Roles: **A**ccountable · **R**esponsible · **C**onsulted · **I**nformed.

| Activity | AI Lead | Data Eng | Platform/SRE | Security | Compliance | Product |
|---|---|---|---|---|---|---|
| AI feature design | A | C | I | C | C | R |
| Model training | A | R | I | I | C | I |
| Model validation (eval gate) | A | C | I | C | R | I |
| Guardrails / threat model | C | I | C | A/R | C | I |
| Data ingestion (Kafka/Feast) | C | A/R | C | I | I | I |
| Deployment / rollback | C | I | A/R | C | I | I |
| Incident response (AI) | A | C | R | C | C | I |
| Regulatory reporting | C | C | I | C | A/R | I |
| Model retirement | A | C | R | C | C | I |

## Ownership
See `.github/CODEOWNERS` for path-level ownership.