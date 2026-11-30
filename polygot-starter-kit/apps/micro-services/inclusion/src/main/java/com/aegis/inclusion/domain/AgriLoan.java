package com.aegis.inclusion.domain;
import java.util.Objects;
import java.util.UUID;
public final class AgriLoan {
  public enum Status {
    PENDING,
    APPROVED,
    DISBURSED,
    REPAID,
  }
  private final UUID id;
  private final String customerId;
  private final double amount;
  private final String season;
  private Status status;
  private long version;
  public AgriLoan(UUID id, String customerId, double amount, String season) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = Objects.requireNonNull(customerId, "customerId must not be null");
    this.amount = Objects.requireNonNull(amount, "amount must not be null");
    this.season = Objects.requireNonNull(season, "season must not be null");
    this.status = Status.PENDING;
  }
  public UUID id() { return id; }
  public String customerId() { return customerId; }
  public double amount() { return amount; }
  public String season() { return season; }
  public Status status() { return status; }
  public long version() { return version; }

  public void approve() {
    if (status != Status.PENDING) throw new IllegalStateException("AgriLoan is " + status + ", not PENDING");
    status = Status.APPROVED; version++;
  }

  public void disburse() {
    if (status != Status.APPROVED) throw new IllegalStateException("AgriLoan is " + status + ", not APPROVED");
    status = Status.DISBURSED; version++;
  }

  public void repay() {
    if (status != Status.DISBURSED) throw new IllegalStateException("AgriLoan is " + status + ", not DISBURSED");
    status = Status.REPAID; version++;
  }

}
