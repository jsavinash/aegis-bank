package com.aegis.emerging.error;
public class EmergingError extends RuntimeException {
  private final String code;
  public EmergingError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
