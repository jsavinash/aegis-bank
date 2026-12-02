"""Deterministic in-memory fixtures standing in for the systems of record.

In production these are MCP tools over the core ledger, KYC/CIF, sanctions
screening, adverse media and case management. Here they are fixed data so the
Aegis-IR graph runs offline and deterministically (see `05_agent_contracts_and_tools.md`).
"""

from __future__ import annotations

from .state import EvidenceItem

# Per-customer evidence bundles keyed by customer_id.
SYSTEMS_OF_RECORD: dict[str, list[EvidenceItem]] = {
    "cust-1": [
        EvidenceItem(
            source="core-ledger",
            kind="transaction",
            ref="txn-1001",
            snippet="cash deposit 9400 USD at branch A, 2026-11-02",
            in_force_from="2026-11-02",
        ),
        EvidenceItem(
            source="core-ledger",
            kind="transaction",
            ref="txn-1002",
            snippet="cash deposit 9200 USD at branch B, 2026-11-02",
            in_force_from="2026-11-02",
        ),
        EvidenceItem(
            source="kyc",
            kind="kyc",
            ref="kyc-77",
            snippet="customer KYC verified 2024; occupation: courier",
            in_force_from="2024-01-10",
        ),
        EvidenceItem(
            source="sanctions",
            kind="watchlist",
            ref="wl-0",
            snippet="no sanctions or PEP matches for beneficiary",
        ),
    ],
    "cust-2": [
        EvidenceItem(
            source="core-ledger",
            kind="transaction",
            ref="txn-2001",
            snippet="wire transfer 48000 USD to high-risk jurisdiction",
            in_force_from="2026-11-20",
        ),
        EvidenceItem(
            source="kyc",
            kind="kyc",
            ref="kyc-88",
            snippet="customer KYC pending; source of funds unknown",
            in_force_from="2026-11-21",
        ),
    ],
}

# Typology / policy corpus the Typology Analyst retrieves over (hybrid).
TYPOLOGY_CORPUS: list[EvidenceItem] = [
    EvidenceItem(
        source="policy",
        kind="typology",
        ref="typ-structuring",
        snippet="structuring: multiple cash deposits just below reporting threshold",
        in_force_from="2020-01-01",
    ),
    EvidenceItem(
        source="policy",
        kind="typology",
        ref="typ-mule",
        snippet="mule network: fan-in of funds from many accounts to one beneficiary",
        in_force_from="2020-01-01",
    ),
    EvidenceItem(
        source="policy",
        kind="typology",
        ref="typ-trade",
        snippet="trade-based laundering: mismatched invoices across jurisdictions",
        in_force_from="2021-06-01",
    ),
]

# Entity graph edges for network analysis (src -> dst, superseded_on).
GRAPH_EDGES: list[tuple[str, str, str | None]] = [
    ("cust-1", "ben-9", None),
    ("ben-9", "mule-1", None),
    ("ben-9", "mule-2", None),
    ("cust-1", "old-ben", "2025-01-01"),  # superseded: must not be promoted
]


def evidence_for(customer_id: str) -> list[EvidenceItem]:
    """Return the evidence bundle for a customer (empty list if unknown)."""
    return list(SYSTEMS_OF_RECORD.get(customer_id, []))
