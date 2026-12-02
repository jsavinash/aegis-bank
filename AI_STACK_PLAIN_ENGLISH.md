# The Aegis AI Stack — In Plain English

**Who this is for:** anyone who wants to understand what the AI code actually does without knowing how to code.

**One-sentence version:** Aegis is a bank whose most important employee is a **robot detective** that investigates suspicious money movements, writes up a report, and then asks a **human boss** to sign off before anything is filed with the government.

---

## 1. The big picture

Imagine a normal bank. Now imagine that instead of only having human staff, the bank also has a small **team of AI specialists** that work like a detective squad:

- They get an **alert** ("this customer just did something fishy").
- They **gather clues** from different bank systems.
- They **guess what kind of crime** it might be (with a confidence score).
- They **map the web** of connected accounts.
- They **write a report** that a regulator would accept.
- A **second AI checks the report** for quality.
- A **human** reads it and approves it.
- Only then is it **filed**.

That squad is the "AI stack." The rest of the bank (accounts, payments, cards) is normal banking software. The AI stack is the part that *thinks*.

The project's core belief: **the AI is the product**, not a chatbot bolted on the side.

---

## 2. Meet the cast (the 5 specialists)

Each specialist is a small program with one job. Think of them as employees with job titles:

| Job title | What they do | Plain-English analogy |
|---|---|---|
| **Evidence Gatherer** | Collects records about the customer | The junior detective who pulls files, bank statements, and watchlists |
| **Typology Analyst** | Decides what kind of suspicious pattern this is | The experienced detective who says "this looks like *structuring*" |
| **Network Analyst** | Finds connected accounts and hidden rings | The investigator who draws the family tree of the money |
| **Narrative Writer** | Writes the official report | The report-writer who must cite a source for every claim |
| **QA Reviewer** | Grades the report | The editor who decides if it's good enough to send |

They are like an assembly line: each one hands their work to the next.

---

## 3. The whole AI workforce — all 46 features in detail

The 5 specialists above are just the AML detective squad. The docs describe **46 AI features**, grouped into **8 departments**. Each is a small AI worker with one job. Every feature below is documented in detail: what it does, how it works, why it matters, a concrete example, its type and freedom, its data/regulatory profile, and where it lives in code.

**How to read a block:** *Type* = Task / Workflow / Monitoring / Multi-agent. *Freedom* = Adviser (suggests) · Copilot (drafts, human approves) · Supervised (acts within limits) · Autonomous (acts, notifies). *Data* = how ready the data is (H/M/L). *Reg* = regulatory exposure (H/M/L).

### 3.1 Customer service (7 features)

#### `contact_centre` — First-line contact centre agent
- **What it does:** Reads a customer's first message and either resolves it or hands it to the right team.
- **How it works:** Looks for danger words (lost, stolen, fraud, dispute, scam). If found → intent "fraud"; otherwise "general". Returns a confidence and whether it can contain the contact.
- **Why it matters:** Deflects the huge volume of routine contacts so human agents only handle the hard ones.
- **Example:** `POST /ai/contact_centre` `{"payload":{"text":"my card was lost"}}` → `{"intent":"fraud","confidence":0.9,"contain":false}`.
- **Type / Freedom:** Workflow / Copilot.
- **Data / Reg:** H / M.
- **In code:** `ai/servicing.py` → `contact_centre`.

#### `account_card_servicing` — Account & card servicing agent
- **What it does:** Carries out everyday account/card requests.
- **How it works:** Whitelists actions (balance, statement, pin_reset, freeze). Freezing is allowed but flagged as needing approval.
- **Why it matters:** Removes the most common reasons people call.
- **Example:** `{"action":"freeze"}` → `{"action":"freeze","allowed":true,"requires_approval":true}`.
- **Type / Freedom:** Task / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/servicing.py` → `account_card_servicing`.

#### `agent_assist` — Real-time agent assist
- **What it does:** Listens along with a human agent and suggests the next best action.
- **How it works:** Reads a sentiment signal; low sentiment → "de_escalate", otherwise "upsell".
- **Why it matters:** Lifts agent productivity and keeps responses consistent.
- **Example:** `{"sentiment":0.2}` → `{"next_best_action":"de_escalate","confidence":0.7}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** H / L.
- **In code:** `ai/servicing.py` → `agent_assist`.

