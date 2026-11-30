package com.aegis.notifications.web;

import com.aegis.notifications.domain.Channel;
import com.aegis.notifications.domain.Notification;
import com.aegis.notifications.domain.NotificationStatus;
import java.util.UUID;

/** Immutable snapshot of a notification for API responses. */
public record NotificationView(
    UUID id, String customerId, Channel channel, String title, NotificationStatus status,
    long version) {

  public static NotificationView from(Notification n) {
    return new NotificationView(
        n.id(), n.customerId(), n.channel(), n.title(), n.status(), n.version());
  }
}