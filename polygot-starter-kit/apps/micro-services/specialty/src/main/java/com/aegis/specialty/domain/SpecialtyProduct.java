package com.aegis.specialty.domain;
import java.util.Objects;
import java.util.UUID;
public final class SpecialtyProduct {
  public enum Status {
    ACTIVE,
  }
  private final UUID id;
  private final String name;
  private final String category;
  private Status status;
  private long version;
  public SpecialtyProduct(UUID id, String name, String category) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.name = Objects.requireNonNull(name, "name must not be null");
    this.category = Objects.requireNonNull(category, "category must not be null");
    this.status = Status.ACTIVE;
  }
  public UUID id() { return id; }
  public String name() { return name; }
  public String category() { return category; }
  public Status status() { return status; }
  public long version() { return version; }

}
