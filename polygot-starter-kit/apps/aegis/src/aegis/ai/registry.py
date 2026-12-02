"""Machine-readable catalog of all 46 AI use cases (from the feature catalog).

Each feature carries its agent archetype (task / workflow / monitoring /
multi-agent), autonomy level (adviser / copilot / supervised / autonomous), and
value / data-readiness / regulatory-exposure signals. The `key` is the dispatch
key used by `POST /ai/{key}`.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Feature:
    """One AI use case with its governance metadata."""

    key: str
    name: str
    domain: str
    archetype: str
    autonomy: str
    value: str
    data: str
    reg: str


FEATURES: list[Feature] = [
    # 2.1 Customer service & engagement
    Feature(
        "contact_centre",
        "First-line contact centre agent",
        "service",
        "workflow",
        "copilot",
        "H",
        "H",
        "M",
    ),
    Feature(
        "account_card_servicing",
        "Account & card servicing agent",
        "service",
        "task",
        "supervised",
        "H",
        "H",
        "M",
    ),
    Feature("agent_assist", "Real-time agent assist", "service", "task", "adviser", "M", "H", "L"),
    Feature("voice_banking", "Voice banking agent", "service", "task", "copilot", "H", "M", "M"),
    Feature(
        "complaints",
        "Complaints recognition & response",
        "service",
        "workflow",
        "copilot",
        "M",
        "M",
        "H",
    ),
    Feature("digital_human", "Digital human guide", "service", "task", "adviser", "L", "M", "M"),
    Feature(
        "financial_coaching",
        "Personalised financial guidance",
        "service",
        "multi-agent",
        "adviser",
        "M",
        "M",
        "M",
    ),
    # 2.2 Fraud, financial crime & compliance
    Feature(
        "realtime_fraud",
        "Real-time fraud scoring",
        "fraud",
        "monitoring",
        "supervised",
        "H",
        "H",
        "M",
    ),
    Feature("fraud_alert_triage", "Fraud alert triage", "fraud", "task", "copilot", "H", "M", "H"),
    Feature(
        "fraud_confirmation",
        "Fraud alert confirmation with cardholder",
        "fraud",
        "task",
        "supervised",
        "H",
        "M",
        "M",
    ),
    Feature(
        "scam_interception",
        "Scam-payment interception",
        "fraud",
        "monitoring",
        "supervised",
        "H",
        "M",
        "H",
    ),
    Feature(
        "aml_monitoring",
        "AML transaction monitoring",
        "fraud",
        "monitoring",
        "supervised",
        "H",
        "M",
        "H",
    ),
    Feature(
        "aml_investigation",
        "AML investigation agent (Aegis-IR)",
        "fraud",
        "multi-agent",
        "copilot",
        "H",
        "M",
        "H",
    ),
    Feature(
        "sar_narrative",
        "SAR/STR narrative drafting copilot",
        "fraud",
        "task",
        "copilot",
        "H",
        "M",
        "H",
    ),
    Feature(
        "kyc_cdd",
        "KYC/KYB & customer due diligence",
        "compliance",
        "workflow",
        "supervised",
        "H",
        "H",
        "H",
    ),
    Feature(
        "sanctions_screening",
        "Sanctions & PEP screening",
        "compliance",
        "monitoring",
        "supervised",
        "H",
        "M",
        "H",
    ),
    Feature(
        "regulatory_reporting",
        "Regulatory reporting automation",
        "compliance",
        "workflow",
        "copilot",
        "H",
        "M",
        "H",
    ),
    Feature(
        "regulatory_change",
        "Regulatory change monitoring & control mapping",
        "compliance",
        "multi-agent",
        "copilot",
        "M",
        "M",
        "H",
    ),
    Feature(
        "disputes_chargeback",
        "Disputes & chargeback workflow",
        "compliance",
        "workflow",
        "copilot",
        "M",
        "H",
        "M",
    ),
    Feature(
        "agentic_bi",
        "Agentic BI (governed answers)",
        "compliance",
        "multi-agent",
        "adviser",
        "M",
        "H",
        "M",
    ),
    # 2.3 Lending & credit
    Feature(
        "loan_origination",
        "Loan origination agent",
        "lending",
        "multi-agent",
        "copilot",
        "H",
        "M",
        "H",
    ),
    Feature(
        "credit_underwriting",
        "Credit underwriting & memo drafting",
        "lending",
        "task",
        "copilot",
        "H",
        "M",
        "H",
    ),
    Feature(
        "income_verification",
        "Income & document verification",
        "lending",
        "task",
        "supervised",
        "H",
        "H",
        "M",
    ),
    Feature(
        "alt_data_scoring",
        "Alternative-data credit scoring",
        "lending",
        "monitoring",
        "supervised",
        "H",
        "M",
        "H",
    ),
    Feature(
        "collections",
        "Early collections & hardship support",
        "lending",
        "workflow",
        "copilot",
        "M",
        "M",
        "H",
    ),
    Feature(
        "sme_creditworthiness",
        "Creditworthiness checks (SME)",
        "lending",
        "task",
        "adviser",
        "M",
        "M",
        "H",
    ),
    # 2.4 Wealth & private banking
    Feature(
        "rm_copilot", "Relationship-manager copilot", "wealth", "task", "adviser", "H", "M", "M"
    ),
    Feature(
        "robo_rebalance",
        "Robo-advisory / auto-rebalance",
        "wealth",
        "workflow",
        "supervised",
        "M",
        "H",
        "M",
    ),
    Feature(
        "financial_planning",
        "Ultra-personalised financial planning",
        "wealth",
        "multi-agent",
        "adviser",
        "M",
        "M",
        "M",
    ),
    Feature(
        "tax_loss_harvesting",
        "Tax-loss harvesting & analytics",
        "wealth",
        "workflow",
        "supervised",
        "M",
        "H",
        "M",
    ),
    Feature(
        "market_scenario",
        "Market-scout / scenario simulation",
        "wealth",
        "multi-agent",
        "adviser",
        "M",
        "M",
        "M",
    ),
    # 2.5 Payments, treasury & operations
    Feature(
        "payment_initiation",
        "Agentic payment initiation",
        "payments",
        "workflow",
        "supervised",
        "M",
        "M",
        "H",
    ),
    Feature(
        "treasury_monitoring",
        "Treasury / liquidity monitoring",
        "payments",
        "monitoring",
        "supervised",
        "M",
        "H",
        "M",
    ),
    Feature(
        "reconciliation",
        "Reconciliation & break resolution",
        "payments",
        "workflow",
        "copilot",
        "M",
        "H",
        "M",
    ),
    Feature(
        "payment_repair", "Payment-instruction repair", "payments", "task", "copilot", "M", "H", "M"
    ),
    Feature(
        "trade_doc_exam", "Trade-document examination", "payments", "task", "copilot", "H", "M", "M"
    ),
    Feature(
        "cashflow_forecast",
        "Cash-flow forecasting & scenarios",
        "payments",
        "multi-agent",
        "adviser",
        "M",
        "M",
        "M",
    ),
    # 2.6 Technology, cyber & internal productivity
    Feature(
        "dev_augmentation", "Developer augmentation", "ops", "workflow", "supervised", "H", "H", "L"
    ),
    Feature(
        "cyber_triage",
        "Cybersecurity alert triage & containment",
        "ops",
        "monitoring",
        "supervised",
        "H",
        "M",
        "M",
    ),
    Feature(
        "knowledge_search",
        "Enterprise knowledge search (cited)",
        "ops",
        "task",
        "adviser",
        "H",
        "H",
        "M",
    ),
    Feature("internal_audit", "Internal audit copilot", "ops", "task", "adviser", "M", "M", "M"),
    Feature(
        "doc_vision_extraction",
        "Document / vision extraction",
        "ops",
        "task",
        "supervised",
        "H",
        "H",
        "M",
    ),
    # 2.7 Investment banking & markets
    Feature(
        "research_automation", "Research automation", "markets", "task", "adviser", "H", "H", "M"
    ),
    Feature(
        "pitchbook",
        "Pitchbook / presentation generation",
        "markets",
        "task",
        "adviser",
        "H",
        "M",
        "L",
    ),
    Feature(
        "trading_ops_exception",
        "Trading-operations exception handling",
        "markets",
        "monitoring",
        "copilot",
        "M",
        "M",
        "M",
    ),
    Feature(
        "enterprise_risk",
        "Enterprise risk assessment",
        "markets",
        "multi-agent",
        "adviser",
        "M",
        "M",
        "H",
    ),
]


def feature_index() -> dict[str, Feature]:
    """Return a key -> Feature lookup."""
    return {f.key: f for f in FEATURES}