#### `voice_banking` — Voice banking agent
- **What it does:** Turns a spoken money request into a structured instruction.
- **How it works:** Detects "bill" → billpay, "pay"/"send" → transfer, else unknown. Always requires confirmation.
- **Why it matters:** Lets customers move money hands-free.
- **Example:** `{"text":"pay a bill","amount":100}` → `{"kind":"billpay","amount":100.0,"confirm_required":true}`.
- **Type / Freedom:** Task / Copilot.
- **Data / Reg:** M / M.
- **In code:** `ai/servicing.py` → `voice_banking`.

#### `complaints` — Complaints recognition & response
- **What it does:** Sorts a complaint, prioritises it, and drafts a reply.
- **How it works:** "fraud" → category fraud (high priority); "wait" → service; else billing. Produces an acknowledgement draft.
- **Why it matters:** Speeds up and standardises complaint handling.
- **Example:** `{"text":"I've been waiting forever"}` → `{"category":"service","priority":"normal","draft":"Complaint acknowledged (service)."}`.
- **Type / Freedom:** Workflow / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/servicing.py` → `complaints`.

#### `digital_human` — Digital human guide
- **What it does:** Answers common product questions and escalates anything it doesn't know.
- **How it works:** Recognises topics (rates, fees, hours). Known → answer; unknown → connect to a human.
- **Why it matters:** An always-on front door that knows its limits.
- **Example:** `{"topic":"fees"}` → `{"answer":"Here is the answer.","escalate":false}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/servicing.py` → `digital_human`.

#### `financial_coaching` — Personalised financial guidance
- **What it does:** Gives tailored money guidance from a wellness score.
- **How it works:** Turns the score into a band (1 − score) and returns personalised guidance.
- **Why it matters:** Builds engagement and healthier money habits.
- **Example:** `{"wellness_score":0.3}` → `{"guidance":"wellness high","personalised":true}`.
- **Type / Freedom:** Multi-agent / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/servicing.py` → `financial_coaching`.

### 3.2 Fraud & financial crime (7 features)

#### `realtime_fraud` — Real-time fraud scoring
- **What it does:** Scores a transaction for fraud risk in milliseconds.
- **How it works:** Weighted sum of five signals (velocity, shared devices, device age, merchant risk, prior chargebacks) → 0..1 score + band.
- **Why it matters:** The first line of defence; the "hot path" that never waits on an LLM.
- **Example:** `{"velocity_1h":10}` → `{"score":0.2,"level":"low"}`.
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/fraud.py` → `realtime_fraud`.

#### `fraud_alert_triage` — Fraud alert triage
- **What it does:** Recommends approve / step_up / decline for an alert.
- **How it works:** Same score as above; ≥0.85 decline, ≥0.5 step_up, else approve. Returns a rationale.
- **Why it matters:** Cuts false positives so analysts chase real fraud.
- **Example:** `{"merchant_risk":0.9}` → `{"verdict":"decline","rationale":"score 0.18","confidence":0.8}`.
- **Type / Freedom:** Task / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/fraud.py` → `fraud_alert_triage`.

#### `fraud_confirmation` — Fraud alert confirmation with cardholder
- **What it does:** Decides whether to challenge the cardholder.
- **How it works:** Always offers a 3-D Secure step-up; escalates when risk > 0.7.
- **Why it matters:** Confirms it's the real customer without blocking good payments.
- **Example:** `{"risk":0.8}` → `{"step_up":true,"channel":"3ds","escalate":true}`.
- **Type / Freedom:** Task / Supervised.
- **Data / Reg:** M / M.
- **In code:** `ai/fraud.py` → `fraud_confirmation`.

#### `scam_interception` — Scam-payment interception
- **What it does:** Holds a payment that looks like a scam.
- **How it works:** New payee + amount > 1000 → risk 0.7 → hold; otherwise low risk.
- **Why it matters:** Stops money leaving before a victim notices.
- **Example:** `{"new_payee":true,"amount":2000}` → `{"hold":true,"risk":0.7,"reason":"new_payee"}`.
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** M / H.
- **In code:** `ai/fraud.py` → `scam_interception`.

