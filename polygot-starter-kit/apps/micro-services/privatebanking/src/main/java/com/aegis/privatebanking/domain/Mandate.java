package com.aegis.privatebanking.domain;
import java.util.Objects;
import java.util.UUID;
public final class Mandate {
  public enum Status {
    PENDING,
    ACTIVE,
    REVOKED,
  }
  private final UUID id;
  private final String customerId;
  private final String mandateType;
  private Status status;
  private long version;
  public Mandate(UUID id, String customerId, String mandateType) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = Objects.requireNonNull(customerId, "customerId must not be null");
    this.mandateType = Objects.requireNonNull(mandateType, "mandateType must not be null");
    this.status = Status.PENDING;
  }
  public UUID id() { return id; }
  public String customerId() { return customerId; }
  public String mandateType() { return mandateType; }
  public Status status() { return status; }
  public long version() { return version; }

  public void activate() {
    if (status != Status.PENDING) throw new IllegalStateException("Mandate is " + status + ", not PENDING");
    status = Status.ACTIVE; version++;
  }

  public void revoke() {
    if (status != Status.PENDING) throw new IllegalStateException("Mandate is " + status + ", not PENDING");
    status = Status.REVOKED; version++;
  }

}
