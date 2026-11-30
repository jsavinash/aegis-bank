package com.aegis.specialty.error;
public class SpecialtyError extends RuntimeException {
  private final String code;
  public SpecialtyError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
