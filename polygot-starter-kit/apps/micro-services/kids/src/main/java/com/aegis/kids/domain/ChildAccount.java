package com.aegis.kids.domain;

import java.util.Objects;
import java.util.UUID;

/** A child/teen account under a parent's control. */
public final class ChildAccount {

  public enum Status {
    ACTIVE,
    FROZEN,
    CLOSED
  }

  private final UUID id;
  private final String parentId;
  private final String name;
  private Status status;
  private long version;

  public ChildAccount(UUID id, String parentId, String name) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.parentId = requireText(parentId, "parentId");
    this.name = requireText(name, "name");
    this.status = Status.ACTIVE;
  }

  public UUID id() {
    return id;
  }

  public String parentId() {
    return parentId;
  }

  public String name() {
    return name;
  }

  public Status status() {
    return status;
  }

  public long version() {
    return version;
  }

  public void freeze() {
    requireActive();
    status = Status.FROZEN;
    version++;
  }

  public void unfreeze() {
    if (status != Status.FROZEN) {
      throw new IllegalStateException("account is " + status + ", not FROZEN");
    }
    status = Status.ACTIVE;
    version++;
  }

  private void requireActive() {
    if (status != Status.ACTIVE) {
      throw new IllegalStateException("account is " + status + ", not ACTIVE");
    }
  }

  private static String requireText(String v, String f) {
    if (v == null || v.isBlank()) {
      throw new IllegalArgumentException(f + " must not be blank");
    }
    return v;
  }
}