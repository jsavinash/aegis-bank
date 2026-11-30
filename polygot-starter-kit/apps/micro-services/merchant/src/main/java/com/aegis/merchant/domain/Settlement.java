package com.aegis.merchant.domain;
import java.util.Objects;
import java.util.UUID;
public final class Settlement {
  public enum Status {
    PENDING,
    SETTLED,
    FAILED,
  }
  private final UUID id;
  private final String merchantId;
  private final double amount;
  private final String currency;
  private Status status;
  private long version;
  public Settlement(UUID id, String merchantId, double amount, String currency) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.merchantId = Objects.requireNonNull(merchantId, "merchantId must not be null");
    this.amount = Objects.requireNonNull(amount, "amount must not be null");
    this.currency = Objects.requireNonNull(currency, "currency must not be null");
    this.status = Status.PENDING;
  }
  public UUID id() { return id; }
  public String merchantId() { return merchantId; }
  public double amount() { return amount; }
  public String currency() { return currency; }
  public Status status() { return status; }
  public long version() { return version; }

  public void settle() {
    if (status != Status.PENDING) throw new IllegalStateException("Settlement is " + status + ", not PENDING");
    status = Status.SETTLED; version++;
  }

  public void fail() {
    if (status != Status.PENDING) throw new IllegalStateException("Settlement is " + status + ", not PENDING");
    status = Status.FAILED; version++;
  }

}
