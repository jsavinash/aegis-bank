package com.aegis.rewards.error;
import java.util.UUID;
public class RewardNotFound extends RewardError {
  public RewardNotFound(UUID id) { super("reward_not_found", "Reward not found: " + id); }
}
