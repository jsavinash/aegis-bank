package com.aegis.insurance.domain;

import com.aegis.insurance.error.InvalidPolicyTransition;
import java.math.BigDecimal;
import java.util.Objects;
import java.util.UUID;

/** An insurance policy. Owns its lifecycle; state changes go through the state machine. */
public final class Policy {

  private final UUID id;
  private final String customerId;
  private final String type;
  private final BigDecimal premium;

  private PolicyStatus status;
  private long version;

  public Policy(UUID id, String customerId, String type, BigDecimal premium) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = requireText(customerId, "customerId");
    this.type = requireText(type, "type");
    this.premium = Objects.requireNonNull(premium, "premium must not be null");
    if (premium.signum() < 0) {
      throw new IllegalArgumentException("premium must be non-negative");
    }
    this.status = PolicyStatus.ACTIVE;
  }

  public UUID id() {
    return id;
  }

  public String customerId() {
    return customerId;
  }

  public String type() {
    return type;
  }

  public BigDecimal premium() {
    return premium;
  }

  public PolicyStatus status() {
    return status;
  }

  public long version() {
    return version;
  }

  public void claim() {
    transition(PolicyStatus.CLAIMED);
  }

  public void cancel() {
    transition(PolicyStatus.CANCELLED);
  }

  private void transition(PolicyStatus target) {
    if (!status.canTransitionTo(target)) {
      throw new InvalidPolicyTransition(id, status, target);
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