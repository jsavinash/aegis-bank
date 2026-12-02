# Aegis AI Features — Plain-English Guide to All 46

**Who this is for:** everyone. No coding required.

**What this is:** Aegis has **46 AI features** — small, single-purpose AI workers you can ask to do one job each. This guide explains every one of them in everyday language, with an example of what you say and what you get back.

**How you "ask" a feature:** you send a short note to a web address like `POST /ai/{feature}` with a small bit of detail, and it replies with a structured answer. The full menu is at `GET /ai/features`. (You don't need to know this to understand the guide — it's here so you know how it's wired.)

---

## The four kinds of AI worker (archetypes)

Every feature is one of four types, which just describes how much it does on its own:

| Type | Plain meaning | Example |
|---|---|---|
| **Task** | Does one bounded job when asked | Draft a report; check a document |
| **Workflow** | Runs a whole repeatable process start-to-finish | Onboard a customer; reconcile accounts |
| **Monitoring** | Watches continuously and raises its hand when something's wrong | Fraud scoring; sanctions screening |
| **Multi-agent** | A team of specialists working together under a supervisor | AML investigation; financial planning |

**And how much freedom it has (autonomy):**
- **Adviser** — suggests, a human decides.
- **Copilot** — drafts, a human approves.
- **Supervised** — acts, but within limits and with oversight.
- **Autonomous** — acts and just notifies a human. *(Aegis rarely uses this for customer-facing or high-stakes actions.)*

---

## 1. Customer service (7 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **contact_centre** | Reads a customer message and either answers or routes it | "my card was lost" → *intent: fraud, route to fraud team* |
| **account_card_servicing** | Handles routine requests | "freeze my card" → *allowed, needs approval* |
| **agent_assist** | Whispers a next step to a human agent mid-call | *low sentiment* → *next action: de-escalate* |
| **voice_banking** | Understands a spoken money request | "pay a bill, $100" → *kind: billpay, confirm required* |
| **complaints** | Sorts a complaint, prioritises it, drafts a reply | "I've been waiting forever" → *category: service, draft reply* |
| **digital_human** | Answers common questions, escalates the rest | "what are your fees?" → *answer + no escalation* |
| **financial_coaching** | Gives personalised money guidance | *wellness score 0.3* → *guidance: needs attention* |

---

## 2. Fraud & financial crime (7 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **realtime_fraud** | Scores a transaction for fraud in milliseconds | *velocity 1h = 10* → *score + level (low/medium/high/critical)* |
| **fraud_alert_triage** | Recommends what to do with a fraud alert | *high score* → *verdict: decline/step_up/approve + reason* |
| **fraud_confirmation** | Decides whether to challenge the cardholder | *risk 0.8* → *step-up via 3-D Secure, escalate* |
| **scam_interception** | Holds a suspicious payment | *new payee, $2,000* → *hold: true, reason: new_payee* |
| **aml_monitoring** | Scores a transaction for money laundering | *structuring = true* → *verdict: escalate/step_up/approve* |
| **aml_investigation** | Runs the full detective squad on an alert | *customer 1, structuring* → *typology: structuring, needs approval* |
| **sar_narrative** | Drafts the official suspicious-activity report | *typology structuring, $18,600* → *narrative + citations required* |

---

## 3. Compliance (6 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **kyc_cdd** | Checks ID + ownership docs before verifying | *has ID + UBO* → *status: verified* |
| **sanctions_screening** | Checks a name against sanctions/PEP lists | "john bad" → *match: true* |
| **regulatory_reporting** | Drafts a regulatory return | *period Q4* → *drafted, approval required* |
| **regulatory_change** | Maps a new rule to your controls, flags gaps | *a control marked not-OK* → *compliant: false, gap listed* |
| **disputes_chargeback** | Decides a chargeback from the evidence | *has evidence* → *outcome: favour_customer* |
| **agentic_bi** | Answers a business question with sources | "how are we doing?" → *cited answer* |

---

## 4. Lending & credit (6 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **loan_origination** | Moves a loan through collect → verify → recommend | *verified, score 0.8* → *decision: approve* |
| **credit_underwriting** | Drafts an approve/refer memo (human reviews) | *score 0.9* → *approve + memo* |
| **income_verification** | Checks income documents are valid | *paystub.pdf* → *verified: true* |
| **alt_data_scoring** | Scores a thin-file customer from other data | *rent/utilisation/tenure* → *score + level* |
| **collections** | Picks hardship plan or reminder | *hardship = true* → *action: hardship_plan* |
| **sme_creditworthiness** | Fast credit check for a small business | *score 0.7* → *approve in ~800 ms* |

---

## 5. Wealth & private banking (5 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **rm_copilot** | Tells a manager the next best action | *drift 0.15* → *rebalance* |
| **robo_rebalance** | Generates trades to hit a target mix | *target vs current differ* → *list of trades, auto* |
| **financial_planning** | Builds a goals + risk + tax plan | *goal: retirement* → *multi-agent plan* |
| **tax_loss_harvesting** | Finds losing holdings to sell for tax | *a holding at −$5* → *harvest: true* |
| **market_scenario** | Simulates a market shock | *shock 0.3* → *impact estimate* |

---

## 6. Payments & treasury (6 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **payment_initiation** | Releases a payment only within the mandate | *$100 of $500 limit* → *within mandate, release* |
| **treasury_monitoring** | Watches cash and escalates when low | *liquidity 0.1* → *status: low, escalate* |
| **reconciliation** | Matches records, lists the breaks | *one record without a pair* → *resolved: false* |
| **payment_repair** | Cleans a broken payment instruction | *"  pay now "** → *repaired: "PAY NOW"* |
| **trade_doc_exam** | Checks a trade document for consistency | *missing LC ref* → *discrepancy listed* |
| **cashflow_forecast** | Projects cash from expected flows | *list of flows* → *projection* |

---

## 7. Tech, cyber & internal (5 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **dev_augmentation** | Suggests code (and tests) for a task | "sort a list" → *suggestion + tests* |
| **cyber_triage** | Rates a security alert, contains if serious | *severity 0.9* → *contain: true, playbook: isolate* |
| **knowledge_search** | Finds a cited answer in the knowledge base | "policy" + a doc → *cited answer* |
| **internal_audit** | Reviews a control, notes exceptions | *control not OK* → *exception noted* |
| **doc_vision_extraction** | Reads a document/ID and pulls fields | *a statement* → *name, amount, source* |

---

## 8. Investment banking & markets (4 features)

| Feature | What it does (plain) | Example: you say → it replies |
|---|---|---|
| **research_automation** | Summarises a filing + valuation view | *a filing* → *summary, cited* |
| **pitchbook** | Generates a pitch deck outline | "Acme" → *overview/market/valuation slides* |
| **trading_ops_exception** | Resolves a matched trade or escalates | *matched = true* → *resolved* |
| **enterprise_risk** | Produces an enterprise risk rating | *score 0.8* → *high risk, approval required* |

---

## The safety rules every feature follows

1. **Guardrails (brakes):** blocks prompt-injection ("ignore your instructions"), blocks private-data leaks, and requires a human for any *write* action. If the safety check can't run, it **stops** (fails closed).
2. **Grounding (no made-up facts):** every factual claim must point to real evidence; numbers are computed by plain code, never invented by the AI.
3. **Human sign-off:** high-consequence actions (filing a report, freezing an account, approving a loan) wait for a person.

---

## Where it lives

- All 46 handlers: `polygot-starter-kit/apps/aegis/src/aegis/ai/`
- The menu (catalog): `ai/registry.py`
- The switchboard (dispatch): `ai/router.py`
- The AML detective squad in depth: `ai/../agents/` (see `AI_IMPLEMENTATION.md`)

For the non-technical overview of the whole stack, read `AI_STACK_PLAIN_ENGLISH.md`. For the whole-bank map, read `HLD.md`.

---

*End of plain-English feature guide.*