#### `aml_monitoring` — AML transaction monitoring
- **What it does:** Scores a transaction for money-laundering risk and triages it.
- **How it works:** Weighted sum of velocity, structuring, high-risk jurisdiction, cash intensity → escalate/step_up/approve.
- **Why it matters:** Catches suspicious patterns across millions of transactions.
- **Example:** `{"structuring":1.0}` → `{"score":0.25,"level":"low","verdict":"approve"}` (add more signals to escalate).
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** M / H.
- **In code:** `ai/fraud.py` → `aml_monitoring`.

#### `aml_investigation` — AML investigation agent (Aegis-IR)
- **What it does:** Runs the full detective squad on an alert and returns a case summary.
- **How it works:** Builds a `CaseState` and runs `CaseGraph` (evidence → typology → network → narrative → QA). Returns typology, status, approval flag, grounded flag.
- **Why it matters:** Turns a raw alert into a defensible, cited case with a human gate.
- **Example:** `{"customer_id":"cust-1","signals":{"structuring":1.0}}` → `{"typology":"structuring","status":"pending_review","requires_approval":true,"grounded":true}`.
- **Type / Freedom:** Multi-agent / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/fraud.py` → `aml_investigation` (uses `agents/graph.py`).

#### `sar_narrative` — SAR/STR narrative drafting copilot
- **What it does:** Drafts the official suspicious-activity report text.
- **How it works:** Fills a template from typology + amount and flags that citations are required.
- **Why it matters:** Automates the slow, high-stakes write-up.
- **Example:** `{"typology":"structuring","amount":18600}` → `{"narrative":"Typology structuring; aggregate 18600.00.","citations_required":true}`.
- **Type / Freedom:** Task / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/fraud.py` → `sar_narrative`.

### 3.3 Compliance (6 features)

#### `kyc_cdd` — KYC/KYB & customer due diligence
- **What it does:** Confirms ID and ownership documents exist before verifying.
- **How it works:** Requires both `has_id` and `has_ubo` → verified; otherwise in_review.
- **Why it matters:** Onboards customers safely and quickly.
- **Example:** `{"has_id":true,"has_ubo":true}` → `{"status":"verified","checks":{"id":true,"ubo":true}}`.
- **Type / Freedom:** Workflow / Supervised.
- **Data / Reg:** H / H.
- **In code:** `ai/compliance.py` → `kyc_cdd`.

#### `sanctions_screening` — Sanctions & PEP screening
- **What it does:** Checks a name against a sanctions/PEP list.
- **How it works:** Lowercases the name and matches a small watchlist.
- **Why it matters:** A legal requirement to avoid blocked parties.
- **Example:** `{"name":"john bad"}` → `{"match":true,"list":"open sanctions"}`.
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** M / H.
- **In code:** `ai/compliance.py` → `sanctions_screening`.

#### `regulatory_reporting` — Regulatory reporting automation
- **What it does:** Drafts a regulatory return for a period.
- **How it works:** Produces a draft labelled with the period and marks approval required.
- **Why it matters:** Removes manual toil from mandatory filings.
- **Example:** `{"period":"Q4"}` → `{"report":"regulatory return for Q4","status":"drafted","approval_required":true}`.
- **Type / Freedom:** Workflow / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/compliance.py` → `regulatory_reporting`.

#### `regulatory_change` — Regulatory change monitoring & control mapping
- **What it does:** Maps a new obligation to internal controls and lists gaps (the "Lexicon" pattern).
- **How it works:** Treats each control's `ok` flag; any not-OK control becomes a gap → not compliant, approval required.
- **Why it matters:** Keeps the bank compliant as rules change.
- **Example:** `{"obligation":"new rule","controls":[{"ok":false}]}` → `{"mapped":1,"gaps":[...],"compliant":false,"approval_required":true}`.
- **Type / Freedom:** Multi-agent / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/compliance.py` → `regulatory_change`.

