package com.aegis.merchant.error;
import java.util.UUID;
public class SettlementNotFound extends MerchantError {
  public SettlementNotFound(UUID id) { super("settlement_not_found", "Settlement not found: " + id); }
}
