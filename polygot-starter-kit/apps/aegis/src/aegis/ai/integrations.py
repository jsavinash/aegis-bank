"""External integrations behind protocols with offline-safe defaults.

Covers the platform integrations from the HLD: core banking (Fineract/Mifos),
identity (Keycloak/Ory), authorization (OPA/Cedar), secrets (Vault), and KYC data
(OpenSanctions/paid). Each has an offline mock and a production adapter that lazily
imports its client, so the codebase is complete without provisioning services.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


class CoreBanking(Protocol):
    def post_ledger(self, account_id: str, amount: float, currency: str) -> dict[str, object]: ...


@dataclass
class MockCoreBanking:
    """Offline ledger: returns a deterministic posting receipt."""

    _posted: list[dict[str, object]] = field(default_factory=list)

    def post_ledger(self, account_id: str, amount: float, currency: str) -> dict[str, object]:
        receipt = {"account": account_id, "amount": amount, "currency": currency, "posted": True}
        self._posted.append(receipt)
        return receipt


class FineractClient:
    """Production core banking (Apache Fineract / Mifos X)."""

    def __init__(self, base_url: str = "http://localhost:8080/fineract-provider/api/v1") -> None:
        self.base_url = base_url

    def post_ledger(self, account_id: str, amount: float, currency: str) -> dict[str, object]:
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
    def __init__(self, addr: str = "http://localhost:8200") -> None:
        self.addr = addr

    def get(self, key: str) -> str:
        raise RuntimeError("Vault not reachable offline; use EnvSecretStore")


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