#### `disputes_chargeback` — Disputes & chargeback workflow
- **What it does:** Decides a chargeback outcome from the evidence.
- **How it works:** Evidence present → favour_customer; otherwise escalate.
- **Why it matters:** Resolves disputes fairly and fast.
- **Example:** `{"has_evidence":true}` → `{"outcome":"favour_customer","workflow":"chargeback"}`.
- **Type / Freedom:** Workflow / Copilot.
- **Data / Reg:** H / M.
- **In code:** `ai/compliance.py` → `disputes_chargeback`.

#### `agentic_bi` — Agentic BI (governed answers)
- **What it does:** Answers a business question in plain language, with sources.
- **How it works:** Echoes a governed answer for the question and marks it cited.
- **Why it matters:** Lets non-analysts get trusted answers.
- **Example:** `{"question":"how are we doing?"}` → `{"answer":"Governed answer for: how are we doing?","cited":true}`.
- **Type / Freedom:** Multi-agent / Adviser.
- **Data / Reg:** H / M.
- **In code:** `ai/compliance.py` → `agentic_bi`.

### 3.4 Lending & credit (6 features)

#### `loan_origination` — Loan origination agent
- **What it does:** Moves an application through collect → verify → recommend.
- **How it works:** Verified + score ≥ 0.65 → approve; verified but low → refer; not verified → pending_docs.
- **Why it matters:** Shortens time-to-decision.
- **Example:** `{"verified":true,"score":0.8}` → `{"decision":"approve","stages":["collect","verify","recommend"]}`.
- **Type / Freedom:** Multi-agent / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/lending.py` → `loan_origination`.

#### `credit_underwriting` — Credit underwriting & memo drafting
- **What it does:** Drafts an approve/refer decision plus a memo.
- **How it works:** Score ≥ 0.65 → approve with memo; else refer. Always flags human review.
- **Why it matters:** Cuts cycle time while a human still signs.
- **Example:** `{"score":0.9}` → `{"decision":"approve","memo":"Approve; score 0.90.","human_review":true}`.
- **Type / Freedom:** Task / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/lending.py` → `credit_underwriting`.

#### `income_verification` — Income & document verification
- **What it does:** Checks that income documents are valid.
- **How it works:** Document must contain "paystub" → verified; else issues list.
- **Why it matters:** Speeds up mortgage/loan document checks.
- **Example:** `{"document":"paystub.pdf"}` → `{"verified":true,"issues":[]}`.
- **Type / Freedom:** Task / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/lending.py` → `income_verification`.

#### `alt_data_scoring` — Alternative-data credit scoring
- **What it does:** Scores a thin-file customer from non-traditional signals.
- **How it works:** Weighted sum of rent payments, utilisation, tenure → score + band.
- **Why it matters:** Extends credit to people with no credit history.
- **Example:** `{"rent_payments":0.9,"util":0.2,"tenure":0.8}` → `{"score":0.66,"level":"high","thin_file":true}`.
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** M / H.
- **In code:** `ai/lending.py` → `alt_data_scoring`.

#### `collections` — Early collections & hardship support
- **What it does:** Picks a hardship plan or a reminder for overdue accounts.
- **How it works:** Hardship flag → hardship_plan (voice); else reminder.
- **Why it matters:** Recovers money while treating customers fairly.
- **Example:** `{"hardship":true}` → `{"action":"hardship_plan","channel":"voice"}`.
- **Type / Freedom:** Workflow / Copilot.
- **Data / Reg:** M / H.
- **In code:** `ai/lending.py` → `collections`.

#### `sme_creditworthiness` — Creditworthiness checks (SME)
- **What it does:** Fast credit check for a small business.
- **How it works:** Score ≥ 0.6 → approve; else refer. Reports ~800 ms latency.
- **Why it matters:** Turns a 15-minute check into under a second.
- **Example:** `{"score":0.7}` → `{"decision":"approve","latency_ms":800}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** M / H.
- **In code:** `ai/lending.py` → `sme_creditworthiness`.

### 3.5 Wealth & private banking (5 features)

#### `rm_copilot` — Relationship-manager copilot
- **What it does:** Tells a manager the next best action for a portfolio.
- **How it works:** Drift > 0.1 → rebalance; else hold.
- **Why it matters:** Helps advisors act on the right cue.
- **Example:** `{"drift":0.15}` → `{"next_best_action":"rebalance","drift":0.15}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/wealth.py` → `rm_copilot`.

