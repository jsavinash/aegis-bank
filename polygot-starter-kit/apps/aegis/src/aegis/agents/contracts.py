"""Agent and tool contracts (MCP-style) for the Aegis-IR graph.

Encodes the contract tables in
`03_high_level_design_hld/05_agent_contracts_and_tools.md`. Each agent is a typed
unit with a version, timeout, retry policy and token budget; each tool declares the
roles allowed to call it and whether it is a write (approval-required) tool.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentContract:
    """A specialist agent's typed I/O contract and execution budget."""

    name: str
    role: str
    input_schema: str
    output_schema: str
    timeout_s: float
    max_retries: int
    token_budget: int


AGENTS: dict[str, AgentContract] = {
    "evidence": AgentContract(
        "Evidence Gatherer", "collect evidence", "Alert", "Evidence bundle", 30.0, 3, 4000
    ),
    "typology": AgentContract(
        "Typology Analyst",
        "identify ML typologies",
        "Evidence",
        "Hypotheses + confidence",
        60.0,
        2,
        6000,
    ),
    "network": AgentContract(
        "Network Analyst", "map entity graph", "Entities", "Neighbourhood", 30.0, 2, 4000
    ),
    "narrative": AgentContract(
        "Narrative Writer",
        "draft SAR",
        "Evidence + hypotheses",
        "Grounded narrative + citations",
        90.0,
        2,
        8000,
    ),
    "qa": AgentContract(
        "QA Reviewer", "score defensibility", "Narrative", "Approved / needs-review", 30.0, 1, 3000
    ),
}


@dataclass(frozen=True)
class ToolContract:
    """An MCP-style tool contract: allowed roles and write/approval semantics."""

    name: str
    roles: frozenset[str]
    write: bool


TOOLS: dict[str, ToolContract] = {
    "get_transactions": ToolContract("get_transactions", frozenset({"evidence", "risk"}), False),
    "get_kyc": ToolContract("get_kyc", frozenset({"evidence"}), False),
    "screen_watchlist": ToolContract("screen_watchlist", frozenset({"evidence"}), False),
    "query_graph_neighbourhood": ToolContract(
        "query_graph_neighbourhood", frozenset({"network"}), False
    ),
    "get_customer_360": ToolContract("get_customer_360", frozenset({"risk"}), False),
    "search_obligations": ToolContract("search_obligations", frozenset({"compliance"}), False),
    "create_case": ToolContract("create_case", frozenset({"evidence", "network"}), True),
    "add_case_note": ToolContract("add_case_note", frozenset({"narrative", "qa"}), False),
    "file_sar": ToolContract("file_sar", frozenset({"narrative"}), True),
    "freeze_account": ToolContract("freeze_account", frozenset({"risk"}), True),
    "escalate_to_human": ToolContract("escalate_to_human", frozenset(AGENTS), False),
}
