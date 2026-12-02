from datetime import UTC, datetime, timedelta

import pytest
from data_platform.lakehouse import IcebergTable, OlapEngine


def test_iceberg_append_and_time_travel() -> None:
    times = iter(
        [
            datetime(2026, 1, 1, 0, 0, 0, tzinfo=UTC),
            datetime(2026, 1, 1, 0, 1, tzinfo=UTC),
            datetime(2026, 1, 1, 0, 2, tzinfo=UTC),
        ]
    )
    table = IcebergTable(name="txn", clock=lambda: next(times))
    table.append([{"category": "groceries", "amount": 10.0}])
    first_time = table.snapshots()[-1].created_at
    table.append([{"category": "dining", "amount": 5.0}])
    assert len(table.latest()) == 2
    assert len(table.time_travel(first_time)) == 1
    assert len(table.snapshot(1)) == 1
    assert len(table.snapshot(2)) == 2


def test_olap_group_by() -> None:
    records = [
        {"category": "groceries", "amount": 10.0},
        {"category": "groceries", "amount": 20.0},
        {"category": "dining", "amount": 5.0},
    ]
    engine = OlapEngine()
    sums = engine.query(records, ["category"], "sum", "amount")
    by_cat = {row["category"]: row["sum"] for row in sums}
    assert by_cat == {"groceries": 30.0, "dining": 5.0}
    counts = engine.query(records, ["category"], "count", "amount")
    assert {row["category"]: row["count"] for row in counts} == {"groceries": 2.0, "dining": 1.0}
    avgs = engine.query(records, ["category"], "avg", "amount")
    assert {row["category"]: row["avg"] for row in avgs}["groceries"] == 15.0


def test_olap_rejects_unknown_agg() -> None:
    with pytest.raises(ValueError):
        OlapEngine().query([{"x": 1.0}], [], "median", "x")


def test_time_travel_uses_utc() -> None:
    table = IcebergTable(name="t")
    table.append([{"x": 1.0}])
    future = datetime.now(UTC) + timedelta(days=1)
    assert len(table.time_travel(future)) == 1
