package com.aegis.notifications.error;
import com.aegis.notifications.domain.NotificationStatus;
import java.util.UUID;
public class InvalidNotificationTransition extends NotificationError {
  public InvalidNotificationTransition(UUID id, NotificationStatus from, NotificationStatus to) {
    super("invalid_transition", "cannot transition Notification " + id + " from " + from + " to " + to);
  }
}
