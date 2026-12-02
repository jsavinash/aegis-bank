"""Identity: JWT verification + Keycloak/Ory adapters (offline-safe).

``JwtVerifier`` verifies HS256 tokens with the stdlib (hmac/hashlib) — real and
testable offline. ``KeycloakIdentity``/``OryIdentity`` map claims to a
``Principal``. Production swaps the secret for JWKS (RS256) validation.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from dataclasses import dataclass
from typing import Protocol

from .auth import Principal


def _b64e(raw: bytes) -> bytes:
    return base64.urlsafe_b64encode(raw).rstrip(b"=")


def _b64d(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class JwtVerifier:
    """Minimal HS256 JWT sign/verify (stdlib only)."""

    @staticmethod
    def sign(payload: dict[str, object], secret: str) -> str:
        header = _b64e(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
        body = _b64e(json.dumps(payload).encode())
        signing_input = header + b"." + body
        signature = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
        return f"{header.decode()}.{body.decode()}.{_b64e(signature).decode()}"

    @staticmethod
    def verify(token: str, secret: str) -> dict[str, object]:
        try:
            header, body, signature = token.split(".")
        except ValueError as exc:
            raise ValueError("malformed token") from exc
        expected = hmac.new(secret.encode(), f"{header}.{body}".encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(_b64d(signature), expected):
            raise ValueError("invalid signature")
        claims: dict[str, object] = json.loads(_b64d(body))
        return claims


class IdentityProvider(Protocol):
    def authenticate(self, token: str) -> Principal: ...


@dataclass
class KeycloakIdentity:
    """Keycloak/Ory token → Principal (HS256 offline; JWKS in production)."""

    secret: str = "dev-secret"

    def authenticate(self, token: str) -> Principal:
        claims = JwtVerifier.verify(token, self.secret)
        realm = claims.get("realm_access", {})
        roles = realm.get("roles", []) if isinstance(realm, dict) else []
        return Principal(subject=str(claims.get("sub", "")), roles=frozenset(roles))


@dataclass
class OryIdentity:
    secret: str = "dev-secret"

    def authenticate(self, token: str) -> Principal:
        claims = JwtVerifier.verify(token, self.secret)
        roles = claims.get("roles", [])
        return Principal(
            subject=str(claims.get("sub", "")),
            roles=frozenset(roles) if isinstance(roles, list) else frozenset(),
        )


def build_identity(provider: str = "keycloak", secret: str = "dev-secret") -> IdentityProvider:
    if provider == "ory":
        return OryIdentity(secret=secret)
    return KeycloakIdentity(secret=secret)
