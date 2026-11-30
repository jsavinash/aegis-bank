package com.aegis.notifications.domain;

import com.aegis.notifications.error.InvalidNotificationTransition;
import java.util.Objects;
import java.util.UUID;

/** A notification with a delivery lifecycle. State changes go through the state machine. */
public final class Notification {

  private final UUID id;
  private final String customerId;
  private final Channel channel;
  private final String title;

  private NotificationStatus status;
  private long version;

  public Notification(UUID id, String customerId, Channel channel, String title) {
    this.id = Objects.requireNonNull(id, "id must not be null");
    this.customerId = requireText(customerId, "customerId");
    this.channel = Objects.requireNonNull(channel, "channel must not be null");
    this.title = requireText(title, "title");
    this.status = NotificationStatus.PENDING;
  }

  public UUID id() {
    return id;
  }

  public String customerId() {
    return customerId;
  }

  public Channel channel() {
    return channel;
  }

  public String title() {
    return title;
  }

  public NotificationStatus status() {
    return status;
  }

  public long version() {
    return version;
  }

  public void send() {
    transition(NotificationStatus.SENT);
  }

  public void fail() {
    transition(NotificationStatus.FAILED);
  }

  private void transition(NotificationStatus target) {
    if (!status.canTransitionTo(target)) {
      throw new InvalidNotificationTransition(id, status, target);
    }
    this.status = target;
    this.version++;
  }

  private static String requireText(String value, String field) {
    if (value == null || value.isBlank()) {
      throw new IllegalArgumentException(field + " must not be blank");
    }
    return value;
  }
}