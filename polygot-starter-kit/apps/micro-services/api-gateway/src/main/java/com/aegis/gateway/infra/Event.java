package com.aegis.gateway.infra;

import java.time.Instant;
import java.util.UUID;

/**
 * A domain event. {@code type} is the event name (e.g. {@code payment.completed}); {@code payload}
 * is an opaque JSON string. Events are the backbone for async propagation across services.
 */
public record Event(String type, String payload, Instant occurredAt, UUID id) {
  public Event(String type, String payload) {
    this(type, payload, Instant.now(), UUID.randomUUID());
  }
}