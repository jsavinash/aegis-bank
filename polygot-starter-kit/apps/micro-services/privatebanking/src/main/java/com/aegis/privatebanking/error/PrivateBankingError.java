package com.aegis.privatebanking.error;
public class PrivateBankingError extends RuntimeException {
  private final String code;
  public PrivateBankingError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
