package com.aegis.wallets.error;
public class WalletError extends RuntimeException {
  private final String code;
  public WalletError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
