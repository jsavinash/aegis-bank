package com.aegis.payments.events;

import com.aegis.payments.domain.DomainEvent;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** Offline event bus: records events in memory (swap for Kafka in production). */
public class InMemoryEventBus implements EventBus {

  private final List<DomainEvent> events = new CopyOnWriteArrayList<>();

  @Override
  public void publish(DomainEvent event) {
    events.add(event);
  }

  public List<DomainEvent> events() {
    return List.copyOf(events);
  }
}