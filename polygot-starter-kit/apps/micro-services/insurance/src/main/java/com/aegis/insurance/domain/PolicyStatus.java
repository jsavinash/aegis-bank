package com.aegis.insurance.domain;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/** Policy lifecycle: ACTIVE → CLAIMED | CANCELLED (terminal). */
public enum PolicyStatus {
  ACTIVE,
  CLAIMED,
  CANCELLED;

  private static final Map<PolicyStatus, Set<PolicyStatus>> ALLOWED =
      Map.of(
          ACTIVE, EnumSet.of(CLAIMED, CANCELLED),
          CLAIMED, EnumSet.noneOf(PolicyStatus.class),
          CANCELLED, EnumSet.noneOf(PolicyStatus.class));

  public boolean canTransitionTo(PolicyStatus target) {
    return ALLOWED.getOrDefault(this, Set.of()).contains(target);
  }
}