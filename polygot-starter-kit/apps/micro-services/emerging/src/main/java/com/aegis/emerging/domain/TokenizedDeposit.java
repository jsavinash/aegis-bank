package com.aegis.emerging.domain;
import java.util.Objects;
import java.util.UUID;
public final class TokenizedDeposit {
  public enum Status {
    ACTIVE,
    REDEEMED,
  }
  private final UUID id;
  private final String customerId;
  private final double amount;
  private final String token;
  private Status status;
  private long version;
  public TokenizedDeposit(UUID id, String customerId, double amount, String token) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = Objects.requireNonNull(customerId, "customerId must not be null");
    this.amount = Objects.requireNonNull(amount, "amount must not be null");
    this.token = Objects.requireNonNull(token, "token must not be null");
    this.status = Status.ACTIVE;
  }
  public UUID id() { return id; }
  public String customerId() { return customerId; }
  public double amount() { return amount; }
  public String token() { return token; }
  public Status status() { return status; }
  public long version() { return version; }

  public void redeem() {
    if (status != Status.ACTIVE) throw new IllegalStateException("TokenizedDeposit is " + status + ", not ACTIVE");
    status = Status.REDEEMED; version++;
  }

}
