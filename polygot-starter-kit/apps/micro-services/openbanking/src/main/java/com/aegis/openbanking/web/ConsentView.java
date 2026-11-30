package com.aegis.openbanking.web;

import com.aegis.openbanking.domain.Consent;
import com.aegis.openbanking.domain.ConsentStatus;
import java.time.Instant;
import java.util.UUID;

/** Immutable snapshot of a consent for API responses. */
public record ConsentView(
    UUID id,
    String customerId,
    String resource,
    ConsentStatus status,
    Instant grantedAt,
    Instant expiresAt,
    long version) {

  public static ConsentView from(Consent c) {
    return new ConsentView(
        c.id(), c.customerId(), c.resource(), c.status(), c.grantedAt(), c.expiresAt(),
        c.version());
  }
}