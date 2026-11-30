package com.aegis.gateway.infra;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/**
 * In-memory {@link EventBus} — a 1:1 drop-in for Apache Kafka in dev/test. Production swaps in a
 * Kafka-backed implementation with the same interface (exactly-once, partitions, retention).
 */
public final class InMemoryEventBus implements EventBus {

  private final Map<String, List<Consumer<Event>>> handlers = new ConcurrentHashMap<>();
  private final List<Event> history = new CopyOnWriteArrayList<>();

  @Override
  public void publish(Event event) {
    history.add(event);
    for (Consumer<Event> h : handlers.getOrDefault(event.type(), List.of())) {
      h.accept(event);
    }
  }

  @Override
  public void subscribe(String type, Consumer<Event> handler) {
    handlers.computeIfAbsent(type, k -> new CopyOnWriteArrayList<>()).add(handler);
  }

  @Override
  public List<Event> history() {
    return new ArrayList<>(history);
  }
}