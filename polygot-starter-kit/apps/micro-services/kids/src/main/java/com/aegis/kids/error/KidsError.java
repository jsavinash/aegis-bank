package com.aegis.kids.error;
public class KidsError extends RuntimeException {
  private final String code;
  public KidsError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
