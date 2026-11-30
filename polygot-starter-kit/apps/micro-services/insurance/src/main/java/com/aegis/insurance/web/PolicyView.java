package com.aegis.insurance.web;

import com.aegis.insurance.domain.Policy;
import com.aegis.insurance.domain.PolicyStatus;
import java.math.BigDecimal;
import java.util.UUID;

/** Immutable snapshot of a policy for API responses. */
public record PolicyView(
    UUID id, String customerId, String type, BigDecimal premium, PolicyStatus status, long version) {

  public static PolicyView from(Policy p) {
    return new PolicyView(p.id(), p.customerId(), p.type(), p.premium(), p.status(), p.version());
  }
}