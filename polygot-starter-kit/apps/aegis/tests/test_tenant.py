import pytest
from aegis.agents.state import EvidenceItem
from aegis.ai.backends import InMemoryVectorStore
from aegis.security.tenant import TenantContext, require_same_tenant, scope
from fastapi import HTTPException


def test_require_same_tenant_blocks_cross_tenant() -> None:
    ctx = TenantContext(tenant_id="a")
    require_same_tenant(ctx, "a")
    with pytest.raises(HTTPException):
        require_same_tenant(ctx, "b")


def test_scope_namespaces() -> None:
    assert scope("a", "c1") == "a:c1"


def test_vector_store_tenant_filter() -> None:
    store = InMemoryVectorStore()
    store.upsert(EvidenceItem(source="s", kind="k", ref="r1", snippet="mule network", tenant="a"))
    store.upsert(EvidenceItem(source="s", kind="k", ref="r2", snippet="mule network", tenant="b"))
    results = store.search("mule", k=5, tenant="a")
    assert [r.ref for r in results] == ["r1"]
    assert len(store.search("mule", k=5)) == 2
