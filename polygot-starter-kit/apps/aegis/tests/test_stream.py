from datetime import UTC, datetime

import pytest
from aegis.events.bus import Event, KafkaProducer
from aegis.events.stream import StreamProcessor


def _event(event_type: str, amount: float, minute: int, second: int = 0) -> Event:
    return Event(
        type=event_type,
        payload={"amount": amount},
        created_at=datetime(2026, 1, 1, 0, minute, second, tzinfo=UTC),
    )


def test_stream_processor_windows_aggregates() -> None:
    events = [
        _event("ledger.posted", 10.0, 0),
        _event("ledger.posted", 5.0, 0, 30),
        _event("ledger.posted", 100.0, 1, 0),
    ]
    out = StreamProcessor(window_seconds=60).process(events)
    by_window = {w.window_start: w for w in out}
    first = by_window[1767225600]  # 2026-01-01T00:00:00Z
    assert first.count == 2 and first.total_amount == 15.0
    second = by_window[1767225660]
    assert second.count == 1 and second.total_amount == 100.0


def test_kafka_producer_build_and_send() -> None:
    producer = KafkaProducer()
    record = producer.build(Event(type="ledger.posted", payload={"amount": 1.0}))
    assert record.topic == "ledger.posted"
    assert record.value["amount"] == 1.0
    with pytest.raises(RuntimeError):
        producer.send(record)
