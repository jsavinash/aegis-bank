package com.aegis.privatebanking.web;
import com.aegis.privatebanking.domain.Mandate;
import java.util.UUID;
public record MandateView(UUID id, String customerId, String mandateType, Mandate.Status status, long version) {
  public static MandateView from(Mandate m) {
    return new MandateView(m.id(), m.customerId(), m.mandateType(), m.status(), m.version());
  }
}
