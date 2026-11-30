package com.aegis.notifications.domain;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/** Notification delivery state machine: PENDING → SENT | FAILED. */
public enum NotificationStatus {
  PENDING,
  SENT,
  FAILED;

  private static final Map<NotificationStatus, Set<NotificationStatus>> ALLOWED =
      Map.of(
          PENDING, EnumSet.of(SENT, FAILED),
          SENT, EnumSet.noneOf(NotificationStatus.class),
          FAILED, EnumSet.noneOf(NotificationStatus.class));

  public boolean canTransitionTo(NotificationStatus target) {
    return ALLOWED.getOrDefault(this, Set.of()).contains(target);
  }
}