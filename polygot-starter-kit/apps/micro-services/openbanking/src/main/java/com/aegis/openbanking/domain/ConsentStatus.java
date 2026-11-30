package com.aegis.openbanking.domain;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/** Consent lifecycle state machine: PENDING → ACTIVE → (REVOKED | EXPIRED). */
public enum ConsentStatus {
  PENDING,
  ACTIVE,
  REVOKED,
  EXPIRED;

  private static final Map<ConsentStatus, Set<ConsentStatus>> ALLOWED =
      Map.of(
          PENDING, EnumSet.of(ACTIVE, REVOKED, EXPIRED),
          ACTIVE, EnumSet.of(REVOKED, EXPIRED),
          REVOKED, EnumSet.noneOf(ConsentStatus.class),
          EXPIRED, EnumSet.noneOf(ConsentStatus.class));

  public boolean canTransitionTo(ConsentStatus target) {
    return ALLOWED.getOrDefault(this, Set.of()).contains(target);
  }
}