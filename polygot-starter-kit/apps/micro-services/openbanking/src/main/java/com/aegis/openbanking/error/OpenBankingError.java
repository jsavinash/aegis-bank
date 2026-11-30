package com.aegis.openbanking.error;
public class OpenBankingError extends RuntimeException {
  private final String code;
  public OpenBankingError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
