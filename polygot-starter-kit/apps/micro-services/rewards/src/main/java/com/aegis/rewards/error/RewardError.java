package com.aegis.rewards.error;
public class RewardError extends RuntimeException {
  private final String code;
  public RewardError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
