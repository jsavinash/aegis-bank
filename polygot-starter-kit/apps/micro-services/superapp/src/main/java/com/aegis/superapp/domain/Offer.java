package com.aegis.superapp.domain;
import java.util.Objects;
import java.util.UUID;
public final class Offer {
  public enum Status {
    ACTIVE,
    REDEEMED,
    EXPIRED,
  }
  private final UUID id;
  private final String title;
  private final String partner;
  private Status status;
  private long version;
  public Offer(UUID id, String title, String partner) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.title = Objects.requireNonNull(title, "title must not be null");
    this.partner = Objects.requireNonNull(partner, "partner must not be null");
    this.status = Status.ACTIVE;
  }
  public UUID id() { return id; }
  public String title() { return title; }
  public String partner() { return partner; }
  public Status status() { return status; }
  public long version() { return version; }

  public void redeem() {
    if (status != Status.ACTIVE) throw new IllegalStateException("Offer is " + status + ", not ACTIVE");
    status = Status.REDEEMED; version++;
  }

  public void expire() {
    if (status != Status.ACTIVE) throw new IllegalStateException("Offer is " + status + ", not ACTIVE");
    status = Status.EXPIRED; version++;
  }

}
