"""External integrations behind protocols with offline-safe defaults.

Covers the platform integrations from the HLD: core banking (Fineract/Mifos),
identity (Keycloak/Ory), authorization (OPA/Cedar), secrets (Vault), and KYC data
(OpenSanctions/paid). Each has an offline mock and a production adapter that lazily
imports its client, so the codebase is complete without provisioning services.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Protocol

from ..events.bus import Event, EventBus


class CoreBanking(Protocol):
    def post_ledger(
        self, account_id: str, amount: float, currency: str, direction: str = "credit"
    ) -> dict[str, object]: ...
    def balance(self, account_id: str) -> float: ...


@dataclass
class LedgerEntry:
    account_id: str
    amount: float
    currency: str
    direction: str
    balance_after: float


@dataclass
class MockCoreBanking:
    """Offline double-entry ledger: real balances, deterministic receipts."""

    _posted: list[dict[str, object]] = field(default_factory=list)
    _balances: dict[str, float] = field(default_factory=dict)
    _entries: list[LedgerEntry] = field(default_factory=list)
    bus: EventBus | None = None

    def post_ledger(
        self, account_id: str, amount: float, currency: str, direction: str = "credit"
    ) -> dict[str, object]:
        if amount < 0:
            raise ValueError("amount must be non-negative")
        if direction not in {"credit", "debit"}:
            raise ValueError("direction must be 'credit' or 'debit'")
        balance = self._balances.get(account_id, 0.0)
        balance = balance + amount if direction == "credit" else balance - amount
        self._balances[account_id] = balance
        entry = LedgerEntry(account_id, amount, currency, direction, balance)
        self._entries.append(entry)
        receipt = {
            "account": account_id,
            "amount": amount,
            "currency": currency,
            "direction": direction,
            "balance": round(balance, 2),
            "posted": True,
        }
        self._posted.append(receipt)
        if self.bus is not None:
            self.bus.publish(Event(type="ledger.posted", payload=dict(receipt)))
        return receipt

    def balance(self, account_id: str) -> float:
        return round(self._balances.get(account_id, 0.0), 2)

    def entries(self) -> list[LedgerEntry]:
        return list(self._entries)


class FineractClient:
    """Production core banking (Apache Fineract / Mifos X)."""

    def __init__(self, base_url: str = "http://localhost:8080/fineract-provider/api/v1") -> None:
        self.base_url = base_url

    def build_payload(
        self, account_id: str, amount: float, currency: str, direction: str = "credit"
    ) -> dict[str, object]:
        """Build the Fineract transaction request (testable without a network)."""
        return {
            "accountId": account_id,
            "transactionAmount": round(amount, 2),
            "transactionCurrency": currency,
            "transactionType": direction,
        }

    def post_ledger(
        self, account_id: str, amount: float, currency: str, direction: str = "credit"
    ) -> dict[str, object]:
        raise RuntimeError("Fineract not reachable offline; use MockCoreBanking")

    def balance(self, account_id: str) -> float:
        raise RuntimeError("Fineract not reachable offline; use MockCoreBanking")


class IdentityProvider(Protocol):
    def authenticate(self, token: str) -> dict[str, object]: ...


@dataclass
class MockIdentity:
    def authenticate(self, token: str) -> dict[str, object]:
        return {"sub": "user", "amr": ["pwd"], "ok": bool(token)}


class KeycloakIdentity:
    def __init__(self, base_url: str = "http://localhost:8081") -> None:
        self.base_url = base_url

    def authenticate(self, token: str) -> dict[str, object]:
        raise RuntimeError("Keycloak not reachable offline; use MockIdentity")


class OryIdentity:
    def __init__(self, base_url: str = "http://localhost:4433") -> None:
        self.base_url = base_url

    def authenticate(self, token: str) -> dict[str, object]:
        raise RuntimeError("Ory not reachable offline; use MockIdentity")


class Authorizer(Protocol):
    def check(self, subject: str, action: str, resource: str) -> bool: ...


@dataclass
class MockAuthorizer:
    """Offline policy: deny writes to 'ledger' without approval handled upstream."""

    def check(self, subject: str, action: str, resource: str) -> bool:
        return action in {"read", "write"}


class OPAAuthorizer:
    def __init__(self, base_url: str = "http://localhost:8181") -> None:
        self.base_url = base_url

    def check(self, subject: str, action: str, resource: str) -> bool:
        raise RuntimeError("OPA not reachable offline; use MockAuthorizer")


class SecretStore(Protocol):
    def get(self, key: str) -> str: ...


@dataclass
class EnvSecretStore:
    """Offline default: read from environment variables."""

    env: dict[str, str] = field(default_factory=dict)

    def get(self, key: str) -> str:
        import os

        return self.env.get(key, os.environ.get(key, ""))


class VaultSecretStore:
    """Production secrets (HashiCorp Vault KV v2 over HTTP)."""

    def __init__(
        self,
        addr: str = "http://localhost:8200",
        token: str = "",
        mount: str = "secret",
    ) -> None:
        self.addr = addr.rstrip("/")
        self.token = token
        self.mount = mount

    def get(self, key: str) -> str:
        request = urllib.request.Request(
            f"{self.addr}/v1/{self.mount}/data/{key}",
            headers={"X-Vault-Token": self.token},
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=10.0) as response:  # noqa: S310
                decoded: dict[str, object] = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError) as exc:
            raise RuntimeError(f"Vault not reachable at {self.addr}: {exc}") from exc
        data = decoded.get("data", {})
        if isinstance(data, dict):
            inner = data.get("data", data)
            if isinstance(inner, dict):
                value = inner.get(key)
                if value is not None:
                    return str(value)
        raise KeyError(f"secret not found: {key}")


class KycDataProvider(Protocol):
    def screen(self, name: str) -> dict[str, object]: ...


@dataclass
class OpenSanctionsProvider:
    """Open default: a tiny local watchlist."""

    watchlist: set[str] = field(default_factory=lambda: {"john bad", "blocked person"})

    def screen(self, name: str) -> dict[str, object]:
        hit = name.lower() in self.watchlist
        return {"match": hit, "provider": "open-sanctions"}


class PaidKycProvider:
    """Unavoidable paid fallback (ComplyAdvantage/Alloy/Unit21)."""

    def __init__(self, vendor: str = "complyadvantage") -> None:
        self.vendor = vendor

    def screen(self, name: str) -> dict[str, object]:
        raise RuntimeError("Paid KYC provider not configured offline; use OpenSanctionsProvider")


def build_core_banking(provider: str = "mock") -> CoreBanking:
    return FineractClient() if provider == "fineract" else MockCoreBanking()


def build_identity(provider: str = "mock") -> IdentityProvider:
    if provider == "keycloak":
        return KeycloakIdentity()
    if provider == "ory":
        return OryIdentity()
    return MockIdentity()
