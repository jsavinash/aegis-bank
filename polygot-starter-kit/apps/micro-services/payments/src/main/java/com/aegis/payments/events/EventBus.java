package com.aegis.payments.events;

import com.aegis.payments.domain.DomainEvent;

/** Minimal event bus port; production implementation publishes to Kafka. */
public interface EventBus {
  void publish(DomainEvent event);
}