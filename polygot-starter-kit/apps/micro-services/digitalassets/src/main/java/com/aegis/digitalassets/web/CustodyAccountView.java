package com.aegis.digitalassets.web;
import com.aegis.digitalassets.domain.CustodyAccount;
import java.util.UUID;
public record CustodyAccountView(UUID id, String customerId, String asset, double balance, CustodyAccount.Status status, long version) {
  public static CustodyAccountView from(CustodyAccount a) {
    return new CustodyAccountView(a.id(), a.customerId(), a.asset(), a.balance(), a.status(), a.version());
  }
}
