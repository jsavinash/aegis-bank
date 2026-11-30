package com.aegis.inclusion.web;
import com.aegis.inclusion.domain.AgriLoan;
import java.util.UUID;
public record AgriLoanView(UUID id, String customerId, double amount, String season, AgriLoan.Status status, long version) {
  public static AgriLoanView from(AgriLoan l) {
    return new AgriLoanView(l.id(), l.customerId(), l.amount(), l.season(), l.status(), l.version());
  }
}
