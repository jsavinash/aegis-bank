package com.aegis.emerging.web;
import com.aegis.emerging.domain.TokenizedDeposit;
import java.util.UUID;
public record TokenizedDepositView(UUID id, String customerId, double amount, String token, TokenizedDeposit.Status status, long version) {
  public static TokenizedDepositView from(TokenizedDeposit t) {
    return new TokenizedDepositView(t.id(), t.customerId(), t.amount(), t.token(), t.status(), t.version());
  }
}
