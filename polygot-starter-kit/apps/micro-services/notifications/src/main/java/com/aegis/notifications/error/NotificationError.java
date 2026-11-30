package com.aegis.notifications.error;
public class NotificationError extends RuntimeException {
  private final String code;
  public NotificationError(String code, String message) { super(message); this.code = code; }
  public String code() { return code; }
}
