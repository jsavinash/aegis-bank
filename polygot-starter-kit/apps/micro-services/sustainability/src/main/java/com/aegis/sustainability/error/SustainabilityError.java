package com.aegis.sustainability.error;
public class SustainabilityError extends RuntimeException {
  private final String code;
  public SustainabilityError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
