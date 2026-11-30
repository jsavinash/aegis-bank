package com.aegis.rewards.domain;

import com.aegis.rewards.error.RewardError;
import java.util.Objects;
import java.util.UUID;

/**
 * A loyalty/points account. Earns and redeems points; redemption never drives the balance negative.
 * The account is serialized by the service's per-account lock.
 */
public final class Reward {

  private final UUID id;
  private final String customerId;
  private long points;
  private RewardStatus status;
  private long version;

  public Reward(UUID id, String customerId) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = requireText(customerId, "customerId");
    this.points = 0L;
    this.status = RewardStatus.ACTIVE;
  }

  public UUID id() {
    return id;
  }

  public String customerId() {
    return customerId;
  }

  public long points() {
    return points;
  }

  public RewardStatus status() {
    return status;
  }

  public long version() {
    return version;
  }

  public void earn(long amount) {
    requireActive();
    if (amount <= 0) {
      throw new RewardError("invalid_amount", "earn amount must be positive");
    }
    this.points += amount;
    this.version++;
  }

  public void redeem(long amount) {
    requireActive();
    if (amount <= 0) {
      throw new RewardError("invalid_amount", "redeem amount must be positive");
    }
    if (amount > points) {
      throw new RewardError("insufficient_points", "not enough points to redeem");
    }
    this.points -= amount;
    this.version++;
  }

  public void expire() {
    requireActive();
    this.status = RewardStatus.EXPIRED;
    this.version++;
  }

  private void requireActive() {
    if (status != RewardStatus.ACTIVE) {
      throw new RewardError("inactive", "reward account is " + status);
    }
  }

  private static String requireText(String value, String field) {
    if (value == null || value.isBlank()) {
      throw new IllegalArgumentException(field + " must not be blank");
    }
    return value;
  }
}