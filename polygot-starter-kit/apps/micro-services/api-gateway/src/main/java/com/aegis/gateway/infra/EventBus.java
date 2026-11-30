package com.aegis.gateway.infra;

import java.util.List;
import java.util.function.Consumer;

/** Event backbone abstraction. Production: Apache Kafka; dev/test: in-memory. */
public interface EventBus {

  void publish(Event event);

  void subscribe(String type, Consumer<Event> handler);

  List<Event> history();
}