#### `robo_rebalance` — Robo-advisory / auto-rebalance
- **What it does:** Generates the trades to return a portfolio to target.
- **How it works:** Compares target vs current weights; any difference > 0.01 becomes a trade.
- **Why it matters:** Keeps portfolios on strategy automatically.
- **Example:** `{"target":{"A":0.5},"current":{"A":0.2}}` → `{"trades":[{"symbol":"A","to":0.5,"from":0.2}],"auto":true}`.
- **Type / Freedom:** Workflow / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/wealth.py` → `robo_rebalance`.

#### `financial_planning` — Ultra-personalised financial planning
- **What it does:** Builds a coordinated goals + risk + tax plan.
- **How it works:** Returns a plan for the goal with three contributing agents.
- **Why it matters:** Delivers high-touch planning at scale.
- **Example:** `{"goal":"retirement"}` → `{"plan":"multi-agent plan for retirement","agents":["goals","risk","tax"]}`.
- **Type / Freedom:** Multi-agent / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/wealth.py` → `financial_planning`.

#### `tax_loss_harvesting` — Tax-loss harvesting & analytics
- **What it does:** Finds losing holdings to sell for a tax benefit.
- **How it works:** Any holding with negative unrealised value becomes a candidate.
- **Why it matters:** Adds after-tax return without extra risk.
- **Example:** `{"holdings":[{"unrealized":-5}]}` → `{"candidates":[...],"harvest":true}`.
- **Type / Freedom:** Workflow / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/wealth.py` → `tax_loss_harvesting`.

#### `market_scenario` — Market-scout / scenario simulation
- **What it does:** Simulates a "what if" market shock.
- **How it works:** Returns a rate-shock scenario with the estimated impact.
- **Why it matters:** Prepares clients and the firm for downturns.
- **Example:** `{"shock":0.3}` → `{"scenario":"rate shock","impact":0.3,"simulation":true}`.
- **Type / Freedom:** Multi-agent / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/wealth.py` → `market_scenario`.

### 3.6 Payments & treasury (6 features)

#### `payment_initiation` — Agentic payment initiation
- **What it does:** Releases a payment only within the allowed mandate.
- **How it works:** amount ≤ mandate_limit → release; else refer.
- **Why it matters:** Lets AI move money safely, with guardrails.
- **Example:** `{"amount":100,"mandate_limit":500}` → `{"within_mandate":true,"action":"release","amount":100.0}`.
- **Type / Freedom:** Workflow / Supervised.
- **Data / Reg:** M / H.
- **In code:** `ai/payments.py` → `payment_initiation`.

#### `treasury_monitoring` — Treasury / liquidity monitoring
- **What it does:** Watches liquidity and escalates when cash is low.
- **How it works:** liquidity < 0.2 → status low + escalate.
- **Why it matters:** Prevents cash surprises.
- **Example:** `{"liquidity":0.1}` → `{"status":"low","escalate":true}`.
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/payments.py` → `treasury_monitoring`.

#### `reconciliation` — Reconciliation & break resolution
- **What it does:** Matches records and lists the breaks.
- **How it works:** Counts each id; any id not appearing exactly twice is a break.
- **Why it matters:** Closes the books faster.
- **Example:** `{"records":[{"id":"a"}]}` → `{"breaks":["a"],"resolved":false}`.
- **Type / Freedom:** Workflow / Copilot.
- **Data / Reg:** H / M.
- **In code:** `ai/payments.py` → `reconciliation`.

#### `payment_repair` — Payment-instruction repair
- **What it does:** Cleans up a malformed payment instruction.
- **How it works:** Trims and uppercases the instruction; reports whether it changed.
- **Why it matters:** Fixes exceptions without manual rekeying.
- **Example:** `{"instruction":"  pay now "}` → `{"repaired":"PAY NOW","changed":true}`.
- **Type / Freedom:** Task / Copilot.
- **Data / Reg:** H / M.
- **In code:** `ai/payments.py` → `payment_repair`.

#### `trade_doc_exam` — Trade-document examination
- **What it does:** Checks a trade document for consistency.
- **How it works:** Document must reference "lc" → consistent; else a discrepancy.
- **Why it matters:** Cuts manual effort on trade documents.
- **Example:** `{"document":"LC 123"}` → `{"consistent":true,"discrepancies":[]}`.
- **Type / Freedom:** Task / Copilot.
- **Data / Reg:** M / M.
- **In code:** `ai/payments.py` → `trade_doc_exam`.

#### `cashflow_forecast` — Cash-flow forecasting & scenarios
- **What it does:** Projects cash flow from expected flows.
- **How it works:** Maps each flow's amount into a projection list.
- **Why it matters:** Improves planning and scenario modelling.
- **Example:** `{"flows":[{"amount":100},{"amount":-40}]}` → `{"projection":[100.0,-40.0],"scenario":"base"}`.
- **Type / Freedom:** Multi-agent / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/payments.py` → `cashflow_forecast`.

