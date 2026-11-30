package com.aegis.insurance.error;
public class InsuranceError extends RuntimeException {
  private final String code;
  public InsuranceError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
