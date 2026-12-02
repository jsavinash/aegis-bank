package com.aegis.payments.domain;

import java.time.Instant;
import java.util.Map;
import java.util.UUID;

/** An immutable domain event published to the event backbone. */
public record DomainEvent(
    String type, String aggregateId, Map<String, Object> payload, UUID id, Instant occurredAt) {

  public static DomainEvent of(String type, String aggregateId, Map<String, Object> payload) {
    return new DomainEvent(type, aggregateId, payload, UUID.randomUUID(), Instant.now());
  }
}