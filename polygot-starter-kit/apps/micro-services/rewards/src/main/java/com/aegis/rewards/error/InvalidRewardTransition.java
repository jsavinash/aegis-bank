package com.aegis.rewards.error;
import com.aegis.rewards.domain.RewardStatus;
import java.util.UUID;
public class InvalidRewardTransition extends RewardError {
  public InvalidRewardTransition(UUID id, RewardStatus from, RewardStatus to) {
    super("invalid_transition", "cannot transition Reward " + id + " from " + from + " to " + to);
  }
}
