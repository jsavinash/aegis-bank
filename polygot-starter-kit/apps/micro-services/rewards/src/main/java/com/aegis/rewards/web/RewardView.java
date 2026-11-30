package com.aegis.rewards.web;

import com.aegis.rewards.domain.Reward;
import com.aegis.rewards.domain.RewardStatus;
import java.util.UUID;

/** Immutable snapshot of a reward account for API responses. */
public record RewardView(UUID id, String customerId, long points, RewardStatus status, long version) {

  public static RewardView from(Reward r) {
    return new RewardView(r.id(), r.customerId(), r.points(), r.status(), r.version());
  }
}