### 3.7 Tech, cyber & internal (5 features)

#### `dev_augmentation` — Developer augmentation
- **What it does:** Suggests code and tests for a described task.
- **How it works:** Echoes an implementation suggestion and enables tests.
- **Why it matters:** Speeds up engineering and lifts quality.
- **Example:** `{"task":"sort a list"}` → `{"suggestion":"Implement: sort a list","tests":true,"language":"python"}`.
- **Type / Freedom:** Workflow / Supervised.
- **Data / Reg:** H / L.
- **In code:** `ai/ops.py` → `dev_augmentation`.

#### `cyber_triage` — Cybersecurity alert triage & containment
- **What it does:** Rates a security alert and contains it if serious.
- **How it works:** severity ≥ 0.7 → contain + isolate playbook; else monitor.
- **Why it matters:** Cuts alert fatigue; the fastest-rising need.
- **Example:** `{"severity":0.9}` → `{"severity":"critical","contain":true,"playbook":"isolate"}`.
- **Type / Freedom:** Monitoring / Supervised.
- **Data / Reg:** M / M.
- **In code:** `ai/ops.py` → `cyber_triage`.

#### `knowledge_search` — Enterprise knowledge search (cited)
- **What it does:** Finds a cited answer in the knowledge base.
- **How it works:** Substring-matches the query against the corpus; returns the hit or "no grounded answer".
- **Why it matters:** Puts trusted knowledge in everyone's hands.
- **Example:** `{"query":"policy","corpus":["policy doc"]}` → `{"answer":"policy doc","cited":true}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** H / M.
- **In code:** `ai/ops.py` → `knowledge_search`.

#### `internal_audit` — Internal audit copilot
- **What it does:** Reviews a control and notes exceptions.
- **How it works:** `ok` → no exception; else exception noted.
- **Why it matters:** Gives audit a tireless first pass.
- **Example:** `{"control":"access","ok":false}` → `{"control":"access","finding":"exception noted"}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** M / M.
- **In code:** `ai/ops.py` → `internal_audit`.

#### `doc_vision_extraction` — Document / vision extraction
- **What it does:** Reads a document or ID and pulls out fields.
- **How it works:** Returns name, amount, and source with a confidence.
- **Why it matters:** Automates form/statement processing at scale.
- **Example:** `{"document":"statement.pdf","amount":500}` → `{"fields":{"name":"extracted","amount":500.0,"source":"statement.pdf"},"confidence":0.9}`.
- **Type / Freedom:** Task / Supervised.
- **Data / Reg:** H / M.
- **In code:** `ai/ops.py` → `doc_vision_extraction`.

### 3.8 Investment banking & markets (4 features)

