"""Security package: authentication & authorization for the AI plane."""

from .auth import Principal, require_principal, require_roles

__all__ = ["Principal", "require_principal", "require_roles"]
