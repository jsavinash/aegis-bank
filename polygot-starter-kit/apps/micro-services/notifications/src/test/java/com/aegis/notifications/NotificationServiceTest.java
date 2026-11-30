package com.aegis.notifications;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.notifications.command.CreateNotification;
import com.aegis.notifications.domain.Channel;
import com.aegis.notifications.domain.NotificationStatus;
import com.aegis.notifications.error.InvalidNotificationTransition;
import com.aegis.notifications.error.NotificationNotFound;
import com.aegis.notifications.web.NotificationView;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class NotificationServiceTest {

  private final NotificationService service = new NotificationService();

  private NotificationView create() {
    return service.create(new CreateNotification("c1", Channel.PUSH, "Payment received"));
  }

  @Test
  void createStartsPending() {
    assertEquals(NotificationStatus.PENDING, create().status());
  }

  @Test
  void sendTransitionsToSent() {
    NotificationView n = create();
    assertEquals(NotificationStatus.SENT, service.send(n.id()).status());
  }

  @Test
  void sentIsTerminal() {
    NotificationView n = create();
    service.send(n.id());
    assertThrows(InvalidNotificationTransition.class, () -> service.fail(n.id()));
  }

  @Test
  void unknownThrowsNotFound() {
    assertThrows(NotificationNotFound.class, () -> service.get(UUID.randomUUID()));
  }
}