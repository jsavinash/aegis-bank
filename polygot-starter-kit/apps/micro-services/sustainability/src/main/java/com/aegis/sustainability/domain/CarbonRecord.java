package com.aegis.sustainability.domain;
import java.util.Objects;
import java.util.UUID;
public final class CarbonRecord {
  public enum Status {
    RECORDED,
  }
  private final UUID id;
  private final String customerId;
  private final double co2Kg;
  private final String period;
  private Status status;
  private long version;
  public CarbonRecord(UUID id, String customerId, double co2Kg, String period) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = Objects.requireNonNull(customerId, "customerId must not be null");
    this.co2Kg = Objects.requireNonNull(co2Kg, "co2Kg must not be null");
    this.period = Objects.requireNonNull(period, "period must not be null");
    this.status = Status.RECORDED;
  }
  public UUID id() { return id; }
  public String customerId() { return customerId; }
  public double co2Kg() { return co2Kg; }
  public String period() { return period; }
  public Status status() { return status; }
  public long version() { return version; }

}
