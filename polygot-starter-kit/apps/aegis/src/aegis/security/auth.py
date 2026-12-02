"""Pluggable authentication & authorization for the FastAPI AI plane.

Offline-safe: ``auth_mode="disabled"`` (default) allows all requests as an admin
principal so local/tests keep working. ``auth_mode="enforce"`` requires a valid
bearer token (fail-closed) and supports role-gated write actions. Production swaps
``StaticKeyAuth`` for ``KeycloakAuth`` (or Ory) without changing the routes.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol

from fastapi import Depends, HTTPException, Request, status

from ..settings import settings


@dataclass(frozen=True)
class Principal:
    """An authenticated caller with roles."""

    subject: str
    roles: frozenset[str] = field(default_factory=frozenset)


class AuthBackend(Protocol):
    def authenticate(self, token: str) -> Principal | None: ...


@dataclass
class StaticKeyAuth:
    """Token -> roles map (offline default when enforcing)."""

    keys: dict[str, frozenset[str]]

    def authenticate(self, token: str) -> Principal | None:
        roles = self.keys.get(token)
        if roles is None:
            return None
        return Principal(subject=f"key:{token[:8]}", roles=roles)


class KeycloakAuth:
    """Production identity (Keycloak/Ory)."""

    def __init__(self, base_url: str = "http://localhost:8081") -> None:
        self.base_url = base_url

    def authenticate(self, token: str) -> Principal | None:
        raise RuntimeError("Keycloak not reachable offline; use StaticKeyAuth")


def _backend() -> AuthBackend:
    if settings.auth_mode != "enforce":
        return StaticKeyAuth(keys={})
    raw = settings.auth_keys or "{}"
    parsed = json.loads(raw)
    keys = {k: frozenset(v) for k, v in parsed.items()}
    return StaticKeyAuth(keys=keys)


def _bearer(request: Request) -> str | None:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip()
    return None


def require_principal(request: Request) -> Principal:
    """Dependency: authenticate the caller (or allow all when disabled)."""
    if settings.auth_mode != "enforce":
        return Principal(subject="anonymous", roles=frozenset({"admin"}))
    token = _bearer(request)
    principal = _backend().authenticate(token) if token else None
    if principal is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid or missing bearer token",
        )
    return principal


def require_roles(*allowed: str) -> Callable[..., Principal]:
    """Dependency factory: require one of ``allowed`` roles (admin always passes)."""

    def dependency(principal: Principal = Depends(require_principal)) -> Principal:  # noqa: B008
        if "admin" in principal.roles or principal.roles & set(allowed):
            return principal
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="insufficient role")

    return dependency
