import pytest
from aegis.ai.integrations import MockCoreBanking
from aegis.events.bus import Event, InMemoryEventBus, KafkaEventBus, Outbox


def test_in_memory_publish_subscribe() -> None:
    bus = InMemoryEventBus()
    seen: list[Event] = []
    bus.subscribe("ledger.posted", seen.append)
    event = Event(type="ledger.posted", payload={"account": "a"})
    bus.publish(event)
    assert bus.events("ledger.posted") == [event]
    assert seen == [event]


def test_outbox_flush() -> None:
    bus = InMemoryEventBus()
    outbox = Outbox()
    outbox.enqueue(Event(type="case.filed", payload={"id": "c1"}))
    outbox.enqueue(Event(type="case.filed", payload={"id": "c2"}))
    assert outbox.flush(bus) == 2
    assert len(bus.events("case.filed")) == 2
    assert outbox.pending == []


def test_kafka_bus_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        KafkaEventBus().publish(Event(type="x"))


def test_ledger_publishes_event() -> None:
    bus = InMemoryEventBus()
    core = MockCoreBanking(bus=bus)
    core.post_ledger("acc-1", 10.0, "USD", "credit")
    events = bus.events("ledger.posted")
    assert len(events) == 1
    assert events[0].payload["account"] == "acc-1"
    assert events[0].payload["balance"] == 10.0
