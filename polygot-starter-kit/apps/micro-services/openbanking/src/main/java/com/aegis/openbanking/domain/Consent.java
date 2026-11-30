package com.aegis.openbanking.domain;

import com.aegis.openbanking.error.InvalidConsentTransition;
import java.time.Instant;
import java.util.Objects;
import java.util.UUID;

/**
 * Open-banking consent (PSD2/FAPI). Owns the grant lifecycle and expiry. State changes go through
 * the {@link ConsentStatus} state machine.
 */
public final class Consent {

  private final UUID id;
  private final String customerId;
  private final String resource;
  private final Instant grantedAt;
  private final Instant expiresAt;

  private ConsentStatus status;
  private long version;

  public Consent(UUID id, String customerId, String resource, Instant expiresAt) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = requireText(customerId, "customerId");
    this.resource = requireText(resource, "resource");
    this.expiresAt = Objects.requireNonNull(expiresAt, "expiresAt must not be null");
    this.grantedAt = Instant.now();
    this.status = ConsentStatus.PENDING;
  }

  public UUID id() {
    return id;
  }

  public String customerId() {
    return customerId;
  }

  public String resource() {
    return resource;
  }

  public Instant grantedAt() {
    return grantedAt;
  }

  public Instant expiresAt() {
    return expiresAt;
  }

  public ConsentStatus status() {
    return status;
  }

  public long version() {
    return version;
  }

  public void activate() {
    transition(ConsentStatus.ACTIVE);
  }

  public void revoke() {
    transition(ConsentStatus.REVOKED);
  }

  public void expire() {
    transition(ConsentStatus.EXPIRED);
  }

  /** Whether the consent is expired as of {@code now}. */
  public boolean isExpired(Instant now) {
    return expiresAt.isBefore(now);
  }

  private void transition(ConsentStatus target) {
    if (!status.canTransitionTo(target)) {
      throw new InvalidConsentTransition(id, status, target);
    }
    this.status = target;
    this.version++;
  }

  private static String requireText(String value, String field) {
    if (value == null || value.isBlank()) {
      throw new IllegalArgumentException(field + " must not be blank");
    }
    return value;
  }
}