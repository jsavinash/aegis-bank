package com.aegis.inclusion.error;
public class InclusionError extends RuntimeException {
  private final String code;
  public InclusionError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