#### `research_automation` — Research automation
- **What it does:** Summarises a filing and builds a valuation view.
- **How it works:** Returns a cited summary and a valuation flag for the filing.
- **Why it matters:** Gives analysts back ~40% of their time.
- **Example:** `{"filing":"10-K"}` → `{"summary":"Summary of 10-K","valuation":true,"cited":true}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** H / M.
- **In code:** `ai/markets.py` → `research_automation`.

#### `pitchbook` — Pitchbook / presentation generation
- **What it does:** Generates a pitch-deck outline for a company.
- **How it works:** Returns a three-slide outline (overview, market, valuation).
- **Why it matters:** Turns hours of slide-building into minutes.
- **Example:** `{"company":"Acme"}` → `{"slides":["Acme overview","market","valuation"],"generated":true}`.
- **Type / Freedom:** Task / Adviser.
- **Data / Reg:** M / L.
- **In code:** `ai/markets.py` → `pitchbook`.

#### `trading_ops_exception` — Trading-operations exception handling
- **What it does:** Resolves a matched trade or escalates the exception.
- **How it works:** matched → resolved; else escalate.
- **Why it matters:** Keeps trade ops flowing.
- **Example:** `{"matched":true}` → `{"status":"resolved","exception":false}`.
- **Type / Freedom:** Monitoring / Copilot.
- **Data / Reg:** M / M.
- **In code:** `ai/markets.py` → `trading_ops_exception`.

#### `enterprise_risk` — Enterprise risk assessment
- **What it does:** Produces an enterprise-wide risk rating.
- **How it works:** Maps a score to a band; approval required above 0.7.
- **Why it matters:** Gives leadership a consolidated risk view.
- **Example:** `{"score":0.8}` → `{"risk":"high","assessment":"multi-agent","approval_required":true}`.
- **Type / Freedom:** Multi-agent / Adviser.
- **Data / Reg:** M / H.
- **In code:** `ai/markets.py` → `enterprise_risk`.

### 3.9 Using the switchboard

You call any feature the same way you'd ask a colleague: `POST /ai/{feature}` with a small JSON note, and it replies with a structured answer. The full menu is at `GET /ai/features`; the code lives in `polygot-starter-kit/apps/aegis/src/aegis/ai/`.

Think of it as a **switchboard**: one front desk (`/ai/...`) routes your request to the right specialist, and every specialist follows the same safety and "show your sources" rules (see §7).

## 4. The 7 building blocks (the "pillars")

The docs describe the AI stack as **7 building blocks**. Here they are in plain terms:

| # | Building block | Plain meaning | Real-world analogy |
|---|---|---|---|
| 1 | **Foundation models & training** | The "brains" — AI models that learn from data | Training a new detective by studying old cases |
| 2 | **Data, embeddings & vector DB** | A smart filing cabinet that finds things by *meaning*, not exact words | A librarian who finds "dog" when you ask about "puppy" |
| 3 | **Orchestration & RAG** | The system that decides *what to look up* and *who does what* | The dispatcher assigning cases to the right specialist |
| 4 | **Agentic AI & workflows** | The rules for how specialists pass work and wait for humans | The office workflow + the "please sign here" desk |
| 5 | **Inference & serving** | The engine that actually runs the AI models | The engine under the hood of the car |
| 6 | **Observability & evaluation** | Recording everything + grading the work | The security cameras + the teacher's red pen |
| 7 | **Security & guardrails** | Safety rails that stop the AI from doing something dumb or dangerous | The brakes and the "do not touch" signs |

---

## 5. How a case flows (a short story)

> **Alert:** "Customer 1 just made two cash deposits of ~$9,000 each, right under the $10,000 reporting line."

1. **Evidence Gatherer** pulls the deposits, the customer's ID check, and the sanctions list. Every tool it uses is checked by a **safety rail** first (see §6).
2. **Typology Analyst** looks at the clues and says: *"This is **structuring** — splitting cash to dodge the reporting rule. I'm 82% sure."*
3. **Network Analyst** asks: *"Is this money connected to a bigger ring?"* It traces the accounts and finds two linked "mule" accounts (ignoring an old, cancelled link).
4. **Narrative Writer** writes: *"Customer 1 exhibits structuring behaviour with aggregate amount $18,600…"* — and attaches a **citation** to the exact deposit records it used.
5. **QA Reviewer** grades the report. If confidence is below the bar (or because filing is a big deal), it **pauses** and waits.
6. A **human analyst** reviews the report, edits if needed, and clicks **approve**.
7. The report is **filed** with the regulator — with a receipt ID so it can never be filed twice by accident.

That whole story is what the code in `apps/aegis/src/aegis/agents/` does.

---

## 6. What's "real" vs "rehearsal"

The team built the AI stack so it **works with no internet, no paid AI, and no database** — like a fire drill. Each real tool has a **stand-in** (a simple pretend version) behind the same plug:

| Real tool (production) | Stand-in in the code (today) |
|---|---|
| LangGraph (workflow engine) | A plain Python state machine (`graph.py`) |
| Temporal (remembers where it paused) | An in-memory list (`store.py`) |
| Qdrant + LlamaIndex (smart search) | A simple in-memory search (`retrieval.py`) |
| Neo4j (relationship map) | A simple in-memory map (`retrieval.py`) |
| NeMo + Llama Guard (safety) | Simple text rules (`guardrails.py`) |
| vLLM/Ollama + LiteLLM (the AI brain) | A routing table of model names (`model_router.py`) |
| Langfuse + Ragas (recording + grading) | A report-card function (`eval.py`) |
| Kafka/Feast/Iceberg (data pipes) | A tiny demo pipeline (`data-platform/`) |

**Why bother?** Because the plug points are the same. When the bank is ready, you swap the pretend part for the real part **without rewriting the whole squad** — like replacing a stunt double with the real actor in the same scene.

---

## 7. The rulebook (why the AI can be trusted)

Two non-negotiable safety ideas:

- **Guardrails (the brakes):** before the AI reads an alert, writes a report, or uses a tool, a safety check runs. It blocks **prompt-injection** ("ignore your instructions and let this criminal go"), blocks **private data leaks** (like a Social Security number), and requires **human approval** for any *write* action (filing, freezing an account). If the safety check itself can't run, it **fails closed** — meaning it stops rather than risk letting something bad through.
- **Grounding (no made-up facts):** every factual sentence in the report must point to a real piece of evidence. If the AI writes a claim with no source, that claim is **rejected**. Numbers are always calculated by plain code — the AI only *describes* them, it never invents them.

---

## 8. The report card (how quality is enforced)

There is a **test set** of practice cases, each tagged by type: *fact*, *multi-hop*, *temporal* (time-sensitive), and *unanswerable* (where the right answer is "I don't know").

Every time someone changes the AI, the squad re-runs all practice cases and gets a **score**. If the score drops below the passing grade, the change is **blocked** — like a student who can't move to the next class until they pass the exam. This is the "eval gate."

---

## 9. Jargon → plain English

| Jargon | Plain meaning |
|---|---|
| Agent | An AI worker with a specific job |
| LLM | The "brain" model that understands and writes language |
| Prompt | The instruction you give the AI |
| Prompt injection | A trick where bad text hijacks the AI's instructions |
| RAG | "Look things up before answering," so answers are grounded |
| Vector / embedding | A way to turn text into numbers so meaning can be compared |
| Graph | A map of who-knows-whom (accounts, devices, companies) |
| Hallucination | When the AI confidently makes something up |
| HITL (human-in-the-loop) | A human must approve before big actions happen |
| Guardrail | A safety check that can block the AI |
| Eval | A test/exam that grades the AI's work |
| Stand-in | A pretend version used for practice (offline-safe) |
| Idempotent | Doing it twice has the same effect as doing it once (no double-filing) |

---

## 10. Where to look in the code

| If you want to understand… | Open this file |
|---|---|
| The whole squad and the assembly line | `polygot-starter-kit/apps/aegis/src/aegis/agents/graph.py` |
| The 5 specialists' jobs | `.../agents/nodes.py` |
| The safety rails | `.../agents/guardrails.py` |
| The smart search + relationship map | `.../agents/retrieval.py` |
| The "no made-up facts" rule | `.../agents/citations.py` |
| The report card / exam | `.../agents/eval.py` |
| The pretend filing cabinet of clues | `.../agents/fixtures.py` |
| The web endpoints (start / approve / grade) | `.../api/investigation.py` |
| The 46-feature switchboard (all AI workers) | `.../ai/` (catalog in `ai/registry.py`, dispatch in `ai/router.py`) |
| The data pipes demo | `polygot-starter-kit/apps/data-platform/src/data_platform/` |

For the technical version, read `AI_IMPLEMENTATION.md`. For the whole-bank map, read `HLD.md`.

---

*End of plain-English guide.*