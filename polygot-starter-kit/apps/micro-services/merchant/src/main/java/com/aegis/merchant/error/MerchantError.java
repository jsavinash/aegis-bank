package com.aegis.merchant.error;
public class MerchantError extends RuntimeException {
  private final String code;
  public MerchantError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
