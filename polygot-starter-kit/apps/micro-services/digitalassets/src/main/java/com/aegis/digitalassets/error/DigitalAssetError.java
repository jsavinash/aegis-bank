package com.aegis.digitalassets.error;
public class DigitalAssetError extends RuntimeException {
  private final String code;
  public DigitalAssetError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
