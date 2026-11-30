package com.aegis.digitalassets.domain;
import java.util.Objects;
import java.util.UUID;
public final class CustodyAccount {
  public enum Status {
    ACTIVE,
    FROZEN,
    CLOSED,
  }
  private final UUID id;
  private final String customerId;
  private final String asset;
  private final double balance;
  private Status status;
  private long version;
  public CustodyAccount(UUID id, String customerId, String asset, double balance) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = Objects.requireNonNull(customerId, "customerId must not be null");
    this.asset = Objects.requireNonNull(asset, "asset must not be null");
    this.balance = Objects.requireNonNull(balance, "balance must not be null");
    this.status = Status.ACTIVE;
  }
  public UUID id() { return id; }
  public String customerId() { return customerId; }
  public String asset() { return asset; }
  public double balance() { return balance; }
  public Status status() { return status; }
  public long version() { return version; }

  public void freeze() {
    if (status != Status.ACTIVE) throw new IllegalStateException("CustodyAccount is " + status + ", not ACTIVE");
    status = Status.FROZEN; version++;
  }

  public void unfreeze() {
    if (status != Status.FROZEN) throw new IllegalStateException("CustodyAccount is " + status + ", not FROZEN");
    status = Status.ACTIVE; version++;
  }

  public void close() {
    if (status != Status.ACTIVE) throw new IllegalStateException("CustodyAccount is " + status + ", not ACTIVE");
    status = Status.CLOSED; version++;
  }

}
