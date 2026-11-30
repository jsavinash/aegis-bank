package com.aegis.documents.domain;

import java.util.Objects;
import java.util.UUID;

/**
 * A customer document (statement, tax form, notice). Immutable once issued; {@link #isExpired} is
 * derived from the retention window.
 */
public final class Document {

  private final UUID id;
  private final String customerId;
  private final String type;
  private final String period;

  public Document(UUID id, String customerId, String type, String period) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = requireText(customerId, "customerId");
    this.type = requireText(type, "type");
    this.period = requireText(period, "period");
  }

  public UUID id() {
    return id;
  }

  public String customerId() {
    return customerId;
  }

  public String type() {
    return type;
  }

  public String period() {
    return period;
  }

  private static String requireText(String value, String field) {
    if (value == null || value.isBlank()) {
      throw new IllegalArgumentException(field + " must not be blank");
    }
    return value;
  }
}