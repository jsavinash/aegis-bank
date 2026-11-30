package com.aegis.superapp.error;
public class SuperAppError extends RuntimeException {
  private final String code;
  public SuperAppError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
