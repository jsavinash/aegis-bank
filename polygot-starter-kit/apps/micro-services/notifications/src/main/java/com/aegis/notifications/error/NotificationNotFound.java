package com.aegis.notifications.error;
import java.util.UUID;
public class NotificationNotFound extends NotificationError {
  public NotificationNotFound(UUID id) { super("notification_not_found", "Notification not found: " + id); }
}
