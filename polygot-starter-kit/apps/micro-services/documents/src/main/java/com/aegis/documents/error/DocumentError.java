package com.aegis.documents.error;
public class DocumentError extends RuntimeException {
  private final String code;
  public DocumentError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
