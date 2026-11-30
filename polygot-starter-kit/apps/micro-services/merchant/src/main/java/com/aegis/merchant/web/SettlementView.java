package com.aegis.merchant.web;
import com.aegis.merchant.domain.Settlement;
import java.util.UUID;
public record SettlementView(UUID id, String merchantId, double amount, String currency, Settlement.Status status, long version) {
  public static SettlementView from(Settlement s) {
    return new SettlementView(s.id(), s.merchantId(), s.amount(), s.currency(), s.status(), s.version());
  }
}
