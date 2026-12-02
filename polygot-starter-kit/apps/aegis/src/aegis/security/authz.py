"""Authorization: OPA HTTP client + offline mock (Cedar swap point)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..ai.inference import _post


class Authorizer(Protocol):
    def check(self, subject: str, action: str, resource: str) -> bool: ...


@dataclass
class MockAuthorizer:
    """Offline default: allow read/write, deny others."""

    def check(self, subject: str, action: str, resource: str) -> bool:
        return action in {"read", "write"}


@dataclass
class OPAAuthorizer:
    """Production policy decision (OPA sidecar)."""

    base_url: str = "http://localhost:8181"

    def check(self, subject: str, action: str, resource: str) -> bool:
        decoded = _post(
            f"{self.base_url}/v1/data/aegis/allow",
            {"input": {"subject": subject, "action": action, "resource": resource}},
        )
        return bool(decoded.get("result", False))


class CedarAuthorizer:
    """AWS Cedar policy (swap point)."""

    def check(self, subject: str, action: str, resource: str) -> bool:
        raise RuntimeError("Cedar not configured offline; use MockAuthorizer")


def build_authorizer(provider: str = "mock") -> Authorizer:
    if provider == "opa":
        return OPAAuthorizer()
    if provider == "cedar":
        return CedarAuthorizer()
    return MockAuthorizer()
