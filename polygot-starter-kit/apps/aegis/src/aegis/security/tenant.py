"""Tenant isolation: context + enforcement primitives.

Every request carries a tenant; stores and guards must scope by it so one tenant
can never read another's data. Offline in-memory; production enforces the same in
Qdrant payload filters, Postgres row-level security, and OPA.
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException, Request, status

DEFAULT_TENANT = "default"


@dataclass(frozen=True)
class TenantContext:
    tenant_id: str


def tenant_from_request(request: Request) -> TenantContext:
    """Resolve the tenant from ``X-Tenant-Id`` (default: ``default``)."""
    return TenantContext(tenant_id=request.headers.get("x-tenant-id", DEFAULT_TENANT))


def require_same_tenant(context: TenantContext, resource_tenant: str) -> None:
    """Raise 403 if the caller tries to touch another tenant's resource."""
    if context.tenant_id != resource_tenant:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="cross_tenant_access")


def scope(tenant_id: str, entity: str) -> str:
    """Namespace key for tenant-scoped stores."""
    return f"{tenant_id}:{entity}"
